<template>
  <div class="geo-map-wrap">
    <!-- 顶部图层与底图风格控制条 -->
    <div class="geo-layer-bar">
      <div class="layer-group">
        <span class="bar-title">专题图层</span>
        <label class="layer-chip">
          <input v-model="visibleLayers.constraints" type="checkbox" />
          <i class="swatch" style="background: #ef4444"></i>
          <span>约束底图</span>
        </label>
        <label class="layer-chip">
          <input v-model="visibleLayers.original" type="checkbox" />
          <i class="swatch" style="background: #2563eb"></i>
          <span>原始红线</span>
        </label>
        <label class="layer-chip">
          <input v-model="visibleLayers.overlap" type="checkbox" />
          <i class="swatch" style="background: #f43f5e"></i>
          <span>压占红斑</span>
        </label>
        <label class="layer-chip">
          <input v-model="visibleLayers.compliant" type="checkbox" />
          <i class="swatch" style="background: #10b981"></i>
          <span>避让建议</span>
        </label>
      </div>

      <div class="basemap-group">
        <select v-model="basemapMode" class="basemap-select" aria-label="切换底图风格">
          <option value="amap_vec">晴空矢量底图</option>
          <option value="amap_img">卫星影像底图</option>
          <option value="grid_only">纯净网格白板</option>
        </select>
        <button type="button" class="fit-btn" @click="fitToContent">居中全览</button>
      </div>
    </div>

    <!-- Leaflet 地图画布 -->
    <div ref="mapEl" class="geo-map-canvas" :class="{ 'grid-bg': basemapMode === 'grid_only' }"></div>

    <!-- 左下角悬浮信息条 -->
    <div class="geo-map-legend">
      <span class="leg-item"><i style="background: #e11d48"></i>生态保护红线</span>
      <span class="leg-item"><i style="background: #0284c7"></i>永久基本农田</span>
      <span class="leg-item"><i style="background: #0d9488"></i>公益林地</span>
      <span class="crs-tag">WGS84 可视化 · Albers 等面积审计</span>
    </div>
  </div>
</template>

<script setup>
import { nextTick, onBeforeUnmount, onMounted, reactive, ref, watch } from 'vue'
import L from 'leaflet'
import 'leaflet/dist/leaflet.css'

const props = defineProps({
  constraints: { type: Object, default: () => ({}) },
  originalLayer: { type: Object, default: null },
  overlapLayer: { type: Object, default: null },
  compliantLayer: { type: Object, default: null },
})

const mapEl = ref(null)
const basemapMode = ref('amap_vec')
let map = null
let baseTileLayer = null
let layerGroups = null

const visibleLayers = reactive({
  constraints: true,
  original: true,
  overlap: true,
  compliant: true,
})

function formatArea(areaM2) {
  const val = Number(areaM2 || 0)
  if (!val) return '-'
  const ha = (val / 10000).toFixed(2)
  return `${val.toLocaleString('zh-CN', { maximumFractionDigits: 2 })} ㎡（${ha} 公顷）`
}

function bindFeaturePopup(feature, layer, fallbackTitle) {
  const p = feature?.properties || {}
  const title = p.constraint_name || p.layer_name || fallbackTitle
  const landClass = p.land_class || p.project_name || '未标注地类'
  const level = p.protection_level ? `<div><b>管控等级：</b>${p.protection_level}</div>` : ''
  const areaVal = p.overlap_area_m2 ?? p.area_m2
  const areaLine = areaVal !== undefined ? `<div><b>精确面积：</b>${formatArea(areaVal)}</div>` : ''
  const bufferLine = p.buffer_m !== undefined ? `<div><b>避让缓冲：</b>${p.buffer_m} m</div>` : ''

  layer.bindPopup(
    `<div style="font-size:12px;line-height:1.65;min-width:180px;color:#0f2942;">
      <div style="font-weight:800;color:#1565c0;margin-bottom:4px;border-bottom:1px solid #e3effa;padding-bottom:3px;">${title}</div>
      <div><b>地类/名称：</b>${landClass}</div>
      ${level}
      ${areaLine}
      ${bufferLine}
    </div>`
  )
}

