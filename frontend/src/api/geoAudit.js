/**
 * GeoAudit-Agent 前端接口封装
 * 独立对接 /api/geo_audit/*，不依赖 yixiuMock 回退数据
 */

const getApiHost = () => {
  if (typeof window === 'undefined') return 'http://127.0.0.1:5000'
  const { hostname, origin } = window.location
  if (hostname === '127.0.0.1' || hostname === 'localhost') {
    return `http://${hostname || '127.0.0.1'}:5000`
  }
  return origin
}

const GEO_BASE = `${getApiHost()}/api/geo_audit`

async function requestGeo(path, options = {}) {
  const response = await fetch(`${GEO_BASE}${path}`, {
    method: options.method || 'GET',
    headers: {
      'Content-Type': 'application/json',
      ...(options.headers || {}),
    },
    body: options.body ? JSON.stringify(options.body) : undefined,
  })
  const payload = await response.json().catch(() => ({}))
  if (!response.ok || (payload.code && payload.code >= 400)) {
    throw new Error(payload.message || `请求失败：${response.status}`)
  }
  return payload.data ?? payload
}

export const geoAuditApi = {
  /** 获取约束底图、测试样例、历史账本与 KPI 汇总 */
  init() {
    return requestGeo('/init')
  },

  /** 执行 4 步空间合规预审（支持局部重算） */
  runAudit(payload) {
    return requestGeo('/run', { method: 'POST', body: payload })
  },

  /** 多梯度避让缓冲只读模拟（不污染账本） */
  simulate(payload) {
    return requestGeo('/simulate', { method: 'POST', body: payload })
  },

  /** 调用轻量空间智能体接口 */
  askAgent(message, context = {}) {
    return requestGeo('/agent', { method: 'POST', body: { message, context } })
  },

  /** 回滚指定历史有效批次为当前生效版本 */
  rollback(runId) {
    return requestGeo(`/rollback/${encodeURIComponent(runId)}`, { method: 'POST' })
  },

  /** 生成导出文件下载地址（csv | geojson） */
  exportUrl(runId, type = 'csv') {
    return `${GEO_BASE}/export/${encodeURIComponent(runId)}?type=${encodeURIComponent(type)}`
  },
}
