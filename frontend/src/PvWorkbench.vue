<template>
  <div class="workbench" :class="{ 'is-login': !session }">
    <div v-if="!session" class="login-shell">
      <section>
        <div class="wordmark">
          <img src="/pv-mark.svg" alt="光域" /><span
            >光域<small>光伏选址预审</small></span
          >
        </div>
        <div class="login-copy">
          <span class="kicker">SPATIAL REVIEW / 光伏项目</span>
          <h1>光伏项目<br />空间研判工作台</h1>
        </div>
      </section>
      <form @submit.prevent="login">
        <span class="kicker">欢迎回来</span>
        <h2>{{ register ? "建立工作账号" : "登录工作台" }}</h2>
        <label
          >账号<input
            v-model.trim="auth.account"
            autocomplete="username"
            required
            minlength="4" /></label
        ><label v-if="register"
          >姓名<input v-model.trim="auth.name" required /></label
        ><label
          >密码<input
            v-model="auth.password"
            type="password"
            :autocomplete="register ? 'new-password' : 'current-password'"
            required
        /></label>
        <p v-if="error" class="alert">{{ error }}</p>
        <button class="primary" :disabled="!!busy">
          <Icon name="arrow" />{{
            busy ? "正在连接…" : register ? "创建并进入" : "登录"
          }}</button
        ><button
          type="button"
          class="quiet"
          @click="
            register = !register;
            error = '';
          "
        >
          {{ register ? "返回登录" : "首次使用？创建工作账号" }}</button
        ><small>数据保存在本机，页面随本地服务启动。</small>
      </form>
    </div>
    <template v-else>
      <header class="app-header">
        <a
          class="wordmark"
          href="?stage=overview"
          @click.prevent="go('overview')"
          ><img src="/pv-mark.svg" alt="光域标志" /><span
            >光域<small>光伏选址预审</small></span
          ></a
        >
        <nav aria-label="预审流程">
          <button
            v-for="(s, i) in stages"
            :key="s.id"
            :class="{ active: stage === s.id }"
            :title="s.name"
            :disabled="!!busy"
            @click="go(s.id)"
          >
            <Icon :name="s.icon" :size="16" />{{ s.name }}
          </button>
        </nav>
        <div class="header-actions">
          <span class="local-status"><i></i>本地工作区</span
          ><button
            class="icon-button"
            aria-label="个人设置"
            @click="settingsOpen = true"
          >
            <Icon name="settings" /></button
          ><button class="user-button" @click="settingsOpen = true">
            {{ session.user.name?.slice(0, 1) }}
          </button>
        </div>
      </header>
      <div class="project-bar page-context-bar">
        <div class="page-context-heading">
          <span class="kicker">{{ pageHeading.kicker }}</span>
          <h1>{{ pageHeading.title }}</h1>
        </div>
        <div class="project-context-actions">
          <button v-if="stage === 'intake' && selected" :disabled="!!busy" @click="go('analysis')">查看已有方案<Icon name="arrow" :size="15" /></button>
          <button v-if="stage === 'analysis'" :disabled="!!busy" @click="go('intake')"><Icon name="plus" :size="15" />新一轮预审</button>
          <button v-if="stage === 'archive' && !project?.case_id" :disabled="!!busy" @click="refresh"><Icon name="refresh" :size="15" />刷新记录</button>
          <label class="project-context-select"><span class="muted">项目</span>
            <select v-model="projectId" aria-label="当前光伏项目" :disabled="!!busy">
              <option value="">请选择项目</option>
              <option v-for="p in state.projects" :key="p.id" :value="p.id">{{ p.name }}</option>
            </select>
          </label>
          <button class="quiet" :disabled="!!busy" @click="newProjectOpen = true"><Icon name="plus" :size="15" />新建</button>
        </div>
      </div>
      <div v-if="busy" class="working-banner" role="status">
        <span class="spinner"></span>{{ busy
        }}<small>计算完成后保存结果，请稍候</small>
      </div>
      <div v-if="error" class="alert global-alert" role="alert">
        <Icon name="info" />{{ error
        }}<button aria-label="关闭错误" @click="error = ''">
          <Icon name="close" :size="15" />
        </button>
      </div>
      <div v-if="toast" class="toast" role="status">
        <Icon name="check" :size="17" />{{ toast }}
      </div>
      <main class="workspace">
        <fieldset :disabled="!!busy" class="content-fieldset">
          <MissionOverview
            v-if="stage === 'overview'"
            :state="state"
            :project="project"
            :selected="selected"
            :binary="binary"
            @navigate="go"
            @new-project="newProjectOpen = true"
          />
          <section v-else-if="stage === 'remote' && !project?.case_id" class="remote-workbench">
            
            <section class="panel empty-state">
              <Icon name="layers" :size="38" />
              <h2>{{ project ? '当前项目尚未关联影像资料' : '请选择需要研判的项目' }}</h2>
              <p>{{ project ? '该项目还没有可用的影像数据和核查任务。可先开展红线数据预检，或在项目列表选择已配置影像的案例。' : '使用右上角项目列表进入对应专题；尚未选定项目时，各工作页面均可浏览。' }}</p>
              <button v-if="project" class="primary" @click="go('intake')">进入数据预检<Icon name="arrow" :size="16" /></button>
            </section>
          </section>
          <RemoteWorkbench
            v-else-if="
              stage === 'remote' || (stage === 'archive' && project?.case_id)
            "
            :key="projectId"
            ref="remoteRef"
            :api="api"
            :binary="binary"
            :run-task="task"
            :project-id="projectId"
            :project-name="project?.name"
            :is-case-project="project?.case_id === 'tiangang'"
            :focus-review="stage === 'archive'"
            @refresh="refreshData"
            @create-case="createCaseProject"
          />
          <template v-else-if="stage === 'intake'">
            
            <div class="intake-grid">
              <aside class="panel input-panel">
                <div class="panel-heading">
                  <Icon name="file" />
                  <h2>拟建红线</h2>
                  <span class="chip">GeoJSON</span>
                </div>
                <label
                  >数据来源<select v-model="draft.sample" @change="resetInput">
                    <option
                      v-for="s in state.samples"
                      :value="s.key"
                      :key="s.key"
                    >
                      {{ s.label }}
                    </option>
                    <option value="upload">上传文件</option>
                  </select></label
                ><label class="dropzone"
                  ><input
                    ref="fileInput"
                    type="file"
                    accept=".geojson,.json"
                    aria-label="上传GeoJSON红线"
                    @change="upload"
                  /><Icon name="upload" :size="23" /><b>{{
                    draft.filename || "选择本地 GeoJSON"
                  }}</b
                  ><small>支持面、多部件面 · 最大 6 MB</small></label
                >
                <details class="advanced">
                  <summary>
                    坐标与修复设置<Icon name="down" :size="14" />
                  </summary>
                  <label
                    >源坐标系<input
                      v-model="draft.crs"
                      placeholder="EPSG:4326"
                      @input="invalidate" /></label
                  ><label class="inline-check"
                    ><input
                      type="checkbox"
                      v-model="draft.swap"
                      @change="invalidate"
                    />源数据轴写反，交换 X/Y</label
                  ><small>平面坐标需填写实际 EPSG 编号。</small>
                </details>
                <div class="quality-hint">
                  <Icon name="shield" />
                  <p>
                    前置检查坐标、环闭合和自相交，超出底图覆盖范围会被拦截。
                  </p>
                </div>
                <button class="primary full" @click="validateInput">
                  <Icon name="check" :size="17" />检查红线数据
                </button>
                <div
                  v-if="validation"
                  :class="[
                    'quality-result',
                    validation.passed ? 'passed' : 'blocked',
                  ]"
                >
                  <b>{{
                    validation.passed ? "数据可进入分析" : "需要先修正数据"
                  }}</b><span
                    >{{ validation.normalized.features.length }} 个有效要素 ·
                    {{ validation.issues.length }} 条发现</span
                  ><button
                    class="quiet"
                    @click="saveJson(validation, '质检记录.json')"
                  >
                    <Icon name="download" :size="14" />保存质检记录
                  </button>
                </div>
              </aside>
              <section class="map-panel">
                <div class="map-title">
                  <div>
                    <span class="kicker">DATA PREVIEW</span>
                    <h2>
                      {{
                        validation?.requires_confirmation
                          ? "核对修复前后的边界"
                          : "拟建红线与约束概览"
                      }}
                    </h2>
                  </div>
                  <div class="segmented" v-if="validation">
                    <button
                      :class="{ active: preview === 'original' }"
                      @click="preview = 'original'"
                    >
                      原始输入</button
                    ><button
                      :class="{ active: preview === 'normalized' }"
                      @click="preview = 'normalized'"
                    >
                      规范化结果
                    </button>
                  </div>
                </div>
                <GeoMap
                  :constraints="state.constraints"
                  :original-layer="previewGeo"
                />
                <div class="map-note">
                  <Icon name="info" :size="15" /><span
                    >演示范围：经度 114.33–114.43、纬度
                    30.46–30.55。真实项目需替换权威底图。</span
                  >
                </div>
              </section>
            </div>
            <section v-if="validation" class="panel validation-panel">
              <div class="panel-heading">
                <h2>质量检查记录</h2>
                <span class="chip">{{ validation.input_hash }}</span>
              </div>
              <p v-if="!validation.issues.length" class="success-text">
                <Icon
                  name="check"
                  :size="17"
                />坐标范围、轴顺序、多边形结构与拓扑通过检查。
              </p>
              <div
                v-for="(issue, i) in validation.issues"
                :key="i"
                :class="['issue-row', issue.kind]"
              >
                <Icon
                  :name="issue.kind === 'error' ? 'info' : 'refresh'"
                  :size="16"
                /><b>{{
                  issue.feature ? "要素 " + issue.feature : "全局检查"
                }}</b
                ><span>{{ issue.message }}</span>
              </div>
              <label
                v-if="validation.passed && validation.requires_confirmation"
                class="confirm-repair"
                ><input
                  v-model="repairConfirmed"
                  type="checkbox"
                />已查看规范化边界，确认本次修复与坐标转换结果</label
              >
            </section>
            <section class="panel parameters">
              <div>
                <span class="kicker">REVIEW PARAMETERS</span>
                <h2>设置空间审查参数</h2>
                <p>缓冲用于保守避让，图斑阈值用于清理碎片。</p>
              </div>
              <label
                >避让缓冲 / m<input
                  v-model.number="params.buffer_m"
                  type="number"
                  min="0"
                  max="2000" /></label
              ><label
                >最小图斑 / ㎡<input
                  v-model.number="params.min_area_m2"
                  type="number"
                  min="0"
                  max="1000000" /></label
              ><button
                class="primary"
                :disabled="
                  !projectId ||
                  !!project?.case_id ||
                  !validation?.passed ||
                  (validation.requires_confirmation && !repairConfirmed)
                "
                @click="run"
              >
                生成审查方案<Icon name="arrow" :size="17" />
              </button>
            </section>
            <p v-if="project?.case_id" class="muted form-note">当前项目使用真实影像核查资料；空间联审需要另行准备与项目位置匹配的权威约束底图。</p>
            <p v-if="!projectId" class="muted form-note">
              请先新建光伏项目；质检预览可独立进行。
            </p>
          </template>
          <template v-else-if="stage === 'analysis'">
            
            <div v-if="!selected" class="empty-state panel">
              <Icon name="map" :size="38" />
              <h2>尚未选中审查方案</h2>
              <p>完成质检与空间分析，或从档案选择已有方案。</p>
              <button
                class="primary"
                @click="go(projectRuns.length ? 'archive' : 'intake')"
              >
                {{ projectRuns.length ? "选择已有方案" : "去检查数据"
                }}<Icon name="arrow" :size="16" />
              </button>
            </div>
            <template v-else>
              <div class="scheme-strip">
                <div>
                  <span class="chip" :class="selected.review_status">{{
                    statusName(selected.review_status)
                  }}</span><b>{{ selected.project_name }}</b
                  ><small>{{ selected.run_id }}</small>
                </div>
                <div>
                  <button @click="adopt(selected)">
                    <Icon name="refresh" :size="15" />以此方案调整</button
                  ><button @click="download(selected, 'map')">
                    <Icon name="download" :size="15" />专题图</button
                  ><button class="primary" @click="go('archive')">
                    复核与归档<Icon name="arrow" :size="15" />
                  </button>
                </div>
              </div>
              <div class="metrics">
                <article>
                  <small>拟建红线面积</small
                  ><strong
                    >{{ fmt(selected.metrics.original_area_m2 / 10000)
                    }}<em>公顷</em></strong
                  ><span>规范化输入范围</span>
                </article>
                <article>
                  <small>直接压占 · 去重</small
                  ><strong
                    >{{ fmt(selected.metrics.overlap_area_m2 / 10000)
                    }}<em>公顷</em></strong
                  ><span>占红线 {{ selected.metrics.overlap_rate }}%</span>
                </article>
                <article class="highlight">
                  <small>避让后保留</small
                  ><strong
                    >{{ fmt(selected.metrics.compliant_area_m2 / 10000)
                    }}<em>公顷</em></strong
                  ><span
                    >保留率 {{ selected.metrics.retention_rate }}% ·
                    {{ selected.layers.compliant.features.length }} 块</span
                  >
                </article>
                <article>
                  <small>多重约束交叠</small
                  ><strong
                    >{{
                      fmt(
                        selected.geometry_metrics?.multi_constraint_m2 / 10000,
                      )
                    }}<em>公顷</em></strong
                  ><span>双重 / 三重约束互斥分区</span>
                </article>
              </div>
              <div class="analysis-grid">
                <section class="map-panel">
                  <div class="map-title">
                    <div>
                      <span class="kicker">THEMATIC MAP</span>
                      <h2>
                        {{
                          showArrays && selected.design
                            ? "阵列几何排布"
                            : "空间冲突与避让"
                        }}
                      </h2>
                    </div>
                    <div class="segmented" v-if="selected.design">
                      <button
                        :class="{ active: !showArrays }"
                        @click="showArrays = false"
                      >
                        约束分析</button
                      ><button
                        :class="{ active: showArrays }"
                        @click="showArrays = true"
                      >
                        阵列排布
                      </button>
                    </div>
                  </div>
                  <GeoMap
                    :key="selected.run_id"
                    :constraints="selected.constraints_snapshot"
                    :original-layer="selected.layers.original"
                    :overlap-layer="selected.layers.overlap"
                    :compliant-layer="selected.layers.compliant"
                    :conflict-layer="selected.layers.conflicts"
                    :array-layer="showArrays ? selected.design?.layer : null"
                  />
                  <div class="map-note">
                    <span
                      >缓冲 {{ selected.params.buffer_m }} m · 最小图斑
                      {{ selected.params.min_area_m2 }} ㎡</span
                    ><span>{{ selected.rule_version }}</span>
                  </div>
                </section>
                <section class="panel evidence-panel">
                  <div class="panel-heading">
                    <h2>面积收支</h2>
                    <span class="chip approved">{{
                      selected.area_budget ? "已闭合" : "历史版本"
                    }}</span>
                  </div>
                  <template v-if="selected.area_budget"
                    ><div class="budget-bar">
                      <span
                        v-for="x in budget"
                        :key="x.label"
                        :style="{ width: x.percent + '%', background: x.color }"
                        :title="x.label + ' ' + fmt(x.area) + '㎡'"
                      ></span>
                    </div>
                    <div v-for="x in budget" :key="x.label" class="budget-row">
                      <i :style="{ background: x.color }"></i
                      ><span>{{ x.label }}</span
                      ><b>{{ fmt(x.area / 10000) }}<small> 公顷</small></b>
                    </div>
                    <p class="micro">
                      残差 {{ selected.area_budget.residual_m2 }} ㎡；容差
                      {{ selected.area_budget.tolerance_m2 }} ㎡。
                    </p></template
                  >
                  <div class="divider"></div>
                  <h3>约束压占明细</h3>
                  <div
                    v-for="x in selected.overlaps"
                    :key="x.key"
                    class="constraint-row"
                  >
                    <i :style="{ background: x.color }"></i
                    ><span>{{ x.name }}</span
                    ><b>{{ fmt(x.overlap_area_m2 / 10000) }} ha</b>
                  </div>
                  <details class="advanced">
                    <summary>
                      多重冲突互斥分区<Icon name="down" :size="14" />
                    </summary>
                    <p
                      v-for="(f, i) in selected.layers.conflicts?.features ||
                      []"
                      :key="i"
                      class="micro"
                    >
                      {{ f.properties.name }}：{{ fmt(f.properties.area_m2) }}
                      ㎡
                    </p>
                    <p
                      v-if="!selected.layers.conflicts?.features.length"
                      class="micro"
                    >
                      该批次没有互斥冲突分区。
                    </p>
                  </details>
                  <small>分层压占可交叠，总量按几何并集去重。</small>
                </section>
              </div>
              <section class="panel compare-panel">
                <div class="section-head">
                  <div>
                    <span class="kicker">SENSITIVITY ANALYSIS</span>
                    <h2>参数敏感性与方案比选</h2>
                    <p>
                      使用所选方案的原始输入与修复设置，最多计算 12 个组合。
                    </p>
                  </div>
                </div>
                <div class="compare-controls">
                  <label
                    >缓冲 / m<input
                      v-model="buffersText"
                      placeholder="0,50,100,150,200" /></label
                  ><label
                    >最小图斑 / ㎡<input
                      v-model="areasText"
                      placeholder="1000,3000" /></label
                  ><button @click="compare">
                    <Icon name="layers" :size="16" />计算并保存组合
                  </button>
                </div>
                <div class="table-wrap">
                  <table>
                    <thead>
                      <tr>
                        <th>方案 / 状态</th>
                        <th>缓冲 / 图斑</th>
                        <th>保留 / ha</th>
                        <th>保留率</th>
                        <th>计算复用</th>
                        <th>对照</th>
                      </tr>
                    </thead>
                    <tbody>
                      <tr
                        v-for="r in projectRuns"
                        :key="r.run_id"
                        :class="{ selected: r.run_id === runId }"
                      >
                        <td>
                          <button class="table-link" @click="chooseRun(r)">
                            {{ shortId(r.run_id)
                            }}<small>{{ statusName(r.review_status) }}</small>
                          </button>
                        </td>
                        <td>
                          {{ r.params.buffer_m }} m /
                          {{ r.params.min_area_m2 }} ㎡
                        </td>
                        <td>{{ fmt(r.metrics.compliant_area_m2 / 10000) }}</td>
                        <td>
                          <span class="rate-bar"
                            ><i
                              :style="{ width: r.metrics.retention_rate + '%' }"
                            ></i></span
                          >{{ r.metrics.retention_rate }}%
                        </td>
                        <td>
                          {{
                            r.reused_stages.length
                              ? "复用 " + r.reused_stages.length + " 个阶段"
                              : "完整计算"
                          }}
                        </td>
                        <td>
                          <input
                            type="checkbox"
                            :aria-label="'对比 ' + r.run_id"
                            :checked="comparison.includes(r.run_id)"
                            @change="toggleCompare(r.run_id)"
                          />
                        </td>
                      </tr>
                    </tbody>
                  </table>
                </div>
                <div v-if="compared.length === 2" class="pair-comparison">
                  <div class="comparison-summary">
                    <b
                      >{{ shortId(compared[0].run_id) }} →
                      {{ shortId(compared[1].run_id) }}</b
                    ><span
                      >保留变化
                      {{
                        fmt(
                          (compared[1].metrics.compliant_area_m2 -
                            compared[0].metrics.compliant_area_m2) /
                            10000,
                        )
                      }}
                      ha</span
                    ><small
                      >{{
                        compared[0].input_hash === compared[1].input_hash
                          ? "输入一致"
                          : "输入不同"
                      }}
                      ·
                      {{
                        compared[0].constraints_version.bundle_hash ===
                        compared[1].constraints_version.bundle_hash
                          ? "底图一致"
                          : "底图不同"
                      }}</small
                    >
                  </div>
                  <div class="compare-maps">
                    <div v-for="r in compared" :key="r.run_id">
                      <small
                        >{{ shortId(r.run_id) }} · {{ r.params.buffer_m }} m /
                        {{ r.params.min_area_m2 }} ㎡</small
                      ><GeoMap
                        compact
                        :constraints="r.constraints_snapshot"
                        :original-layer="r.layers.original"
                        :compliant-layer="r.layers.compliant"
                      />
                    </div>
                  </div>
                </div>
                <p v-else class="micro">
                  勾选两个方案，查看同屏专题图与指标差异。
                </p>
              </section>
              <section class="panel layout-panel">
                <div class="section-head">
                  <div>
                    <span class="kicker">GEOMETRIC ARRAY PACKING</span>
                    <h2>剩余地块，能放下多少组件？</h2>
                    <p>
                      矩形阵列边界包含校验，比较离散方向和起始位置，输出实际桌位。
                    </p>
                  </div>
                  <Icon name="grid" :size="28" />
                </div>
                <div class="layout-controls">
                  <label
                    >组件倾角 / °<input
                      v-model.number="layoutParams.tilt"
                      type="number"
                      min="5"
                      max="45" /></label
                  ><label
                    >边界退距 / m<input
                      v-model.number="layoutParams.setback"
                      type="number"
                      min="0"
                      max="50" /></label
                  ><button
                    :disabled="selected.review_status !== 'draft'"
                    class="primary"
                    @click="design"
                  >
                    <Icon name="sun" :size="17" />{{
                      selected.design ? "重新计算阵列" : "计算阵列排布"
                    }}</button
                  ><small v-if="selected.review_status !== 'draft'"
                    >已提交的证据冻结；调整需创建修改副本。</small
                  >
                </div>
                <template v-if="selected.design"
                  ><div class="layout-results">
                    <article>
                      <small>可布置阵列</small
                      ><strong
                        >{{ fmt(selected.design.table_count)
                        }}<em>桌</em></strong
                      >
                    </article>
                    <article>
                      <small>组件总数</small
                      ><strong
                        >{{ fmt(selected.design.module_count)
                        }}<em>块</em></strong
                      >
                    </article>
                    <article>
                      <small>几何排布容量</small
                      ><strong
                        >{{ fmt(selected.design.capacity_mwp)
                        }}<em>MWp</em></strong
                      >
                    </article>
                    <article>
                      <small>冬至正午遮阴行距</small
                      ><strong
                        >{{ selected.design.row_pitch_m }}<em>m</em></strong
                      >
                    </article>
                  </div>
                  <p v-if="project?.target_mw > 0" class="soft-note">
                    项目目标 {{ project.target_mw }} MWp；当前二维排布
                    {{
                      selected.design.capacity_mwp >= project.target_mw
                        ? "达到目标"
                        : "尚未达到目标"
                    }}，
                    {{
                      selected.design.capacity_mwp >= project.target_mw
                        ? "余量"
                        : "缺口"
                    }}
                    {{
                      fmt(
                        Math.abs(
                          selected.design.capacity_mwp - project.target_mw,
                        ),
                      )
                    }}
                    MWp。 工程可行性仍需地形与并网资料校核。
                  </p>
                  <p class="micro">
                    48 块 / 桌，550 Wp / 块；每八行增加 4 m 检修通道。搜索
                    {{ selected.design.search.length }} 个组合，投影格网偏角
                    {{ selected.design.chosen.angle }}°。
                  </p>
                  <div class="button-row">
                    <button
                      @click="
                        showArrays = true;
                        scrollToMap();
                      "
                    >
                      <Icon name="map" :size="16" />查看地图排布</button
                    ><button @click="download(selected, 'layout')">
                      <Icon name="download" :size="16" />排布专题图 SVG</button
                    ><button @click="download(selected, 'arrays')">
                      阵列 GeoJSON
                    </button>
                  </div>
                  <ul class="assumptions">
                    <li v-for="s in selected.design.assumptions" :key="s">
                      {{ s }}
                    </li>
                  </ul></template
                >
                <p v-else class="micro">
                  二维平地几何校核，尚未验证坡度、地基、并网及全年逐时遮阴。
                </p>
              </section>
              <SpatialDecision
                :run="selected"
                :project="project"
                @revise="useRetained"
                @review="go('archive')"
              /> </template
          ></template>
          <template v-else>
            
            <div class="archive-overview">
              <div>
                <Icon name="shield" :size="23" /><span
                  >当前生效方案<b>{{
                    project?.active_run_id || "尚未指定"
                  }}</b></span
                >
              </div>
              <span>仅通过内部复核的方案可生效或回滚</span>
            </div>
            <div class="archive-grid">
              <section class="panel archive-list">
                <div class="section-head">
                  <h2>项目方案</h2>
                  <span class="chip">{{ projectRuns.length }} 个版本</span>
                </div>
                <label class="search-field"
                  ><Icon name="search" :size="16" /><input
                    v-model="search"
                    placeholder="搜索批次或状态" /></label
                ><button
                  v-for="r in filteredRuns"
                  :key="r.run_id"
                  :class="['archive-item', { selected: r.run_id === runId }]"
                  @click="chooseRun(r)"
                >
                  <span class="chip" :class="r.review_status">{{
                    statusName(r.review_status)
                  }}</span><b>{{ shortId(r.run_id) }}</b
                  ><small
                    >{{ r.timestamp }} · 缓冲 {{ r.params.buffer_m }}m</small
                  ><span
                    >{{ fmt(r.metrics.compliant_area_m2 / 10000) }} ha
                    <i v-if="r.run_id === project?.active_run_id"
                      >当前生效</i
                    ></span
                  >
                </button>
                <p v-if="!filteredRuns.length" class="empty-inline">
                  暂无符合条件的方案。
                </p>
              </section>
              <section class="panel review-detail" v-if="selected">
                <div class="section-head">
                  <div>
                    <span class="kicker">{{ selected.run_id }}</span>
                    <h2>{{ statusName(selected.review_status) }}</h2>
                  </div>
                  <button class="quiet" @click="go('analysis')">
                    查看空间依据<Icon name="arrow" :size="15" />
                  </button>
                </div>
                <div class="review-facts">
                  <span
                    >保留面积<b
                      >{{
                        fmt(selected.metrics.compliant_area_m2 / 10000)
                      }}
                      ha</b
                    ></span
                  ><span
                    >阵列校核<b>{{
                      selected.design
                        ? selected.design.capacity_mwp + " MWp"
                        : "尚未计算"
                    }}</b></span
                  ><span
                    >底图版本<b>{{
                      selected.constraints_version.version_tag
                    }}</b></span
                  >
                </div>
                <div v-if="!selected.design" class="soft-note">
                  <Icon
                    name="info"
                    :size="17"
                  />尚未计算阵列，复核意见应明确是否只核查空间约束。
                </div>
                <label
                  v-if="
                    ['draft', 'pending', 'approved'].includes(
                      selected.review_status,
                    )
                  "
                  >方案选择理由 / 内部复核意见<textarea
                    v-model.trim="reviewNote"
                    rows="3"
                    placeholder="填写选择理由、核查范围，或明确整改事项"
                  ></textarea>
                </label>
                <div class="button-row">
                  <button
                    v-if="selected.review_status === 'draft'"
                    class="primary"
                    :disabled="
                      !reviewNote || selected.metrics.compliant_area_m2 <= 0
                    "
                    @click="review('submit')"
                  >
                    提交内部复核<Icon name="arrow" :size="16" /></button
                  ><template v-if="selected.review_status === 'pending'"
                    ><button
                      class="primary"
                      :disabled="!reviewNote"
                      @click="review('approve')"
                    >
                      <Icon name="check" :size="16" />复核通过</button
                    ><button :disabled="!reviewNote" @click="review('return')">
                      退回整改
                    </button></template
                  ><button
                    v-if="selected.review_status === 'approved'"
                    :disabled="!reviewNote"
                    @click="review('archive')"
                  >
                    <Icon name="archive" :size="16" />归档</button
                  ><button
                    v-if="
                      ['approved', 'archived'].includes(
                        selected.review_status,
                      ) && project?.active_run_id !== selected.run_id
                    "
                    @click="activateDialog = selected"
                  >
                    设为生效 / 回滚</button
                  ><button @click="adopt(selected)">创建修改副本</button>
                </div>
                <div class="divider"></div>
                <h3>可复核的交付材料</h3>
                <div class="export-options">
                  <button
                    v-for="x in exports"
                    :key="x.kind"
                    @click="download(selected, x.kind)"
                  >
                    <Icon :name="x.icon" /><span
                      ><b>{{ x.title }}</b
                      ><small>{{ x.detail }}</small></span
                    ><Icon name="download" :size="17" />
                  </button>
                </div>
                <details class="advanced">
                  <summary>
                    版本与计算记录<Icon name="down" :size="14" />
                  </summary>
                  <p class="micro">
                    输入 {{ selected.input_hash }}<br />底图
                    {{ selected.constraints_version.bundle_hash }}<br />{{
                      selected.rule_version
                    }}
                    · {{ selected.algorithm_version || "历史算法" }}<br />父方案
                    {{ selected.parent_run_id || "首次生成" }}
                  </p>
                  <p v-for="s in selected.steps" :key="s.step" class="micro">
                    {{ s.name }} · {{ s.status }}<br />{{ s.message }}
                  </p>
                </details>
                <h3>项目操作轨迹</h3>
                <div class="timeline">
                  <article v-for="e in events.slice(0, 20)" :key="e.id">
                    <i></i>
                    <div>
                      <span>{{ e.timestamp }} · {{ e.actor }}</span
                      ><b>{{ actionLabel(e.action) }}</b>
                      <p>{{ e.detail }}</p>
                    </div>
                  </article>
                </div>
              </section>
              <section v-else class="panel empty-state">
                <Icon name="archive" :size="36" />
                <h2>选择方案，查看证据与复核</h2>
                <button @click="go('intake')">
                  开始新预审<Icon name="arrow" :size="16" />
                </button>
              </section>
            </div>
          </template>
        </fieldset>
        <footer class="app-footer">
          <span>光域 · 光伏项目内部预审</span
          ><span>本地持久化 · {{ state.rule_version }}</span>
        </footer>
      </main>
      <button
        class="agent-launcher"
        :aria-expanded="agentOpen"
        @click="agentOpen = !agentOpen"
      >
        <span class="bot-symbol"><Icon name="bot" :size="21" /></span
        ><span>天工<small>GIS 助手</small></span
        ><Icon :name="agentOpen ? 'close' : 'chevron'" :size="16" />
      </button>
      <aside v-if="agentOpen" class="agent-drawer">
        <div class="drawer-heading">
          <span class="bot-symbol"><Icon name="bot" :size="22" /></span>
          <div>
            <h2>天工</h2>
            <small>GIS 工具协作</small>
          </div>
          <button
            class="icon-button"
            @click="agentOpen = false"
            aria-label="收起天工"
          >
            <Icon name="close" />
          </button>
        </div>
        <div class="agent-context">
          <small>当前工具上下文</small><b>{{ project?.name || "未选择项目" }}</b
          ><span>{{
            project?.case_id || stage === "remote"
              ? "影像研判中当前所选任务"
              : stage === "intake"
                ? "红线输入草稿"
                : shortId(runId)
          }}</span>
        </div>
        <div ref="chatBox" class="chat-messages" aria-live="polite">
          <article v-for="(m, i) in messages" :key="i" :class="m.role">
            <small>{{ m.role === "user" ? "我" : "天工" }}</small>
            <p>{{ m.text }}</p>
            <span v-if="m.tool" class="tool-label">{{
              toolLabel(m.tool)
            }}</span>
          </article>
        </div>
        <div v-if="agentPlan" class="tool-plan">
          <span class="kicker">待确认的工具计划</span
          ><b>{{ agentPlan.title }}</b>
          <p>{{ planSummary }}</p>
          <div class="button-row">
            <button class="primary" :disabled="!!busy" @click="confirmAgent">
              确认执行</button
            ><button @click="agentPlan = null">取消</button>
          </div>
        </div>
        <div class="agent-chips">
          <template v-if="project?.case_id || stage === 'remote'"
            ><button @click="ask('根据当前数据规划影像核查')">规划核查</button
            ><button @click="ask('解读当前影像结果')">解读结果</button
            ><button @click="ask('自动处理当前两期影像')">影像处理</button
            ><button @click="ask('导出影像证据包')">证据包</button></template
          >
          <template v-else
            ><button @click="ask('检查数据')">质检</button
            ><button @click="ask('解读当前方案')">解读</button
            ><button @click="ask('比较50米和100米缓冲方案')">
              50 / 100m 比选</button
            ><button @click="ask('导出报告')">报告</button></template
          >
        </div>
        <form @submit.prevent="ask(agentInput)">
          <textarea
            v-model="agentInput"
            rows="2"
            :placeholder="
              project?.case_id || stage === 'remote'
                ? '例如：按当前两期影像规划核查并处理'
                : '例如：缓冲改到 100 米重新预审'
            "
            @keydown.enter.exact.prevent="ask(agentInput)"
          ></textarea
          ><button
            class="primary"
            :disabled="!!busy || !projectId || !agentInput.trim()"
          >
            <Icon name="arrow" :size="17" />发送
          </button>
        </form>
        <small class="agent-mode">GIS 工具计算真实数值，写入前展示计划。</small>
      </aside>
      <div
        v-if="newProjectOpen"
        class="modal-shade"
        @click.self="newProjectOpen = false"
      >
        <form class="dialog" @submit.prevent="createProject">
          <button
            type="button"
            class="dialog-close"
            aria-label="关闭新建项目"
            @click="newProjectOpen = false"
          >
            <Icon name="close" /></button
          ><span class="kicker">NEW PROJECT</span>
          <h2>新建光伏预审项目</h2>
          <p>串起红线、候选方案与复核记录。</p>
          <label
            >项目名称<input
              v-model.trim="newProject.name"
              required
              maxlength="100" /></label
          ><label>项目区域<input v-model.trim="newProject.location" /></label
          ><label
            >目标装机 / MWp<input
              v-model.number="newProject.target_mw"
              type="number"
              min="0"
              max="100000"
              step="0.1" /></label
          ><button class="primary full" :disabled="!!busy">
            创建项目<Icon name="arrow" :size="17" />
          </button>
        </form>
      </div>
      <div
        v-if="activateDialog"
        class="modal-shade"
        @click.self="activateDialog = null"
      >
        <section class="dialog">
          <h2>确认切换生效方案</h2>
          <p>
            将
            {{ shortId(activateDialog.run_id) }} 设为生效版本，切换记录会保留。
          </p>
          <div class="button-row">
            <button class="primary" :disabled="!!busy" @click="activate">
              确认切换</button
            ><button @click="activateDialog = null">取消</button>
          </div>
        </section>
      </div>
      <div
        v-if="settingsOpen"
        class="modal-shade"
        @click.self="settingsOpen = false"
      >
        <form class="dialog" @submit.prevent="savePreferences">
          <button
            class="dialog-close"
            type="button"
            @click="settingsOpen = false"
            aria-label="关闭个人设置"
          >
            <Icon name="close" /></button
          ><span class="kicker">LOCAL WORKSPACE</span>
          <h2>{{ session.user.name }}的工作设置</h2>
          <label>所属机构<input v-model.trim="prefs.organization" /></label
          ><label>岗位<input v-model.trim="prefs.position" /></label>
          <div class="field-pair">
            <label
              >默认缓冲 / m<input
                type="number"
                v-model.number="prefs.defaultBufferM"
                min="0"
                max="2000" /></label
            ><label
              >默认图斑 / ㎡<input
                type="number"
                v-model.number="prefs.defaultMinAreaM2"
                min="0"
                max="1000000"
            /></label>
          </div>
          <small>仅在开始新输入时使用，不会改写当前方案。</small>
          <div class="button-row">
            <button class="primary" :disabled="!!busy">保存设置</button
            ><button type="button" @click="logout">
              <Icon name="logout" :size="16" />退出登录
            </button>
          </div>
        </form>
      </div>
    </template>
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
import Icon from "./components/PvIcon.vue";
import GeoMap from "./components/GeoMap.vue";
import MissionOverview from "./components/MissionOverview.vue";
import RemoteWorkbench from "./components/RemoteWorkbench.vue";
import SpatialDecision from "./components/SpatialDecision.vue";
import "./styles/pv-workspace.css";
import "./styles/pv-mission.css";
import "./styles/pv-finish.css";
const host =
  location.port === "5173"
    ? `http://${location.hostname}:5000`
    : location.origin;
