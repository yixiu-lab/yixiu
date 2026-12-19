<template>
  <div class="atlas" :class="{ compact }">
    <div class="atlas-tools">
      <div class="layer-switches">
        <button
          v-for="l in layerOptions"
          :key="l.id"
          :class="{ on: visible[l.id] }"
          :aria-pressed="visible[l.id]"
          @click="visible[l.id] = !visible[l.id]"
        >
          <i :style="{ background: l.color }"></i>{{ l.label }}
        </button>
      </div>
      <button
        class="map-fit"
        title="适配当前红线"
        aria-label="适配当前红线"
        @click="fit"
      >
        <PvIcon name="search" :size="16" />
      </button>
    </div>
    <div ref="canvas" class="atlas-canvas" aria-label="光伏选址专题地图"></div>
    <div class="north" title="屏幕上方为地理北">N<span>↑</span></div>
    <div v-if="error" class="map-error">{{ error }}</div>
    <div class="atlas-caption">
      <span>WGS84 经纬度显示 · Albers 等面积核算</span><span>演示约束底图</span>
    </div>
  </div>
</template>
<script setup>
import {
  ref,
  reactive,
  computed,
  onMounted,
  onBeforeUnmount,
  watch,
  nextTick,
} from "vue";
import L from "leaflet";
import "leaflet/dist/leaflet.css";
import PvIcon from "./PvIcon.vue";
// Leaflet can flush a redraw synchronously during fitBounds while an older
// animation frame is still queued. Cancel that frame before clearing its ID;
// an already removed map must never access the destroyed drawing context.
const LifecycleCanvas = L.Canvas.extend({
  _redraw() {
    L.Util.cancelAnimFrame(this._redrawRequest);
    this._redrawRequest = null;
    if (!this._map || !this._ctx) return;
    return L.Canvas.prototype._redraw.call(this);
  },
});
const props = defineProps({
  constraints: { type: Object, default: () => ({}) },
  originalLayer: Object,
  overlapLayer: Object,
  compliantLayer: Object,
  conflictLayer: Object,
  arrayLayer: Object,
  compact: Boolean,
});
const canvas = ref(null),
  error = ref(""),
  visible = reactive({
    constraints: true,
    original: true,
    overlap: true,
    compliant: true,
    conflicts: true,
    arrays: true,
  });
