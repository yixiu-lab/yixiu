"""Photovoltaic internal review. Deterministic tools, persistent evidence and GIS Agent."""
from __future__ import annotations

import copy
import hashlib
import csv
import html
import io
import json
import math
import re
import sqlite3
import threading
import uuid
import zipfile
from contextlib import contextmanager
from pathlib import Path

from flask import Blueprint, g, jsonify, request, Response
from pyproj import CRS, Transformer
from shapely.geometry import shape, mapping
from shapely.ops import unary_union
from shapely.validation import make_valid, explain_validity
from routes import geo_audit as core

workflow_bp = Blueprint('pv_workflow', __name__)
RULE_VERSION = 'PV-REVIEW-3.0'
LOCK = threading.RLock()
DEMO_COVERAGE = [114.33, 30.46, 114.43, 30.55]


@contextmanager
def db():
    core.GEO_DATA_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(core.GEO_DATA_DIR / 'workflow.db', timeout=30)
    conn.row_factory = sqlite3.Row
    conn.executescript('''
      CREATE TABLE IF NOT EXISTS projects(id TEXT PRIMARY KEY, owner TEXT, name TEXT, payload TEXT);
      CREATE TABLE IF NOT EXISTS revisions(id TEXT PRIMARY KEY, project_id TEXT, payload TEXT);
      CREATE TABLE IF NOT EXISTS events(id TEXT PRIMARY KEY, owner TEXT, project_id TEXT, payload TEXT);
      CREATE TABLE IF NOT EXISTS preferences(owner TEXT PRIMARY KEY, payload TEXT);
      CREATE TABLE IF NOT EXISTS agent_plans(id TEXT PRIMARY KEY, owner TEXT, payload TEXT, result TEXT);
      CREATE TABLE IF NOT EXISTS remote_jobs(id TEXT PRIMARY KEY, project_id TEXT, payload TEXT);
    ''')
    try:
        with conn:
            yield conn
    finally:
        conn.close()


def dump(obj):
    return json.dumps(obj, ensure_ascii=False, allow_nan=False)


def ok(data):
    return jsonify(code=200, data=data)


@workflow_bp.before_request
def authenticate():
    if request.method == 'OPTIONS':
        return None
    if request.method in ('POST','PUT') and not isinstance(request.get_json(silent=True),dict):
        return jsonify(code=400,message='请求内容必须为 JSON 对象'),400
    from utils import decode_token
    from routes.yixiu import _db
    token = request.headers.get('Authorization', '').removeprefix('Bearer ').strip()
    claims = decode_token(token) if token else None
    if not isinstance(claims, dict) or not claims.get('user_id'):
        return jsonify(code=401, message='请登录后使用光伏预审工作台'), 401
    with _db() as conn:
        row = conn.execute('SELECT account,name,status FROM yixiu_users WHERE id=?', (claims['user_id'],)).fetchone()
    if not row or row['status'] != 'active':
        return jsonify(code=401, message='账号不可用'), 401
    g.owner, g.actor = claims['user_id'], dict(row)


@workflow_bp.errorhandler(ValueError)
def invalid(exc):
    return jsonify(code=400, message=str(exc)), 400


def project(conn, project_id):
    row = conn.execute('SELECT * FROM projects WHERE id=? AND owner=?', (project_id, g.owner)).fetchone()
    if not row:
        raise ValueError('项目不存在或无访问权限')
    return json.loads(row['payload'])


def revision(conn, run_id):
    row = conn.execute('SELECT * FROM revisions WHERE id=?', (run_id,)).fetchone()
    if not row:
        raise ValueError('方案不存在')
    project(conn, row['project_id'])
    return json.loads(row['payload'])


def save_revision(conn, run):
    conn.execute('INSERT OR REPLACE INTO revisions VALUES (?,?,?)', (run['run_id'], run['project_id'], dump(run)))


def event(conn, pid, action, detail):
    item = dict(id=uuid.uuid4().hex, project_id=pid, timestamp=core._now_str(), actor=g.actor['name'], action=action, detail=detail)
    conn.execute('INSERT INTO events VALUES (?,?,?,?)', (item['id'], g.owner, pid, dump(item)))
    return item