const read = (k, f) => {
  try {
    return JSON.parse(localStorage.getItem(k)) ?? f;
  } catch {
    return f;
  }
};
const session = ref(read("pv-session", null)),
  register = ref(false),
  auth = reactive({ account: "", password: "", name: "" }),
  busy = ref(""),
  error = ref(""),
  toast = ref("");
const stages = [
  { id: "overview", name: "项目总览", icon: "grid" },
  { id: "intake", name: "数据预检", icon: "file" },
  { id: "analysis", name: "空间方案", icon: "map" },
  { id: "remote", name: "影像研判", icon: "layers" },
  { id: "archive", name: "复核成果", icon: "archive" },
];
const pageHeading = computed(() => {
  const headings = {
    overview: { kicker: '光伏项目 / 内部研判工作台', title: '项目总览' },
    intake: { kicker: '01 / INPUT & QUALITY', title: '数据准入检查' },
    analysis: { kicker: '02 / OVERLAY & ALTERNATIVES', title: '空间联审与选址方案' },
    remote: { kicker: '遥感证据 / 影像研判', title: project.value ? project.value.name + ' · 影像研判' : '影像研判' },
    archive: { kicker: '03 / REVIEW & EVIDENCE', title: '内部复核与成果归档' },
  };
  return headings[stage.value] || headings.overview;
});
const fromUrl = new URLSearchParams(location.search).get("stage"),
  stage = ref(stages.some((s) => s.id === fromUrl) ? fromUrl : "overview");