function updateBasemap() {
  if (!map) return
  if (baseTileLayer) {
    map.removeLayer(baseTileLayer)
    baseTileLayer = null
  }
  if (basemapMode.value === 'amap_vec') {
    baseTileLayer = L.tileLayer(
      'https://webrd0{s}.is.autonavi.com/appmaptile?lang=zh_cn&size=1&scale=1&style=8',
      { subdomains: ['1', '2', '3', '4'], maxZoom: 18, opacity: 0.85 }
    ).addTo(map)
  } else if (basemapMode.value === 'amap_img') {
    baseTileLayer = L.tileLayer(
      'https://webst0{s}.is.autonavi.com/appmaptile?style=6&x={x}&y={y}&z={z}',
      { subdomains: ['1', '2', '3', '4'], maxZoom: 18, opacity: 0.9 }
    ).addTo(map)
  }
}

function renderAllLayers() {
  if (!map || !layerGroups) return

  // 1. 约束底图
  layerGroups.constraints.clearLayers()
  if (visibleLayers.constraints && props.constraints) {
    Object.values(props.constraints).forEach((bundle) => {
      const meta = bundle?.meta || {}
      const fc = bundle?.geojson
      if (!fc?.features?.length) return
      L.geoJSON(fc, {
        style: () => ({
          color: meta.color || '#ef4444',
          weight: 1.8,
          dashArray: '5 4',
          fillColor: meta.color || '#ef4444',
          fillOpacity: 0.2,
        }),
        onEachFeature: (feat, lyr) => bindFeaturePopup(feat, lyr, meta.name || '约束底图'),
      }).addTo(layerGroups.constraints)
    })
  }

  // 2. 原始红线
  layerGroups.original.clearLayers()
  if (visibleLayers.original && props.originalLayer?.features?.length) {
    try {
      L.geoJSON(props.originalLayer, {
        style: () => ({
          color: '#1d4ed8',
          weight: 2.8,
          dashArray: '7 4',
          fillColor: '#3b82f6',
          fillOpacity: 0.09,
        }),
        onEachFeature: (feat, lyr) => bindFeaturePopup(feat, lyr, '原始项目红线'),
      }).addTo(layerGroups.original)
    } catch (_e) {}
  }

  // 3. 高亮压占红斑
  layerGroups.overlap.clearLayers()
  if (visibleLayers.overlap && props.overlapLayer?.features?.length) {
    L.geoJSON(props.overlapLayer, {
      style: () => ({
        color: '#be123c',
        weight: 2.2,
        fillColor: '#fb7185',
        fillOpacity: 0.58,
      }),
      onEachFeature: (feat, lyr) => bindFeaturePopup(feat, lyr, '空间压占冲突红斑'),
    }).addTo(layerGroups.overlap)
  }

  // 4. 避让后合规建议红线
  layerGroups.compliant.clearLayers()
  if (visibleLayers.compliant && props.compliantLayer?.features?.length) {
    L.geoJSON(props.compliantLayer, {
      style: () => ({
        color: '#047857',
        weight: 2.8,
        fillColor: '#10b981',
        fillOpacity: 0.36,
      }),
      onEachFeature: (feat, lyr) => bindFeaturePopup(feat, lyr, '避让后合规建议红线'),
    }).addTo(layerGroups.compliant)
  }
}

function fitToContent() {
  if (!map || !layerGroups) return
  const allBounds = L.latLngBounds([])
  Object.values(layerGroups).forEach((grp) => {
    grp.eachLayer((lyr) => {
      if (typeof lyr.getBounds === 'function') {
        const b = lyr.getBounds()
        if (b.isValid()) allBounds.extend(b)
      }
    })
  })
  if (allBounds.isValid()) {
    map.fitBounds(allBounds, { padding: [36, 36], maxZoom: 15 })
  } else {
    map.setView([30.508, 114.382], 13)
  }
}

