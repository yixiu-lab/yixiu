<template>
  <section class="remote-workbench">
    <p v-if="localError" class="alert">
      {{ localError }}<button @click="initialize">重新读取影像</button>
    </p>
    
    <div class="case-subnav" aria-label="影像核查流程">
      <button
        v-for="(t, i) in tabs"
        :key="t.id"
        :class="{ active: view === t.id }"
        @click="view = t.id"
      >
        <span>0{{ i + 1 }}</span
        >{{ t.name }}<Icon v-if="i < 3" name="chevron" :size="13" />
      </button>
    </div>
    <div class="case-toolbar">
      <span class="chip blue"><i></i>真实来源 · Sentinel-2 L2A</span
      ><span>范围：矩形观测窗口 · 非项目批准红线</span
      ><select v-if="jobs.length" v-model="jobId" aria-label="当前影像任务">
        <option v-for="j in jobs" :key="j.id" :value="j.id">
          {{ j.created_at }} · 阈值 {{ j.params.threshold }} /
          {{ j.params.min_patch_m2 }}㎡ · {{ status(j) }}
        </option>
      </select>
    </div>
    <div v-if="job" class="remote-task-caption">
      <span class="mono">{{ job.id }}</span
      ><span
        >阈值 {{ job.params.threshold }} · 最小图斑
        {{ job.params.min_patch_m2 }}㎡ · 版本
        {{ job.result?.algorithm || "计划已冻结" }}</span
      >
    </div>
    <template v-if="view === 'source'">
      <div class="case-source-grid">
        <article class="panel case-brief">
          <div class="panel-heading">
            <Icon name="file" />
            <h2>问题线索与核查目标</h2>
            <span class="chip">新闻事实</span>
          </div>
          <h3>光伏设施与河湖行洪空间如何衔接？</h3>
          <p>
            新京报在 2024
            年报道天岗湖水面光伏与行洪空间冲突，涉及已拆除区域及有序退出安排。本次用真实卫星影像核查区域水体变化，确定优先核实位置，为内部处置提供材料。
          </p>
          <div class="scope-callout">
            <b>本次可回答</b>
            <p>
              同一观测窗口内，两期水体光谱分区发生了哪些变化？变化集中在哪里？还需什么材料才能判断问题是否完成整改？
            </p>
          </div>
          <p class="micro">
            报道中的项目面积、拆除面积不作为本次遥感计算结果。水体变化不直接代表光伏拆除或恢复行洪。
          </p>
          <div class="source-links">
            <a
              v-for="s in catalog?.sources?.slice(0, 2)"
              :key="s.url"
              :href="s.url"
              target="_blank"
              rel="noopener noreferrer"
              ><span>{{ s.publisher }} · {{ s.date }}</span
              >{{ s.title }}<Icon name="arrow" :size="14"
            /></a>
          </div>
          <button class="primary" @click="view = 'analysis'">
            查看数据并开始核查<Icon name="arrow" :size="16" />
          </button>
        </article>
        <article class="panel case-cover">
          <div class="panel-heading">
            <Icon name="map" />
            <h2>观测区与影像</h2>
            <span class="chip">UTM 50N</span>
          </div>
          <img
            v-if="sourceImages['2025']"
            :src="sourceImages['2025']"
            alt="2025年11月21日天岗湖实际 Sentinel-2 影像"
          />
          <div v-else class="imagery-placeholder">正在读取本地影像…</div>
          <div class="cover-caption">
            <b>江苏 · 泗洪天岗湖及周边</b
            ><span>Copernicus Sentinel-2 · 2025-11-21 · 20m 共同网格</span>
          </div>
        </article>
      </div>
      <div class="data-inventory">
        <article
          v-for="scene in catalog?.scenes || []"
          :key="scene.id"
          class="panel"
        >
          <div class="panel-heading">
            <Icon name="layers" />
            <h3>{{ scene.year }} 年观测影像</h3>
            <span class="chip">已下载</span>
          </div>
          <p class="mono">{{ scene.id }}</p>
          <dl>
            <dt>观测日期</dt>
            <dd>{{ scene.datetime?.slice(0, 10) }}</dd>
            <dt>产品级别</dt>
            <dd>L2A 地表反射率</dd>
            <dt>参与波段</dt>
            <dd>B02 / B03 / B04 / B08 / B11 + SCL</dd>
            <dt>校准</dt>
            <dd>按服务端已偏移标记校准，不重复扣除</dd>
          </dl>
          <details>
            <summary>原始资产与校验值</summary>
            <p class="hash">SHA256 {{ scene.sha256 }}</p>
            <a
              v-for="(url, band) in scene.assets"
              :key="band"
              :href="url"
              target="_blank"
              rel="noopener noreferrer"
              >{{ band }} 源资产 ↗
            </a>
          </details>
        </article>
        <article class="panel">
          <div class="panel-heading">
            <Icon name="shield" />
            <h3>证据充分性</h3>
          </div>
          <ul class="readiness">
            <li><i class="ok"></i>公开问题报道有来源</li>
            <li><i class="ok"></i>两期光学与 SCL 数据已落盘</li>
            <li><i class="warn"></i>缺少项目批准红线及行洪界线</li>
            <li><i class="warn"></i>缺少独立地面验证样本</li>
          </ul>
          <p class="micro">缺失项进入问题清单，不能被自动分析悄悄忽略。</p>
        </article>
      </div>
    </template>
    <template v-else-if="view === 'analysis'">
      <div class="remote-analysis-grid">
        <article class="panel image-comparison">
          <div class="panel-heading">
            <Icon name="map" />
            <h2>两期影像对照</h2>
            <span class="chip">同位置 / 同显示拉伸</span>
          </div>
          <div
            class="swipe-image"
            v-if="sourceImages['2022'] && sourceImages['2025']"
          >
            <img :src="sourceImages['2025']" alt="后期2025年影像" /><img
              class="before-image"
              :style="{ clipPath: `inset(0 ${100 - swipe}% 0 0)` }"
              :src="sourceImages['2022']"
              alt="前期2022年影像"
            /><i :style="{ left: swipe + '%' }"></i
            ><span class="image-date before">2022-11-07</span
            ><span class="image-date after">2025-11-21</span>
          </div>
          <label class="swipe-label"
            >拖动查看同一位置<input
              aria-label="两期影像对照滑块"
              type="range"
              min="0"
              max="100"
              v-model.number="swipe" /></label
          ><small
            >20m
            共同网格；显示为真彩色，不以影像颜色直接判断地类或违法状态。</small
          >
        </article>
        <aside class="panel tool-console">
          <div class="panel-heading">
            <Icon name="bot" />
            <h2>核查工具链</h2>
            <span class="chip">{{
              job?.planner === "configured-model"
                ? "模型规划已校验"
                : "本地工具可用"
            }}</span>
          </div>
          <p>
            自动模式按已登记数据规划工具；手动模式逐步运行同一组工具，计算结果一致。
          </p>
          <div class="remote-parameters">
            <label
              >MNDWI 水体阈值<input
                type="number"
                step=".05"
                min="-.2"
                max=".4"
                v-model.number="parameters.threshold" /></label
            ><label
              >最小核查图斑 / ㎡<input
                type="number"
                min="400"
                step="400"
                v-model.number="parameters.min_patch_m2" /></label
            ><label
              >云边缘扩展 / 像元<select
                v-model.number="parameters.cloud_margin"
              >
                <option :value="0">不扩展</option>
                <option :value="1">1 像元 / 20m</option>
                <option :value="2">2 像元 / 40m</option>
                <option :value="3">3 像元 / 60m</option>
              </select></label
            >
          </div>
          <div class="button-row">
            <button
              class="primary"
              :disabled="!isCaseProject || !catalog?.ready"
              @click="create('agent')"
            >
              <Icon name="bot" :size="16" />让天工规划核查</button
            ><button
              :disabled="!isCaseProject || !catalog?.ready"
              @click="create('manual')"
            >
              新建手动任务
            </button>
          </div>
          <small v-if="!isCaseProject"
            >请先点击“为案例建立项目”，真实影像与演示约束分别管理。</small
          >
          <div v-if="job" class="frozen-plan">
            <b>{{ job.id }} · {{ status(job) }}</b>
            <p>
              冻结参数：阈值 {{ job.params.threshold }}；图斑
              {{ job.params.min_patch_m2 }}㎡；云边缘
              {{ job.params.cloud_margin }} 像元。调整参数需建立新任务。
            </p>
            <details v-if="job.plan" class="planner-observations">
              <summary>天工为何选择这些工具</summary>
              <ul>
                <li v-for="o in job.plan.observations" :key="o">{{ o }}</li>
              </ul>
              <small>{{ job.plan.model_note }}</small>
            </details>
            <ol class="tool-trace">
              <li
                v-for="(t, i) in catalog?.tools"
                :key="t.id"
                :class="{ done: trace(t.id) }"
              >
                <span>{{ trace(t.id) ? "✓" : i + 1 }}</span>
                <div>
                  <b>{{ t.name }}</b><small>{{
                    trace(t.id)?.summary || t.description
                  }}</small
                  ><em v-if="trace(t.id)"
                    >{{ trace(t.id).elapsed_ms }} ms ·
                    {{ trace(t.id).sha256.slice(0, 10) }}</em
                  >
                </div>
              </li>
            </ol>
            <p v-if="job.error" class="alert">{{ job.error }}</p>
            <div
              class="button-row"
              v-if="!['completed', 'failed'].includes(job.status)"
            >
              <button
                v-if="job.mode === 'agent'"
                class="primary"
                @click="execute"
              >
                确认计划，自动调用工具</button
              ><button v-else class="primary" @click="nextTool">
                运行下一步：{{ catalog?.tools?.[job.trace.length]?.name }}
              </button>
            </div>
            <button
              v-if="job.status === 'completed'"
              class="primary"
              @click="view = 'results'"
            >
              查看结果与处置依据<Icon name="arrow" :size="15" />
            </button>
          </div>
        </aside>
      </div>
    </template>
    <template v-else-if="view === 'results' && job?.result">
      <div class="remote-metrics">
        <article>
          <small>两期共同有效观测</small
          ><strong>{{ job.result.common_valid_percent }}<em>%</em></strong
          ><span>云、阴影与无效分母已剔除</span>
        </article>
        <article>
          <small>水体增加</small><strong>{{ ha(stat(3)) }}<em>ha</em></strong
          ><span>仅在共同有效范围统计</span>
        </article>
        <article>
          <small>水体减少</small><strong>{{ ha(stat(4)) }}<em>ha</em></strong
          ><span>不等同于违法或光伏占地</span>
        </article>
        <article>
          <small>达到阈值的核查图斑</small
          ><strong>{{ job.result.patch_count }}<em>块</em></strong
          ><span>最小 {{ job.params.min_patch_m2 }}㎡，4邻域</span>
        </article>
      </div>
      <article class="panel remote-figure">
        <div class="panel-heading">
          <Icon name="map" />
          <h2>水体变化核查专题图</h2>
          <button @click="download('thematic.pdf')">
            下载 PDF<Icon name="download" :size="14" /></button
          ><button @click="enlarged = 'thematic.png'">放大查看</button>
        </div>
        <img
          v-if="images['thematic.png']"
          :src="images['thematic.png']"
          alt="包含图例、比例尺、格网北、投影、日期及来源的天岗湖变化专题图"
        />
      </article>
      <div class="remote-findings">
        <article class="panel">
          <div class="panel-heading">
            <Icon name="grid" />
            <h2>统计与敏感性</h2>
            <button @click="download('statistics.csv')">CSV</button>
          </div>
          <img
            class="statistics-figure"
            v-if="images['statistics.png']"
            :src="images['statistics.png']"
            alt="互斥分区面积与阈值敏感性统计"
          />
          <p class="micro">
            分区面积收支残差
            {{
              job.result.budget_residual_m2
            }}㎡。阈值曲线不是置信区间，像元计数准确不等于地类识别已经完成精度验证。
          </p>
        </article>
        <article class="panel interpretation">
          <div class="panel-heading">
            <Icon name="info" />
            <h2>证据研判</h2>
          </div>
          <h3>变化线索成立，成因仍需核实</h3>
          <p>
            共同有效范围内，水体光谱面积由
            {{ ha(job.result.before_water_m2) }} ha 变为
            {{ ha(job.result.after_water_m2) }} ha，净变化
            {{ ha(job.result.after_water_m2 - job.result.before_water_m2) }}
            ha。
          </p>
          <p>
            先核查面积较大的变化图斑，再结合水位、养殖排水和法定界线判断。现有资料不足以认定违法面积、拆除完成或行洪能力改善。
          </p>
          <ul>
            <li v-for="limit in job.result.limits" :key="limit">{{ limit }}</li>
          </ul>
          <button class="primary" @click="view = 'review'">
            进入问题处置与复核<Icon name="arrow" :size="15" />
          </button>
        </article>
      </div>
      <article class="panel">
        <div class="panel-heading">
          <Icon name="search" />
          <h2>优先核查位置</h2>
          <span class="chip">按图斑面积排序</span
          ><button @click="download('changes.geojson')">
            全部图斑 GeoJSON
          </button>
        </div>
        <div class="table-wrap">
          <table>
            <thead>
              <tr>
                <th>编号</th>
                <th>变化</th>
                <th>面积 / ha</th>
                <th>重心经度</th>
                <th>重心纬度</th>
                <th>核查方向</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="p in job.result.top_patches" :key="p.patch_id">
                <td class="mono">{{ p.patch_id }}</td>
                <td>
                  <span
                    class="chip"
                    :class="p.change === 3 ? 'blue' : 'amber'"
                    >{{ p.name }}</span
                  >
                </td>
                <td>{{ ha(p.area_m2) }}</td>
                <td>{{ p.centroid[0].toFixed(6) }}</td>
                <td>{{ p.centroid[1].toFixed(6) }}</td>
                <td>
                  {{
                    p.change === 3
                      ? "确认新增水面及水位背景"
                      : "确认退水、养殖管理或覆盖变化"
                  }}
                </td>
              </tr>
            </tbody>
          </table>
        </div>
        <small
          >坐标为图斑重心，不是现场测绘控制点。全部分析像元保留在
          change.tif，图斑阈值仅影响矢量线索筛选。</small
        >
      </article>
    </template>
    <template v-else-if="view === 'review' && job?.result">
      <div class="remote-review-grid">
        <div>
          <article class="panel">
            <div class="panel-heading">
              <Icon name="shield" />
              <h2>问题处置清单</h2>
              <span class="chip"
                >{{ job.issues.filter((x) => x.status !== "pending").length }} /
                {{ job.issues.length }} 已登记</span
              >
            </div>
            <p>
              逐项记录证据或补正要求，形成可以交接的处理意见。资料缺失时应明确退回补正。
            </p>
            <div class="issue-row" v-for="item in job.issues" :key="item.id">
              <div>
                <b>{{ item.title }}</b><span
                  class="chip"
                  :class="item.status === 'verified' ? 'blue' : 'amber'"
                  >{{ issueStatus[item.status] }}</span
                >
              </div>
              <p>{{ item.reason }}</p>
              <small>建议动作：{{ item.action }}</small
              ><template v-if="!job.disposition"
                ><label
                  >处置状态<select v-model="issueDrafts[item.id].status">
                    <option value="needs_info">待补充材料</option>
                    <option value="verified">已有证据核实</option>
                  </select></label
                ><label
                  >核实依据 / 补正要求<textarea
                    v-model="issueDrafts[item.id].note"
                    rows="2"
                    placeholder="填写具体材料、核实结果或需要补充的内容，至少8字"
                  /></label
                ><button @click="saveIssue(item.id)">
                  保存本项处置
                </button></template
              >
              <p v-else class="issue-note">{{ item.note }}</p>
            </div>
          </article>
        </div>
        <aside>
          <article class="panel review-decision">
            <div class="panel-heading">
              <Icon name="check" />
              <h2>内部复核结论</h2>
            </div>
            <template v-if="!job.disposition"
              ><label class="check-line"
                ><input
                  type="checkbox"
                  v-model="review.source_checked"
                />已核对影像来源、日期和观测范围</label
              ><label class="check-line"
                ><input
                  type="checkbox"
                  v-model="review.method_checked"
                />已核对算法、敏感性与证据适用范围</label
              ><label
                >处置方向<select v-model="review.decision">
                  <option value="return_for_info">退回补充资料</option>
                  <option value="field_verify">转现场核验</option>
                  <option value="accept_evidence">确认遥感材料齐备</option>
                </select></label
              ><label
                >复核意见<textarea
                  rows="4"
                  v-model="review.note"
                  placeholder="写明证据、缺口及下一步要求，至少12字"
                /></label
              ><button class="primary full" @click="reviewJob">
                保存复核与处置结论</button
              ><small
                >材料齐备仅指遥感核查材料，不构成行政许可或整改完成认定。</small
              ></template
            ><template v-else
              ><div class="decision-seal">
                <Icon name="shield" :size="28" /><b>{{
                  dispositions[job.disposition]
                }}</b
                ><small>内部核查已记录</small>
              </div>
              <p v-for="h in job.review_history" :key="h.timestamp">
                {{ h.note }}<small>{{ h.timestamp }} · {{ h.actor }}</small>
              </p>
              <button @click="view = 'analysis'">
                准备下一轮核查
              </button></template
            >
          </article>
          <article class="panel evidence-downloads">
            <h3>交付与复算材料</h3>
            <button class="primary full" @click="downloadBundle">
              <Icon name="archive" :size="17" />下载完整影像证据包</button
            ><button @click="download('thematic.pdf')">专题图 PDF</button
            ><button @click="download('statistics.csv')">分区统计 CSV</button
            ><button @click="download('change.tif')">变化分类 GeoTIFF</button
            ><button @click="download('changes.geojson')">
              变化图斑 GeoJSON
            </button>
            <p class="micro">
              含两期实际影像裁剪、STAC、校准、执行轨迹、指数栅格、报告、处置记录和校验清单。
            </p>
          </article>
        </aside>
      </div>
    </template>
    <article class="panel empty-state" v-else>
      <Icon name="layers" :size="36" />
      <h2>还没有完成的影像核查任务</h2>
      <p>先运行自动工具链或逐步完成手动分析，再查看成果和处置。</p>
      <button class="primary" @click="view = 'analysis'">进入影像分析</button>
    </article>
    <div v-if="enlarged" class="modal-backdrop" @click.self="enlarged = null">
      <section
        class="figure-dialog"
        role="dialog"
        aria-modal="true"
        aria-label="专题图大图"
      >
        <button aria-label="关闭专题图" @click="enlarged = null">
          <Icon name="close" /></button
        ><img :src="images[enlarged]" alt="完整水体变化专题图" />
      </section>
    </div>
  </section>