def number(value, lo, hi, label):
    if isinstance(value,bool):
        raise ValueError(label+'不能为布尔值')
    try:
        v = float(value)
    except (TypeError, ValueError):
        raise ValueError(label + '必须为数字')
    if not math.isfinite(v) or not lo <= v <= hi:
        raise ValueError(f'{label}必须在 {lo}～{hi} 之间')
    return v


def validate(data):
    if not isinstance(data,dict):
        raise ValueError('请求必须为 JSON 对象')
    if data.get('geojson') is not None:
        raw_input=data['geojson']
        if not isinstance(raw_input,dict):
            raise ValueError('GeoJSON 必须为对象')
        if raw_input.get('type')=='FeatureCollection' and (not isinstance(raw_input.get('features'),list) or not raw_input['features']):
            raise ValueError('FeatureCollection.features 必须为非空数组')
    fc, source = core._normalize_geojson_input(data.get('geojson'), data.get('sample_name', ''))
    raw = copy.deepcopy(fc)
    if len(list(core._iter_coords([f.get('geometry',{}).get('coordinates',[]) for f in fc['features'] if isinstance(f,dict)])))>150000:
        raise ValueError('单次最多 15 万个顶点，请分批提交')
    if len(fc['features']) > 2000 or len(dump(fc)) > 6_000_000:
        raise ValueError('单次最多 2000 个面要素、6 MB GeoJSON，请分批处理')
    try:
        crs = CRS.from_user_input(data.get('source_crs') or 'EPSG:4326')
    except Exception:
        raise ValueError('无法识别源坐标系，请输入有效 EPSG 编号或投影定义')
    transformer = Transformer.from_crs(crs, core.WGS84_CRS, always_xy=True)
    issues, repaired = [], []
    for i, feat in enumerate(fc['features']):
        try:
            geom = feat.get('geometry') or {}
            if geom.get('type') not in ('Polygon', 'MultiPolygon'):
                raise ValueError('仅支持 Polygon / MultiPolygon')
            def convert(coords):
                if not isinstance(coords, (list, tuple)) or not coords:
                    raise ValueError('坐标结构为空')
                if isinstance(coords[0], (int, float)):
                    x, y = float(coords[0]), float(coords[1])
                    if data.get('swap_axes'):
                        x, y = y, x
                    x, y = transformer.transform(x, y, errcheck=True)
                    if not (math.isfinite(x) and math.isfinite(y) and -180 <= x <= 180 and -90 <= y <= 90):
                        raise ValueError('坐标越界，请检查源坐标系或经纬度轴顺序')
                    return [x, y]
                return [convert(c) for c in coords]
            geom['coordinates'] = convert(geom['coordinates'])
            polygons = [geom['coordinates']] if geom['type'] == 'Polygon' else geom['coordinates']
            for rings in polygons:
                for ring in rings:
                    if len(ring) < 3:
                        raise ValueError('多边形环至少需要三个顶点')
                    if ring[0] != ring[-1]:
                        ring.append(ring[0][:])
                        issues.append(dict(feature=i + 1, kind='repair', message='未闭合环已生成闭合预览'))
            obj = shape(geom)
            if not obj.is_valid:
                reason=explain_validity(obj).replace('Self-intersection','自相交位置').replace('Ring Self-intersection','环自相交位置').replace('Hole lies outside shell','孔洞超出外环')
                issues.append(dict(feature=i + 1, kind='repair', message=reason))
                obj = core._extract_polygonal(make_valid(obj))
            if obj is None or obj.is_empty or obj.area <= 0:
                raise ValueError('修复后没有有效面要素')
            repaired.append(dict(type='Feature', properties=feat.get('properties') or {}, geometry=mapping(obj)))
        except Exception as exc:
            issues.append(dict(feature=i + 1, kind='error', message=str(exc), location=None))
    if crs != core.WGS84_CRS or data.get('swap_axes'):
        issues.append(dict(feature=0, kind='repair', message=f'按用户指定的 {crs.to_string()} 转换为 WGS84' + ('，已交换坐标轴' if data.get('swap_axes') else '')))
    normalized = dict(type='FeatureCollection', features=repaired, name=fc.get('name', '光伏拟建红线'))
    passed = not any(x['kind'] == 'error' for x in issues) and bool(repaired)
    if passed:
        passed, msg, _, _ = core._step1_validate_coordinates(normalized)
        if not passed:
            issues.append(dict(feature=0, kind='error', message=msg))
        else:
            bounds = unary_union([shape(f['geometry']) for f in normalized['features']]).bounds
            west,south,east,north = DEMO_COVERAGE
            if bounds[0]<west or bounds[1]<south or bounds[2]>east or bounds[3]>north:
                passed=False
                issues.append(dict(feature=0,kind='error',message='红线超出演示底图覆盖范围（武汉测试区域），不能将未覆盖区域判作无压占。请使用覆盖区域内的数据。'))
    return dict(passed=passed, requires_confirmation=any(x['kind'] == 'repair' for x in issues), issues=issues,
                original=raw, normalized=normalized, source=source, input_hash=core._compute_hash(raw),
                normalized_hash=core._compute_hash(normalized), source_crs=crs.to_string(), swap_axes=bool(data.get('swap_axes')))


