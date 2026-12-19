"""Exercise the PV review lifecycle with isolated files and user identities."""
import copy
import io
import json
import tempfile
import unittest
import zipfile
from pathlib import Path
from flask import Flask, g
from pyproj import Transformer
from routes import geo_audit as core, geo_workflow as workflow


class PVWorkflowTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.saved = (core.GEO_DATA_DIR,core.SEED_DIR,core.RUNS_DIR,core.LEDGER_PATH)
        root=Path(self.temp.name)
        core.GEO_DATA_DIR,core.SEED_DIR,core.RUNS_DIR,core.LEDGER_PATH=root,root/'seed',root/'runs',root/'ledger.json'
        core._STAGE12_CACHE.clear();core._STAGE34_CACHE.clear();core._CONSTRAINT_CACHE.clear()
        app=Flask(__name__)
        app.register_blueprint(workflow.workflow_bp,url_prefix='/api/pv')
        def identity():
            from flask import request
            g.owner=request.headers.get('X-User','test-owner')
            g.actor={'name':g.owner,'account':g.owner}
        app.before_request_funcs['pv_workflow']=[identity]
        self.client=app.test_client()
        self.pid=self.post('/projects',{'name':'光伏测试项目','target_mw':10})['id']
        self.payload={'project_id':self.pid,'sample_name':'normal','buffer_m':50,'min_area_m2':1000}

    def tearDown(self):
        core.GEO_DATA_DIR,core.SEED_DIR,core.RUNS_DIR,core.LEDGER_PATH=self.saved
        core._STAGE12_CACHE.clear();core._STAGE34_CACHE.clear();core._CONSTRAINT_CACHE.clear()
        self.temp.cleanup()

    def post(self,path,payload,status=200,headers=None):
        r=self.client.post('/api/pv'+path,json=payload,headers=headers or {})
        self.assertEqual(r.status_code,status,r.get_data(as_text=True))
        return r.get_json().get('data',r.get_json())

    def test_lifecycle_evidence_and_isolation(self):
        run=self.post('/run',self.payload)['run'];rid=run['run_id']
        self.post('/activate/'+rid,{'confirmed':True},400)
        self.post('/review/'+rid,{'action':'submit','note':'面积及边界已核对'})
        self.post('/review/'+rid,{'action':'approve','note':'同意作为内部预审候选'})
        p=self.post('/activate/'+rid,{'confirmed':True})
        self.assertEqual(p['active_run_id'],rid)
        self.post('/review/'+rid,{'action':'archive','note':'内部复核归档'})
        data=self.client.get('/api/pv/export/'+rid+'/bundle')
        self.assertEqual(data.status_code,200)
        with zipfile.ZipFile(io.BytesIO(data.data)) as z:
            evidence=json.loads(z.read('evidence.json'))
            self.assertEqual(evidence['run']['review_status'],'archived')
            self.assertIn('constraints/eco_redline.geojson',z.namelist())
            self.assertIn('submitted.geojson',z.namelist())
            manifest=json.loads(z.read('manifest-sha256.json'))
            import hashlib
            self.assertEqual(manifest['evidence.json'],hashlib.sha256(z.read('evidence.json')).hexdigest())
        self.post('/activate/'+rid,{'confirmed':True},400,{'X-User':'someone-else'})
        other=self.client.get('/api/pv/workspace',headers={'X-User':'someone-else'}).get_json()['data']
        self.assertEqual(other['runs'],[])

    def test_dirty_data_repair_projection_and_finite_parameters(self):
        bad=self.post('/validate',{'sample_name':'bad_axis'})
        self.assertFalse(bad['passed'])
        fixed=self.post('/validate',{'sample_name':'bad_axis','swap_axes':True})
        self.assertTrue(fixed['passed']);self.assertTrue(fixed['requires_confirmation'])
        self.post('/run',{**self.payload,'sample_name':'bad_axis','swap_axes':True},400)
        repaired=self.post('/run',{**self.payload,'sample_name':'bad_axis','swap_axes':True,'confirmed_hash':fixed['normalized_hash']})
        self.assertGreater(repaired['run']['metrics']['original_area_m2'],0)
        dirty=self.post('/validate',{'sample_name':'bad_topo'})
        self.assertTrue(dirty['requires_confirmation'])
        fc=copy.deepcopy(core._read_json(core.SEED_DIR/'normal.geojson'))
        fc['features'][0]['geometry']['coordinates'][0].pop()
        closed=self.post('/validate',{'geojson':fc})
        self.assertTrue(closed['requires_confirmation'])
        convert=Transformer.from_crs(4326,3857,always_xy=True)
        fc=copy.deepcopy(core._read_json(core.SEED_DIR/'normal.geojson'))
        fc['features'][0]['geometry']['coordinates'][0]=[list(convert.transform(*xy)) for xy in fc['features'][0]['geometry']['coordinates'][0]]
        self.assertFalse(self.post('/validate',{'geojson':fc})['passed'])
        self.assertTrue(self.post('/validate',{'geojson':fc,'source_crs':'EPSG:3857'})['passed'])
        self.post('/run',{**self.payload,'buffer_m':'NaN'},400)
        outside=copy.deepcopy(core._read_json(core.SEED_DIR/'normal.geojson'))
        for xy in outside['features'][0]['geometry']['coordinates'][0]:
            xy[0]-=1
        self.assertFalse(self.post('/validate',{'geojson':outside})['passed'])

    def test_browser_preflight_and_authentication(self):
        from pv_app import create_app
        client=create_app().test_client()
        response=client.options('/api/pv/workspace',headers={'Origin':'http://127.0.0.1:5173','Access-Control-Request-Method':'GET','Access-Control-Request-Headers':'authorization,content-type'})
        self.assertEqual(response.status_code,200)
        self.assertIn('Access-Control-Allow-Origin',response.headers)
        self.assertEqual(client.get('/api/pv/workspace').status_code,401)

    def test_cache_restart_compare_agent_confirmation_and_return(self):
        first=self.post('/run',self.payload)['run']
        core._STAGE12_CACHE.clear();core._STAGE34_CACHE.clear()
        second=self.post('/run',{**self.payload,'min_area_m2':3000})['run']
        self.assertEqual(second['reused_stages'],['Step1','Step2','Step3'])
        third=self.post('/run',{**self.payload,'buffer_m':100})['run']
        self.assertEqual(third['reused_stages'],['Step1','Step2'])
        compare=self.post('/compare',{**self.payload,'buffers':[0,100],'areas':[1000,3000]})['runs']
        self.assertEqual(len(compare),4)
        self.assertGreaterEqual(compare[0]['metrics']['compliant_area_m2'],compare[-1]['metrics']['compliant_area_m2'])
        plan=self.post('/agent',{'message':'缓冲100米预审','context':self.payload})['plan']
        self.post('/agent',{'plan_id':plan['id']},400)
        out=self.post('/agent',{'plan_id':plan['id'],'confirmed':True,'context':{'project_id':'stale-client-project'}})
        again=self.post('/agent',{'plan_id':plan['id'],'confirmed':True,'context':self.payload})
        self.assertEqual(out['result']['run']['run_id'],again['result']['run']['run_id'])
        events=self.client.get('/api/pv/workspace').get_json()['data']['events']
        self.assertTrue(all(e['project_id']==self.pid for e in events if e['action']=='天工工具执行'))
        rid=first['run_id']
        self.post('/review/'+rid,{'action':'submit','note':'提交'})
        self.post('/review/'+rid,{'action':'return','note':'请调整边界'})
        self.post('/activate/'+rid,{'confirmed':True},400)

    def test_overlapping_constraints_are_not_deducted_twice(self):
        core._ensure_seed_data()
        original=core._read_json(core.SEED_DIR/'normal.geojson')
        # Identical protected polygons in two departments; within-layer duplicate too.
        for key in ('eco_redline','forest'):
            layer=copy.deepcopy(original)
            if key=='forest':
                layer['features']*=2
            core._write_json(core.SEED_DIR/(key+'.geojson'),layer)
        run=self.post('/run',self.payload)['run']
        self.assertAlmostEqual(run['metrics']['overlap_area_m2'],run['metrics']['original_area_m2'],places=1)
        self.assertEqual(run['metrics']['compliant_area_m2'],0)
        self.assertTrue(run['cross_overlaps'])
        for item in run['overlaps']:
            self.assertLessEqual(item['overlap_rate'],100.01)

    def test_array_geometry_map_report_and_frozen_evidence(self):
        import xml.etree.ElementTree as ET
        from shapely.geometry import shape
        from shapely.ops import unary_union
        fc={'type':'Polygon','coordinates':[[[114.365,30.518],[114.370,30.518],[114.370,30.522],[114.365,30.522],[114.365,30.518]]]}
        r=self.post('/run',{**self.payload,'sample_name':'','geojson':fc,'buffer_m':0})['run']
        self.assertLess(abs(r['area_budget']['residual_m2']),.1)
        d=self.post('/design/'+r['run_id'],{'tilt':25,'setback':5})['design']
        self.assertGreater(d['table_count'],0)
        self.assertEqual(d['module_count'],d['table_count']*48)
        self.assertAlmostEqual(d['capacity_mwp'],d['table_count']*.0264,places=3)
        land=unary_union([core._project_geom(shape(f['geometry']),core.TO_ALBERS) for f in r['layers']['compliant']['features']])
        tables=[core._project_geom(shape(f['geometry']),core.TO_ALBERS) for f in d['layer']['features']]
        for t in tables:
            self.assertTrue(land.buffer(-4.99).covers(t))
        self.assertAlmostEqual(unary_union(tables).area,sum(t.area for t in tables),places=1)
        self.post('/design/'+r['run_id'],{'tilt':'NaN'},400)
        for kind in ('map','layout'):
            svg=self.client.get('/api/pv/export/'+r['run_id']+'/'+kind)
            self.assertEqual(svg.status_code,200)
            ET.fromstring(svg.data)
            self.assertIn('WGS84 Albers',svg.get_data(as_text=True))
        report=self.client.get('/api/pv/export/'+r['run_id']+'/bundle')
        with zipfile.ZipFile(io.BytesIO(report.data)) as z:
            self.assertIn('layout.svg',z.namelist())
            self.assertIn('arrays.geojson',z.namelist())
            self.assertIn('面积收支',z.read('report.html').decode())
            import csv
            statistics=list(csv.DictReader(io.StringIO(z.read('statistics.csv').decode('utf-8-sig'))))[0]
            self.assertEqual(float(statistics['阵列几何容量(MWp)']),d['capacity_mwp'])
            self.assertEqual(int(statistics['阵列桌数']),d['table_count'])
        self.post('/review/'+r['run_id'],{'action':'submit','note':'完成空间与阵列几何校核'})
        self.post('/design/'+r['run_id'],{'tilt':30},400)

    def test_demo_triple_overlap_budget_and_event_project_link(self):
        r=self.post('/run',self.payload)['run']
        zones=r['layers']['conflicts']['features']
        self.assertTrue(any(f['properties']['depth']==3 for f in zones))
        self.assertAlmostEqual(sum(f['properties']['area_m2'] for f in zones),r['metrics']['overlap_area_m2'],places=1)
        self.assertLess(abs(r['area_budget']['residual_m2']),.1)
        state=self.client.get('/api/pv/workspace').get_json()['data']
        self.assertTrue(all(e.get('project_id')==self.pid for e in state['events']))

    def test_malformed_inputs_and_agent_exact_buffers(self):
        for geojson in [[],{'type':'FeatureCollection','features':{}},{'type':'FeatureCollection','features':[None]},{'type':'Polygon','coordinates':[]}]:
            r=self.client.post('/api/pv/validate',json={'geojson':geojson})
            self.assertIn(r.status_code,[200,400])
            if r.status_code==200:self.assertFalse(r.get_json()['data']['passed'])
        plan=self.post('/agent',{'message':'比较50米和100米缓冲方案','context':self.payload})['plan']
        self.assertEqual(plan['payload']['buffers'],[50,100])
        out=self.post('/agent',{'message':'先不运行预审','context':self.payload})
        self.assertNotIn('plan',out)


if __name__=='__main__':
    unittest.main()