</template>
<script setup>
import {
  ref,
  reactive,
  computed,
  onMounted,
  onBeforeUnmount,
  watch,
} from "vue";
import Icon from "./PvIcon.vue";
const props = defineProps({
  api: Function,
  binary: Function,
  runTask: Function,
  projectId: String,
  projectName: String,
  isCaseProject: Boolean,
  focusReview: Boolean,
});
const emit = defineEmits(["refresh", "create-case"]);
const tabs = [
  { id: "source", name: "问题与数据" },
  { id: "analysis", name: "影像与工具" },
  { id: "results", name: "结果研判" },
  { id: "review", name: "处置与交付" },
];
const localError = ref("");
const view = ref(props.focusReview ? "review" : "source"),
  catalog = ref(null),
  jobs = ref([]),
  jobId = ref(""),
  swipe = ref(50),
  enlarged = ref(null);
const parameters = reactive({
    threshold: 0,
    min_patch_m2: 3600,
    cloud_margin: 1,
  }),
  issueDrafts = reactive({}),
  images = reactive({}),
  sourceImages = reactive({});
const review = reactive({
  source_checked: false,
  method_checked: false,
  decision: "return_for_info",
  note: "",
});
const job = computed(() => jobs.value.find((x) => x.id === jobId.value));
const issueStatus = {
  pending: "待处置",
  needs_info: "待补正",
  verified: "已核实",
};
const dispositions = {
  return_for_info: "退回补充资料",
  field_verify: "转现场核验",
  accept_evidence: "确认遥感材料齐备",
};
const ha = (v) =>
  (Number(v || 0) / 10000).toLocaleString("zh-CN", {
    maximumFractionDigits: 2,
  });