const state = reactive({
    projects: [],
    runs: [],
    remote_jobs: [],
    events: [],
    samples: [],
    constraints: {},
    constraints_version: {},
  }),
  projectId = ref(""),
  runId = ref(""),
  comparison = ref([]),
  search = ref("");
const defaults = {
    organization: "",
    position: "",
    defaultBufferM: 50,
    defaultMinAreaM2: 1000,
    density: 1,
    favorites: [],
  },
  prefs = reactive({ ...defaults });
const draft = reactive({
    sample: "normal",
    geojson: null,
    filename: "",
    crs: "EPSG:4326",
    swap: false,
    parent: "",
  }),
  params = reactive({ buffer_m: 50, min_area_m2: 1000, density_mw_ha: 1 });
const validation = ref(null),
  repairConfirmed = ref(false),
  preview = ref("original"),
  buffersText = ref("0,50,100,150,200"),
  areasText = ref("1000,3000"),
  reviewNote = ref(""),
  showArrays = ref(false),
  layoutParams = reactive({ tilt: 25, setback: 5 });
const newProjectOpen = ref(false),
  settingsOpen = ref(false),
  newProject = reactive({ name: "", location: "", target_mw: 0 }),
  activateDialog = ref(null);
const agentOpen = ref(false),
  agentInput = ref(""),
  agentPlan = ref(null),
  chatBox = ref(null),
  fileInput = ref(null),
  messages = ref([
    {
      role: "assistant",
      text: "我是天工。可以调用空间或影像工具，解读计算结果，形成问题清单与证据。写入前会展示处理目标和工具计划。",
    },
  ]);