def execute(data):
    pid = data.get('project_id')
    with db() as conn:
        p = project(conn, pid)
    if p.get('case_id'):
        raise ValueError('该项目采用真实遥感案例，不能套用武汉演示约束；请使用影像研判工作区')
    if data.get('parent_run_id'):
        with db() as conn:
            parent = revision(conn, data['parent_run_id'])
            if parent['project_id'] != pid:
                raise ValueError('父方案必须属于当前项目')
    check = validate(data)
    if not check['passed']:
        with db() as conn:
            event(conn, pid, '质检拦截', dump(check['issues']))
        return dict(validation=check, blocked=True)
    if check['requires_confirmation'] and data.get('confirmed_hash') != check['normalized_hash']:
        raise ValueError('请先查看修复预览并确认，修复确认必须与当前数据一致')
    buffer_m = number(data.get('buffer_m', 50), 0, 2000, '缓冲距离')
    min_area = number(data.get('min_area_m2', 1000), 0, 1_000_000, '最小图斑面积')
    density = number(data.get('density_mw_ha', 1), .01, 5, '装机经验系数')
    with LOCK:
        ledger = core._load_ledger()
        previous = ledger.get('active_run_id')
        run = core._run_audit_pipeline(check['normalized'], check['source'], buffer_m, min_area, p['name'])
        ledger = core._load_ledger()
        ledger['active_run_id'] = previous
        core._save_ledger(ledger)
        run = copy.deepcopy(run)
    run.update(project_id=pid, input_validation=check, rule_version=RULE_VERSION,
               actor=g.actor['name'], review_status='draft', review_history=[],
               constraints_snapshot={k:dict(meta=v['meta'], geojson=v['geojson']) for k,v in core._load_constraints().items()},
               density_mw_ha=density, parent_run_id=data.get('parent_run_id', ''),
               target_mw=p.get('target_mw', 0), data_mode='演示约束数据')
    for feat in run['layers']['compliant']['features']:
        feat['properties']['estimated_mw'] = round(feat['properties']['area_m2'] / 10000 * density, 3)
    run['metrics']['estimated_mw'] = round(run['metrics']['compliant_area_m2'] / 10000 * density, 3)
    run['action_plan']['estimated_total_mw'] = run['metrics']['estimated_mw']
    run['action_plan']['pv_density_note'] = f'按 {density} MWp/公顷估算，未含坡度、路网、并网与方阵设计'
    run['action_plan']['recommendations'] = [s for s in run['action_plan']['recommendations'] if '1.0 MWp' not in s]
    run['action_plan']['recommendations'].append(f"按 {density} MWp/公顷估算容量 {run['metrics']['estimated_mw']} MWp；未含地形、路网、并网和方阵设计。")
    run['steps'][-1]['message'] = f"避让 {buffer_m}m 后保留 {run['metrics']['compliant_area_m2']}㎡，清理 {run['metrics']['removed_slivers']} 个碎图斑。"
    run['logs'][-1] = run['steps'][-1]['message']
    from services.pv_analysis import analyze
    analyze(run,core)
    with db() as conn:
        save_revision(conn, run)
        event(conn, pid, '生成候选方案', run['run_id'])
    return dict(run=run, validation=check)