const status = (j) =>
  j.disposition
    ? dispositions[j.disposition]
    : {
        planned: "计划待执行",
        ready: "等待下一步",
        running: "分析中",
        completed: "待内部复核",
        failed: "分析未完成",
      }[j.status] || j.status;
const trace = (id) => job.value?.trace.find((x) => x.tool === id);
const stat = (code) =>
  job.value?.result?.statistics.find((s) => s.code === code)?.area_m2 || 0;
let alive = true;
let progressTimer;
let initial = Promise.resolve();
let imageJob = "";
let loadedProject = "";
async function loadJobs() {
  const pid = props.projectId;
  if (loadedProject !== pid) {
    jobs.value = [];
    jobId.value = "";
    view.value = props.focusReview ? "review" : "source";
  }
  if (!pid) {
    loadedProject = "";
    return;
  }
  const data = await props.api(
    "/remote/jobs?project_id=" + encodeURIComponent(pid),
  );
  if (!alive || props.projectId !== pid) return;
  jobs.value = data;
  if (loadedProject !== pid) {
    try {
      const saved = JSON.parse(
        localStorage.getItem("pv-remote-" + pid) || "{}",
      );
      if (data.some((j) => j.id === saved.jobId)) jobId.value = saved.jobId;
    } catch {}
    loadedProject = pid;
  }
  if (!data.some((x) => x.id === jobId.value)) jobId.value = data[0]?.id || "";
}
async function urls() {
  const id = job.value?.id;
  if (!id || job.value.status !== "completed" || imageJob === id) return;
  imageJob = id;
  for (const name of Object.keys(images)) {
    URL.revokeObjectURL(images[name]);
    delete images[name];
  }
  try {
    for (const name of ["thematic.png", "statistics.png"]) {
      const blob = await props.binary(`/remote/jobs/${id}/files/${name}`);
      if (!alive || job.value?.id !== id) return;
      images[name] = URL.createObjectURL(blob);
    }
  } catch {
    imageJob = "";
  }
}
async function update(j) {
  jobs.value = [j, ...jobs.value.filter((x) => x.id !== j.id)];
  jobId.value = j.id;
  emit("refresh");
}
async function create(mode) {
  if (!props.isCaseProject) {
    localError.value =
      "请先点击“为案例建立项目”，将真实影像与武汉演示约束分开管理。";
    return null;
  }
  return props.runTask("准备影像核查计划", async () => {
    const j = await props.api("/remote/jobs", {
      project_id: props.projectId,
      mode,
      params: { ...parameters },
    });
    await update(j);
    return j;
  });
}
async function execute() {
  return props.runTask("天工正在按计划执行影像工具", async () => {
    const id = jobId.value;
    let polling = true;
    progressTimer = setInterval(async () => {
      try {
        const j = await props.api(`/remote/jobs/${id}`);
        if (polling && alive && jobId.value === id)
          jobs.value = [j, ...jobs.value.filter((x) => x.id !== id)];
      } catch {}
    }, 900);
    try {
      const j = await props.api(`/remote/jobs/${jobId.value}/execute`, {
        confirmed: true,
      });
      await update(j);
      view.value = "results";
      return j;
    } catch (e) {
      await loadJobs();
      throw e;
    } finally {
      polling = false;
      clearInterval(progressTimer);
    }
  });
}
async function nextTool() {
  await props.runTask("运行影像分析步骤", async () => {
    try {
      const name = catalog.value.tools[job.value.trace.length].id;
      const j = await props.api(`/remote/jobs/${jobId.value}/tool/${name}`, {});
      await update(j);
      if (j.status === "completed") view.value = "results";
    } catch (e) {
      await loadJobs();
      throw e;
    }
  });
}
async function saveIssue(id) {
  await props.runTask("保存问题处置依据", async () => {
    await update(
      await props.api(
        `/remote/jobs/${jobId.value}/issues/${id}`,
        { ...issueDrafts[id] },
        "PUT",
      ),
    );
  });
}
async function reviewJob() {
  await props.runTask("保存内部核查结论", async () => {
    await update(
      await props.api(`/remote/jobs/${jobId.value}/review`, { ...review }),
    );
  });
}
function save(blob, name) {
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = name;
  a.click();
  setTimeout(() => URL.revokeObjectURL(url), 5000);
}
async function download(name) {
  await props.runTask("生成规范交付文件", async () =>
    save(
      await props.binary(
        `/remote/jobs/${jobId.value}/files/${name}?download=1`,
      ),
      jobId.value + "_" + name,
    ),
  );
}
async function downloadBundle() {
  await props.runTask("整理影像与处置证据包", async () =>
    save(
      await props.binary(`/remote/jobs/${jobId.value}/bundle`),
      jobId.value + "_remote-evidence.zip",
    ),
  );
}
watch(job, async (j) => {
  if (j) {
    for (const item of j.issues)
      issueDrafts[item.id] = {
        status: item.status === "verified" ? "verified" : "needs_info",
        note: item.note,
      };
  }
  await urls();
});
watch([jobId, view], () => {
  if (loadedProject && loadedProject === props.projectId)
    localStorage.setItem(
      "pv-remote-" + loadedProject,
      JSON.stringify({ jobId: jobId.value, view: view.value }),
    );
});
watch(view, () => {
  window.scrollTo({ top: 0, behavior: "instant" });
});
watch(() => props.projectId, loadJobs);
watch(
  () => props.focusReview,
  (x) => {
    if (x) view.value = "review";
  },
);
function initialize() {
  localError.value = "";
  initial = (async () => {
    catalog.value = await props.api("/remote/catalog");
    await loadJobs();
    for (const year of ["2022", "2025"]) {
      const b = await props.binary("/remote/source/" + year);
      if (alive) sourceImages[year] = URL.createObjectURL(b);
    }
  })().catch((e) => {
    if (alive) localError.value = e.message;
  });
  return initial;
}
function onKey(e) {
  if (e.key === "Escape") enlarged.value = null;
}
onMounted(initialize);
onMounted(() => window.addEventListener("keydown", onKey));
onBeforeUnmount(() => {
  alive = false;
  window.removeEventListener("keydown", onKey);
  clearInterval(progressTimer);
  [...Object.values(images), ...Object.values(sourceImages)].forEach(
    URL.revokeObjectURL,
  );
});
defineExpose({
  ready: () => initial,
  prepare: async () => {
    view.value = "analysis";
    return create("agent");
  },
  executePlan: async (id) => {
    if (!jobs.value.some((x) => x.id === id))
      throw Error("影像计划已改变，请重新规划");
    jobId.value = id;
    return execute();
  },
  inspect: () =>
    job.value?.result
      ? `任务 ${job.value.id}：共同有效观测 ${job.value.result.common_valid_percent}%，前期水体 ${ha(job.value.result.before_water_m2)}ha，后期 ${ha(job.value.result.after_water_m2)}ha。${job.value.result.decision}`
      : "可以根据两期 Sentinel-2 数据规划质量准入、反射率校准、指数、变化分区和报告工具；写入前会展示计划。",
  exportEvidence: downloadBundle,
});
</script>
