"""Auditable overlay partitions, area accounting and geometric PV array packing."""
from __future__ import annotations
import math
import itertools
import time
import numpy as np
import shapely
from shapely.geometry import shape, mapping, Polygon, MultiPolygon
from shapely.ops import unary_union
from shapely.affinity import rotate

VERSION = 'PV-GEOMETRY-3.0'


def analyze(run, core):
    project = unary_union([core._project_geom(shape(f['geometry']), core.TO_ALBERS) for f in run['layers']['original']['features']])
    kept = unary_union([core._project_geom(shape(f['geometry']), core.TO_ALBERS) for f in run['layers']['compliant']['features']])
    layers = []
    for key,bundle in run['constraints_snapshot'].items():
        geom=unary_union([core._project_geom(shape(f['geometry']),core.TO_ALBERS) for f in bundle['geojson']['features']])
        layers.append((key,bundle['meta']['name'],geom.intersection(project)))
    conflict_features=[]
    for mask in range(1,1<<len(layers)):
        selected=[layers[i] for i in range(len(layers)) if mask & (1<<i)]
        geom=project
        for i,(_,_,layer) in enumerate(layers):
            geom=geom.intersection(layer) if mask & (1<<i) else geom.difference(layer)
        geom=core._extract_polygonal(geom)
        if geom is not None and not geom.is_empty and geom.area>.01:
            conflict_features.append(dict(type='Feature',geometry=mapping(core._project_geom(geom,core.TO_WGS84)),properties=dict(
                categories=[x[0] for x in selected],name=' ∩ '.join(x[1] for x in selected),depth=len(selected),area_m2=round(geom.area,2))))
    direct=unary_union([x[2] for x in layers])
    avoid=unary_union([core._project_geom(shape(f['geometry']),core.TO_ALBERS).buffer(run['params']['buffer_m']) for v in run['constraints_snapshot'].values() for f in v['geojson']['features']])
    available=project.difference(avoid)
    direct_area=project.intersection(direct).area
    buffered_area=project.intersection(avoid).area-direct_area
    slivers=max(0,available.area-kept.area)
    residual=project.area-direct_area-buffered_area-slivers-kept.area
    if abs(residual)>max(.1,project.area*1e-8):
        raise ValueError('面积收支校核失败，本次结果不能提交复核')
    run['area_budget']=dict(original_m2=round(project.area,2),direct_overlap_m2=round(direct_area,2),buffer_loss_m2=round(buffered_area,2),sliver_loss_m2=round(slivers,2),retained_m2=round(kept.area,2),residual_m2=round(residual,6),tolerance_m2=max(.1,round(project.area*1e-8,6)))
    run['layers']['conflicts']=dict(type='FeatureCollection',features=conflict_features)
    features=run['layers']['compliant']['features']
    areas=[f['properties']['area_m2'] for f in features]
    total=sum(areas)
    run['geometry_metrics']=dict(parcel_count=len(areas),largest_patch_m2=max(areas,default=0),largest_patch_share=round(max(areas,default=0)/total*100,2) if total else 0,
        effective_mesh_m2=round(sum(a*a for a in areas)/total,2) if total else 0,multi_constraint_m2=round(sum(f['properties']['area_m2'] for f in conflict_features if f['properties']['depth']>1),2))
    run['algorithm_version']=VERSION
    return run


