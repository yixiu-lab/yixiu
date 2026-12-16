<template>
  <section class="workspace-shell">
    <!-- 顶部横跨 12 列：4 步确定性 GIS 流水线状态条 -->
    <article class="sky-card pipeline-bar">
      <div class="pipeline-head">
        <div class="pipeline-title">
          <h3>确定性 GIS 预审流水线</h3>
          <span v-if="activeRun?.partial_recompute" class="badge-warn">
            局部重算：复用 {{ (activeRun.reused_stages || []).join('+') || 'Step1-2' }}
          </span>
          <span v-else-if="activeRun" class="badge-soft">当前批次：{{ activeRun.run_id }}</span>
          <span v-if="activeRun?.constraints_version?.version_tag" class="badge-soft">
            底图 {{ activeRun.constraints_version.version_tag }}
          </span>
        </div>
        <div v-if="activeRun" class="pipeline-kpis">
          <span>原始 <b>{{ formatNum(activeRun.metrics.original_area_m2) }}</b> ㎡</span>
          <span>压占 <b class="text-danger">{{ activeRun.metrics.overlap_rate }}%</b></span>
          <span>保留率 <b class="text-ok">{{ activeRun.metrics.retention_rate }}%</b></span>
          <span v-if="activeRun.timing_ms?.total !== undefined">耗时 <b>{{ activeRun.timing_ms.total }}</b> ms</span>
        </div>
      </div>

      <div class="pipeline-steps">
        <div v-for="st in displaySteps" :key="st.step" class="p-step" :class="lightClass(st.status)">
          <div class="p-step-top">
            <span class="light-dot" :class="lightClass(st.status)"></span>
            <b>{{ st.step }} · {{ st.name }}</b>
            <em :class="lightClass(st.status)">{{ st.status }}</em>
          </div>
          <small :title="st.message">{{ st.message }}</small>
        </div>
      </div>
    </article>

    <!-- 下方 12 列黄金比例三栏工作区 (3 : 6 : 3) -->
    <div class="geo-grid">
      <!-- 左侧（3 列）：红线输入 + 参数控制 -->
      <div class="geo-col-left">
        <article class="sky-card">
          <div class="card-head">
            <h3>1. 选址红线输入</h3>
            <span class="badge-soft">{{ currentSourceLabel }}</span>
          </div>

          <div class="sample-list">
            <button
              v-for="item in samples"
              :key="item.key"
              type="button"
              class="sample-btn"
              :class="{ active: selectedSample === item.key && !uploadedGeojson }"
              @click="loadSample(item)"
            >
              <b>{{ item.label }}</b>
              <small>{{ item.desc }}</small>
            </button>
          </div>

          <label class="upload-box">
            <input type="file" accept=".geojson,.json" @change="handleFileUpload" />
            <span>+ 上传自定义 GeoJSON 红线</span>
          </label>
        </article>

        <article class="sky-card">
          <div class="card-head">
            <h3>2. 避让与图斑参数</h3>
          </div>

          <div class="slider-group">
            <div class="slider-row">
              <label>避让缓冲距离</label>
              <b>{{ bufferM }} m</b>
            </div>
            <input v-model.number="bufferM" type="range" min="0" max="300" step="10" />
          </div>

          <div class="slider-group">
            <div class="slider-row">
              <label>最小保留图斑面积</label>
              <b>{{ minAreaM2 }} ㎡</b>
            </div>
            <input v-model.number="minAreaM2" type="range" min="0" max="10000" step="200" />
          </div>

          <button type="button" class="primary-run-btn" :disabled="running" @click="executeAudit">
            {{ running ? '空间计算中...' : '执行 4 步空间预审' }}
          </button>
          <p v-if="errorMsg" class="err-tip">{{ errorMsg }}</p>
        </article>
      </div>

      <!-- 中间（6 列）：超大视野 GeoMap 交互地图 -->
      <div class="geo-col-mid">
        <GeoMap
          :constraints="constraints"
          :original-layer="previewOriginal"
          :overlap-layer="activeRun?.layers?.overlap || null"
          :compliant-layer="activeRun?.layers?.compliant || null"
        />
      </div>

      <!-- 右侧（3 列）：智能体调度 + 压占明细与导出 -->
      <div class="geo-col-right">
        <article class="sky-card">
          <div class="card-head">
            <h3>空间审计智能体</h3>
            <span class="badge-soft">{{ agentEngineLabel }}</span>
          </div>

          <div class="quick-prompts">
            <button type="button" @click="sendQuickPrompt('预审正常样例并外扩避让100米')">
              预审正常并外扩100m
            </button>
            <button type="button" @click="sendQuickPrompt('最小保留面积设为2000平米触发局部重算')">
              最小图斑2000㎡
            </button>
            <button type="button" @click="sendQuickPrompt('回滚上一版')">
              回滚上一版
            </button>
          </div>

          <form class="agent-form" @submit.prevent="askAgent">
            <textarea
              v-model.trim="agentInput"
              rows="2"
              placeholder="输入指令：如“预审正常样例并外扩避让100米”或“回滚上一版”"
            ></textarea>
            <button type="submit" :disabled="agentBusy || !agentInput">
              {{ agentBusy ? '调度中...' : '发送指令' }}
            </button>
          </form>

          <div class="diagnosis-box">
            <div class="diag-title">诊断结论</div>
            <pre class="diag-text">{{ agentReply }}</pre>
          </div>
        </article>

        <article class="sky-card">
          <div class="card-head">
            <h3>压占明细与导出</h3>
          </div>

          <table class="overlap-table">
            <thead>
              <tr>
                <th>约束底图</th>
                <th>压占(㎡)</th>
                <th>占比</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="row in activeRun?.overlaps || []" :key="row.key">
                <td>
                  <i class="dot" :style="{ background: row.color }"></i>
                  {{ row.name }}
                </td>
                <td>{{ formatNum(row.overlap_area_m2) }}</td>
                <td>{{ row.overlap_rate }}%</td>
              </tr>
              <tr v-if="!activeRun?.overlaps?.length">
                <td colspan="3" class="empty-cell">暂无压占明细，请先执行预审</td>
              </tr>
            </tbody>
          </table>

          <div v-if="activeRun?.cross_overlaps?.length" class="cross-alert">
            <b>底图间交叉重叠冲突（已去重）</b>
            <div v-for="c in activeRun.cross_overlaps" :key="c.pair_label" class="cross-item">
              {{ c.pair_label }}：{{ formatNum(c.overlap_area_m2) }} ㎡（{{ c.overlap_rate }}%）
            </div>
          </div>

          <div v-if="activeRun && activeRun.status !== 'BLOCKED' && activeRun.action_plan" class="action-plan-box">
            <div class="plan-head">
              <b>可落地光伏选址修改方案</b>
              <span>预估 {{ Number(activeRun.action_plan.estimated_total_mw || 0).toFixed(2) }} MWp</span>
            </div>
            <div class="plan-meta">
              主选 {{ activeRun.action_plan.primary_parcels }} 块 · 次选 {{ activeRun.action_plan.secondary_parcels }} 块 · 剔除碎斑 {{ formatNum(activeRun.action_plan.removed_slivers_area_m2) }} ㎡
            </div>
            <ul class="plan-list">
              <li v-for="(rec, idx) in activeRun.action_plan.recommendations" :key="idx">{{ rec }}</li>
            </ul>
          </div>

          <div v-if="activeRun && activeRun.status !== 'BLOCKED'" class="export-row">
            <a :href="geoAuditApi.exportUrl(activeRun.run_id, 'csv')" target="_blank" class="export-btn">
              导出 CSV
            </a>
            <a :href="geoAuditApi.exportUrl(activeRun.run_id, 'geojson')" target="_blank" class="export-btn primary">
              导出 GeoJSON
            </a>
          </div>
        </article>
      </div>
    </div>
  </section>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import GeoMap from '../../components/GeoMap.vue'