@workflow_bp.post('/design/<run_id>')
def design_route(run_id):
    return ok(design_data(run_id,request.get_json() or {}))


def design_data(run_id,params):
    from services.pv_analysis import design
    with LOCK,db() as conn:
        run=revision(conn,run_id)
        if run['review_status']!='draft':
            raise ValueError('已提交的方案证据已冻结，请先创建修改副本')
        run['design']=design(run,params,core)
        run['design']['created_at']=core._now_str()
        save_revision(conn,run)
        event(conn,run['project_id'],'阵列排布',run_id+' · '+str(run['design']['table_count'])+' 桌')
    return run


@workflow_bp.get('/workspace')
def workspace():
    with db() as conn:
        projects = [json.loads(r[0]) for r in conn.execute('SELECT payload FROM projects WHERE owner=? ORDER BY rowid DESC', (g.owner,))]
        runs = []
        for row in conn.execute('SELECT r.payload FROM revisions r JOIN projects p ON p.id=r.project_id WHERE p.owner=? ORDER BY r.rowid DESC', (g.owner,)):
            runs.append(json.loads(row[0]))
        events = [{**json.loads(r[0]),'project_id':r[1]} for r in conn.execute('SELECT payload,project_id FROM events WHERE owner=? ORDER BY rowid DESC LIMIT 200', (g.owner,))]
        pref = conn.execute('SELECT payload FROM preferences WHERE owner=?', (g.owner,)).fetchone()
        remote_jobs=[json.loads(row[0]) for row in conn.execute('SELECT r.payload FROM remote_jobs r JOIN projects p ON p.id=r.project_id WHERE p.owner=? ORDER BY r.rowid DESC',(g.owner,))]
    constraints = {k:dict(meta=v['meta'], geojson=v['geojson']) for k,v in core._load_constraints().items()}
    samples = [dict(**s, geojson=core._read_json(core.SEED_DIR / s['filename'])) for s in core.SAMPLE_META]
    return ok(dict(projects=projects, runs=runs, remote_jobs=remote_jobs, events=events, preferences=json.loads(pref[0]) if pref else {},
                   constraints=constraints, samples=samples, rule_version=RULE_VERSION, constraints_version=core._get_constraints_version(),
                   data_source=dict(mode='demo',source='代码生成的武汉测试底图',coverage_bbox=DEMO_COVERAGE,crs='EPSG:4326')))


@workflow_bp.post('/projects')
def create_project():
    data = request.get_json() or {}
    name = str(data.get('name', '')).strip()
    if not name or len(name) > 100:
        raise ValueError('项目名称需为 1～100 字')
    p = dict(id='PV-' + uuid.uuid4().hex[:10], name=name, location=str(data.get('location', ''))[:100],
             target_mw=number(data.get('target_mw', 0), 0, 100000, '目标装机容量'),
             created_at=core._now_str(), active_run_id=None)
    if data.get('case_id')=='tiangang':p['case_id']='tiangang'
    with db() as conn:
        conn.execute('INSERT INTO projects VALUES (?,?,?,?)', (p['id'], g.owner, name, dump(p)))
        event(conn, p['id'], '创建光伏项目', name)
    return ok(p)


@workflow_bp.post('/validate')
def validate_route():
    try:
        return ok(validate(request.get_json() or {}))
    except Exception as exc:
        raise ValueError(str(exc))


@workflow_bp.post('/run')
def run_route():
    return ok(execute(request.get_json() or {}))


@workflow_bp.post('/compare')
def compare():
    return ok(compare_data(request.get_json() or {}))


def compare_data(data):
    buffers, areas = data.get('buffers', [0,50,100]), data.get('areas', [1000,3000])
    if not isinstance(buffers, list) or not isinstance(areas, list) or not 1 <= len(buffers)*len(areas) <= 12:
        raise ValueError('一次比选需为 1～12 个参数组合')
    # Preflight all combinations before creating any revisions.
    for b in buffers:
        number(b,0,2000,'缓冲距离')
    for a in areas:
        number(a,0,1_000_000,'最小图斑面积')
    if len(buffers) > 12 or len(areas) > 12:
        raise ValueError('参数组合过多')
    results=[]
    for b in dict.fromkeys(buffers):
        for a in dict.fromkeys(areas):
            result=execute({**data, 'buffer_m':b,'min_area_m2':a})
            if result.get('blocked'):
                return result
            results.append(result['run'])
    return dict(runs=results)