const remoteRef = ref(null);
const exports = [
  {
    kind: "bundle",
    icon: "archive",
    title: "完整证据包",
    detail: "报告、专题图、图层、版本与校验清单",
  },
  {
    kind: "map",
    icon: "map",
    title: "空间审查专题图",
    detail: "SVG · 比例尺、格网北、图例、数据来源",
  },
  {
    kind: "geojson",
    icon: "layers",
    title: "保留地块 GeoJSON",
    detail: "可在 QGIS 中复核",
  },
  {
    kind: "csv",
    icon: "file",
    title: "指标统计 CSV",
    detail: "UTF-8 BOM · 方便表格软件读取",
  },
];
const statuses = {
    draft: "候选草稿",
    pending: "待内部复核",
    returned: "退回整改",
    approved: "复核通过",
    archived: "已归档",
  },
  statusName = (s) => statuses[s] || s,
  fmt = (n) =>
    Number(n || 0).toLocaleString("zh-CN", { maximumFractionDigits: 2 }),
  shortId = (id) => id?.replace(/^RUN-/, "") || "未选择";
const project = computed(() =>
    state.projects.find((p) => p.id === projectId.value),
  ),
  projectRuns = computed(() =>
    state.runs.filter((r) => r.project_id === projectId.value),
  ),
  selected = computed(() =>
    projectRuns.value.find((r) => r.run_id === runId.value),
  ),
  events = computed(() =>
    state.events.filter((e) => e.project_id === projectId.value),
  ),
  filteredRuns = computed(() =>
    projectRuns.value.filter((r) =>
      (r.run_id + statusName(r.review_status)).includes(search.value),
    ),
  ),
  compared = computed(() =>
    comparison.value
      .map((id) => projectRuns.value.find((r) => r.run_id === id))
      .filter(Boolean),
  );
