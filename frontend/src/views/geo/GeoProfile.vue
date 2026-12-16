<template>
  <section class="profile-grid">
    <!-- 顶部个人信息卡（12 列） -->
    <article class="sky-card profile-hero">
      <div class="avatar-circle">{{ initials }}</div>
      <div class="hero-info">
        <div class="name-line">
          <h2>{{ accountName }}</h2>
          <span class="role-badge">空间合规审计员 / 规划协作者</span>
        </div>
        <p>所属机构：自然资源空间预审中心 · 当前系统：GeoAudit-Agent</p>
        <div class="hero-stats">
          <span><b>{{ kpis.total_runs }}</b> 累计预审批次</span>
          <span><b>{{ kpis.valid_runs }}</b> 有效合规方案</span>
          <span><b>{{ kpis.blocked_runs }}</b> 门控拦截次数</span>
        </div>
      </div>
      <button type="button" class="logout-btn" @click="$emit('logout')">安全退出账号</button>
    </article>

    <!-- 左侧：默认空间预审参数偏好（6 列） -->
    <article class="sky-card span-6">
      <div class="card-head">
        <h3>默认预审参数偏好</h3>
        <span class="sky-pill">本地持久化</span>
      </div>
      <p class="sub-tip">设置后，“首页工作台”新建预审时将优先采用您的默认避让与图斑清理阈值。</p>

      <div class="pref-form">
        <label>
          <span>默认避让缓冲距离 (m)：<b>{{ prefs.defaultBufferM }} m</b></span>
          <input v-model.number="prefs.defaultBufferM" type="range" min="0" max="300" step="10" />
        </label>
        <label>
          <span>默认最小保留图斑面积 (㎡)：<b>{{ prefs.defaultMinAreaM2 }} ㎡</b></span>
          <input v-model.number="prefs.defaultMinAreaM2" type="range" min="0" max="10000" step="200" />
        </label>
        <div class="pref-actions">
          <button type="button" class="sky-btn" @click="savePrefs">保存个人偏好</button>
          <span v-if="savedTip" class="saved-tip">{{ savedTip }}</span>
        </div>
      </div>
    </article>

    <!-- 右侧：纯文件落盘与 QGIS 复核指引（6 列） -->
    <article class="sky-card span-6">
      <div class="card-head">
        <h3>数据落盘与 QGIS 复核规范</h3>
        <span class="sky-pill">零数据库架构</span>
      </div>
      <ul class="guide-list">
        <li>
          <b>约束底图目录</b>
          <code>server/backend/data/geo_audit/seed/</code>
          <small>包含生态保护红线、永久基本农田、公益林地（WGS84 GeoJSON）。</small>
        </li>
        <li>
          <b>运行产物图层</b>
          <code>server/backend/data/geo_audit/runs/</code>
          <small>每次有效运行均导出原始红线、压占红斑、避让建议红线三份 GeoJSON，可直接拖入 QGIS 复核。</small>
        </li>
        <li>
          <b>证据账本文件</b>
          <code>server/backend/data/geo_audit/ledger.json</code>
          <small>完整记录输入哈希、局部重算标记、指标汇总与版本回滚链路。</small>
        </li>
      </ul>
    </article>
  </section>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { geoAuditApi } from '../../api/geoAudit.js'

const props = defineProps({
  account: { type: String, default: 'yixiu' },
  userName: { type: String, default: '' },
})

defineEmits(['logout'])

const PREF_KEY = 'geo-audit-user-prefs-v1'
const kpis = ref({ total_runs: 0, valid_runs: 0, blocked_runs: 0 })
const savedTip = ref('')

const prefs = reactive({
  defaultBufferM: 50,
  defaultMinAreaM2: 1000,
})

const accountName = computed(() => props.userName || props.account || 'GeoAudit 审计员')
const initials = computed(() => String(accountName.value).slice(0, 2).toUpperCase())

function loadPrefs() {
  try {
    const raw = window.localStorage?.getItem(PREF_KEY)
    if (raw) {
      const parsed = JSON.parse(raw)
      if (typeof parsed.defaultBufferM === 'number') prefs.defaultBufferM = parsed.defaultBufferM
      if (typeof parsed.defaultMinAreaM2 === 'number') prefs.defaultMinAreaM2 = parsed.defaultMinAreaM2
    }
  } catch (_e) {
    // 忽略本地存储读取异常
  }
}

