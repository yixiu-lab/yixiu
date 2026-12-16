<template>
  <section class="ledger-grid">
    <!-- 顶部 3 张 KPI 卡片（12 列各占 4 列） -->
    <article class="kpi-card">
      <small>累计预审批次</small>
      <b>{{ kpis.total_runs }}</b>
      <span>有效 {{ kpis.valid_runs }} 次 · 门控拦截 {{ kpis.blocked_runs }} 次</span>
    </article>

    <article class="kpi-card">
      <small>当前生效面积保留率</small>
      <b class="ok">{{ kpis.retention_rate }}%</b>
      <span>合规可用 {{ formatNum(kpis.compliant_area_m2) }} / {{ formatNum(kpis.original_area_m2) }} ㎡</span>
    </article>

    <article class="kpi-card">
      <small>当前生效压占比例</small>
      <b class="warn">{{ kpis.overlap_rate }}%</b>
      <span>当前生效批次：{{ kpis.active_run_id || '尚无生效批次' }}</span>
    </article>

    <!-- 图表卡片（复用 EChart.vue，占满 12 列） -->
    <article class="warm-card chart-card">
      <div class="card-head">
        <h3>压占构成与版本面积保留率趋势</h3>
        <button type="button" class="refresh-btn" @click="loadLedger">刷新账本</button>
      </div>
      <div class="chart-split">
        <div class="chart-pane">
          <EChart :option="overlapChartOption" height="250px" />
        </div>
        <div class="chart-pane">
          <EChart :option="retentionChartOption" height="250px" />
        </div>
      </div>
    </article>

    <!-- 证据账本表格（占满 12 列） -->
    <article class="warm-card table-card">
      <div class="card-head">
        <h3>空间审计证据账本（ledger.json）</h3>
        <span class="tip">所有运行图层同步落盘于 data/geo_audit/runs/，可用 QGIS 直接打开复核</span>
      </div>

      <p v-if="notice" class="notice-bar">{{ notice }}</p>

      <div class="table-wrap">
        <table class="ledger-table">
          <thead>
            <tr>
              <th>版本号</th>
              <th>时间</th>
              <th>项目 / 样例</th>
              <th>输入 / 底图版本</th>
              <th>状态</th>
              <th>参数（缓冲 / 最小图斑）</th>
              <th>质检 / 耗时</th>
              <th>面积保留率</th>
              <th>操作</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="row in ledgerRows" :key="row.run_id" :class="{ 'active-row': row.is_active }">
              <td>
                <b>{{ row.run_id }}</b>
                <span v-if="row.is_active" class="active-tag">当前生效</span>
              </td>
              <td>{{ row.timestamp }}</td>
              <td>{{ row.project_name }}</td>
              <td>
                <code>{{ row.input_hash }}</code>
                <div v-if="row.constraints_version?.version_tag" style="font-size: 11px; color: #64748b;">
                  {{ row.constraints_version.version_tag }}
                </div>
              </td>
              <td>
                <span class="status-pill" :class="statusClass(row.status)">{{ row.status }}</span>
              </td>
              <td>{{ row.params.buffer_m }}m / {{ row.params.min_area_m2 }}㎡</td>
              <td>
                <span style="font-size: 11.5px;">
                  {{ row.qc_record?.admission_passed === false ? '准入拦截' : (row.qc_record?.repair_applied ? '拓扑修复' : '质检通过') }}
                </span>
                <div v-if="row.timing_ms?.total !== undefined" style="font-size: 11px; color: #64748b;">
                  {{ row.timing_ms.total }} ms{{ row.reused_stages?.length ? ` · 复用${row.reused_stages.length}步` : '' }}
                </div>
              </td>
              <td>{{ row.metrics.retention_rate }}%</td>
              <td class="ops">
                <button
                  v-if="row.status !== 'BLOCKED' && !row.is_active"
                  type="button"
                  class="op-btn"
                  @click="handleRollback(row.run_id)"
                >
                  一键回滚
                </button>
                <a
                  v-if="row.status !== 'BLOCKED'"
                  :href="geoAuditApi.exportUrl(row.run_id, 'csv')"
                  target="_blank"
                  class="op-link"
                >
                  CSV
                </a>
                <a
                  v-if="row.status !== 'BLOCKED'"
                  :href="geoAuditApi.exportUrl(row.run_id, 'geojson')"
                  target="_blank"
                  class="op-link"
                >
                  GeoJSON
                </a>
              </td>
            </tr>
            <tr v-if="!ledgerRows.length">
              <td colspan="9" class="empty-cell">暂无审计记录，请前往“空间预审工作台”执行预审</td>
            </tr>
          </tbody>
        </table>
      </div>
    </article>
  </section>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import EChart from '../../components/EChart.vue'