@workflow_bp.post('/review/<run_id>')
def review(run_id):
    data=request.get_json() or {}
    action=data.get('action')
    transitions={'submit':('draft','pending'), 'return':('pending','returned'), 'approve':('pending','approved'), 'archive':('approved','archived')}
    if action not in transitions:
        raise ValueError('无效复核动作')
    note=str(data.get('note','')).strip()
    if not note:
        raise ValueError('请填写方案选择理由或复核意见')
    with LOCK, db() as conn:
        run=revision(conn,run_id)
        src,dst=transitions[action]
        if run['review_status'] != src:
            raise ValueError('方案状态已变化，请刷新后重试')
        if action=='submit' and (run['status']=='BLOCKED' or run['metrics']['compliant_area_m2']<=0):
            raise ValueError('没有有效候选用地，不能提交复核')
        run['review_status']=dst
        run['review_history'].append(event(conn,run['project_id'], '复核：'+dst,note))
        save_revision(conn,run)
    return ok(run)


@workflow_bp.post('/activate/<run_id>')
def activate(run_id):
    return ok(activate_data(run_id,request.get_json() or {}))


def activate_data(run_id,data):
    if data.get('confirmed') is not True:
        raise ValueError('请确认生效或回滚操作')
    with LOCK, db() as conn:
        run=revision(conn,run_id)
        if run['review_status'] not in ('approved','archived'):
            raise ValueError('仅通过内部复核的方案可以生效或回滚')
        p=project(conn,run['project_id'])
        old=p.get('active_run_id')
        p['active_run_id']=run_id
        conn.execute('UPDATE projects SET payload=? WHERE id=?',(dump(p),p['id']))
        event(conn,p['id'],'切换生效方案',f'{old or "无"} → {run_id}')
    return p


@workflow_bp.put('/preferences')
def preferences():
    data=request.get_json() or {}
    allowed=('organization','position','region','defaultBufferM','defaultMinAreaM2','basemap','density','favorites','notifications')
    data={k:v for k,v in data.items() if k in allowed}
    number(data.get('defaultBufferM',50),0,2000,'默认缓冲')
    number(data.get('defaultMinAreaM2',1000),0,1_000_000,'默认阈值')
    number(data.get('density',1),.01,5,'装机经验系数')
    if len(dump(data))>20000:
        raise ValueError('个人设置内容过大')
    with db() as conn:
        conn.execute('INSERT OR REPLACE INTO preferences VALUES (?,?)',(g.owner,dump(data)))
        event(conn,'','保存个人偏好','个人默认参数及资料已保存')
    return ok(data)