onMounted(async () => {
  await nextTick()
  if (!mapEl.value) return
  map = L.map(mapEl.value, {
    center: [30.508, 114.382],
    zoom: 13,
    zoomControl: true,
    attributionControl: false,
  })

  L.control.scale({ imperial: false, position: 'bottomleft' }).addTo(map)
  updateBasemap()

  layerGroups = {
    constraints: L.layerGroup().addTo(map),
    original: L.layerGroup().addTo(map),
    overlap: L.layerGroup().addTo(map),
    compliant: L.layerGroup().addTo(map),
  }

  renderAllLayers()
  fitToContent()
})

watch(basemapMode, () => updateBasemap())

watch(
  () => [props.constraints, props.originalLayer, props.overlapLayer, props.compliantLayer],
  () => {
    renderAllLayers()
    fitToContent()
  },
  { deep: true }
)

watch(visibleLayers, () => renderAllLayers(), { deep: true })

onBeforeUnmount(() => {
  if (map) {
    map.remove()
    map = null
  }
})

defineExpose({ fitToContent })
</script>

<style scoped>
.geo-map-wrap {
  position: relative;
  display: flex;
  flex-direction: column;
  height: 100%;
  min-height: 580px;
  border: 1px solid #cfe3f6;
  border-radius: 16px;
  background: rgba(255, 255, 255, 0.96);
  box-shadow: 0 8px 24px rgba(30, 136, 229, 0.08);
  overflow: hidden;
}
.geo-layer-bar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  padding: 10px 14px;
  border-bottom: 1px solid #dfeefb;
  background: linear-gradient(90deg, #f4f9ff 0%, #ffffff 100%);
  font-size: 12px;
}
.layer-group,
.basemap-group {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
}
.bar-title {
  font-weight: 800;
  color: #0f2942;
}
.layer-chip {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 4px 10px;
  border: 1px solid #cfe3f6;
  border-radius: 999px;
  background: #ffffff;
  color: #1f3b57;
  cursor: pointer;
  user-select: none;
  transition: border-color 0.15s, background 0.15s;
}
.layer-chip:hover {
  border-color: #64b5f6;
  background: #f5faff;
}
.layer-chip input {
  margin: 0;
  accent-color: #1e88e5;
}
.swatch {
  width: 9px;
  height: 9px;
  border-radius: 3px;
  display: inline-block;
}
.basemap-select {
  padding: 4px 8px;
  border: 1px solid #cfe3f6;
  border-radius: 8px;
  background: #ffffff;
  color: #1565c0;
  font-size: 12px;
  font-weight: 700;
  outline: none;
}
.fit-btn {
  padding: 5px 11px;
  border: 1px solid #90caf9;
  border-radius: 8px;
  background: #eaf4ff;
  color: #1565c0;
  font-size: 12px;
  font-weight: 700;
}
.fit-btn:hover {
  background: #d8ecff;
}
.geo-map-canvas {
  flex: 1;
  min-height: 490px;
  background-color: #eef6ff;
}
.geo-map-canvas.grid-bg {
  background-color: #f4f9ff;
  background-image:
    linear-gradient(to right, rgba(30, 136, 229, 0.08) 1px, transparent 1px),
    linear-gradient(to bottom, rgba(30, 136, 229, 0.08) 1px, transparent 1px);
  background-size: 32px 32px;
}
.geo-map-legend {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 14px;
  padding: 8px 14px;
  border-top: 1px solid #dfeefb;
  background: #f5faff;
  font-size: 11.5px;
  color: #4a6580;
}
.leg-item {
  display: inline-flex;
  align-items: center;
  gap: 5px;
}
.leg-item i {
  width: 9px;
  height: 9px;
  border-radius: 2px;
  display: inline-block;
}
.geo-map-legend .crs-tag {
  margin-left: auto;
  color: #1565c0;
  font-weight: 700;
}
</style>
