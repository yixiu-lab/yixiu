<template>
  <section class="mission-overview" :class="{ 'has-project': !!project }">
    
    <div class="overview-summary">
      <article>
        <Icon name="layers" />
        <div>
          <strong>{{ state.projects.length }}</strong><span>光伏项目</span>
        </div>
      </article>
      <article>
        <Icon name="map" />
        <div>
          <strong>{{ state.runs.length }}</strong><span>空间候选方案</span>
        </div>
      </article>
      <article>
        <Icon name="grid" />
        <div>
          <strong>{{ state.remote_jobs?.length || 0 }}</strong><span
            >遥感核查任务</span
          >
        </div>
      </article>
      <article>
        <Icon name="clock" />
        <div>
          <strong>{{ pending }}</strong><span>待内部复核</span>
        </div>
      </article>
    </div>
    <div class="overview-main-grid">
      <article class="panel mission-project">
        <div class="panel-heading">
          <Icon name="file" />
          <h2>当前项目</h2>
          <span class="chip">{{
            project?.case_id ? "真实影像案例" : "空间选址预审"
          }}</span>
        </div>
        <h3>{{ project?.name || "尚未选择项目" }}</h3>
        <p>{{ project?.location || "从上方选择项目，或新建项目开始工作。" }}</p>
        <div class="project-facts">
          <div>
            <small>{{ project?.case_id ? "观测组合" : "目标装机" }}</small><b>{{
              project?.case_id
                ? "2022-11 / 2025-11"
                : project?.target_mw
                  ? project.target_mw + " MWp"
                  : "未设目标"
            }}</b>
          </div>
          <div>
            <small>{{
              project?.case_id ? "最近内部处置" : "当前生效版本"
            }}</small><b :class="{ mono: !project?.case_id }">{{
              project?.case_id
                ? lastDisposition
                : project?.active_run_id?.split("-").slice(-2).join("-") ||
                  "尚未指定"
            }}</b>
          </div>
          <div>
            <small>分析对象</small
            ><b>{{
              project?.case_id ? "两期实际遥感影像" : "项目红线与三类空间约束"
            }}</b>
          </div>
        </div>
        <div class="mission-flow">
          <div v-for="(s, i) in flow" :key="s.title" :class="{ done: s.done }">
            <i>{{ s.done ? "✓" : i + 1 }}</i><span
              >{{ s.title }}<small>{{ s.note }}</small></span
            >
          </div>
        </div>
        <div class="button-row">
          <button
            class="primary"
            @click="$emit('navigate', project?.case_id ? 'remote' : 'intake')"
          >
            继续当前任务<Icon name="arrow" :size="15" /></button
          ><button @click="$emit('navigate', 'archive')">复核与交付</button>
        </div>
      </article>
      <article class="panel overview-map">
        <div class="panel-heading">
          <Icon name="map" />
          <h2>{{ project?.case_id ? "案例工作范围" : "当前方案空间依据" }}</h2>
          <span class="chip">{{
            project?.case_id ? "江苏泗洪" : "武汉演示区域"
          }}</span>
        </div>
        <GeoMap
          v-if="selected && !project?.case_id"
          compact
          :constraints="selected.constraints_snapshot"
          :original-layer="selected.layers.original"
          :overlap-layer="selected.layers.overlap"
          :compliant-layer="selected.layers.compliant"
          :conflict-layer="selected.layers.conflicts"
        />
        <div v-else-if="project?.case_id" class="case-overview-art">
          <img
            v-if="previewImage"
            :src="previewImage"
            alt="天岗湖2025年11月21日真实 Sentinel-2 观测区影像"
          />
          <svg v-else viewBox="0 0 600 260" aria-hidden="true">
            <defs>
              <pattern
                id="mission-grid"
                width="25"
                height="25"
                patternUnits="userSpaceOnUse"
              >
                <path
                  d="M25 0H0V25"
                  fill="none"
                  stroke="#adc3d3"
                  stroke-opacity=".25"
                />
              </pattern>
            </defs>
            <rect width="600" height="260" fill="url(#mission-grid)" />
            <path
              d="M82 42 140 96 181 70 212 115 271 77 302 122 277 162 238 167 224 221 188 198 166 157 112 143Z"
              fill="#779eae"
              fill-opacity=".3"
              stroke="#537c91"
            />
            <path
              d="M180 74 212 115 271 77 302 122 277 162 238 167"
              fill="none"
              stroke="#41a7b7"
              stroke-width="2"
              stroke-dasharray="5 4"
            />
            <g stroke="#7195ae" fill="none">
              <rect x="350" y="45" width="190" height="65" rx="7" />
              <rect x="350" y="145" width="190" height="65" rx="7" />
              <path d="M302 122H328V78H350M328 122V177H350" />
            </g>
            <text x="367" y="73" font-size="13" fill="#2e5069">
              2022-11-07 · Sentinel-2
            </text>
            <text x="367" y="95" font-size="11" fill="#6b8596">
              前期观测 / 辐射校准
            </text>
            <text x="367" y="173" font-size="13" fill="#2e5069">
              2025-11-21 · Sentinel-2
            </text>
            <text x="367" y="195" font-size="11" fill="#6b8596">
              后期观测 / 同网格比较
            </text>
          </svg>
          <div class="case-preview-footer">
            <div class="case-preview-caption">
              <p>真实数据已落盘，进入影像研判查看实际影像与变化证据。</p>
              <small>2025-11-21 Sentinel-2 L2A 真彩色；研究窗口，非批准红线。</small>
            </div>
            <button class="case-preview-open" @click="$emit('navigate', 'remote')">
              <span>打开两期影像</span><Icon name="arrow" :size="16" />
            </button>
          </div>
        </div>
        <div v-else class="empty-state">
          <Icon name="map" :size="36" />
          <p>尚无空间方案，先检查红线数据。</p>
          <button @click="$emit('navigate', 'intake')">进入数据预检</button>
        </div>
      </article>
    </div>
    <div class="overview-bottom-grid">
      <article class="panel">
        <div class="panel-heading">
          <Icon name="clock" />
          <h2>待办与建议动作</h2>
        </div>
        <button
          v-for="t in todos"
          :key="t.text"
          class="todo-action"
          @click="$emit('navigate', t.stage)"
        >
          <span class="todo-dot" :class="t.level"></span>
          <div>
            <b>{{ t.text }}</b><small>{{ t.note }}</small>
          </div>
          <Icon name="chevron" :size="16" />
        </button>
      </article>
      <article class="panel">
        <div class="panel-heading">
          <Icon name="layers" />
          <h2>数据与证据状态</h2>
        </div>
        <dl class="evidence-status">
          <dt>武汉约束底图</dt>
          <dd>演示数据 · {{ state.constraints_version?.version_tag }}</dd>
          <dt>天岗湖影像</dt>
          <dd>真实 Sentinel-2 · 两期本地裁剪</dd>
          <dt>法定界线</dt>
          <dd>实际案例待补充，不自动视为无冲突</dd>
          <dt>计算与存储</dt>
          <dd>本地 GIS 工具 · 持久化方案</dd>
          <dt>模型接入</dt>
          <dd>接口预留；当前由本地工具执行</dd>
        </dl>
        <button @click="$emit('navigate', 'remote')">
          查看真实案例与数据来源<Icon name="arrow" :size="15" />
        </button>
      </article>
      <article class="panel">
        <div class="panel-heading">
          <Icon name="archive" />
          <h2>最近项目操作</h2>
        </div>
        <ol class="mini-events">
          <li v-for="e in recent" :key="e.id">
            <span>{{ e.timestamp?.slice(5, 16) }}</span><b>{{
              eventName(e.action)
            }}</b
            ><small>{{ e.detail }}</small>
          </li>
        </ol>
        <p v-if="!recent.length" class="micro">尚无项目操作记录。</p>
      </article>
    </div>
  </section>