import { geoAuditApi } from '../../api/geoAudit.js'

const kpis = ref({
  total_runs: 0,
  valid_runs: 0,
  blocked_runs: 0,
  active_run_id: null,
  retention_rate: 0,
  overlap_rate: 0,
  compliant_area_m2: 0,
  original_area_m2: 0,
})
const activeRun = ref(null)
const ledgerRows = ref([])
const notice = ref('')

function formatNum(val) {
  return Number(val || 0).toLocaleString('zh-CN', { maximumFractionDigits: 2 })
}

function statusClass(status) {
  if (status === 'PASSED') return 'pill-ok'
  if (status === 'RECOMPUTED' || status === 'REPAIRED') return 'pill-warn'
  if (status === 'BLOCKED') return 'pill-bad'
  return ''
}

const overlapChartOption = computed(() => {
  const overlaps = activeRun.value?.overlaps || []
  const names = overlaps.length ? overlaps.map((o) => o.name) : ['生态保护红线', '永久基本农田', '公益林地']
  const values = overlaps.length ? overlaps.map((o) => o.overlap_area_m2) : [0, 0, 0]
  return {
    title: { text: '当前生效版本三类约束压占面积 (㎡)', left: 'left', textStyle: { fontSize: 13, color: '#243634' } },
    tooltip: { trigger: 'axis' },
    grid: { left: 48, right: 20, top: 44, bottom: 28 },
    xAxis: { type: 'category', data: names },
    yAxis: { type: 'value', name: '㎡' },
    series: [
      {
        type: 'bar',
        barWidth: 34,
        data: values,
        itemStyle: {
          color: (params) => ['#2563eb', '#0ea5e9', '#38bdf8'][params.dataIndex % 3],
          borderRadius: [6, 6, 0, 0],
        },
      },
    ],
  }
})

const retentionChartOption = computed(() => {
  const validDesc = ledgerRows.value.filter((r) => r.status !== 'BLOCKED').slice(0, 8).reverse()
  const labels = validDesc.length ? validDesc.map((r) => r.run_id.slice(-7)) : ['暂无']
  const rates = validDesc.length ? validDesc.map((r) => r.metrics.retention_rate) : [0]
  return {
    title: { text: '历史有效批次面积保留率 (%)', left: 'left', textStyle: { fontSize: 13, color: '#243634' } },
    tooltip: { trigger: 'axis' },
    grid: { left: 42, right: 20, top: 44, bottom: 28 },
    xAxis: { type: 'category', data: labels },
    yAxis: { type: 'value', min: 0, max: 100, name: '%' },
    series: [
      {
        type: 'line',
        smooth: true,
        data: rates,
        lineStyle: { color: '#1e88e5', width: 2.5 },
        itemStyle: { color: '#1e88e5' },
        areaStyle: { color: 'rgba(30, 136, 229, 0.16)' },
      },
    ],
  }
})

async function loadLedger() {
  try {
    const data = await geoAuditApi.init()
    kpis.value = data.kpis || kpis.value
    activeRun.value = data.active_run || null
    ledgerRows.value = data.ledger_rows || []
  } catch (err) {
    notice.value = err.message || '加载账本失败'
  }
}