def design(run, params, core):
    """Discrete orientation/offset search, exact containment of each array table.

    Every 8 rows reserve a 4 m cross aisle. Table uses 48 x 550 W modules
    (2 portrait rows, 24 columns). Pitch includes winter-solstice noon shading.
    """
    start=time.perf_counter()
    tilt=float(params.get('tilt',25)); setback=float(params.get('setback',5))
    if not math.isfinite(tilt) or not 5<=tilt<=45 or not math.isfinite(setback) or not 0<=setback<=50:
        raise ValueError('组件倾角需为 5～45°，边界退距需为 0～50m')
    fc=run['layers']['compliant']
    if not fc['features']:
        raise ValueError('没有可用于阵列排布的保留地块')
    land=unary_union([core._project_geom(shape(f['geometry']),core.TO_ALBERS) for f in fc['features']])
    latitude=core._project_geom(land.centroid,core.TO_WGS84).y
    altitude=90-abs(latitude+23.44)
    if altitude<=5:
        raise ValueError('当前纬度不适用于本冬至正午遮阴模型')
    width=24*1.134+23*.02; inclined_depth=2*2.278+.02
    depth=inclined_depth*math.cos(math.radians(tilt))
    shadow=inclined_depth*math.sin(math.radians(tilt))/math.tan(math.radians(altitude))
    pitch=depth+max(2,shadow); pitch_x=width+1.5
    usable=land.buffer(-setback)
    tables=[]; alternatives=[]
    if not usable.is_empty:
        best_count=-1
        origin=usable.centroid
        for angle in (-10,0,10):
            # These are measured in the Albers projected axes; do not claim true south.
            rotated=rotate(usable,-angle,origin=origin)
            minx,miny,maxx,maxy=rotated.bounds
            candidate_count=int((maxx-minx)/pitch_x+2)*int((maxy-miny)/pitch+2)
            if candidate_count>150000:
                raise ValueError('单个排布任务候选格网超过 15 万，请拆分项目红线后计算')
            shapely.prepare(rotated)
            for offset in (0,.5):
                xs=np.arange(minx+offset*pitch_x,maxx-width+.001,pitch_x)
                ys=np.arange(miny+offset*pitch,maxy-depth+.001,pitch)
                xx,yy=np.meshgrid(xs,ys)
                # Full extra aisle after each block of eight rows.
                yy=yy+np.floor(np.arange(len(ys))[:,None]/8)*4
                boxes=shapely.box(xx.ravel(),yy.ravel(),xx.ravel()+width,yy.ravel()+depth)
                inside=shapely.covers(rotated,boxes)
                selected=boxes[inside]
                alternatives.append(dict(angle=angle,offset=offset,table_count=len(selected)))
                if len(selected)>best_count:
                    best_count=len(selected);tables=[rotate(b,angle,origin=origin) for b in selected];chosen=dict(angle=angle,offset=offset)
    if not tables:
        chosen=dict(angle=0,offset=0)
    # Group by feature count only for transport; every table stays an exact polygon.
    features=[]
    for index,table in enumerate(tables):
        features.append(dict(type='Feature',geometry=mapping(core._project_geom(table,core.TO_WGS84)),properties=dict(table_id=index+1,modules=48,capacity_kwp=26.4)))
    return dict(version='PV-PACK-1.0',params=dict(tilt=tilt,setback=setback),module=dict(width_m=1.134,length_m=2.278,power_wp=550),table=dict(columns=24,rows=2,width_m=round(width,3),depth_m=round(depth,3),power_kwp=26.4),
        row_pitch_m=round(pitch,3),shadow_gap_m=round(max(2,shadow),3),cross_aisle_m=4,cross_aisle_every_rows=8,
        winter_noon_altitude_deg=round(altitude,2),latitude=round(latitude,5),orientation_frame='WGS84 Albers 投影格网北',chosen=chosen,search=alternatives,
        table_count=len(tables),module_count=len(tables)*48,capacity_mwp=round(len(tables)*.0264,4),footprint_m2=round(sum(t.area for t in tables),2),elapsed_ms=round((time.perf_counter()-start)*1000),
        assumptions=['仅二维平地几何排布；未使用 DEM、地基和并网数据','行距采用冬至正午遮阴条件，不等同于全年逐时遮阴分析','方向相对 Albers 投影格网，尚未进行真北子午线收敛角修正','跨行检修通道每八行增加四米，桌间预留 1.5 米'],layer=dict(type='FeatureCollection',features=features))
