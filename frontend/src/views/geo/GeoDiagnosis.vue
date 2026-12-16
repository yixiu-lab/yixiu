<template>
  <section class="diag-grid">
    <!-- 顶部链路引导条 -->
    <article class="sky-card diag-banner">
      <div>
        <h3>空间冲突诊断与避让方案比选</h3>
        <p>
          基于当前生效批次
          <b>{{ activeRun?.run_id || '尚无生效批次' }}</b>
          进行约束底图核查与多梯度缓冲敏感性评估，辅助规划师权衡“红线避让距离”与“可用面积保留率”。
        </p>
      </div>
      <button type="button" class="sky-btn" :disabled="loading" @click="loadData">
        {{ loading ? '刷新中...' : '同步最新审计数据' }}
      </button>
    </article>

    <!-- 左侧：三类约束底图核查明细（6 列） -->
    <article class="sky-card span-6">
      <div class="card-head">
        <h3>三类约束底图空间核查</h3>
        <span class="sky-pill">WGS84 / Albers</span>
      </div>

      <div class="constraint-cards">
        <div v-for="item in constraintRows" :key="item.key" class="constraint-item">
          <div class="c-top">
            <span class="c-name">
              <i class="c-dot" :style="{ background: item.color }"></i>
              {{ item.name }}
            </span>
            <span class="c-level">{{ item.level }}</span>
          </div>
          <div class="c-metrics">
            <div>
              <small>压占面积</small>
              <b>{{ formatNum(item.overlap_area_m2) }} ㎡</b>
            </div>
            <div>
              <small>占红线比例</small>
              <b :class="item.overlap_rate > 0 ? 'text-warn' : 'text-ok'">{{ item.overlap_rate }}%</b>
            </div>
            <div>
              <small>冲突图斑数</small>
              <b>{{ item.patch_count }} 处</b>
            </div>
          </div>
          <div class="c-classes">
            涉及地类：{{ item.land_classes?.length ? item.land_classes.join('、') : '当前无空间压占冲突' }}
          </div>
        </div>
      </div>
      <div class="c-classes" style="margin-top: 10px; padding: 8px 10px; border-radius: 8px; background: #f8fbff; border: 1px solid #dbeafe;">
        <b>底图间交叉重叠检查：</b>
        <span v-if="activeRun?.cross_overlaps?.length">
          {{ activeRun.cross_overlaps.map((c) => `${c.pair_label}（${formatNum(c.overlap_area_m2)} ㎡）`).join('；') }}
        </span>
        <span v-else>三类保护红线在项目范围内无交叉重叠冲突</span>
      </div>
    </article>

    <!-- 右侧：多梯度避让缓冲敏感性分析（6 列） -->
    <article class="sky-card span-6">
      <div class="card-head">
        <h3>避让缓冲梯度模拟（0m ~ 200m）</h3>
        <button
          type="button"
          class="sky-btn-outline"
          :disabled="simulating || !activeRun"
          @click="runGradientSim"
        >
          {{ simulating ? '模拟计算中...' : '一键跑多梯度对比' }}
        </button>
      </div>
      <p class="sim-desc">
        在保持当前输入红线不变的前提下，自动试算 0m、50m、100m、150m、200m 缓冲距离下的面积保留率变化趋势。
      </p>
      <div class="chart-box">
        <EChart :option="simChartOption" height="250px" />
      </div>
    </article>

    <!-- 底部：历史有效方案横向比选表（12 列） -->
    <article class="sky-card span-12">
      <div class="card-head">
        <h3>多批次方案横向比选</h3>
        <span class="tip">对比不同参数组合下的合规可用面积与碎图斑清理效果</span>
      </div>
      <div class="table-wrap">
        <table class="sky-table">
          <thead>
            <tr>
              <th>批次编号</th>
              <th>项目 / 样例</th>
              <th>避让缓冲 (m)</th>
              <th>最小图斑 (㎡)</th>
              <th>原始面积 (㎡)</th>
              <th>总压占面积 (㎡)</th>
              <th>合规可用面积 (㎡)</th>
              <th>面积保留率</th>
              <th>状态</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="row in validRuns" :key="row.run_id" :class="{ 'is-active': row.is_active }">
              <td>
                <b>{{ row.run_id }}</b>
                <span v-if="row.is_active" class="active-tag">当前生效</span>
              </td>
              <td>{{ row.project_name }}</td>
              <td>{{ row.params.buffer_m }}</td>
              <td>{{ row.params.min_area_m2 }}</td>
              <td>{{ formatNum(row.metrics.original_area_m2) }}</td>
              <td>{{ formatNum(row.metrics.overlap_area_m2) }}</td>
              <td>{{ formatNum(row.metrics.compliant_area_m2) }}</td>
              <td><b>{{ row.metrics.retention_rate }}%</b></td>
              <td><span class="sky-pill">{{ row.status }}</span></td>
            </tr>
            <tr v-if="!validRuns.length">
              <td colspan="9" class="empty-cell">暂无有效方案记录，请先在「首页工作台」执行空间预审</td>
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

const loading = ref(false)
const simulating = ref(false)
const constraints = ref({})
const activeRun = ref(null)
const ledgerRows = ref([])
const simResults = ref([])

const validRuns = computed(() => ledgerRows.value.filter((r) => r.status !== 'BLOCKED'))

const constraintRows = computed(() => {
  const overlaps = activeRun.value?.overlaps || []
  if (overlaps.length) return overlaps
  return Object.values(constraints.value).map((c) => ({
    key: c.meta.key,
    name: c.meta.name,
    color: c.meta.color,
    level: c.meta.level,
    overlap_area_m2: 0,
    overlap_rate: 0,
    patch_count: 0,
    land_classes: [],
  }))
})