const layerOptions = computed(() => [
  { id: "constraints", label: "约束", color: "#a98fa8" },
  { id: "original", label: "拟建红线", color: "#5c7590" },
  { id: "overlap", label: "压占", color: "#c98272" },
  { id: "compliant", label: "保留地块", color: "#6c9b87" },
  ...(props.conflictLayer?.features?.some((f) => f.properties.depth > 1)
    ? [{ id: "conflicts", label: "多重约束", color: "#af8d4f" }]
    : []),
  ...(props.arrayLayer?.features?.length
    ? [{ id: "arrays", label: "阵列", color: "#435f79" }]
    : []),
]);
let map, groups, observer;
let disposed = false;
const safe = (v) =>
  String(v ?? "").replace(
    /[&<>"']/g,
    (c) =>
      ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[
        c
      ],
  );
function popup(f, layer, label) {
  const p = f.properties || {};
  layer.bindPopup(
    `<div class="feature-popup"><b>${safe(p.name || p.constraint_name || p.land_class || label)}</b><p>${p.table_id ? "阵列桌号 " + safe(p.table_id) : p.parcel_part ? "地块 " + safe(p.parcel_part) : safe(p.protection_level || "")}</p>${p.area_m2 || p.overlap_area_m2 ? "<p>面积 " + Number(p.area_m2 || p.overlap_area_m2).toLocaleString("zh-CN", { maximumFractionDigits: 2 }) + " ㎡</p>" : ""}${p.capacity_kwp ? "<p>" + safe(p.capacity_kwp) + " kWp / 48 块组件</p>" : ""}</div>`,
  );
}
function add(id, fc, style, label) {
  if (!fc?.features?.length || !visible[id]) return;
  try {
    L.geoJSON(fc, {
      style,
      onEachFeature: (f, l) => {
        popup(f, l, label);
        if (id === "compliant" && f.properties?.parcel_part)
          l.bindTooltip("P" + f.properties.parcel_part, {
            permanent: true,
            direction: "center",
            className: "parcel-label",
          });
      },
    }).addTo(groups[id]);
  } catch {
    error.value = "当前图层坐标无法显示，请先检查坐标系与轴顺序。";
  }
}
function render() {
  if (!map || disposed) return;
  error.value = "";
  Object.values(groups).forEach((g) => g.clearLayers());
  Object.values(props.constraints).forEach((c) =>
    add(
      "constraints",
      c.geojson,
      { color: c.meta.color, weight: 1.2, fillOpacity: 0.13, dashArray: "5 4" },
      c.meta.name,
    ),
  );
  add(
    "overlap",
    props.overlapLayer,
    { color: "#b96e60", weight: 1, fillOpacity: 0.24 },
    "直接压占",
  );
  add(
    "compliant",
    props.compliantLayer,
    { color: "#4a8970", weight: 2, fillOpacity: 0.32 },
    "保留地块",
  );
  add(
    "conflicts",
    {
      type: "FeatureCollection",
      features: (props.conflictLayer?.features || []).filter(
        (f) => f.properties.depth > 1,
      ),
    },
    { color: "#9d783e", weight: 2, dashArray: "3 3", fillOpacity: 0.25 },
    "多重约束",
  );
  add(
    "arrays",
    props.arrayLayer,
    { color: "#315471", weight: 0.3, fillColor: "#4c708d", fillOpacity: 0.8 },
    "光伏组件阵列",
  );
  add(
    "original",
    props.originalLayer,
    { color: "#4b6783", weight: 2, dashArray: "7 4", fillOpacity: 0 },
    "拟建红线",
  );
}
function fit() {
  if (!map) return;
  let bounds;
  try {
    if (props.originalLayer?.features?.length)
      bounds = L.geoJSON(props.originalLayer).getBounds();
  } catch {}
  if (!bounds?.isValid()) {
    bounds = L.latLngBounds([]);
    Object.values(groups).forEach((g) =>
      g.eachLayer((l) => {
        if (l.getBounds) bounds.extend(l.getBounds());
      }),
    );
  }
  if (bounds.isValid())
    map.fitBounds(bounds, { padding: [40, 40], maxZoom: 17, animate: false });
  else map.setView([30.508, 114.382], 13);
}
onMounted(async () => {
  await nextTick();
  if (disposed) return;
  map = L.map(canvas.value, {
    center: [30.508, 114.382],
    zoom: 13,
    preferCanvas: true,
    renderer: new LifecycleCanvas(),
    zoomAnimation: false,
    fadeAnimation: false,
    markerZoomAnimation: false,
    attributionControl: false,
  });
  L.control.scale({ imperial: false, position: "bottomleft" }).addTo(map);
  groups = Object.fromEntries(
    [
      "constraints",
      "overlap",
      "compliant",
      "conflicts",
      "arrays",
      "original",
    ].map((k) => [k, L.layerGroup().addTo(map)]),
  );
  render();
  fit();
  observer = new ResizeObserver(() => map?.invalidateSize());
  observer.observe(canvas.value);
});
watch(
  () => [
    props.constraints,
    props.originalLayer,
    props.overlapLayer,
    props.compliantLayer,
    props.conflictLayer,
    props.arrayLayer,
  ],
  async () => {
    await nextTick();
    render();
    fit();
  },
);
watch(visible, render, { deep: true });
onBeforeUnmount(() => {
  disposed = true;
  observer?.disconnect();
  // Remove paths before the shared Canvas renderer. Otherwise a path removed
  // later by map.remove() can schedule a redraw on the already destroyed canvas.
  map?.stop();
  if (groups) Object.values(groups).forEach((g) => g.clearLayers());
  map?.remove();
  map = null;
});
defineExpose({ fitToContent: fit });
</script>
<style scoped>
.atlas {
  position: relative;
  border: 1px solid #dce4df;
  border-radius: 18px;
  overflow: hidden;
  background: #f2f4f0;
  min-width: 0;
}
.atlas-canvas {
  height: 560px;
  background-color: #f0f3ef;
  background-image:
    linear-gradient(#c7d2c438 1px, transparent 1px),
    linear-gradient(90deg, #c7d2c438 1px, transparent 1px);
  background-size: 36px 36px;
  z-index: 0;
}
.compact .atlas-canvas {
  height: 340px;
}
.atlas-tools {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  padding: 11px 14px;
  background: #fafbf8eb;
  border-bottom: 1px solid #e4e9e1;
}
.layer-switches {
  display: flex;
  flex-wrap: wrap;
  gap: 5px;
}
.layer-switches button {
  border: 1px solid transparent;
  background: transparent;
  color: #98a29a;
  padding: 5px 8px;
  border-radius: 8px;
  font-size: 11px;
  display: flex;
  gap: 5px;
  align-items: center;
  cursor: pointer;
}
.layer-switches button.on {
  background: #fff;
  box-shadow: 0 1px 5px #243e3510;
  border-color: #e5eae4;
  color: #455e51;
}
.layer-switches i {
  height: 6px;
  width: 6px;
  border-radius: 2px;
}
.map-fit {
  padding: 7px;
  border: 1px solid #dce5dc;
  border-radius: 9px;
  background: white;
  color: #5a7064;
  cursor: pointer;
}
.north {
  position: absolute;
  top: 87px;
  right: 20px;
  display: flex;
  flex-direction: column;
  align-items: center;
  color: #526c5d;
  font: 600 10px system-ui;
  pointer-events: none;
  z-index: 1;
}
.north span {
  font-size: 30px;
  line-height: 1.2;
}
.atlas-caption {
  font-size: 10px;
  display: flex;
  justify-content: space-between;
  gap: 8px;
  padding: 9px 14px;
  background: #fafbf8;
  color: #7f8d82;
}
.map-error {
  position: absolute;
  top: 120px;
  left: 30px;
  right: 30px;
  background: #fff3e6;
  padding: 12px;
  color: #a56b3b;
  z-index: 2;
}
.atlas :deep(.leaflet-control-zoom) {
  border: 1px solid #d5dfd4 !important;
  border-radius: 9px;
  overflow: hidden;
  box-shadow: 0 4px 14px #20382b0a;
}
.atlas :deep(.leaflet-control-zoom a) {
  color: #546e5d;
  font-size: 18px;
  width: 30px;
  height: 30px;
  line-height: 30px;
}
.atlas :deep(.parcel-label) {
  background: #fffdf7ed;
  border: 1px solid #7a9e82;
  color: #3b6b53;
  box-shadow: none;
  border-radius: 6px;
  padding: 1px 5px;
  font-size: 10px;
}
.atlas :deep(.leaflet-tooltip:before) {
  display: none;
}
.atlas :deep(.feature-popup p) {
  font-size: 11px;
  margin: 7px 0;
}
.atlas :deep(.feature-popup b) {
  font-size: 12px;
}
.atlas :deep(.leaflet-control-scale-line) {
  border-color: #7c9180;
  color: #536e60;
  background: #ffffffc9;
  font-size: 9px;
}
@media (max-width: 800px) {
  .atlas-canvas {
    height: 430px;
  }
  .atlas-caption span:last-child {
    display: none;
  }
}
</style>
