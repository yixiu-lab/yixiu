"""Self-contained printable thematic maps and a human-readable review report."""
import html
from datetime import datetime
from shapely.geometry import shape, Polygon, MultiPolygon
from shapely.ops import unary_union


def esc(value): return html.escape(str(value))


def thematic_svg(run, core, layout=False):
    original=unary_union([core._project_geom(shape(f['geometry']),core.TO_ALBERS) for f in run['layers']['original']['features']])
    minx,miny,maxx,maxy=original.bounds
    pad=max(maxx-minx,maxy-miny)*.12
    minx-=pad;miny-=pad;maxx+=pad;maxy+=pad
    scale=min(890/(maxx-minx),560/(maxy-miny))
    dx=55+(890-(maxx-minx)*scale)/2;dy=120+(560-(maxy-miny)*scale)/2
    def point(x,y):return f'{dx+(x-minx)*scale:.2f},{dy+(maxy-y)*scale:.2f}'
    def path(geom):
        polygons=[geom] if isinstance(geom,Polygon) else list(geom.geoms) if isinstance(geom,MultiPolygon) else []
        return ' '.join('M'+' L'.join(point(x,y) for x,y,*_ in ring.coords)+' Z' for p in polygons for ring in [p.exterior,*p.interiors])
    def draw(fc,fill,stroke,opacity=.5,dash=''):
        parts=[]
        for f in fc.get('features',[]):
            geom=core._project_geom(shape(f['geometry']),core.TO_ALBERS)
            parts.append(f'<path d="{path(geom)}" fill="{fill}" fill-rule="evenodd" fill-opacity="{opacity}" stroke="{stroke}" stroke-width="1.2" stroke-dasharray="{dash}"/>')
        return ''.join(parts)
    title='光伏阵列几何排布专题图' if layout else '光伏选址空间冲突与避让专题图'
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="850" viewBox="0 0 1000 850"><defs><pattern id="hatch" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(40)"><path d="M0 0V7" stroke="#bd724b" stroke-width="2"/></pattern><clipPath id="frame"><rect x="50" y="115" width="900" height="570"/></clipPath></defs><rect width="1000" height="850" fill="#fffefb"/><text x="50" y="46" font-size="23" fill="#233f3b" font-family="sans-serif">{title}</text><text x="50" y="74" font-size="12" fill="#62766f" font-family="sans-serif">{esc(run["project_name"])} · {esc(run["run_id"])}</text><rect x="50" y="115" width="900" height="570" fill="#f1f4ef" stroke="#b4c3b9"/><g clip-path="url(#frame)">'
    # Metric grid: labelled coordinate lines are projected metres, never degrees.
    step=10**max(0,int(__import__('math').log10(maxx-minx))-1)
    while (maxx-minx)/step>12:step*=2
    x=(minx//step+1)*step
    while x<maxx:
        px=point(x,miny).split(',')[0]
        svg+=f'<path d="M{px} 115V685" stroke="#dce4da" stroke-width=".7"/><text x="{px}" y="680" font-size="8" fill="#6e7f72">{x:.0f}m E</text>';x+=step
    y=(miny//step+1)*step
    while y<maxy:
        py=point(minx,y).split(',')[1]
        svg+=f'<path d="M50 {py}H950" stroke="#dce4da" stroke-width=".7"/><text x="54" y="{float(py)-3:.2f}" font-size="8" fill="#6e7f72">{y:.0f}m N</text>';y+=step
    for key,bundle in run['constraints_snapshot'].items():
        svg+=draw(bundle['geojson'],bundle['meta']['color'],bundle['meta']['color'],.15,'4 3')
    svg+=draw(run['layers']['overlap'],'#be665b','#a34b44',.4)
    svg+=draw(run['layers']['compliant'],'#72a68e','#35775d',.5)
    for f in run['layers'].get('conflicts',{}).get('features',[]):
        if f['properties']['depth']>1:svg+=draw(dict(features=[f]),'url(#hatch)','#a66a35',.9)
    if layout and run.get('design'):
        svg+=draw(run['design']['layer'],'#375b76','#2b4c64',.85)
    svg+=draw(run['layers']['original'],'none','#344b65',1,'6 3')
    svg+='</g><g transform="translate(909 141)"><text x="0" y="0" text-anchor="middle" font-size="13">N*</text><path d="M0 7 -8 32 0 25 8 32Z" fill="#2a4941"/></g>'
    length=10**int(__import__('math').log10((maxx-minx)/5));px=length*scale
    svg+=f'<path d="M75 650v8h{px:.1f}v-8" fill="none" stroke="#29463d" stroke-width="2"/><text x="75" y="642" font-size="11">{length:g} m</text>'
    legends=[('#344b65','拟建红线'),('#be665b','直接压占'),('#72a68e','保留地块'),('#a66a35','多重约束'),('#375b76','组件阵列')]
    for i,(color,label) in enumerate(legends):
        svg+=f'<rect x="{55+i*175}" y="710" width="17" height="8" fill="{color}"/><text x="{80+i*175}" y="718" font-size="12" fill="#40594c">{label}</text>'
    for i,bundle in enumerate(run['constraints_snapshot'].values()):
        svg+=f'<rect x="{55+i*275}" y="734" width="17" height="8" fill="{bundle["meta"]["color"]}" fill-opacity=".4"/><text x="{80+i*275}" y="742" font-size="11" fill="#40594c">{esc(bundle["meta"]["name"])}</text>'
    svg+=f'<text x="50" y="754" font-size="11" fill="#617467">坐标系：WGS84 Albers 等面积投影（米）；* 指北为投影格网北　｜　绘制时间：{esc(run["timestamp"])}</text><text x="50" y="776" font-size="11" fill="#617467">数据来源：代码生成的武汉演示约束底图　｜　底图：{esc(run["constraints_version"]["bundle_hash"])}　｜　规则：{esc(run["rule_version"])}</text><text x="50" y="805" font-size="11" fill="#956142">内部预审材料；二维阵列排布未验证地形、地基、并网及全年逐时遮阴。</text></svg>'
    return svg


def report(run,project,events):
    m=run['metrics'];b=run.get('area_budget',{})
    labels={'draft':'候选草稿','pending':'待复核','returned':'退回修改','approved':'复核通过','archived':'已归档'}
    def rows(items):return ''.join(f'<tr><th>{esc(k)}</th><td>{esc(v)}</td></tr>' for k,v in items)
    body=f'''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>{esc(project['name'])} · 内部预审报告</title><style>
    body{{font:14px/1.8 system-ui,"Microsoft YaHei";color:#2a443e;max-width:1040px;margin:50px auto;padding:0 28px;background:#fffefb}}h1{{font-size:29px}}h2{{font-size:19px;border-bottom:1px solid #d7e2d8;padding:12px 0}}small{{color:#738276}}table{{border-collapse:collapse;width:100%;margin:20px 0}}td,th{{border:1px solid #dae3d8;padding:10px 14px;text-align:left}}th{{background:#f0f4eb;font-weight:500}}img{{width:100%}}.tag{{display:inline-block;background:#e9f1e3;padding:5px 12px;border-radius:8px}}@media print{{body{{margin:0;max-width:none}}h2,img{{break-inside:avoid}}}}
    </style><small>光域 / 光伏项目内部预审</small><h1>{esc(project['name'])}</h1><p class="tag">{labels.get(run['review_status'],run['review_status'])}</p><p>批次 {esc(run['run_id'])} · {esc(run['timestamp'])} · 操作人 {esc(run['actor'])}</p><h2>一、结论与适用范围</h2><p>拟建面积 {m['original_area_m2']:,.2f} ㎡；直接压占 {m['overlap_area_m2']:,.2f} ㎡；按 {run['params']['buffer_m']:g} m 缓冲避让和 {run['params']['min_area_m2']:g} ㎡最小图斑清理后，保留 {m['compliant_area_m2']:,.2f} ㎡（{m['retention_rate']}%）。结果基于当前演示底图，供内部方案比较与复核。</p><img src="map.svg" alt="空间冲突与避让专题图"><h2>二、参数与质量记录</h2>'''
    body+='<table>'+rows([('源坐标系',run['input_validation']['source_crs']),('输入哈希',run['input_validation']['input_hash']),('规范化哈希',run['input_hash']),('规则与算法',run['rule_version']+' / '+run.get('algorithm_version','旧版本')),('底图版本',run['constraints_version']['bundle_hash']),('缓冲距离',str(run['params']['buffer_m'])+' m'),('最小图斑',str(run['params']['min_area_m2'])+' ㎡'),('质检发现','；'.join(x['message'] for x in run['input_validation']['issues']) or '无异常')])+'</table><h2>三、面积收支与分项冲突</h2>'
    if b:
        body+='<table>'+rows([(name,f'{b[key]:,.2f} ㎡') for key,name in [('original_m2','拟建总面积'),('direct_overlap_m2','直接压占（去重）'),('buffer_loss_m2','新增缓冲损失'),('sliver_loss_m2','碎片清理损失'),('retained_m2','最终保留'),('residual_m2','收支残差')]])+'</table>'
    else:
        body+='<p>此历史方案生成于旧版算法，未保存完整面积收支。请从历史方案创建新草稿重新分析，不能将缺失项视为零。</p>'
    body+='<table><tr><th>约束图层</th><th>压占面积</th><th>占拟建面积</th></tr>'+''.join(f'<tr><td>{esc(x["name"])}</td><td>{x["overlap_area_m2"]:,.2f} ㎡</td><td>{x["overlap_rate"]}%</td></tr>' for x in run['overlaps'])+'</table><p>各图层分项可重叠，总压占采用几何并集去重；互斥分区见 conflicts.geojson。</p>'
    if run.get('design'):
        d=run['design'];body+=f'<h2>四、阵列几何排布</h2><img src="layout.svg" alt="阵列排布专题图"><p>有效桌数 {d["table_count"]:,}，组件 {d["module_count"]:,} 块，几何排布容量 {d["capacity_mwp"]} MWp；倾角 {d["params"]["tilt"]}°，边界退距 {d["params"]["setback"]} m，行距 {d["row_pitch_m"]} m。</p><ul>'+''.join('<li>'+esc(x)+'</li>' for x in d['assumptions'])+'</ul>'
        if project.get('target_mw',0)>0:
            delta=d['capacity_mwp']-project['target_mw']
            body+=f'<p>项目目标 {project["target_mw"]} MWp；当前二维排布{"达到目标，余量" if delta>=0 else "尚未达到目标，缺口"} {abs(delta):.4f} MWp。工程可行性仍需地形和并网资料校核。</p>'
    body+='<h2>复核与操作轨迹</h2><table><tr><th>时间</th><th>操作人</th><th>动作</th><th>内容</th></tr>'+''.join('<tr>'+''.join('<td>'+esc(e[k])+'</td>' for k in ['timestamp','actor','action','detail'])+'</tr>' for e in events)+'</table><p>完整可复算数据见 evidence.json，包内文件校验值见 manifest-sha256.json。</p></html>'
    return body