</template>
<script setup>
import { computed, ref, watch, onBeforeUnmount } from "vue";
import Icon from "./PvIcon.vue";
import GeoMap from "./GeoMap.vue";
const props = defineProps({
  state: Object,
  project: Object,
  selected: Object,
  binary: Function,
});
defineEmits(["navigate", "new-project"]);
const runs = computed(() =>
  props.state.runs.filter((x) => x.project_id === props.project?.id),
);
const jobs = computed(() =>
  (props.state.remote_jobs || []).filter(
    (x) => x.project_id === props.project?.id,
  ),
);
const lastDisposition = computed(
  () =>
    ({
      return_for_info: "退回补充资料",
      field_verify: "转现场核验",
      accept_evidence: "确认遥感材料齐备",
    })[jobs.value.find((j) => j.disposition)?.disposition] || "待内部核查",
);
const previewImage = ref("");
let alive = true;
watch(
  () => props.project?.case_id,
  async (id) => {
    if (!id || previewImage.value) return;
    try {
      const blob = await props.binary("/remote/source/2025");
      if (alive) previewImage.value = URL.createObjectURL(blob);
    } catch {}
  },
  { immediate: true },
);
onBeforeUnmount(() => {
  alive = false;
  if (previewImage.value) URL.revokeObjectURL(previewImage.value);
});
const pending = computed(
  () =>
    props.state.runs.filter((x) => x.review_status === "pending").length +
    (props.state.remote_jobs || []).filter(
      (x) => x.status === "completed" && !x.disposition,
    ).length,
);
const recent = computed(() =>
  props.state.events
    .filter((x) => x.project_id === props.project?.id)
    .slice(0, 5),
);
const flow = computed(() =>
  props.project?.case_id
    ? [
        { title: "线索与来源", done: true, note: "公开报道与两期影像" },
        {
          title: "影像分析",
          done: jobs.value.some((x) => x.status === "completed"),
          note: "质量、校准、指数与变化",
        },
        {
          title: "问题处置",
          done: jobs.value.some((x) =>
            x.issues.every((i) => i.status !== "pending"),
          ),
          note: "登记依据与材料缺口",
        },
        {
          title: "复核交付",
          done: jobs.value.some((x) => x.disposition),
          note: "内部处置与证据包",
        },
      ]
    : [
        {
          title: "数据预检",
          done: runs.value.length > 0,
          note: "坐标、拓扑与输入确认",
        },
        {
          title: "空间方案",
          done: runs.value.length > 0,
          note: "联审、避让与阵列",
        },
        {
          title: "内部复核",
          done: runs.value.some((x) =>
            ["approved", "archived"].includes(x.review_status),
          ),
          note: "理由、问题与选择依据",
        },
        {
          title: "生效归档",
          done: !!props.project?.active_run_id,
          note: "版本切换和成果交付",
        },
      ],
);
const todos = computed(() =>
  props.project?.case_id
    ? [
        {
          text: jobs.value.length
            ? "继续影像研判与问题处置"
            : "建立遥感核查任务",
          note: "自动调用工具或逐步手动处理",
          stage: "remote",
          level: "blue",
        },
        {
          text: "补充法定界线及现场依据",
          note: "影像变化不直接等于违法或拆除完成",
          stage: "remote",
          level: "amber",
        },
        {
          text: "登记内部处置结论",
          note: "资料不足时明确退回补正，保留下一轮入口",
          stage: "archive",
          level: "blue",
        },
      ]
    : [
        {
          text: runs.value.length
            ? "检查当前方案证据和目标容量"
            : "准备项目红线并预检",
          note: "从数据准入到空间结果",
          stage: runs.value.length ? "analysis" : "intake",
          level: "blue",
        },
        {
          text: "开展影像核查实际案例",
          note: "天岗湖水面光伏与行洪空间冲突",
          stage: "remote",
          level: "blue",
        },
        {
          text: "复核方案并交付成果",
          note: "确认选择理由、生效版本与复核意见",
          stage: "archive",
          level: "amber",
        },
      ],
);
const eventName = (x) =>
  x
    .replace("复核：pending", "提交内部复核")
    .replace("复核：approved", "复核通过")
    .replace("复核：archived", "归档")
    .replace("复核：returned", "退回补正");
</script>