import { geoAuditApi } from '../../api/geoAudit.js'

const constraints = ref({})
const samples = ref([])
const activeRun = ref(null)

const selectedSample = ref('normal')
const uploadedGeojson = ref(null)
const uploadedName = ref('')
const bufferM = ref(50)
const minAreaM2 = ref(1000)

const running = ref(false)
const errorMsg = ref('')

const agentInput = ref('')
const agentBusy = ref(false)
const agentEngine = ref('rule_engine')
const agentReply = ref('可载入测试样例或直接输入自然语言指令（如“预审正常样例并外扩避让100米”）开始空间合规审计。')

const defaultSteps = [
  { step: 'Step1', name: '空间准入', status: 'PENDING', message: '待校验 WGS84 坐标与轴顺序' },
  { step: 'Step2', name: '拓扑修复与投影', status: 'PENDING', message: '待检查自相交并转 Albers 投影' },
  { step: 'Step3', name: '多要素并联求交', status: 'PENDING', message: '待计算生态/农田/林地压占' },
  { step: 'Step4', name: '差集避让与清理', status: 'PENDING', message: '待生成避让建议与保留率' },
]

const displaySteps = computed(() => activeRun.value?.steps || defaultSteps)

const currentSourceLabel = computed(() => {
  if (uploadedGeojson.value) return uploadedName.value || '已上传红线'
  const found = samples.value.find((s) => s.key === selectedSample.value)
  return found ? found.key : '未选择'
})

