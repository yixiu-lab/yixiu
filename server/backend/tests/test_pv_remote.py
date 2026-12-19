"""Independent pixel fixtures and the complete remote-evidence review lifecycle."""
import copy
import io
import json
import tempfile
import unittest
import zipfile
from pathlib import Path
import numpy as np
import rasterio
from flask import Flask,g,request
from pyproj import Geod,Transformer
from routes import geo_audit as core,geo_workflow as w
from services import pv_remote as rs

class RemoteTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();root=Path(self.temp.name)
        self.saved=(core.GEO_DATA_DIR,rs.DATA);core.GEO_DATA_DIR=root/'ledger';rs.DATA=root/'source';rs.DATA.mkdir()
        self.app=Flask(__name__);self.app.register_blueprint(w.workflow_bp,url_prefix='/api/pv')
        def identity():g.owner=request.headers.get('X-User','owner');g.actor={'name':g.owner}
        self.app.before_request_funcs['pv_workflow']=[identity];self.client=self.app.test_client()
        self.pid=self.post('/projects',{'name':'真实影像核查','case_id':'tiangang'})['id']
        self.fixture()
    def tearDown(self):
        core.GEO_DATA_DIR,rs.DATA=self.saved;self.temp.cleanup()
    def post(self,path,data,status=200,method='post'):
        r=getattr(self.client,method)('/api/pv'+path,json=data)
        self.assertEqual(r.status_code,status,r.get_data(as_text=True))
        return r.get_json().get('data')
    def fixture(self):
        self.b=np.zeros((10,12),bool);self.b[2:6,2:6]=True
        self.a=self.b.copy();self.a[2,2:4]=False;self.a[7,3:6]=True
        tr=rasterio.transform.from_origin(588000,3680000,20,20)
        m=dict(ready=True,scenes=[],pixel_size_m=20)
        for year,water in [(2022,self.b),(2025,self.a)]:
            dn=np.stack([np.full(water.shape,500,dtype='float32'),np.where(water,1200,800),np.where(water,400,1200),np.where(water,500,2800),np.where(water,200,2200)]).astype('float32')
            file=rs.DATA/f'{year}.tif';sclfile=rs.DATA/f'{year}-scl.tif'
            profile=dict(driver='GTiff',width=12,height=10,crs='EPSG:32650',transform=tr)
            with rasterio.open(file,'w',count=5,dtype='float32',nodata=0,**profile) as ds:ds.write(dn)
            scl=np.full((10,12),4,dtype='uint8');scl[0,0]=9
            with rasterio.open(sclfile,'w',count=1,dtype='uint8',nodata=0,**profile) as ds:ds.write(scl,1)
            stac=rs.DATA/f'{year}.json';rs.save_json(stac,{'id':f'test-{year}','properties':{'test_only':True}})
            m['scenes'].append(dict(year=year,id=f'fixture-{year}',datetime=f'{year}-11-07T00:00:00Z',sha256=rs.digest(file),scl_sha256=rs.digest(sclfile),file=file.name,scl_file=sclfile.name,stac_file=stac.name,
                calibration={b:dict(scale=.0001,offset=0,declared_offset=-.1,boa_offset_already_applied=True) for b in ['blue','green','red','nir','swir16']},assets={b:'https://example.test/fixture' for b in ['blue','green','red','nir','swir16','scl']}))
        rs.save_json(rs.DATA/'manifest.json',m)
    def job(self,mode='agent'):
        return self.post('/remote/jobs',{'project_id':self.pid,'mode':mode,'params':{'threshold':0,'min_patch_m2':400,'cloud_margin':0}})

    def test_pixel_counts_radiometry_area_and_manual_auto_equivalence(self):
        auto=self.job();self.post('/remote/jobs/'+auto['id']+'/execute',{},400)
        auto=self.post('/remote/jobs/'+auto['id']+'/execute',{'confirmed':True})
        self.assertEqual(auto['status'],'completed')
        stats={s['code']:s for s in auto['result']['statistics']}
        self.assertEqual([stats[i]['pixels'] for i in range(5)],[1,100,14,3,2])
        self.assertEqual(auto['result']['budget_residual_m2'],0)
        folder=core.GEO_DATA_DIR/'remote_jobs'/auto['id']
        with np.load(folder/'reflectance.npz') as d:self.assertAlmostEqual(float(d['sr_2022'][1,3,3]),.12,places=6)
        self.assertAlmostEqual(auto['result']['after_water_m2']-auto['result']['before_water_m2'],stats[3]['area_m2']-stats[4]['area_m2'],places=1)
        # Independent ellipsoid area for one UTM cell, compared to equal-area grid.
        trans=Transformer.from_crs(32650,4326,always_xy=True);lon,lat=trans.transform([588000,588020,588020,588000],[3680000,3680000,3679980,3679980])
        geodesic=abs(Geod(ellps='WGS84').polygon_area_perimeter(lon,lat)[0])
        with rasterio.open(folder/'change.tif') as ds:
            areas=rs.grid_areas(ds.transform,ds.height,ds.width,ds.crs)
            self.assertAlmostEqual(geodesic,areas[0,0],places=4)
        manual=self.job('manual');jid=manual['id']
        self.post('/remote/jobs/'+jid+'/tool/indices',{},400)
        for name in ['quality','reflectance','indices','change','report']:manual=self.post('/remote/jobs/'+jid+'/tool/'+name,{})
        self.assertTrue(all(t['reused'] for t in manual['trace'][:3]))
        self.assertEqual(auto['result'],manual['result'])
        again=self.post('/remote/jobs/'+auto['id']+'/execute',{'confirmed':True})
        self.assertEqual(len(again['trace']),5)
        cache=next(p for p in (core.GEO_DATA_DIR/'remote_cache').iterdir() if (p/'indices.npz').exists())
        (cache/'indices.npz').write_bytes(b'corrupted-cache')
        fresh=self.job('manual')
        for name in ('quality','reflectance','indices'):fresh=self.post('/remote/jobs/'+fresh['id']+'/tool/'+name,{})
        self.assertFalse(fresh['trace'][-1]['reused'])

    def test_review_missing_evidence_export_hashes_and_isolation(self):
        j=self.job();jid=j['id'];self.post('/remote/jobs/'+jid+'/execute',{'confirmed':True})
        review=dict(source_checked=True,method_checked=True,decision='return_for_info',note='影像证据可复算，但仍需补充法定界线与现场核查资料。')
        self.post('/remote/jobs/'+jid+'/review',review,400)
        for item in j['issues']:
            self.post('/remote/jobs/'+jid+'/issues/'+item['id'],{'status':'needs_info','note':'已明确需补充主管部门界线与现场定位证据。'},method='put')
        self.post('/remote/jobs/'+jid+'/review',{**review,'decision':'accept_evidence'},400)
        j=self.post('/remote/jobs/'+jid+'/review',review);self.assertEqual(j['disposition'],'return_for_info')
        self.post('/remote/jobs/'+jid+'/issues/boundary',{'status':'verified','note':'覆盖既有复核记录是不允许的。'},400,method='put')
        old_manifest=j['source_manifest_sha256']
        current=rs.load_json(rs.DATA/'manifest.json');current['new_version']=True;rs.save_json(rs.DATA/'manifest.json',current)
        response=self.client.get('/api/pv/remote/jobs/'+jid+'/bundle');self.assertEqual(response.status_code,200)
        with zipfile.ZipFile(io.BytesIO(response.data)) as z:
            import hashlib
            m=json.loads(z.read('manifest-sha256.json'))
            self.assertTrue(all(hashlib.sha256(z.read(n)).hexdigest()==h for n,h in m.items()))
            self.assertIn(review['note'],z.read('report.html').decode())
            task=json.loads(z.read('task-and-review.json'))
            for t in task['trace']:
                name='calculation-report.html' if t['artifact']=='report.html' else t['artifact']
                self.assertEqual(hashlib.sha256(z.read(name)).hexdigest(),t['sha256'])
            self.assertIn('sources/2022.tif',z.namelist());self.assertIn('change.tif',z.namelist())
            self.assertEqual(hashlib.sha256(z.read('sources/manifest.json')).hexdigest(),old_manifest)
        other=self.client.get('/api/pv/remote/jobs/'+jid,headers={'X-User':'other'})
        self.assertEqual(other.status_code,400)
        self.assertEqual(self.client.get('/api/pv/remote/jobs/'+jid+'/files/not-allowed').status_code,400)
        self.post('/run',{'project_id':self.pid,'sample_name':'normal'},400)

    def test_changed_source_invalid_parameters_and_failed_qc(self):
        other=self.post('/projects',{'name':'武汉演示空间项目'})['id']
        self.post('/remote/jobs',{'project_id':other},400)
        for p in [{'threshold':float('nan')},{'cloud_margin':.5},{'cloud_margin':True},['bad']]:
            self.post('/remote/jobs',{'project_id':self.pid,'params':p},400)
        j=self.job();manifest=rs.load_json(rs.DATA/'manifest.json');manifest['modified']=True;rs.save_json(rs.DATA/'manifest.json',manifest)
        self.post('/remote/jobs/'+j['id']+'/execute',{'confirmed':True},400)
        self.fixture();m=rs.load_json(rs.DATA/'manifest.json');scene=m['scenes'][0]
        with rasterio.open(rs.DATA/scene['scl_file'],'r+') as ds:ds.write(np.full((10,12),9,dtype='uint8'),1)
        scene['scl_sha256']=rs.digest(rs.DATA/scene['scl_file']);rs.save_json(rs.DATA/'manifest.json',m)
        j=self.job();self.post('/remote/jobs/'+j['id']+'/execute',{'confirmed':True},400)
        saved=self.client.get('/api/pv/remote/jobs/'+j['id']).get_json()['data']
        self.assertEqual(saved['status'],'failed');self.assertEqual(saved['trace'],[])
        self.assertFalse((core.GEO_DATA_DIR/'remote_jobs'/j['id']/'indices.npz').exists())

if __name__=='__main__':unittest.main()
