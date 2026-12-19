"""Authenticated imagery task lifecycle, manual/agent tools and evidence delivery."""
import io
import json
import uuid
import zipfile
from pathlib import Path
from flask import request,send_file,g
from services import pv_remote as rs

def register(bp):
    from routes import geo_workflow as w
    def folder(job):
        p=w.core.GEO_DATA_DIR/'remote_jobs'/job['id'];p.mkdir(parents=True,exist_ok=True);return p
    def get(jid):
        with w.db() as conn:
            row=conn.execute('SELECT payload,project_id FROM remote_jobs WHERE id=?',(jid,)).fetchone()
            if not row:raise ValueError('影像任务不存在')
            w.project(conn,row['project_id'])
            return json.loads(row['payload'])
    def save(job,action=None,detail=''):
        with w.db() as conn:
            conn.execute('INSERT OR REPLACE INTO remote_jobs VALUES (?,?,?)',(job['id'],job['project_id'],w.dump(job)))
            if action:w.event(conn,job['project_id'],action,detail or job['id'])
    def freeze_sources(job):
        import shutil
        target=folder(job)/'sources';manifest=target/'manifest.json'
        if manifest.exists():
            if rs.digest(manifest)!=job['source_manifest_sha256']:raise ValueError('历史源数据清单校验失败，不能导出为可靠证据')
            for scene in rs.load_json(manifest)['scenes']:
                if rs.digest(target/scene['file'])!=scene['sha256'] or rs.digest(target/scene['scl_file'])!=scene['scl_sha256']:raise ValueError('历史源影像快照校验失败')
            return target
        if rs.digest(rs.DATA/'manifest.json')!=job['source_manifest_sha256']:raise ValueError('历史源影像未保存且当前版本已变化，不能用新数据代替历史依据')
        m=rs.load_json(rs.DATA/'manifest.json');target.mkdir(exist_ok=True)
        for scene in m['scenes']:
            for key in ('file','scl_file','stac_file'):
                name=scene[key]
                if Path(name).name!=name:raise ValueError('源数据文件名无效')
                shutil.copyfile(rs.DATA/name,target/name)
            if rs.digest(target/scene['file'])!=scene['sha256'] or rs.digest(target/scene['scl_file'])!=scene['scl_sha256']:raise ValueError('源影像快照校验失败')
        shutil.copyfile(rs.DATA/'manifest.json',manifest)
        return target
    def execute(jid,one=None):
        with w.LOCK:
            job=get(jid)
            if job['status']=='completed':return job
            if job['status']=='failed':raise ValueError('该任务失败记录已保留，请建立新任务')
            if rs.digest(rs.DATA/'manifest.json')!=job['source_manifest_sha256']:raise ValueError('源数据清单改变，请重新生成计划')
            ids=[t['id'] for t in rs.TOOLS]
            completed=[t['tool'] for t in job['trace']]
            if one and one in completed:return job
            if one and (len(completed)>=len(ids) or one!=ids[len(completed)]):raise ValueError('不能跳过前置工具')
            pending=[one] if one else ids[len(completed):]
            for name in pending:
                job['status']='running';save(job)
                try:
                    record=rs.tool(folder(job),job['params'],name,completed,cache_root=w.core.GEO_DATA_DIR/'remote_cache')
                except Exception as exc:
                    job['status']='failed';job['error']=str(exc);save(job,'影像任务失败',job['id']+' · '+name)
                    raise ValueError('工具未完成：'+str(exc))
                job['trace'].append(dict(timestamp=w.core._now_str(),**record));completed.append(name)
                job['status']='completed' if name=='report' else 'ready'
                if name=='report':job['result']=rs.load_json(folder(job)/'result.json')
                save(job,'遥感工具完成',job['id']+' · '+record['name'])
            return job

    @bp.get('/remote/catalog')
    def catalog():return w.ok(rs.catalog())

    @bp.get('/remote/source/<year>')
    def preview(year):
        if year not in ('2022','2025'):raise ValueError('影像不存在')
        m=rs.catalog();scene=next((s for s in m.get('scenes',[]) if str(s['year'])==year),None)
        if scene is None:raise ValueError('源数据尚未就绪')
        file=rs.DATA/('preview-'+year+'-'+scene['sha256'][:10]+'.png')
        if not file.exists():
            import numpy as np
            import rasterio
            from PIL import Image
            with rasterio.open(rs.DATA/scene['file']) as ds:dn=ds.read()
            sr=np.stack([dn[i]*scene['calibration'][b]['scale']+scene['calibration'][b]['offset'] for i,b in enumerate(['blue','green','red','nir','swir16'])])
            rgb=np.moveaxis(np.clip(sr[[2,1,0]]/.32,0,1)**(1/1.8),0,-1)
            Image.fromarray((rgb*255).astype('uint8')).save(file)
        return send_file(file,mimetype='image/png')

    @bp.get('/remote/jobs')
    def jobs():
        pid=request.args.get('project_id','')
        with w.db() as conn:
            w.project(conn,pid)
            items=[json.loads(row[0]) for row in conn.execute('SELECT payload FROM remote_jobs WHERE project_id=? ORDER BY rowid DESC',(pid,))]
        return w.ok(items)

    @bp.post('/remote/jobs')
    def create():
        data=request.get_json();pid=data.get('project_id')
        with w.db() as conn:p=w.project(conn,pid)
        if p.get('case_id')!='tiangang':raise ValueError('请先为该真实案例建立独立项目，避免与武汉演示约束混用')
        catalog=rs.catalog()
        if not catalog.get('ready'):raise ValueError('源影像尚未准备完成')
        p=rs.params(data.get('params') or {})
        job=dict(id='RS-'+uuid.uuid4().hex[:12],project_id=pid,case_id='tiangang',params=p,status='planned',mode='agent' if data.get('mode')=='agent' else 'manual',created_at=w.core._now_str(),actor=g.actor['name'],trace=[],review_history=[],disposition=None,
            source_manifest_sha256=rs.digest(rs.DATA/'manifest.json'),planner='data-driven-local',
            goal='形成两期水体变化证据，定位优先核查图斑，并给出内部处置意见',
            issues=[dict(id='boundary',title='补充法定界线与项目红线',reason='当前仅有研究窗口，不能认定压占和违法面积',action='调取河湖管理范围、行洪通道及项目批准红线，进行叠加核验',status='pending',note=''),dict(id='field',title='核实变化原因与现场情况',reason='水位、季节、养殖排水均可能影响两期水体差异',action='携带变化图斑与坐标，核实水位、排水及现场照片',status='pending',note=''),dict(id='method',title='复核影像与方法适用性',reason='20m 光谱水体提取没有独立地面样本精度验证',action='复核云掩膜、辐射偏移与阈值敏感性，明确可采信范围',status='pending',note='')])
        from services.pv_remote_agent import plan
        job['plan']=plan(catalog,p,job['goal'])
        job['planner']=job['plan']['engine']
        freeze_sources(job)
        save(job,'建立影像核查任务',job['id']+' · '+job['mode'])
        rs.save_json(folder(job)/'plan.json',dict(job=job,tools=rs.TOOLS,catalog=catalog))
        return w.ok(job)

    @bp.get('/remote/jobs/<jid>')
    def detail(jid):return w.ok(get(jid))

    @bp.post('/remote/jobs/<jid>/execute')
    def run(jid):
        if request.get_json().get('confirmed') is not True:raise ValueError('请先核对并确认数据处理计划')
        return w.ok(execute(jid))

    @bp.post('/remote/jobs/<jid>/tool/<name>')
    def manual(jid,name):return w.ok(execute(jid,name))

    @bp.put('/remote/jobs/<jid>/issues/<iid>')
    def issue(jid,iid):
        with w.LOCK:
            job=get(jid);data=request.get_json()
            if job['status']!='completed' or job['disposition']:raise ValueError('仅可处置已完成分析且尚未复核的任务')
            item=next((x for x in job['issues'] if x['id']==iid),None)
            if item is None:raise ValueError('问题不存在')
            status=data.get('status');note=str(data.get('note','')).strip()
            if status not in ('verified','needs_info') or not 8<=len(note)<=2000:raise ValueError('请选择已核实/待补正，并填写至少8字的依据或补正要求')
            item.update(status=status,note=note,actor=g.actor['name'],timestamp=w.core._now_str())
            save(job,'问题处置',job['id']+' · '+item['title']+' · '+note)
        return w.ok(job)

    @bp.post('/remote/jobs/<jid>/review')
    def remote_review(jid):
        with w.LOCK:
            job=get(jid);data=request.get_json();note=str(data.get('note','')).strip();decision=data.get('decision')
            if job['status']!='completed' or job['disposition']:raise ValueError('任务尚未完成或已复核，请建立新任务保留独立证据')
            if any(x['status']=='pending' for x in job['issues']):raise ValueError('请逐项登记问题处置，不能跳过问题清单')
            if decision not in ('return_for_info','field_verify','accept_evidence'):raise ValueError('请选择明确的内部处置结论')
            if any(x['status']=='needs_info' for x in job['issues']) and decision=='accept_evidence':raise ValueError('仍有待补资料，不能确认材料齐备；请选择退回补正或现场核查')
            if len(note)<12 or not data.get('source_checked') or not data.get('method_checked'):raise ValueError('请核对来源和方法范围，并填写至少12字复核意见')
            job['disposition']=decision
            job['review_history'].append(dict(actor=g.actor['name'],timestamp=w.core._now_str(),decision=decision,note=note,scope='遥感证据内部核查，不构成行政许可或整改完成认定'))
            label={'return_for_info':'退回补充资料','field_verify':'转现场核验','accept_evidence':'确认遥感材料齐备'}[decision]
            save(job,'影像内部复核',job['id']+' · '+label+' · '+note)
        return w.ok(job)

    files={'thematic.png','thematic.pdf','statistics.png','statistics.svg','statistics.csv','rgb-2022.png','rgb-2025.png','changes.geojson','change.tif','mndwi-2022.tif','mndwi-2025.tif','ndvi-2022.tif','ndvi-2025.tif','result.json','quality.json','report.html','quality.npz','reflectance.npz','indices.npz'}
    @bp.get('/remote/jobs/<jid>/files/<name>')
    def asset(jid,name):
        job=get(jid)
        if name not in files or not (folder(job)/name).is_file():raise ValueError('成果文件不存在或尚未生成')
        return send_file(folder(job)/name,download_name=name,as_attachment=request.args.get('download')=='1')

    @bp.get('/remote/jobs/<jid>/bundle')
    def bundle(jid):
        job=get(jid)
        if job['status']!='completed':raise ValueError('请先完成全部分析步骤')
        buf=io.BytesIO()
        with zipfile.ZipFile(buf,'w',zipfile.ZIP_DEFLATED) as z:
            for name in sorted(files):
                if (folder(job)/name).exists():
                    if name=='report.html':
                        # Keep the exact calculation artifact alongside the
                        # derived human report with subsequent review notes.
                        z.writestr('calculation-report.html',(folder(job)/name).read_bytes())
                        import html
                        esc=lambda x:html.escape(str(x))
                        extra='<h2>五、本任务问题处置与复核记录</h2><p>任务 '+esc(job['id'])+'；当前内部处置：'+esc({'return_for_info':'退回补充资料','field_verify':'转现场核验','accept_evidence':'确认遥感材料齐备'}.get(job.get('disposition'),'尚未复核'))+'</p>'
                        extra+='<table><tr><th>问题</th><th>状态</th><th>依据或补正要求</th></tr>'+''.join('<tr><td>'+esc(i['title'])+'</td><td>'+esc({'pending':'待处置','needs_info':'待补正','verified':'已核实'}[i['status']])+'</td><td>'+esc(i['note'])+'</td></tr>' for i in job['issues'])+'</table>'
                        extra+=''.join('<p>'+esc(h['timestamp'])+' · '+esc(h['actor'])+'：'+esc(h['note'])+'</p>' for h in job['review_history'])
                        z.writestr(name,(folder(job)/name).read_text(encoding='utf-8').replace('</html>',extra+'</html>'))
                    else:z.writestr(name,(folder(job)/name).read_bytes())
            z.writestr('task-and-review.json',w.dump(job))
            z.writestr('artifact-scope.json',w.dump({'calculation_report':'calculation-report.html','review_report':'report.html','note':'工具轨迹中的 report.html 哈希对应 calculation-report.html；根目录 report.html 追加本次导出的内部复核记录，其余工具输出文件同名保存。'}))
            sources=freeze_sources(job)
            z.writestr('sources/manifest.json',(sources/'manifest.json').read_bytes())
            m=rs.load_json(sources/'manifest.json')
            for scene in m['scenes']:
                for key in ('file','scl_file','stac_file'):
                    file=sources/scene[key];z.writestr('sources/'+file.name,file.read_bytes())
            z.writestr('plan.json',(folder(job)/'plan.json').read_bytes())
            manifest={n:__import__('hashlib').sha256(z.read(n)).hexdigest() for n in z.namelist()}
            z.writestr('manifest-sha256.json',w.dump(manifest))
        buf.seek(0)
        return send_file(buf,mimetype='application/zip',as_attachment=True,download_name=jid+'_remote-evidence.zip')