const previewOriginal = computed(() => {
  if (activeRun.value?.layers?.original) return activeRun.value.layers.original
  if (uploadedGeojson.value) return uploadedGeojson.value
  const found = samples.value.find((s) => s.key === selectedSample.value)
  return found?.geojson || null
})

const agentEngineLabel = computed(() =>
  agentEngine.value.startsWith('ai_gateway') ? 'AI 网关在线' : '内置规则引擎'
)

function lightClass(status) {
  if (status === 'PASSED' || status === 'RETAINED') return 'is-green'
  if (status === 'RECOMPUTED' || status === 'REPAIRED') return 'is-yellow'
  if (status === 'BLOCKED') return 'is-red'
  return 'is-gray'
}

function formatNum(val) {
  return Number(val || 0).toLocaleString('zh-CN', { maximumFractionDigits: 2 })
}

async function fetchInit() {
  try {
    const data = await geoAuditApi.init()
    constraints.value = data.constraints || {}
    samples.value = data.samples || []
    if (data.active_run) {
      activeRun.value = data.active_run
      bufferM.value = data.active_run.params?.buffer_m ?? 50
      minAreaM2.value = data.active_run.params?.min_area_m2 ?? 1000
    } else {
      try {
        const saved = JSON.parse(window.localStorage?.getItem('geo-audit-user-prefs-v1') || '{}')
        if (typeof saved.defaultBufferM === 'number') bufferM.value = saved.defaultBufferM
        if (typeof saved.defaultMinAreaM2 === 'number') minAreaM2.value = saved.defaultMinAreaM2
      } catch (_e) {}
    }
  } catch (err) {
    errorMsg.value = err.message || '初始化加载失败'
  }
}

function loadSample(item) {
  selectedSample.value = item.key
  uploadedGeojson.value = null
  uploadedName.value = ''
  errorMsg.value = ''
}

function handleFileUpload(event) {
  const file = event.target.files?.[0]
  if (!file) return
  const reader = new FileReader()
  reader.onload = () => {
    try {
      const parsed = JSON.parse(String(reader.result || '{}'))
      uploadedGeojson.value = parsed
      uploadedName.value = file.name
      selectedSample.value = ''
      errorMsg.value = ''
    } catch (_e) {
      errorMsg.value = '上传的文件不是合法的 JSON / GeoJSON 格式'
    }
  }
  reader.readAsText(file, 'utf-8')
}

async function executeAudit() {
  running.value = true
  errorMsg.value = ''
  try {
    const payload = {
      buffer_m: bufferM.value,
      min_area_m2: minAreaM2.value,
    }
    if (uploadedGeojson.value) {
      payload.geojson = uploadedGeojson.value
      payload.project_name = uploadedName.value
    } else {
      payload.sample_name = selectedSample.value || 'normal'
    }
    const data = await geoAuditApi.runAudit(payload)
    activeRun.value = data.run
    if (data.run?.status === 'BLOCKED') {
      agentReply.value = `门控拦截：${data.run.steps?.[0]?.message || '空间准入校验未通过'}`
    }
  } catch (err) {
    errorMsg.value = err.message || '执行预审失败'
  } finally {
    running.value = false
  }
}

function sendQuickPrompt(text) {
  agentInput.value = text
  askAgent()
}

async function askAgent() {
  if (!agentInput.value || agentBusy.value) return
  agentBusy.value = true
  errorMsg.value = ''
  try {
    const ctx = {
      sample_name: uploadedGeojson.value ? '' : selectedSample.value,
      geojson: uploadedGeojson.value || undefined,
      buffer_m: bufferM.value,
      min_area_m2: minAreaM2.value,
    }
    const data = await geoAuditApi.askAgent(agentInput.value, ctx)
    agentReply.value = data.reply || '已完成调度。'
    agentEngine.value = data.engine || 'rule_engine'
    const nextRun = data.run || data.active_run
    if (nextRun) {
      activeRun.value = nextRun
      if (nextRun.params) {
        bufferM.value = nextRun.params.buffer_m ?? bufferM.value
        minAreaM2.value = nextRun.params.min_area_m2 ?? minAreaM2.value
      }
    }
  } catch (err) {
    errorMsg.value = err.message || '智能体调用失败'
  } finally {
    agentBusy.value = false
  }
}

