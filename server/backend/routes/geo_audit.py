"""GeoAudit-Agent：用地合规预审与空间审计核心路由。

提供零数据库、纯文件落地的空间合规预审、局部重算、证据账本、
版本回滚、台账导出以及轻量空间智能体调度能力。
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
import logging
import math
import re
import time
import os
import uuid
from shapely.geometry.base import BaseGeometry
from shapely import wkb
from shapely.strtree import STRtree
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from flask import Blueprint, Response, jsonify, request
from pyproj import CRS, Transformer
from shapely.geometry import Polygon, MultiPolygon, GeometryCollection, mapping, shape
from shapely.ops import transform as shapely_transform, unary_union
from shapely.validation import explain_validity, make_valid

logger = logging.getLogger(__name__)

geo_audit_bp = Blueprint('geo_audit', __name__)

# 数据存储目录：server/backend/data/geo_audit/
BACKEND_DIR = Path(__file__).resolve().parents[1]
GEO_DATA_DIR = BACKEND_DIR / 'data' / 'geo_audit'
SEED_DIR = GEO_DATA_DIR / 'seed'
RUNS_DIR = GEO_DATA_DIR / 'runs'
LEDGER_PATH = GEO_DATA_DIR / 'ledger.json'

# 坐标参考系统：WGS84 地理坐标系 与 中国 Albers 等面积投影（单位：米）
WGS84_CRS = CRS.from_epsg(4326)
ALBERS_CRS = CRS.from_proj4(
    '+proj=aea +lat_1=25 +lat_2=47 +lat_0=0 +lon_0=105 '
    '+x_0=0 +y_0=0 +datum=WGS84 +units=m +no_defs'
)
TO_ALBERS = Transformer.from_crs(WGS84_CRS, ALBERS_CRS, always_xy=True)
TO_WGS84 = Transformer.from_crs(ALBERS_CRS, WGS84_CRS, always_xy=True)

# 光伏选址装机经验系数：地面集中式光伏按 1.0 MWp / 公顷（10,000 ㎡）估算
PV_MW_PER_M2 = 1.0 / 10000.0
BASE_LAYER_VERSION_LABEL = 'DEMO-2026.12-v3'

# 进程级增量缓存：用于底图预投影缓存与真·局部重算（Step1-2 / Step3-4 分级复用）
_CONSTRAINT_CACHE: Dict[str, Any] = {'hash': None, 'bundle': None}
_STAGE12_CACHE: Dict[Tuple[str, str], Dict[str, Any]] = {}
_STAGE34_CACHE: Dict[Tuple[str, str, float], Dict[str, Any]] = {}
_MAX_CACHE_ENTRIES = 64
CONSTRAINT_META = [
    {
        'key': 'eco_redline',
        'filename': 'eco_redline.geojson',
        'name': '生态保护红线',
        'color': '#e11d48',
        'level': '一级管控',
    },
    {
        'key': 'farmland',
        'filename': 'farmland.geojson',
        'name': '永久基本农田',
        'color': '#0284c7',
        'level': '严格保护',
    },
    {
        'key': 'forest',
        'filename': 'forest.geojson',
        'name': '公益林地',
        'color': '#0d9488',
        'level': '二级管控',
    },
]

SAMPLE_META = [
    {
        'key': 'normal',
        'filename': 'normal.geojson',
        'label': '正常样例（存在压占）',
        'desc': '合法 WGS84 闭合红线，横跨部分生态保护红线与永久基本农田。',
    },
    {
        'key': 'bad_axis',
        'filename': 'bad_axis.geojson',
        'label': '脏数据：经纬度轴顺序颠倒',
        'desc': '坐标写成 [lat, lon] 顺序，应在 Step1 空间准入阶段拦截。',
    },
    {
        'key': 'bad_topo',
        'filename': 'bad_topo.geojson',
        'label': '脏数据：自相交多边形',
        'desc': '含蝴蝶结型自相交环，应在 Step2 自动拓扑修复后继续审计。',
    },
]


def _now_str() -> str:
    return datetime.now().strftime('%Y-%m-%d %H:%M:%S')


def _ensure_dirs() -> None:
    GEO_DATA_DIR.mkdir(parents=True, exist_ok=True)
    SEED_DIR.mkdir(parents=True, exist_ok=True)
    RUNS_DIR.mkdir(parents=True, exist_ok=True)


def _write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + '.' + uuid.uuid4().hex + '.tmp')
    try:
        with temporary.open('w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
            f.flush()
            os.fsync(f.fileno())
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def _read_json(path: Path, default: Any = None) -> Any:
    if not path.exists():
        return default
    with path.open('r', encoding='utf-8') as f:
        return json.load(f)


def _ensure_seed_data() -> None:
    """首次调用时若 seed 目录为空，自动生成 3 份约束底图与 3 份测试红线。"""
    _ensure_dirs()
    required_files = [m['filename'] for m in CONSTRAINT_META] + [s['filename'] for s in SAMPLE_META]
    if all((SEED_DIR / fname).exists() for fname in required_files):
        return

    # 1. 生态保护红线（东北部与中北部生态廊道）
    eco_fc = {
        'type': 'FeatureCollection',
        'name': '生态保护红线',
        'features': [
            {
                'type': 'Feature',
                'properties': {
                    'layer_type': 'eco_redline',
                    'layer_name': '生态保护红线',
                    'land_class': '东湖水源涵养生态区',
                    'protection_level': '一级管控',
                },
                'geometry': {
                    'type': 'Polygon',
                    'coordinates': [[[114.375, 30.511], [114.379, 30.509], [114.382, 30.513], [114.385, 30.511], [114.392, 30.514], [114.396, 30.519], [114.393, 30.525], [114.382, 30.524], [114.376, 30.52], [114.375, 30.511]]],
                },
            }
        ],
    }

    # 2. 永久基本农田（西南部集中连片农田）
    farmland_fc = {
        'type': 'FeatureCollection',
        'name': '永久基本农田',
        'features': [
            {
                'type': 'Feature',
                'properties': {
                    'layer_type': 'farmland',
                    'layer_name': '永久基本农田',
                    'land_class': '优质水田保护片区',
                    'protection_level': '严格保护',
                },
                'geometry': {
                    'type': 'Polygon',
                    'coordinates': [[[114.361, 30.494], [114.369, 30.493], [114.375, 30.497], [114.38, 30.498], [114.387, 30.506], [114.386, 30.516], [114.378, 30.515], [114.374, 30.509], [114.365, 30.506], [114.361, 30.501], [114.361, 30.494]]],
                },
            }
        ],
    }

    # 3. 公益林地（东南侧生态公益林）
    forest_fc = {
        'type': 'FeatureCollection',
        'name': '公益林地',
        'features': [
            {
                'type': 'Feature',
                'properties': {
                    'layer_type': 'forest',
                    'layer_name': '公益林地',
                    'land_class': '国家级公益林',
                    'protection_level': '二级管控',
                },
                'geometry': {
                    'type': 'Polygon',
                    'coordinates': [[[114.378, 30.5], [114.383, 30.497], [114.393, 30.494], [114.4, 30.498], [114.402, 30.506], [114.397, 30.511], [114.39, 30.513], [114.384, 30.515], [114.38, 30.509], [114.378, 30.5]]],
                },
            }
        ],
    }

    # 测试样例 1：normal.geojson（正常且横跨生态红线、农田与林地边缘）
    normal_fc = {
        'type': 'FeatureCollection',
        'name': '光谷东拟选址红线（正常样例）',
        'features': [
            {
                'type': 'Feature',
                'properties': {'project_name': '光谷东智能制造产业园一期', 'parcel_id': 'P-001'},
                'geometry': {
                    'type': 'Polygon',
                    'coordinates': [[
                        [114.370, 30.499],
                        [114.392, 30.499],
                        [114.392, 30.517],
                        [114.370, 30.517],
                        [114.370, 30.499],
                    ]],
                },
            }
        ],
    }

    # 测试样例 2：bad_axis.geojson（经纬度轴顺序颠倒：[lat, lon]）
    bad_axis_fc = {
        'type': 'FeatureCollection',
        'name': '轴顺序颠倒测试红线',
        'features': [
            {
                'type': 'Feature',
                'properties': {'project_name': '轴顺序异常地块', 'parcel_id': 'P-ERR-AXIS'},
                'geometry': {
                    'type': 'Polygon',
                    'coordinates': [[
                        [30.500, 114.372],
                        [30.500, 114.388],
                        [30.514, 114.388],
                        [30.514, 114.372],
                        [30.500, 114.372],
                    ]],
                },
            }
        ],
    }

    # 测试样例 3：bad_topo.geojson（蝴蝶结自相交多边形）
    bad_topo_fc = {
        'type': 'FeatureCollection',
        'name': '自相交拓扑异常红线',
        'features': [
            {
                'type': 'Feature',
                'properties': {'project_name': '拓扑自相交待修复地块', 'parcel_id': 'P-ERR-TOPO'},
                'geometry': {
                    'type': 'Polygon',
                    'coordinates': [[
                        [114.368, 30.501],
                        [114.390, 30.515],
                        [114.390, 30.501],
                        [114.368, 30.515],
                        [114.368, 30.501],
                    ]],
                },
            }
        ],
    }

    _write_json(SEED_DIR / 'eco_redline.geojson', eco_fc)
    _write_json(SEED_DIR / 'farmland.geojson', farmland_fc)
    _write_json(SEED_DIR / 'forest.geojson', forest_fc)
    _write_json(SEED_DIR / 'normal.geojson', normal_fc)
    _write_json(SEED_DIR / 'bad_axis.geojson', bad_axis_fc)
    _write_json(SEED_DIR / 'bad_topo.geojson', bad_topo_fc)


def _load_ledger() -> Dict[str, Any]:
    _ensure_seed_data()
    ledger = _read_json(LEDGER_PATH)
    if not isinstance(ledger, dict):
        ledger = {'active_run_id': None, 'runs': [], 'rollback_history': []}
        _write_json(LEDGER_PATH, ledger)
    ledger.setdefault('active_run_id', None)
    ledger.setdefault('runs', [])
    ledger.setdefault('rollback_history', [])
    return ledger


def _save_ledger(ledger: Dict[str, Any]) -> None:
    _write_json(LEDGER_PATH, ledger)


def _load_constraints() -> Dict[str, Dict[str, Any]]:
    """加载三类约束底图并基于内容哈希缓存 Albers 预投影几何，避免重复投影。"""
    _ensure_seed_data()
    raw_map: Dict[str, Dict[str, Any]] = {}
    layer_hashes: Dict[str, str] = {}
    for meta in CONSTRAINT_META:
        fc = _read_json(SEED_DIR / meta['filename'], {'type': 'FeatureCollection', 'features': []})
        layer_hashes[meta['key']] = _compute_hash(fc)
        raw_map[meta['key']] = {
            'meta': meta,
            'geojson': fc,
        }

    bundle_hash = _compute_hash(layer_hashes)
    if _CONSTRAINT_CACHE.get('hash') == bundle_hash and _CONSTRAINT_CACHE.get('bundle'):
        return _CONSTRAINT_CACHE['bundle']

    result: Dict[str, Dict[str, Any]] = {}
    for key, item in raw_map.items():
        proj_geoms = []
        for feat in item['geojson'].get('features', []):
            c_geom_wgs = shape(feat['geometry'])
            c_geom_proj = _project_geom(c_geom_wgs, TO_ALBERS)
            proj_geoms.append((c_geom_proj, feat.get('properties') or {}))
        result[key] = {
            'meta': item['meta'],
            'geojson': item['geojson'],
            'layer_hash': layer_hashes[key],
            'proj_geoms': proj_geoms,
            'spatial_index': STRtree([g for g, _ in proj_geoms]),
        }

    # 预计算底图间全局固有重叠关系，便于审计时提醒规划员
    _CONSTRAINT_CACHE['hash'] = bundle_hash
    _CONSTRAINT_CACHE['version'] = {
        'version_tag': BASE_LAYER_VERSION_LABEL,
        'bundle_hash': bundle_hash,
        'layers': layer_hashes,
    }
    _CONSTRAINT_CACHE['bundle'] = result
    return result


def _get_constraints_version() -> Dict[str, Any]:
    _load_constraints()
    return dict(_CONSTRAINT_CACHE.get('version') or {})


def _extract_polygonal(geom: Any) -> Any:
    """从任意 Shapely 几何中提取合并后的面状要素。"""
    if geom is None or geom.is_empty:
        return None
    if isinstance(geom, (Polygon, MultiPolygon)):
        return geom
    if isinstance(geom, GeometryCollection):
        polys = []
        for g in geom.geoms:
            sub = _extract_polygonal(g)
            if sub is not None and not sub.is_empty:
                if isinstance(sub, Polygon):
                    polys.append(sub)
                elif isinstance(sub, MultiPolygon):
                    polys.extend(list(sub.geoms))
        if not polys:
            return None
        return unary_union(polys)
    return None


def _project_geom(geom: Any, transformer: Transformer) -> Any:
    return shapely_transform(lambda x, y, z=None: transformer.transform(x, y), geom)


def _iter_coords(coords: Any):
    if not isinstance(coords, (list, tuple)):
        return
    if len(coords) >= 2 and isinstance(coords[0], (int, float)) and isinstance(coords[1], (int, float)):
        yield float(coords[0]), float(coords[1])
    else:
        for item in coords:
            yield from _iter_coords(item)


def _normalize_geojson_input(raw_geojson: Any, sample_name: str = '') -> Tuple[Dict[str, Any], str]:
    """解析输入红线 GeoJSON 或样例名，返回 (FeatureCollection, source_label)。"""
    _ensure_seed_data()
    if sample_name:
        clean_name = sample_name.strip().removesuffix('.geojson')
        target = SEED_DIR / f'{clean_name}.geojson'
        if not target.exists():
            raise ValueError(f'未找到测试样例：{sample_name}')
        fc = _read_json(target)
        return fc, f'sample:{clean_name}'

    if isinstance(raw_geojson, str):
        raw_geojson = json.loads(raw_geojson)

    if not isinstance(raw_geojson, dict):
        raise ValueError('请提供合法的 GeoJSON 对象或选择测试样例')

    gtype = raw_geojson.get('type')
    if gtype == 'FeatureCollection':
        fc = raw_geojson
    elif gtype == 'Feature':
        fc = {'type': 'FeatureCollection', 'features': [raw_geojson]}
    elif gtype in ('Polygon', 'MultiPolygon'):
        fc = {
            'type': 'FeatureCollection',
            'features': [{'type': 'Feature', 'properties': {}, 'geometry': raw_geojson}],
        }
    else:
        raise ValueError(f'不支持的 GeoJSON 类型：{gtype}')

    if not fc.get('features'):
        raise ValueError('GeoJSON 中不包含任何要素（features 为空）')

    return fc, 'upload'


def _compute_hash(fc: Dict[str, Any]) -> str:
    canonical = json.dumps(fc, sort_keys=True, ensure_ascii=False, separators=(',', ':'))
    return hashlib.sha256(canonical.encode('utf-8')).hexdigest()[:12]


def _validate_rings_structure(geom_dict: Dict[str, Any], feat_idx: int) -> Optional[str]:
    """校验多边形环顶点数（>=4）与首尾闭合性。"""
    gtype = geom_dict.get('type')
    coords = geom_dict.get('coordinates') or []
    rings_list = []
    if gtype == 'Polygon':
        rings_list = coords
    elif gtype == 'MultiPolygon':
        for poly in coords:
            if isinstance(poly, (list, tuple)):
                rings_list.extend(poly)

    if not rings_list:
        return f'第 {feat_idx + 1} 个要素缺少有效多边形环'

    for r_idx, ring in enumerate(rings_list):
        if not isinstance(ring, (list, tuple)) or len(ring) < 4:
            return f'第 {feat_idx + 1} 个要素第 {r_idx + 1} 个环顶点数不足 4 个，无法构成闭合面'
        first, last = ring[0], ring[-1]
        if (
            not isinstance(first, (list, tuple))
            or not isinstance(last, (list, tuple))
            or len(first) < 2
            or len(last) < 2
            or abs(float(first[0]) - float(last[0])) > 1e-9
            or abs(float(first[1]) - float(last[1])) > 1e-9
        ):
            return f'第 {feat_idx + 1} 个要素第 {r_idx + 1} 个环首尾坐标未闭合'
    return None


def _step1_validate_coordinates(fc: Dict[str, Any]) -> Tuple[bool, str, List[Any], Dict[str, Any]]:
    """Step1 空间准入：检验数值合法性、投影误传、经纬度范围、轴顺序与环闭合性。"""
    geoms = []
    total_vertices = 0
    feature_count = len(fc.get('features', []))

    for idx, feat in enumerate(fc.get('features', [])):
        geom_dict = feat.get('geometry') if isinstance(feat, dict) else None
        if not geom_dict:
            return False, f'第 {idx + 1} 个要素缺少 geometry 字段', [], {'feature_count': feature_count, 'total_vertices': total_vertices}
        gtype = geom_dict.get('type')
        if gtype not in ('Polygon', 'MultiPolygon'):
            return False, f'第 {idx + 1} 个要素类型为 {gtype}，仅支持 Polygon 或 MultiPolygon', [], {'feature_count': feature_count, 'total_vertices': total_vertices}

        coords = list(_iter_coords(geom_dict.get('coordinates', [])))
        if not coords:
            return False, f'第 {idx + 1} 个要素坐标为空', [], {'feature_count': feature_count, 'total_vertices': total_vertices}
        total_vertices += len(coords)

        for lon, lat in coords:
            if not (math.isfinite(lon) and math.isfinite(lat)):
                return False, f'检测到非法非有限数值坐标：({lon}, {lat})', [], {'feature_count': feature_count, 'total_vertices': total_vertices}
            # 检测经纬度轴顺序颠倒：如中国区域 [30.5, 114.38]，纬度位置出现 > 90 的值
            if abs(lat) > 90 and abs(lon) <= 90:
                return (
                    False,
                    f'检测到经纬度轴顺序颠倒（疑似 [lat, lon]）：坐标 ({lon}, {lat}) 中纬度超出 [-90, 90]',
                    [],
                    {'feature_count': feature_count, 'total_vertices': total_vertices},
                )
            # 检测投影坐标误作为 WGS84 提交（如 Web Mercator 或高斯克吕格平面坐标）
            if abs(lon) > 1000 or abs(lat) > 1000:
                return (
                    False,
                    f'疑似误提交平面投影坐标（非 WGS84 经纬度）：({lon}, {lat})，请先转换至 EPSG:4326',
                    [],
                    {'feature_count': feature_count, 'total_vertices': total_vertices},
                )
            if not (-180 <= lon <= 180 and -90 <= lat <= 90):
                return (
                    False,
                    f'坐标越界：({lon}, {lat}) 不在合法 WGS84 经纬度范围内',
                    [],
                    {'feature_count': feature_count, 'total_vertices': total_vertices},
                )
            # 额外提醒：若经度在 [15, 55] 且纬度在 [70, 136] 属于典型国内坐标写反
            if 15 <= lon <= 55 and 70 <= lat <= 136:
                return (
                    False,
                    f'检测到经纬度轴顺序颠倒（疑似国内 [lat, lon]）：({lon}, {lat})',
                    [],
                    {'feature_count': feature_count, 'total_vertices': total_vertices},
                )

        ring_err = _validate_rings_structure(geom_dict, idx)
        if ring_err:
            return False, ring_err, [], {'feature_count': feature_count, 'total_vertices': total_vertices}

        try:
            geom = shape(geom_dict)
        except Exception as exc:  # noqa: BLE001
            return False, f'几何解析失败：{exc}', [], {'feature_count': feature_count, 'total_vertices': total_vertices}

        geoms.append(geom)

    qc_meta = {
        'feature_count': feature_count,
        'total_vertices': total_vertices,
        'crs_verified': 'EPSG:4326',
        'axis_order': 'lon_lat',
        'ring_closed': True,
    }
    return True, f'WGS84 坐标范围、轴顺序与环闭合性校验通过（{feature_count} 个要素 / {total_vertices} 个顶点）', geoms, qc_meta


def _cache_put(cache: Dict[Any, Any], key: Any, value: Any) -> None:
    if len(cache) >= _MAX_CACHE_ENTRIES:
        oldest_key = next(iter(cache))
        cache.pop(oldest_key, None)
    cache[key] = value
    _write_json(_cache_path(cache, key), _cache_encode(value))


def _cache_path(cache, key):
    stage = '12' if cache is _STAGE12_CACHE else '34'
    return GEO_DATA_DIR / 'cache' / (stage + '-' + _compute_hash({'key':key,'algorithm':'PV-2.0'}) + '.json')


def _cache_encode(value):
    if isinstance(value, BaseGeometry):
        return {'__wkb__': value.wkb_hex}
    if isinstance(value, dict):
        return {k:_cache_encode(v) for k,v in value.items()}
    if isinstance(value, (list,tuple)):
        return [_cache_encode(v) for v in value]
    return value


def _cache_decode(value):
    if isinstance(value, dict):
        if set(value)=={'__wkb__'}:
            return wkb.loads(value['__wkb__'], hex=True)
        return {k:_cache_decode(v) for k,v in value.items()}
    if isinstance(value, list):
        return [_cache_decode(v) for v in value]
    return value


def _cache_get(cache, key):
    if key in cache:
        return cache[key]
    try:
        saved = _read_json(_cache_path(cache,key))
        if saved is not None:
            cache[key] = _cache_decode(saved)
            return cache[key]
    except Exception:
        pass
    return None


def _intersect_single_constraint(
    key: str,
    bundle: Dict[str, Any],
    project_proj: Any,
    buffer_m: float,
    original_area_m2: float,
) -> Dict[str, Any]:
    """单个约束底图的求交与避让缓冲区构建（用于线程池并联执行）。"""
    meta = bundle['meta']
    proj_geoms = bundle['proj_geoms']

    layer_overlap_area = 0.0
    layer_classes = set()
    patch_count = 0
    layer_overlap_geoms = []
    layer_overlap_features = []
    avoid_zones = []

    index = bundle.get('spatial_index')
    candidates = index.query(project_proj.buffer(buffer_m) if buffer_m else project_proj, predicate='intersects') if index is not None else range(len(proj_geoms))
    for candidate in candidates:
        c_geom_proj, props = proj_geoms[int(candidate)]
        avoid_zones.append(c_geom_proj.buffer(buffer_m) if buffer_m > 0 else c_geom_proj)
        inter = _extract_polygonal(project_proj.intersection(c_geom_proj))
        if inter is not None and not inter.is_empty and inter.area > 0.01:
            layer_overlap_geoms.append(inter)
            area_m2 = float(inter.area)
            layer_overlap_area += area_m2
            patch_count += 1
            land_class = props.get('land_class') or meta['name']
            layer_classes.add(land_class)

            inter_wgs = _project_geom(inter, TO_WGS84)
            layer_overlap_features.append({
                'type': 'Feature',
                'properties': {
                    'constraint_key': key,
                    'constraint_name': meta['name'],
                    'land_class': land_class,
                    'protection_level': props.get('protection_level', meta['level']),
                    'overlap_area_m2': round(area_m2, 2),
                },
                'geometry': mapping(inter_wgs),
            })

    layer_overlap_area = round(float(unary_union(layer_overlap_geoms).area), 2) if layer_overlap_geoms else 0.0
    layer_ratio = round((layer_overlap_area / original_area_m2 * 100.0) if original_area_m2 > 0 else 0.0, 2)
    return {
        'detail': {
            'key': key,
            'name': meta['name'],
            'color': meta['color'],
            'level': meta['level'],
            'overlap_area_m2': layer_overlap_area,
            'overlap_rate': layer_ratio,
            'patch_count': patch_count,
            'land_classes': sorted(layer_classes),
        },
        'overlap_geoms': layer_overlap_geoms,
        'overlap_union': unary_union(layer_overlap_geoms) if layer_overlap_geoms else None,
        'overlap_features': layer_overlap_features,
        'avoid_zones': avoid_zones,
    }


def _detect_cross_overlaps(
    layer_results: Dict[str, Dict[str, Any]],
    constraints: Dict[str, Dict[str, Any]],
    original_area_m2: float,
) -> List[Dict[str, Any]]:
    """检测多约束底图之间的地类交叉重叠冲突（避免只查单图层而遗漏多重压占）。"""
    keys = list(constraints.keys())
    cross_items: List[Dict[str, Any]] = []
    for i in range(len(keys)):
        for j in range(i + 1, len(keys)):
            k1, k2 = keys[i], keys[j]
            u1 = layer_results.get(k1, {}).get('overlap_union')
            u2 = layer_results.get(k2, {}).get('overlap_union')
            if u1 is None or u2 is None or u1.is_empty or u2.is_empty:
                continue
            cross = _extract_polygonal(u1.intersection(u2))
            if cross is not None and not cross.is_empty and cross.area > 0.01:
                area_m2 = round(float(cross.area), 2)
                rate = round((area_m2 / original_area_m2 * 100.0) if original_area_m2 > 0 else 0.0, 2)
                n1 = constraints[k1]['meta']['name']
                n2 = constraints[k2]['meta']['name']
                cross_items.append({
                    'pair_keys': [k1, k2],
                    'pair_label': f'{n1} ∩ {n2}',
                    'overlap_area_m2': area_m2,
                    'overlap_rate': rate,
                    'note': f'存在双重管制叠加区（{n1}与{n2}交叉重叠 {area_m2:,.2f} ㎡），已自动去重避免重复扣减',
                })
    return cross_items


def _build_pv_action_plan(
    compliant_polys: List[Polygon],
    removed_slivers: int,
    removed_slivers_area_m2: float,
    overlap_details: List[Dict[str, Any]],
    cross_overlaps: List[Dict[str, Any]],
    project_proj: Any,
    compliant_proj: Any,
    buffer_m: float,
    min_area_m2: float,
) -> Tuple[Dict[str, Any], List[Dict[str, Any]]]:
    """生成可落地的光伏选址修改方案与分地块工程指标。"""
    compliant_features: List[Dict[str, Any]] = []
    sorted_polys = sorted(compliant_polys, key=lambda p: p.area, reverse=True)
    primary_count = 0
    secondary_count = 0
    total_mw = 0.0

    for idx, cp in enumerate(sorted_polys, start=1):
        area_m2 = round(float(cp.area), 2)
        area_ha = round(area_m2 / 10000.0, 4)
        area_mu = round(area_m2 / 666.6667, 2)
        perim = float(cp.length)
        compactness = round((4.0 * math.pi * cp.area / (perim * perim)) if perim > 0 else 0.0, 3)
        est_mw = round(area_m2 * PV_MW_PER_M2, 3)
        total_mw += est_mw

        # 主选连片区判定：面积 >= max(min_area_m2 * 2, 5000) 或为最大合规地块
        is_primary = idx == 1 or (area_m2 >= max(min_area_m2 * 2.0, 5000.0) and compactness >= 0.25)
        tier = '主选连片区' if is_primary else '次选可用区'
        if is_primary:
            primary_count += 1
        else:
            secondary_count += 1

        cp_wgs = _project_geom(cp, TO_WGS84)
        compliant_features.append({
            'type': 'Feature',
            'properties': {
                'parcel_part': idx,
                'priority_tier': tier,
                'land_class': f'避让后合规建议用地（{tier}）',
                'area_m2': area_m2,
                'area_ha': area_ha,
                'area_mu': area_mu,
                'compactness': compactness,
                'estimated_mw': est_mw,
                'buffer_m': buffer_m,
                'min_area_m2': min_area_m2,
            },
            'geometry': mapping(cp_wgs),
        })

    # 计算相对退让方位建议（原始质心 -> 合规质心）
    shift_hint = '建议维持当前核心边界并剔除压占区'
    if compliant_proj is not None and not compliant_proj.is_empty and project_proj is not None:
        c0 = project_proj.centroid
        c1 = compliant_proj.centroid
        dx = c1.x - c0.x
        dy = c1.y - c0.y
        dist = math.hypot(dx, dy)
        if dist >= 10.0:
            ns = '北' if dy > 0 else '南'
            ew = '东' if dx > 0 else '西'
            if abs(dx) < abs(dy) * 0.4:
                dir_str = ns
            elif abs(dy) < abs(dx) * 0.4:
                dir_str = ew
            else:
                dir_str = f'{ew}{ns}'
            shift_hint = f'避让后保留区域的重心向{dir_str}偏移约 {round(dist)} m，请以导出的裁剪边界复核；该值不代表整体平移即可合规'

    # 生成可执行修改建议清单
    recommendations: List[str] = []
    hit_layers = sorted(
        [o for o in overlap_details if o['overlap_area_m2'] > 0],
        key=lambda x: x['overlap_area_m2'],
        reverse=True,
    )
    if hit_layers:
        top = hit_layers[0]
        recommendations.append(
            f"优先避让「{top['name']}」（{top['level']}，压占 {top['overlap_area_m2']:,.2f} ㎡ / {top['overlap_rate']}%），{shift_hint}。"
        )
    else:
        recommendations.append('拟建红线未直接压占三类保护红线，可按当前边界或微调缓冲距离推进立项。')

    if cross_overlaps:
        labels = '、'.join(c['pair_label'] for c in cross_overlaps)
        recommendations.append(f'已自动识别并去重底图间多重交叉区（{labels}），避免串联叠图重复扣减。')

    if removed_slivers > 0:
        recommendations.append(
            f'已自动剔除 {removed_slivers} 处面积 < {min_area_m2:g} ㎡ 的边角碎图斑（累计 {round(removed_slivers_area_m2, 2):,.2f} ㎡），减少光伏方阵零散排布损失。'
        )

    total_mw = round(total_mw, 3)
    if compliant_features:
        recommendations.append(
            f'已生成 {len(compliant_features)} 块可落地合规红线（主选 {primary_count} 块、次选 {secondary_count} 块），'
            f'按 1.0 MWp/公顷估算可承载光伏装机约 {total_mw:.2f} MWp，可导出 GeoJSON 用于内部预审复核。'
        )
    else:
        recommendations.append('当前避让参数下无满足最小图斑阈值的通过当前约束筛选的候选地块，建议适当调小避让缓冲或重新调整选址范围。')

    action_plan = {
        'estimated_total_mw': total_mw,
        'pv_density_note': '按地面集中式光伏 1.0 MWp/公顷（10,000 ㎡）经验系数估算',
        'primary_parcels': primary_count,
        'secondary_parcels': secondary_count,
        'removed_slivers': removed_slivers,
        'removed_slivers_area_m2': round(removed_slivers_area_m2, 2),
        'avoid_direction_hint': shift_hint,
        'recommendations': recommendations,
    }
    return action_plan, compliant_features


def _make_blocked_record(
    run_id: str,
    project_name: str,
    source_label: str,
    input_hash: str,
    constraints_version: Dict[str, Any],
    buffer_m: float,
    min_area_m2: float,
    steps: List[Dict[str, Any]],
    logs: List[str],
    qc_record: Dict[str, Any],
    timing_ms: Dict[str, float],
    fc: Dict[str, Any],
) -> Dict[str, Any]:
    return {
        'run_id': run_id,
        'timestamp': _now_str(),
        'project_name': project_name,
        'source': source_label,
        'input_hash': input_hash,
        'constraints_version': constraints_version,
        'status': 'BLOCKED',
        'partial_recompute': False,
        'reused_stages': [],
        'timing_ms': timing_ms,
        'params': {'buffer_m': buffer_m, 'min_area_m2': min_area_m2},
        'qc_record': qc_record,
        'steps': steps,
        'logs': logs,
        'metrics': {
            'original_area_m2': 0.0,
            'overlap_area_m2': 0.0,
            'overlap_rate': 0.0,
            'compliant_area_m2': 0.0,
            'retention_rate': 0.0,
            'removed_slivers': 0,
            'removed_slivers_area_m2': 0.0,
            'estimated_mw': 0.0,
        },
        'overlaps': [],
        'cross_overlaps': [],
        'action_plan': {
            'estimated_total_mw': 0.0,
            'pv_density_note': '未通过前置准入，未生成光伏选址方案',
            'primary_parcels': 0,
            'secondary_parcels': 0,
            'removed_slivers': 0,
            'removed_slivers_area_m2': 0.0,
            'avoid_direction_hint': '',
            'recommendations': ['请先修复数据准入错误（坐标轴顺序、闭合性或坐标系）后重新提交。'],
        },
        'layers': {
            'original': fc,
            'overlap': {'type': 'FeatureCollection', 'features': []},
            'compliant': {'type': 'FeatureCollection', 'features': []},
        },
        'files': {},
    }


def _run_audit_pipeline(
    fc: Dict[str, Any],
    source_label: str,
    buffer_m: float,
    min_area_m2: float,
    project_name: str = '',
) -> Dict[str, Any]:
    """执行 4 步确定性 GIS 预审流程（含真实分级缓存局部重算、并联求交与质检记录）。"""
    t_total_start = time.perf_counter()
    ledger = _load_ledger()
    constraints = _load_constraints()
    constraints_version = _get_constraints_version()
    constraints_hash = constraints_version.get('bundle_hash', '')
    input_hash = _compute_hash(fc)

    run_id = f"RUN-{datetime.now().strftime('%Y%m%d-%H%M%S')}-{len(ledger['runs']) + 1:03d}"
    logs: List[str] = []
    timing_ms: Dict[str, float] = {'step1': 0.0, 'step2': 0.0, 'step3': 0.0, 'step4': 0.0, 'total': 0.0}
    reused_stages: List[str] = []

    stage12_key = (input_hash, constraints_hash)
    stage34_key = (input_hash, constraints_hash, round(float(buffer_m), 4))

    cached_s12 = _cache_get(_STAGE12_CACHE, stage12_key)
    cached_s34 = _cache_get(_STAGE34_CACHE, stage34_key)

    # 判断是否命中历史有效运行（用于首次服务重启后首次调用或缓存命中）
    if cached_s12 is not None:
        reused_stages.extend(['Step1', 'Step2'])
        msg_s1 = cached_s12['msg_s1']
        msg_s2 = cached_s12['msg_s2']
        merged_wgs84 = cached_s12['merged_wgs84']
        project_proj = cached_s12['project_proj']
        original_area_m2 = cached_s12['original_area_m2']
        repaired = cached_s12['repaired']
        qc_record = dict(cached_s12['qc_record'])
        s1_status = 'RETAINED'
        s2_status = 'RETAINED'
        logs.append(f'[Step1 RETAINED] 命中缓存（input_hash={input_hash}），跳过坐标准入校验')
        logs.append(f'[Step2 RETAINED] 命中缓存，直接复用 Albers 等面积投影几何（面积 {original_area_m2:,.2f} ㎡）')
    else:
        # Step 1: 空间准入
        t1 = time.perf_counter()
        ok_s1, msg_s1, raw_geoms, qc_meta = _step1_validate_coordinates(fc)
        timing_ms['step1'] = round((time.perf_counter() - t1) * 1000.0, 2)
        if not ok_s1:
            timing_ms['total'] = round((time.perf_counter() - t_total_start) * 1000.0, 2)
            logs.append(f'[Step1 BLOCKED] {msg_s1}')
            steps = [
                {'step': 'Step1', 'name': '空间准入', 'status': 'BLOCKED', 'message': msg_s1},
                {'step': 'Step2', 'name': '拓扑修复与投影', 'status': 'SKIPPED', 'message': '前置准入未通过，已跳过'},
                {'step': 'Step3', 'name': '多要素并联求交', 'status': 'SKIPPED', 'message': '前置准入未通过，已跳过'},
                {'step': 'Step4', 'name': '差集避让与碎图斑清理', 'status': 'SKIPPED', 'message': '前置准入未通过，已跳过'},
            ]
            qc_record = {
                **qc_meta,
                'admission_passed': False,
                'admission_message': msg_s1,
                'topology_valid_raw': False,
                'topology_issue': '前置准入拦截，未进入拓扑检查',
                'repair_applied': False,
                'projection_crs': 'WGS84_Albers',
            }
            record = _make_blocked_record(
                run_id=run_id,
                project_name=project_name or fc.get('name') or source_label,
                source_label=source_label,
                input_hash=input_hash,
                constraints_version=constraints_version,
                buffer_m=buffer_m,
                min_area_m2=min_area_m2,
                steps=steps,
                logs=logs,
                qc_record=qc_record,
                timing_ms=timing_ms,
                fc=fc,
            )
            ledger['runs'].append(record)
            _save_ledger(ledger)
            return record

        s1_status = 'PASSED'
        logs.append(f'[Step1 PASSED] {msg_s1}')

        # Step 2: 拓扑诊断、自动修复与等面积投影
        t2 = time.perf_counter()
        # Repair individual inputs before union; union can fail on invalid features.
        invalid_inputs = [g for g in raw_geoms if not g.is_valid]
        merged_wgs84 = unary_union([_extract_polygonal(make_valid(g)) if not g.is_valid else g for g in raw_geoms])
        repaired = False
        topo_valid_raw = not invalid_inputs and bool(merged_wgs84.is_valid)
        topo_issue = explain_validity(invalid_inputs[0]) if invalid_inputs else ('Valid Geometry' if topo_valid_raw else explain_validity(merged_wgs84))

        if not topo_valid_raw:
            repaired = True
            merged_wgs84 = _extract_polygonal(make_valid(merged_wgs84))
            if merged_wgs84 is None or merged_wgs84.is_empty:
                timing_ms['step2'] = round((time.perf_counter() - t2) * 1000.0, 2)
                timing_ms['total'] = round((time.perf_counter() - t_total_start) * 1000.0, 2)
                msg_s2 = f'几何拓扑损坏严重（{topo_issue}），make_valid 修复后无有效面状要素'
                logs.append(f'[Step2 BLOCKED] {msg_s2}')
                steps = [
                    {'step': 'Step1', 'name': '空间准入', 'status': s1_status, 'message': msg_s1},
                    {'step': 'Step2', 'name': '拓扑修复与投影', 'status': 'BLOCKED', 'message': msg_s2},
                    {'step': 'Step3', 'name': '多要素并联求交', 'status': 'SKIPPED', 'message': '拓扑修复失败，已跳过'},
                    {'step': 'Step4', 'name': '差集避让与碎图斑清理', 'status': 'SKIPPED', 'message': '拓扑修复失败，已跳过'},
                ]
                qc_record = {
                    **qc_meta,
                    'admission_passed': True,
                    'admission_message': msg_s1,
                    'topology_valid_raw': False,
                    'topology_issue': topo_issue,
                    'repair_applied': False,
                    'projection_crs': 'WGS84_Albers',
                }
                record = _make_blocked_record(
                    run_id=run_id,
                    project_name=project_name or fc.get('name') or source_label,
                    source_label=source_label,
                    input_hash=input_hash,
                    constraints_version=constraints_version,
                    buffer_m=buffer_m,
                    min_area_m2=min_area_m2,
                    steps=steps,
                    logs=logs,
                    qc_record=qc_record,
                    timing_ms=timing_ms,
                    fc=fc,
                )
                ledger['runs'].append(record)
                _save_ledger(ledger)
                return record

        project_proj = _project_geom(merged_wgs84, TO_ALBERS)
        original_area_m2 = round(float(project_proj.area), 2)
        if original_area_m2 <= 0.01:
            timing_ms['step2'] = round((time.perf_counter() - t2) * 1000.0, 2)
            timing_ms['total'] = round((time.perf_counter() - t_total_start) * 1000.0, 2)
            msg_s2 = '退化多边形：投影后有效面积接近 0 ㎡，已拦截避免空跑'
            logs.append(f'[Step2 BLOCKED] {msg_s2}')
            steps = [
                {'step': 'Step1', 'name': '空间准入', 'status': s1_status, 'message': msg_s1},
                {'step': 'Step2', 'name': '拓扑修复与投影', 'status': 'BLOCKED', 'message': msg_s2},
                {'step': 'Step3', 'name': '多要素并联求交', 'status': 'SKIPPED', 'message': '退化几何拦截，已跳过'},
                {'step': 'Step4', 'name': '差集避让与碎图斑清理', 'status': 'SKIPPED', 'message': '退化几何拦截，已跳过'},
            ]
            qc_record = {
                **qc_meta,
                'admission_passed': True,
                'admission_message': msg_s1,
                'topology_valid_raw': topo_valid_raw,
                'topology_issue': topo_issue,
                'repair_applied': repaired,
                'projection_crs': 'WGS84_Albers',
            }
            record = _make_blocked_record(
                run_id=run_id,
                project_name=project_name or fc.get('name') or source_label,
                source_label=source_label,
                input_hash=input_hash,
                constraints_version=constraints_version,
                buffer_m=buffer_m,
                min_area_m2=min_area_m2,
                steps=steps,
                logs=logs,
                qc_record=qc_record,
                timing_ms=timing_ms,
                fc=fc,
            )
            ledger['runs'].append(record)
            _save_ledger(ledger)
            return record

        timing_ms['step2'] = round((time.perf_counter() - t2) * 1000.0, 2)
        if repaired:
            s2_status = 'REPAIRED'
            msg_s2 = f'检测到拓扑异常（{topo_issue}），已通过 make_valid 自动修复并转 Albers 投影（面积 {original_area_m2:,.2f} ㎡）'
        else:
            s2_status = 'PASSED'
            msg_s2 = f'拓扑有效，已转 WGS84 Albers 等面积投影（面积 {original_area_m2:,.2f} ㎡）'
        logs.append(f'[Step2 {s2_status}] {msg_s2}')

        qc_record = {
            **qc_meta,
            'admission_passed': True,
            'admission_message': msg_s1,
            'topology_valid_raw': topo_valid_raw,
            'topology_issue': topo_issue,
            'repair_applied': repaired,
            'projection_crs': 'WGS84_Albers',
        }
        _cache_put(_STAGE12_CACHE, stage12_key, {
            'msg_s1': msg_s1,
            'msg_s2': msg_s2,
            'merged_wgs84': merged_wgs84,
            'project_proj': project_proj,
            'original_area_m2': original_area_m2,
            'repaired': repaired,
            'qc_record': qc_record,
        })

    # Step 3: 多要素并联求交 + 底图间重叠冲突检测（支持缓冲未变时复用）
    if cached_s34 is not None:
        reused_stages.append('Step3')
        overlap_details = cached_s34['overlap_details']
        cross_overlaps = cached_s34['cross_overlaps']
        overlap_features = cached_s34['overlap_features']
        total_overlap_m2 = cached_s34['total_overlap_m2']
        total_overlap_rate = cached_s34['total_overlap_rate']
        diff_candidates = cached_s34['diff_candidates']
        s3_status = 'RETAINED'
        msg_s3 = f'红线与缓冲({buffer_m:g}m)未变，直接复用 Step3 并联求交与底图差集（总压占 {total_overlap_m2:,.2f} ㎡）'
        logs.append(f'[Step3 RETAINED] {msg_s3}')
    else:
        t3 = time.perf_counter()
        layer_results: Dict[str, Dict[str, Any]] = {}
        with ThreadPoolExecutor(max_workers=len(constraints) or 1) as executor:
            futures = {
                key: executor.submit(
                    _intersect_single_constraint,
                    key,
                    bundle,
                    project_proj,
                    buffer_m,
                    original_area_m2,
                )
                for key, bundle in constraints.items()
            }
            for key, fut in futures.items():
                layer_results[key] = fut.result()

        overlap_details = [layer_results[k]['detail'] for k in constraints.keys()]
        overlap_features = []
        all_overlap_geoms = []
        avoid_zones_proj = []
        for k in constraints.keys():
            res = layer_results[k]
            overlap_features.extend(res['overlap_features'])
            all_overlap_geoms.extend(res['overlap_geoms'])
            avoid_zones_proj.extend(res['avoid_zones'])

        cross_overlaps = _detect_cross_overlaps(layer_results, constraints, original_area_m2)

        union_overlap_proj = unary_union(all_overlap_geoms) if all_overlap_geoms else None
        total_overlap_m2 = round(float(union_overlap_proj.area), 2) if union_overlap_proj else 0.0
        total_overlap_rate = round((total_overlap_m2 / original_area_m2 * 100.0) if original_area_m2 > 0 else 0.0, 2)

        avoid_union_proj = unary_union(avoid_zones_proj) if avoid_zones_proj else None
        diff_geom = project_proj.difference(avoid_union_proj) if avoid_union_proj else project_proj
        diff_poly = _extract_polygonal(diff_geom)
        diff_candidates: List[Polygon] = []
        if diff_poly is not None and not diff_poly.is_empty:
            diff_candidates = [diff_poly] if isinstance(diff_poly, Polygon) else list(diff_poly.geoms)

        timing_ms['step3'] = round((time.perf_counter() - t3) * 1000.0, 2)
        s3_status = 'RECOMPUTED' if 'Step2' in reused_stages else 'PASSED'
        cross_note = f'；检出 {len(cross_overlaps)} 处底图间交叉重叠' if cross_overlaps else '；底图间无交叉重叠'
        msg_s3 = f'三类约束多线程并联求交完成：总去重压占 {total_overlap_m2:,.2f} ㎡（占 {total_overlap_rate}%）{cross_note}'
        logs.append(f'[Step3 {s3_status}] {msg_s3}')

        _cache_put(_STAGE34_CACHE, stage34_key, {
            'overlap_details': overlap_details,
            'cross_overlaps': cross_overlaps,
            'overlap_features': overlap_features,
            'total_overlap_m2': total_overlap_m2,
            'total_overlap_rate': total_overlap_rate,
            'diff_candidates': diff_candidates,
        })

    # Step 4: 碎图斑清理与可落地光伏选址修改方案生成
    t4 = time.perf_counter()
    kept_polys: List[Polygon] = []
    removed_slivers = 0
    removed_slivers_area_m2 = 0.0
    for p in diff_candidates:
        if p.area >= min_area_m2:
            kept_polys.append(p)
        else:
            removed_slivers += 1
            removed_slivers_area_m2 += float(p.area)

    compliant_proj = unary_union(kept_polys) if kept_polys else None
    compliant_area_m2 = round(float(compliant_proj.area), 2) if compliant_proj else 0.0
    retention_rate = round((compliant_area_m2 / original_area_m2 * 100.0) if original_area_m2 > 0 else 0.0, 2)

    action_plan, compliant_features = _build_pv_action_plan(
        compliant_polys=kept_polys,
        removed_slivers=removed_slivers,
        removed_slivers_area_m2=removed_slivers_area_m2,
        overlap_details=overlap_details,
        cross_overlaps=cross_overlaps,
        project_proj=project_proj,
        compliant_proj=compliant_proj,
        buffer_m=buffer_m,
        min_area_m2=min_area_m2,
    )
    timing_ms['step4'] = round((time.perf_counter() - t4) * 1000.0, 2)
    timing_ms['total'] = round((time.perf_counter() - t_total_start) * 1000.0, 2)

    is_partial_recompute = bool(reused_stages)
    s4_status = 'RECOMPUTED' if is_partial_recompute else 'PASSED'
    msg_s4 = (
        f'缓冲 {buffer_m:g}m 避让并清理 {removed_slivers} 个碎图斑（<{min_area_m2:g}㎡），'
        f'保留合规面积 {compliant_area_m2:,.2f} ㎡（保留率 {retention_rate}%，预估装机 {action_plan["estimated_total_mw"]:.2f} MWp）'
    )
    logs.append(f'[Step4 {s4_status}] {msg_s4}')

    # 生成原始红线（若修复过则同时输出修复后边界）
    original_fc = {
        'type': 'FeatureCollection',
        'name': fc.get('name', '原始项目红线'),
        'features': [
            {
                'type': 'Feature',
                'properties': {
                    'land_class': '项目原始红线' + ('（已拓扑修复）' if repaired else ''),
                    'area_m2': original_area_m2,
                },
                'geometry': mapping(merged_wgs84),
            }
        ],
    }
    overlap_fc = {'type': 'FeatureCollection', 'name': '压占冲突红斑', 'features': overlap_features}
    compliant_fc = {'type': 'FeatureCollection', 'name': '避让后合规建议红线', 'features': compliant_features}

    # 文件落地，便于 QGIS 直接打开
    orig_file = f'{run_id}_original.geojson'
    overlap_file = f'{run_id}_overlap.geojson'
    compliant_file = f'{run_id}_compliant.geojson'
    _write_json(RUNS_DIR / orig_file, original_fc)
    _write_json(RUNS_DIR / overlap_file, overlap_fc)
    _write_json(RUNS_DIR / compliant_file, compliant_fc)

    overall_status = 'RECOMPUTED' if is_partial_recompute else ('REPAIRED' if repaired else 'PASSED')
    steps = [
        {'step': 'Step1', 'name': '空间准入', 'status': s1_status, 'message': msg_s1},
        {'step': 'Step2', 'name': '拓扑修复与投影', 'status': s2_status, 'message': msg_s2},
        {'step': 'Step3', 'name': '多要素并联求交', 'status': s3_status, 'message': msg_s3},
        {'step': 'Step4', 'name': '差集避让与碎图斑清理', 'status': s4_status, 'message': msg_s4},
    ]

    record = {
        'run_id': run_id,
        'timestamp': _now_str(),
        'project_name': project_name or fc.get('name') or source_label,
        'source': source_label,
        'input_hash': input_hash,
        'constraints_version': constraints_version,
        'status': overall_status,
        'partial_recompute': is_partial_recompute,
        'reused_stages': reused_stages,
        'timing_ms': timing_ms,
        'params': {'buffer_m': buffer_m, 'min_area_m2': min_area_m2},
        'qc_record': qc_record,
        'steps': steps,
        'logs': logs,
        'metrics': {
            'original_area_m2': original_area_m2,
            'overlap_area_m2': total_overlap_m2,
            'overlap_rate': total_overlap_rate,
            'compliant_area_m2': compliant_area_m2,
            'retention_rate': retention_rate,
            'removed_slivers': removed_slivers,
            'removed_slivers_area_m2': action_plan['removed_slivers_area_m2'],
            'estimated_mw': action_plan['estimated_total_mw'],
        },
        'overlaps': overlap_details,
        'cross_overlaps': cross_overlaps,
        'action_plan': action_plan,
        'layers': {
            'original': original_fc,
            'overlap': overlap_fc,
            'compliant': compliant_fc,
        },
        'files': {
            'original': orig_file,
            'overlap': overlap_file,
            'compliant': compliant_file,
        },
    }

    ledger['runs'].append(record)
    ledger['active_run_id'] = run_id
    _save_ledger(ledger)
    return record


def _build_dashboard_summary(ledger: Dict[str, Any]) -> Dict[str, Any]:
    runs = ledger.get('runs', [])
    active_id = ledger.get('active_run_id')
    active_run = next((r for r in runs if r['run_id'] == active_id), None)
    if active_run is None:
        active_run = next((r for r in reversed(runs) if r.get('status') != 'BLOCKED'), None)

    blocked_count = sum(1 for r in runs if r.get('status') == 'BLOCKED')
    valid_runs = [r for r in runs if r.get('status') != 'BLOCKED']

    kpis = {
        'total_runs': len(runs),
        'valid_runs': len(valid_runs),
        'blocked_runs': blocked_count,
        'active_run_id': active_run['run_id'] if active_run else None,
        'retention_rate': active_run['metrics']['retention_rate'] if active_run else 0.0,
        'overlap_rate': active_run['metrics']['overlap_rate'] if active_run else 0.0,
        'compliant_area_m2': active_run['metrics']['compliant_area_m2'] if active_run else 0.0,
        'original_area_m2': active_run['metrics']['original_area_m2'] if active_run else 0.0,
    }

    ledger_rows = [
        {
            'run_id': r['run_id'],
            'timestamp': r['timestamp'],
            'project_name': r['project_name'],
            'source': r['source'],
            'input_hash': r['input_hash'],
            'constraints_version': r.get('constraints_version') or {},
            'status': r['status'],
            'partial_recompute': r.get('partial_recompute', False),
            'reused_stages': r.get('reused_stages') or [],
            'timing_ms': r.get('timing_ms') or {},
            'qc_record': r.get('qc_record') or {},
            'params': r['params'],
            'metrics': r['metrics'],
            'is_active': r['run_id'] == active_id,
        }
        for r in reversed(runs)
    ]

    return {
        'kpis': kpis,
        'active_run': active_run,
        'ledger_rows': ledger_rows,
        'rollback_history': list(reversed(ledger.get('rollback_history', []))),
        'constraints_version': _get_constraints_version(),
    }


def _generate_diagnostic_reply(record: Optional[Dict[str, Any]], action_note: str = '') -> str:
    """基于真实账本与压占结果生成简明专业的中文诊断建议。"""
    disclaimer = '（口径说明：面积与缓冲距离基于 WGS84 Albers 等面积投影估算，当前结果未含路网、地形坡度及规划退距等其他因子。）'
    if not record:
        return f'当前尚无已完成的预审批次，请先上传红线或载入测试样例执行预审。{disclaimer}'

    if record.get('status') == 'BLOCKED':
        reason = record['steps'][0]['message'] if record.get('steps') else '空间准入校验未通过'
        return (
            f"批次 `{record['run_id']}` 已在 Step1 空间准入门控拦截：{reason}。"
            f"建议检查数据源坐标顺序（需为 [经度, 纬度]）并确认处于 WGS84 合法范围后重新提交。{disclaimer}"
        )

    m = record['metrics']
    p = record['params']
    hit_items = [o for o in record.get('overlaps', []) if o['overlap_area_m2'] > 0]
    if hit_items:
        overlap_desc = '；'.join(
            f"{o['name']}压占 {o['overlap_area_m2']:,.2f} ㎡（{o['overlap_rate']}%）"
            for o in hit_items
        )
    else:
        overlap_desc = '未与三类保护红线发生直接空间压占'

    prefix = f'{action_note}\n' if action_note else ''
    reused = record.get('reused_stages') or []
    recompute_tag = f"（局部重算命中，复用 {'+'.join(reused)}）" if reused else ''
    cross_items = record.get('cross_overlaps') or []
    cross_note = (
        '；'.join(f"{c['pair_label']} 重叠 {c['overlap_area_m2']:,.2f} ㎡" for c in cross_items)
        if cross_items
        else '三类底图在红线内无交叉重叠'
    )
    action_plan = record.get('action_plan') or {}
    est_mw = action_plan.get('estimated_total_mw', m.get('estimated_mw', 0.0))
    hint = action_plan.get('avoid_direction_hint', '')
    return (
        f"{prefix}批次 `{record['run_id']}` 预审完成{recompute_tag}：\n"
        f"- 原始红线面积：{m['original_area_m2']:,.2f} ㎡；总去重压占：{m['overlap_area_m2']:,.2f} ㎡（{m['overlap_rate']}%）。\n"
        f"- 分项冲突：{overlap_desc}；底图间重叠：{cross_note}。\n"
        f"- 可落地避让方案（外扩 {p['buffer_m']:g}m、清理 <{p['min_area_m2']:g}㎡ 碎图斑 {m['removed_slivers']} 处）："
        f"保留合规面积 {m['compliant_area_m2']:,.2f} ㎡（保留率 {m['retention_rate']}%），预估可承载光伏装机 {est_mw:.2f} MWp。\n"
        f"- 调整建议：{hint}\n"
        f"{disclaimer}"
    )


def _try_llm_polish(user_msg: str, record: Optional[Dict[str, Any]], fallback_reply: str) -> Tuple[str, str]:
    """优先检测项目内置 AI 网关服务；未配置或离线时自动降级返回确定性回复。"""
    try:
        from services.ai_gateway import ai_agent
        if not ai_agent.settings.configured:
            return fallback_reply, 'rule_engine'

        summary_ctx = {
            'run_id': record.get('run_id') if record else None,
            'status': record.get('status') if record else None,
            'params': record.get('params') if record else None,
            'metrics': record.get('metrics') if record else None,
            'overlaps': record.get('overlaps') if record else [],
        }
        messages = [
            {
                'role': 'system',
                'content': (
                    '你是 GeoAudit-Agent 用地合规预审专家。请严格依据提供的真实审计 JSON 数据，'
                    '用简明专业的中文给出诊断建议，不得编造数字，末尾必须保留“基于等面积投影估算，未含路网/地形等因子”的口径说明。'
                ),
            },
            {
                'role': 'user',
                'content': f'用户指令：{user_msg}\n真实审计结果：{json.dumps(summary_ctx, ensure_ascii=False)}',
            },
        ]
        llm_text = ai_agent.chat(messages=messages, temperature=0.2, max_tokens=400)
        if llm_text and llm_text.strip():
            return llm_text.strip(), f'ai_gateway:{ai_agent.settings.provider}'
    except Exception as exc:  # noqa: BLE001
        logger.info('GeoAudit Agent 降级为内置规则引擎：%s', exc)
    return fallback_reply, 'rule_engine'


def _parse_agent_intent(message: str, context: Dict[str, Any]) -> Dict[str, Any]:
    """内置规则意图解析器：确保无 API Key 或离线时 100% 可用。"""
    text = (message or '').strip()
    lower = text.lower()

    # 1. 回滚意图
    if any(k in text for k in ('回滚', '撤销', '恢复', '上一版', '上个版本')):
        run_match = re.search(r'(RUN-\d{8}-\d{6}-\d+)', text, re.IGNORECASE)
        return {'intent': 'rollback', 'target_run_id': run_match.group(1).upper() if run_match else None}

    # 提取数值参数（缓冲距离、最小图斑面积）
    buf_match = re.search(r'(?:外扩|避让|缓冲|buffer)[^\d]{0,8}(\d+(?:\.\d+)?)\s*(?:m|米)?', text, re.IGNORECASE)
    if not buf_match:
        buf_match = re.search(r'(\d+(?:\.\d+)?)\s*(?:m|米)', text, re.IGNORECASE)
    area_match = re.search(r'(?:最小|碎图斑|图斑|面积|min_area)[^\d]{0,8}(\d+(?:\.\d+)?)\s*(?:m2|㎡|平米|平方米)?', text, re.IGNORECASE)

    buffer_m = float(buf_match.group(1)) if buf_match else None
    min_area_m2 = float(area_match.group(1)) if area_match else None

    # 识别测试样例名
    sample_name = None
    if 'bad_axis' in lower or '轴' in text or '颠倒' in text:
        sample_name = 'bad_axis'
    elif 'bad_topo' in lower or '自相交' in text or '拓扑' in text:
        sample_name = 'bad_topo'
    elif '正常' in text or 'normal' in lower:
        sample_name = 'normal'

    # 2. 执行预审或调参重算意图
    if sample_name or any(k in text for k in ('预审', '审计', '运行', '检查', '重算', '避让', '外扩', '缓冲', '图斑')) or buffer_m is not None or min_area_m2 is not None:
        return {
            'intent': 'run',
            'sample_name': sample_name or context.get('sample_name') or '',
            'buffer_m': buffer_m,
            'min_area_m2': min_area_m2,
        }

    # 3. 异常诊断 / 解读意图
    return {'intent': 'diagnose'}


@geo_audit_bp.route('/init', methods=['GET'])
def geo_audit_init():
    """初始化接口：一次返回约束底图、样例列表、历史账本、KPI 与压占统计。"""
    constraints = _load_constraints()
    ledger = _load_ledger()
    summary = _build_dashboard_summary(ledger)

    samples = []
    for meta in SAMPLE_META:
        fc = _read_json(SEED_DIR / meta['filename'], {})
        samples.append({
            **meta,
            'geojson': fc,
        })

    return jsonify({
        'code': 200,
        'data': {
            'constraints': {
                k: {'meta': v['meta'], 'geojson': v['geojson']}
                for k, v in constraints.items()
            },
            'samples': samples,
            **summary,
        },
    })


@geo_audit_bp.route('/run', methods=['POST'])
def geo_audit_run():
    """执行 4 步空间预审，支持局部重算并记录到 ledger.json。"""
    payload = request.get_json(silent=True) or {}
    sample_name = str(payload.get('sample_name') or '').strip()
    raw_geojson = payload.get('geojson')
    project_name = str(payload.get('project_name') or '').strip()

    try:
        buffer_m = float(payload.get('buffer_m', 50))
        min_area_m2 = float(payload.get('min_area_m2', 1000))
    except (TypeError, ValueError):
        return jsonify({'code': 400, 'message': 'buffer_m 与 min_area_m2 必须为数字'}), 400

    buffer_m = max(0.0, min(buffer_m, 2000.0))
    min_area_m2 = max(0.0, min(min_area_m2, 1000000.0))

    try:
        fc, source_label = _normalize_geojson_input(raw_geojson, sample_name)
    except Exception as exc:  # noqa: BLE001
        return jsonify({'code': 400, 'message': str(exc)}), 400

    record = _run_audit_pipeline(
        fc=fc,
        source_label=source_label,
        buffer_m=buffer_m,
        min_area_m2=min_area_m2,
        project_name=project_name,
    )
    summary = _build_dashboard_summary(_load_ledger())

    return jsonify({
        'code': 200,
        'data': {
            'run': record,
            **summary,
        },
    })


@geo_audit_bp.route('/rollback/<run_id>', methods=['POST'])
def geo_audit_rollback(run_id: str):
    """将指定历史有效批次设为当前生效版本，并记录回滚日志。"""
    ledger = _load_ledger()
    target = next((r for r in ledger['runs'] if r['run_id'] == run_id), None)
    if not target:
        return jsonify({'code': 404, 'message': f'未找到批次 {run_id}'}), 404
    if target.get('status') == 'BLOCKED':
        return jsonify({'code': 400, 'message': f'批次 {run_id} 为准入拦截记录，不可作为生效版本回滚'}), 400

    prev_active = ledger.get('active_run_id')
    ledger['active_run_id'] = run_id
    ledger['rollback_history'].append({
        'timestamp': _now_str(),
        'from_run_id': prev_active,
        'to_run_id': run_id,
        'operator': 'user_or_agent',
    })
    _save_ledger(ledger)

    summary = _build_dashboard_summary(ledger)
    return jsonify({
        'code': 200,
        'message': f'已回滚至 {run_id}',
        'data': summary,
    })


@geo_audit_bp.route('/agent', methods=['POST'])
def geo_audit_agent():
    """轻量空间智能体接口：识别自然语言意图并调度确定性 GIS 逻辑。"""
    payload = request.get_json(silent=True) or {}
    message = str(payload.get('message') or '').strip()
    context = payload.get('context') or {}

    if not message:
        return jsonify({'code': 400, 'message': '请输入自然语言指令'}), 400

    ledger = _load_ledger()
    parsed = _parse_agent_intent(message, context)
    intent = parsed['intent']
    action_note = ''
    target_record = None

    if intent == 'rollback':
        valid_runs = [r for r in ledger['runs'] if r.get('status') != 'BLOCKED']
        target_id = parsed.get('target_run_id')
        if not target_id:
            active_id = ledger.get('active_run_id')
            candidates = [r for r in valid_runs if r['run_id'] != active_id]
            target_record = candidates[-1] if candidates else (valid_runs[-1] if valid_runs else None)
        else:
            target_record = next((r for r in valid_runs if r['run_id'] == target_id), None)

        if not target_record:
            return jsonify({
                'code': 200,
                'data': {
                    'intent': 'rollback',
                    'engine': 'rule_engine',
                    'reply': '当前账本中没有可供回滚的历史有效批次。',
                    **_build_dashboard_summary(ledger),
                },
            })

        prev_active = ledger.get('active_run_id')
        ledger['active_run_id'] = target_record['run_id']
        ledger['rollback_history'].append({
            'timestamp': _now_str(),
            'from_run_id': prev_active,
            'to_run_id': target_record['run_id'],
            'operator': 'geo_agent',
        })
        _save_ledger(ledger)
        action_note = f"已执行版本回滚：从 `{prev_active or '无'}` 切换回 `{target_record['run_id']}`。"

    elif intent == 'run':
        active_id = ledger.get('active_run_id')
        active_run = next((r for r in ledger['runs'] if r['run_id'] == active_id), None)

        buffer_m = parsed['buffer_m'] if parsed['buffer_m'] is not None else float(
            context.get('buffer_m', active_run['params']['buffer_m'] if active_run else 50)
        )
        min_area_m2 = parsed['min_area_m2'] if parsed['min_area_m2'] is not None else float(
            context.get('min_area_m2', active_run['params']['min_area_m2'] if active_run else 1000)
        )

        sample_name = parsed.get('sample_name') or ''
        raw_geojson = context.get('geojson')

        if not sample_name and not raw_geojson:
            if active_run and active_run.get('layers', {}).get('original'):
                raw_geojson = active_run['layers']['original']
            else:
                sample_name = 'normal'

        fc, source_label = _normalize_geojson_input(raw_geojson, sample_name)
        target_record = _run_audit_pipeline(
            fc=fc,
            source_label=source_label,
            buffer_m=buffer_m,
            min_area_m2=min_area_m2,
        )
        action_note = f"已根据指令调度预审流程（来源：{source_label}，避让缓冲 {buffer_m:g}m，最小图斑 {min_area_m2:g}㎡）。"

    else:
        active_id = ledger.get('active_run_id')
        target_record = next((r for r in ledger['runs'] if r['run_id'] == active_id), None)
        if not target_record and ledger['runs']:
            target_record = ledger['runs'][-1]
        action_note = '已调取最新审计账本记录进行诊断：'

    fallback_reply = _generate_diagnostic_reply(target_record, action_note)
    reply_text, engine = _try_llm_polish(message, target_record, fallback_reply)
    summary = _build_dashboard_summary(_load_ledger())

    return jsonify({
        'code': 200,
        'data': {
            'intent': intent,
            'engine': engine,
            'reply': reply_text,
            'run': target_record,
            **summary,
        },
    })


@geo_audit_bp.route('/simulate', methods=['POST'])
def geo_audit_simulate():
    """多梯度避让缓冲模拟（只读试算，不污染 ledger.json 与当前生效版本）。"""
    payload = request.get_json(silent=True) or {}
    raw_geojson = payload.get('geojson')
    sample_name = str(payload.get('sample_name') or '').strip()
    run_id = str(payload.get('run_id') or '').strip()
    buffers = payload.get('buffers') or [0, 50, 100, 150, 200]

    try:
        min_area_m2 = float(payload.get('min_area_m2', 1000))
    except (TypeError, ValueError):
        return jsonify({'code': 400, 'message': 'min_area_m2 必须为数字'}), 400
    min_area_m2 = max(0.0, min(min_area_m2, 1000000.0))

    if not raw_geojson and not sample_name and run_id:
        ledger = _load_ledger()
        target = next((r for r in ledger['runs'] if r['run_id'] == run_id), None)
        if target and target.get('layers', {}).get('original'):
            raw_geojson = target['layers']['original']

    try:
        fc, _ = _normalize_geojson_input(raw_geojson, sample_name)
    except Exception as exc:  # noqa: BLE001
        return jsonify({'code': 400, 'message': str(exc)}), 400

    ok_s1, msg_s1, raw_geoms, _ = _step1_validate_coordinates(fc)
    if not ok_s1:
        return jsonify({'code': 400, 'message': msg_s1}), 400

    merged_wgs84 = unary_union(raw_geoms)
    if not merged_wgs84.is_valid:
        merged_wgs84 = _extract_polygonal(make_valid(merged_wgs84))
    if merged_wgs84 is None or merged_wgs84.is_empty:
        return jsonify({'code': 400, 'message': '几何拓扑无效，无法进行多梯度模拟'}), 400

    project_proj = _project_geom(merged_wgs84, TO_ALBERS)
    original_area_m2 = float(project_proj.area)
    if original_area_m2 <= 0.01:
        return jsonify({'code': 400, 'message': '红线面积过小，无法模拟'}), 400

    constraints = _load_constraints()
    results = []
    for raw_b in buffers[:10]:
        b = max(0.0, min(float(raw_b), 2000.0))
        avoid_zones = []
        for bundle in constraints.values():
            for c_geom_proj, _props in bundle['proj_geoms']:
                avoid_zones.append(c_geom_proj.buffer(b) if b > 0 else c_geom_proj)
        avoid_union = unary_union(avoid_zones) if avoid_zones else None
        diff_poly = _extract_polygonal(project_proj.difference(avoid_union) if avoid_union else project_proj)
        kept_area = 0.0
        parcel_cnt = 0
        if diff_poly is not None and not diff_poly.is_empty:
            polys = [diff_poly] if isinstance(diff_poly, Polygon) else list(diff_poly.geoms)
            for p in polys:
                if p.area >= min_area_m2:
                    kept_area += float(p.area)
                    parcel_cnt += 1
        rate = round((kept_area / original_area_m2 * 100.0) if original_area_m2 > 0 else 0.0, 2)
        results.append({
            'buffer_m': b,
            'buffer': f'{b:g}m',
            'rate': rate,
            'compliant_area_m2': round(kept_area, 2),
            'estimated_mw': round(kept_area * PV_MW_PER_M2, 2),
            'parcel_count': parcel_cnt,
        })

    return jsonify({'code': 200, 'data': {'points': results}})


@geo_audit_bp.route('/export/<run_id>', methods=['GET'])
def geo_audit_export(run_id: str):
    """导出指定批次的预审统计台账 CSV 或避让后合规红线 GeoJSON。"""
    export_type = (request.args.get('type') or 'csv').lower()
    ledger = _load_ledger()
    record = next((r for r in ledger['runs'] if r['run_id'] == run_id), None)
    if not record:
        return jsonify({'code': 404, 'message': f'未找到批次 {run_id}'}), 404

    if export_type == 'geojson':
        compliant_fc = record.get('layers', {}).get('compliant') or {
            'type': 'FeatureCollection',
            'features': [],
        }
        body = json.dumps(compliant_fc, ensure_ascii=False, indent=2)
        return Response(
            body,
            mimetype='application/geo+json; charset=utf-8',
            headers={'Content-Disposition': f'attachment; filename="{run_id}_compliant.geojson"'},
        )

    # 默认导出 CSV 台账（UTF-8 with BOM 方便 Excel 打开）
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow([
        '批次编号', '时间', '项目名称', '输入哈希', '底图版本', '状态',
        '避让缓冲(m)', '最小图斑(㎡)', '原始面积(㎡)', '总压占面积(㎡)',
        '压占比例(%)', '合规面积(㎡)', '面积保留率(%)', '预估装机(MWp)',
        '清理碎图斑数', '总耗时(ms)',
    ])
    m = record['metrics']
    p = record['params']
    cv = record.get('constraints_version') or {}
    t_ms = (record.get('timing_ms') or {}).get('total', '')
    writer.writerow([
        record['run_id'],
        record['timestamp'],
        record['project_name'],
        record['input_hash'],
        f"{cv.get('version_tag', '')} ({cv.get('bundle_hash', '')})",
        record['status'],
        p['buffer_m'],
        p['min_area_m2'],
        m['original_area_m2'],
        m['overlap_area_m2'],
        m['overlap_rate'],
        m['compliant_area_m2'],
        m['retention_rate'],
        m.get('estimated_mw', 0.0),
        m['removed_slivers'],
        t_ms,
    ])
    writer.writerow([])
    writer.writerow(['约束图层', '管控等级', '压占面积(㎡)', '压占比例(%)', '冲突图斑数', '涉及地类'])
    for item in record.get('overlaps', []):
        writer.writerow([
            item['name'],
            item['level'],
            item['overlap_area_m2'],
            item['overlap_rate'],
            item['patch_count'],
            '、'.join(item.get('land_classes', [])) or '无',
        ])
    if record.get('cross_overlaps'):
        writer.writerow([])
        writer.writerow(['底图交叉冲突组合', '交叉面积(㎡)', '占红线比例(%)', '说明'])
        for c in record['cross_overlaps']:
            writer.writerow([c['pair_label'], c['overlap_area_m2'], c['overlap_rate'], c['note']])

    csv_bytes = ('\ufeff' + buf.getvalue()).encode('utf-8')
    return Response(
        csv_bytes,
        mimetype='text/csv; charset=utf-8',
        headers={'Content-Disposition': f'attachment; filename="{run_id}_audit_report.csv"'},
    )