function savePrefs() {
  window.localStorage?.setItem(PREF_KEY, JSON.stringify({ ...prefs }))
  savedTip.value = '已保存，工作台新任务将生效。'
  window.setTimeout(() => { savedTip.value = '' }, 2500)
}

onMounted(async () => {
  loadPrefs()
  try {
    const data = await geoAuditApi.init()
    if (data.kpis) kpis.value = data.kpis
  } catch (_e) {
    // 忽略初始化失败
  }
})
</script>

<style scoped>
.profile-grid {
  display: grid;
  grid-template-columns: repeat(12, minmax(0, 1fr));
  gap: 16px;
}
.sky-card {
  grid-column: span 12;
  padding: 20px 22px;
  border: 1px solid #cfe3f6;
  border-radius: 16px;
  background: rgba(255, 255, 255, 0.92);
  box-shadow: 0 6px 20px rgba(30, 136, 229, 0.06);
}
.span-6 {
  grid-column: span 6;
}
@media (max-width: 1080px) {
  .span-6 {
    grid-column: span 12;
  }
}
.profile-hero {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 18px;
  background: linear-gradient(125deg, #ffffff 0%, #e7f3ff 100%);
}
.avatar-circle {
  width: 64px;
  height: 64px;
  border-radius: 18px;
  background: linear-gradient(135deg, #1e88e5, #42a5f5);
  color: #fff;
  display: grid;
  place-items: center;
  font-size: 22px;
  font-weight: 800;
  box-shadow: 0 8px 18px rgba(30, 136, 229, 0.24);
}
.hero-info {
  flex: 1;
  min-width: 240px;
}
.name-line {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 10px;
  margin-bottom: 4px;
}
.name-line h2 {
  margin: 0;
  font-size: 20px;
  color: #0f2942;
}
.role-badge {
  padding: 3px 10px;
  border-radius: 999px;
  background: #e1f0ff;
  color: #1565c0;
  font-size: 11.5px;
  font-weight: 700;
}
.hero-info p {
  margin: 0 0 10px;
  font-size: 13px;
  color: #4a6580;
}
.hero-stats {
  display: flex;
  flex-wrap: wrap;
  gap: 18px;
  font-size: 12.5px;
  color: #4a6580;
}
.hero-stats b {
  font-size: 16px;
  color: #1565c0;
  margin-right: 4px;
}
.logout-btn {
  padding: 9px 16px;
  border: 1px solid #f5b7b1;
  border-radius: 10px;
  background: #fff5f5;
  color: #c62828;
  font-size: 12.5px;
  font-weight: 700;
}
.card-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 10px;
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
.sub-tip {
  margin: 0 0 14px;
  font-size: 12.5px;
  color: #5b7896;
}
.pref-form {
  display: grid;
  gap: 14px;
}
.pref-form label {
  display: grid;
  gap: 6px;
  font-size: 13px;
  color: #294661;
}
.pref-form input[type='range'] {
  width: 100%;
  accent-color: #1e88e5;
}
.pref-actions {
  display: flex;
  align-items: center;
  gap: 12px;
}
.sky-btn {
  padding: 9px 18px;
  border: 0;
  border-radius: 10px;
  background: #1e88e5;
  color: #fff;
  font-size: 13px;
  font-weight: 700;
}
.saved-tip {
  font-size: 12.5px;
  color: #0284c7;
  font-weight: 700;
}
.guide-list {
  list-style: none;
  margin: 0;
  padding: 0;
  display: grid;
  gap: 10px;
}
.guide-list li {
  padding: 10px 12px;
  border-radius: 10px;
  border: 1px solid #dcebfa;
  background: #f8fbff;
  display: grid;
  gap: 3px;
}
.guide-list b {
  font-size: 13px;
  color: #0f2942;
}
.guide-list code {
  font-size: 12px;
  color: #1565c0;
}
.guide-list small {
  font-size: 11.5px;
  color: #5b7896;
}
</style>