async function handleRollback(runId) {
  try {
    const data = await geoAuditApi.rollback(runId)
    kpis.value = data.kpis || kpis.value
    activeRun.value = data.active_run || null
    ledgerRows.value = data.ledger_rows || []
    notice.value = `已将 ${runId} 设为当前生效版本。`
  } catch (err) {
    notice.value = err.message || '回滚失败'
  }
}

onMounted(() => {
  loadLedger()
})
</script>

<style scoped>
.ledger-grid {
  display: grid;
  grid-template-columns: repeat(12, minmax(0, 1fr));
  gap: 16px;
}
.kpi-card {
  grid-column: span 4;
  padding: 18px 20px;
  border: 1px solid #cfe3f6;
  border-radius: 16px;
  background: rgba(255, 255, 255, 0.92);
  box-shadow: 0 6px 20px rgba(30, 136, 229, 0.06);
  display: grid;
  gap: 6px;
}
.kpi-card small {
  font-size: 12px;
  color: #5b7896;
  font-weight: 700;
}
.kpi-card b {
  font-size: 26px;
  color: #0f2942;
}
.kpi-card b.ok { color: #1e88e5; }
.kpi-card b.warn { color: #0284c7; }
.kpi-card span {
  font-size: 12px;
  color: #5b7896;
}
.warm-card {
  grid-column: span 12;
  padding: 18px 20px;
  border: 1px solid #cfe3f6;
  border-radius: 16px;
  background: rgba(255, 255, 255, 0.92);
  box-shadow: 0 6px 20px rgba(30, 136, 229, 0.06);
}
.card-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 12px;
}
.card-head h3 {
  margin: 0;
  font-size: 15px;
  font-weight: 800;
  color: #0f2942;
}
.tip {
  font-size: 12px;
  color: #5b7896;
}
.refresh-btn {
  padding: 5px 12px;
  border: 1px solid #90caf9;
  border-radius: 8px;
  background: #f5faff;
  color: #1565c0;
  font-size: 12px;
  font-weight: 700;
}
.chart-split {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 16px;
}
@media (max-width: 1080px) {
  .kpi-card { grid-column: span 12; }
  .chart-split { grid-template-columns: 1fr; }
}
.chart-pane {
  padding: 10px;
  border-radius: 12px;
  background: #f8fbff;
  border: 1px solid #dfeefb;
}
.notice-bar {
  margin: 0 0 10px;
  padding: 8px 12px;
  border-radius: 8px;
  background: #eaf4ff;
  color: #1565c0;
  font-size: 12.5px;
  font-weight: 700;
}
.table-wrap {
  overflow-x: auto;
}
.ledger-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 12.5px;
}
.ledger-table th,
.ledger-table td {
  padding: 9px 10px;
  border-bottom: 1px solid #e3effa;
  text-align: left;
  white-space: nowrap;
}
.ledger-table th {
  color: #4a6580;
  font-weight: 800;
}
.active-row {
  background: #eef6ff;
}
.active-tag {
  margin-left: 6px;
  padding: 2px 6px;
  border-radius: 999px;
  background: #1e88e5;
  color: #fff;
  font-size: 10.5px;
}
.status-pill {
  padding: 2px 8px;
  border-radius: 999px;
  font-size: 11px;
  font-weight: 700;
}
.pill-ok { background: #e3f2fd; color: #1565c0; }
.pill-warn { background: #e0f2fe; color: #0369a1; }
.pill-bad { background: #ffe4e6; color: #be123c; }
.ops {
  display: flex;
  gap: 8px;
  align-items: center;
}
.op-btn {
  padding: 4px 9px;
  border: 1px solid #1e88e5;
  border-radius: 6px;
  background: #fff;
  color: #1565c0;
  font-size: 11.5px;
  font-weight: 700;
}
.op-link {
  color: #1565c0;
  font-size: 11.5px;
  font-weight: 700;
  text-decoration: underline;
}
.empty-cell {
  text-align: center !important;
  color: #7c95ad;
  padding: 20px !important;
}
</style>