@workflow_bp.get('/export/<run_id>/<kind>')
def export(run_id,kind):
    with db() as conn:
        run=revision(conn,run_id)
        p=project(conn,run['project_id'])
        events=[json.loads(r[0]) for r in conn.execute('SELECT payload FROM events WHERE project_id=? ORDER BY rowid',(p['id'],))]
    from services.pv_cartography import thematic_svg,report
    if kind in ('map','layout'):
        if kind=='layout' and not run.get('design'):
            raise ValueError('请先计算阵列排布')
        return Response(thematic_svg(run,core,kind=='layout'),mimetype='image/svg+xml',headers={'Content-Disposition':f'attachment; filename="{run_id}_{kind}.svg"'})
    if kind=='arrays':
        if not run.get('design'):
            raise ValueError('请先计算阵列排布')
        return Response(dump(run['design']['layer']),mimetype='application/geo+json',headers={'Content-Disposition':f'attachment; filename="{run_id}_arrays.geojson"'})
    if kind=='geojson':
        return Response(dump(run['layers']['compliant']),mimetype='application/geo+json',headers={'Content-Disposition':f'attachment; filename="{run_id}.geojson"'})
    csvbuf=io.StringIO()
    writer=csv.writer(csvbuf)
    writer.writerow(['批次','项目','状态','缓冲(m)','最小图斑(㎡)','原始面积(㎡)','压占去重(㎡)','保留(㎡)','保留率(%)','面积经验容量(MWp,非阵列结果)','阵列几何容量(MWp)','阵列桌数','组件块数','新增缓冲损失(㎡)','碎片清理损失(㎡)','面积收支残差(㎡)','多重约束交叠(㎡)'])
    m=run['metrics']
    d=run.get('design',{});b=run.get('area_budget',{});gm=run.get('geometry_metrics',{})
    writer.writerow([run_id,p['name'],run['review_status'],run['params']['buffer_m'],run['params']['min_area_m2'],m['original_area_m2'],m['overlap_area_m2'],m['compliant_area_m2'],m['retention_rate'],m['estimated_mw'],d.get('capacity_mwp','未计算'),d.get('table_count','未计算'),d.get('module_count','未计算'),b.get('buffer_loss_m2','未记录'),b.get('sliver_loss_m2','未记录'),b.get('residual_m2','未记录'),gm.get('multi_constraint_m2','未记录')])
    if kind=='csv':
        return Response('\ufeff'+csvbuf.getvalue(),mimetype='text/csv',headers={'Content-Disposition':f'attachment; filename="{run_id}.csv"'})
    if kind != 'bundle':
        raise ValueError('不支持的导出格式')
    body=report(run,p,events)
    buf=io.BytesIO()
    with zipfile.ZipFile(buf,'w',zipfile.ZIP_DEFLATED) as z:
        z.writestr('report.html',body)
        z.writestr('evidence.json',dump(dict(project=p,run=run,events=events)))
        z.writestr('statistics.csv','\ufeff'+csvbuf.getvalue())
        z.writestr('map.svg',thematic_svg(run,core))
        if run.get('design'):
            z.writestr('layout.svg',thematic_svg(run,core,True))
            z.writestr('arrays.geojson',dump(run['design']['layer']))
        for name,layer in run['layers'].items():
            z.writestr(name+'.geojson',dump(layer))
        z.writestr('submitted.geojson',dump(run['input_validation']['original']))
        for name,bundle in run['constraints_snapshot'].items():
            z.writestr('constraints/'+name+'.geojson',dump(bundle['geojson']))
        manifest={name:hashlib.sha256(z.read(name)).hexdigest() for name in z.namelist()}
        z.writestr('manifest-sha256.json',dump(manifest))
    return Response(buf.getvalue(),mimetype='application/zip',headers={'Content-Disposition':f'attachment; filename="{run_id}_evidence.zip"'})