const rawGeo = computed(
    () =>
      draft.geojson ||
      state.samples.find((s) => s.key === draft.sample)?.geojson,
  ),
  previewGeo = computed(() =>
    validation.value
      ? preview.value === "normalized"
        ? validation.value.normalized
        : validation.value.original
      : rawGeo.value,
  );
const budget = computed(() => {
  const b = selected.value?.area_budget || {};
  return [
    ["直接压占", "direct_overlap_m2", "#bf8d80"],
    ["新增缓冲", "buffer_loss_m2", "#c9b58b"],
    ["碎片清理", "sliver_loss_m2", "#a6ac99"],
    ["保留地块", "retained_m2", "#72a58d"],
  ].map(([label, key, color]) => ({
    label,
    color,
    area: b[key] || 0,
    percent: ((b[key] || 0) / (b.original_m2 || 1)) * 100,
  }));
});
const planSummary = computed(() => {
  const p = agentPlan.value?.payload || {};
  if (agentPlan.value?.tool === "remote_chain")
    return `任务 ${agentPlan.value.id}；水体阈值 ${p.threshold}；最小图斑 ${p.min_patch_m2}㎡；云边缘 ${p.cloud_margin} 像元。依次调用质量、校准、指数、变化与报告工具。`;
  return `目标：${project.value?.name || ""}；${p.buffer_m !== undefined ? "缓冲 " + p.buffer_m + "m；" : ""}${p.min_area_m2 !== undefined ? "最小图斑 " + p.min_area_m2 + "㎡；" : ""}${p.buffers ? "缓冲组合 " + p.buffers.join(" / ") + "m" : ""}${agentPlan.value?.run_id ? " 所选批次 " + shortId(agentPlan.value.run_id) : ""}`;
});
function toolLabel(t) {
  return (
    {
      inspect: "读取方案依据",
      validate: "数据质检",
      run: "空间联审",
      compare: "参数组合比选",
      design: "阵列排布",
      export: "证据导出",
      activate: "切换生效版本",
      remote_chain: "遥感工具链",
    }[t] || t
  );
}
function actionLabel(t) {
  return t
    .replace("复核：pending", "提交内部复核")
    .replace("复核：approved", "复核通过")
    .replace("复核：returned", "退回整改")
    .replace("复核：archived", "归档方案");
}
let toastTimer;
function notify(text) {
  toast.value = text;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => (toast.value = ""), 4500);
}
async function api(path, body, method = "POST") {
  const controller = new AbortController(),
    timer = setTimeout(() => controller.abort(), 180000);
  try {
    const r = await fetch(host + "/api/pv" + path, {
      method: body === undefined ? "GET" : method,
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${session.value?.token || ""}`,
      },
      body: body === undefined ? undefined : JSON.stringify(body),
      signal: controller.signal,
    });
    const d = await r
      .json()
      .catch(() => ({ message: "服务未返回有效数据，请查看本地启动日志" }));
    if (r.status === 401) logout();
    if (!r.ok) throw Error(d.message || `请求失败 ${r.status}`);
    return d.data;
  } catch (e) {
    if (e.name === "AbortError")
      throw Error(
        "计算超过三分钟；请缩小范围后重试，可刷新档案确认是否产生结果。",
      );
    if (e instanceof TypeError)
      throw Error("本地服务连接失败，请运行“启动光域.cmd”并等待服务就绪。");
    throw e;
  } finally {
    clearTimeout(timer);
  }
}
async function task(label, fn) {
  if (busy.value) return;
  busy.value = label;
  error.value = "";
  try {
    return await fn();
  } catch (e) {
    error.value = e.message;
    return null;
  } finally {
    busy.value = "";
  }
}
function go(id) {
  if (busy.value) return;
  goAfter(id);
  agentPlan.value = null;
  remember();
}
function goAfter(id) {
  stage.value = id;
  history.replaceState(null, "", "?stage=" + id);
  window.scrollTo({ top: 0, behavior: "instant" });
}
function remember() {
  if (session.value)
    localStorage.setItem(
      "pv-view-" + session.value.user.id,
      JSON.stringify({ projectId: projectId.value, runId: runId.value }),
    );
}
async function refreshData() {
  const d = await api("/workspace");
  Object.assign(state, d);
  Object.assign(prefs, defaults, d.preferences);
  if (!state.projects.some((p) => p.id === projectId.value)) {
    projectId.value = "";
    await nextTick();
  }
  if (!projectRuns.value.some((r) => r.run_id === runId.value))
    runId.value =
      project.value?.active_run_id || projectRuns.value[0]?.run_id || "";
}
async function refresh() {
  await task("读取项目记录", refreshData);
}
async function binary(path) {
  const r = await fetch(host + "/api/pv" + path, {
    headers: { Authorization: `Bearer ${session.value?.token || ""}` },
  });
  if (r.status === 401) logout();
  if (!r.ok) {
    const d = await r.json().catch(() => ({}));
    throw Error(d.message || "读取影像成果失败");
  }
  return r.blob();
}
async function createCaseProject() {
  await task("建立真实影像案例项目", async () => {
    const existing = state.projects.find((p) => p.case_id === "tiangang");
    const p =
      existing ||
      (await api("/projects", {
        name: "天岗湖光伏区域 · 遥感核查",
        location: "江苏省泗洪县天岗湖及周边",
        target_mw: 0,
        case_id: "tiangang",
      }));
    await refreshData();
    projectId.value = p.id;
    await nextTick();
    goAfter("remote");
    remember();
    notify("已进入真实影像项目；演示约束不会用于此案例。");
  });
}
function useRetained() {
  const r = selected.value;
  if (!r?.layers.compliant.features.length) return;
  draft.sample = "upload";
  draft.geojson = JSON.parse(JSON.stringify(r.layers.compliant));
  draft.filename = r.run_id + "_revised.geojson";
  draft.crs = "EPSG:4326";
  draft.swap = false;
  draft.parent = r.run_id;
  params.buffer_m = r.params.buffer_m;
  params.min_area_m2 = r.params.min_area_m2;
  params.density_mw_ha = r.density_mw_ha || 1;
  invalidate();
  goAfter("intake");
  notify("保留地块已带入为修订红线，请重新质检确认。");
}
async function login() {
  await task("正在登录", async () => {
    const r = await fetch(
      host + "/api/yixiu/auth/" + (register.value ? "register" : "login"),
      {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(auth),
      },
    );
    const d = await r.json();
    if (!r.ok) throw Error(d.message);
    session.value = d.data;
    localStorage.setItem("pv-session", JSON.stringify(d.data));
    auth.password = "";
    await refreshData();
    resetInput();
    goAfter(stage.value);
  });
}
function logout() {
  localStorage.removeItem("pv-session");
  session.value = null;
  settingsOpen.value = false;
  agentOpen.value = false;
  projectId.value = "";
  runId.value = "";
  validation.value = null;
  Object.assign(state, {
    projects: [],
    runs: [],
    remote_jobs: [],
    events: [],
    samples: [],
    constraints: {},
  });
}
async function createProject() {
  await task("创建光伏项目", async () => {
    const p = await api("/projects", newProject);
    await refreshData();
    projectId.value = p.id;
    await nextTick();
    newProjectOpen.value = false;
    goAfter("intake");
    notify("项目已创建，请检查红线数据。");
  });
}
function invalidate() {
  validation.value = null;
  repairConfirmed.value = false;
  agentPlan.value = null;
}
function resetInput() {
  draft.geojson = null;
  draft.filename = "";
  draft.crs = "EPSG:4326";
  draft.swap = false;
  draft.parent = "";
  params.buffer_m = prefs.defaultBufferM;
  params.min_area_m2 = prefs.defaultMinAreaM2;
  invalidate();
  if (fileInput.value) fileInput.value.value = "";
}
async function upload(e) {
  const f = e.target.files?.[0];
  if (!f) return;
  await task("读取红线文件", async () => {
    if (f.size > 6e6) throw Error("文件超过 6 MB，请简化或分批上传。");
    let data;
    try {
      data = JSON.parse(await f.text());
    } catch {
      throw Error("文件不是有效 JSON，请检查格式。");
    }
    if (!data || typeof data !== "object" || Array.isArray(data))
      throw Error("GeoJSON 顶层必须为对象。");
    draft.geojson = data;
    draft.filename = f.name;
    draft.sample = "upload";
    invalidate();
  });
  e.target.value = "";
}
function draftContext() {
  return {
    project_id: projectId.value,
    geojson: rawGeo.value,
    source_crs: draft.crs,
    swap_axes: draft.swap,
    ...params,
    parent_run_id: draft.parent,
    confirmed_hash: repairConfirmed.value
      ? validation.value?.normalized_hash
      : undefined,
  };
}
function selectedContext() {
  const r = selected.value;
  if (!r) return draftContext();
  return {
    project_id: projectId.value,
    run_id: r.run_id,
    geojson: r.input_validation.original,
    source_crs: r.input_validation.source_crs,
    swap_axes: r.input_validation.swap_axes,
    ...r.params,
    density_mw_ha: r.density_mw_ha || 1,
    confirmed_hash: r.input_validation.normalized_hash,
    parent_run_id: r.run_id,
  };
}
async function validateInput() {
  await task("检查坐标与拓扑", async () => {
    if (!rawGeo.value) throw Error("请先选择样例或上传 GeoJSON。");
    validation.value = await api("/validate", draftContext());
    repairConfirmed.value = false;
    preview.value = validation.value.requires_confirmation
      ? "normalized"
      : "original";
    if (validation.value.passed)
      notify(
        validation.value.requires_confirmation
          ? "修复预览已生成，请核对并确认。"
          : "红线质量检查通过。",
      );
  });
}
async function run() {
  await task("并联审查空间约束", async () => {
    const d = await api("/run", draftContext());
    if (d.blocked) {
      validation.value = d.validation;
      throw Error("红线被质检拦截，请按记录修正。");
    }
    await refreshData();
    chooseRun(d.run);
    goAfter("analysis");
    notify("方案已保存，结果与专题图可查看。");
  });
}
function chooseRun(r) {
  runId.value = r.run_id;
  reviewNote.value = "";
  showArrays.value = false;
  agentPlan.value = null;
  if (r.design) Object.assign(layoutParams, r.design.params);
  remember();
}
function adopt(r) {
  draft.geojson = structuredClone(
    JSON.parse(JSON.stringify(r.input_validation.original)),
  );
  draft.sample = "upload";
  draft.filename = r.project_name + " · 修改副本";
  draft.crs = r.input_validation.source_crs;
  draft.swap = !!r.input_validation.swap_axes;
  draft.parent = r.run_id;
  Object.assign(params, r.params, { density_mw_ha: r.density_mw_ha || 1 });
  invalidate();
  goAfter("intake");
  notify("已载入方案原始输入，调整后请重新质检。");
}
function parseList(t) {
  const s = t.split(/[,，]/).map((v) => v.trim());
  if (s.some((v) => !v || !Number.isFinite(Number(v))))
    throw Error("请输入以逗号分隔的有效数值。");
  return [...new Set(s.map(Number))];
}
async function compare() {
  await task("计算参数组合并保存候选", async () => {
    const d = await api("/compare", {
      ...selectedContext(),
      buffers: parseList(buffersText.value),
      areas: parseList(areasText.value),
    });
    if (d.blocked) throw Error("所选输入未通过当前底图质检，请创建修改副本。");
    await refreshData();
    comparison.value = d.runs.slice(0, 2).map((r) => r.run_id);
    notify(`已保存 ${d.runs.length} 个候选，可选择并对照。`);
  });
}
function toggleCompare(id) {
  comparison.value = comparison.value.includes(id)
    ? comparison.value.filter((x) => x !== id)
    : [...comparison.value.slice(-1), id];
}
async function design() {
  await task("进行阵列方向与偏移搜索", async () => {
    const r = await api("/design/" + runId.value, layoutParams);
    await refreshData();
    showArrays.value = true;
    notify(
      `排布完成：${r.design.table_count.toLocaleString()} 桌，${r.design.capacity_mwp} MWp。`,
    );
  });
}
function scrollToMap() {
  nextTick(() =>
    document.querySelector(".analysis-grid")?.scrollIntoView({
      behavior: matchMedia("(prefers-reduced-motion: reduce)").matches
        ? "instant"
        : "smooth",
      block: "start",
    }),
  );
}
async function review(action) {
  await task("保存内部复核意见", async () => {
    await api("/review/" + runId.value, { action, note: reviewNote.value });
    reviewNote.value = "";
    await refreshData();
    notify("复核记录已保存。");
  });
}
async function activate() {
  await task("切换生效方案", async () => {
    await api("/activate/" + activateDialog.value.run_id, { confirmed: true });
    activateDialog.value = null;
    await refreshData();
    notify("生效方案已切换，历史轨迹保留。");
  });
}
async function savePreferences() {
  await task("保存工作设置", async () => {
    await api("/preferences", prefs, "PUT");
    settingsOpen.value = false;
    notify("设置已保存，下次新输入时使用。");
  });
}
function saveBlob(blob, name) {
  const url = URL.createObjectURL(blob),
    a = document.createElement("a");
  a.href = url;
  a.download = name;
  a.click();
  setTimeout(() => URL.revokeObjectURL(url), 5000);
}
function saveJson(value, name) {
  saveBlob(
    new Blob([JSON.stringify(value, null, 2)], { type: "application/json" }),
    name,
  );
}
async function fetchDownload(r, kind) {
  const res = await fetch(`${host}/api/pv/export/${r.run_id}/${kind}`, {
    headers: { Authorization: `Bearer ${session.value.token}` },
  });
  if (!res.ok) {
    const e = await res.json();
    throw Error(e.message || "导出失败");
  }
  const suffix = {
    bundle: "_evidence.zip",
    map: "_map.svg",
    layout: "_layout.svg",
    arrays: "_arrays.geojson",
    geojson: ".geojson",
    csv: ".csv",
  }[kind];
  saveBlob(await res.blob(), r.run_id + suffix);
  notify("文件已生成，请查看浏览器下载。");
}
async function download(r, kind) {
  await task("生成交付文件", () => fetchDownload(r, kind));
}
async function ask(text) {
  if (!text?.trim() || busy.value) return;
  if (stage.value === "remote" || project.value?.case_id) {
    if (stage.value !== "remote") goAfter("remote");
    await nextTick();
    await remoteRef.value?.ready();
    messages.value.push({ role: "user", text });
    agentInput.value = "";
    agentPlan.value = null;
    if (/不要|不执行|不运行|解读|解释|结果|为什么/.test(text))
      messages.value.push({
        role: "assistant",
        text: remoteRef.value?.inspect(),
        tool: "inspect",
      });
    else if (/导出|报告|证据包/.test(text)) {
      await remoteRef.value?.exportEvidence();
      messages.value.push({
        role: "assistant",
        text: "已按当前影像任务整理成果与处置证据。",
        tool: "export",
      });
    } else if (/规划|核查|处理|运行|执行|自动|分析|检查/.test(text)) {
      const j = await remoteRef.value?.prepare();
      if (j) {
        agentPlan.value = {
          id: j.id,
          tool: "remote_chain",
          title: "按两期影像调用完整核查工具链",
          payload: j.params,
        };
        messages.value.push({
          role: "assistant",
          text: "已读取两期 Sentinel-2 的波段和校准信息，规划质量、校准、指数、变化及报告五个工具。确认后自动执行，并将缺失资料转为问题清单。",
          tool: "remote_chain",
        });
      }
    }
    if (
      !/不要|不执行|不运行|解读|解释|结果|为什么|导出|报告|证据包|规划|核查|处理|运行|执行|自动|分析|检查/.test(
        text,
      )
    )
      messages.value.push({
        role: "assistant",
        text: "可以规划两期影像处理、解读当前结果或导出证据包。请明确希望执行的操作；只读解读不会建立新任务。",
        tool: "inspect",
      });
    return;
  }
  await task("天工正在核对工具上下文", async () => {
    messages.value.push({ role: "user", text });
    agentInput.value = "";
    agentPlan.value = null;
    try {
      const d = await api("/agent", {
        message: text,
        context: stage.value === "intake" ? draftContext() : selectedContext(),
      });
      messages.value.push({ role: "assistant", text: d.reply, tool: d.tool });
      agentPlan.value = d.plan || null;
      if (d.validation) {
        validation.value = d.validation;
        repairConfirmed.value = false;
        preview.value = "normalized";
        goAfter("intake");
      }
      if (d.export_run_id)
        await fetchDownload(
          state.runs.find((r) => r.run_id === d.export_run_id),
          "bundle",
        );
    } catch (e) {
      messages.value.push({ role: "assistant", text: e.message });
      throw e;
    }
  });
}
async function confirmAgent() {
  if (agentPlan.value?.tool === "remote_chain") {
    const id = agentPlan.value.id;
    const j = await remoteRef.value?.executePlan(id);
    if (j) {
      agentPlan.value = null;
      messages.value.push({
        role: "assistant",
        text: remoteRef.value.inspect(),
        tool: "remote_chain",
      });
      agentOpen.value = false;
      notify("影像工具链完成，结果、问题清单与证据已保存。");
    }
    return;
  }
  await task("天工正在执行已确认计划", async () => {
    const d = await api("/agent", {
      plan_id: agentPlan.value.id,
      confirmed: true,
      context: stage.value === "intake" ? draftContext() : selectedContext(),
    });
    agentPlan.value = null;
    messages.value.push({ role: "assistant", text: d.reply, tool: d.tool });
    if (d.result?.blocked) {
      validation.value = d.result.validation;
      goAfter("intake");
      throw Error("质检未通过，请修正数据。");
    }
    await refreshData();
    const r =
      d.result?.run ||
      d.result?.runs?.[0] ||
      (d.tool === "design" ? d.result : null);
    if (r?.run_id) {
      chooseRun(r);
      goAfter("analysis");
    }
    if (d.tool === "activate") goAfter("archive");
    notify("天工工具执行已完成。");
  });
}
watch(projectId, async () => {
  comparison.value = [];
  agentPlan.value = null;
  reviewNote.value = "";
  invalidate();
  await nextTick();
  runId.value =
    project.value?.active_run_id || projectRuns.value[0]?.run_id || "";
  resetInput();
  remember();
});
watch(
  () => [
    params.buffer_m,
    params.min_area_m2,
    draft.crs,
    draft.swap,
    runId.value,
  ],
  () => (agentPlan.value = null),
);
watch(
  () => messages.value.length,
  () =>
    nextTick(() => {
      if (chatBox.value) chatBox.value.scrollTop = chatBox.value.scrollHeight;
    }),
);
function onKey(e) {
  if (e.key === "Escape") {
    settingsOpen.value = false;
    newProjectOpen.value = false;
    activateDialog.value = null;
    agentOpen.value = false;
  }
}
onMounted(async () => {
  window.addEventListener("keydown", onKey);
  if (session.value) {
    await task("恢复本地工作区", async () => {
      projectId.value = "";
      await refreshData();
      await nextTick();
      resetInput();
    });
  }
});
onBeforeUnmount(() => {
  clearTimeout(toastTimer);
  window.removeEventListener("keydown", onKey);
});
</script>