onMounted(() => {
  fetchInit()
})
</script>

<style scoped>
.workspace-shell {
  display: grid;
  gap: 14px;
}
.sky-card {
  padding: 15px 16px;
  border: 1px solid #cfe3f6;
  border-radius: 16px;
  background: rgba(255, 255, 255, 0.94);
  box-shadow: 0 6px 20px rgba(30, 136, 229, 0.06);
}
.pipeline-bar {
  display: grid;
  gap: 10px;
  background: linear-gradient(115deg, #ffffff 0%, #edf6ff 100%);
}
.pipeline-head {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
}
.pipeline-title {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 10px;
}
.pipeline-title h3 {
  margin: 0;
  font-size: 14.5px;
  font-weight: 800;
  color: #0f2942;
}
.pipeline-kpis {
  display: flex;
  flex-wrap: wrap;
  gap: 16px;
  font-size: 12.5px;
  color: #4a6580;
}
.pipeline-kpis b {
  color: #0f2942;
  font-size: 13.5px;
}
.pipeline-steps {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 10px;
}
@media (max-width: 1120px) {
  .pipeline-steps {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}
.p-step {
  padding: 9px 11px;
  border-radius: 11px;
  background: #ffffff;
  border: 1px solid #dcebfa;
  display: grid;
  gap: 4px;
}
.p-step.is-green { border-color: #bae6fd; background: #f0f9ff; }
.p-step.is-yellow { border-color: #7dd3fc; background: #e0f2fe; }
.p-step.is-red { border-color: #fecdd3; background: #fff1f2; }
.p-step-top {
  display: flex;
  align-items: center;
  gap: 7px;
  font-size: 12px;
  color: #0f2942;
}
.p-step-top em {
  margin-left: auto;
  font-style: normal;
  font-weight: 800;
  font-size: 10.5px;
}
.p-step-top em.is-green { color: #0284c7; }
.p-step-top em.is-yellow { color: #0369a1; }
.p-step-top em.is-red { color: #e11d48; }
.p-step-top em.is-gray { color: #64748b; }
.p-step small {
  font-size: 11px;
  color: #536f8c;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.geo-grid {
  display: grid;
  grid-template-columns: repeat(12, minmax(0, 1fr));
  gap: 14px;
  align-items: stretch;
}
.geo-col-left {
  grid-column: span 3;
  display: flex;
  flex-direction: column;
  gap: 14px;
}
.geo-col-mid {
  grid-column: span 6;
  min-height: 580px;
}
.geo-col-right {
  grid-column: span 3;
  display: flex;
  flex-direction: column;
  gap: 14px;
}
@media (max-width: 1280px) {
  .geo-col-left,
  .geo-col-mid,
  .geo-col-right {
    grid-column: span 12;
  }
}
.card-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  margin-bottom: 10px;
}
.card-head h3 {
  margin: 0;
  font-size: 14px;
  font-weight: 800;
  color: #0f2942;
}
.badge-soft {
  padding: 2px 8px;
  border-radius: 999px;
  background: #e6f2ff;
  color: #1565c0;
  font-size: 11px;
  font-weight: 700;
}
.badge-warn {
  padding: 2px 8px;
  border-radius: 999px;
  background: #e0f2fe;
  color: #0369a1;
  font-size: 11px;
  font-weight: 700;
}
.sample-list {
  display: grid;
  gap: 7px;
}
.sample-btn {
  text-align: left;
  padding: 8px 10px;
  border: 1px solid #dcebfa;
  border-radius: 10px;
  background: #f8fbff;
  display: grid;
  gap: 2px;
  transition: border-color 0.16s, background 0.16s;
}
.sample-btn b {
  font-size: 12px;
  color: #0f2942;
}
.sample-btn small {
  font-size: 11px;
  color: #5b7896;
}
.sample-btn.active {
  border-color: #1e88e5;
  background: #eaf4ff;
}
.upload-box {
  margin-top: 9px;
  display: block;
  text-align: center;
  padding: 8px;
  border: 1px dashed #90caf9;
  border-radius: 10px;
  background: #ffffff;
  color: #1565c0;
  font-size: 12px;
  font-weight: 700;
  cursor: pointer;
}
.upload-box input {
  display: none;
}
.slider-group {
  margin-bottom: 11px;
}
.slider-row {
  display: flex;
  justify-content: space-between;
  font-size: 12px;
  margin-bottom: 4px;
  color: #294661;
}
.slider-group input[type='range'] {
  width: 100%;
  accent-color: #1e88e5;
}
.primary-run-btn {
  width: 100%;
  padding: 10px 14px;
  border: 0;
  border-radius: 10px;
  background: linear-gradient(135deg, #1e88e5, #0284c7);
  color: #fff;
  font-size: 13px;
  font-weight: 700;
  box-shadow: 0 4px 12px rgba(30, 136, 229, 0.25);
}
.primary-run-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}
.err-tip {
  margin: 8px 0 0;
  font-size: 12px;
  color: #c9302c;
}
.light-dot {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  flex: 0 0 auto;
}
.light-dot.is-green {
  background: #0ea5e9;
  box-shadow: 0 0 0 3px rgba(14, 165, 233, 0.18);
}
.light-dot.is-yellow {
  background: #2563eb;
  box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.18);
}
.light-dot.is-red {
  background: #e11d48;
  box-shadow: 0 0 0 3px rgba(225, 29, 72, 0.18);
}
.light-dot.is-gray {
  background: #b0c4d8;
}
.quick-prompts {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-bottom: 9px;
}
.quick-prompts button {
  padding: 4px 8px;
  border: 1px solid #cfe3f6;
  border-radius: 999px;
  background: #f5faff;
  color: #1565c0;
  font-size: 11px;
}
.agent-form {
  display: grid;
  gap: 8px;
}
.agent-form textarea {
  width: 100%;
  padding: 8px 10px;
  border: 1px solid #cfe3f6;
  border-radius: 10px;
  background: #ffffff;
  font-size: 12px;
  resize: vertical;
  outline: none;
}
.agent-form button {
  justify-self: end;
  padding: 6px 14px;
  border: 0;
  border-radius: 8px;
  background: #1e88e5;
  color: #fff;
  font-size: 12px;
  font-weight: 700;
}
.diagnosis-box {
  margin-top: 10px;
  padding: 10px 11px;
  border-radius: 10px;
  background: #f5faff;
  border: 1px solid #dcebfa;
  max-height: 200px;
  overflow-y: auto;
}
.diag-title {
  font-size: 11.5px;
  font-weight: 800;
  color: #1565c0;
  margin-bottom: 4px;
}
.diag-text {
  margin: 0;
  white-space: pre-wrap;
  word-break: break-word;
  font-family: inherit;
  font-size: 11.5px;
  line-height: 1.55;
  color: #1f3b57;
}
.text-danger { color: #dc2626 !important; }
.text-ok { color: #0284c7 !important; }
.overlap-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 11.5px;
}
.overlap-table th,
.overlap-table td {
  padding: 6px 4px;
  border-bottom: 1px solid #e3effa;
  text-align: left;
}
.overlap-table th {
  color: #4a6580;
  font-weight: 700;
}
.dot {
  display: inline-block;
  width: 8px;
  height: 8px;
  border-radius: 50%;
  margin-right: 4px;
}
.empty-cell {
  text-align: center !important;
  color: #7c95ad;
  padding: 14px 6px !important;
}
.export-row {
  display: flex;
  gap: 8px;
  margin-top: 10px;
}
.export-btn {
  flex: 1;
  text-align: center;
  padding: 7px 8px;
  border-radius: 8px;
  border: 1px solid #cfe3f6;
  background: #ffffff;
  color: #1565c0;
  font-size: 11.5px;
  font-weight: 700;
  text-decoration: none;
}
.export-btn.primary {
  background: #1e88e5;
  border-color: #1e88e5;
  color: #fff;
}
.cross-alert {
  margin-top: 8px;
  padding: 8px 10px;
  border-radius: 8px;
  border: 1px solid #fde68a;
  background: #fffbeb;
  color: #92400e;
  font-size: 11px;
  line-height: 1.45;
}
.cross-item {
  margin-top: 2px;
}
.action-plan-box {
  margin-top: 8px;
  padding: 9px 10px;
  border-radius: 8px;
  border: 1px solid #bae6fd;
  background: #f0f9ff;
  font-size: 11px;
  color: #0f3a5d;
}
.plan-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 4px;
}
.plan-head span {
  font-weight: 700;
  color: #0284c7;
}
.plan-meta {
  color: #4a6580;
  margin-bottom: 5px;
}
.plan-list {
  margin: 0;
  padding-left: 15px;
  line-height: 1.5;
}
</style>