@workflow_bp.post('/agent')
def agent():
    data=request.get_json() or {}
    message=str(data.get('message','')).strip()
    context=data.get('context') or {}
    if data.get('plan_id'):
        with LOCK,db() as conn:
            row=conn.execute('SELECT * FROM agent_plans WHERE id=? AND owner=?',(data['plan_id'],g.owner)).fetchone()
            if not row or not data.get('confirmed'):
                raise ValueError('请先确认天工的工具执行计划')
            if row['result']:
                return ok(json.loads(row['result']))
            plan=json.loads(row['payload'])
            # Reuse exactly the same tool handlers and validation as manual controls.
            handlers={'run':execute,'compare':compare_data,'activate':lambda payload:activate_data(plan['run_id'],payload),'design':lambda payload:design_data(plan['run_id'],payload)}
            result=handlers[plan['tool']](plan['payload'])
            out=dict(reply='工具执行完成，结果已写入项目记录。',tool=plan['tool'],result=result)
            conn.execute('UPDATE agent_plans SET result=? WHERE id=?',(dump(out),row['id']))
            pid=plan.get('project_id') or plan['payload'].get('project_id')
            if not pid and plan.get('run_id'):
                pid=revision(conn,plan['run_id'])['project_id']
            event(conn,pid or '','天工工具执行',plan['tool'])
            return ok(out)
    if not message:
        raise ValueError('请输入问题或操作目标')
    with db() as conn:
        p=project(conn,context.get('project_id'))
        run=revision(conn,context['run_id']) if context.get('run_id') else None
        if run and run['project_id'] != p['id']:
            raise ValueError('所选方案与当前项目不一致')
    if any(k in message for k in ('不要执行','不运行','先不执行','先不运行')):
        return ok(dict(reply='收到，本轮仅查看。可以询问“解读当前方案”或“导出报告”。',tool='inspect'))
    if any(k in message for k in ('质检','检查数据','校验')):
        result=validate(context)
        return ok(dict(reply=('数据质检通过。' if result['passed'] else '数据已被质检拦截。')+'\n'+'\n'.join(x['message'] for x in result['issues']),tool='validate',validation=result))
    if any(k in message for k in ('报告','导出','证据包')):
        if not run:
            raise ValueError('请先选择要导出的方案')
        return ok(dict(reply=f"已根据批次 {run['run_id']} 准备内部审查证据包，包含报告、输入、底图快照、指标、结果图层及操作记录。",tool='export',export_run_id=run['run_id']))
    if any(k in message for k in ('排布','阵列')):
        if not run:
            raise ValueError('请先生成或选择空间审查方案，再计算阵列')
        tool='design';payload={'tilt':25,'setback':5};title='按 25° 倾角与 5m 退距计算阵列几何排布'
    elif any(k in message for k in ('回滚','生效')):
        tool='activate'; payload={'confirmed':True}; title='将所选已复核方案设为生效版本'
        if not run:
            raise ValueError('请先在账本中选中目标方案')
    elif any(k in message for k in ('比选','比较','模拟')):
        values=[float(x) for x in re.findall(r'(\d+(?:\.\d+)?)\s*(?:米|m\b)',message)]
        buffers=list(dict.fromkeys(values)) if values else [0,50,100,150,200]
        tool='compare'; payload={**context,'buffers':buffers,'areas':[context.get('min_area_m2',1000)]}; title='对当前输入运行 '+ ' / '.join(str(b) for b in buffers)+' 米缓冲比选'
    elif any(k in message for k in ('预审','重算','运行','缓冲','图斑')):
        tool='run'; payload={**context}; title='按当前输入和指定参数生成候选方案'
        bm=re.search(r'(?:缓冲|避让|外扩)[^\d]{0,8}(\d+(?:\.\d+)?)',message)
        am=re.search(r'(?:最小|图斑|阈值)[^\d]{0,8}(\d+(?:\.\d+)?)',message)
        if bm: payload['buffer_m']=float(bm[1])
        if am: payload['min_area_m2']=float(am[1])
    else:
        if run:
            reply=core._generate_diagnostic_reply(run)+'\n批次：'+run['run_id']+'；规则：'+run['rule_version']+'；复核状态：'+run['review_status']
        else:
            reply='我是天工 GIS 助手。请先选择红线并完成质检。我可以执行预审、缓冲比选，解读所选方案，查询证据，并在确认后切换生效版本。'
        engine='rules'
        try:
            from services.ai_gateway import ai_agent
            if ai_agent.settings.configured:
                text=ai_agent.chat(messages=[{'role':'system','content':'你是天工 GIS 助手，只依据给定数据回答光伏内部预审问题，标注批次和估算边界，不得新增数字、审批结论或声称执行操作。'}, {'role':'user','content':message+'\n工具数据：'+reply}],temperature=.1,max_tokens=700)
                if text:
                    reply=text+'\n数据依据：'+(run['run_id'] if run else p['id'])
                    engine='configured_model'
        except Exception:
            pass
        return ok(dict(reply=reply,tool='inspect',engine=engine,evidence=run['run_id'] if run else p['id']))
    plan=dict(id=uuid.uuid4().hex,tool=tool,payload=payload,project_id=p['id'],run_id=run['run_id'] if run else '',title=title)
    with db() as conn:
        conn.execute('INSERT INTO agent_plans VALUES (?,?,?,NULL)',(plan['id'],g.owner,dump(plan)))
    visible={k:v for k,v in payload.items() if k not in ('geojson','confirmed_hash')}
    return ok(dict(reply=title+'。请核对参数后确认执行。',plan={**plan,'payload':visible}))


# Register the remote-sensing tools on the same authenticated blueprint.
from routes import pv_remote_routes
pv_remote_routes.register(workflow_bp)