const simChartOption = computed(() => {
  const points = simResults.value.length
    ? simResults.value
    : [
        { buffer: '0m', rate: activeRun.value?.params?.buffer_m === 0 ? activeRun.value.metrics.retention_rate : 0 },
        { buffer: '50m', rate: activeRun.value?.params?.buffer_m === 50 ? activeRun.value.metrics.retention_rate : 0 },
        { buffer: '100m', rate: activeRun.value?.params?.buffer_m === 100 ? activeRun.value.metrics.retention_rate : 0 },
        { buffer: '150m', rate: 0 },
        { buffer: '200m', rate: 0 },
      ]
  return {
    tooltip: { trigger: 'axis' },
    grid: { left: 45, right: 20, top: 24, bottom: 28 },
    xAxis: { type: 'category', data: points.map((p) => p.buffer) },
    yAxis: { type: 'value', min: 0, max: 100, name: '%' },
    series: [
      {
        name: '面积保留率',
        type: 'line',
        smooth: true,
        data: points.map((p) => p.rate),
        lineStyle: { color: '#1e88e5', width: 3 },
        itemStyle: { color: '#1e88e5' },
        areaStyle: { color: 'rgba(30, 136, 229, 0.16)' },
      },
    ],
  }
})

function formatNum(val) {
  return Number(val || 0).toLocaleString('zh-CN', { maximumFractionDigits: 2 })
}

async function loadData() {
  loading.value = true
  try {
    const data = await geoAuditApi.init()
    constraints.value = data.constraints || {}
    activeRun.value = data.active_run || null
    ledgerRows.value = data.ledger_rows || []
  } finally {
    loading.value = false
  }
}

async function runGradientSim() {
  if (!activeRun.value?.layers?.original || simulating.value) return
  simulating.value = true
  try {
    const buffers = [0, 50, 100, 150, 200]
    const minArea = activeRun.value.params?.min_area_m2 ?? 1000
    const res = await geoAuditApi.simulate({
      run_id: activeRun.value.run_id,
      geojson: activeRun.value.layers.original,
      buffers,
      min_area_m2: minArea,
    })
    simResults.value = res.points || []
  } finally {
    simulating.value = false
  }
}

onMounted(() => {
  loadData()
})
</script>

<style scoped>
.diag-grid {
  display: grid;
  grid-template-columns: repeat(12, minmax(0, 1fr));
  gap: 16px;
}
.sky-card {
  grid-column: span 12;
  padding: 18px 20px;
  border: 1px solid #cfe3f6;
  border-radius: 16px;
  background: rgba(255, 255, 255, 0.92);
  box-shadow: 0 6px 20px rgba(30, 136, 229, 0.06);
}
.span-6 {
  grid-column: span 6;
}
.span-12 {
  grid-column: span 12;
}
@media (max-width: 1120px) {
  .span-6 {
    grid-column: span 12;
  }
}
.diag-banner {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  background: linear-gradient(120deg, #ffffff 0%, #eaf4ff 100%);
}
.diag-banner h3 {
  margin: 0 0 6px;
  font-size: 16px;
  color: #0f2942;
}
.diag-banner p {
  margin: 0;
  font-size: 13px;
  color: #4a6580;
}
.card-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  margin-bottom: 12px;
}
.card-head h3 {
  margin: 0;
  font-size: 15px;
  font-weight: 800;
  color: #0f2942;
}
.sky-pill {
  padding: 3px 10px;
  border-radius: 999px;
  background: #e6f2ff;
  color: #1565c0;
  font-size: 11.5px;
  font-weight: 700;
}
.sky-btn {
  padding: 9px 16px;
  border: 0;
  border-radius: 10px;
  background: #1e88e5;
  color: #fff;
  font-size: 13px;
  font-weight: 700;
  white-space: nowrap;
}
.sky-btn-outline {
  padding: 6px 12px;
  border: 1px solid #90caf9;
  border-radius: 9px;
  background: #f5faff;
  color: #1565c0;
  font-size: 12px;
  font-weight: 700;
}
.constraint-cards {
  display: grid;
  gap: 10px;
}
.constraint-item {
  padding: 12px 14px;
  border: 1px solid #dcebfa;
  border-radius: 12px;
  background: #f8fbff;
}
.c-top {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}
.c-name {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  font-weight: 800;
  font-size: 13.5px;
  color: #0f2942;
}
.c-dot {
  width: 10px;
  height: 10px;
  border-radius: 50%;
}
.c-level {
  font-size: 11.5px;
  color: #5b7896;
  font-weight: 700;
}
.c-metrics {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 8px;
  margin-bottom: 6px;
}
.c-metrics small {
  display: block;
  font-size: 11px;
  color: #67839e;
}
.c-metrics b {
  font-size: 13px;
  color: #0f2942;
}
.text-warn { color: #1d4ed8 !important; }
.text-ok { color: #0284c7 !important; }
.c-classes {
  font-size: 11.5px;
  color: #536f8c;
}
.sim-desc {
  margin: 0 0 10px;
  font-size: 12px;
  color: #5b7896;
}
.chart-box {
  padding: 8px;
  border-radius: 12px;
  border: 1px solid #e1effb;
  background: #f9fcff;
}
.tip {
  font-size: 12px;
  color: #5b7896;
}
.table-wrap {
  overflow-x: auto;
}
.sky-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 12.5px;
}
.sky-table th,
.sky-table td {
  padding: 9px 10px;
  border-bottom: 1px solid #e3effa;
  text-align: left;
  white-space: nowrap;
}
.sky-table th {
  color: #4a6580;
  font-weight: 800;
}
.is-active {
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
.empty-cell {
  text-align: center !important;
  color: #7c95ad;
  padding: 18px !important;
}
</style>
