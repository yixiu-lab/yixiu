"""GeoAudit-Agent 空间预审核心链路自动化测试。"""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

from flask import Flask

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from routes import geo_audit  # noqa: E402


class GeoAuditPipelineTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp_dir = tempfile.TemporaryDirectory()
        tmp_path = Path(self._tmp_dir.name)
        self._orig_dirs = (
            geo_audit.GEO_DATA_DIR,
            geo_audit.SEED_DIR,
            geo_audit.RUNS_DIR,
            geo_audit.LEDGER_PATH,
        )
        geo_audit.GEO_DATA_DIR = tmp_path
        geo_audit.SEED_DIR = tmp_path / 'seed'
        geo_audit.RUNS_DIR = tmp_path / 'runs'
        geo_audit.LEDGER_PATH = tmp_path / 'ledger.json'
        geo_audit._CONSTRAINT_CACHE.clear()
        geo_audit._CONSTRAINT_CACHE.update({'hash': None, 'bundle': None})
        geo_audit._STAGE12_CACHE.clear()
        geo_audit._STAGE34_CACHE.clear()

        app = Flask(__name__)
        app.register_blueprint(geo_audit.geo_audit_bp, url_prefix='/api/geo_audit')
        self.client = app.test_client()

    def tearDown(self) -> None:
        (
            geo_audit.GEO_DATA_DIR,
            geo_audit.SEED_DIR,
            geo_audit.RUNS_DIR,
            geo_audit.LEDGER_PATH,
        ) = self._orig_dirs
        geo_audit._CONSTRAINT_CACHE.clear()
        geo_audit._STAGE12_CACHE.clear()
        geo_audit._STAGE34_CACHE.clear()
        self._tmp_dir.cleanup()

    def test_dirty_data_gates(self) -> None:
        # 1. 轴顺序颠倒（bad_axis）应被 Step1 拦截
        resp = self.client.post('/api/geo_audit/run', json={'sample_name': 'bad_axis'})
        self.assertEqual(resp.status_code, 200)
        run_axis = resp.get_json()['data']['run']
        self.assertEqual(run_axis['status'], 'BLOCKED')
        self.assertEqual(run_axis['steps'][0]['status'], 'BLOCKED')
        self.assertFalse(run_axis['qc_record']['admission_passed'])

        # 2. 未闭合环与平面投影坐标误传应被 Step1 拦截
        unclosed_fc = {
            'type': 'FeatureCollection',
            'features': [{
                'type': 'Feature',
                'properties': {},
                'geometry': {
                    'type': 'Polygon',
                    'coordinates': [[[114.37, 30.50], [114.38, 30.50], [114.38, 30.51], [114.37, 30.51]]],
                },
            }],
        }
        resp_unclosed = self.client.post('/api/geo_audit/run', json={'geojson': unclosed_fc})
        self.assertEqual(resp_unclosed.get_json()['data']['run']['status'], 'BLOCKED')
        self.assertIn('未闭合', resp_unclosed.get_json()['data']['run']['steps'][0]['message'])

        projected_fc = {
            'type': 'FeatureCollection',
            'features': [{
                'type': 'Feature',
                'properties': {},
                'geometry': {
                    'type': 'Polygon',
                    'coordinates': [[[38543210, 3376543], [38543510, 3376543], [38543510, 3376843], [38543210, 3376543]]],
                },
            }],
        }
        resp_proj = self.client.post('/api/geo_audit/run', json={'geojson': projected_fc})
        self.assertEqual(resp_proj.get_json()['data']['run']['status'], 'BLOCKED')
        self.assertIn('平面投影坐标', resp_proj.get_json()['data']['run']['steps'][0]['message'])

    def test_topology_repair_and_action_plan(self) -> None:
        resp = self.client.post('/api/geo_audit/run', json={'sample_name': 'bad_topo', 'buffer_m': 30, 'min_area_m2': 500})
        self.assertEqual(resp.status_code, 200)
        run = resp.get_json()['data']['run']
        self.assertEqual(run['status'], 'REPAIRED')
        self.assertTrue(run['qc_record']['repair_applied'])
        self.assertGreater(run['metrics']['original_area_m2'], 0)
        self.assertIn('action_plan', run)
        self.assertGreaterEqual(run['action_plan']['estimated_total_mw'], 0)
        self.assertTrue(run['action_plan']['recommendations'])
        self.assertIn('version_tag', run['constraints_version'])

    def test_incremental_partial_recompute_and_simulate(self) -> None:
        # 首次运行 normal
        r1 = self.client.post('/api/geo_audit/run', json={'sample_name': 'normal', 'buffer_m': 50, 'min_area_m2': 1000}).get_json()['data']['run']
        self.assertEqual(r1['status'], 'PASSED')
        self.assertEqual(r1['reused_stages'], [])

        # 仅调整 min_area_m2 -> 命中 Step1+Step2+Step3 缓存
        r2 = self.client.post('/api/geo_audit/run', json={'sample_name': 'normal', 'buffer_m': 50, 'min_area_m2': 3000}).get_json()['data']['run']
        self.assertEqual(r2['status'], 'RECOMPUTED')
        self.assertEqual(r2['reused_stages'], ['Step1', 'Step2', 'Step3'])

        # 调整 buffer_m -> 命中 Step1+Step2 缓存
        r3 = self.client.post('/api/geo_audit/run', json={'sample_name': 'normal', 'buffer_m': 100, 'min_area_m2': 3000}).get_json()['data']['run']
        self.assertEqual(r3['status'], 'RECOMPUTED')
        self.assertEqual(r3['reused_stages'], ['Step1', 'Step2'])

        # 多梯度模拟不应写入 ledger.json
        sim_resp = self.client.post('/api/geo_audit/simulate', json={'run_id': r3['run_id'], 'buffers': [0, 50, 100, 150, 200], 'min_area_m2': 1000})
        self.assertEqual(sim_resp.status_code, 200)
        points = sim_resp.get_json()['data']['points']
        self.assertEqual(len(points), 5)

        init_data = self.client.get('/api/geo_audit/init').get_json()['data']
        self.assertEqual(init_data['kpis']['total_runs'], 3)

        # 回滚至 r1 并验证导出
        rb_resp = self.client.post(f"/api/geo_audit/rollback/{r1['run_id']}")
        self.assertEqual(rb_resp.status_code, 200)
        self.assertEqual(rb_resp.get_json()['data']['kpis']['active_run_id'], r1['run_id'])

        csv_resp = self.client.get(f"/api/geo_audit/export/{r1['run_id']}?type=csv")
        self.assertEqual(csv_resp.status_code, 200)
        self.assertIn('底图版本', csv_resp.data.decode('utf-8'))

        gj_resp = self.client.get(f"/api/geo_audit/export/{r1['run_id']}?type=geojson")
        self.assertEqual(gj_resp.status_code, 200)
        gj_data = json.loads(gj_resp.data.decode('utf-8'))
        self.assertEqual(gj_data['type'], 'FeatureCollection')


if __name__ == '__main__':
    unittest.main()
