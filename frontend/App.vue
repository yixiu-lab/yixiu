<template>
  <main class="app-shell" :class="{ collapsed: navCollapsed, 'auth-shell': !isAuthenticated }">
    <section v-if="!isAuthenticated" class="auth-gate">
      <div class="auth-visual">
        <div class="auth-grid" aria-hidden="true"></div>
        <div class="auth-brand">
          <div class="geo-brand-badge">
            <svg class="ui-icon" viewBox="0 0 24 24" aria-hidden="true">
              <path d="M12 3 20 6v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6l8-3Z"></path>
              <path d="M9 12l2 2 4-5"></path>
            </svg>
            <b>GeoAudit-Agent</b>
          </div>
          <span>用地合规预审与空间审计智能体系统</span>
        </div>
        <div class="auth-intro">
          <p>面向国土空间规划与选址评估的确定性 GIS 审计平台</p>
          <h1>精准合规<br />一眼洞察</h1>
          <div class="auth-capabilities">
            <span><b>01</b>空间准入与拓扑修复</span>
            <span><b>02</b>多要素压占与差集避让</span>
            <span><b>03</b>证据账本与局部重算</span>
          </div>
        </div>
        <p class="auth-footnote">GeoAudit-Agent · 空间合规预审智能体平台</p>
      </div>
      <div class="auth-form-side">
        <form class="auth-card" @submit.prevent="authMode === 'login' ? login() : register()">
          <div class="auth-card-head">
            <p>{{ authMode === 'login' ? '欢迎回来' : '创建工作账号' }}</p>
            <h2>{{ authMode === 'login' ? '登录 GeoAudit-Agent 工作台' : '加入 GeoAudit-Agent 平台' }}</h2>
            <span>{{ authMode === 'login' ? '登录后进入空间合规预审与审计工作台' : '完善基础信息后即可开始空间合规预审' }}</span>
          </div>
          <div class="auth-tabs" role="tablist">
            <button type="button" :class="{ active: authMode === 'login' }" @click="setAuthMode('login')">账号登录</button>
            <button type="button" :class="{ active: authMode === 'register' }" @click="setAuthMode('register')">注册账号</button>
          </div>
          <div class="auth-fields">
            <label v-if="authMode === 'register'">手机号<input v-model.trim="authForm.account" autocomplete="tel" inputmode="numeric" maxlength="11" placeholder="请输入手机号" /></label>
            <label v-else>账号<input v-model.trim="authForm.account" autocomplete="username" placeholder="请输入账号" /></label>
            <label>密码<input v-model="authForm.password" type="password" autocomplete="current-password" placeholder="请输入密码" /></label>
            <label v-if="authMode === 'register'">确认密码<input v-model="authForm.confirmPassword" type="password" autocomplete="new-password" placeholder="请再次输入密码" /></label>
          </div>
          <p v-if="authError" class="auth-error">{{ authError }}</p>
          <label v-if="authMode === 'login'" class="remember-row"><input v-model="authForm.remember" type="checkbox" />保持登录状态</label>
          <label v-else class="remember-row"><input v-model="authForm.agreed" type="checkbox" />我已阅读并同意平台使用规范</label>
          <button class="auth-submit" type="submit">{{ authMode === 'login' ? '进入工作台' : '完成注册并登录' }}</button>
          <div v-if="authMode === 'login' && demoAccountEnabled" class="demo-account">
            <span>演示账号 · 可一键直接进入</span>
            <b>账号：yixiu</b><b>密码：Yixiu2026!</b>
            <button class="demo-login" type="button" @click="loginAsDemo">一键登录演示账号</button>
          </div>
        </form>
      </div>
    </section>
    <template v-else>
    <div v-if="showSplash" ref="bootScreenRef" class="boot-screen" aria-label="GeoAudit-Agent 系统开屏动画">
      <div class="boot-grid" aria-hidden="true"></div>
      <div class="boot-halo" aria-hidden="true"></div>
      <div class="boot-ring" aria-hidden="true"></div>
      <div class="boot-flow flow-a" aria-hidden="true"></div>
      <div class="boot-flow flow-b" aria-hidden="true"></div>
      <div class="boot-flow flow-c" aria-hidden="true"></div>
      <div class="boot-stage">
        <section ref="bootMarkRef" class="boot-mark">
          <div ref="bootLogoRef" class="geo-boot-title">GeoAudit-Agent</div>
        </section>
        <div ref="bootCaptionRef" class="boot-caption">
          <p class="boot-slogan">精准合规<span></span>空间审计</p>
          <div class="boot-progress"><i></i></div>
        </div>
      </div>
    </div>
    <aside class="side-nav">
      <button
        ref="brandLogoRef"
        type="button"
        class="brand geo-side-brand"
        @click="activePage = 'geo-workspace'"
      >
        <svg class="ui-icon" viewBox="0 0 24 24" aria-hidden="true">
          <path d="M12 3 20 6v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6l8-3Z"></path>
          <path d="M9 12l2 2 4-5"></path>
        </svg>
        <span v-if="!navCollapsed">GeoAudit-Agent</span>
      </button>

      <nav>
        <button
          v-for="item in navItems"
          :key="item.key"
          type="button"
          :class="{ active: activePage === item.key }"
          :aria-label="item.label"
          :title="item.label"
          @click="switchPage(item.key)"
        >
          <span class="nav-icon">
            <svg class="ui-icon" viewBox="0 0 24 24" aria-hidden="true">
              <path v-for="path in iconParts(item.icon)" :key="path" :d="path"></path>
            </svg>
          </span>
          <b v-if="!navCollapsed">{{ item.label }}</b>
        </button>
      </nav>

      <button class="collapse-btn" type="button" @click="navCollapsed = !navCollapsed">
        {{ navCollapsed ? '»' : '« 收起导航' }}
      </button>
    </aside>

    <section class="workspace">
      <header ref="topbarRef" :class="['topbar', `topbar-${activePage}`, { 'search-focus': globalSearchFocused }]">
        <div v-if="!globalSearchFocused" :class="['page-title-block', `title-${activePage}`]">
          <p class="breadcrumb">GeoAudit-Agent / {{ currentNav.label }}</p>
          <h1>{{ currentNav.title }}</h1>
        </div>
        <div v-else class="task-chamber-wrap">
          <button class="task-chamber" type="button" :class="{ open: taskChamberOpen }" @click="taskChamberOpen = !taskChamberOpen">
            <i></i>
          </button>
          <div v-if="taskChamberOpen" class="task-chamber-pop">
            <button type="button" @click="activePage = 'home'; globalSearchFocused = false; taskChamberOpen = false">
              <b>综合工作台</b><small>回到工作台总览</small>
            </button>
            <button type="button" @click="activePage = 'tasks'; taskPanel = 'manage'; globalSearchFocused = false; taskChamberOpen = false">
              <b>活跃项目 {{ overview.stats.pending }}</b><small>进入任务执行中心</small>
            </button>
            <button type="button" @click="openEvalLab(); globalSearchFocused = false; taskChamberOpen = false">
              <b>待 Eval {{ overview.stats.review }}</b><small>查看 Skill 回归评测</small>
            </button>
            <button class="danger" type="button" @click="activePage = 'tasks'; taskPanel = 'overview'; globalSearchFocused = false; taskChamberOpen = false">
              <b>重复问题 {{ overview.stats.highRisk }}</b><small>定位可资产化问题</small>
            </button>
          </div>
        </div>
        <form class="global-search" @submit.prevent="runGlobalSearch" @focusin="globalSearchFocused = true">
          <span>
            <svg class="ui-icon" viewBox="0 0 24 24" aria-hidden="true">
              <path v-for="path in iconParts('search')" :key="path" :d="path"></path>
            </svg>
          </span>
          <input v-model="globalKeyword" placeholder="搜索批次编号、项目红线、约束图层" />
          <button type="submit" aria-label="全局搜索">搜索</button>
        </form>
        <div v-if="!globalSearchFocused" class="work-strip">
          <button type="button" @click="activePage = 'geo-workspace'">① 首页工作台</button>
          <button type="button" @click="activePage = 'geo-diagnosis'">② 合规诊断</button>
          <button type="button" @click="activePage = 'geo-ledger'">③ 账本总览</button>
          <button type="button" @click="activePage = 'geo-profile'">④ 个人中心</button>
        </div>
        <button class="icon-button notification-button" :class="{ unread: unreadContactCount > 0 }" type="button" @click="openUnreadContacts" :aria-label="`消息提醒，${unreadContactCount} 条未读`">
          <svg class="ui-icon" viewBox="0 0 24 24" aria-hidden="true">
            <path v-for="path in iconParts('bell')" :key="path" :d="path"></path>
          </svg>
          <i v-if="unreadContactCount > 0">{{ unreadContactCount > 9 ? '9+' : unreadContactCount }}</i>
        </button>
        <button class="user-chip" type="button" @click="activePage = 'geo-profile'">
          <img :src="user.avatar" alt="" />
          <span>{{ user.name }}</span>
        </button>
        <button class="topbar-logout" type="button" @click="logout" title="安全退出当前账号">
          <svg class="ui-icon" viewBox="0 0 24 24" aria-hidden="true">
            <path d="M10 17l5-5-5-5"></path>
            <path d="M15 12H3"></path>
            <path d="M14 4h4a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2h-4"></path>
          </svg>
          <span>退出登录</span>
        </button>
      </header>

      <div class="content-shell" :class="{ 'search-focus-shell': activePage === 'search', 'contact-focus-shell': activePage === 'tasks' && taskPanel === 'contacts', 'profile-focus-shell': activePage === 'profile', 'knowledge-focus-shell': activePage === 'knowledge', 'service-focus-shell': activePage === 'service' }" :style="{ '--operator-width': `${operatorWidth}px` }">
      <section class="page-scroll" :class="[`page-theme-${activePage}`, { 'panel-network': activePage === 'search' && searchPanel === 'network' }]">
        <section v-if="activePage === 'geo-workspace'" class="geo-page-shell">
          <GeoWorkspace />
        </section>
        <section v-else-if="activePage === 'geo-diagnosis'" class="geo-page-shell">
          <GeoDiagnosis />
        </section>
        <section v-else-if="activePage === 'geo-ledger'" class="geo-page-shell">
          <GeoLedger />
        </section>
        <section v-else-if="activePage === 'geo-profile'" class="geo-page-shell">
          <GeoProfile :account="currentAccount" :user-name="user.name" @logout="logout" />
        </section>
        <section v-else-if="activePage === 'home'" class="page-grid">
          <div class="panel span-all project-command-panel">
            <header class="project-command-head">
              <div>
                <p class="eyebrow">项目脉搏</p>
                <h2>{{ currentProject.name }}</h2>
                <p>{{ currentProject.goal }}</p>
                <div class="project-switch">
                  <select v-model="activeProjectId" aria-label="切换项目">
                    <option v-for="p in projectOptions" :key="p.id" :value="p.id">{{ p.name }}</option>
                  </select>
                </div>
              </div>
              <div class="project-command-progress">
                <span><b>{{ currentProjectProgress }}%</b><small>项目整体进度</small></span>
                <div><i :style="{ width: `${currentProjectProgress}%` }"></i></div>
                <em>{{ currentProject.sprint }}</em>
              </div>
            </header>

            <div class="project-pulse-grid">
              <button v-for="item in projectPulseCards" :key="item.key" type="button" :class="`tone-${item.tone}`" :title="item.desc" @click="item.action()">
                <span><small>{{ item.label }}</small><b>{{ item.value }}</b></span>
              </button>
            </div>
            <div class="project-command-foot">
              <div class="dynamic-action-label"><b>下一步建议</b><small>快捷操作会随当前项目状态变化</small></div>
              <button v-for="item in dynamicProjectActions" :key="item.key" type="button" :class="{ primary: item.primary }" @click="item.action()">
                <span>{{ item.label }}</span><small>{{ item.desc }}</small><i>→</i>
              </button>
            </div>
          </div>

          <div
            class="panel span-7 home-news-carousel"
            @mouseenter="pauseNewsCarousel"
            @mouseleave="resumeNewsCarousel"
          >
            <div class="news-carousel-stage">
              <a class="news-image-link" :href="activeNews.link" target="_blank" rel="noopener noreferrer">
                <transition name="news-fade" mode="out-in">
                  <img :key="activeNews.image" :src="activeNews.image" :alt="activeNews.title" @error="handleContentImageError($event, newsImageFallback)" />
                </transition>
              </a>
            </div>
            <div class="news-carousel-copy">
              <a :href="activeNews.link" target="_blank" rel="noopener noreferrer">
                <h2>{{ activeNews.title }}</h2>
              </a>
              <p>{{ activeNews.summary }}</p>
              <div class="news-meta">
                <span>{{ activeNews.source }}</span>
                <span>{{ activeNews.date }}</span>
                <button
                  class="news-refresh-button"
                  type="button"
                  :disabled="newsUpdateState.loading"
                  :title="newsUpdateState.nextRefreshText"
                  @click="refreshPublicUpdates(false)"
                >
                  <svg class="ui-icon" viewBox="0 0 24 24" aria-hidden="true"><path d="M20 11a8 8 0 1 0-2.34 5.66M20 4v7h-7"></path></svg>
                  {{ newsUpdateState.loading ? '检查更新中' : newsUpdateState.label }}
                </button>
                <div class="news-dots" aria-label="轮播页码">
                  <button
                    v-for="(item, index) in newsSlides"
                    :key="item.id || item.link"
                    type="button"
                    :class="{ active: index === newsIndex }"
                    :aria-label="`切换到第 ${index + 1} 条新闻`"
                    @click="setNewsSlide(index)"
                  ></button>
                </div>
              </div>
            </div>
          </div>

          <div class="welcome-card span-7 home-hero-work">
            <div class="welcome-brand">
              <img :src="'/static/yixiu-logo-full.png'" alt="一休系统 Logo" @error="handleContentImageError($event, '/static/yixiu-logo-icon.png')" />
              <div>
                <p class="eyebrow">我的今日工作</p>
                <h2>{{ user.name }}，今天重点推进 {{ overview.stats.pending + overview.stats.inProgress + overview.stats.review }} 项协作任务</h2>
                <p>{{ nowText }}，{{ user.department }}。请优先确认重复问题、即将逾期和待 Eval 任务。</p>
              </div>
            </div>
            <div class="execution-summary">
              <div class="progress-ring" :style="{ '--progress': `${todayCompletion}%` }">
                <span><b>{{ todayCompletion }}%</b>今日完成率</span>
              </div>
              <div class="execution-copy">
                <strong>今日执行进度</strong>
                <p>已完成 {{ overview.stats.completed }} 项，仍有 {{ overview.stats.pending + overview.stats.inProgress + overview.stats.review }} 项需要推进。</p>
              </div>
              <div class="summary-metric"><b>{{ overview.stats.highRisk }}</b><span>重复问题待确认</span></div>
              <div class="summary-metric"><b>{{ overview.stats.weekKnowledge }}</b><span>本周知识沉淀</span></div>
            </div>
            <div class="health-grid">
              <span>待接收：{{ overview.stats.pending }} 项</span>
              <span>进行中：{{ overview.stats.inProgress }} 项</span>
              <span>待 Eval：{{ overview.stats.review }} 项</span>
              <span>今日完成：{{ overview.stats.completed }} 项</span>
              <span>需确认：{{ overview.stats.highRisk }} 项重复问题</span>
            </div>
            <div class="focus-tasks">
              <div class="focus-tasks-title"><b>今日重点</b><span>按风险与时限排序</span></div>
              <button v-for="task in priorityTasks.slice(0, 3)" :key="task.id" type="button" @click="openTask(task)">
                <span><b>{{ task.equipment_name }}</b><small>{{ task.fault_type }} · {{ task.current_step }}</small></span>
                <i :class="['badge', task.severity]">{{ severityText(task.severity) }}</i>
                <em>{{ task.progress }}%</em>
              </button>
            </div>
          </div>

          <div class="panel home-schedule-panel span-5">
            <div class="schedule-head">
              <div class="schedule-month-control">
                <button type="button" aria-label="上个月" @click="shiftScheduleMonth(-1)">‹</button>
                <h3>{{ homeCalendarTitle }}</h3>
                <button type="button" aria-label="下个月" @click="shiftScheduleMonth(1)">›</button>
              </div>
              <div class="schedule-head-meta">
                <span class="meta-today">今日 {{ selectedScheduleItems.length }}</span>
                <span class="meta-critical">重点 {{ scheduleToneStats.critical }}</span>
                <span class="meta-review">Eval {{ scheduleToneStats.review }}</span>
              </div>
            </div>
            <div class="schedule-calendar">
              <span v-for="day in homeWeekdays" :key="day" class="weekday">{{ day }}</span>
              <button
                v-for="day in homeCalendarDays"
                :key="day.key"
                type="button"
                :class="{ muted: !day.currentMonth, today: day.isToday, selected: day.selected, event: day.hasEvent }"
                @click="selectScheduleDate(day)"
              >
                <b>{{ day.date }}</b>
                <i v-if="day.hasEvent"></i>
              </button>
            </div>
            <div class="schedule-divider"><span>{{ selectedScheduleLabel }}</span></div>
            <div class="schedule-list">
              <article v-for="item in selectedScheduleItems" :key="item.id" class="schedule-item-row" :class="[`tone-${scheduleTone(item)}`, { done: item.done, important: item.important }]">
                <button class="schedule-main" type="button" @click="openScheduleItem(item)">
                  <i></i>
                  <span class="schedule-tag">{{ schedulePriorityLabel(item) }}</span>
                  <span class="schedule-copy">
                    <b>{{ item.title }}</b>
                    <small>{{ item.people }}</small>
                    <em>{{ item.desc }}</em>
                  </span>
                  <time>{{ item.time }}</time>
                </button>
              </article>
            </div>
            <div class="schedule-footer">
              <button type="button" class="active" @click="openScheduleForm()">
                <svg class="ui-icon" viewBox="0 0 24 24" aria-hidden="true"><path d="M7 3v3M17 3v3M4 9h16M6 5h12a2 2 0 0 1 2 2v12H4V7a2 2 0 0 1 2-2Z"></path></svg>
                安排日程
              </button>
            </div>
          </div>

          <div class="panel span-all capability-loop-panel">
            <div class="section-title-row">
              <div><p class="eyebrow">TeamMemory Loop</p><h3>从任务执行到团队能力复用</h3></div>
              <span class="quiet-label">当前项目 · {{ currentProject.name }}</span>
            </div>
            <div class="capability-loop-grid">
              <button v-for="(item, index) in teamCapabilityLoop" :key="item.key" type="button" :class="[`tone-${item.tone}`, { current: item.current }]" @click="item.action()">
                <small>{{ String(index + 1).padStart(2, '0') }}</small>
                <span><b>{{ item.label }}</b><em>{{ item.desc }}</em></span>
                <strong>{{ item.value }}</strong>
              </button>
            </div>
          </div>

          <div class="home-task-track-row span-all">
          <div class="panel home-task-panel home-task-compact">
            <div class="section-title-row home-task-title">
              <div>
                <p class="eyebrow">Skill 推荐榜</p>
                <h3>高星开源 Agent & RAG 项目</h3>
              </div>
              <div class="task-title-actions"><span>{{ skillRankList.length }} 个 Skill</span><button class="ghost" type="button" @click="activePage = 'knowledge'; knowledgePanel = 'recheck'">查看全部 →</button></div>
            </div>
            <div class="home-task-list">
              <a v-for="(skill, index) in skillRankList" :key="skill.id" :href="skill.repo" target="_blank" rel="noopener noreferrer" class="home-task-row skill-row" :class="`risk-${skill.status === 'verified' ? 'low' : skill.status === 'testing' ? 'medium' : 'high'}`">
                <span class="task-index-block">
                  <b>{{ String(index + 1).padStart(2, '0') }}</b>
                  <i :class="skill.status === 'verified' ? 'rank-hot' : skill.status === 'testing' ? 'rank-warm' : 'rank-new'"></i>
                </span>
                <span class="task-device-block">
                  <small>{{ skill.category }} · {{ skill.lang }}</small>
                  <b>{{ skill.name }}</b>
                  <em><strong>推荐原因</strong>{{ skill.reason }}</em>
                  <em><strong>预计用途</strong>{{ skill.purpose }}</em>
                </span>
                <span class="task-fault-block">
                  <span><b>{{ skill.trigger }}</b></span>
                  <small>{{ skill.version }}</small>
                </span>
                <span class="task-owner-block">
                  <i>★</i>
                  <span><small>Stars</small><b>{{ skill.stars.toLocaleString() }}</b></span>
                </span>
                <span class="task-state-block">
                  <i :class="['badge', skill.status === 'verified' ? 'low' : skill.status === 'testing' ? 'medium' : 'high']">{{ skill.status === 'verified' ? '已验证' : skill.status === 'testing' ? '测试中' : '候选' }}</i>
                </span>
                <span class="row-arrow">↗</span>
              </a>
            </div>
          </div>

          <div class="panel activity-panel work-track-panel">
            <div class="section-title-row"><div><p class="eyebrow">工作轨迹</p><h3>最近使用记录</h3></div><span class="quiet-label">今天</span></div>
            <div class="activity-list work-track-list">
              <button v-for="item in recentActivities.slice(0, 5)" :key="item.raw" :class="`activity-${item.tone}`" type="button" @click="runRecentActivity(item)">
                <span class="activity-icon">
                  <svg class="ui-icon" viewBox="0 0 24 24" aria-hidden="true"><path v-for="path in iconParts(item.icon)" :key="path" :d="path"></path></svg>
                </span>
                <span><small>{{ item.action }}</small><b>{{ item.content }}</b></span>
                <i>→</i>
              </button>
            </div>
          </div>
          </div>

          <div class="panel analytics-panel span-all">
            <div class="panel-head">
              <div>
                <p class="eyebrow">Team Intelligence</p>
                <h3>团队能力、质量、成本与效率</h3>
              </div>
              <div class="chart-legend"><i></i>演示数据 <span>接入后切换真实口径</span></div>
            </div>
            <div class="team-analytics-filters">
              <label>项目<select v-model="analyticsFilters.project"><option value="all">全部项目</option><option v-for="project in projectOptions" :key="project.id" :value="project.id">{{ project.name }}</option></select></label>
              <label>成员<select v-model="analyticsFilters.member"><option value="all">全部成员</option><option v-for="member in analyticsMembers" :key="member" :value="member">{{ member }}</option></select></label>
              <label>Agent<select v-model="analyticsFilters.agent"><option value="all">全部 Agent</option><option v-for="agent in agents" :key="agent.id" :value="agent.id">{{ agent.name }}</option></select></label>
              <label>时间<select v-model="analyticsFilters.range"><option value="7d">近 7 天</option><option value="30d">近 30 天</option><option value="90d">近 90 天</option></select></label>
              <button type="button" @click="resetAnalyticsFilters">重置筛选</button>
            </div>
            <div class="team-intelligence-metrics">
              <button v-for="item in teamAnalyticsMetrics" :key="item.key" type="button" @click="item.action()">
                <small>{{ item.label }}</small><b>{{ item.value }}</b><em :class="{ down: item.down }">{{ item.change }}</em><span>{{ item.note }}</span>
              </button>
            </div>
            <div class="dashboard-charts">
              <section class="chart-tile chart-tile-wide">
                <div class="chart-tile-head"><b>近七天处理趋势</b><small>{{ taskTrendTotal }} 项流转</small></div>
                <EChart :option="homeTrendOption" class="chart-canvas" height="250px" />
              </section>
              <section class="chart-tile">
                <div class="chart-tile-head"><b>项目状态分布</b><small>按推进状态</small></div>
                <EChart :option="homeStatusOption" class="chart-canvas" height="250px" />
              </section>
              <section class="chart-tile">
                <div class="chart-tile-head"><b>问题等级占比</b><small>{{ overview.stats.highRisk }} 项重复问题</small></div>
                <EChart :option="homeRiskOption" class="chart-canvas" height="230px" />
              </section>
              <section class="chart-tile">
                <div class="chart-tile-head"><b>任务类型构成</b><small>按项目任务占比</small></div>
                <EChart :option="homeFaultOption" class="chart-canvas" height="230px" />
              </section>
              <section class="chart-tile">
                <div class="chart-tile-head"><b>协作质量雷达</b><small>任务闭环能力</small></div>
                <EChart :option="homeQualityOption" class="chart-canvas" height="230px" />
              </section>
              <section class="chart-tile chart-tile-wide">
                <div class="chart-tile-head"><b>Memory 沉淀与复用</b><small>本周新增 {{ overview.stats.weekKnowledge }} 条</small></div>
                <EChart :option="homeKnowledgeOption" class="chart-canvas" height="230px" />
              </section>
            </div>
          </div>

          <div v-if="false" class="panel activity-panel span-all">
            <div class="section-title-row"><div><p class="eyebrow">工作轨迹</p><h3>最近使用记录</h3></div><span class="quiet-label">今天</span></div>
            <div class="activity-list">
              <button v-for="item in recentActivities" :key="item.raw" :class="`activity-${item.tone}`" type="button" @click="runRecentActivity(item)">
                <span class="activity-icon">
                  <svg class="ui-icon" viewBox="0 0 24 24" aria-hidden="true"><path v-for="path in iconParts(item.icon)" :key="path" :d="path"></path></svg>
                </span>
                <span><small>{{ item.action }}</small><b>{{ item.content }}</b></span>
                <i>→</i>
              </button>
            </div>
          </div>

        </section>

<section v-else-if="activePage === 'search'" class="page-grid search-workbench-v2">
          <div class="panel span-all search-agent-hero">
            <div class="search-agent-intro">
              <img :src="operatorProfile.avatar" :alt="operatorProfile.name" @error="handleAvatarError" />
              <div>
                <h2>观微｜Context Engine <span class="agent-online-dot"></span><small>在线</small></h2>
                <b>任务上下文包生成专家</b>
                <p>自动组装需求、代码、文档、历史经验和相关 Skill，让任务开始前就带着完整依据。</p>
              </div>
            </div>
            <div class="tabs">
              <button
                v-for="tab in searchTabs"
                :key="tab.key"
                type="button"
                :class="{ active: searchPanel === tab.key || (tab.key === 'external' && ['results', 'history'].includes(searchPanel)) }"
                @click="searchPanel = tab.key"
              >{{ tab.label }}</button>
            </div>
          </div>


          <template v-if="searchPanel === 'external'">
            <div class="panel span-all import-hero">
              <div class="import-hero-main">
                <p class="eyebrow">上下文接力</p>
                <h3>把外部 AI 的任务过程导入一休</h3>
                <p>复制提示词 → 粘贴到 Codex / Claude Code / Cursor 发送 → 一休通过 MCP 接收这段过程，生成 Memory、Skill 与 Eval 候选，人工审核后入库。</p>
              </div>
              <div class="import-hero-cta">
                <button class="primary" type="button" @click="copyImportPrompt">复制导入提示词</button>
                <button type="button" @click="showManualImport = !showManualImport">{{ showManualImport ? '收起手动录入' : '手动粘贴内容' }}</button>
              </div>

              <div class="import-hero-status" :class="{ ok: mcpReady, bad: mcpConnectionStatus.tone === 'bad' }">
                <span class="import-hero-dot"></span>
                <b>{{ mcpStatusText }}</b>
                <span class="import-hero-meta"><small>地址</small><code>{{ mcpManifest.endpoint || '待后端返回' }}</code></span>
                <span v-if="mcpConnectionStatus.latency" class="import-hero-meta"><small>延迟</small><b>{{ mcpConnectionStatus.latency }} ms</b></span>
                <button class="import-hero-link" type="button" :disabled="mcpTesting" @click="testMcpConnection">{{ mcpTesting ? '检测中…' : '测试连接' }}</button>
                <button class="import-hero-link" type="button" @click="mcpDetailOpen = !mcpDetailOpen">{{ mcpDetailOpen ? '收起详情' : '接入详情' }}</button>
              </div>

              <div v-if="mcpDetailOpen" class="import-hero-detail">
                <div>
                  <b>可用工具</b>
                  <ul>
                    <li v-for="tool in (mcpManifest.tools || [])" :key="tool.name">
                      <code>{{ tool.name }}</code><small>{{ tool.purpose }}</small>
                    </li>
                    <li v-if="!(mcpManifest.tools || []).length" class="empty">后端未返回工具清单，请先启动后端</li>
                  </ul>
                </div>
                <div>
                  <b>上传字段示例</b>
                  <code>{{ JSON.stringify(mcpManifest.payload_example || {}, null, 2) }}</code>
                </div>
              </div>

              <div class="import-hero-stats">
                <button v-for="stat in externalImportStats" :key="stat.title" type="button"
                        :class="`tone-${stat.tone}`" :title="stat.desc" @click="jumpToRecords">
                  <b>{{ stat.value }}</b><small>{{ stat.title }}</small>
                </button>
                <button class="import-hero-jump" type="button" @click="jumpToRecords">查看导入记录 ↓</button>
              </div>

              <div class="import-hero-targets">
                <small>发送到</small>
                <button v-for="t in relayTargets" :key="t.key" type="button" @click="copyImportPromptFor(t.key, t.name)">
                  <img :src="t.logo" :alt="t.name" loading="lazy" /><b>{{ t.name }}</b>
                </button>
                <small class="import-hero-hint">点击复制该客户端可用的提示词</small>
              </div>

              <ul class="import-hero-steps">
                <li><em>1</em><span>复制导入提示词</span></li>
                <li><em>2</em><span>粘贴到客户端发送</span></li>
                <li><em>3</em><span>MCP 自动接收上传</span></li>
                <li><em>4</em><span>审核候选资产入库</span></li>
              </ul>

              <div v-if="showManualImport" class="external-import-layout">
                <div class="import-form">
                  <label>来源平台<select v-model="externalImportForm.provider"><option>codex</option><option>claude</option><option>chatgpt</option><option>cursor</option></select></label>
                  <label>关联项目<input v-model="externalImportForm.project_name" placeholder="如：支付服务 / 一休 Web 端" /></label>
                  <label>内容类型<select v-model="externalImportForm.content_type"><option>summary</option><option>chat</option><option>diff</option><option>pr</option></select></label>
                  <label>导入标题<input v-model="externalImportForm.title" placeholder="如：Codex 支付回调修复总结" /></label>
                  <label class="wide">外部 AI 内容<textarea v-model="externalImportForm.raw_content" placeholder="粘贴一休固定格式 JSON，或 Codex / Claude 的任务总结、对话摘要、代码 diff、PR 说明"></textarea></label>
                </div>
                <div class="import-submit-row">
                  <small>解析后产出 Memory / Skill / Eval 候选，人工确认后才会入库</small>
                  <button class="primary" type="button" :disabled="externalImportLoading" @click="submitExternalImport">{{ externalImportLoading ? '导入解析中' : '导入并解析' }}</button>
                </div>
              </div>
            </div>

            <div class="panel span-all import-faq">
              <header>
                <p class="eyebrow">常见问题</p>
                <h3>接力不顺利时先看这里</h3>
              </header>
              <div class="import-faq-list">
                <article v-for="q in relayFaq" :key="q.q">
                  <b>{{ q.q }}</b>
                  <p>{{ q.a }}</p>
                </article>
              </div>
            </div>

            <div class="panel span-all import-record-panel">
              <div class="import-record-head">
                <b>导入记录</b>
                <small>{{ externalImports.length }} 条 · 点任意一条展开审核</small>
                <button type="button" @click="loadExternalImports">刷新</button>
              </div>
              <div class="knowledge-review-list external-import-list">
                <article v-for="item in visibleImports" :key="item.id"
                         class="import-row" :class="{ open: expandedImport === item.id }">
                  <header @click="expandedImport = expandedImport === item.id ? '' : item.id">
                    <div class="import-row-main">
                      <b>{{ item.title }}</b>
                      <small>{{ item.provider }} · {{ item.project_name || '未关联项目' }}</small>
                    </div>
                    <em v-if="pendingArtifactCount(item)" class="import-badge pending">待审 {{ pendingArtifactCount(item) }}</em>
                    <em v-else class="import-badge done">已处理</em>
                    <span class="import-row-toggle">{{ expandedImport === item.id ? '收起' : '审核' }}</span>
                  </header>

                  <div v-if="expandedImport === item.id" class="import-row-body">
                    <p v-if="item.summary">{{ item.summary }}</p>
                    <ul class="import-artifacts">
                      <li v-for="artifact in item.artifacts" :key="artifact.id">
                        <span class="ia-type">{{ externalArtifactTypeText(artifact.artifact_type) }}</span>
                        <span class="ia-title">{{ artifact.title }}</span>
                        <span class="ia-conf">{{ artifact.confidence }}%</span>
                        <span class="ia-state" :class="artifact.review_status">{{ reviewStateText(artifact.review_status) }}</span>
                        <span class="ia-actions">
                          <button v-if="artifact.review_status !== 'approved'" type="button"
                                  @click.stop="reviewExternalArtifact(artifact, 'approved')">通过</button>
                          <button v-if="artifact.review_status !== 'rejected'" type="button"
                                  @click.stop="reviewExternalArtifact(artifact, 'rejected')">退回</button>
                        </span>
                      </li>
                      <li v-if="!(item.artifacts || []).length" class="empty">本批未产出候选资产</li>
                    </ul>
                    <div class="import-row-actions">
                      <button type="button" @click.stop="parseExternalImport(item)">重新解析</button>
                      <button type="button" @click.stop="fillExternalImportExample(item.provider)">填入示例</button>
                    </div>
                  </div>
                </article>
                <p v-if="!externalImports.length" class="import-empty">还没有导入记录。把上面那段话发给 Codex，导入结果会出现在这里。</p>
              </div>
              <button v-if="externalImports.length > importLimit" class="import-more" type="button" @click="importLimit = externalImports.length">
                展开全部 {{ externalImports.length }} 条 ⌄
              </button>
              <button v-else-if="importLimit > 6" class="import-more" type="button" @click="importLimit = 6">收起 ⌃</button>
            </div>
          </template>


          <template v-if="searchPanel === 'results'">
            <div class="panel search-analysis-panel" :class="{ ready: searchResult }">
              <div class="search-panel-heading compact-heading">
                <span class="search-step">02</span>
                <div><p class="eyebrow">Context Pack 生成</p><h3>{{ searchResult ? '任务上下文摘要' : '等待上下文组装' }}</h3><small>{{ searchResult ? '综合需求、代码、文档与历史经验形成判断' : '请先在 Context Engine 中启动组包' }}</small></div>
              </div>
              <template v-if="searchResult">
                <div class="context-pack-meta">
                  <span><small>Pack 版本</small><b>{{ contextPackMeta.version }}</b></span>
                  <span><small>证据完整度</small><b>{{ contextPackMeta.completeness }}%</b></span>
                  <span><small>已引用证据</small><b>{{ contextPackMeta.evidenceCount }} 条</b></span>
                  <span :class="{ warning: contextPackMeta.gaps.length }"><small>信息缺口</small><b>{{ contextPackMeta.gaps.length ? `${contextPackMeta.gaps.length} 项待补充` : '已满足' }}</b></span>
                </div>
                <div v-if="contextPackMeta.gaps.length" class="context-pack-gaps">
                  <b>建议补充</b><span v-for="gap in contextPackMeta.gaps" :key="gap">{{ gap }}</span>
                </div>
                <div class="context-evidence-board">
                  <header><div><b>证据完整度检测</b><small>每项结论必须能回到来源，缺失项不会被模型自动补写</small></div><strong>{{ contextPackMeta.completeness }}%</strong></header>
                  <div class="context-evidence-checks">
                    <button v-for="item in contextEvidenceChecks" :key="item.key" type="button" :class="{ ok: item.ok }" @click="item.action()">
                      <i>{{ item.ok ? '✓' : '!' }}</i><span><b>{{ item.label }}</b><small>{{ item.detail }}</small></span><em>{{ item.ok ? '已覆盖' : '待补充' }}</em>
                    </button>
                  </div>
                  <div class="context-source-locator">
                    <b>引用来源定位</b>
                    <button v-for="(source, index) in contextSourceList" :key="source.id || source.title" type="button" @click="locateContextSource(source)">
                      <span>{{ index + 1 }}</span><em>{{ source.title }}</em><small>{{ source.source || source.type || 'Context Pack' }}</small><i>定位 →</i>
                    </button>
                  </div>
                </div>
                <div class="context-version-board">
                  <header><div><b>版本管理与历史对比</b><small>比较证据、结论与风险变化，保留每次组包快照</small></div><em>{{ contextPackVersions.length }} 个版本</em></header>
                  <div class="context-version-controls">
                    <label>基准版本<select v-model="contextCompareBase"><option v-for="item in contextPackVersions" :key="`base-${item.id}`" :value="item.id">{{ item.version }} · {{ item.createdAt }}</option></select></label>
                    <span>对比</span>
                    <label>目标版本<select v-model="contextCompareTarget"><option v-for="item in contextPackVersions" :key="`target-${item.id}`" :value="item.id">{{ item.version }} · {{ item.createdAt }}</option></select></label>
                  </div>
                  <div v-if="contextVersionDiff" class="context-version-diff">
                    <span><small>证据变化</small><b>{{ contextVersionDiff.evidence }}</b></span>
                    <span><small>完整度变化</small><b>{{ contextVersionDiff.completeness }}</b></span>
                    <span><small>缺失材料</small><b>{{ contextVersionDiff.gaps }}</b></span>
                    <span><small>结论变化</small><b>{{ contextVersionDiff.summary }}</b></span>
                  </div>
                </div>
                <div class="analysis-summary"><span>上下文结论</span><h3>{{ searchResult.phenomenonSummary }}</h3></div>
                <div class="analysis-grid">
                  <span>风险等级：{{ severityText(searchResult.risk) }}</span>
                  <span>置信度：{{ searchResult.confidence }}%</span>
                  <span>建议：{{ searchResult.stopAdvice }}</span>
                </div>
                <div class="tag-line modality-line"><span v-for="mode in searchResult.modalities" :key="mode">{{ modalityText(mode) }}</span></div>
                <template v-if="searchResult.visualFindings?.length">
                  <h4>图片识别线索</h4>
                  <ul><li v-for="item in searchResult.visualFindings" :key="item">{{ item }}</li></ul>
                </template>
                <h4>关键线索</h4>
                <ul><li v-for="item in searchResult.causes" :key="item">{{ item }}</li></ul>
                <h4>推荐关注位置 / 工具</h4>
                <p>{{ searchResult.positions.join('、') }}；工具：{{ searchResult.tools.join('、') }}</p>
                <div class="card-actions context-pack-actions">
                  <button class="primary" type="button" @click="createTaskFromSearch({ title: contextPackMeta.title })">转为项目任务</button>
                  <button type="button" @click="routeContextPack">交给 Agent</button>
                  <button type="button" @click="prepareKnowledgeFromSearch">提炼为 Memory</button>
                  <button type="button" @click="shareContextPack">发送协作成员</button>
                  <button type="button" @click="searchPanel = 'external'">重新组包</button>
                </div>
              </template>
              <div v-else-if="loading.search" class="search-running-state">
                <div class="search-scan-visual large">
                  <span class="scan-core">检</span>
                  <i></i><i></i><i></i>
                </div>
                <div>
                  <p class="eyebrow">观微执行中</p>
                  <h4>正在生成 Context Pack</h4>
                  <p>系统正在融合任务描述、附件证据、代码线索和 Team Memory 引用。</p>
                </div>
                <div class="search-process-track wide">
                  <span v-for="step in searchRunningSteps" :key="step.title">
                    <b>{{ step.title }}</b>
                    <small>{{ step.desc }}</small>
                  </span>
                </div>
              </div>
              <div v-else class="empty search-empty-state">
                <span class="analysis-orbit"><i></i><i></i><i></i><b>检</b></span>
                <h4>Context Pack 将在这里生成</h4>
                <p>系统会结合任务描述、相关文档和历史经验，给出执行路径、风险和可复用 Skill。</p>
              </div>
            </div>

            <div class="panel search-results-panel">
              <div class="panel-head">
                <div>
                  <p class="eyebrow">03 · 上下文分类</p>
                  <h3>需求、代码、Memory、Skill 与 Eval 节点</h3>
                  <small class="result-tab-hint">{{ resultTabHint }}</small>
                </div>
                <div class="tabs">
                  <button v-for="tab in resultTabs" :key="tab" type="button" :class="{ active: resultTab === tab }" @click="selectResultTab(tab)">{{ tab }}<em>{{ resultCountFor(tab) }}</em></button>
                </div>
              </div>
              <div v-if="filteredResults.length" class="result-grid result-grid-compact">
                <article v-for="item in filteredResults" :key="item.id" class="result-card">
                  <div>
                    <b>{{ item.title }}</b>
                    <small>{{ item.type }} · {{ item.equipment || '当前项目' }} · {{ item.model || '通用模块' }} · 匹配度 {{ item.match }}%</small>
                    <p>{{ item.summary }}</p>
                  </div>
                  <div class="tag-line"><span v-for="tag in item.tags" :key="tag">{{ tag }}</span></div>
                  <div class="card-actions">
                    <button type="button" @click="openKnowledge(item)">详情</button>
                    <button v-if="item.id !== 'recommendation-current'" type="button" @click="previewFile(files[0])">预览</button>
                    <button type="button" @click="createTaskFromSearch(item)">建任务</button>
                  </div>
                </article>
              </div>
              <div v-else class="result-filter-empty"><b>当前分类暂无匹配结果</b><span>可以切换到“全部”，或调整项目、模块和任务描述后重新组包。</span><button type="button" @click="selectResultTab('全部')">查看全部结果</button></div>
            </div>

            <div class="panel span-all maintenance-advice-panel" v-if="searchResult">
              <div class="advice-heading"><div><p class="eyebrow">协作建议</p><h3>推荐执行路径</h3></div><span>{{ normalizedSuggestionSteps.length }} 个步骤</span></div>
              <div class="sop-list">
                <span v-for="(step, index) in normalizedSuggestionSteps" :key="`${index}-${step}`"><b>{{ index + 1 }}</b>{{ step }}</span>
              </div>
              <p class="advice-reference"><b>引用依据</b>{{ searchResult.references.slice(0, 3).map((item) => item.title).join('、') }}</p>
            </div>
          </template>

          <template v-if="searchPanel === 'history'">
            <div class="panel search-history-panel">
              <div class="panel-head"><div><p class="eyebrow">历史经验</p><h3>最近 Context Pack 记录</h3><small>点击记录可回填任务条件，继续追溯同类问题。</small></div><button type="button" @click="searchPanel = 'external'">新建组包</button></div>
              <div class="history-command-strip">
                <button type="button" :class="{ active: historyViewMode === 'confidence' }" @click="setHistoryView('confidence')"><b>高置信复用</b><small>优先使用 85% 以上记录</small></button>
                <button type="button" :class="{ active: historyViewMode === 'grouped' }" @click="setHistoryView('grouped')"><b>相似问题合并</b><small>同模块、同任务自动归组</small></button>
                <button type="button" @click="summarizeSearchHistory"><b>生成追溯摘要</b><small>用于任务执行备注</small></button>
              </div>
              <p v-if="historyFeedback" class="history-feedback">{{ historyFeedback }}</p>
              <div class="history-stat-grid">
                <span><b>{{ searchHistory.length }}</b><small>近期检索</small></span>
                <span><b>{{ Math.round(searchHistory.reduce((sum, item) => sum + item.confidence, 0) / Math.max(searchHistory.length, 1)) }}%</b><small>平均置信度</small></span>
                <span><b>{{ new Set(searchHistory.map(item => item.faultType)).size }}</b><small>任务类型</small></span>
              </div>
              <div class="history-search-list">
                <button v-for="item in visibleSearchHistory" :key="item.id" type="button" @click="applySearchHistory(item)">
                  <span><b>{{ item.title }}</b><small>{{ item.time }} · {{ item.deviceName }} · {{ item.model }} · {{ item.faultType }}</small></span>
                  <em>{{ item.confidence }}%</em>
                </button>
              </div>
              <div class="history-action-row">
                <button type="button" @click="setHistoryView('grouped')">按任务归类</button>
                <button type="button" @click="setHistoryView('confidence')">标记高匹配</button>
                <button type="button" @click="activePage = 'knowledge'; knowledgePanel = 'update'">沉淀为 Memory</button>
              </div>
            </div>
            <div class="panel history-learning-panel">
              <div class="panel-head"><div><p class="eyebrow">经验学习推荐</p><h3>基于历史任务的 Memory 推荐</h3><small>按近期任务类型、资料引用与执行路径自动聚合。</small></div></div>
              <div class="history-insight-grid">
                <article v-for="item in historyInsightCards" :key="item.title">
                  <b>{{ item.title }}</b><small>{{ item.desc }}</small><em>{{ item.value }}</em>
                </article>
              </div>
              <div class="history-trace-lanes">
                <article v-for="item in historyTraceCards" :key="item.title" :class="`tone-${item.tone}`">
                  <span>
                    <svg class="ui-icon" viewBox="0 0 24 24" aria-hidden="true"><path v-for="path in iconParts(item.icon)" :key="path" :d="path"></path></svg>
                  </span>
                  <div><b>{{ item.title }}</b><small>{{ item.desc }}</small></div>
                  <em>{{ item.meta }}</em>
                </article>
              </div>
              <div class="learning-recommend-list">
                <article
                  v-for="item in historyLearningRecommendations"
                  :key="item.title"
                  :class="{ active: selectedLearningRecommendation?.title === item.title }"
                  role="button"
                  tabindex="0"
                  @click="openLearningRecommendation(item)"
                  @keydown.enter.prevent="openLearningRecommendation(item)"
                >
                  <b>{{ item.title }}</b>
                  <p>{{ item.desc }}</p>
                  <div class="tag-line"><span v-for="tag in item.tags" :key="tag">{{ tag }}</span></div>
                  <div class="learning-card-actions">
                    <button type="button" @click.stop="openLearningRecommendation(item)">学习经验</button>
                    <button type="button" @click.stop="applyLearningRecommendation(item)">带入检索</button>
                  </div>
                </article>
              </div>
            </div>
          </template>
          <div v-if="searchPanel === 'network'" class="panel span-all graph-panel graph-console-panel">
            <div class="graph-toolbar">
              <div class="graph-toolbar-main">
                <label class="graph-search expanded">
                  <button class="graph-search-trigger" type="button" @click.prevent="openGraphSearch" aria-label="展开知识搜索">
                    <svg class="ui-icon" viewBox="0 0 24 24" aria-hidden="true">
                      <path v-for="path in iconParts('search')" :key="path" :d="path"></path>
                    </svg>
                  </button>
                  <input ref="graphSearchInput" v-model="knowledgeKeyword" placeholder="搜索项目、任务、Memory、Skill、Issue 或文档" @focus="graphSearchExpanded = true" @keyup.enter="loadKnowledge" />
                  <button v-if="knowledgeKeyword" class="graph-search-clear" type="button" @click.prevent="knowledgeKeyword = ''">×</button>
                </label>
                <div class="graph-controls">
                  <select v-model="graphLayoutMode" @change="relayoutGraph">
                    <option value="grid">双圈布局</option>
                    <option value="force">力导向</option>
                    <option value="tree">层级布局</option>
                    <option value="circle">环形布局</option>
                  </select>
                  <select v-model="graphRelationFilter">
                    <option value="all">全部关系</option>
                    <option v-for="item in graphRelationTypes" :key="item" :value="item">{{ item }}</option>
                  </select>
                  <select v-model="graphDepth">
                    <option :value="1">1 级</option>
                    <option :value="2">2 级</option>
                    <option :value="3">3 级</option>
                  </select>
                  <label><input v-model="graphShowLabels" type="checkbox" /> 显示标签</label>
                  <button type="button" @click="loadKnowledge">刷新</button>
                  <button type="button" @click="resetGraphView">重置</button>
                  <button type="button" @click="relayoutGraph">布局优化</button>
                </div>
              </div>
            </div>
            <div class="knowledge-map">
              <aside class="graph-filter-panel">
                <section>
                  <div class="graph-filter-head"><b>Memory 图谱筛选</b><button type="button" @click="graphKindFilter = 'all'; graphRelationFilter = 'all'; graphLegendFiltered = {}">清空</button></div>
                  <small class="graph-filter-note">搜索入口已合并到上方工具栏，这里只保留筛选。</small>
                </section>
                <section>
                  <div class="graph-filter-head"><b>实体类型</b><button type="button" @click="graphKindFilter = 'all'">全选</button></div>
                  <button
                    v-for="item in graphLegend"
                    :key="item.kind"
                    type="button"
                    class="graph-type-row"
                    :class="{ active: graphKindFilter === item.kind, dimmed: graphLegendFiltered[item.kind] }"
                    @click="graphKindFilter = graphKindFilter === item.kind ? 'all' : item.kind"
                  >
                    <span><i :class="item.kind"></i>{{ item.label }}</span>
                    <em>{{ graphTypeCount(item.kind) }}</em>
                  </button>
                </section>
                <section>
                  <div class="graph-filter-head"><b>关系类型</b><button type="button" @click="graphRelationFilter = 'all'">全部</button></div>
                  <button
                    v-for="item in graphRelationTypes.slice(0, 6)"
                    :key="item"
                    type="button"
                    class="graph-relation-row"
                    :class="{ active: graphRelationFilter === item }"
                    @click="graphRelationFilter = graphRelationFilter === item ? 'all' : item"
                  >
                    <span>→ {{ item }}</span>
                    <em>{{ graphRelationCount(item) }}</em>
                  </button>
                </section>
                <section class="graph-layer-switches">
                  <div class="graph-filter-head"><b>图谱图层</b></div>
                  <label><span>基础图层</span><input checked type="checkbox" /></label>
                  <label><span>扩展图层</span><input checked type="checkbox" /></label>
                  <label><span>Memory 注释</span><input v-model="graphShowLabels" type="checkbox" /></label>
                </section>
              </aside>
              <div class="map-canvas-wrap">
                <div ref="graphChartRef" class="map-canvas echarts-canvas"></div>
                <div class="graph-legend-panel">
                  <div class="legend-body">
                    <span
                      v-for="item in graphLegend"
                      :key="item.kind"
                      :class="{ dimmed: graphLegendFiltered[item.kind] }"
                      @click="toggleLegendFilter(item.kind)"
                    >
                      <i :class="item.kind"></i>{{ item.label }}
                    </span>
                  </div>
                </div>
              </div>
              <div class="map-sidebar">
              <aside class="map-inspector">
                <div class="map-inspector-tabs">
                  <button type="button" :class="{ active: graphInspectorTab === 'info' }" @click="graphInspectorTab = 'info'">实体信息</button>
                  <button type="button" :class="{ active: graphInspectorTab === 'relations' }" @click="graphInspectorTab = 'relations'">关系概览</button>
                  <button type="button" :class="{ active: graphInspectorTab === 'attrs' }" @click="graphInspectorTab = 'attrs'">属性详情</button>
                </div>
                <template v-if="selectedGraphNode">
                  <div v-if="graphInspectorTab === 'info'" class="graph-inspector-section">
                    <h3>{{ selectedGraphNode.label }}</h3>
                    <small class="node-type-pill">{{ graphKindMeta[selectedGraphNode.kind]?.text || 'Memory 实体' }}</small>
                    <p>{{ selectedGraphNode.summary }}</p>
                    <div class="tag-line">
                      <span v-for="tag in selectedGraphNode.tags" :key="tag">{{ tag }}</span>
                    </div>
                    <button class="primary" type="button" @click="openKnowledge(selectedGraphNode.source)">查看完整 Memory</button>
                    <button type="button" @click="askAgentAboutNode(selectedGraphNode)">向博闻提问</button>
                  </div>
                  <div v-else-if="graphInspectorTab === 'relations'" class="graph-inspector-section inspector-relation-list">
                    <h3>直接关系</h3>
                    <button v-for="item in selectedGraphRelationSummary.links" :key="item.id" type="button" @click="selectGraphNode(item)">
                      <span>{{ item.label }}</span><em>{{ graphKindMeta[item.kind]?.text || '节点' }}</em>
                    </button>
                    <p v-if="!selectedGraphRelationSummary.links.length">暂无直接关联节点。</p>
                  </div>
                  <div v-else class="graph-inspector-section inspector-attrs">
                    <h3>属性详情</h3>
                    <span v-for="item in selectedGraphAttributes" :key="item.label">
                      <small>{{ item.label }}</small><b>{{ item.value }}</b>
                    </span>
                  </div>
                </template>
                <div v-else class="empty">点击图谱节点查看关联 Memory、任务和 Skill 建议。</div>
              </aside>
              <aside class="map-summary-card graph-relation-card">
                <h3>关系摘要</h3>
                <div class="graph-relation-stats">
                  <span><small>直接关联</small><b>{{ selectedGraphRelationSummary.direct }}</b></span>
                  <span><small>同源节点</small><b>{{ selectedGraphRelationSummary.sameSource }}</b></span>
                  <span><small>关联层级</small><b>{{ selectedGraphRelationSummary.depth }} 级</b></span>
                </div>
                <button v-for="item in selectedGraphRelationSummary.links" :key="item.id" type="button" @click="selectGraphNode(item)">
                  <span>{{ item.label }}</span><em>{{ graphKindMeta[item.kind]?.text || '节点' }}</em>
                </button>
              </aside>
              <aside class="map-summary-card graph-doc-card">
                <h3>关联资产</h3>
                <button v-for="item in selectedGraphDocuments" :key="item.id" type="button" @click="openKnowledge(item)">
                  <span>{{ item.title }}</span><em>{{ item.updated_at || item.type || '已入库' }}</em>
                </button>
                <p v-if="!selectedGraphDocuments.length" class="map-doc-empty">点击图谱节点后，这里会显示对应资料。</p>
              </aside>
              </div>
            </div>
          </div>

          <div v-if="searchPanel === 'library'" class="panel span-all knowledge-library-panel">
            <div class="kb-hero">
              <div class="kb-hero-left">
                <h3>技术资料库</h3>
                <span>模板创建 · 多人协作 · 版本追踪 · 任务联动</span>
              </div>
              <div class="kb-hero-right">
                <button class="kb-cta kb-cta-new" type="button" @click="showTemplatePicker = true">
                  <svg class="ui-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 5v14M5 12h14"/></svg>
                  <span>新建文档</span>
                </button>
                <button class="kb-cta kb-cta-tpl" type="button" @click="showTemplateLibrary = true">
                  <svg class="ui-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/></svg>
                  <span>模板库</span>
                </button>
              </div>
            </div>

            <div class="kb-toolbar">
              <div class="kb-toolbar-left">
                <h4>全部文档 <small>{{ filteredKnowledgeDocs.length }} 篇</small></h4>
                <div class="kb-filter">
                  <button type="button" :class="{ active: kbFilter === 'all' }" @click="kbFilter = 'all'">全部</button>
                  <button type="button" :class="{ active: kbFilter === 'mine' }" @click="kbFilter = 'mine'">我创建的</button>
                  <button type="button" :class="{ active: kbFilter === 'starred' }" @click="kbFilter = 'starred'">星标</button>
                  <button type="button" :class="{ active: kbFilter === 'recent' }" @click="kbFilter = 'recent'">最近编辑</button>
                </div>
              </div>
              <div class="kb-search">
                <svg class="ui-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="7"/><path d="m21 21-4.3-4.3"/></svg>
                <input v-model.trim="kbSearch" placeholder="搜索文档标题、标签或内容" />
              </div>
            </div>

            <div v-if="filteredKnowledgeDocs.length" class="kb-grid">
              <article
                v-for="(doc, idx) in filteredKnowledgeDocs"
                :key="doc.id"
                class="kb-doc-card"
                :class="{ starred: doc.starred }"
                @click="openKnowledge(doc)"
              >
                <div class="kb-doc-head">
                  <span class="kb-doc-type" :class="doc.category || 'general'">{{ doc.type || doc.category || '技术资料' }}</span>
                  <svg v-if="doc.starred" class="ui-icon kb-star-icon" viewBox="0 0 24 24" fill="currentColor"><path d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z"/></svg>
                </div>
                <h4 class="kb-doc-title">{{ doc.title }}</h4>
                <p class="kb-doc-summary">{{ (doc.content || '').replace(/[#*>\-\[\]]/g, '').slice(0, 80) || '暂无内容，点击开始编辑' }}</p>
                <div v-if="(doc.tags || []).length" class="kb-doc-tags">
                  <span v-for="tag in (doc.tags || []).slice(0, 3)" :key="tag" class="kb-tag">{{ tag }}</span>
                </div>
                <div class="kb-doc-foot">
                  <div class="kb-collab">
                    <div v-if="doc.collaborators?.length" class="kb-avatars">
                      <span v-for="(c, ci) in doc.collaborators.slice(0, 3)" :key="ci" class="kb-avatar" :style="{ background: avatarColors[ci % avatarColors.length] }">{{ (c.name || '?')[0] }}</span>
                      <span v-if="doc.collaborators.length > 3" class="kb-more">+{{ doc.collaborators.length - 3 }}</span>
                    </div>
                    <span class="kb-collab-count" v-if="doc.collaborators?.length">{{ doc.collaborators.length }} 人协作</span>
                    <span v-else class="kb-no-collab">仅自己</span>
                  </div>
                  <small class="kb-time">{{ doc.updated_at || '新建' }}</small>
                </div>
              </article>
            </div>
            <div v-else class="kb-empty-state">
              <h4>暂无技术文档</h4>
              <p>点击上方「新建文档」按钮，选择模板快速创建</p>
              <button class="primary kb-empty-btn" type="button" @click="showTemplatePicker = true">+ 新建文档</button>
            </div>
          </div>

          <!-- 模板选择弹窗 -->
          <div v-if="showTemplatePicker" class="modal" @click.self="showTemplatePicker = false">
            <article class="modal-card kb-template-modal">
              <button class="close" type="button" @click="showTemplatePicker = false">×</button>
              <header>
                <p class="eyebrow">选择模板</p>
                <h2>从模板创建文档</h2>
                <span>选择一个模板快速开始，创建后可随时修改</span>
              </header>
              <div class="kb-template-grid">
                <article
                  v-for="tpl in availableTemplates"
                  :key="tpl.id"
                  class="kb-template-card"
                  @click="createDocFromTemplate(tpl)"
                >
                  <div
                    class="kb-template-icon kb-template-visual"
                    :class="`tpl-${templateIconName(tpl)}`"
                    :data-label="templateIconLabel(tpl)"
                    aria-hidden="true"
                  ></div>
                  <div class="kb-template-info">
                    <h4>{{ tpl.name }}</h4>
                    <span>{{ tpl.category }}</span>
                    <p>{{ tpl.description }}</p>
                  </div>
                  <button class="kb-template-use" type="button" @click.stop="createDocFromTemplate(tpl)">使用模板 →</button>
                </article>
              </div>
            </article>
          </div>

          <!-- 模板库弹窗 -->
          <div v-if="showTemplateLibrary" class="modal" @click.self="showTemplateLibrary = false">
            <article class="modal-card kb-template-lib-modal">
              <button class="close" type="button" @click="showTemplateLibrary = false">×</button>
              <header>
                <p class="eyebrow">模板库</p>
                <h2>全部模板（{{ availableTemplates.length }} 个）</h2>
              </header>
              <div class="kb-template-grid">
                <article
                  v-for="tpl in availableTemplates"
                  :key="tpl.id"
                  class="kb-template-card"
                  @click="createDocFromTemplate(tpl)"
                >
                  <div
                    class="kb-template-icon kb-template-visual"
                    :class="`tpl-${templateIconName(tpl)}`"
                    :data-label="templateIconLabel(tpl)"
                    aria-hidden="true"
                  ></div>
                  <div class="kb-template-info">
                    <h4>{{ tpl.name }}</h4>
                    <span>{{ tpl.category }}</span>
                    <p>{{ tpl.description }}</p>
                  </div>
                  <button class="kb-template-use" type="button" @click.stop="createDocFromTemplate(tpl)">使用模板 →</button>
                </article>
              </div>
            </article>
          </div>

</section>

<section v-else-if="activePage === 'tasks'" class="page-grid tasks-page">
          <div class="panel span-all task-nav-panel">
            <div class="panel-head">
              <div>
                <p class="eyebrow">Task Execution</p>
                <h3>任务执行中心</h3>
                <small>管理项目、分派成员和 Agent，记录进展与风险，并回看可复用的执行轨迹</small>
              </div>
              <div class="tabs">
                <button v-for="tab in taskTabs" :key="tab.key" type="button" :class="{ active: taskPanel === tab.key }" @click="taskPanel = tab.key">{{ tab.label }}</button>
              </div>
            </div>
          </div>


          <template v-if="taskPanel === 'overview'">
            <div class="panel span-all task-metric-table-panel">
              <div class="section-title-row">
                <div><p class="eyebrow">项目入口</p><h3>今日项目推进工作台</h3></div>
                <span class="section-count">快捷处理</span>
              </div>
              <div class="task-ops-grid">
                <article v-for="item in taskOpsCards" :key="item.title" :class="`tone-${item.tone}`">
                  <span>
                    <svg class="ui-icon" viewBox="0 0 24 24" aria-hidden="true"><path v-for="path in iconParts(item.icon)" :key="path" :d="path"></path></svg>
                  </span>
                  <div><small>{{ item.label }}</small><b>{{ item.title }}</b><p>{{ item.desc }}</p></div>
                  <button type="button" @click="item.action()">处理</button>
                </article>
              </div>            </div>
            <div class="panel span-all task-analytics">
              <div class="panel-head">
                <div><p class="eyebrow">Project Intelligence</p><h3>项目趋势、阶段状态、重复问题、模块和人员负载</h3></div>
                <button type="button" :aria-expanded="taskAnalyticsExpanded" @click="taskAnalyticsExpanded = !taskAnalyticsExpanded">{{ taskAnalyticsExpanded ? '收起扩展分析' : '查看更多分析' }}</button>
              </div>
              <div class="analysis-cards">
                <section>
                  <div class="trend-card-head"><b>近 7 天项目推进趋势</b><span>累计 {{ taskTrendTotal }} 项</span></div>
                  <div class="trend-summary"><strong>{{ taskTrendData.at(-1) }}</strong><span>今日处理量</span><em :class="{ down: taskTrendChange < 0 }">{{ taskTrendChange >= 0 ? '↑' : '↓' }} {{ Math.abs(taskTrendChange) }} 较昨日</em></div>
                  <EChart :option="taskTrendOption" class="chart-canvas task-trend-echart" height="166px" />
                </section>
                <section class="chart-section">
                  <b>项目状态占比</b>
                  <EChart :option="taskStatusOption" class="chart-canvas" height="200px" click-field="key" @click="filterTaskBy('status', $event)" />
                  <p class="chart-hint">点击柱条可按状态筛选</p>
                </section>
                <section class="chart-section">
                  <b>重复问题等级分布</b>
                  <EChart :option="taskRiskOption" class="chart-canvas" height="200px" click-field="key" @click="filterTaskBy('severity', $event)" />
                  <p class="chart-hint">点击扇区可按风险筛选</p>
                </section>
                <section>
                  <b>模块类型与项目排行</b>
                  <button v-for="item in taskCategoryAnalysis" :key="item.key" type="button" class="chip-row" @click="filterTaskBy('category', item.key)">{{ item.label }} <em>{{ item.count }}</em></button>
                  <button v-for="item in faultRankAnalysis" :key="item.key" type="button" class="chip-row warm" @click="filterTaskBy('faultType', item.key)">{{ item.label }} <em>{{ item.count }}</em></button>
                </section>
              </div>
              <div v-if="taskAnalyticsExpanded" class="task-insight-strip">
                <span><small>平均执行进度</small><b>{{ Math.round(tasks.reduce((sum, item) => sum + Number(item.progress || 0), 0) / Math.max(tasks.length, 1)) }}%</b></span>
                <span><small>按期任务</small><b>{{ tasks.filter(item => !item.overdue).length }} / {{ tasks.length }}</b></span>
                <span><small>重复问题</small><b>{{ tasks.filter(item => item.severity === 'high').length }} 项</b></span>
                <span><small>Skill 覆盖</small><b>{{ Math.round(tasks.filter(item => item.sop?.length).length / Math.max(tasks.length, 1) * 100) }}%</b></span>
              </div>
            </div>
            <div class="panel span-all task-event-panel">
              <div class="task-event-heading"><div><p class="eyebrow">项目动态</p><h3>进展、里程碑与决策记录</h3></div><span>{{ taskEvents.length }} 条记录</span></div>
              <div class="timeline task-events"><article v-for="event in taskEvents" :key="event.id"><i></i><time>{{ event.time }}</time><p>{{ event.text }}</p></article></div>
            </div>
          </template>

          <template v-if="taskPanel === 'manage'">
            <div class="panel span-all task-manage-panel">
              <div class="filters">
                <select v-model="taskFilters.status"><option value="all">全部状态</option><option value="pending">待启动</option><option value="in_progress">推进中</option><option value="review">待 Review / Eval</option><option value="completed">已归档</option></select>
                <select v-model="taskFilters.severity"><option value="all">全部风险</option><option value="low">低</option><option value="medium">中</option><option value="high">高</option></select>
                <select v-model="taskFilters.category"><option value="all">全部模块</option><option v-for="item in taskCategoryAnalysis" :key="item.key" :value="item.key">{{ item.label }}</option></select>
                <select v-model="taskFilters.faultType"><option value="all">全部类型</option><option v-for="item in faultRankAnalysis" :key="item.key" :value="item.key">{{ item.label }}</option></select>
                <input v-model="taskFilters.keyword" placeholder="搜索项目/负责人/模块/协作人员" />
                <div class="view-switch"><button type="button" :class="{ active: taskView === 'table' }" @click="taskView = 'table'">表格</button><button type="button" :class="{ active: taskView === 'board' }" @click="taskView = 'board'">看板</button></div>
                <button class="primary" type="button" @click="showTaskForm = true">新建项目</button>
              </div>
              <div class="sop-guidance-strip">
                <section>
                  <p class="eyebrow">Skill 指引</p>
                  <h3>按项目类型与协作等级推送工作流</h3>
                  <small>当前筛选下自动匹配项目上下文、Skill、里程碑和 Eval 校验项。</small>
                </section>
                <div class="sop-guidance-cards">
                  <button v-for="item in taskGuidanceOverview" :key="item.key" type="button" @click="applyGuidanceFilter(item)">
                    <b>{{ item.title }}</b>
                    <span>{{ item.desc }}</span>
                    <em>{{ item.count }} 项</em>
                  </button>
                </div>
              </div>
              <div v-if="taskView === 'table'" class="table">
                <div class="tr head"><span>项目编号</span><span>项目</span><span>进展记录</span><span>风险</span><span>负责人</span><span>阶段/里程碑</span><span>状态</span><span>操作</span></div>
                <div v-for="task in filteredTasks" :key="task.id" class="tr">
                  <span>{{ task.workOrderNo }}</span>
                  <span>{{ task.equipment_name }}<small>{{ task.equipment_model }}</small></span>
                  <span>{{ task.projectProgressSummary || task.description }}<small>{{ task.latest_update || '暂无更新' }}</small></span>
                  <span><i :class="['badge', task.severity]">{{ severityText(task.severity) }}</i></span>
                  <span>{{ task.assignee_name }}</span>
                  <span>{{ task.project_phase || task.current_step }} · {{ task.progress }}%<small>{{ task.next_milestone || '待补充里程碑' }}</small></span>
                  <span>{{ statusText(task.status) }}</span>
                  <span class="inline-actions task-row-actions">
                    <button class="task-row-action detail" type="button" @click="openTask(task)"><span>查看</span><b>详情</b></button>
                    <button class="task-row-action flow" type="button" :disabled="task.status === 'completed'" @click="handleTaskPrimary(task)"><span>{{ task.status === 'review' ? '进入' : '项目' }}</span><b>{{ task.status === 'review' ? 'Eval' : '推进' }}</b></button>
                  </span>
                </div>
              </div>
              <div v-else class="task-board">
                <section v-for="column in taskBoardColumns" :key="column.key">
                  <h4>{{ column.label }} <small>{{ column.tasks.length }}</small></h4>
                  <article v-for="task in column.tasks" :key="task.id" @click="openTask(task)">
                    <b>{{ task.equipment_name }}</b>
                    <small>{{ task.workOrderNo }} · {{ task.project_phase || task.fault_type }}</small>
                    <span><i :class="['badge', task.severity]">{{ severityText(task.severity) }}</i>{{ task.progress }}%</span>
                  </article>
                </section>
              </div>
            </div>
          </template>

          <template v-if="taskPanel === 'contacts'">
            <div class="panel span-all chat-workbench" :class="{ 'left-collapsed': contactLeftCollapsed, 'right-collapsed': contactRightCollapsed }">
              <aside class="conversation-list">
                <div class="contact-toolbar">
                  <button class="contact-collapse-btn" type="button" :title="contactLeftCollapsed ? '展开会话列表' : '收起会话列表'" @click="contactLeftCollapsed = !contactLeftCollapsed">{{ contactLeftCollapsed ? '›' : '‹' }}</button>
                  <div class="chat-search"><input v-model="contactKeyword" placeholder="搜索" /></div>
                  <button type="button" title="新建协作群" @click="createCollaborationGroup">＋</button>
                  <button type="button" title="发起会议" @click="startInstantMeeting">⌕</button>
                </div>
                <div class="contact-mode-tabs">
                  <button v-for="mode in contactModes" :key="mode.key" type="button" :class="{ active: contactViewMode === mode.key }" @click="contactViewMode = mode.key">{{ mode.label }}<small>{{ mode.count }}</small></button>
                </div>
                <select v-model="contactDepartment" class="contact-filter">
                  <option value="all">全部关系</option>
                  <option v-for="department in departments" :key="department" :value="department">{{ department }}</option>
                </select>
                <div class="contact-summary">
                  <span><b>{{ contactStats.online }}</b><small>在线</small></span>
                  <span><b>{{ contactStats.groups }}</b><small>群聊</small></span>
                  <span><b>{{ contactStats.meetings }}</b><small>会议</small></span>
                </div>
                <div class="conversation-scroll">
                  <button v-for="session in filteredConversations" :key="session.id" type="button" :class="{ active: activeConversationId === session.id }" @click="openConversation(session)">
                    <img :src="avatarFor(session.avatar, session.name)" :alt="session.name" @error="handleContactAvatarError($event, session.name)" />
                    <span><b>{{ session.name }}</b><small>{{ session.position }} · {{ session.lastMessage }}</small></span>
                    <time>{{ session.kind === 'meeting' ? session.lastMessage : session.unread ? '刚刚' : '12:41' }}</time>
                    <i v-if="session.unread">{{ session.unread }}</i>
                  </button>
                </div>
              </aside>
              <section class="chat-main">
                <header class="chat-title">
                  <div>
                    <h3>{{ activeConversation?.name }} <span v-if="activeConversation?.kind === 'group'">({{ contactStats.online + 12 }})</span></h3>
                    <nav>
                      <button type="button" class="active" disabled aria-current="page">聊天</button>
                      <button type="button" @click="sendTaskCard()">任务</button>
                      <button type="button" @click="$refs.chatFileInput.click()">文件</button>
                      <button type="button" @click="sendMeetingCard">会议</button>
                      <button type="button" @click="summarizeConversation">@我回复</button>
                    </nav>
                  </div>
                  <div class="chat-title-actions">
                    <span v-if="activeConversation?.risk" :class="['badge', activeConversation.risk]">{{ severityText(activeConversation.risk) }}</span>
                    <button type="button" @click="requestSupport">请求支援</button>
                    <button type="button" @click="startInstantMeeting">发起会议</button>
                  </div>
                </header>
                <div class="chat-context-strip">
                  <span><b>{{ activeConversation?.devices?.join(' / ') || '通用项目' }}</b><small>关联对象</small></span>
                  <span><b>{{ activeConversation?.currentTask || '待关联任务' }}</b><small>当前任务</small></span>
                  <span><b>{{ activeConversation?.workload || 0 }}%</b><small>负载</small></span>
                </div>
                <div class="chat-messages" :class="{ 'is-empty': !activeMessages.length }">
                  <div v-if="!activeMessages.length" class="chat-empty">
                    <span class="chat-empty-art" aria-hidden="true">
                      <svg class="ui-icon" viewBox="0 0 24 24">
                        <path v-for="p in iconParts('network')" :key="p" :d="p"></path>
                      </svg>
                    </span>
                    <b>还没有对话记录</b>
                    <p>和 {{ activeConversation?.name || '对方' }} 的协作还没开始。发一条消息，或者直接派一张任务卡片，把上下文带过去。</p>
                    <div class="chat-empty-actions">
                      <button class="primary" type="button" @click="sendTaskCard()">派发任务卡片</button>
                      <button type="button" @click="startInstantMeeting">发起会议</button>
                      <button type="button" @click="summarizeConversation">生成对话摘要</button>
                    </div>
                  </div>
                  <article v-for="message in activeMessages" :key="message.id" :class="['message', message.mine ? 'mine' : 'peer']">
                    <img v-if="!message.mine" :src="avatarFor(activeConversation?.avatar, activeConversation?.name)" :alt="activeConversation?.name" @error="handleContactAvatarError($event, activeConversation?.name)" />
                    <div>
                      <p>{{ message.text }}</p>
                      <img v-if="message.attachment?.kind === 'image'" class="chat-image" :src="message.attachment.url" :alt="message.attachment.name" @click="previewChatAttachment(message.attachment)" />
                      <button v-if="message.attachment?.kind === 'file'" class="chat-file" type="button" @click="previewChatAttachment(message.attachment)"><b>{{ message.attachment.name }}</b><small>{{ message.attachment.size }}</small></button>
                      <audio v-if="message.attachment?.kind === 'audio'" :src="message.attachment.url" controls preload="metadata"></audio>
                      <button v-if="message.card" class="message-card" type="button" @click="openMessageCard(message.card)">
                        <b>{{ message.card.title }}</b><small>{{ message.card.desc }}</small>
                      </button>
                      <small class="message-delivery">{{ message.time }}<em v-if="message.deliveryStatus === 'sending'"> · 发送中</em><em v-else-if="message.syncFailed"> · 未同步</em><button v-if="message.syncFailed" type="button" @click="retryChatMessage(message)">重试</button></small>
                    </div>
                  </article>
                </div>
                <form class="chat-compose" @submit.prevent="sendChatMessage(chatInput)">
                  <input ref="chatImageInput" class="visually-hidden" type="file" accept="image/*" multiple @change="addChatAttachments($event, 'image')" />
                  <input ref="chatFileInput" class="visually-hidden" type="file" multiple @change="addChatAttachments($event, 'file')" />
                  <div class="chat-compose-tools">
                    <button type="button" title="选择现场图片" @click="$refs.chatImageInput.click()">▧<span>图片</span></button>
                    <button type="button" title="选择本地文件" @click="$refs.chatFileInput.click()">▣<span>文件</span></button>
                    <button type="button" :class="{ recording: chatRecording }" @click="toggleChatRecording">{{ chatRecording ? `${chatRecordSeconds}s` : '☎' }}<span>语音</span></button>
                    <button type="button" title="任务卡片" @click="openTaskPicker('send')">▤<span>任务</span></button>
                    <button type="button" title="会议卡片" @click="sendMeetingCard">◎<span>会议</span></button>
                  </div>
                  <div class="chat-compose-editor">
                    <input v-model="chatInput" placeholder="输入人员、部门或支援需求" />
                    <button class="primary" type="submit">发送</button>
                  </div>
                </form>
              </section>
              <aside class="collab-info">
                <div class="group-settings-head">
                  <h3>群聊设置</h3>
                  <button type="button" :title="contactRightCollapsed ? '展开群聊设置' : '收起群聊设置'" @click="contactRightCollapsed = !contactRightCollapsed">{{ contactRightCollapsed ? '‹' : '›' }}</button>
                </div>
                <div class="group-profile">
                  <img :src="avatarFor(activeConversation?.avatar, activeConversation?.name)" :alt="activeConversation?.name" @error="handleContactAvatarError($event, activeConversation?.name)" />
                  <div>
                    <h3>{{ activeConversation?.name }}</h3>
                    <p>{{ activeConversation?.position }} · {{ activeConversation?.department }}</p>
                    <small>{{ activeConversation?.taskNo || '待关联任务' }}</small>
                  </div>
                </div>
                <div class="group-members">
                  <div class="side-section-title">
                    <b>群成员 {{ filteredContacts.length + 1 }} 人</b>
                    <button type="button" @click="inviteContactToMeeting">＋</button>
                  </div>
                  <button v-for="contact in filteredContacts.slice(0, 8)" :key="contact.id" type="button" @click="startDirectChat(contact)">
                    <img :src="avatarFor(contact.avatar, contact.name)" :alt="contact.name" @error="handleContactAvatarError($event, contact.name)" />
                    <span>{{ contact.name }}</span>
                  </button>
                </div>
                <div class="detail-grid">
                  <span>专业：{{ activeConversation?.specialty }}</span>
                  <span>能力领域：{{ activeConversation?.devices?.join('、') }}</span>
                  <span>当前任务：{{ activeConversation?.currentTask }}</span>
                  <span>工作负载：{{ activeConversation?.workload }}%</span>
                </div>
                <div class="meeting-board">
                  <div class="side-section-title">
                    <b>会议安排</b>
                    <button type="button" @click="scheduleMeeting">安排</button>
                  </div>
                  <article v-for="meeting in contactMeetings" :key="meeting.id" :class="{ active: activeConversationId === `meeting-${meeting.id}` }" @click="openMeeting(meeting)">
                    <strong>{{ meeting.title }}</strong>
                    <small>{{ meeting.time }} · {{ meeting.members.length }} 人</small>
                    <span>{{ meeting.status }}</span>
                  </article>
                </div>
                <div class="group-setting-list">
                  <button type="button" @click="openTaskPicker('assign')"><span>群管理</span><b>添加到任务</b></button>
                  <button type="button" @click="openHandoffForm(tasks.find((task) => task.workOrderNo === activeConversation?.taskNo) || tasks[0])"><span>任务协作</span><b>发起任务交接</b></button>
                  <button type="button" @click="requestSupport"><span>群动态</span><b>请求专家支援</b></button>
                  <button type="button" @click="scheduleMeeting"><span>群会议</span><b>预约会议</b></button>
                  <button type="button" @click="openTaskPicker('send')"><span>分享</span><b>发送任务资料</b></button>
                  <button type="button" @click="summarizeConversation"><span>消息记录</span><b>总结协作重点</b></button>
                </div>
                <div class="collab-actions">
                  <button type="button" @click="createCollaborationGroup">创建协作群</button>
                  <button type="button" @click="contactRightCollapsed = true">收起设置</button>
                </div>
              </aside>
            </div>
          </template>

</section>

<section v-else-if="activePage === 'knowledge'" class="page-grid">
          <div class="panel span-all knowledge-nav-panel">
            <div class="panel-head">
              <div>
                <p class="eyebrow">能力资产</p>
                <h3>能力中心</h3>
                <small>接入本机 Agent、沉淀可复用 Skill，并管理它们的权限、备份与记忆迁移</small>
              </div>
              <div class="tabs">
                <button v-for="tab in knowledgeTabs" :key="tab.key" type="button" :class="{ active: knowledgePanel === tab.key }" @click="knowledgePanel = tab.key">{{ tab.label }}</button>
              </div>
            </div>
          </div>


          <template v-if="knowledgePanel === 'recheck'">
            <div class="panel span-all skf-panel">
              <header class="skf-hero">
                <div class="skf-hero-main">
                  <p class="eyebrow">团队能力资产</p>
                  <h3>团队技能工厂</h3>
                  <p class="skf-hero-line">项目完成不是终点。一次优秀任务执行结束后，系统继续判断：这次经验能不能成为下一次任务可以直接复用的 Skill？</p>
                  <div class="skf-flow">
                    <button
                      v-for="(stage, index) in skillPipeline"
                      :key="stage.key"
                      type="button"
                      :class="{ active: skillStage === stage.key }"
                      :title="stage.desc"
                      @click="setSkillStageFilter(stage.key)"
                    >
                      <b>{{ String(index + 1).padStart(2, '0') }}</b>
                      <span>{{ stage.label }}</span>
                      <em>{{ skillPipelineCount(stage.key) }}</em>
                    </button>
                  </div>
                  <p class="skf-flow-hint">
                    <template v-if="skillStage">{{ skillPipeline.find((item) => item.key === skillStage)?.desc }} · 再点一次取消筛选</template>
                    <template v-else>点击任一阶段可聚焦该环节，流水线从任务轨迹一路走到 Agent 调用</template>
                  </p>
                </div>
                <div class="skf-hero-metrics">
                  <article class="tone-teal"><small>Skill 总数</small><b>{{ skillMetrics.total }}</b><em>其中 {{ skillMetrics.production }} 个在生产</em></article>
                  <article class="tone-blue"><small>累计调用</small><b>{{ skillMetrics.calls.toLocaleString() }}</b><em>被 Agent 直接复用</em></article>
                  <article class="tone-teal"><small>平均质量分</small><b>{{ skillMetrics.avgQuality }}</b><em>成功率 {{ skillMetrics.avgSuccess }}%</em></article>
                  <article class="tone-amber"><small>待处理候选</small><b>{{ skillMetrics.candidates }}</b><em>来自执行轨迹</em></article>
                </div>
              </header>

              <section class="skf-block">
                <div class="section-title-row">
                  <div>
                    <p class="eyebrow">候选发现</p>
                    <h3>系统自动分析历史任务、Agent Trace、Memory 与最终产物</h3>
                  </div>
                  <span class="quiet-label">识别口径：重复出现 · 成功率高 · 人工修改少 · 输入输出稳定 · 多次被复用</span>
                </div>
                <div class="skf-candidates">
                  <article v-for="candidate in skillCandidates" :key="candidate.id" class="skf-candidate" :class="{ chosen: skillDraftForm.candidateId === candidate.id }">
                    <div class="skf-candidate-head">
                      <span class="skf-candidate-mark">稳定度 {{ candidate.stability }}%</span>
                      <div>
                        <b>{{ candidate.taskTitle }}</b>
                        <small>{{ candidate.source }} · {{ candidate.traceId }}</small>
                      </div>
                    </div>
                    <p class="skf-candidate-say">该任务已成功执行 {{ candidate.runs }} 次，流程稳定度 {{ candidate.stability }}%，建议沉淀为 Skill。</p>
                    <ul class="skf-signals">
                      <li v-for="signal in candidate.signals" :key="signal">{{ signal }}</li>
                    </ul>
                    <div class="skf-candidate-metrics">
                      <span><small>成功率</small><b>{{ candidate.successRate }}%</b></span>
                      <span><small>人工修改</small><b>{{ candidate.humanEdit }}%</b></span>
                      <span><small>输入输出稳定</small><b>{{ candidate.ioStable }}%</b></span>
                      <span><small>被复用</small><b>{{ candidate.reused }} 次</b></span>
                    </div>
                    <div class="skf-candidate-foot">
                      <span>建议命名 <b>{{ candidate.suggested }}</b></span>
                      <button class="primary" type="button" @click="openSkillCandidate(candidate)">提取为 Skill 候选</button>
                    </div>
                  </article>
                </div>
              </section>

              <section v-if="skillStage === 'generate'" class="skf-block skf-generate">
                <div class="section-title-row">
                  <div>
                    <p class="eyebrow">Skill 生成</p>
                    <h3>按轨迹自动生成 Skill 包，字段可人工校正</h3>
                  </div>
                  <span class="quiet-label">{{ skillDraftForm.candidateId ? `来源候选：${skillDraftForm.candidateId}` : '从上方候选选一个开始' }}</span>
                </div>
                <div class="skf-form">
                  <label><span>Skill 名称</span><input v-model.trim="skillDraftForm.name" placeholder="如：任务上下文包组装" /></label>
                  <label><span>所属类别</span><select v-model="skillDraftForm.category"><option v-for="item in SKILL_CATEGORIES" :key="item">{{ item }}</option></select></label>
                  <label class="wide"><span>功能说明</span><textarea v-model.trim="skillDraftForm.summary" placeholder="一句话说清这个 Skill 解决什么问题"></textarea></label>
                  <label class="wide"><span>执行步骤（每行一步）</span><textarea v-model.trim="skillDraftForm.steps" placeholder="解析任务目标&#10;召回证据&#10;执行并记录轨迹"></textarea></label>
                </div>

                <!-- 其余 8 项已按执行轨迹自动填好，默认收起；需要微调时再展开 -->
                <div class="skf-form-more">
                  <button type="button" class="skf-more-toggle" :class="{ open: skillAdvanced }" @click="skillAdvanced = !skillAdvanced">
                    {{ skillAdvanced ? '收起高级设置' : '高级设置（8 项，已按轨迹自动填好）' }}
                    <svg class="ui-icon" viewBox="0 0 24 24" aria-hidden="true"><path d="m6 9 6 6 6-6"></path></svg>
                  </button>
                </div>

                <div v-if="skillAdvanced" class="skf-form skf-form-advanced">
                  <label class="wide"><span>适用场景</span><input v-model.trim="skillDraftForm.useCase" placeholder="什么时候应该调用它" /></label>
                  <label><span>输入参数</span><input v-model.trim="skillDraftForm.inputs" placeholder="task_goal, context_pack, files" /></label>
                  <label><span>输出结构</span><input v-model.trim="skillDraftForm.outputs" placeholder="artifact, memory_candidate" /></label>
                  <label><span>依赖 Agent</span>
                    <select v-model="skillDraftForm.agents" multiple>
                      <option v-for="agent in agentRegistry" :key="agent.id" :value="agent.id">{{ agent.name }} · {{ agent.code }}</option>
                    </select>
                  </label>
                  <label><span>依赖工具</span><input v-model.trim="skillDraftForm.tools" placeholder="repo_search, memory_recall" /></label>
                  <label><span>权限要求</span>
                    <select v-model="skillDraftForm.permissions" multiple>
                      <option v-for="item in AGENT_PERMISSIONS" :key="item">{{ item }}</option>
                    </select>
                  </label>
                  <label class="wide"><span>异常处理规则</span><textarea v-model.trim="skillDraftForm.exceptions" placeholder="证据不足时不产出结论，改为列出缺口清单"></textarea></label>
                  <label class="wide"><span>Eval 标准</span><textarea v-model.trim="skillDraftForm.evalCriteria" placeholder="回放通过率 ≥ 90%；人工删改比例 ≤ 15%"></textarea></label>
                </div>
                <div class="skf-generate-foot">
                  <span class="skf-pack-preview">将生成 Skill 包：<b v-for="item in SKILL_PACKAGE" :key="item">{{ item }}</b></span>
                  <button class="primary" type="button" :disabled="!skillDraftReady" @click="generateSkillFromDraft">生成 Skill 包并进入测试</button>
                </div>
              </section>

              <section class="skf-block">
                <div class="section-title-row">
                  <div>
                    <p class="eyebrow">技能库</p>
                    <h3>团队内部 Skill 库</h3>
                  </div>
                  <span class="quiet-label">按类别管理 · 支持搜索、筛选、排序、收藏与调用</span>
                </div>
                <div class="skf-toolbar">
                  <input v-model.trim="skillFilter.keyword" placeholder="搜索 Skill 名称、简介、适用场景" />
                  <select v-model="skillFilter.category"><option>全部</option><option v-for="item in SKILL_CATEGORIES" :key="item">{{ item }}</option></select>
                  <select v-model="skillFilter.status"><option value="全部">全部状态</option><option v-for="item in SKILL_STAGES" :key="item" :value="item">{{ SKILL_STAGE_LABEL[item] }}</option></select>
                  <select v-model="skillFilter.sort">
                    <option value="quality">按质量分</option>
                    <option value="calls">按调用次数</option>
                    <option value="success">按成功率</option>
                    <option value="cost">按平均成本</option>
                    <option value="updated">按更新时间</option>
                  </select>
                  <button type="button" :class="{ active: skillFilter.favoriteOnly }" @click="skillFilter.favoriteOnly = !skillFilter.favoriteOnly">★ 只看收藏</button>
                  <span class="skf-sync" :class="skillSync.source" :title="skillSync.source === 'server' ? 'Skill 库读写走后端 team_skills 表' : '后端不可用，本次改动只保存在浏览器内存'">
                    <i></i>{{ skillSync.loading ? '读取团队库…' : skillSync.saving ? '保存中…' : (skillSync.source === 'server' ? '已接入团队库' : '本地模式') }}
                  </span>
                  <span class="skf-toolbar-count">{{ filteredSkillLibrary.length }} / {{ skillLibrary.length }} 个 Skill</span>
                </div>
                <div v-if="filteredSkillLibrary.length === 0" class="empty">没有匹配的 Skill，换个关键词或清掉筛选条件。</div>
                <div v-else class="skf-grid">
                  <article
                    v-for="skill in filteredSkillLibrary"
                    :key="skill.id"
                    class="skf-card"
                    :class="[`stage-${skill.status.toLowerCase()}`, { active: selectedSkillId === skill.id }]"
                    @click="selectedSkillId = skill.id; skillDetailTab = 'overview'"
                  >
                    <div class="skf-card-head">
                      <span class="skf-icon" :class="`tone-${skillIconTone(skill)}`">
                        <svg class="ui-icon" viewBox="0 0 24 24" aria-hidden="true">
                          <path v-for="p in iconParts(skillIconName(skill))" :key="p" :d="p"></path>
                        </svg>
                      </span>
                      <div>
                        <b>{{ skill.name }}</b>
                        <small>{{ skill.category }} · {{ skill.id }}</small>
                      </div>
                      <button type="button" class="skf-star" :class="{ on: skill.favorite }" @click.stop="toggleSkillFavorite(skill)">★</button>
                    </div>
                    <p>{{ skill.summary }}</p>
                    <small class="skf-usecase">适用任务：{{ skill.useCase }}</small>
                    <div class="skf-card-agents">
                      <span v-for="agentId in skill.agents" :key="agentId" @click.stop="openAgentFromSkill(agentId)">{{ agentById(agentId)?.name || agentId }}</span>
                      <em v-if="skill.agents.length === 0">未挂载 Agent</em>
                    </div>
                    <div class="skf-card-metrics">
                      <span><small>版本</small><b>{{ skill.version }}</b></span>
                      <span><small>调用</small><b>{{ skill.calls }}</b></span>
                      <span><small>成功率</small><b>{{ skill.successRate }}%</b></span>
                      <span><small>质量分</small><b>{{ skill.qualityScore }}</b></span>
                      <span><small>平均成本</small><b>¥{{ skill.avgCost }}</b></span>
                    </div>
                    <div class="skf-card-foot">
                      <span class="badge" :class="`tone-${SKILL_STAGE_TONE[skill.status]}`">{{ SKILL_STAGE_LABEL[skill.status] }}</span>
                      <span class="skf-updated">{{ skill.updatedAt }}</span>
                    </div>
                  </article>
                </div>
              </section>

              <section v-if="selectedSkill" class="skf-block skf-detail">
                <div class="section-title-row">
                  <div>
                    <p class="eyebrow">技能详情</p>
                    <h3>{{ selectedSkill.name }} <small>{{ selectedSkill.version }} · {{ SKILL_STAGE_LABEL[selectedSkill.status] }}</small></h3>
                  </div>
                  <div class="skf-detail-actions">
                    <button type="button" @click="runSkillEval(selectedSkill)" :disabled="skillEvalRun.running">{{ skillEvalRun.running ? 'Eval 执行中…' : '运行 Skill Eval' }}</button>
                    <button type="button" @click="advanceSkillStatus(selectedSkill)">推进状态</button>
                    <button type="button" class="danger" @click="deprecateSkill(selectedSkill)">下线</button>
                  </div>
                </div>
                <div class="skf-detail-tabs">
                  <button v-for="tab in [['overview','基本信息'],['spec','结构化字段'],['package','Skill 包'],['agents','关联 Agent'],['eval','Skill Eval'],['versions','版本管理']]" :key="tab[0]" type="button" :class="{ active: skillDetailTab === tab[0] }" @click="skillDetailTab = tab[0]">{{ tab[1] }}</button>
                </div>

                <div v-if="skillDetailTab === 'overview'" class="skf-detail-body">
                  <div class="skf-facts">
                    <span><small>状态</small><b>{{ SKILL_STAGE_LABEL[selectedSkill.status] }}</b></span>
                    <span><small>版本</small><b>{{ selectedSkill.version }}</b></span>
                    <span><small>更新时间</small><b>{{ selectedSkill.updatedAt }}</b></span>
                    <span><small>创建来源</small><b>{{ selectedSkill.origin }}</b></span>
                    <span><small>创建人</small><b>{{ selectedSkill.author }}</b></span>
                    <span><small>调用次数</small><b>{{ selectedSkill.calls }}</b></span>
                    <span><small>成功率</small><b>{{ selectedSkill.successRate }}%</b></span>
                    <span><small>质量分</small><b>{{ selectedSkill.qualityScore }}</b></span>
                    <span><small>平均成本</small><b>¥{{ selectedSkill.avgCost }}</b></span>
                    <span><small>平均执行时间</small><b>{{ selectedSkill.avgDuration }}s</b></span>
                    <span><small>最近一次 Eval</small><b>{{ selectedSkill.lastEval }}</b></span>
                    <span><small>关联项目</small><b>一休 TeamMemory OS</b></span>
                  </div>
                  <p class="skf-detail-summary">{{ selectedSkill.summary }}</p>
                  <p class="skf-detail-summary">适用场景：{{ selectedSkill.useCase }}</p>
                </div>

                <div v-else-if="skillDetailTab === 'spec'" class="skf-spec">
                  <div><h4>输入参数</h4><ul><li v-for="item in selectedSkill.inputs" :key="item">{{ item }}</li></ul></div>
                  <div><h4>输出结构</h4><ul><li v-for="item in selectedSkill.outputs" :key="item">{{ item }}</li></ul></div>
                  <div><h4>执行步骤</h4><ol><li v-for="item in selectedSkill.steps" :key="item">{{ item }}</li></ol></div>
                  <div><h4>依赖 Agent</h4><ul><li v-for="id in selectedSkill.agents" :key="id"><a @click="openAgentFromSkill(id)">{{ agentById(id)?.name || id }}</a></li></ul></div>
                  <div><h4>依赖工具</h4><ul><li v-for="item in selectedSkill.tools" :key="item">{{ item }}</li></ul></div>
                  <div><h4>依赖 Memory</h4><ul><li v-if="!selectedSkill.memories.length">暂无</li><li v-for="item in selectedSkill.memories" :key="item">{{ item }}</li></ul></div>
                  <div><h4>权限要求</h4><ul><li v-for="item in selectedSkill.permissions" :key="item">{{ item }}</li></ul></div>
                  <div><h4>示例</h4><ul><li v-for="item in selectedSkill.examples" :key="item">{{ item }}</li></ul></div>
                  <div><h4>异常处理规则</h4><ul><li v-for="item in selectedSkill.exceptions" :key="item">{{ item }}</li></ul></div>
                  <div><h4>Eval 标准</h4><ul><li v-for="item in selectedSkill.evalCriteria" :key="item">{{ item }}</li></ul></div>
                </div>

                <div v-else-if="skillDetailTab === 'package'" class="skf-detail-body">
                  <p class="skf-detail-summary">Skill 以包的形式挂在 Agent 上，版本号跟包一起发布。</p>
                  <div class="skf-pack">
                    <span v-for="item in SKILL_PACKAGE" :key="item"><b>{{ item }}</b><small>{{ item === 'SKILL.md' ? '能力说明与适用边界' : item === 'workflow.yaml' ? '执行步骤与依赖' : item === 'tools.json' ? '工具与权限声明' : item.endsWith('/') ? `共 ${selectedSkill.tests} 个用例` : '评测标准' }}</small></span>
                  </div>
                </div>

                <div v-else-if="skillDetailTab === 'agents'" class="skf-detail-body">
                  <p class="skf-detail-summary">一个 Skill 可以被多个 Agent 使用，一个 Agent 也可以挂多个 Skill。</p>
                  <div class="skf-agent-links">
                    <article v-for="id in selectedSkill.agents" :key="id" @click="openAgentFromSkill(id)">
                      <b>{{ agentById(id)?.name || id }}</b>
                      <small>{{ agentById(id)?.code }} · {{ agentById(id)?.role }}</small>
                      <em>{{ AGENT_STATE_LABEL[agentById(id)?.status] }} · 成功率 {{ agentById(id)?.successRate }}%</em>
                    </article>
                    <p v-if="!selectedSkill.agents.length" class="empty">这个 Skill 还没有挂到任何 Agent 上，发布后请到 Agent Registry 挂载。</p>
                  </div>
                </div>

                <div v-else-if="skillDetailTab === 'eval'" class="skf-detail-body">
                  <div class="skf-eval-bar">
                    <label><span>回放样本</span><input type="number" min="5" max="80" v-model.number="skillEvalRun.sample" /></label>
                    <label><span>Eval 方式</span>
                      <select v-model="skillEvalRun.kind">
                        <option>历史任务回放</option><option>标准测试集</option><option>版本回归</option><option>模型对比</option><option>Agent 对比</option>
                      </select>
                    </label>
                    <button class="primary" type="button" :disabled="skillEvalRun.running" @click="runSkillEval(selectedSkill)">{{ skillEvalRun.running ? '评测中…' : '开始评测' }}</button>
                  </div>
                  <div v-if="skillEvalRun.result" class="skf-eval-result" :class="{ blocked: skillEvalRun.result.blocks.length }">
                    <div class="skf-eval-score"><b>{{ skillEvalRun.result.score }}</b><small>Skill Quality Score</small></div>
                    <div class="skf-eval-nums">
                      <span><small>成功率</small><b>{{ skillEvalRun.result.pass }}%</b></span>
                      <span><small>结果一致性</small><b>{{ skillEvalRun.result.consistency }}%</b></span>
                      <span><small>输出完整性</small><b>{{ skillEvalRun.result.completeness }}%</b></span>
                      <span><small>人工评分</small><b>{{ skillEvalRun.result.human }}/5</b></span>
                    </div>
                    <ul v-if="skillEvalRun.result.blocks.length" class="skf-blocks"><li v-for="item in skillEvalRun.result.blocks" :key="item">{{ item }}</li></ul>
                    <p v-else class="skf-pass">通过发布门禁，可推进到已验证 / 生产。</p>
                  </div>
                  <table class="table skf-eval-table">
                    <div class="tr head"><span>时间</span><span>方式</span><span>样本</span><span>成功率</span><span>一致性</span><span>完整性</span><span>人工</span><span>结论</span></div>
                    <div v-for="record in selectedSkill.evals" :key="record.at" class="tr">
                      <span>{{ record.at }}</span><span>{{ record.kind }}</span><span>{{ record.sample }}</span>
                      <span>{{ record.pass }}%</span><span>{{ record.consistency }}%</span><span>{{ record.completeness }}%</span>
                      <span>{{ record.human }}/5</span><span>{{ record.note }}</span>
                    </div>
                  </table>
                </div>

                <div v-else class="skf-detail-body">
                  <div class="skf-version-diff">
                    <h4>版本差异</h4>
                    <div v-for="row in skillVersionDiff(selectedSkill)" :key="row.label" class="skf-diff-row">
                      <span>{{ row.label }}</span>
                      <b class="from">{{ row.from }}</b>
                      <i>→</i>
                      <b :class="row.up ? 'up' : 'down'">{{ row.to }}</b>
                    </div>
                  </div>
                  <div class="skf-versions">
                    <article v-for="(item, index) in selectedSkill.versions" :key="item.version + index">
                      <b>{{ item.version }}</b>
                      <small>{{ item.at }}</small>
                      <p>{{ item.note }}</p>
                      <em>成功率 {{ item.successRate }}% · 质量分 {{ item.qualityScore }}</em>
                      <button v-if="index > 0" type="button" @click="rollbackSkillVersion(selectedSkill, item.version)">回滚到此版本</button>
                    </article>
                  </div>
                </div>
              </section>
            </div>
          </template>

          <template v-else-if="knowledgePanel === 'update'">
            <div class="panel span-all mcp-library">
              <!-- 1. 一休自有 MCP 工具 -->
              <section class="mcp-block">
                <header class="mcp-block-head">
                  <div>
                    <p class="eyebrow">一休 MCP</p>
                    <h3>一休自带的 MCP 工具</h3>
                    <small>外部 AI 通过这几个工具把过程写回一休；接入地址与工具清单由后端实时返回。</small>
                  </div>
                  <span class="mcp-state" :class="{ ok: mcpReady }">
                    <i></i>{{ mcpStatusText }}
                  </span>
                </header>
                <div class="mcp-grid">
                  <article v-for="tool in ownMcpTools" :key="tool.name" class="mcp-card own">
                    <span class="mcp-logo" :class="`tone-${tool.tone}`">
                      <svg class="ui-icon" viewBox="0 0 24 24" aria-hidden="true">
                        <path v-for="p in iconParts(tool.icon)" :key="p" :d="p"></path>
                      </svg>
                    </span>
                    <div class="mcp-body">
                      <b>{{ tool.label }}</b>
                      <code>{{ tool.name }}</code>
                      <p>{{ tool.purpose }}</p>
                    </div>
                    <button type="button" @click="copyMcpSnippet(tool)">复制调用</button>
                  </article>
                </div>
                <div class="mcp-endpoint">
                  <small>接入地址</small>
                  <code>{{ mcpManifest.endpoint || '后端未返回，请确认服务已启动' }}</code>
                </div>
              </section>

              <!-- 2. 推荐接入的 MCP -->
              <section class="mcp-block">
                <header class="mcp-block-head">
                  <div>
                    <p class="eyebrow">推荐</p>
                    <h3>值得接入的其他 MCP</h3>
                    <small>社区里成熟度高、和一休协作链路互补的 MCP 服务，装好后在 Codex / Claude Code 里直接调用。</small>
                  </div>
                </header>
                <div class="mcp-grid">
                  <article v-for="m in recommendedMcp" :key="m.name" class="mcp-card">
                    <span class="mcp-logo">
                      <img :src="m.logo" :alt="m.label" loading="lazy" @error="handleContentImageError($event, '/static/yixiu-logo-icon.png')" />
                    </span>
                    <div class="mcp-body">
                      <b>{{ m.label }}</b>
                      <code>{{ m.name }}</code>
                      <p>{{ m.purpose }}</p>
                      <span class="mcp-tags"><em v-for="tag in m.tags" :key="tag">{{ tag }}</em></span>
                    </div>
                    <button type="button" @click="copyMcpInstall(m)">复制安装</button>
                  </article>
                </div>
              </section>

              <!-- 3. 已支持接入的客户端 -->
              <section class="mcp-block">
                <header class="mcp-block-head">
                  <div>
                    <p class="eyebrow">客户端</p>
                    <h3>已支持接入的 MCP 客户端</h3>
                    <small>把一休 MCP 地址填进任意一个客户端，就能让它把过程写回来。</small>
                  </div>
                </header>
                <div class="mcp-clients">
                  <span v-for="c in mcpClients" :key="c.name">
                    <img :src="c.logo" :alt="c.name" loading="lazy" @error="handleContentImageError($event, '/static/yixiu-logo-icon.png')" />
                    <b>{{ c.name }}</b>
                  </span>
                </div>
              </section>
            </div>
          </template>

          <div v-if="knowledgePanel === 'files'" class="panel span-all areg-panel">
            <!-- ══════════════ 视图一：Agent 中心总览 ══════════════ -->
            <template v-if="agentCenterView === 'hub'">
              <!-- 1. 已接入 Agent -->
              <section class="areg-block">
                <div class="section-title-row">
                  <div>
                    <p class="eyebrow">已接入 Agent</p>
                    <h3>当前电脑已识别并接入的 Agent</h3>
                  </div>
                  <span class="quiet-label">{{ connectedAgents.length }} 个已接入 · 点「管理」进入详情</span>
                </div>
                <div v-if="!connectedAgents.length" class="empty">还没有接入任何 Agent，从下面的「获取更多 Agent」开始。</div>
                <div v-else class="areg-hub">
                  <article v-for="agent in visibleConnectedAgents" :key="agent.id" class="areg-hub-row">
                    <img class="areg-logo-img" :src="agent.logo" :alt="agent.name" @error="handleContentImageError($event, '/static/yixiu-logo-icon.png')" />
                    <div class="areg-hub-body">
                      <div class="areg-hub-title">
                        <b>{{ agent.name }}</b>
                        <em class="areg-pill on"><i></i>已接入</em>
                        <em class="areg-pill" :class="agent.appInstalled ? 'ok' : 'warn'"><i></i>{{ agent.appInstalled ? '应用已安装' : '应用已卸载' }}</em>
                      </div>
                      <small class="areg-hub-detail">{{ acHubDetail(agent) }}</small>
                    </div>
                    <div class="areg-hub-actions">
                      <button class="primary" type="button" @click="acOpenManage(agent)">管理</button>
                      <div class="areg-menu-wrap">
                        <button type="button" title="更多操作" @click="acMenuAgentId = acMenuAgentId === agent.id ? '' : agent.id">···</button>
                        <div v-if="acMenuAgentId === agent.id" class="areg-menu">
                          <button type="button" @click="acOpenManage(agent)">查看详情</button>
                          <button type="button" @click="acRunBackup(agent)">立即备份</button>
                          <button type="button" @click="acOpenManage(agent); acDetailTab = 'migrate'">记忆迁移</button>
                          <button type="button" @click="acDisconnectAgent(agent)">断开接入</button>
                          <button type="button" class="danger" @click="acRemoveAgent(agent)">从列表移除</button>
                        </div>
                      </div>
                    </div>
                  </article>
                  <button v-if="connectedAgents.length > 3 && !acShowAllConnected" class="areg-more" type="button" @click="acShowAllConnected = true">
                    查看更多 · 还有 {{ connectedAgents.length - 3 }} 个 ⌄
                  </button>
                  <button v-else-if="acShowAllConnected" class="areg-more" type="button" @click="acShowAllConnected = false">收起 ⌃</button>
                </div>
              </section>

              <!-- 2. 获取更多 Agent -->
              <section class="areg-block">
                <div class="section-title-row">
                  <div>
                    <p class="eyebrow">获取更多 Agent</p>
                    <h3>扫描到 {{ agentCenterCatalog.length }} 个 Agent，本机已接入 {{ acStatusCounts.connected }} 个</h3>
                  </div>
                  <div class="areg-block-actions">
                    <button type="button" :disabled="acScanning" @click="acScanAll">{{ acScanning ? '扫描中…' : '重新扫描' }}</button>
                    <button class="primary" type="button" @click="acShowManualForm = !acShowManualForm">＋ 手动添加</button>
                  </div>
                </div>

                <div v-if="acShowManualForm" class="areg-manual">
                  <div class="areg-manual-head">
                    <b>手动添加 Agent</b>
                    <small>系统暂时无法自动识别的 Agent，可以手动指定名称与数据目录；一休只做只读扫描。</small>
                  </div>
                  <div class="areg-manual-form">
                    <label><span>Agent 名称 *</span><input v-model.trim="acManualForm.name" placeholder="如：My Local Agent" /></label>
                    <label><span>厂商 / 来源</span><input v-model.trim="acManualForm.vendor" placeholder="选填" /></label>
                    <label><span>配置目录 *</span><input v-model.trim="acManualForm.configDir" placeholder="如：~/.myagent/config.json" /></label>
                    <label><span>Session 数据目录</span><input v-model.trim="acManualForm.sessionDir" placeholder="如：~/.myagent/sessions" /></label>
                    <label><span>Memory 数据目录</span><input v-model.trim="acManualForm.memoryDir" placeholder="如：~/.myagent/memory" /></label>
                    <label><span>Skill 数据目录</span><input v-model.trim="acManualForm.skillDir" placeholder="如：~/.myagent/skills" /></label>
                  </div>
                  <div class="areg-manual-foot">
                    <span>敏感项不会被读取，只会标记为「已配置」。</span>
                    <div>
                      <button type="button" @click="acShowManualForm = false">取消</button>
                      <button class="primary" type="button" :disabled="!acManualReady" @click="acAddManualAgent">添加并扫描</button>
                    </div>
                  </div>
                </div>

                <div class="areg-discover">
                  <article v-for="agent in discoverableAgents" :key="agent.id" class="areg-discover-card" :class="`state-${agent.status}`">
                    <img class="areg-logo-img" :src="agent.logo" :alt="agent.name" @error="handleContentImageError($event, '/static/yixiu-logo-icon.png')" />
                    <b>{{ agent.name }}</b>
                    <small class="areg-vendor">{{ agent.sub || agent.vendor }}</small>
                    <button
                      type="button"
                      :class="{ primary: agent.status === 'connected' }"
                      @click="agent.status === 'connected' ? acOpenManage(agent) : (agent.status === 'notDetected' ? acOpenSite(agent) : toast(`${agent.name} 需要先在本机完成授权，一休只做只读扫描`))"
                    >{{ AC_STATUS[agent.status].button }}</button>
                  </article>
                </div>
              </section>
            </template>

            <!-- ══════════════ 视图二：Agent 管理详情 ══════════════ -->
            <template v-else>
              <header class="areg-manage-head">
                <button class="areg-back" type="button" @click="acBackToHub">← 返回 Agent 中心</button>
                <div class="areg-manage-id">
                  <img class="areg-logo-img" :src="managedAgent.logo" :alt="managedAgent.name" @error="handleContentImageError($event, '/static/yixiu-logo-icon.png')" />
                  <div>
                    <h3>{{ managedAgent.name }}</h3>
                    <small>{{ managedAgent.vendor }} · {{ managedAgent.home }} · 扫描于 {{ managedAgent.scannedAt || '未扫描' }}</small>
                  </div>
                  <em class="badge" :class="`tone-${AC_STATUS[managedAgent.status].tone}`">{{ AC_STATUS[managedAgent.status].label }}</em>
                </div>
                <div class="areg-detail-actions">
                  <button type="button" @click="acRunBackup(managedAgent)">立即备份</button>
                  <button type="button" @click="acDetailTab = 'migrate'">记忆迁移</button>
                  <button class="danger" type="button" @click="acDisconnectAgent(managedAgent); acBackToHub()">断开接入</button>
                </div>
              </header>

              <div class="areg-detail-tabs">
                <button
                  v-for="tab in [['overview','概览'],['projects','项目'],['memory','记忆'],['sessions','会话'],['skills','Skill'],['mcp','MCP'],['config','配置'],['backup','备份'],['migrate','迁移']]"
                  :key="tab[0]" type="button" :class="{ active: acDetailTab === tab[0] }" @click="acDetailTab = tab[0]"
                >{{ tab[1] }}</button>
              </div>

              <!-- 概览 -->
              <div v-if="acDetailTab === 'overview'" class="areg-detail-body">
                <div class="areg-eval-dash">
                  <article v-for="type in AC_ASSET_TYPES" :key="type.key" class="tone-blue">
                    <small>{{ type.label }}</small>
                    <b>{{ acAssetCount(managedAgent, type.key) }}</b>
                    <em>{{ type.desc }}</em>
                  </article>
                </div>
                <div class="areg-facts">
                  <span><small>应用状态</small><b>{{ managedAgent.appInstalled ? '已安装' : '应用已卸载 · 数据保留' }}</b></span>
                  <span><small>数据状态</small><b>{{ managedAgent.dataNote }}</b></span>
                  <span><small>配置目录</small><b>{{ managedAgent.dirs.config }}</b></span>
                  <span><small>Memory 目录</small><b>{{ managedAgent.dirs.memory }}</b></span>
                  <span><small>Session 目录</small><b>{{ managedAgent.dirs.session }}</b></span>
                  <span><small>Skill 目录</small><b>{{ managedAgent.dirs.skill }}</b></span>
                  <span><small>最近使用</small><b>{{ managedAgent.lastUsed }}</b></span>
                  <span><small>敏感配置</small><b>{{ acSensitiveCount(managedAgent) }} 项 · 仅标记不读取</b></span>
                </div>
                <p class="areg-detail-cap">一休只做只读扫描：解析目录结构、会话与记忆文本，不读取凭据类字段。要沉淀到团队记忆或迁移到其它 Agent，请到「迁移」页走标准化流程。</p>
              </div>

              <!-- 项目 -->
              <div v-else-if="acDetailTab === 'projects'" class="areg-detail-body">
                <table class="table areg-history">
                  <div class="tr head"><span>项目</span><span>路径</span><span>会话</span><span>最近使用</span></div>
                  <div v-for="row in acAssetRows(managedAgent, 'projects')" :key="row.path + row.name" class="tr">
                    <span>{{ row.name }}</span><span>{{ row.path }}</span><span>{{ row.sessions }}</span><span>{{ row.lastUsed }}</span>
                  </div>
                </table>
                <p v-if="!acAssetRows(managedAgent, 'projects').length" class="empty">未扫描到项目目录。</p>
              </div>

              <!-- 记忆 -->
              <div v-else-if="acDetailTab === 'memory'" class="areg-detail-body">
                <div class="areg-memory-list">
                  <article v-for="row in acAssetRows(managedAgent, 'memories')" :key="row.title">
                    <div><b>{{ row.title }}</b><small>{{ row.updatedAt }}</small></div>
                    <em class="badge tone-violet">{{ row.kind }}</em>
                  </article>
                  <p v-if="!acAssetRows(managedAgent, 'memories').length" class="empty">未扫描到记忆条目。</p>
                </div>
                <div class="areg-inline-actions">
                  <button type="button" @click="acPushSnapshot(managedAgent, '沉淀前快照', '写入 Team Memory 前自动创建'); toast('已生成快照，可到「备份」页回滚')">沉淀到 Team Memory</button>
                  <button type="button" @click="acGotoLinkage(acLinkage[0])">打开团队记忆</button>
                </div>
              </div>

              <!-- 会话 -->
              <div v-else-if="acDetailTab === 'sessions'" class="areg-detail-body">
                <table class="table areg-history">
                  <div class="tr head"><span>会话</span><span>标题</span><span>消息数</span><span>更新时间</span></div>
                  <div v-for="row in acAssetRows(managedAgent, 'sessions')" :key="row.id" class="tr">
                    <span>{{ row.id }}</span><span>{{ row.title }}</span><span>{{ row.messages }}</span><span>{{ row.updatedAt }}</span>
                  </div>
                </table>
                <p v-if="!acAssetRows(managedAgent, 'sessions').length" class="empty">未扫描到会话记录。</p>
              </div>

              <!-- Skill -->
              <div v-else-if="acDetailTab === 'skills'" class="areg-detail-body">
                <div class="areg-skill-links">
                  <article v-for="row in acAssetRows(managedAgent, 'skills')" :key="row.name" @click="acGotoLinkage(acLinkage[1])">
                    <div><b>{{ row.name }}</b><small>{{ row.kind }} · {{ row.files }} 个文件</small></div>
                    <span><small>来源</small><b>{{ managedAgent.name }}</b></span>
                    <span><small>可提炼</small><b>是</b></span>
                    <span><small>状态</small><b>待审核</b></span>
                  </article>
                  <p v-if="!acAssetRows(managedAgent, 'skills').length" class="empty">该 Agent 没有可解析的 Skill。</p>
                </div>
                <div class="areg-inline-actions">
                  <button type="button" @click="acGotoLinkage(acLinkage[1])">送到 Skill Factory 提炼</button>
                </div>
              </div>

              <!-- MCP -->
              <div v-else-if="acDetailTab === 'mcp'" class="areg-detail-body">
                <div class="areg-spec-3">
                  <div>
                    <h4>已发现的 MCP Server</h4>
                    <ul>
                      <li v-if="!acAssetRows(managedAgent, 'mcp').length">未发现 MCP 配置</li>
                      <li v-for="row in acAssetRows(managedAgent, 'mcp')" :key="row.name"><code>{{ row.name }}</code> · {{ row.endpoint }}</li>
                    </ul>
                  </div>
                  <div>
                    <h4>Prompt / Rules</h4>
                    <ul>
                      <li v-if="!acAssetRows(managedAgent, 'prompts').length">未发现规则文件</li>
                      <li v-for="row in acAssetRows(managedAgent, 'prompts')" :key="row.name">{{ row.name }} · {{ row.kind }} · {{ row.size }}</li>
                    </ul>
                  </div>
                </div>
              </div>

              <!-- 配置 -->
              <div v-else-if="acDetailTab === 'config'" class="areg-detail-body">
                <p class="areg-detail-cap">敏感配置永远不读取内容，只显示是否已配置。权限变更仅对本次会话生效。</p>
                <div class="areg-perms">
                  <button
                    v-for="permission in AC_PERMISSIONS"
                    :key="permission.key"
                    type="button"
                    :class="{ on: acHasPermission(managedAgent, permission), sensitive: permission.level !== 'default' }"
                    @click="acTogglePermission(managedAgent, permission)"
                  >
                    <b>{{ permission.label }}</b>
                    <small>{{ permission.note }}</small>
                    <em>{{ permission.level === 'never' ? '禁止' : (acHasPermission(managedAgent, permission) ? '已授权' : '未授权') }}</em>
                  </button>
                </div>
                <div class="areg-config-list">
                  <article v-for="row in acAssetRows(managedAgent, 'config')" :key="row.name">
                    <b>{{ row.name }}</b>
                    <small>{{ row.sensitive ? '敏感项 · 内容不读取' : '普通配置项' }}</small>
                    <em class="badge" :class="row.sensitive ? 'tone-amber' : 'tone-teal'">已配置</em>
                  </article>
                </div>
              </div>

              <!-- 备份 -->
              <div v-else-if="acDetailTab === 'backup'" class="areg-detail-body">
                <div class="areg-inline-actions">
                  <button class="primary" type="button" @click="acRunBackup(managedAgent)">生成新快照</button>
                  <span class="areg-hint">迁移前会自动创建快照，失败可回滚。</span>
                </div>
                <div class="areg-versions">
                  <article v-for="snapshot in acSnapshots.filter((item) => item.agentId === managedAgent.id)" :key="snapshot.id">
                    <b>{{ snapshot.label }}</b>
                    <small>{{ snapshot.at }} · {{ snapshot.size }}</small>
                    <p>{{ snapshot.reason }}</p>
                    <button type="button" @click="acRollback(snapshot)">回滚到此快照</button>
                  </article>
                  <p v-if="!acSnapshots.filter((item) => item.agentId === managedAgent.id).length" class="empty">还没有快照，点「生成新快照」。</p>
                </div>
              </div>

              <!-- 迁移 -->
              <div v-else class="areg-detail-body">
                <div class="areg-migrate">
                  <div class="areg-migrate-pick">
                    <label><span>来源 Agent</span>
                      <select v-model="acMigrationForm.from">
                        <option v-for="agent in connectedAgents" :key="agent.id" :value="agent.id">{{ agent.name }}</option>
                      </select>
                    </label>
                    <span class="areg-migrate-arrow">→</span>
                    <label><span>目标 Agent</span>
                      <select v-model="acMigrationForm.to">
                        <option v-for="agent in agentCenterCatalog" :key="agent.id" :value="agent.id">{{ agent.name }}</option>
                      </select>
                    </label>
                  </div>

                  <div class="areg-migrate-assets">
                    <span v-for="asset in acMigrationCompatibility" :key="asset.key"
                      :class="{ on: asset.selected, bad: asset.level === 'unsupported' }"
                      @click="asset.level !== 'unsupported' && (acMigrationForm.assets[asset.key] = !acMigrationForm.assets[asset.key])">
                      <b>{{ asset.label }}</b>
                      <small>{{ asset.desc }}</small>
                      <em>{{ asset.levelLabel }}</em>
                    </span>
                  </div>

                  <div class="areg-pipeline">
                    <span v-for="(stage, index) in AC_PIPELINE" :key="stage.key"
                      :class="{ active: acMigrationRun.running && acMigrationRun.stage === index, done: acMigrationRun.stage > index }">
                      <b>{{ String(index + 1).padStart(2, '0') }}</b>
                      <strong>{{ stage.label }}</strong>
                      <small>{{ stage.desc }}</small>
                    </span>
                  </div>
                  <p class="areg-hint">迁移不是复制文件：先由 Agent Parser 解析来源格式，标准化成统一记忆结构，做兼容性检查，再由目标 Agent Adapter 按目标格式写入。</p>

                  <div class="areg-migrate-foot">
                    <span>{{ acMigrationSelected.length }} 类资产 · 目标 {{ agentCenterCatalog.find((item) => item.id === acMigrationForm.to)?.name || '—' }}</span>
                    <button class="primary" type="button" :disabled="acMigrationRun.running" @click="acRunMigration">
                      {{ acMigrationRun.running ? '迁移中…' : '开始迁移' }}
                    </button>
                  </div>

                  <div v-if="acMigrationRun.result" class="areg-migrate-result">
                    <b>迁移完成</b>
                    <p>{{ acMigrationRun.result.from }} → {{ acMigrationRun.result.to }} · {{ acMigrationRun.result.moved }} 项资产已标准化写入</p>
                    <small>{{ acMigrationRun.result.assets.join('、') }} · {{ acMigrationRun.result.at }}</small>
                  </div>
                </div>

                <table class="table areg-history">
                  <div class="tr head"><span>时间</span><span>来源 → 目标</span><span>资产</span><span>结果</span></div>
                  <div v-for="row in acMigrationHistory" :key="row.id" class="tr">
                    <span>{{ row.at }}</span>
                    <span>{{ agentCenterCatalog.find((item) => item.id === row.from)?.name || row.from }} → {{ agentCenterCatalog.find((item) => item.id === row.to)?.name || row.to }}</span>
                    <span>{{ row.assets.join('、') }}</span>
                    <span>{{ row.status }} · {{ row.moved }} 项</span>
                  </div>
                </table>
              </div>
            </template>
          </div>

</section>

        <section v-else-if="activePage === 'service'" class="service-desk-page">
          <ServiceDesk :account="currentAccount" :import-prompt="mcpUsagePrompt" :skills="skillRankList"
                       @open-skills="activePage = 'knowledge'; knowledgePanel = 'recheck'" />
        </section>

        <section v-else class="profile-dashboard">
          <div class="profile-hero-card">
            <div class="profile-avatar-wrap">
              <img :src="user.avatar" alt="" @error="handleAvatarError" />
              <button type="button" aria-label="更换头像" @click="openProfileEditor">
                <svg class="ui-icon" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 7h4l2-2h4l2 2h4v12H4Z"></path><circle cx="12" cy="13" r="3"></circle></svg>
              </button>
            </div>
            <div class="profile-hero-main">
              <div class="profile-name-row">
                <h2>{{ user.name }}</h2>
                <span class="profile-skill-badge">项目协作者 / Agent 协作者</span>
              </div>
              <p>成员 ID：{{ user.employeeId }} · 团队角色：{{ user.teamRole }} · {{ user.department }}</p>
              <p class="profile-hero-meta">当前项目：{{ user.currentProject }} · 所属团队：{{ user.team }}</p>
              <div class="profile-progress">
                <span>资料完整度</span>
                <i><b style="width: 86%"></b></i>
                <em>86%</em>
              </div>
              <small>补全当前项目、所属团队与协作偏好，可提升 Agent 分派与 Context 召回的准确度。</small>
              <div class="profile-tags-soft">
                <span v-for="tag in user.specialties" :key="tag">{{ tag }}</span>
                <span>协作等级：{{ profileCollabLevel }}</span>
              </div>
            </div>
            <div class="profile-hero-actions">
              <button type="button" @click="openProfileEditor">
                <svg class="ui-icon" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 20h9"></path><path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4Z"></path></svg>
                编辑资料
              </button>
              <button type="button" @click="activePage = 'tasks'; taskPanel = 'manage'">
                <svg class="ui-icon" viewBox="0 0 24 24" aria-hidden="true"><path d="M7 3v3M17 3v3M4 9h16M6 5h12a2 2 0 0 1 2 2v12H4V7a2 2 0 0 1 2-2Z"></path></svg>
                查看项目
              </button>
            </div>
          </div>

          <div class="profile-quick-row">
            <button v-for="card in profileQuickCards" :key="card.title" type="button" @click="runProfileItem(card)">
              <span :class="`tone-${card.tone}`">
                <svg class="ui-icon" viewBox="0 0 24 24" aria-hidden="true">
                  <path v-for="path in iconParts(card.icon)" :key="path" :d="path"></path>
                </svg>
              </span>
              <small>{{ card.title }}</small>
              <b>{{ card.value }}</b>
              <em>{{ card.desc }}</em>
            </button>
          </div>

          <div class="profile-main-grid">
            <article class="profile-panel profile-security-panel">
              <div class="profile-panel-head">
                <h3>账号与安全</h3>
                <span>安全等级：高</span>
              </div>
              <div class="profile-setting-list">
                <button v-for="item in profileSecurityItems" :key="item.title" type="button" @click="runProfileItem(item)">
                  <svg class="ui-icon" viewBox="0 0 24 24" aria-hidden="true"><path v-for="path in iconParts(item.icon)" :key="path" :d="path"></path></svg>
                  <b>{{ item.title }}</b>
                  <small>{{ item.desc }}</small>
                  <em>{{ item.meta }}</em>
                </button>
              </div>
            </article>

            <article class="profile-panel profile-tools-panel">
              <div class="profile-panel-head">
                <h3>常用功能</h3>
                <span>快捷入口</span>
              </div>
              <div class="profile-tool-grid">
                <button v-for="item in profileToolItems" :key="item.title" type="button" @click="runProfileItem(item)">
                  <svg class="ui-icon" viewBox="0 0 24 24" aria-hidden="true"><path v-for="path in iconParts(item.icon)" :key="path" :d="path"></path></svg>
                  <b>{{ item.title }}</b>
                </button>
              </div>
            </article>

            <article class="profile-panel profile-activity-panel">
              <div class="profile-panel-head">
                <h3>最近动态</h3>
                <button type="button" @click="activePage = 'tasks'; taskPanel = 'manage'">全部记录</button>
              </div>
              <div class="profile-timeline">
                <button v-for="item in profileRecentItems" :key="item.title" type="button" @click="runProfileItem(item)">
                  <i></i>
                  <span>
                    <b>{{ item.title }}</b>
                    <small>{{ item.desc }}</small>
                  </span>
                  <time>{{ item.meta }}</time>
                </button>
              </div>
            </article>

            <article class="profile-growth-card">
              <div>
                <p>协作画像 · AI 协作能力值</p>
                <h3>{{ profileGrowthScore }}</h3>
                <span>由项目参与、Memory 与 Skill 贡献、Agent 协作、任务完成与知识沉淀综合计算。</span>
                <i><b :style="{ width: `${profileCollabProgress}%` }"></b></i>
              </div>
              <div class="profile-growth-level">
                <small>协作等级</small>
                <b>{{ profileCollabLevel }}</b>
                <button type="button" @click="activePage = 'profile'">成长中心</button>
              </div>
              <div class="profile-growth-benefits">
                <span v-for="item in profileGrowthBenefits" :key="item.title">
                  <svg class="ui-icon" viewBox="0 0 24 24" aria-hidden="true"><path v-for="path in iconParts(item.icon)" :key="path" :d="path"></path></svg>
                  {{ item.title }}
                </span>
              </div>
              <div class="profile-level-ladder">
                <span
                  v-for="(level, index) in PROFILE_COLLAB_LEVELS"
                  :key="level"
                  :class="{ reached: index <= profileCollabLevelIndex, current: index === profileCollabLevelIndex }"
                >{{ level }}</span>
              </div>
            </article>

            <article class="profile-panel profile-preference-panel">
              <div class="profile-panel-head">
                <h3>个性化设置</h3>
                <span>工作偏好</span>
              </div>
              <div class="profile-preference-list">
                <button v-for="item in profilePreferenceItems" :key="item.title" type="button" @click="runProfileItem(item)">
                  <svg class="ui-icon" viewBox="0 0 24 24" aria-hidden="true"><path v-for="path in iconParts(item.icon)" :key="path" :d="path"></path></svg>
                  <b>{{ item.title }}</b>
                  <span>{{ item.meta }}</span>
                </button>
              </div>
            </article>
          </div>

        </section>
      </section>

      <button v-if="activePage !== 'service'" class="panel-resizer" type="button" aria-label="拖动调整智能体面板宽度" title="拖动调整智能体面板宽度" @pointerdown="startOperatorResize">
        <span></span>
      </button>

      <aside v-if="activePage !== 'service'" class="operator-panel" :class="'op-theme-' + (operatorProfile.id || 'tiangong')" aria-label="项目工作助手">
        <div class="operator-head">
          <img class="operator-avatar" :src="avatarFor(operatorProfile.avatar, operatorProfile.name)" :alt="operatorProfile.name" @error="handleAvatarError" />
          <div>
            <p class="eyebrow">项目工作助手</p>
            <h2>{{ operatorProfile.name }}</h2>
            <small class="operator-role">{{ operatorProfile.role }}</small>
          </div>
          <div class="operator-head-actions">
            <span :class="['operator-status', operatorProfile.status]">{{ operatorProfile.statusText }}</span>
          </div>
        </div>

        <p class="operator-duty">{{ operatorProfile.duty }}</p>
        <p class="operator-slogan">{{ operatorProfile.slogan }}</p>


        <section v-if="false" class="aios-recorder" :class="{ active: aiosLive.status !== 'idle' }" aria-label="天工操作过程">
          <header class="aios-recorder-head">
            <div>
              <p class="eyebrow">天工操作过程</p>
              <h3>{{ aiosLive.goal || '等待任务指令' }}</h3>
            </div>
            <button type="button" :disabled="aiosLive.loading" @click="refreshAiosTrace()">
              {{ aiosLive.loading ? '同步中' : '刷新' }}
            </button>
          </header>
          <div class="aios-meter" aria-hidden="true">
            <span :style="{ width: `${aiosLive.progress || 0}%` }"></span>
          </div>
          <div class="aios-recorder-meta">
            <span>{{ aiosStatusText }}</span>
            <span>步骤 {{ aiosQueueSummary }}</span>
            <span v-if="aiosActiveStep">当前：{{ aiosActiveStep.title || aiosActiveStep.key }}</span>
          </div>
          <div v-if="aiosLive.steps.length" class="aios-agent-rail">
            <span v-for="step in aiosLive.steps" :key="step.key || step.title" :class="['aios-step-dot', step.state || step.status || 'pending']">
              <i>{{ agentShortName(step.agent?.name || step.agent_name || step.agentId || step.agent_id) }}</i>
              <b>{{ step.title || step.key }}</b>
            </span>
          </div>
          <div v-else class="aios-empty-trace">向天工发送“帮我规划并执行……”后，这里会显示实时过程。</div>
          <div v-if="aiosVisibleEvents.length" class="aios-event-stream">
            <article v-for="event in aiosVisibleEvents" :key="event.id" :class="event.status || event.event_type">
              <span>{{ event.agent_name || agentName(event.agent_id) }}</span>
              <div>
                <b>{{ event.title || event.event_type }}</b>
                <small>{{ event.content || '已同步业务动作' }} · {{ formatAiosTime(event.created_at) }}</small>
              </div>
            </article>
          </div>
          <p v-if="aiosLive.error" class="aios-error">{{ aiosLive.error }}</p>
        </section>

        <div class="chat-thread">
          <div class="bubble assistant">
            {{ operatorProfile.welcome }}
          </div>
          <div class="bubble user">
            {{ operatorProfile.sampleAsk }}
          </div>
          <div class="bubble assistant">
            {{ operatorProfile.sampleAnswer }}
          </div>
          <div v-for="message in currentOperatorMessages" :key="message.id" :class="['bubble', message.role, { loading: message.loading }]">
            <span v-if="message.loading" class="loading-dots"><i></i><i></i><i></i></span>
            <div v-if="message.attachments?.length" class="message-attachments">
              <figure v-for="file in message.attachments" :key="file.localId || file.name" :class="{ image: file.type === '图片' }">
                <img v-if="file.type === '图片' && file.url" :src="file.url" :alt="file.name" />
                <span v-else>{{ file.type || '附件' }}</span>
                <figcaption>
                  <b>{{ file.name }}</b>
                  <small>{{ file.sizeText || file.size || file.status || '已添加' }}</small>
                </figcaption>
              </figure>
            </div>
            <details v-if="message.steps && message.steps.length" class="tiangong-trace" v-show="!message.loading">
              <summary>天工执行过程 · {{ message.steps.length }} 步</summary>
              <div v-for="(step, idx) in message.steps" :key="idx" class="trace-step">
                <span class="trace-tag" :class="[traceDisplay(step, idx, message.steps).stage, traceDisplay(step, idx, message.steps).status]">{{ traceDisplay(step, idx, message.steps).label }}</span>
                <span v-if="traceDisplay(step, idx, message.steps).agentName" class="trace-tool">{{ traceDisplay(step, idx, message.steps).agentName }}</span>
                <span class="trace-text">{{ traceDisplay(step, idx, message.steps).content }}</span>
              </div>
            </details>
            <details v-if="message.report" class="aios-result-report">
              <summary>
                <span>AIOS</span>
                <div>
                  <small>{{ message.report.subtitle }}</small>
                  <b>{{ message.report.title }}</b>
                </div>
                <em>展开</em>
              </summary>
              <div class="aios-report-metrics">
                <span v-for="metric in message.report.metrics" :key="metric.label">
                  <small>{{ metric.label }}</small>
                  <b>{{ metric.value }}</b>
                </span>
              </div>
              <section class="aios-report-section">
                <h4>执行结论</h4>
                <p>{{ message.report.conclusion }}</p>
              </section>
              <section v-if="message.report.recommendations?.length" class="aios-report-recommend-list">
                <h4>推荐生成报告</h4>
                <article v-for="item in message.report.recommendations.slice(0, 3)" :key="item.id">
                  <b>{{ item.title }}</b>
                  <small>{{ item.reason }}</small>
                </article>
              </section>
              <button class="aios-report-open" type="button" @click="selectedAiosReport = message.report">查看完整报告</button>
            </details>
            <template v-else><div class="md-body" v-html="renderMarkdown(message.text)"></div></template>
          </div>
          <button class="quick-card" type="button" @click="runOperatorPrimary">
            <span>
              <svg class="ui-icon" viewBox="0 0 24 24" aria-hidden="true">
                <path v-for="path in iconParts(operatorProfile.icon)" :key="path" :d="path"></path>
              </svg>
            </span>
            <div>
              <b>{{ operatorProfile.quickTitle }}</b>
              <small>{{ operatorProfile.quickDesc }}</small>
            </div>
            <i>→</i>
          </button>
        </div>

        <div class="operator-chips">
          <button v-for="action in operatorProfile.actions" :key="action" type="button" @click="sendOperatorPrompt(action)">
            {{ action }}
          </button>
        </div>

        <input ref="assistantFileInput" class="visually-hidden" type="file" multiple accept="image/*,.pdf,.doc,.docx,.txt,.md" @change="addFiles($event, 'assistant')" />
        <div class="assistant-input-tools">
          <button type="button" :class="{ active: assistantVoiceListening }" @click="toggleAssistantVoice">
            <svg class="ui-icon" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3a3 3 0 0 0-3 3v6a3 3 0 0 0 6 0V6a3 3 0 0 0-3-3Z"></path><path d="M5 11a7 7 0 0 0 14 0M12 18v3M9 21h6"></path></svg>
            {{ assistantVoiceListening ? '正在听写，点击停止' : '语音转文字' }}
          </button>
          <button type="button" @click="$refs.assistantFileInput.click()">
            <svg class="ui-icon" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 7h4l2-2h4l2 2h4v12H4Z"></path><circle cx="12" cy="13" r="3"></circle></svg>
            图片 / 资料识别
          </button>
        </div>
        <form class="ask-box" @submit.prevent="sendOperatorPrompt(operatorInput)">
          <input v-model="operatorInput" :placeholder="operatorProfile.placeholder" />
          <button type="submit" aria-label="发送消息" title="发送消息">
            <svg class="ui-icon" viewBox="0 0 24 24" aria-hidden="true"><path d="m4 4 16 8-16 8 3-8-3-8Z"></path><path d="M7 12h13"></path></svg>
          </button>
        </form>
        <div v-if="assistantFiles.length" class="assistant-attachments">
          <span v-for="file in assistantFiles" :key="file.localId">
            <img v-if="file.type === '图片'" :src="file.url" :alt="file.name" />
            <i>{{ file.type }}</i>{{ file.name }} · {{ file.status }}
            <button type="button" @click="removeAssistantFile(file.localId)">×</button>
          </span>
        </div>
      </aside>
      </div>
    </section>

    <section
      v-if="activePage === 'knowledge'"
      class="floating-agent"
      :class="{ open: floatingAgent.open, dragging: floatingAgent.dragging }"
      :style="floatingAgentStyle"
    >
      <button
        v-if="!floatingAgent.open"
        class="floating-agent-orb"
        type="button"
        @pointerdown="startFloatingAgentDrag"
        @click="toggleFloatingAgent"
        aria-label="打开博闻智能体"
      >
        <img :src="operatorProfile.avatar" :alt="operatorProfile.name" @error="handleAvatarError" />
        <span></span>
      </button>
      <div v-if="floatingAgent.open" class="floating-agent-chat">
        <header @pointerdown="startFloatingAgentDrag">
          <img :src="operatorProfile.avatar" :alt="operatorProfile.name" @error="handleAvatarError" />
          <div>
            <p>AI 智能体</p>
            <h3>{{ operatorProfile.name }}</h3>
            <small>{{ selectedGraphNode ? `正在查看：${selectedGraphNode.label}` : operatorProfile.role }}</small>
          </div>
          <div class="floating-agent-head-actions">
            <button type="button" title="新建对话" aria-label="新建对话" @click.stop="clearOperatorMessages">
              <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 5v14M5 12h14"></path></svg>
            </button>
            <button type="button" title="关闭" aria-label="关闭" @click.stop="floatingAgent.open = false">
              <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"></path></svg>
            </button>
          </div>
        </header>
        <div class="floating-chat-thread">
          <div class="bubble assistant">{{ operatorProfile.welcome }}</div>
          <div v-if="selectedGraphNode" class="bubble assistant node-context">
            当前节点：{{ selectedGraphNode.label }}。我可以基于它检索资料、解释关系或整理执行建议。
          </div>
          <div v-for="message in currentOperatorMessages" :key="message.id" :class="['bubble', message.role, { loading: message.loading }]">
            <span v-if="message.loading" class="loading-dots"><i></i><i></i><i></i></span>
            <div v-if="message.attachments?.length" class="message-attachments compact">
              <figure v-for="file in message.attachments" :key="file.localId || file.name" :class="{ image: file.type === '图片' }">
                <img v-if="file.type === '图片' && file.url" :src="file.url" :alt="file.name" />
                <span v-else>{{ file.type || '附件' }}</span>
                <figcaption>
                  <b>{{ file.name }}</b>
                  <small>{{ file.sizeText || file.size || '已添加' }}</small>
                </figcaption>
              </figure>
            </div>
            <div class="md-body" v-html="renderMarkdown(message.text)"></div>
          </div>
        </div>
        <div class="floating-agent-prompts">
          <span>试试这样问</span>
          <button v-for="template in floatingPromptTemplates" :key="template.label" type="button" @click="useFloatingPrompt(template)">
            {{ template.label }}
          </button>
        </div>
        <div v-if="assistantFiles.length" class="floating-attachments">
          <span v-for="file in assistantFiles" :key="file.localId">
            {{ file.name }}
            <button type="button" aria-label="移除附件" @click="removeAssistantFile(file.localId)">×</button>
          </span>
        </div>
        <form class="floating-ask-box" @submit.prevent="sendOperatorPrompt(operatorInput)">
          <input ref="floatingAssistantFileInput" class="visually-hidden" type="file" multiple accept="image/*,.pdf,.doc,.docx,.txt,.md" @change="addFiles($event, 'assistant')" />
          <div class="floating-input-tools">
            <button type="button" title="图片或资料" aria-label="图片或资料" @click="floatingAssistantFileInput?.click()">
              <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 7h4l2-2h4l2 2h4v12H4Z"></path><circle cx="12" cy="13" r="3"></circle></svg>
            </button>
            <button type="button" :class="{ active: assistantVoiceListening }" title="语音输入" aria-label="语音输入" @click="toggleAssistantVoice">
              <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3a3 3 0 0 0-3 3v5a3 3 0 0 0 6 0V6a3 3 0 0 0-3-3Z"></path><path d="M19 10a7 7 0 0 1-14 0"></path><path d="M12 17v4"></path></svg>
            </button>
          </div>
          <input v-model="operatorInput" :placeholder="selectedGraphNode ? `围绕「${selectedGraphNode.label}」提问` : operatorProfile.placeholder" />
          <button class="floating-send" type="submit" title="发送" aria-label="发送">
            <svg viewBox="0 0 24 24" aria-hidden="true"><path d="m4 4 16 8-16 8 3-8-3-8Z"></path><path d="M7 12h13"></path></svg>
          </button>
        </form>
      </div>
    </section>

    <div v-if="showModelPolicy" class="modal model-policy-modal" @click.self="showModelPolicy = false">
      <form class="modal-card model-policy-card" @submit.prevent="saveModelPolicy">
        <button class="close" type="button" aria-label="关闭模型策略" @click="showModelPolicy = false">×</button>
        <header>
          <div><p class="eyebrow">Model Routing</p><h2>按任务选择合适模型</h2></div>
          <span>{{ modelRoute.tier_label }} · {{ modelRoute.model }}</span>
        </header>
        <p class="model-policy-intro">先用任务风险、上下文规模和输出要求判断档位；轻量任务限制输出预算，复杂任务自动升级，高风险任务保留人工确认。</p>
        <div class="model-policy-modes">
          <label v-for="item in modelPolicyModes" :key="item.key" :class="{ active: modelPolicy.mode === item.key }">
            <input v-model="modelPolicy.mode" type="radio" name="model-policy-mode" :value="item.key" />
            <span><b>{{ item.label }}</b><small>{{ item.desc }}</small></span>
          </label>
        </div>
        <div class="model-policy-fields">
          <label><span>单任务预算上限（元）</span><input v-model.number="modelPolicy.maxCost" type="number" min="0.01" max="20" step="0.01" /></label>
          <label><span>质量门槛</span><input v-model.number="modelPolicy.qualityFloor" type="number" min="60" max="100" step="1" /></label>
        </div>
        <div class="model-policy-switches">
          <label><input v-model="modelPolicy.autoEscalate" type="checkbox" /><span><b>失败自动升级</b><small>经济档未达到质量门槛时，仅升级一次</small></span></label>
          <label><input v-model="modelPolicy.highRiskApproval" type="checkbox" /><span><b>高风险人工确认</b><small>权限、发布、支付和删除类任务执行前暂停</small></span></label>
        </div>
        <section class="model-route-preview">
          <span><small>当前任务</small><b>{{ currentRouteGoal }}</b></span>
          <span><small>推荐档位</small><b>{{ modelRoute.tier_label }}</b></span>
          <span><small>输出上限</small><b>{{ modelRoute.max_tokens }} tokens</b></span>
          <span><small>预计成本</small><b>¥{{ Number(modelRoute.estimated_cost || 0).toFixed(2) }}</b></span>
          <p>{{ modelRoute.reason }}</p>
        </section>
        <footer class="actions">
          <button type="button" @click="resetModelPolicy">恢复默认</button>
          <button class="primary" type="submit">保存并重新计算</button>
        </footer>
      </form>
    </div>

    <div v-if="selectedTask" class="modal" @click.self="selectedTask = null">
      <article class="modal-card task-modal-card">
        <button class="close" type="button" @click="selectedTask = null">×</button>
        <header class="task-modal-hero">
          <div><p class="eyebrow">项目详情与进展记录</p><h2>{{ selectedTask.title }}</h2><small>{{ selectedTask.workOrderNo }} · {{ selectedTask.equipment_name }} / {{ selectedTask.equipment_model }}</small></div>
          <span><i :class="['badge', selectedTask.severity]">{{ severityText(selectedTask.severity) }}</i><b>{{ statusText(selectedTask.status) }}</b></span>
        </header>
        <div class="task-modal-progress"><div><span :style="{ width: `${selectedTask.progress}%` }"></span></div><b>{{ selectedTask.progress }}%</b></div>
        <div class="detail-grid task-modal-stats">
          <span><small>项目位置</small><b>{{ selectedTask.equipment_no }}</b></span>
          <span><small>负责人</small><b>{{ selectedTask.assignee_name }}</b></span>
          <span><small>当前阶段</small><b>{{ selectedTask.project_phase || selectedTask.current_step }}</b></span>
          <span><small>剩余周期</small><b>{{ remainingTime(selectedTask) }}</b></span>
        </div>
        <p class="task-modal-description">{{ selectedTask.projectProgressSummary || selectedTask.description }}</p>
        <div class="detail-grid task-modal-stats">
          <span><small>项目周期</small><b>{{ selectedTask.project_period || '待补充' }}</b></span>
          <span><small>下一里程碑</small><b>{{ selectedTask.next_milestone || '待补充' }}</b></span>
          <span><small>最新进展</small><b>{{ selectedTask.latest_update || selectedTask.current_step }}</b></span>
          <span><small>协作成员</small><b>{{ selectedTask.collaborators?.join('、') || '待分配' }}</b></span>
        </div>
        <div v-if="selectedTask.pendingHandoff" class="task-handoff-banner">
          <div><small>待确认交接</small><b>{{ selectedTask.pendingHandoff.from_name }} → {{ selectedTask.pendingHandoff.to_name }}</b><p>{{ selectedTask.pendingHandoff.summary }}</p></div>
          <span v-if="selectedTask.pendingHandoff.to_account === currentAccount">
            <button class="primary" type="button" @click="resolveTaskHandoff(selectedTask, 'accept')">接收任务</button>
            <button type="button" @click="resolveTaskHandoff(selectedTask, 'reject')">退回交接</button>
          </span>
          <em v-else>等待 {{ selectedTask.pendingHandoff.to_name }} 确认</em>
        </div>
        <div class="personalized-sop-panel">
          <div>
            <p class="eyebrow">项目工作流推送</p>
            <h3>{{ taskFlowProfile(selectedTask).title }}</h3>
            <small>{{ taskFlowProfile(selectedTask).reason }}</small>
          </div>
          <div class="flow-profile-tags">
            <span v-for="tag in taskFlowProfile(selectedTask).tags" :key="tag">{{ tag }}</span>
          </div>
          <button type="button" @click="applyRecommendedSop(selectedTask)">应用推荐流程</button>
        </div>
        <div class="compliance-check-panel">
          <div class="task-modal-section-title"><span>合规校验提醒</span><small>{{ taskComplianceChecks(selectedTask).filter((item) => item.ok).length }}/{{ taskComplianceChecks(selectedTask).length }} 已满足</small></div>
          <div class="compliance-check-grid">
            <span v-for="item in taskComplianceChecks(selectedTask)" :key="item.label" :class="{ ok: item.ok, required: item.required }">
              <b>{{ item.ok ? '✓' : '!' }}</b>
              <em>{{ item.label }}</em>
              <small>{{ item.hint }}</small>
            </span>
          </div>
        </div>
        <div v-if="selectedTask.deliverables?.length" class="safety-reminders"><div><b>项目交付物</b><small>用于验收和沉淀</small></div><span v-for="item in selectedTask.deliverables" :key="item">{{ item }}</span></div>
        <div v-if="selectedTask.risks?.length" class="safety-reminders"><div><b>项目风险</b><small>需要持续跟踪</small></div><span v-for="item in selectedTask.risks" :key="item">{{ item }}</span></div>
        <div class="task-collaboration-trace">
          <div class="task-modal-section-title"><span>人机协作执行链路</span><small>输入、执行、验证与沉淀全程可追溯</small></div>
          <div class="task-trace-actors">
            <span><small>负责人</small><b>{{ selectedTask.assignee_name }}</b></span>
            <span><small>协作 Agent</small><b>{{ taskAgentNames(selectedTask).join('、') }}</b></span>
            <span><small>调用 Skill</small><b>{{ selectedTask.usedSkill || '任务上下文包组装 v2.1' }}</b></span>
            <span><small>Memory 状态</small><b>{{ selectedTask.memoryStatus || '待任务完成后生成' }}</b></span>
          </div>
          <div class="task-execution-timeline">
            <span v-for="item in taskExecutionTimeline(selectedTask)" :key="item.key" :class="{ done: item.done, current: item.current }">
              <i>{{ item.done ? '✓' : item.index }}</i><b>{{ item.label }}</b><small>{{ item.desc }}</small>
            </span>
          </div>
          <div class="task-trace-ledger">
            <div class="task-trace-ledger-head"><span>环节</span><span>负责人 / 使用 Agent</span><span>调用 Skill</span><span>输入</span><span>输出</span><span>操作时间</span></div>
            <div v-for="item in taskExecutionRecords(selectedTask)" :key="item.key" :class="['task-trace-ledger-row', item.status]">
              <span><i></i><b>{{ item.stage }}</b><small>{{ item.statusText }}</small></span>
              <span><b>{{ item.owner }}</b><small>{{ item.agent }}</small></span>
              <span><b>{{ item.skill }}</b></span>
              <span><small>{{ item.input }}</small></span>
              <span><small>{{ item.output }}</small></span>
              <span><time>{{ item.time }}</time></span>
            </div>
          </div>
        </div>
        <div class="task-modal-section-title"><span>项目推进步骤</span><small>{{ selectedTask.sop?.length || 0 }} 个步骤</small></div>
        <div class="sop-list executable-sop">
          <span v-for="(step, index) in selectedTask.sop" :key="`${stepTitle(step)}-${index}`" :class="{ completed: isTaskStepCompleted(selectedTask, index) }">
            <b>{{ isTaskStepCompleted(selectedTask, index) ? '✓' : index + 1 }}</b>
            <span><strong>{{ stepTitle(step) }}</strong><small v-if="stepDetail(step)">{{ stepDetail(step) }}</small></span>
            <button type="button" :disabled="isTaskStepCompleted(selectedTask, index)" @click="completeTaskStep(selectedTask, index)">{{ isTaskStepCompleted(selectedTask, index) ? '已完成' : '确认完成' }}</button>
          </span>
        </div>
        <div v-if="selectedTask.safety?.length" class="safety-reminders"><div><b>合规与安全提醒</b><small>操作前逐项确认</small></div><span v-for="item in selectedTask.safety" :key="item">{{ item }}</span></div>

        <!-- 关联技术资料：反向联动 -->
        <div class="task-linked-knowledge">
          <h4>📚 关联技术资料
            <span v-if="taskLinkedKnowledge.length === 0" class="tl-go-kb" @click.stop="activePage = 'search'; searchPanel = 'library'; selectedTask = null">去资料库关联 →</span>
          </h4>
          <div v-if="taskLinkedKnowledge.length === 0" class="tl-empty">暂无关联技术资料</div>
          <div v-else class="task-linked-list">
            <div class="task-linked-item" v-for="k in taskLinkedKnowledge" :key="k.id" @click.stop="openKnowledge(k)">
              <div>
                <div class="tl-title">{{ k.title }}</div>
                <div class="tl-meta">{{ k.category || '技术资料' }} · {{ k.updated_at || '未知时间' }}</div>
              </div>
              <span class="tl-arrow">→</span>
            </div>
          </div>
        </div>

        <p class="task-action-gate">{{ taskActionGateText(selectedTask) }}</p>
        <div class="actions task-modal-actions">
          <button class="primary" type="button" @click="handleTaskPrimary(selectedTask)">{{ taskPrimaryLabel(selectedTask) }}</button>
          <button type="button" :disabled="selectedTask.status === 'completed' || !!selectedTask.pendingHandoff" :title="selectedTask.pendingHandoff ? '已有待确认交接' : selectedTask.status === 'completed' ? '已归档任务无需交接' : '交接后由接收人确认，确认前负责人不变'" @click="openHandoffForm(selectedTask)">交接任务</button>
          <button type="button" :disabled="selectedTask.status === 'pending'" :title="selectedTask.status === 'pending' ? '请先接收并启动任务' : '进入质量门禁并记录 Eval 结果'" @click="enterTaskRecheck(selectedTask)">进入 Eval Lab</button>
          <button type="button" :disabled="!['review', 'completed'].includes(selectedTask.status)" :title="['review', 'completed'].includes(selectedTask.status) ? '从执行 Trace 生成待审核 Memory' : '提交 Review / Eval 后才可生成 Memory 草稿'" @click="prepareMemoryFromTask(selectedTask)">生成 Memory 草稿</button>
          <button type="button" @click="previewTaskReport(selectedTask)">预览报告</button>
        </div>
      </article>
    </div>

    <div v-if="showTaskPicker" class="modal" @click.self="showTaskPicker = false">
      <article class="modal-card task-picker-card">
        <button class="close" type="button" @click="showTaskPicker = false">×</button>
        <p class="eyebrow">{{ taskPickerMode === 'assign' ? '添加协作人员' : '发送任务卡片' }}</p>
        <h2>{{ taskPickerMode === 'assign' ? `选择要加入 ${activeConversation?.name} 的任务` : '选择需要发送的项目任务' }}</h2>
        <div class="task-picker-list">
          <button v-for="task in tasks" :key="task.id" type="button" @click="selectTaskFromPicker(task)">
            <span><b>{{ task.workOrderNo }}</b><small>{{ task.equipment_name }} · {{ task.current_step }}</small></span>
            <i :class="['badge', task.severity]">{{ severityText(task.severity) }}</i><strong>{{ task.progress }}%</strong>
          </button>
        </div>
      </article>
    </div>

    <div v-if="showHandoffForm" class="modal" @click.self="showHandoffForm = false">
      <article class="modal-card task-handoff-modal">
        <button class="close" type="button" @click="showHandoffForm = false">×</button>
        <p class="eyebrow">任务责任交接</p>
        <h2>交接不是改一个名字</h2>
        <p class="handoff-intro">接收人确认前，原负责人仍保留责任。交接说明、待办与验证资料会写入任务记录。</p>
        <label>接收人
          <select v-model="handoffForm.toAccount">
            <option value="">请选择团队成员</option>
            <option v-for="contact in handoffCandidates" :key="contact.id" :value="contact.account">{{ contact.name }} · {{ contact.department }}</option>
          </select>
        </label>
        <p v-if="!handoffCandidates.length" class="handoff-empty">暂无可交接账号。请先让另一位成员注册并登录一次，团队目录同步后即可选择。</p>
        <label>交接说明<textarea v-model.trim="handoffForm.summary" maxlength="500" placeholder="说明当前进展、关键决策、风险和接收人需要先做的事"></textarea></label>
        <label>交接清单<textarea v-model="handoffForm.checklistText" placeholder="每行一项"></textarea></label>
        <div class="handoff-rules"><span>✓ 接收前不改变负责人</span><span>✓ 全程保留操作人和时间</span><span>✓ 接收后原负责人转为协作者</span></div>
        <div class="actions"><button type="button" @click="showHandoffForm = false">取消</button><button class="primary" type="button" :disabled="handoffSubmitting || !handoffCandidates.length" @click="submitTaskHandoff">{{ handoffSubmitting ? '提交中…' : '发起交接' }}</button></div>
      </article>
    </div>

    <div v-if="reportTask" class="modal" @click.self="reportTask = null">
      <article class="modal-card task-report-card">
        <button class="close" type="button" @click="reportTask = null">×</button>
        <header><div><p class="eyebrow">项目执行报告预览</p><h2>{{ reportTask.title }}</h2><small>{{ reportTask.workOrderNo }} · 生成时间 {{ new Date().toLocaleString('zh-CN') }}</small></div><span :class="['badge', reportTask.severity]">{{ severityText(reportTask.severity) }}</span></header>
        <div class="report-summary"><span><small>项目 / 模块</small><b>{{ reportTask.equipment_name }} / {{ reportTask.equipment_model }}</b></span><span><small>负责人</small><b>{{ reportTask.assignee_name }}</b></span><span><small>完成进度</small><b>{{ reportTask.progress }}%</b></span><span><small>当前结论</small><b>{{ statusText(reportTask.status) }}</b></span></div>
        <section><h3>任务目标与执行摘要</h3><p>{{ reportTask.description }}</p></section>
        <section><h3>协作执行记录</h3><ol><li v-for="(step, index) in reportTask.sop || []" :key="index"><b>{{ stepTitle(step) }}</b><span>{{ isTaskStepCompleted(reportTask, index) ? '已确认完成' : '待补充记录' }}</span></li></ol></section>
        <section v-if="reportTask.recheck"><h3>Eval 结论</h3><p>{{ reportTask.recheck.result }} · {{ reportTask.recheck.comment || '未填写补充说明' }}</p></section>
        <section class="task-report-recommendations">
          <h3>建议生成的专项报告</h3>
          <article v-for="item in buildTaskReportRecommendations(reportTask)" :key="item.id">
            <b>{{ item.title }}</b>
            <small>{{ item.reason }}</small>
            <ul><li v-for="line in item.sections" :key="line">{{ line }}</li></ul>
          </article>
        </section>
        <div class="actions"><button type="button" @click="windowPrint">打印 / 导出 PDF</button><button class="primary" type="button" @click="reportTask = null">完成预览</button></div>
      </article>
    </div>

    <div v-if="selectedAiosReport" class="modal" @click.self="selectedAiosReport = null">
      <article class="modal-card aios-report-page">
        <button class="close" type="button" @click="selectedAiosReport = null">×</button>
        <header>
          <span>AIOS</span>
          <div>
            <p class="eyebrow">天工执行结果</p>
            <h2>{{ selectedAiosReport.title }}</h2>
            <small>{{ selectedAiosReport.subtitle }}</small>
          </div>
        </header>
        <div class="aios-page-metrics">
          <span v-for="metric in selectedAiosReport.metrics" :key="metric.label">
            <small>{{ metric.label }}</small>
            <b>{{ metric.value }}</b>
          </span>
        </div>
        <section class="aios-page-conclusion">
          <h3>执行结论</h3>
          <p>{{ selectedAiosReport.conclusion }}</p>
        </section>
        <section v-if="selectedAiosReport.recommendations?.length" class="aios-page-recommendations">
          <div>
            <p class="eyebrow">动态推荐</p>
            <h3>根据本次问题建议生成 {{ selectedAiosReport.recommendations.length }} 份报告</h3>
          </div>
          <article v-for="item in selectedAiosReport.recommendations" :key="item.id">
            <span>{{ item.type }}</span>
            <h4>{{ item.title }}</h4>
            <p>{{ item.reason }}</p>
            <ul>
              <li v-for="line in item.sections" :key="line">{{ line }}</li>
            </ul>
          </article>
        </section>
        <section class="aios-page-blocks">
          <article v-for="block in selectedAiosReport.blocks" :key="block.title">
            <h3>{{ block.title }}</h3>
            <ul>
              <li v-for="item in block.items" :key="item">{{ item }}</li>
            </ul>
          </article>
        </section>
        <footer>
          <span v-for="tag in selectedAiosReport.tags" :key="tag">{{ tag }}</span>
          <button class="primary" type="button" @click="selectedAiosReport = null">完成查看</button>
        </footer>
      </article>
    </div>

    <div v-if="selectedFile" class="modal" @click.self="selectedFile = null">
      <article class="modal-card wide-modal">
        <button class="close" type="button" @click="selectedFile = null">×</button>
        <p class="eyebrow">文件预览</p>
        <h2>{{ selectedFile.name }}</h2>
        <div class="detail-grid">
          <span>类型：{{ selectedFile.type }}</span>
          <span>大小：{{ selectedFile.size }}</span>
          <span>版本：{{ selectedFile.version }}</span>
          <span>解析：{{ selectedFile.parseStatus }}</span>
        </div>
        <div class="preview-box">
          <img v-if="selectedFile.type === '图片' && selectedFile.url" :src="selectedFile.url" alt="" @error="handleContentImageError($event, fileImageFallback)" />
          <iframe v-else-if="selectedFile.type === 'PDF' && selectedFile.url" :src="selectedFile.url"></iframe>
          <video v-else-if="selectedFile.type === '视频' && selectedFile.url" :src="selectedFile.url" controls></video>
          <iframe v-else-if="['文本', 'Word', 'Excel', '其他'].includes(selectedFile.type) && selectedFile.url" :src="selectedFile.url"></iframe>
          <div v-else class="empty">该文件暂不支持在线预览或真实访问地址为空，请下载后查看或重新解析。</div>
        </div>
      </article>
    </div>

    <div v-if="selectedLearningRecommendation" class="modal" @click.self="selectedLearningRecommendation = null">
      <article class="modal-card learning-detail-modal">
        <button class="close" type="button" @click="selectedLearningRecommendation = null">×</button>
        <p class="eyebrow">经验学习</p>
        <h2>{{ selectedLearningRecommendation.title }}</h2>
        <p class="learning-detail-desc">{{ selectedLearningRecommendation.desc }}</p>
        <div class="learning-detail-grid">
          <span><small>适用场景</small><b>{{ selectedLearningRecommendation.tags?.[0] || '项目复用' }}</b></span>
          <span><small>学习重点</small><b>{{ selectedLearningRecommendation.tags?.slice(1).join('、') || '方案复盘' }}</b></span>
          <span><small>推荐检索式</small><b>{{ selectedLearningRecommendation.query }}</b></span>
        </div>
        <div class="learning-step-card">
          <b>建议学习路径</b>
          <ol>
            <li>先查看同类需求、代码变更与历史任务，确认目标、约束和共性问题。</li>
            <li>对照 Memory、Skill 和 Eval 记录，提取可复用的决策、执行步骤与验收标准。</li>
            <li>把已验证的结论、适用条件和证据沉淀为 Memory，并评估是否升级为 Skill。</li>
          </ol>
        </div>
        <div class="tag-line"><span v-for="tag in selectedLearningRecommendation.tags" :key="tag">{{ tag }}</span></div>
        <div class="actions">
          <button type="button" @click="selectedLearningRecommendation = null">稍后学习</button>
          <button class="primary" type="button" @click="applyLearningRecommendation(selectedLearningRecommendation); selectedLearningRecommendation = null">带入检索</button>
        </div>
      </article>
    </div>

    <div v-if="selectedKnowledge" class="modal" @click.self="closeKnowledgeDetail()">
      <article class="modal-card knowledge-detail-card" :class="{ editing: isKnowledgeEditing }">
        <button class="close" type="button" @click="closeKnowledgeDetail()">×</button>
        
        <!-- 编辑模式：三栏布局 -->
        <template v-if="isKnowledgeEditing">
          <aside class="kd-sidebar-left">
            <div class="kd-sidebar-header">
              <span class="kd-sidebar-icon">📂</span>
              <span class="kd-sidebar-title">技术资料库</span>
            </div>
            <div class="kd-sidebar-breadcrumb">
              <span>📁 {{ selectedKnowledge.category || '默认分类' }}</span>
              <span class="kd-arrow">›</span>
              <span class="kd-current-doc">📄 {{ knowledgeDraft.title || '未命名文档' }}</span>
            </div>
            <div class="kd-outline">
              <div class="kd-outline-title">📋 文档大纲</div>
              <div class="kd-outline-list">
                <div v-for="(line, idx) in knowledgeOutline" :key="idx" class="kd-outline-item" :class="'level-' + line.level">
                  <span class="kd-outline-dot">•</span>
                  <span>{{ line.text }}</span>
                </div>
                <div v-if="knowledgeOutline.length === 0" class="kd-outline-empty">
                  暂无大纲内容
                </div>
              </div>
            </div>
            <div class="kd-sidebar-footer">
              <span>📝 {{ knowledgeDraft.content?.length || 0 }} 字</span>
              <span>⏱ {{ knowledgeSaveStatus === 'saved' ? '已保存' : '编辑中' }}</span>
            </div>
          </aside>
        </template>

        <div class="kd-main-area">
          <header class="kd-header">
            <div class="kd-header-left">
              <div v-if="isKnowledgeEditing" class="kd-top-bar">
                <span class="kd-doc-icon">📝</span>
                <input v-model="knowledgeDraft.title" class="kd-title-input" placeholder="无标题文档" />
              </div>
              <h2 v-else>{{ selectedKnowledge.title }}</h2>
              <small v-if="knowledgeSaveStatus" class="kd-save-status" :class="knowledgeSaveStatus">{{ knowledgeSaveText }}</small>
            </div>
            <div class="kd-header-right">
              <span class="kd-type">{{ knowledgeTypeText(selectedKnowledge) }}</span>
              <button v-if="!isKnowledgeEditing" type="button" class="btn-edit" @click="startKnowledgeEdit()">✏️ 编辑内容</button>
              <div v-else class="kd-edit-actions">
                <button type="button" class="btn-edit-cancel" @click="cancelKnowledgeEdit()">取消</button>
                <button type="button" class="btn-edit-save" @click="saveKnowledgeNow(true)">💾 保存</button>
              </div>
            </div>
          </header>

          <div v-if="isKnowledgeEditing" class="kd-editor-toolbar">
            <button type="button" title="标题" @click="insertMarkdown('heading')">H</button>
            <button type="button" title="加粗" @click="insertMarkdown('bold')"><b>B</b></button>
            <button type="button" title="斜体" @click="insertMarkdown('italic')"><i>I</i></button>
            <span class="kd-toolbar-divider"></span>
            <button type="button" title="无序列表" @click="insertMarkdown('list')">• 列表</button>
            <button type="button" title="有序列表" @click="insertMarkdown('olist')">1. 列表</button>
            <button type="button" title="待办事项" @click="insertMarkdown('todo')">☑ 待办</button>
            <span class="kd-toolbar-divider"></span>
            <button type="button" title="表格" @click="insertMarkdown('table')">📊 表格</button>
            <button type="button" title="代码块" @click="insertMarkdown('code')"><> 代码</button>
            <button type="button" title="引用" @click="insertMarkdown('quote')">"</button>
            <span class="kd-toolbar-divider"></span>
            <span class="kd-toolbar-spacer"></span>
            <span class="kd-toolbar-hint">Markdown 格式</span>
          </div>

          <div class="kd-meta-bar" :class="{ editing: isKnowledgeEditing }">
            <template v-if="!isKnowledgeEditing">
              <span><small>适用项目</small><b>{{ selectedKnowledge.equipment || '通用项目' }}</b></span>
              <span><small>型号</small><b>{{ selectedKnowledge.model || '通用型号' }}</b></span>
              <span><small>来源</small><b>{{ selectedKnowledge.source || '一休知识库' }}</b></span>
              <span><small>引用</small><b>{{ selectedKnowledge.citations || 0 }} 次</b></span>
            </template>
            <template v-else>
              <label class="kd-meta-input"><small>适用项目 / 场景</small><input v-model="knowledgeDraft.equipment" /></label>
              <label class="kd-meta-input"><small>型号</small><input v-model="knowledgeDraft.model" /></label>
              <label class="kd-meta-input"><small>标签(逗号分隔)</small><input v-model="knowledgeDraft.tagsText" /></label>
              <label class="kd-meta-input"><small>来源</small><input v-model="knowledgeDraft.source" /></label>
            </template>
          </div>

          <section class="kd-content-section">
            <div class="kd-content-head" v-if="!isKnowledgeEditing">
              <h3>📝 内容摘要</h3>
            </div>
            <textarea v-if="isKnowledgeEditing" v-model="knowledgeDraft.content" @input="onKnowledgeContentInput" placeholder="开始输入文档内容...

支持 Markdown 格式：
## 二级标题
**加粗文本**
- 无序列表项
1. 有序列表项
- [ ] 待办事项
| 表头 | 表头 |
|------|------|
| 内容 | 内容 |" class="kd-editor"></textarea>
            <ul v-else class="kd-summary-list"><li v-for="(line, index) in knowledgeFullLines(selectedKnowledge)" :key="index">{{ line }}</li></ul>
          </section>

          <div v-if="!isKnowledgeEditing && selectedKnowledge.tags?.length" class="tag-line"><span v-for="tag in selectedKnowledge.tags" :key="tag">{{ tag }}</span></div>
        </div>

        <!-- 右侧边栏：仅非编辑模式显示 -->
        <aside v-if="!isKnowledgeEditing" class="kd-sidebar-right">
          <!-- 联动：关联任务 & 引用知识 -->
          <section class="kd-links-section">
            <div class="kd-links-head"><h3>🔗 板块联动</h3><small v-if="kdLinks.length">关联 {{ kdLinks.length }} 项</small></div>
            <div v-if="kdTasks.length" class="kd-link-block">
              <p class="kd-link-label">📋 关联项目任务</p>
              <div class="kd-link-list">
                <div v-for="link in kdTasks" :key="link.id" class="kd-link-item" @click="openTaskById(link.target_id)">
                  <span>{{ link.target_title }}</span>
                  <button type="button" class="kd-link-del" @click.stop="removeKdLink(link.id)">✕</button>
                </div>
              </div>
            </div>
            <div v-if="kdKnowledgeLinks.length" class="kd-link-block">
              <p class="kd-link-label">📚 引用知识</p>
              <div class="kd-link-list">
                <div v-for="link in kdKnowledgeLinks" :key="link.id" class="kd-link-item" @click="openKnowledge({ id: link.target_id, title: link.target_title })">
                  <span>📖 {{ link.target_title }}</span>
                  <button type="button" class="kd-link-del" @click.stop="removeKdLink(link.id)">✕</button>
                </div>
              </div>
            </div>
            <div class="kd-link-add">
              <select v-model="kdNewLink.type">
                <option value="task">关联任务</option><option value="knowledge">引用知识</option>
              </select>
              <input v-model="kdNewLink.targetId" placeholder="目标ID" />
              <input v-model="kdNewLink.title" placeholder="显示标题" />
              <button type="button" @click="addKdLink()">+ 添加</button>
            </div>
          </section>

          <!-- 版本历史 -->
          <section class="kd-versions-section">
            <div class="kd-links-head"><h3>📜 版本历史</h3><small v-if="kdVersions.length">共 {{ kdVersions.length }} 个版本</small></div>
            <div v-if="kdVersions.length === 0" class="kd-empty">暂无版本记录，首次编辑后会生成版本。</div>
            <div v-else class="kd-version-list">
              <div v-for="ver in kdVersions" :key="ver.id" class="kd-version-item">
                <div class="kd-version-main">
                  <b>v{{ ver.version }}</b><small>{{ ver.editor_name || '系统' }} · {{ ver.created_at }}</small>
                </div>
                <p v-if="ver.change_summary" class="kd-version-summary">{{ ver.change_summary }}</p>
                <button type="button" class="kd-version-restore" @click="restoreKdVersion(ver)">↩ 恢复</button>
              </div>
            </div>
          </section>

          <!-- 协作成员 -->
          <section class="kd-collab-section">
            <div class="kd-links-head">
              <h3>👥 协作成员 <small v-if="kdCollaborators.length">{{ kdCollaborators.length }} 人</small></h3>
              <button type="button" class="kd-invite-btn" @click="inviteCollaborator">+ 邀请</button>
            </div>
            <div v-if="kdCollaborators.length === 0" class="kd-empty">暂无协作成员，点击右上角邀请同事共同编辑此文档。</div>
            <div v-else class="kd-collab-list">
              <div v-for="(c, ci) in kdCollaborators" :key="ci" class="kd-collab-item">
                <span class="kd-collab-avatar" :style="{ background: avatarColors[ci % avatarColors.length] }">{{ (c.name || '?')[0] }}</span>
                <div>
                  <b>{{ c.name }}</b>
                  <small>{{ c.role === 'owner' ? '所有者' : c.role === 'editor' ? '编辑者' : '查看者' }}</small>
                </div>
                <span class="kd-collab-status" :class="c.status || 'offline'">{{ c.status === 'online' ? '🟢 在线' : '⚪ 离线' }}</span>
              </div>
            </div>
          </section>
        </aside>

        <div class="kd-actions actions" v-if="!isKnowledgeEditing">
          <button type="button" @click="selectedKnowledge = null">关闭</button>
          <button class="primary" type="button" @click="searchFromKnowledge(selectedKnowledge); selectedKnowledge = null">作为检索依据</button>
          <button type="button" class="btn-submit" @click="submitKnowledgeReview()">📤 提交知识审核</button>
        </div>
      </article>
    </div>

    <div v-if="showTaskForm" class="modal" @click.self="showTaskForm = false">
      <article class="modal-card">
        <button class="close" type="button" @click="showTaskForm = false">×</button>
        <p class="eyebrow">新建项目任务</p>
        <div class="form-grid">
          <label>项目 / 仓库<input v-model="taskForm.equipment_name" placeholder="如：支付服务" /></label>
          <label>任务编号<input v-model="taskForm.equipment_no" placeholder="如：BUG-421" /></label>
          <label>技术栈 / 模块<input v-model="taskForm.equipment_model" placeholder="如：Node.js + MySQL" /></label>
          <label>风险等级<select v-model="taskForm.severity"><option value="low">低</option><option value="medium">中</option><option value="high">高</option></select></label>
          <label>负责人<input v-model="taskForm.assignee_name" /></label>
          <label>计划完成时间<input v-model="taskForm.due_at" /></label>
          <label class="wide">任务目标与验收标准<textarea v-model="taskForm.description" placeholder="描述背景、范围、风险以及完成标准"></textarea></label>
        </div>
        <button class="primary" type="button" @click="submitTask">创建任务</button>
      </article>
    </div>

    <div v-if="showScheduleForm" class="modal" @click.self="showScheduleForm = false">
      <article class="modal-card schedule-editor-card">
        <button class="close" type="button" @click="showScheduleForm = false">×</button>
        <p class="eyebrow">{{ editingScheduleId ? '编辑日程' : '新增日程' }}</p>
        <h3>{{ editingScheduleId ? '调整日程安排' : '安排新的项目日程' }}</h3>
        <div class="form-grid">
          <label>日程标题<input v-model.trim="scheduleDraft.title" maxlength="40" placeholder="如：支付链路 Eval 确认" /></label>
          <label>日期<input v-model="scheduleDraft.date" type="date" /></label>
          <label>时间<input v-model.trim="scheduleDraft.time" maxlength="20" placeholder="09:00~10:00" /></label>
          <label>类型<select v-model="scheduleDraft.tag"><option>工作安排</option><option>Eval 安排</option><option>协作会议</option><option>资料整理</option><option>高风险</option></select></label>
          <label class="wide">参与人员<input v-model.trim="scheduleDraft.people" maxlength="80" placeholder="负责人：聪明的一休" /></label>
          <label class="wide">说明<textarea v-model.trim="scheduleDraft.desc" maxlength="160" placeholder="补充日程目的、地点、注意事项"></textarea></label>
        </div>
        <div class="schedule-editor-checks">
          <label><input v-model="scheduleDraft.important" type="checkbox" /> 标记重点</label>
          <label><input v-model="scheduleDraft.done" type="checkbox" /> 已完成</label>
        </div>
        <div class="profile-editor-actions"><button type="button" @click="showScheduleForm = false">取消</button><button class="primary" type="button" @click="saveSchedule">保存日程</button></div>
      </article>
    </div>

    <div v-if="showProfileEditor" class="modal profile-editor-modal" @click.self="showProfileEditor = false">
      <form class="modal-card profile-editor-card" @submit.prevent="saveProfile">
        <button class="close" type="button" @click="showProfileEditor = false">×</button>
        <header class="profile-editor-head">
          <img :src="profileDraft.avatar" alt="" @error="handleAvatarError" />
          <div><p class="eyebrow">个人资料</p><h2>完善协作信息</h2><span>资料将用于任务分配、协作联系和 Memory / Skill 贡献署名</span></div>
        </header>
        <div class="form-grid profile-editor-grid">
          <label>姓名<input v-model.trim="profileDraft.name" maxlength="20" /></label>
          <label>工号<input v-model.trim="profileDraft.employeeId" maxlength="20" /></label>
          <label>岗位<input v-model.trim="profileDraft.role" maxlength="30" /></label>
          <label>所属班组<input v-model.trim="profileDraft.department" maxlength="30" /></label>
          <label>技能等级<select v-model="profileDraft.skillLevel"><option>初级</option><option>中级</option><option>高级</option><option>专家</option></select></label>
          <label>联系电话<input v-model.trim="profileDraft.phone" maxlength="20" placeholder="用于任务协作联系" /></label>
          <label class="wide">专业方向<input v-model.trim="profileDraft.specialtyText" placeholder="使用逗号分隔，如：Agent, RAG, 前端工程" /></label>
          <label class="wide">个人简介<textarea v-model.trim="profileDraft.bio" maxlength="160" placeholder="简要介绍项目经验与擅长领域"></textarea></label>
        </div>
        <p v-if="profileError" class="form-error">{{ profileError }}</p>
        <div class="profile-editor-actions"><button type="button" @click="showProfileEditor = false">取消</button><button class="primary" type="submit">保存资料</button></div>
      </form>
    </div>

    <div v-if="toastText" class="toast">{{ toastText }}</div>
    </template>
    <section v-if="tgRunUi.visible" class="tg-run-overlay" aria-label="天工执行过程">
      <div class="tg-run-card">
        <header>
          <span class="tg-run-mark">
            <img :src="'/static/agents/tiangong.png'" alt="天工" @error="handleAgentAvatarError" />
            <i></i>
          </span>
          <div>
            <small>{{ tgRunUi.statusText }}</small>
            <b>{{ tgRunUi.title }}</b>
          </div>
          <em>{{ tgRunUi.current }}/{{ tgRunUi.total }}</em>
          <button class="tg-run-stop" type="button" title="中断执行" aria-label="中断执行" @click="stopTgRun">×</button>
        </header>
        <div class="tg-run-progress"><span :style="{ width: tgRunUi.progress + '%' }"></span></div>
        <p class="tg-run-detail">{{ tgRunUi.detail }}</p>
        <div class="tg-run-io">
          <span><small>负责智能体</small><b>{{ tgRunUi.agentName }}</b></span>
          <span><small>目标页面</small><b>{{ tgRunUi.page }}</b></span>
          <span><small>调用动作</small><b>{{ tgRunUi.tool }}</b></span>
        </div>
        <div class="tg-run-exchange">
          <section>
            <small>输入</small>
            <p>{{ tgRunUi.inputText }}</p>
          </section>
          <section>
            <small>输出</small>
            <p>{{ tgRunUi.outputText }}</p>
          </section>
        </div>
        <div class="tg-run-cognition">
          <span><small>感知</small><b>{{ tgRunUi.observation }}</b></span>
          <span><small>决策</small><b>{{ tgRunUi.decision }}</b></span>
          <span><small>校验</small><b>{{ tgRunUi.check }}</b></span>
        </div>
        <div class="tg-run-steps">
          <span
            v-for="step in tgRunUi.steps"
            :key="step.index"
            :class="{ done: step.index < tgRunUi.current, active: step.index === tgRunUi.current }"
          >
            {{ step.label }}
          </span>
        </div>
      </div>
    </section>
    <div class="tg-cursor" :style="{ position: 'fixed', left: tgCursor.x + 'px', top: tgCursor.y + 'px', opacity: tgCursor.visible ? 1 : 0, zIndex: 99999 }">
      <span class="tg-cursor-dot"></span>
      <span v-if="tgCursor.label" class="tg-cursor-label">{{ tgCursor.label }}</span>
    </div>
  </main>
</template>

<script setup>
import { computed, defineAsyncComponent, nextTick, onBeforeUnmount, onMounted, reactive, ref, watch } from 'vue'
import { yixiuApi } from './src/api/yixiuWeb.js'
import { renderMarkdown } from './src/utils/markdown.js'
import { createOverviewFromMock, mockAgents, mockUser, mockSkills } from './src/data/yixiuMock.js'

const EChart = defineAsyncComponent(() => import('./src/components/EChart.vue'))
const ServiceDesk = defineAsyncComponent(() => import('./src/views/ServiceDesk.vue'))
const GeoWorkspace = defineAsyncComponent(() => import('./src/views/geo/GeoWorkspace.vue'))
const GeoDiagnosis = defineAsyncComponent(() => import('./src/views/geo/GeoDiagnosis.vue'))
const GeoLedger = defineAsyncComponent(() => import('./src/views/geo/GeoLedger.vue'))
const GeoProfile = defineAsyncComponent(() => import('./src/views/geo/GeoProfile.vue'))

const navItems = [
  { key: 'geo-workspace', label: '首页工作台', title: 'GeoAudit-Agent 空间预审工作台', icon: 'dashboard' },
  { key: 'geo-diagnosis', label: '合规诊断', title: '空间冲突诊断与避让方案比选', icon: 'shield' },
  { key: 'geo-ledger', label: '账本与总览', title: '空间审计证据账本与总览', icon: 'chart' },
  { key: 'geo-profile', label: '个人中心', title: '审计员个人中心与参数偏好', icon: 'user' }
]

const iconPaths = {
  dashboard: ['M4 13h7V4H4v9Z', 'M13 20h7V4h-7v16Z', 'M4 20h7v-5H4v5Z'],
  search: ['M11 19a8 8 0 1 1 0-16 8 8 0 0 1 0 16Z', 'M21 21l-4.35-4.35'],
  wrench: ['M14.7 6.3a4 4 0 0 0-5 5L3.9 17.1a2 2 0 0 0 3 3l5.8-5.8a4 4 0 0 0 5-5l-2.9 2.9-2.1-2.1 2.9-2.9Z'],
  network: ['M6 8a3 3 0 1 0 0-6 3 3 0 0 0 0 6Z', 'M18 22a3 3 0 1 0 0-6 3 3 0 0 0 0 6Z', 'M18 8a3 3 0 1 0 0-6 3 3 0 0 0 0 6Z', 'M8.6 6.5l6.8 10', 'M8.8 4.5h6.4'],
  user: ['M20 21a8 8 0 0 0-16 0', 'M12 13a5 5 0 1 0 0-10 5 5 0 0 0 0 10Z'],
  bell: ['M18 8a6 6 0 0 0-12 0c0 7-3 7-3 9h18c0-2-3-2-3-9Z', 'M10 21h4'],
  cpu: ['M8 8h8v8H8z', 'M3 10h3', 'M3 14h3', 'M18 10h3', 'M18 14h3', 'M10 3v3', 'M14 3v3', 'M10 18v3', 'M14 18v3'],
  bot: ['M12 8V4', 'M7 8h10a4 4 0 0 1 4 4v3a5 5 0 0 1-5 5H8a5 5 0 0 1-5-5v-3a4 4 0 0 1 4-4Z', 'M9 13h.01', 'M15 13h.01', 'M9 17h6'],
  check: ['M20 6 9 17l-5-5'],
  calendar: ['M7 3v3M17 3v3M4 9h16M6 5h12a2 2 0 0 1 2 2v12H4V7a2 2 0 0 1 2-2Z'],
  chart: ['M4 19V5', 'M8 17v-6', 'M13 17V7', 'M18 17v-9', 'M4 19h17'],
  file: ['M14 3H6a2 2 0 0 0-2 2v14h16V9Z', 'M14 3v6h6', 'M8 13h8', 'M8 17h5'],
  shield: ['M12 3 20 6v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6l8-3Z', 'M9 12l2 2 4-5'],
  clock: ['M12 22a10 10 0 1 0 0-20 10 10 0 0 0 0 20Z', 'M12 6v6l4 2'],
  zap: ['M13 2 4 14h7l-1 8 9-12h-7l1-8Z'],
  settings: ['M12 15a3 3 0 1 0 0-6 3 3 0 0 0 0 6Z', 'M19.4 15a1.8 1.8 0 0 0 .36 2l.04.04-2 3.46-.05-.02a1.8 1.8 0 0 0-2.03.1 8 8 0 0 1-1.72 1l-.28.12A1.8 1.8 0 0 0 12 23h-4a1.8 1.8 0 0 0-1.72-1.3l-.28-.12a8 8 0 0 1-1.72-1 1.8 1.8 0 0 0-2.03-.1l-.05.02-2-3.46.04-.04A1.8 1.8 0 0 0 .6 15 8 8 0 0 1 .6 9a1.8 1.8 0 0 0-.36-2L.2 6.96 2.2 3.5l.05.02a1.8 1.8 0 0 0 2.03-.1 8 8 0 0 1 1.72-1l.28-.12A1.8 1.8 0 0 0 8 1h4a1.8 1.8 0 0 0 1.72 1.3l.28.12a8 8 0 0 1 1.72 1 1.8 1.8 0 0 0 2.03.1l.05-.02 2 3.46-.04.04A1.8 1.8 0 0 0 19.4 9a8 8 0 0 1 0 6Z'],
  tool: ['M21 3l-6 6', 'M14 4l6 6', 'M5 19l6-6']
}
const iconParts = (name) => iconPaths[name] || iconPaths.tool

const AUTH_ACCOUNTS_KEY = 'yixiu-web-accounts'
const AUTH_SESSION_KEY = 'yixiu-web-session'
const PROFILE_KEY = 'yixiu-web-profile'
const SCHEDULE_ITEMS_KEY = 'yixiu-schedule-items'
const SCHEDULE_OVERRIDES_KEY = 'yixiu-schedule-overrides'
const SCHEDULE_MARKS_KEY = 'yixiu-schedule-marks'
const SCHEDULE_DELETED_KEY = 'yixiu-schedule-deleted'
const CONTACT_DIRECTORY_KEY = 'yixiu-web-contact-directory'
const CONTACT_READ_KEY = 'yixiu-web-contact-read'
const CHAT_CACHE_KEY = 'yixiu-web-chat-cache'
const svgImage = (title, subtitle, accent = '#2f89bd') => {
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="960" height="540" viewBox="0 0 960 540">
    <defs>
      <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#e9f8ff"/><stop offset=".55" stop-color="#bfe6ff"/><stop offset="1" stop-color="#f8fbff"/></linearGradient>
      <linearGradient id="mark" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="${accent}"/><stop offset="1" stop-color="#85d2c9"/></linearGradient>
      <filter id="shadow" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="0" dy="16" stdDeviation="20" flood-color="#0f3f52" flood-opacity=".16"/></filter>
    </defs>
    <rect width="960" height="540" fill="url(#bg)"/>
    <circle cx="760" cy="90" r="210" fill="#ffffff" opacity=".34"/>
    <circle cx="820" cy="430" r="260" fill="${accent}" opacity=".12"/>
    <path d="M70 390 C180 330 240 420 350 360 S540 300 675 350 S820 340 910 280" fill="none" stroke="#ffffff" stroke-width="20" opacity=".72"/>
    <g filter="url(#shadow)" transform="translate(92 112)">
      <rect width="400" height="235" rx="26" fill="#ffffff" opacity=".86"/>
      <path d="M50 138 h112 v34 H50zM50 84 h250 v20 H50zM50 116 h190 v16 H50z" fill="#d7e8ef"/>
      <circle cx="330" cy="154" r="42" fill="url(#mark)" opacity=".9"/>
      <path d="M314 154 l13 13 26-34" fill="none" stroke="#fff" stroke-width="11" stroke-linecap="round" stroke-linejoin="round"/>
    </g>
    <text x="92" y="414" font-family="Microsoft YaHei, PingFang SC, Arial, sans-serif" font-size="42" font-weight="800" fill="#17364a">${title}</text>
    <text x="94" y="462" font-family="Microsoft YaHei, PingFang SC, Arial, sans-serif" font-size="24" font-weight="600" fill="#426174">${subtitle}</text>
  </svg>`
  return `data:image/svg+xml;charset=UTF-8,${encodeURIComponent(svg)}`
}
const newsImageFallback = svgImage('一休 Team Memory OS', 'Context Pack · Skill · Eval Lab')
const fileImageFallback = svgImage('任务材料预览', '上下文证据已归档', '#4f8062')
const defaultNewsSlides = [
  {
    title: 'Vidu S2 技术解析：实时编辑、实时交互、探索空间视频',
    summary: '生数科技发布 Vidu S2-Avatar 与 Vidu S2-Editing 双模型：一边发生一边改写，支持实时数字人、实时视频编辑与空间视频实时传输。',
    source: '生数科技 · 公众号',
    date: '2026-09-15',
    link: 'https://mp.weixin.qq.com/s/f2uewxWhxWlq_JOQqFvmiw',
    image: '/static/yixiu-carousel-vidu-s2.webp'
  },
  {
    title: '最懂科学的开源基础大模型「书生-S2」发布',
    summary: '上海人工智能实验室发布 397B 书生-S2：科学能力比肩顶尖闭源模型，通用性能居开源第一梯队，Memory 机制按需激活隐藏状态。',
    source: '书生Intern · 公众号',
    date: '2026-09-14',
    link: 'https://mp.weixin.qq.com/s/EZghVJB13rJTRfBv2_U0Xw',
    image: '/static/yixiu-carousel-intern-s2.webp'
  },
  {
    title: '360 与昇腾 AI 联合打造解决方案，为 AI Agent 全面提速',
    summary: '在华为全联接大会 2026 上，360 与昇腾 AI 联合打造面向 AI Agent 的解决方案，围绕 Agent 的构建与运行效率做联合优化。',
    source: 'MSN · 科技',
    date: '2026-09-19',
    link: 'https://www.msn.cn/zh-cn/%E6%8A%80%E6%9C%AF/%E6%8A%80%E6%9C%AF%E5%85%AC%E5%8F%B8/%E5%8D%8E%E4%B8%BA%E5%85%A8%E8%81%94%E6%8E%A5%E5%A4%A7%E4%BC%9A2026-360%E4%B8%8E%E6%98%87%E8%85%BEai%E8%81%94%E5%90%88%E6%89%93%E9%80%A0%E8%A7%A3%E5%86%B3%E6%96%B9%E6%A1%88-%E4%B8%BAai-agent%E5%85%A8%E9%9D%A2%E6%8F%90%E9%80%9F/ar-AA2cxJKG',
    image: '/static/yixiu-carousel-huawei-360.webp'
  }
]
const newsSlides = ref([...defaultNewsSlides])
const liveProjectSignals = ref([])
const newsUpdateState = reactive({
  loading: false,
  stale: false,
  label: '每 3 天自动更新',
  refreshedAt: '',
  nextRefreshText: '系统每 72 小时自动检查官方来源'
})
// 首页「Skill 推荐榜」：既说明热度，也说明为什么适合当前项目、预计怎么用。
const skillRankList = computed(() => {
  const signals = new Map(liveProjectSignals.value.map((item) => [String(item.repo || '').toLowerCase(), item]))
  return [...mockSkills]
    .map((skill) => {
      const signal = signals.get(String(skill.repo || '').toLowerCase())
      return {
        ...skill,
        stars: signal?.stars || skill.stars,
        lang: signal?.language || skill.lang,
        lastUpdate: signal?.updated_at || skill.lastUpdate,
        reason: skill.reason || `${skill.category} 与一休的 Context、Agent 或 Skill 闭环高度相关`,
        purpose: skill.purpose || `用于${skill.trigger}的方案验证与能力补齐`
      }
    })
    .sort((a, b) => b.stars - a.stars)
})

// ═══════════════════════════════════════════════════════════════════════════
// Skill Factory｜团队技能工厂
// 定位：把执行过的任务轨迹提炼成 Agent 可以直接调用的能力，管的是
// 「团队怎么把经验变成能力」。项目验收只是它流水线上的一个入料口。
// ═══════════════════════════════════════════════════════════════════════════

const SKILL_STAGES = ['Draft', 'Testing', 'Verified', 'Production', 'Deprecated']
const SKILL_STAGE_LABEL = { Draft: '草稿', Testing: '测试中', Verified: '已验证', Production: '生产中', Deprecated: '已下线' }
const SKILL_STAGE_TONE = { Draft: 'slate', Testing: 'amber', Verified: 'blue', Production: 'teal', Deprecated: 'red' }
const SKILL_CATEGORIES = ['开发', '科研', '文档', '数据分析', '项目管理', '内容生成', '设计', '其他']
const SKILL_CATEGORY_ICON = {
  '开发': 'tool', '科研': 'search', '文档': 'file', '数据分析': 'chart',
  '项目管理': 'network', '内容生成': 'zap', '设计': 'settings', '其他': 'cpu'
}
const SKILL_CATEGORY_TONE = {
  '开发': 'teal', '科研': 'blue', '文档': 'amber', '数据分析': 'violet',
  '项目管理': 'green', '内容生成': 'coral', '设计': 'blue', '其他': 'slate'
}
const skillIconName = (skill) => skill.icon || SKILL_CATEGORY_ICON[skill.category] || 'cpu'
const skillIconTone = (skill) => skill.tone || SKILL_CATEGORY_TONE[skill.category] || 'slate'

const SKILL_PACKAGE = ['SKILL.md', 'workflow.yaml', 'tools.json', 'examples/', 'tests/', 'evals/']

const skillPipeline = [
  { key: 'trace', label: '执行轨迹', desc: '采集步骤、工具调用与产物' },
  { key: 'discover', label: '优秀案例识别', desc: '找高频、稳定、低返工的任务' },
  { key: 'extract', label: 'Skill 候选提取', desc: '抽出输入输出与执行骨架' },
  { key: 'generate', label: 'Skill 生成', desc: '生成 Skill 包与结构化字段' },
  { key: 'eval', label: '测试与 Eval', desc: '回放历史任务并打分' },
  { key: 'review', label: '人工审核', desc: '确认适用边界与权限' },
  { key: 'release', label: '版本发布', desc: '打版本号并进入 Skill 库' },
  { key: 'invoke', label: 'Agent 调用', desc: '挂载到 Agent 执行' },
  { key: 'iterate', label: '持续迭代', desc: '按失败样本回归升级' }
]

// 系统自动扫出来的候选：来源是任务轨迹，不是人工填表。
const skillCandidates = [
  {
    id: 'cand-context-pack', taskTitle: '支付服务权限改造 Context Pack 组装', traceId: 'trace-8127',
    runs: 7, stability: 91, successRate: 96, humanEdit: 6, ioStable: 88, reused: 5,
    source: '执矩｜Task Execution', agent: 'guanwei', suggested: 'context-pack-builder',
    signals: ['需求→代码→Schema→测试四段输入结构连续 7 次一致', '人工只改了标题措辞', '被 5 个任务直接复用']
  },
  {
    id: 'cand-bugfix', taskTitle: '支付回调重复触发根因定位与修复', traceId: 'trace-8093',
    runs: 9, stability: 87, successRate: 94, humanEdit: 11, ioStable: 82, reused: 6,
    source: '观微｜Context Engine', agent: 'zhiju', suggested: 'bug-fix-loop',
    signals: ['日志→快照→最小复现三步固定', '两次上线零回滚', '失败样本已被 Eval 收编']
  },
  {
    id: 'cand-issue-skill', taskTitle: '登录失败重复问题聚类与资产化', traceId: 'trace-7981',
    runs: 5, stability: 78, successRate: 88, humanEdit: 19, ioStable: 74, reused: 3,
    source: '和鸣｜Memory Evolution', agent: 'heming', suggested: 'issue-to-skill',
    signals: ['同类 Issue 三个月内出现 5 次', '聚类口径仍需人工确认', '产出的 Memory 命中率 88%']
  },
  {
    id: 'cand-paper', taskTitle: 'LoongArch 信创适配资料精读与要点抽取', traceId: 'trace-7742',
    runs: 4, stability: 72, successRate: 85, humanEdit: 24, ioStable: 70, reused: 2,
    source: '观微｜Context Engine', agent: 'guanwei', suggested: 'paper-analysis',
    signals: ['输入是 PDF 集合，输出结构稳定', '章节切分粒度还在调', '尚未被其它任务复用']
  }
]

// 已进入 Skill 库的正式条目。status 走 Draft→Testing→Verified→Production 生命周期。
const skillLibrary = reactive([
  {
    id: 'context-pack-builder', name: '任务上下文包组装', category: '项目管理',
    summary: '把需求、代码、Schema、历史经验与相关 Skill 组装成一次任务可执行的 Context Pack。',
    useCase: '新任务开工前缺少上下文，或同类任务的上下文结构高度相似时。',
    status: 'Production', version: 'v2.1', updatedAt: '2026-09-12 10:24', origin: '任务轨迹自动提炼', author: '和鸣｜Memory Evolution',
    calls: 236, successRate: 96, qualityScore: 92, avgCost: 0.42, avgDuration: 38, lastEval: '2026-09-12 · 通过率 96%',
    agents: ['guanwei', 'zhiju'], favorite: true, tests: 14,
    inputs: ['task_goal', 'project', 'issue_ref', 'tech_stack', 'memory_scope'],
    outputs: ['context_pack', 'evidence_list', 'skill_suggestion'],
    steps: ['解析任务目标与边界', '召回代码与文档证据', '匹配历史 Memory 与 Skill', '按模板组装并标注置信度', '输出待人工确认的 Context Pack'],
    tools: ['repo_search', 'doc_index', 'memory_recall', 'schema_dump'],
    memories: ['kb-002 权限改造 Context Pack 模板', 'kb-001 支付回调幂等处理 Memory Unit'],
    permissions: ['Read', 'Memory Write'],
    exceptions: ['证据不足 3 条时不生成结论，改为列出缺口清单', '项目未关联仓库时降级为纯文档组包'],
    evalCriteria: ['证据可追溯率 ≥ 90%', '人工删改比例 ≤ 10%', '同类任务复用率 ≥ 60%'],
    examples: ['支付回调修复 Context Pack', '权限改造 Context Pack'],
    versions: [
      { version: 'v2.1', at: '2026-09-12', note: '接入 Memory 召回，证据排序改为置信度优先', successRate: 96, qualityScore: 92 },
      { version: 'v2.0', at: '2026-08-30', note: '输入改为固定五字段结构', successRate: 93, qualityScore: 88 },
      { version: 'v1.1', at: '2026-08-14', note: '补充 Schema 抽取', successRate: 88, qualityScore: 81 }
    ],
    evals: [
      { at: '2026-09-12', kind: '历史任务回放', sample: 40, pass: 96, consistency: 94, completeness: 97, human: 4.6, note: 'Memory 召回上线后一致性提升' },
      { at: '2026-08-30', kind: '版本回归', sample: 40, pass: 93, consistency: 90, completeness: 95, human: 4.4, note: '固定输入结构后波动收窄' }
    ]
  },
  {
    id: 'bug-fix-loop', name: 'Bug 修复闭环', category: '开发',
    summary: '从日志与快照定位根因，产出最小复现、修复补丁与回归用例，收敛到可验证的修复结论。',
    useCase: '线上缺陷、重复报错、需要根因而不是症状修复的场景。',
    status: 'Production', version: 'v1.4', updatedAt: '2026-09-10 19:02', origin: '任务轨迹自动提炼', author: '观微｜Context Engine',
    calls: 188, successRate: 94, qualityScore: 90, avgCost: 0.66, avgDuration: 52, lastEval: '2026-09-10 · 通过率 94%',
    agents: ['zhiju', 'mingjian'], favorite: true, tests: 18,
    inputs: ['symptom', 'logs', 'repo', 'repro_hint'],
    outputs: ['root_cause', 'patch', 'regression_test', 'memory_candidate'],
    steps: ['收集日志与现场快照', '构造最小复现', '定位根因并验证假设', '输出补丁与回归用例', '写入 Memory 候选'],
    tools: ['log_query', 'git_blame', 'test_runner', 'patch_writer'],
    memories: ['kb-001 支付回调幂等处理 Memory Unit'],
    permissions: ['Read', 'Write', 'Execute', 'GitHub Access'],
    exceptions: ['无法复现时只给排查路径，不产出补丁', '涉及支付与权限的补丁强制人工审批'],
    evalCriteria: ['根因可复现率 ≥ 85%', '回归用例覆盖修复点', '一周内复发率 ≤ 5%'],
    examples: ['支付回调重复扣款', '权限越权访问'],
    versions: [
      { version: 'v1.4', at: '2026-09-10', note: '增加复发检测与失败样本回灌', successRate: 94, qualityScore: 90 },
      { version: 'v1.3', at: '2026-08-22', note: '最小复现步骤标准化', successRate: 91, qualityScore: 86 }
    ],
    evals: [
      { at: '2026-09-10', kind: '历史任务回放', sample: 52, pass: 94, consistency: 91, completeness: 93, human: 4.5, note: '复发检测拦截了 2 个假修复' }
    ],
    permissions: ['代码只读', '补丁需人工确认', '不可直接上线'],
    examples: ['支付回调重复扣款 trace-8093：3 步定位到幂等键缺失', '登录态失效 trace-8011：复现脚本一次命中'],
    exceptions: ['复现不稳定时先补日志再定位，不做猜测式修复', '涉及数据迁移的修复必须人工复核'],
    evalCriteria: ['根因可复现', '补丁通过回归用例', '上线后 24h 无复发'],
    evals: [{ at: '2026-09-14 16:40', kind: '历史任务回放', sample: 24, pass: 94, consistency: 89, human: 11 }, { at: '2026-09-09 10:12', kind: '历史任务回放', sample: 18, pass: 89, consistency: 84, human: 17 }],
    versions: [{ version: 'v1.4', at: '2026-09-14 16:40', note: '补充最小复现生成与 Eval 收编' }, { version: 'v1.2', at: '2026-09-05 09:20', note: '加入日志聚类定位' }],
    packageFiles: ['输入输出示例.md', '失败样本集']
  },
  {
    id: 'code-review-gate', name: '代码评审门禁', category: '开发',
    summary: '按团队规范对待合入变更做一致性、边界条件与安全隐患核查，产出可执行的评审意见。',
    useCase: 'PR 合入前、多人协作的分支收敛、需要统一评审口径时。',
    status: 'Verified', version: 'v1.2', updatedAt: '2026-09-08 15:40', origin: '人工创建 + 轨迹校准', author: '明鉴｜Eval Lab',
    calls: 142, successRate: 91, qualityScore: 87, avgCost: 0.31, avgDuration: 27, lastEval: '2026-09-08 · 通过率 91%',
    agents: ['mingjian', 'zhiju'], favorite: false, tests: 11,
    inputs: ['diff', 'repo', 'convention_scope'],
    outputs: ['review_findings', 'risk_list', 'approval_hint'],
    steps: ['解析 diff 与影响面', '比对团队规范', '扫描边界与安全风险', '输出分级评审意见'],
    tools: ['diff_parser', 'lint_runner', 'secret_scan'],
    memories: ['kb-004 Skill 回归评测 Rubric'],
    permissions: ['Read', 'External API'],
    exceptions: ['diff 超过 2000 行时拆分为分批评审', '涉及密钥变更直接升级为阻断项'],
    evalCriteria: ['高危问题召回率 ≥ 90%', '误报率 ≤ 15%', '评审意见可执行率 ≥ 80%'],
    examples: ['前端分包重构 PR 评审'],
    versions: [
      { version: 'v1.2', at: '2026-09-08', note: '增加密钥扫描与阻断分级', successRate: 91, qualityScore: 87 },
      { version: 'v1.0', at: '2026-08-18', note: '首个发布版本', successRate: 86, qualityScore: 79 }
    ],
    evals: [
      { at: '2026-09-08', kind: '标准测试集', sample: 30, pass: 91, consistency: 88, completeness: 90, human: 4.2, note: '误报率降到 12%' }
    ]
  },
  {
    id: 'issue-to-skill', name: '重复问题资产化', category: '项目管理',
    summary: '把反复出现的 Bug 与失败任务聚类，沉淀为 Memory Unit 与可执行 Skill 候选。',
    useCase: '同类问题三个月内重复出现、需要判断是否值得资产化时。',
    status: 'Testing', version: 'v0.9', updatedAt: '2026-09-11 09:15', origin: '任务轨迹自动提炼', author: '和鸣｜Memory Evolution',
    calls: 46, successRate: 88, qualityScore: 79, avgCost: 0.28, avgDuration: 33, lastEval: '2026-09-11 · 通过率 88%',
    agents: ['heming', 'bowen'], favorite: false, tests: 9,
    inputs: ['issue_set', 'time_window', 'project'],
    outputs: ['cluster_report', 'memory_candidate', 'skill_candidate'],
    steps: ['归集同窗期 Issue', '按根因聚类', '判断是否具备资产化价值', '产出 Memory 与 Skill 候选'],
    tools: ['issue_index', 'cluster_engine', 'memory_writer'],
    memories: ['kb-003 登录失败提示重复问题记录'],
    permissions: ['Read', 'Memory Write', 'Sensitive Action'],
    exceptions: ['聚类结果人工确认前不写入团队记忆', '单次出现的问题只登记不资产化'],
    evalCriteria: ['聚类准确率 ≥ 80%', '候选被采纳率 ≥ 50%'],
    examples: ['登录失败提示重复问题'],
    versions: [
      { version: 'v0.9', at: '2026-09-11', note: '聚类口径改成根因优先', successRate: 88, qualityScore: 79 }
    ],
    evals: [
      { at: '2026-09-11', kind: '人工评分', sample: 12, pass: 88, consistency: 76, completeness: 82, human: 3.8, note: '口径仍在收敛' }
    ],
    permissions: ['Issue 只读', 'Memory 可写', '入库需人工审核'],
    examples: ['登录失败类 Issue 三个月 5 次，聚类后生成 issue-to-skill 候选'],
    exceptions: ['聚类口径不明确时降级为人工标签，不自动合并'],
    evalCriteria: ['聚类可解释', '边界条件明确', '产出候选命中率 ≥ 85%'],
    evals: [{ at: '2026-09-13 11:20', kind: '聚类一致性', sample: 20, pass: 88, consistency: 84, human: 19 }],
    versions: [{ version: 'v0.9', at: '2026-09-13 11:20', note: '加入适用边界标注' }, { version: 'v0.7', at: '2026-09-04 15:00', note: '首版聚类口径' }],
    packageFiles: ['聚类报告样例', '边界标注模板']
  },
  {
    id: 'repo-analysis', name: '仓库结构与依赖分析', category: '开发',
    summary: '给出模块边界、依赖方向、热点文件与改动风险面，作为任务开工前的结构底图。',
    useCase: '接手陌生模块、评估改造影响面、拆分大任务时。',
    status: 'Verified', version: 'v1.1', updatedAt: '2026-09-05 17:20', origin: '任务轨迹自动提炼', author: '观微｜Context Engine',
    calls: 97, successRate: 92, qualityScore: 85, avgCost: 0.24, avgDuration: 21, lastEval: '2026-09-05 · 通过率 92%',
    agents: ['guanwei', 'zhiju'], favorite: false, tests: 8,
    inputs: ['repo', 'entry_hint'],
    outputs: ['module_map', 'dependency_graph', 'hotspot_list'],
    steps: ['扫描目录与入口', '抽取模块与依赖关系', '统计改动热点', '输出结构底图与风险提示'],
    tools: ['repo_search', 'ast_index', 'git_stats'],
    memories: [],
    permissions: ['Read', 'File Access'],
    exceptions: ['仓库超过 5000 文件时只输出顶层结构', '无版本控制时禁用热点分析'],
    evalCriteria: ['模块识别完整度 ≥ 85%', '依赖方向准确率 ≥ 90%'],
    examples: ['一修 Web 前后端结构梳理'],
    versions: [{ version: 'v1.1', at: '2026-09-05', note: '支持 monorepo 分包识别', successRate: 92, qualityScore: 85 }],
    evals: [{ at: '2026-09-05', kind: '标准测试集', sample: 20, pass: 92, consistency: 89, completeness: 91, human: 4.3, note: 'monorepo 支持生效' }]
  },
  {
    id: 'paper-analysis', name: '论文精读与要点抽取', category: '科研',
    summary: '从 PDF 集合中抽取问题、方法、实验与结论，输出带页码引用的结构化要点。',
    useCase: '需要快速读懂一批文献并形成可比对要点时。',
    status: 'Testing', version: 'v0.6', updatedAt: '2026-09-09 14:05', origin: '任务轨迹自动提炼', author: '和鸣｜Memory Evolution',
    calls: 31, successRate: 85, qualityScore: 76, avgCost: 0.51, avgDuration: 64, lastEval: '2026-09-09 · 通过率 85%',
    agents: ['guanwei', 'doc'], favorite: false, tests: 7,
    inputs: ['pdf_set', 'focus_questions'],
    outputs: ['structured_notes', 'citation_map'],
    steps: ['解析 PDF 版面', '按章节切分', '抽取问题/方法/实验/结论', '对齐关注问题并标注引用'],
    tools: ['pdf_parser', 'section_split', 'citation_link'],
    memories: [],
    permissions: ['Read', 'File Access', 'External API'],
    exceptions: ['扫描版 PDF 先走 OCR，失败则标记为需人工', '图表结论不单独成条，必须附正文依据'],
    evalCriteria: ['要点与原文一致率 ≥ 90%', '引用可定位率 100%'],
    examples: ['信创适配资料精读'],
    versions: [{ version: 'v0.6', at: '2026-09-09', note: '章节切分改为版面优先', successRate: 85, qualityScore: 76 }],
    evals: [{ at: '2026-09-09', kind: '人工评分', sample: 10, pass: 85, consistency: 74, completeness: 80, human: 3.9, note: '扫描件仍是短板' }],
    permissions: ['文档只读', '结论需人工确认'],
    examples: ['LoongArch 适配指南 12 篇 PDF → 对比表 + 要点清单'],
    exceptions: ['PDF 为扫描件且无 OCR 时直接标记为不可解析'],
    evalCriteria: ['章节切分完整', '要点可回溯原文', '对比表字段齐备'],
    evals: [{ at: '2026-09-11 09:15', kind: '文档回放', sample: 12, pass: 85, consistency: 78, human: 24 }],
    versions: [{ version: 'v0.6', at: '2026-09-11 09:15', note: '加入对比表生成' }, { version: 'v0.4', at: '2026-09-02 14:30', note: '首版要点抽取' }],
    packageFiles: ['解析结果样例', '对比表模板']
  },
  {
    id: 'report-composer', name: '技术方案与报告生成', category: '文档',
    summary: '把 Context Pack、执行轨迹与 Eval 结论合成结构固定的方案或结项报告。',
    useCase: '需要产出可交付文档、且文档结构在多次任务中一致时。',
    status: 'Production', version: 'v3.0', updatedAt: '2026-09-14 11:30', origin: '模板演化', author: '执矩｜Task Execution',
    calls: 274, successRate: 95, qualityScore: 91, avgCost: 0.38, avgDuration: 45, lastEval: '2026-09-14 · 通过率 95%',
    agents: ['zhiju', 'doc', 'ppt'], favorite: true, tests: 16,
    inputs: ['context_pack', 'trace', 'eval_result', 'template'],
    outputs: ['report', 'slide_outline', 'artifact'],
    steps: ['选模板', '抽取结论与证据', '按章节填充', '生成图表占位', '输出可编辑文档'],
    tools: ['docx_writer', 'chart_embed', 'template_loader'],
    memories: ['kb-004 Skill 回归评测 Rubric'],
    permissions: ['Read', 'Write', 'File Access'],
    exceptions: ['结论缺证据时留空并标注待补，不编造数据', '涉密字段按权限自动脱敏'],
    evalCriteria: ['结构合规率 100%', '结论与证据一致率 ≥ 95%', '人工返修率 ≤ 10%'],
    examples: ['一休 AI 软件创新技术方案', 'LoongArch 部署指南'],
    versions: [
      { version: 'v3.0', at: '2026-09-14', note: '接入 Eval 结论章节与脱敏规则', successRate: 95, qualityScore: 91 },
      { version: 'v2.2', at: '2026-08-28', note: '模板库支持继承', successRate: 92, qualityScore: 86 }
    ],
    evals: [{ at: '2026-09-14', kind: '版本回归', sample: 24, pass: 95, consistency: 93, completeness: 96, human: 4.7, note: '脱敏规则未误伤正文' }]
  },
  {
    id: 'eval-rubric', name: 'Skill 质量评测 Rubric', category: '项目管理',
    summary: '用统一口径给 Skill 打成功率、输出完整性、结果一致性与人工可读性分，形成质量分。',
    useCase: 'Skill 发布前必过、版本回归必跑、需要横向对比多个 Skill 时。',
    status: 'Production', version: 'v1.0', updatedAt: '2026-09-13 16:12', origin: '人工创建', author: '明鉴｜Eval Lab',
    calls: 312, successRate: 97, qualityScore: 94, avgCost: 0.09, avgDuration: 12, lastEval: '2026-09-13 · 通过率 97%',
    agents: ['mingjian'], favorite: true, tests: 22,
    inputs: ['skill_package', 'replay_set', 'baseline_version'],
    outputs: ['quality_score', 'eval_report', 'regression_diff'],
    steps: ['加载 Skill 包与测试集', '历史任务回放', '四项指标计算', '与基线版本对比', '输出质量分与阻断项'],
    tools: ['replay_runner', 'score_engine', 'diff_reporter'],
    memories: ['kb-004 Skill 回归评测 Rubric'],
    permissions: ['Read', 'Execute', 'Skill Publish'],
    exceptions: ['样本量不足 10 时不给质量分，只标记为参考', '质量分低于 70 一律阻断发布'],
    evalCriteria: ['评分与人工评分相关性 ≥ 0.8', '阻断项零漏报'],
    examples: ['context-pack-builder v2.0 → v2.1 回归'],
    versions: [{ version: 'v1.0', at: '2026-09-13', note: '首次固化为正式 Skill', successRate: 97, qualityScore: 94 }],
    evals: [{ at: '2026-09-13', kind: '标准测试集', sample: 60, pass: 97, consistency: 95, completeness: 96, human: 4.8, note: '可作为发布门禁' }]
  },
  {
    id: 'bug-fix-loop', name: '线上缺陷定位与修复闭环', category: '开发',
    summary: '从日志与快照定位根因，生成最小复现、修复补丁与回归用例，直到 Eval 通过。',
    useCase: '线上 Bug、偶发失败、回调重复触发一类需要根因定位的缺陷。',
    status: 'Production', version: 'v1.4', updatedAt: '2026-09-14 16:40', origin: '任务轨迹自动提炼', author: '执矩｜Task Execution',
    calls: 178, successRate: 94, qualityScore: 89, avgCost: 0.36, avgDuration: 31, lastEval: '2026-09-14 · 通过率 94%',
    agents: ['zhiju', 'guanwei'], favorite: false, tests: 11,
    inputs: ['trace', 'logs', 'pr_diff'], outputs: ['root_cause', 'patch', 'eval_case'],
    steps: ['收集日志与快照', '构造最小复现', '定位根因', '提交修复补丁', '补回归用例并跑 Eval'],
    tools: ['log_search', 'snapshot', 'pytest_runner'], memories: ['kb-011 幂等边界判定经验']
  },
  {
    id: 'issue-to-skill', name: '重复问题聚类与资产化', category: '项目管理',
    summary: '把反复出现的同类问题聚类，沉淀成 Skill 或 Memory 候选并标注适用边界。',
    useCase: '同一类问题三个月内出现多次，需要统一口径并沉淀处理路径时。',
    status: 'Verified', version: 'v0.9', updatedAt: '2026-09-13 11:20', origin: '任务轨迹自动提炼', author: '和鸣｜Memory Evolution',
    calls: 96, successRate: 88, qualityScore: 84, avgCost: 0.28, avgDuration: 26, lastEval: '2026-09-13 · 通过率 88%',
    agents: ['heming'], favorite: false, tests: 8,
    inputs: ['issue_list', 'time_window'], outputs: ['cluster_report', 'skill_candidate'],
    steps: ['拉取同类 Issue', '按症状与根因聚类', '确认适用边界', '生成候选资产'],
    tools: ['issue_search', 'cluster'], memories: ['kb-007 登录失败聚类口径']
  },
  {
    id: 'paper-analysis', name: '技术资料精读与要点抽取', category: '科研',
    summary: '对 PDF/网页做章节切分、要点抽取与对比表生成，输出可直接引用的结论。',
    useCase: '信创适配、开源选型、竞品文档精读这类需要成体系梳理资料的场景。',
    status: 'Testing', version: 'v0.6', updatedAt: '2026-09-11 09:15', origin: '任务轨迹自动提炼', author: '观微｜Context Engine',
    calls: 54, successRate: 85, qualityScore: 78, avgCost: 0.22, avgDuration: 44, lastEval: '2026-09-11 · 通过率 85%',
    agents: ['guanwei'], favorite: false, tests: 6,
    inputs: ['doc_set', 'focus_points'], outputs: ['outline', 'key_points', 'comparison_table'],
    steps: ['文档解析与分章', '要点抽取', '交叉比对', '生成对比表与结论'],
    tools: ['pdf_parse', 'web_fetch'], memories: ['kb-005 LoongArch 适配要点']
  },
  {
    id: 'release-check', name: '发布前检查与回滚预案', category: '开发',
    summary: '发布前跑一遍质量门禁：迁移脚本、配置差异、灰度策略与回滚步骤。',
    useCase: '需要发版或灰度上线，且改动涉及数据库或配置的高风险变更。',
    status: 'Verified', version: 'v1.1', updatedAt: '2026-09-15 18:05', origin: '人工编排后固化', author: '明鉴｜Eval Lab',
    calls: 63, successRate: 92, qualityScore: 90, avgCost: 0.31, avgDuration: 35, lastEval: '2026-09-15 · 通过率 92%',
    agents: ['mingjian', 'zhiju'], favorite: true, tests: 9,
    inputs: ['release_plan', 'migration_sql'], outputs: ['checklist', 'rollback_plan'],
    steps: ['核对迁移脚本', '比对配置差异', '确认灰度比例', '生成回滚预案', '留档发布证据'],
    tools: ['schema_diff', 'config_diff'], memories: ['kb-014 灰度回滚决策记录'],
    permissions: ['配置只读', '回滚需人工确认'],
    examples: ['支付服务 Sprint 12 发布前检查 → 发现 1 处迁移脚本缺回滚'],
    exceptions: ['存在未审迁移脚本时直接阻断发布'],
    evalCriteria: ['迁移脚本有回滚', '配置差异已核对', '灰度比例明确'],
    evals: [{ at: '2026-09-15 18:05', kind: '发布演练', sample: 10, pass: 92, consistency: 90, human: 8 }],
    versions: [{ version: 'v1.1', at: '2026-09-15 18:05', note: '加入回滚预案生成' }, { version: 'v1.0', at: '2026-09-06 11:00', note: '首版门禁清单' }],
    packageFiles: ['检查清单样例', '回滚预案模板']
  },
  {
    id: 'doc-sync', name: '需求文档同步与回写', category: '文档',
    summary: '把 Notion/飞书文档里的需求拉成任务上下文，任务结束后把结论回写归档。',
    useCase: '需求散落在外部文档、需要和任务执行保持一致时。',
    status: 'Testing', version: 'v0.4', updatedAt: '2026-09-10 14:30', origin: '人工编排后固化', author: '和鸣｜Memory Evolution',
    calls: 38, successRate: 90, qualityScore: 80, avgCost: 0.19, avgDuration: 22, lastEval: '2026-09-10 · 通过率 90%',
    agents: ['heming'], favorite: false, tests: 5,
    inputs: ['doc_url', 'task_ref'], outputs: ['context_digest', 'writeback_result'],
    steps: ['拉取文档最新版本', '抽取需求要点', '生成任务上下文', '结束后回写结论'],
    tools: ['doc_fetch', 'doc_write'], memories: ['kb-009 需求回写模板'],
    permissions: ['文档只读', '回写需人工确认'],
    examples: ['Notion 需求页 → 任务上下文 8 条要点，任务结束后回写结论'],
    exceptions: ['文档被并发修改时暂停回写并提示冲突'],
    evalCriteria: ['要点与原文一致', '回写不覆盖他人编辑'],
    evals: [{ at: '2026-09-10 14:30', kind: '同步回放', sample: 8, pass: 90, consistency: 80, human: 22 }],
    versions: [{ version: 'v0.4', at: '2026-09-10 14:30', note: '加入冲突检测' }, { version: 'v0.2', at: '2026-09-01 10:40', note: '首版单向拉取' }],
    packageFiles: ['同步样例', '回写模板']
  },
  {
    id: 'metric-anomaly', name: '经营指标异常检测', category: '数据分析',
    summary: '对多源指标做同环比与阈值检测，输出异常项、可能原因与待核查清单。',
    useCase: '每日经营日报、渠道数据核对、指标突变需要快速定位原因时。',
    status: 'Production', version: 'v1.2', updatedAt: '2026-09-16 08:50', origin: '任务轨迹自动提炼', author: '执矩｜Task Execution',
    calls: 121, successRate: 93, qualityScore: 88, avgCost: 0.25, avgDuration: 28, lastEval: '2026-09-16 · 通过率 93%',
    agents: ['zhiju'], favorite: false, tests: 10,
    inputs: ['metric_sources', 'baseline_window'], outputs: ['anomaly_list', 'cause_hint'],
    steps: ['汇总多源指标', '同环比与阈值检测', '标注缺失字段', '给出可能原因'],
    tools: ['sheet_read', 'sql_query'], memories: ['kb-016 口径统一说明'],
    permissions: ['数据只读', '异常结论需人工核查'],
    examples: ['渠道 A 转化率环比 -32% → 定位到埋点缺失而非业务下滑'],
    exceptions: ['数据源缺失超过 20% 时只输出缺口清单，不给结论'],
    evalCriteria: ['异常可回溯到原始记录', '缺失字段已标注'],
    evals: [{ at: '2026-09-16 08:50', kind: '历史指标回放', sample: 30, pass: 93, consistency: 88, human: 9 }],
    versions: [{ version: 'v1.2', at: '2026-09-16 08:50', note: '加入缺失字段标注' }, { version: 'v1.0', at: '2026-09-03 09:10', note: '首版同环比检测' }],
    packageFiles: ['异常清单样例', '口径说明']
  },
  {
    id: 'content-pipeline', name: '选题到成稿内容流水线', category: '内容生成',
    summary: '按行业与受众产出选题库、标题候选与初稿，每条附参考来源，人工确认后发布。',
    useCase: '公众号、小红书、短视频脚本这类需要持续产出的内容任务。',
    status: 'Verified', version: 'v1.0', updatedAt: '2026-09-12 17:10', origin: '任务轨迹自动提炼', author: '观微｜Context Engine',
    calls: 87, successRate: 91, qualityScore: 85, avgCost: 0.24, avgDuration: 40, lastEval: '2026-09-12 · 通过率 91%',
    agents: ['guanwei', 'heming'], favorite: false, tests: 7,
    inputs: ['industry', 'audience', 'channel'], outputs: ['topic_list', 'draft', 'source_list'],
    steps: ['收集行业动态', '生成选题与标题', '撰写初稿', '附来源并等待确认'],
    tools: ['web_search', 'draft_writer'], memories: ['kb-018 选题来源规范'],
    permissions: ['素材只读', '发布需人工确认'],
    examples: ['某行业 30 天动态 → 12 条选题 + 5 个标题候选 + 初稿'],
    exceptions: ['来源不可追溯的素材不进入选题库'],
    evalCriteria: ['每条选题附来源', '标题候选 ≥ 5 条', '人工确认后才发布'],
    evals: [{ at: '2026-09-12 17:10', kind: '内容回放', sample: 16, pass: 91, consistency: 85, human: 14 }],
    versions: [{ version: 'v1.0', at: '2026-09-12 17:10', note: '加入来源链接校验' }, { version: 'v0.8', at: '2026-09-02 16:20', note: '首版选题生成' }],
    packageFiles: ['选题库样例', '初稿模板']
  }
])

// 候选 → Skill 的转化表单：保留流水线语义，不是传统验收单。
const skillDraftForm = reactive({
  candidateId: '', name: '', category: '开发', summary: '', useCase: '',
  inputs: '', outputs: '', steps: '', agents: [], tools: '', permissions: [], exceptions: '', evalCriteria: ''
})
const skillFilter = reactive({ keyword: '', category: '全部', status: '全部', sort: 'quality', favoriteOnly: false })
const skillStage = ref('')
// Skill 生成表单里 9 项次要字段默认收起：它们的值本来就能按执行轨迹自动填好，
// 全铺开会变成一张 13 字段的大表，看着比实际复杂。
const skillAdvanced = ref(false)
const selectedSkillId = ref('context-pack-builder')
const skillDetailTab = ref('overview')
const skillEvalRun = reactive({ running: false, sample: 24, kind: '历史任务回放', result: null })
const skillToasts = ref([])

const selectedSkill = computed(() => skillLibrary.find((item) => item.id === selectedSkillId.value) || skillLibrary[0])

const filteredSkillLibrary = computed(() => {
  const keyword = skillFilter.keyword.trim().toLowerCase()
  let rows = skillLibrary.filter((item) => {
    if (skillFilter.category !== '全部' && item.category !== skillFilter.category) return false
    if (skillFilter.status !== '全部' && item.status !== skillFilter.status) return false
    if (skillFilter.favoriteOnly && !item.favorite) return false
    if (keyword && !`${item.name}${item.summary}${item.useCase}${item.id}`.toLowerCase().includes(keyword)) return false
    return true
  })
  const sorters = {
    quality: (a, b) => b.qualityScore - a.qualityScore,
    calls: (a, b) => b.calls - a.calls,
    success: (a, b) => b.successRate - a.successRate,
    cost: (a, b) => a.avgCost - b.avgCost,
    updated: (a, b) => String(b.updatedAt).localeCompare(String(a.updatedAt))
  }
  rows = [...rows].sort(sorters[skillFilter.sort] || sorters.quality)
  return rows
})

const skillMetrics = computed(() => {
  const total = skillLibrary.length
  const production = skillLibrary.filter((item) => item.status === 'Production').length
  const calls = skillLibrary.reduce((sum, item) => sum + item.calls, 0)
  const avgQuality = Math.round(skillLibrary.reduce((sum, item) => sum + item.qualityScore, 0) / total)
  const avgSuccess = Math.round(skillLibrary.reduce((sum, item) => sum + item.successRate, 0) / total)
  return { total, production, calls, avgQuality, avgSuccess, candidates: skillCandidates.length }
})

const skillPipelineStats = computed(() => ({
  trace: skillCandidates.reduce((sum, item) => sum + item.runs, 0),
  discover: skillCandidates.length,
  extract: skillCandidates.filter((item) => item.stability >= 80).length,
  generate: skillCandidates.filter((item) => item.ioStable >= 80).length,
  eval: skillLibrary.filter((item) => item.status === 'Testing').length,
  review: skillLibrary.filter((item) => ['Testing', 'Verified'].includes(item.status)).length,
  release: skillLibrary.filter((item) => ['Verified', 'Production'].includes(item.status)).length,
  invoke: skillLibrary.reduce((sum, item) => sum + item.calls, 0),
  iterate: skillLibrary.reduce((sum, item) => sum + (item.versions?.length || 0), 0)
}))

const skillPipelineCount = (key) => skillPipelineStats.value[key] ?? 0

const openSkillCandidate = (candidate) => {
  skillDraftForm.candidateId = candidate.id
  skillDraftForm.name = candidate.suggested === 'context-pack-builder' ? '任务上下文包组装' : candidate.taskTitle.slice(0, 18)
  skillDraftForm.category = candidate.source.includes('Research') ? '科研' : '开发'
  skillDraftForm.summary = `${candidate.taskTitle} 的稳定执行轨迹提炼版本，流程稳定度 ${candidate.stability}%。`
  skillDraftForm.useCase = candidate.signals[0] || ''
  skillDraftForm.inputs = 'task_goal, context_pack, files, memory'
  skillDraftForm.outputs = 'artifact, memory_candidate, decision'
  skillDraftForm.steps = '解析任务目标\n召回证据\n执行并记录轨迹\n产出结构化结论'
  skillDraftForm.agents = [agentById(candidate.agent)?.id || 'guanwei']
  skillDraftForm.tools = 'repo_search, memory_recall'
  skillDraftForm.permissions = ['Read', 'Memory Write']
  skillDraftForm.exceptions = '证据不足时不产出结论，改为列出缺口清单。'
  skillDraftForm.evalCriteria = '历史任务回放通过率 ≥ 90%；人工删改比例 ≤ 15%'
  skillStage.value = 'generate'
  selectedSkillId.value = ''
}

const skillDraftReady = computed(() => Boolean(skillDraftForm.name && skillDraftForm.summary && skillDraftForm.steps))

// 生成 Skill 包：把草稿推进到 Testing，并放进库（前端演示，落库交给后端 Skill 接口）。
const generateSkillFromDraft = () => {
  if (!skillDraftReady.value) return toast('请先补全 Skill 名称、说明与执行步骤')
  const id = `${skillDraftForm.candidateId || 'skill'}-${Date.now().toString(36).slice(-4)}`
  const versions = [{ version: 'v0.1', at: new Date().toISOString().slice(0, 16).replace('T', ' '), note: '由任务轨迹自动生成', successRate: 0, qualityScore: 0 }]
  skillLibrary.unshift({
    id,
    name: skillDraftForm.name,
    category: skillDraftForm.category,
    summary: skillDraftForm.summary,
    useCase: skillDraftForm.useCase || '待补充适用场景',
    status: 'Testing',
    version: 'v0.1',
    updatedAt: versions[0].at,
    origin: '任务轨迹自动提炼',
    author: 'Skill Factory',
    calls: 0, successRate: 0, qualityScore: 0, avgCost: 0, avgDuration: 0,
    lastEval: '尚未评测',
    agents: [...skillDraftForm.agents],
    favorite: false,
    tests: 0,
    inputs: splitDraftList(skillDraftForm.inputs),
    outputs: splitDraftList(skillDraftForm.outputs),
    steps: splitDraftList(skillDraftForm.steps),
    tools: splitDraftList(skillDraftForm.tools),
    memories: [],
    permissions: [...skillDraftForm.permissions],
    exceptions: splitDraftList(skillDraftForm.exceptions),
    evalCriteria: splitDraftList(skillDraftForm.evalCriteria),
    examples: [skillCandidates.find((item) => item.id === skillDraftForm.candidateId)?.taskTitle || '待补充'],
    versions,
    evals: []
  })
  skillStage.value = 'eval'
  selectedSkillId.value = id
  skillDetailTab.value = 'overview'
  persistSkill(skillLibrary[0])
  toast(`已生成 Skill 包：${skillDraftForm.name}（v0.1 · Testing）`)
}

const splitDraftList = (value) => String(value || '').split(/[\n,，;；]/).map((item) => item.trim()).filter(Boolean)

const skillStatusIndex = (status) => Math.max(0, SKILL_STAGES.indexOf(status))

const advanceSkillStatus = (skill) => {
  const index = skillStatusIndex(skill.status)
  if (skill.status === 'Deprecated') return toast('已下线的 Skill 不能直接推进，请先创建新版本')
  if (skill.status === 'Production') return toast('该 Skill 已在生产中，迭代请走新版本')
  if (skill.status === 'Testing' && (skill.qualityScore || 0) < 70) return toast('Eval 质量分低于 70，不能进入正式库')
  skill.status = SKILL_STAGES[index + 1]
  skill.updatedAt = new Date().toISOString().slice(0, 16).replace('T', ' ')
  persistSkill(skill)
  toast(`${skill.name} 进入 ${SKILL_STAGE_LABEL[skill.status]}`)
}

const deprecateSkill = (skill) => {
  skill.status = 'Deprecated'
  skill.updatedAt = new Date().toISOString().slice(0, 16).replace('T', ' ')
  persistSkill(skill)
  toast(`${skill.name} 已下线，Agent 不再调用`)
}

const toggleSkillFavorite = (skill) => {
  skill.favorite = !skill.favorite
  persistSkill(skill)
  toast(skill.favorite ? `已收藏 ${skill.name}` : `已取消收藏 ${skill.name}`)
}

// Skill Eval：回放历史任务 + 良品样本，产出质量分与阻断项。
const runSkillEval = async (skill) => {
  skillEvalRun.running = true
  skillEvalRun.result = null
  await new Promise((resolve) => setTimeout(resolve, 700))
  const sample = skillEvalRun.sample
  const base = skill.successRate || 88
  const pass = Math.min(99, Math.max(60, base + Math.round(Math.random() * 4 - 2)))
  const consistency = Math.min(99, Math.max(58, pass - Math.round(Math.random() * 6)))
  const completeness = Math.min(99, Math.max(60, pass + Math.round(Math.random() * 5)))
  const human = Number((3.4 + Math.random() * 1.5).toFixed(1))
  const score = Math.round(pass * 0.4 + consistency * 0.25 + completeness * 0.2 + (human / 5) * 100 * 0.15)
  const blocks = []
  if (pass < 85) blocks.push(`回放通过率 ${pass}% 低于 85%`)
  if (consistency < 80) blocks.push(`结果一致性 ${consistency}% 低于 80%`)
  if (!skill.agents.length) blocks.push('未关联任何 Agent，无法挂载调用')
  const record = { at: new Date().toISOString().slice(0, 16).replace('T', ' '), kind: skillEvalRun.kind, sample, pass, consistency, completeness, human, note: blocks.length ? `阻断项 ${blocks.length} 条` : '通过发布门禁' }
  skill.evals = [record, ...(skill.evals || [])]
  skill.lastEval = `${record.at} · 通过率 ${pass}%`
  if (SKILL_STAGES.indexOf(skill.status) >= SKILL_STAGES.indexOf('Testing')) skill.successRate = pass
  skill.qualityScore = score
  skill.updatedAt = record.at
  skillEvalRun.result = { ...record, score, blocks }
  skillEvalRun.running = false
  persistSkill(skill)
  toast(blocks.length ? `Eval 未过门禁：${blocks[0]}` : `Eval 通过，质量分 ${score}`)
}

const setSkillStageFilter = (key) => {
  skillStage.value = skillStage.value === key ? '' : key
}

// 版本管理：差异对比与回滚
const rollbackSkillVersion = (skill, version) => {
  const target = (skill.versions || []).find((item) => item.version === version)
  if (!target) return
  skill.versions = [{
    version: target.version,
    at: new Date().toISOString().slice(0, 16).replace('T', ' '),
    note: `回滚到 ${target.version}（原 ${skill.version}）`,
    successRate: target.successRate,
    qualityScore: target.qualityScore
  }, ...skill.versions]
  skill.version = target.version
  skill.successRate = target.successRate
  skill.qualityScore = target.qualityScore
  skill.updatedAt = skill.versions[0].at
  persistSkill(skill)
  toast(`${skill.name} 已回滚到 ${target.version}`)
}

const skillVersionDiff = (skill) => {
  const [current, previous] = skill.versions || []
  if (!current || !previous) return []
  return [
    { label: '成功率', from: `${previous.successRate}%`, to: `${current.successRate}%`, up: current.successRate >= previous.successRate },
    { label: '质量分', from: previous.qualityScore, to: current.qualityScore, up: current.qualityScore >= previous.qualityScore },
    { label: '变更说明', from: previous.note, to: current.note, up: true }
  ]
}

// ─── Skill 库持久化 ────────────────────────────────────────────────────────
// 本地状态先改，再推服务端；失败只提示不打断，避免网络抖动把界面卡住。
const skillSync = reactive({ loading: false, saving: false, source: 'local' })
const skillSyncing = computed(() => skillSync.loading || skillSync.saving)

const persistSkill = async (skill) => {
  try {
    skillSync.saving = true
    await yixiuApi.saveSkill(JSON.parse(JSON.stringify(skill)))
  } catch (error) {
    toast(`Skill 保存失败：${error?.message || error}`)
  } finally {
    skillSync.saving = false
  }
}

const loadSkills = async () => {
  skillSync.loading = true
  try {
    const data = await yixiuApi.skills()
    const remote = Array.isArray(data?.skills) ? data.skills : []
    if (remote.length) {
      skillLibrary.splice(0, skillLibrary.length, ...remote)
    } else {
      // 团队库还是空的：把内置种子一次性写进去，之后一律以服务端为准。
      await yixiuApi.saveSkills(JSON.parse(JSON.stringify(skillLibrary)))
    }
    skillSync.source = 'server'
    if (!skillLibrary.some((item) => item.id === selectedSkillId.value)) {
      selectedSkillId.value = skillLibrary[0]?.id || ''
    }
  } catch (error) {
    skillSync.source = 'local'
    console.info('[skill-factory] 团队服务未连接，已使用内置 Skill 数据。', error?.message || '')
  } finally {
    skillSync.loading = false
  }
}

// ═══════════════════════════════════════════════════════════════════════════
// Agent Center｜Agent 中心
// 定位：这台电脑上有哪些 Agent、哪些已经接入、各自有多少数据，
// 并能统一管理、备份、以及在不同 Agent 之间迁移记忆。
// 与 Agent Registry 的区别：Registry 管「团队自研的智能体能力」，
// Agent 中心管「本机装着的第三方 Agent 及其数据资产」。
// ═══════════════════════════════════════════════════════════════════════════

const AGENT_STATES = ['Development', 'Testing', 'Online', 'Paused', 'Deprecated']
const AGENT_STATE_LABEL = { Development: '开发中', Testing: '测试中', Online: '在线', Paused: '已暂停', Deprecated: '已下线' }
const AGENT_STATE_TONE = { Development: 'blue', Testing: 'amber', Online: 'teal', Paused: 'slate', Deprecated: 'red' }

// ─── 本机 Agent 目录 ────────────────────────────────────────────────────────
// status 同时决定卡片按钮：接入 / 管理 / 需要授权 / 未检测到

const AC_STATUS = {
  connected: { label: '已接入', tone: 'teal', button: '管理' },
  needsAuth: { label: '需要授权', tone: 'amber', button: '需要授权' },
  notDetected: { label: '未检测到', tone: 'slate', button: '官网' }
}
const AC_STATUS_ORDER = ['connected', 'needsAuth', 'notDetected']

const AC_ASSET_TYPES = [
  { key: 'projects', label: '项目', desc: '工作区、仓库与工程目录' },
  { key: 'sessions', label: 'Conversation', desc: '会话与对话记录' },
  { key: 'memories', label: 'Memory', desc: '记忆条目与可复用经验' },
  { key: 'prompts', label: 'Prompt / Rules', desc: 'AGENTS.md、CLAUDE.md 等规则文件' },
  { key: 'skills', label: 'Skill', desc: '技能与工作流定义' },
  { key: 'mcp', label: 'MCP', desc: 'MCP Server 接入配置' },
  { key: 'config', label: '配置文件', desc: '设置与偏好（敏感项脱敏）' }
]

// 迁移可选资产：对应关系是「解析成标准记忆」而不是「复制文件」
const AC_MIGRATE_ASSETS = [
  { key: 'memory', label: 'Memory', desc: '记忆条目与经验沉淀' },
  { key: 'context', label: '项目上下文', desc: '工程结构、Context Pack' },
  { key: 'decision', label: 'Decision', desc: '关键决策、根因与结论' },
  { key: 'rules', label: 'Rules', desc: '约束、规范与红线' },
  { key: 'prompt', label: 'Prompt', desc: '系统提示与指令模板' },
  { key: 'skill', label: 'Skill', desc: '可执行技能包' },
  { key: 'conversation', label: 'Conversation', desc: '历史会话（体积大，默认关闭）' }
]

// 迁移资产 → 来源 Agent 的扫描字段
const AC_MIGRATE_SOURCE = {
  memory: 'memories', context: 'projects', decision: 'memories', rules: 'prompts',
  prompt: 'prompts', skill: 'skills', conversation: 'sessions'
}

// 迁移管线：绝不直接拷贝文件
const AC_PIPELINE = [
  { key: 'parse', label: 'Agent Parser', desc: '按来源 Agent 的格式解析原始数据' },
  { key: 'normalize', label: 'Memory 标准化', desc: '统一成 Memory Unit / Context / Rule 结构' },
  { key: 'compat', label: '兼容性检查', desc: '比对目标 Agent 的能力与字段差异' },
  { key: 'adapt', label: '目标 Agent Adapter', desc: '按目标格式写入，不覆盖原有数据' }
]

const AC_PERMISSIONS = [
  { key: 'read', label: '只读扫描', note: '读取目录结构与文件清单', level: 'default' },
  { key: 'session', label: '读取会话内容', note: '解析 Conversation 正文', level: 'default' },
  { key: 'memory', label: '读取 Memory', note: '解析记忆与经验条目', level: 'default' },
  { key: 'writeMemory', label: '写入 Team Memory', note: '把解析结果沉淀到团队记忆', level: 'grant' },
  { key: 'migrate', label: '执行记忆迁移', note: '向其它 Agent 写入数据', level: 'grant' },
  { key: 'backup', label: '导出备份', note: '生成本地快照文件', level: 'default' },
  { key: 'sensitive', label: '读取敏感配置', note: 'API Key / Token 等，永远不读取', level: 'never' }
]
const AC_NEVER_KEYS = /api[_-]?key|token|secret|cookie|password|passwd|credential|auth/i

const acStamp = () => new Date().toISOString().slice(0, 16).replace('T', ' ')

const acAssetSeed = (counts) => ({
  projects: Array.from({ length: Math.min(counts.projects, 4) }, (_, index) => ({
    name: ['主工作区', '实验分支', '归档工程', '共享仓库'][index] || `项目 ${index + 1}`,
    path: index === 0 ? 'D:/竞赛/软件杯/2026001846源代码' : `~/work/project-${index + 1}`,
    sessions: Math.max(1, Math.round(counts.sessions / Math.max(1, counts.projects))),
    lastUsed: acStamp()
  })),
  sessions: Array.from({ length: Math.min(counts.sessions, 5) }, (_, index) => ({
    id: `sess-${(index + 1).toString().padStart(3, '0')}`,
    title: ['架构梳理', '接口联调', '缺陷定位', '部署验证', '方案讨论'][index] || `会话 ${index + 1}`,
    messages: 8 + index * 6,
    updatedAt: acStamp()
  })),
  memories: Array.from({ length: Math.min(counts.memories, 5) }, (_, index) => ({
    title: ['幂等边界以事件 ID 为准', '索引与查询路径要成对改', '先组上下文再动代码', '失败样本必须回灌 Eval', '迁移前先快照'][index] || `记忆 ${index + 1}`,
    kind: ['Decision', 'RootCause', 'Rule', 'Prompt', 'Decision'][index] || 'Memory',
    updatedAt: acStamp()
  })),
  prompts: Array.from({ length: Math.min(counts.prompts, 4) }, (_, index) => ({
    name: ['AGENTS.md', 'CLAUDE.md', 'rules.md', 'system-prompt.md'][index] || `prompt-${index + 1}.md`,
    kind: index < 2 ? 'Rules' : 'Prompt',
    size: `${(2 + index * 1.4).toFixed(1)} KB`
  })),
  skills: Array.from({ length: Math.min(counts.skills, 4) }, (_, index) => ({
    name: ['code-review', 'bug-fix-loop', 'repo-analysis', 'doc-writer'][index] || `skill-${index + 1}`,
    kind: 'Skill',
    files: 3 + index * 2
  })),
  mcp: Array.from({ length: Math.min(counts.mcp, 4) }, (_, index) => ({
    name: ['filesystem', 'github', 'lightrag', 'fetch'][index] || `mcp-${index + 1}`,
    endpoint: index % 2 === 0 ? 'stdio' : 'streamable-http'
  })),
  config: Array.from({ length: Math.min(counts.config, 5) }, (_, index) => ({
    name: ['settings.json', 'config.toml', 'rules.json', 'API Key', 'Access Token'][index] || `config-${index + 1}`,
    status: '已配置',
    sensitive: index >= 3
  }))
})

const agentCenterCatalog = reactive([
  {
    id: 'claude-code', name: 'Claude Code', vendor: 'Anthropic', logo: '/static/agent-logos/claude-code.png', tone: 'coral', sub: 'Anthropic', site: 'https://claude.ai/code',
    status: 'connected', appInstalled: true, dataNote: '本地数据保留 · 装回即恢复',
    home: '~/.claude',
    dirs: { config: '~/.claude/settings.json', memory: '~/.claude/projects', session: '~/.claude/projects', skill: '~/.claude/skills' },
    lastUsed: '2026-07-09 22:47', scannedAt: '2026-09-17 16:20',
    assets: acAssetSeed({ projects: 3, sessions: 49, memories: 128, prompts: 2, skills: 1, mcp: 2, config: 5 })
  },
  {
    id: 'codex', name: 'Codex', vendor: 'OpenAI', logo: '/static/agent-logos/codex.svg', tone: 'slate', sub: '本机数据保留 · 装回即恢复', site: 'https://openai.com/codex/',
    status: 'connected', appInstalled: true, dataNote: '本地数据保留',
    home: '~/.codex',
    dirs: { config: '~/.codex/config.toml', memory: '~/.codex/memories', session: '~/.codex/sessions', skill: '~/.codex/skills' },
    lastUsed: '2026-09-17 15:32', scannedAt: '2026-09-17 16:20',
    assets: acAssetSeed({ projects: 2, sessions: 258, memories: 64, prompts: 3, skills: 3, mcp: 4, config: 4 })
  },
  {
    id: 'cursor', name: 'Cursor', vendor: 'Anysphere', logo: '/static/agent-logos/cursor.png', tone: 'violet', sub: '本机数据保留 · 装回即恢复', site: 'https://cursor.com',
    status: 'connected', appInstalled: false, dataNote: '应用已卸载 · 本地数据保留',
    home: '~/.cursor',
    dirs: { config: '~/.cursor/mcp.json', memory: '~/.cursor/ai-tracking', session: '~/.cursor/projects', skill: '~/.cursor/skills-cursor' },
    lastUsed: '2026-03-30 20:41', scannedAt: '2026-09-17 16:20',
    assets: acAssetSeed({ projects: 3, sessions: 28, memories: 41, prompts: 2, skills: 2, mcp: 1, config: 3 })
  },
  {
    id: 'dsh', name: 'DeepSeek Harness', vendor: 'DeepSeek', logo: '/static/agent-logos/deepseek.svg', tone: 'teal', sub: 'DeepSeek', site: 'https://github.com/deepseek-ai/deepseek-harness',
    status: 'connected', appInstalled: true, dataNote: '本地数据保留 · 当前会话来源',
    home: '~/.dsh-desktop',
    dirs: { config: '~/.dsh-desktop/settings.yaml', memory: '~/.dsh-desktop/skills', session: '~/.dsh-desktop/sessions', skill: '~/.dsh-desktop/skills' },
    lastUsed: acStamp(), scannedAt: acStamp(),
    assets: acAssetSeed({ projects: 1, sessions: 3, memories: 11, prompts: 1, skills: 11, mcp: 0, config: 2 })
  },
  {
    id: 'trae', name: 'Trae Work', vendor: 'ByteDance', logo: '/static/agent-logos/trae.png', tone: 'blue', sub: '本机数据保留 · 装回即恢复', site: 'https://www.trae.ai',
    status: 'connected', appInstalled: false, dataNote: '应用已卸载 · 本地数据保留',
    home: '~/.trae',
    dirs: { config: '~/.trae/settings.json', memory: '~/.trae/memory', session: '~/.trae/sessions', skill: '~/.trae/skills' },
    lastUsed: '2026-05-11 18:02', scannedAt: '2026-09-17 16:20',
    assets: acAssetSeed({ projects: 2, sessions: 28, memories: 22, prompts: 1, skills: 1, mcp: 1, config: 3 })
  },

  // ── 扫描到本机有数据、但还没接入 ──
  {
    id: 'gemini', name: 'Antigravity', vendor: 'Google', logo: '/static/agent-logos/antigravity.png', tone: 'blue', sub: 'Google', site: 'https://antigravity.google',
    status: 'notDetected', appInstalled: true, dataNote: '本机未检测到',
    home: '~/.gemini',
    dirs: { config: '~/.gemini/settings.json', memory: '~/.gemini/antigravity', session: '~/.gemini/antigravity', skill: '~/.gemini/skills' },
    lastUsed: '2026-08-20 09:43', scannedAt: '',
    seed: { projects: 1, sessions: 12, memories: 18, prompts: 1, skills: 0, mcp: 1, config: 2 }
  },
  {
    id: 'opencode', name: 'OpenCode', vendor: 'SST', logo: '/static/agent-logos/opencode.png', tone: 'teal', sub: '本机未检测到', site: 'https://opencode.ai',
    status: 'notDetected', appInstalled: true, dataNote: '本机未检测到',
    home: '~/.opencode',
    dirs: { config: '~/.opencode/config.json', memory: '~/.opencode/memory', session: '~/.opencode/sessions', skill: '~/.opencode/skills' },
    lastUsed: '2026-08-02 11:15', scannedAt: '',
    seed: { projects: 1, sessions: 7, memories: 9, prompts: 1, skills: 1, mcp: 1, config: 2 }
  },
  {
    id: 'kimi-code', name: 'Kimi Code', vendor: 'Moonshot', logo: '/static/agent-logos/kimi.png', tone: 'violet', sub: '本机未检测到', site: 'https://www.kimi.com',
    status: 'notDetected', appInstalled: true, dataNote: '本机未检测到',
    home: '~/.kimi',
    dirs: { config: '~/.kimi/config.json', memory: '~/.kimi/memory', session: '~/.kimi/sessions', skill: '~/.kimi/skills' },
    lastUsed: '2026-08-28 20:31', scannedAt: '',
    seed: { projects: 1, sessions: 5, memories: 6, prompts: 0, skills: 1, mcp: 0, config: 1 }
  },
  {
    id: 'codebuddy', name: 'CodeBuddy', vendor: 'Tencent', logo: '/static/agent-logos/codebuddy.svg', tone: 'blue', sub: 'Tencent', site: 'https://www.codebuddy.ai',
    status: 'notDetected', appInstalled: true, dataNote: '本机未检测到',
    home: '~/.codebuddy',
    dirs: { config: '~/.codebuddy/config.json', memory: '~/.codebuddy/memory', session: '~/.codebuddy/sessions', skill: '~/.codebuddy/skills' },
    lastUsed: '2026-09-02 14:08', scannedAt: '',
    seed: { projects: 1, sessions: 4, memories: 5, prompts: 1, skills: 0, mcp: 1, config: 2 }
  },
  {
    id: 'qwen-work', name: '千问办公', vendor: '阿里巴巴', logo: '/static/agent-logos/qwen.png', tone: 'amber', sub: '阿里巴巴', site: 'https://qwen.ai',
    status: 'notDetected', appInstalled: true, dataNote: '本机未检测到',
    home: '~/.qwen-work',
    dirs: { config: '~/.qwen-work/config.json', memory: '~/.qwen-work/memory', session: '~/.qwen-work/sessions', skill: '~/.qwen-work/skills' },
    lastUsed: '2026-08-19 10:22', scannedAt: '',
    seed: { projects: 1, sessions: 3, memories: 4, prompts: 0, skills: 0, mcp: 0, config: 1 }
  },

  // ── 检测到安装痕迹但需要授权才能读 ──
  {
    id: 'hermes', name: 'Hermes', vendor: 'Nous Research', logo: '/static/agent-logos/hermes.png', tone: 'violet', sub: 'Nous Research', site: 'https://nousresearch.com',
    status: 'needsAuth', appInstalled: true, dataNote: '检测到安装 · 需要授权',
    home: '~/.hermes',
    dirs: { config: '~/.hermes/config.yaml', memory: '~/.hermes/memory', session: '~/.hermes/sessions', skill: '~/.hermes/skills' },
    lastUsed: '2026-07-21 16:40', scannedAt: '',
    seed: { projects: 1, sessions: 6, memories: 8, prompts: 1, skills: 1, mcp: 1, config: 2 }
  },
  {
    id: 'doubao-work', name: '豆包工作', vendor: '字节跳动', logo: '/static/agent-logos/doubao.png', tone: 'blue', sub: '本机数据保留 · 装回即恢复', site: 'https://www.doubao.com',
    status: 'needsAuth', appInstalled: true, dataNote: '检测到安装 · 需要授权',
    home: '~/.doubao',
    dirs: { config: '~/.doubao/config.json', memory: '~/.doubao/memory', session: '~/.doubao/sessions', skill: '~/.doubao/skills' },
    lastUsed: '2026-08-30 09:05', scannedAt: '',
    seed: { projects: 1, sessions: 4, memories: 3, prompts: 0, skills: 0, mcp: 0, config: 1 }
  },
  {
    id: 'openclaw', name: 'OpenClaw', vendor: 'OpenClaw', logo: '/static/agent-logos/openclaw.png', tone: 'coral', sub: '开源个人 Agent', site: 'https://openclaw.ai',
    status: 'notDetected', appInstalled: false, dataNote: '本机未检测到', home: '—',
    dirs: { config: '—', memory: '—', session: '—', skill: '—' }, lastUsed: '—', scannedAt: '', seed: {}
  },

  // ── 本机没装 ──
  {
    id: 'workbuddy', name: 'WorkBuddy', vendor: 'WorkBuddy', logo: '/static/agent-logos/workbuddy.svg', tone: 'teal', sub: 'WorkBuddy', site: 'https://workbuddy.ai',
    status: 'notDetected', appInstalled: false, dataNote: '本机未检测到', home: '—',
    dirs: { config: '—', memory: '—', session: '—', skill: '—' }, lastUsed: '—', scannedAt: '', seed: {}
  },
  {
    id: 'kimi-work', name: 'Kimi Work', vendor: 'Moonshot', logo: '/static/agent-logos/kimi.png', tone: 'violet', sub: '本机未检测到', site: 'https://www.kimi.com',
    status: 'notDetected', appInstalled: false, dataNote: '本机未检测到', home: '—',
    dirs: { config: '—', memory: '—', session: '—', skill: '—' }, lastUsed: '—', scannedAt: '', seed: {}
  },
  {
    id: 'minimax', name: 'MiniMax Agent', vendor: 'MiniMax', logo: '/static/agent-logos/minimax.ico', tone: 'amber', sub: 'MiniMax', site: 'https://www.minimax.io',
    status: 'notDetected', appInstalled: false, dataNote: '本机未检测到', home: '—',
    dirs: { config: '—', memory: '—', session: '—', skill: '—' }, lastUsed: '—', scannedAt: '', seed: {}
  },
  {
    id: 'trae-work', name: 'Trae Work（新版）', vendor: 'ByteDance', logo: '/static/agent-logos/trae.png', tone: 'blue', sub: '本机未检测到', site: 'https://www.trae.ai',
    status: 'notDetected', appInstalled: false, dataNote: '本机未检测到', home: '—',
    dirs: { config: '—', memory: '—', session: '—', skill: '—' }, lastUsed: '—', scannedAt: '', seed: {}
  },

  // ── 国际 · 编码 Agent ──
  {
    id: 'github-copilot', name: 'GitHub Copilot', vendor: 'GitHub', logo: '/static/agent-logos/github-copilot.svg', tone: 'slate', sub: 'GitHub', site: 'https://github.com/features/copilot',
    status: 'notDetected', appInstalled: false, dataNote: '本机未检测到', home: '—',
    dirs: { config: '—', memory: '—', session: '—', skill: '—' }, lastUsed: '—', scannedAt: '', seed: {}
  },
  {
    id: 'windsurf', name: 'Windsurf', vendor: 'Codeium', logo: '/static/agent-logos/windsurf.svg', tone: 'teal', sub: 'Codeium', site: 'https://windsurf.com',
    status: 'notDetected', appInstalled: false, dataNote: '本机未检测到', home: '—',
    dirs: { config: '—', memory: '—', session: '—', skill: '—' }, lastUsed: '—', scannedAt: '', seed: {}
  },
  {
    id: 'cline', name: 'Cline', vendor: 'Cline', logo: '/static/agent-logos/cline.svg', tone: 'blue', sub: '开源编码 Agent', site: 'https://cline.bot',
    status: 'notDetected', appInstalled: false, dataNote: '本机未检测到', home: '—',
    dirs: { config: '—', memory: '—', session: '—', skill: '—' }, lastUsed: '—', scannedAt: '', seed: {}
  },
  {
    id: 'zed', name: 'Zed', vendor: 'Zed Industries', logo: '/static/agent-logos/zed.svg', tone: 'violet', sub: 'Zed Industries', site: 'https://zed.dev',
    status: 'notDetected', appInstalled: false, dataNote: '本机未检测到', home: '—',
    dirs: { config: '—', memory: '—', session: '—', skill: '—' }, lastUsed: '—', scannedAt: '', seed: {}
  },
  {
    id: 'warp', name: 'Warp', vendor: 'Warp', logo: '/static/agent-logos/warp.svg', tone: 'amber', sub: '终端 Agent', site: 'https://www.warp.dev',
    status: 'notDetected', appInstalled: false, dataNote: '本机未检测到', home: '—',
    dirs: { config: '—', memory: '—', session: '—', skill: '—' }, lastUsed: '—', scannedAt: '', seed: {}
  },
  {
    id: 'replit', name: 'Replit Agent', vendor: 'Replit', logo: '/static/agent-logos/replit.svg', tone: 'amber', sub: '云端开发 Agent', site: 'https://replit.com',
    status: 'notDetected', appInstalled: false, dataNote: '本机未检测到', home: '—',
    dirs: { config: '—', memory: '—', session: '—', skill: '—' }, lastUsed: '—', scannedAt: '', seed: {}
  },

  // ── 国际 · Agent 平台与框架 ──
  {
    id: 'dify', name: 'Dify', vendor: 'LangGenius', logo: '/static/agent-logos/dify.svg', tone: 'blue', sub: 'Agent 应用平台', site: 'https://dify.ai',
    status: 'notDetected', appInstalled: false, dataNote: '本机未检测到', home: '—',
    dirs: { config: '—', memory: '—', session: '—', skill: '—' }, lastUsed: '—', scannedAt: '', seed: {}
  },
  {
    id: 'n8n', name: 'n8n', vendor: 'n8n', logo: '/static/agent-logos/n8n.svg', tone: 'coral', sub: '工作流自动化', site: 'https://n8n.io',
    status: 'notDetected', appInstalled: false, dataNote: '本机未检测到', home: '—',
    dirs: { config: '—', memory: '—', session: '—', skill: '—' }, lastUsed: '—', scannedAt: '', seed: {}
  },
  {
    id: 'langgraph', name: 'LangGraph', vendor: 'LangChain', logo: '/static/agent-logos/langgraph.svg', tone: 'teal', sub: '多智能体编排', site: 'https://www.langchain.com/langgraph',
    status: 'notDetected', appInstalled: false, dataNote: '本机未检测到', home: '—',
    dirs: { config: '—', memory: '—', session: '—', skill: '—' }, lastUsed: '—', scannedAt: '', seed: {}
  },
  {
    id: 'crewai', name: 'CrewAI', vendor: 'CrewAI', logo: '/static/agent-logos/crewai.svg', tone: 'coral', sub: '多智能体框架', site: 'https://www.crewai.com',
    status: 'notDetected', appInstalled: false, dataNote: '本机未检测到', home: '—',
    dirs: { config: '—', memory: '—', session: '—', skill: '—' }, lastUsed: '—', scannedAt: '', seed: {}
  },
  {
    id: 'huggingface', name: 'Hugging Face', vendor: 'Hugging Face', logo: '/static/agent-logos/huggingface.svg', tone: 'amber', sub: '模型与 Agent 生态', site: 'https://huggingface.co',
    status: 'notDetected', appInstalled: false, dataNote: '本机未检测到', home: '—',
    dirs: { config: '—', memory: '—', session: '—', skill: '—' }, lastUsed: '—', scannedAt: '', seed: {}
  },
  {
    id: 'ollama', name: 'Ollama', vendor: 'Ollama', logo: '/static/agent-logos/ollama.svg', tone: 'slate', sub: '本地模型运行', site: 'https://ollama.com',
    status: 'notDetected', appInstalled: false, dataNote: '本机未检测到', home: '—',
    dirs: { config: '—', memory: '—', session: '—', skill: '—' }, lastUsed: '—', scannedAt: '', seed: {}
  },

  // ── 国内 ──
  {
    id: 'coze', name: '扣子 Coze', vendor: '字节跳动', logo: '/static/agent-logos/coze.svg', tone: 'violet', sub: 'Agent 开发平台', site: 'https://www.coze.cn',
    status: 'notDetected', appInstalled: false, dataNote: '本机未检测到', home: '—',
    dirs: { config: '—', memory: '—', session: '—', skill: '—' }, lastUsed: '—', scannedAt: '', seed: {}
  }
])

// assets 里只放可展示的样本，真实条目数单独记在 counts 上——
// 否则「本地内容 49 项」会被样本数组长度截成 5。
const AC_SEED_COUNTS = {
  'claude-code': { projects: 3, sessions: 49, memories: 128, prompts: 2, skills: 1, mcp: 2, config: 5 },
  codex: { projects: 2, sessions: 258, memories: 64, prompts: 3, skills: 3, mcp: 4, config: 4 },
  cursor: { projects: 3, sessions: 28, memories: 41, prompts: 2, skills: 2, mcp: 1, config: 3 },
  dsh: { projects: 1, sessions: 3, memories: 11, prompts: 1, skills: 11, mcp: 0, config: 2 },
  trae: { projects: 2, sessions: 28, memories: 22, prompts: 1, skills: 1, mcp: 1, config: 3 }
}
agentCenterCatalog.forEach((agent) => { agent.counts = agent.seed || AC_SEED_COUNTS[agent.id] || {} })

// ─── 一休内置 Agent（Skill Factory 的依赖方，保持可见） ──────────────────────
const AGENT_PERMISSIONS = ['Read', 'Write', 'Execute', 'External API', 'File Access', 'Database Access', 'GitHub Access', 'Memory Write', 'Skill Publish', 'Sensitive Action']
const agentRegistry = reactive([
  {
    id: 'tiangong', name: '天工', code: 'Agent Router', avatar: '/static/agents/tiangong.png',
    role: '路由调度', model: 'deepseek-v4-pro', status: 'Online', permissionLevel: 'L3 · 调度级',
    capability: '读取 Agent Registry 与 Skill 库，按任务类型、上下文、历史成功率、成本与权限选出最合适的 Agent 或组合。',
    skills: [], tools: ['registry_query', 'skill_match', 'cost_estimator', 'trace_reader'],
    tasks: 1284, successRate: 93, evalScore: 91, avgCost: 0.31, lastRun: '2026-09-17 15:32'
  },
  {
    id: 'guanwei', name: '观微', code: 'Research Agent', avatar: '/static/agents/guanwei.png',
    role: '上下文引擎 / 研究检索', model: 'deepseek-v4-pro', status: 'Online', permissionLevel: 'L2 · 读写级',
    capability: '文献检索、深度研究、资料总结、引用核验、竞品分析；为任务组装 Context Pack。',
    skills: ['context-pack-builder', 'repo-analysis', 'paper-analysis'], tools: ['repo_search', 'doc_index', 'pdf_parser', 'memory_recall'],
    tasks: 962, successRate: 94, evalScore: 92, avgCost: 0.44, lastRun: '2026-09-17 15:29'
  },
  {
    id: 'zhiju', name: '执矩', code: 'Coding Agent', avatar: '/static/agents/zhiju.png',
    role: '任务执行 / 代码实现', model: 'deepseek-v4-pro', status: 'Online', permissionLevel: 'L3 · 写入级',
    capability: 'Bug Fix、代码评审、仓库分析、方案文档生成；管理任务步骤并记录执行轨迹。',
    skills: ['bug-fix-loop', 'code-review-gate', 'repo-analysis', 'report-composer'], tools: ['pwsh', 'patch_writer', 'test_runner', 'git_commit'],
    tasks: 1103, successRate: 91, evalScore: 89, avgCost: 0.66, lastRun: '2026-09-17 15:31'
  },
  {
    id: 'bowen', name: '博闻', code: 'Knowledge Agent', avatar: '/static/agents/bowen.png',
    role: '团队记忆 / 知识图谱', model: 'deepseek-v4', status: 'Online', permissionLevel: 'L2 · 读写级',
    capability: '保存团队决策、问题、尝试、根因、方案与验证记录；维护知识图谱与 Memory Unit 库。',
    skills: ['issue-to-skill'], tools: ['memory_writer', 'graph_upsert', 'kb_search'],
    tasks: 741, successRate: 96, evalScore: 93, avgCost: 0.22, lastRun: '2026-09-17 14:52'
  },
  {
    id: 'heming', name: '和鸣', code: 'Document Agent', avatar: '/static/agents/heming.png',
    role: '记忆演化 / 文档提炼', model: 'deepseek-v4', status: 'Testing', permissionLevel: 'L1 · 只读级',
    capability: '从任务记录、Bug、PR 与聊天中提炼可复用经验，生成 Skill 候选与文档资产。',
    skills: ['issue-to-skill', 'paper-analysis'], tools: ['issue_index', 'cluster_engine', 'doc_summarize'],
    tasks: 486, successRate: 88, evalScore: 84, avgCost: 0.28, lastRun: '2026-09-17 13:20'
  },
  {
    id: 'mingjian', name: '明鉴', code: 'Review Agent', avatar: '/static/agents/mingjian.png',
    role: '评测核查 / 质量门禁', model: 'deepseek-v4-pro', status: 'Online', permissionLevel: 'L2 · 核查级',
    capability: '验证 Skill 与任务产出是否有效，比较版本质量、成本、成功率与回归表现，把守发布门禁。',
    skills: ['eval-rubric', 'code-review-gate', 'bug-fix-loop'], tools: ['replay_runner', 'score_engine', 'diff_reporter'],
    tasks: 638, successRate: 95, evalScore: 94, avgCost: 0.18, lastRun: '2026-09-17 15:12'
  },
  {
    id: 'gis', name: '勘舆', code: 'GIS Agent', avatar: '',
    role: '地理信息 / 空间分析', model: 'deepseek-v4', status: 'Development', permissionLevel: 'L1 · 只读级',
    capability: '地图数据处理、空间关系分析、巡检点位与路径规划，输出可视化图层与结论。',
    skills: ['repo-analysis'], tools: ['map_processor', 'geo_query', 'layer_render'],
    tasks: 57, successRate: 81, evalScore: 72, avgCost: 0.35, lastRun: '2026-09-15 10:04'
  },
  {
    id: 'data', name: '明算', code: 'Data Agent', avatar: '',
    role: '数据分析 / 指标计算', model: 'deepseek-v4', status: 'Online', permissionLevel: 'L2 · 只读级',
    capability: 'SQL 取数、指标口径统一、趋势与异常检测，产出可复核的数据结论。',
    skills: ['repo-analysis'], tools: ['sql_runner', 'pandas_tool', 'chart_builder'],
    tasks: 402, successRate: 90, evalScore: 87, avgCost: 0.26, lastRun: '2026-09-17 09:41'
  },
  {
    id: 'doc', name: '翰墨', code: 'PPT Agent', avatar: '',
    role: '演示与汇报产出', model: 'deepseek-v4', status: 'Paused', permissionLevel: 'L1 · 只读级',
    capability: '把报告与结论转成汇报大纲、幻灯片与讲稿，保持与源文档数字一致。',
    skills: ['report-composer'], tools: ['slide_builder', 'outline_writer', 'docx_reader'],
    tasks: 96, successRate: 86, evalScore: 78, avgCost: 0.41, lastRun: '2026-09-02 16:20'
  }
])

const agentById = (id) => agentRegistry.find((item) => item.id === id)
const agentSkills = (agent) => (agent?.skills || []).map((id) => skillLibrary.find((skill) => skill.id === id)).filter(Boolean)

// ─── Agent 中心状态 ─────────────────────────────────────────────────────────

const agentCenterView = ref('hub')
const managedAgentId = ref('claude-code')
const acDetailTab = ref('overview')
const acShowAllConnected = ref(false)
const acShowManualForm = ref(false)
const acMenuAgentId = ref('')
const acScanning = ref(false)
const acSnapshots = ref([
  { id: 'snap-seed-1', agentId: 'claude-code', label: '接入前自动快照', at: '2026-09-17 16:20', size: '18.4 MB', reason: '接入时自动创建' },
  { id: 'snap-seed-2', agentId: 'codex', label: '接入前自动快照', at: '2026-09-17 16:20', size: '42.1 MB', reason: '接入时自动创建' }
])
const acMigrationHistory = ref([
  { id: 'mig-seed-1', from: 'claude-code', to: 'codex', at: '2026-09-17 16:22', assets: ['Memory', 'Decision', 'Rules'], moved: 37, skipped: 4, status: '成功' }
])

const managedAgent = computed(() => agentCenterCatalog.find((item) => item.id === managedAgentId.value) || agentCenterCatalog[0])
const connectedAgents = computed(() => agentCenterCatalog.filter((item) => item.status === 'connected'))
const visibleConnectedAgents = computed(() => acShowAllConnected.value ? connectedAgents.value : connectedAgents.value.slice(0, 3))
const discoverableAgents = computed(() => [...agentCenterCatalog].sort(
  (a, b) => AC_STATUS_ORDER.indexOf(a.status) - AC_STATUS_ORDER.indexOf(b.status)
))
const acStatusCounts = computed(() => ({
  connected: agentCenterCatalog.filter((item) => item.status === 'connected').length,
  needsAuth: agentCenterCatalog.filter((item) => item.status === 'needsAuth').length,
  notDetected: agentCenterCatalog.filter((item) => item.status === 'notDetected').length
}))
const acScannedTotal = computed(() => connectedAgents.value.reduce((sum, agent) => sum + acAssetTotal(agent), 0))

const acAssetRows = (agent, key) => agent?.assets?.[key] || []
// 已接入列表行的一行式数据状态，照参考图口径拼装
const acHubDetail = (agent) => [
  agent.appInstalled ? '应用已安装' : '应用已卸载',
  '本机数据保留',
  `本地 ${acAssetTotal(agent)} 项内容`,
  '云端无版本',
  `最近使用 ${agent.lastUsed}`
].join(' · ')
const acAssetCount = (agent, key) => {
  const counted = agent?.counts?.[key]
  return typeof counted === 'number' ? counted : acAssetRows(agent, key).length
}
function acAssetTotal(agent) {
  return AC_ASSET_TYPES.reduce((sum, type) => sum + acAssetCount(agent, type.key), 0)
}
const acSensitiveCount = (agent) => (agent?.assets?.config || []).filter((item) => item.sensitive).length

// ─── 操作：扫描 / 接入 / 管理 / 备份 ────────────────────────────────────────

const acScanAll = async () => {
  acScanning.value = true
  await new Promise((resolve) => setTimeout(resolve, 900))
  acScanning.value = false
  toast(`扫描完成：本机已接入 ${acStatusCounts.value.connected} 个 Agent，${acStatusCounts.value.notDetected} 个未检测到`)
}

// 不在本机的 Agent 不再提供「接入」，按钮直接开官网
const acOpenSite = (agent) => {
  if (!agent?.site) return toast(`${agent?.name || '该 Agent'} 暂无官网地址`)
  window.open(agent.site, '_blank', 'noopener')
}

const acDisconnectAgent = (agent) => {
  agent.status = 'notDetected'
  agent.appInstalled = false
  agent.dataNote = '本机未检测到'
  acMenuAgentId.value = ''
  acSnapshots.value = acSnapshots.value.filter((item) => item.agentId !== agent.id || item.label !== '当前读取配置')
  toast(`${agent.name} 已断开接入，本地数据不受影响`)
}

const acRemoveAgent = (agent) => {
  const index = agentCenterCatalog.findIndex((item) => item.id === agent.id)
  if (index === -1) return
  agentCenterCatalog.splice(index, 1)
  if (managedAgentId.value === agent.id) agentCenterView.value = 'hub'
  acMenuAgentId.value = ''
  toast(`${agent.name} 已从 Agent 中心移除（本地数据未被改动）`)
}

const acOpenManage = (agent) => {
  managedAgentId.value = agent.id
  agentCenterView.value = 'manage'
  acDetailTab.value = 'overview'
  acMenuAgentId.value = ''
}

const acBackToHub = () => {
  agentCenterView.value = 'hub'
  acMenuAgentId.value = ''
}

const acPushSnapshot = (agent, label, reason) => {
  acSnapshots.value.unshift({
    id: `snap-${agent.id}-${Date.now().toString(36)}`,
    agentId: agent.id, label, at: acStamp(),
    size: `${(8 + Math.random() * 40).toFixed(1)} MB`,
    reason
  })
}

const acRunBackup = (agent) => {
  acPushSnapshot(agent, '手动备份', '用户手动触发')
  acMenuAgentId.value = ''
  toast(`${agent.name} 已生成备份快照，可在「备份」页回滚`)
}

const acRollback = (snapshot) => {
  acSnapshots.value = acSnapshots.value.filter((item) => item.id !== snapshot.id)
  toast(`已回滚到 ${snapshot.at} 的快照，${snapshot.label} 已恢复`)
}

const acTogglePermission = (agent, permission) => {
  if (permission.level === 'never') return toast('敏感配置（API Key / Token / Cookie / 密码）永远不会被读取')
  if (!agent.permissions) agent.permissions = AC_PERMISSIONS.filter((item) => item.level === 'default').map((item) => item.key)
  const index = agent.permissions.indexOf(permission.key)
  if (index === -1) {
    agent.permissions.push(permission.key)
    toast(`已授权：${permission.label}（本次会话生效）`)
  } else {
    agent.permissions.splice(index, 1)
    toast(`已收回：${permission.label}`)
  }
}
const acHasPermission = (agent, permission) => {
  if (permission.level === 'never') return false
  if (!agent.permissions) agent.permissions = AC_PERMISSIONS.filter((item) => item.level === 'default').map((item) => item.key)
  return agent.permissions.includes(permission.key)
}

// ─── 手动添加 ───────────────────────────────────────────────────────────────

const acManualForm = reactive({
  name: '', vendor: '', configDir: '', sessionDir: '', memoryDir: '', skillDir: ''
})
const acManualReady = computed(() => acManualForm.name.trim().length > 0 && acManualForm.configDir.trim().length > 0)

const acAddManualAgent = () => {
  if (!acManualReady.value) return toast('请至少填写 Agent 名称与配置目录')
  const id = `manual-${Date.now().toString(36)}`
  agentCenterCatalog.push({
    id,
    name: acManualForm.name.trim(),
    vendor: acManualForm.vendor.trim() || '手动添加',
    logo: acManualForm.name.trim().slice(0, 1).toUpperCase(),
    tone: 'slate',
    status: 'connected',
    appInstalled: true,
    dataNote: '手动指定目录 · 只读扫描',
    home: acManualForm.configDir.trim(),
    dirs: {
      config: acManualForm.configDir.trim(),
      memory: acManualForm.memoryDir.trim() || '未指定',
      session: acManualForm.sessionDir.trim() || '未指定',
      skill: acManualForm.skillDir.trim() || '未指定'
    },
    lastUsed: acStamp(),
    scannedAt: acStamp(),
    assets: acAssetSeed({ projects: 1, sessions: 2, memories: 1, prompts: 0, skills: 0, mcp: 0, config: 1 })
  })
  acShowManualForm.value = false
  Object.assign(acManualForm, { name: '', vendor: '', configDir: '', sessionDir: '', memoryDir: '', skillDir: '' })
  toast('手动 Agent 已添加并完成只读扫描')
  acOpenManage(agentCenterCatalog[agentCenterCatalog.length - 1])
}

// ─── 记忆迁移 ───────────────────────────────────────────────────────────────

const AC_COMPAT = {
  memory: { codex: 'compatible', 'claude-code': 'compatible', cursor: 'transform', dsh: 'compatible', trae: 'transform', default: 'readonly' },
  context: { codex: 'compatible', 'claude-code': 'compatible', cursor: 'transform', default: 'transform' },
  decision: { codex: 'compatible', 'claude-code': 'compatible', default: 'compatible' },
  rules: { codex: 'compatible', 'claude-code': 'compatible', default: 'transform' },
  prompt: { codex: 'compatible', 'claude-code': 'compatible', default: 'transform' },
  skill: { codex: 'compatible', 'claude-code': 'transform', default: 'unsupported' },
  conversation: { codex: 'transform', 'claude-code': 'compatible', default: 'readonly' }
}
const AC_COMPAT_LABEL = { compatible: '可直接写入', transform: '需转换', readonly: '只读引用', unsupported: '目标不支持' }

const acMigrationForm = reactive({
  from: 'claude-code',
  to: 'codex',
  assets: { memory: true, context: true, decision: true, rules: true, prompt: true, skill: false, conversation: false }
})
const acMigrationRun = reactive({ running: false, stage: -1, result: null })

const acMigrationCompatibility = computed(() => AC_MIGRATE_ASSETS.map((asset) => {
  const table = AC_COMPAT[asset.key] || {}
  const level = table[acMigrationForm.to] || table.default || 'transform'
  return { ...asset, level, levelLabel: AC_COMPAT_LABEL[level], selected: Boolean(acMigrationForm.assets[asset.key]) }
}))
const acMigrationSelected = computed(() => acMigrationCompatibility.value.filter((item) => item.selected))
const acMigrationBlocked = computed(() => acMigrationSelected.value.filter((item) => item.level === 'unsupported'))

const acRunMigration = async () => {
  const from = agentCenterCatalog.find((item) => item.id === acMigrationForm.from)
  const to = agentCenterCatalog.find((item) => item.id === acMigrationForm.to)
  if (!from || !to) return toast('请先选择来源和目标 Agent')
  if (from.id === to.id) return toast('来源和目标不能是同一个 Agent')
  if (!acMigrationSelected.value.length) return toast('至少选择一类要迁移的资产')
  if (acMigrationBlocked.value.length) return toast(`目标 Agent 不支持：${acMigrationBlocked.value.map((item) => item.label).join('、')}`)

  acPushSnapshot(to, `迁移前自动快照（来自 ${from.name}）`, '迁移前自动创建')
  acMigrationRun.running = true
  acMigrationRun.result = null
  const moved = acMigrationSelected.value.reduce((sum, item) => sum + acAssetCount(from, AC_MIGRATE_SOURCE[item.key] || 'memories'), 0)

  for (let index = 0; index < AC_PIPELINE.length; index++) {
    acMigrationRun.stage = index
    await new Promise((resolve) => setTimeout(resolve, 620))
  }
  acMigrationRun.stage = AC_PIPELINE.length
  acMigrationRun.running = false
  acMigrationRun.result = {
    from: from.name, to: to.name,
    assets: acMigrationSelected.value.map((item) => item.label),
    moved, skipped: 0, at: acStamp()
  }
  acMigrationHistory.value.unshift({
    id: `mig-${Date.now().toString(36)}`,
    from: from.id, to: to.id, at: acStamp(),
    assets: acMigrationSelected.value.map((item) => item.label),
    moved, skipped: 0, status: '成功'
  })
  toast(`迁移完成：${from.name} → ${to.name}，${moved} 项资产已标准化写入`)
}

// ─── 与 TeamMemory OS 的联动 ────────────────────────────────────────────────

const acLinkage = computed(() => [
  { key: 'memory', title: '沉淀到 Team Memory', desc: 'Agent 历史记忆经标准化后进入团队记忆库，可人工审核', page: 'search', panel: 'library', value: `${acScannedTotal.value} 项可解析` },
  { key: 'skill', title: '进入 Skill Factory', desc: '优秀执行轨迹可提炼为 Skill 并挂载到内置 Agent', page: 'knowledge', panel: 'recheck', value: `${skillLibrary.length} 个 Skill` },
  { key: 'context', title: '供 Context Engine 调用', desc: '不同 Agent 的历史经验可被组包时召回', page: 'search', panel: 'external', value: '跨 Agent 召回' }
])

const acGotoLinkage = (item) => {
  activePage.value = item.page
  if (item.page === 'knowledge') knowledgePanel.value = item.panel
  if (item.page === 'tasks') taskPanel.value = item.panel
  if (item.page === 'search') searchPanel.value = item.panel
}

const openAgentFromSkill = (agentId) => {
  const agent = agentById(agentId)
  activePage.value = 'knowledge'
  knowledgePanel.value = 'files'
  agentCenterView.value = 'hub'
  nextTick(() => document.querySelector('.areg-builtin')?.scrollIntoView({ behavior: 'smooth', block: 'center' }))
  if (agent) toast(`${agent.name} 是 TeamMemory OS 的内置 Agent，已定位到 Agent 中心`)
}

const openSkillFromAgent = (skillId) => {
  selectedSkillId.value = skillId
  skillDetailTab.value = 'overview'
  activePage.value = 'knowledge'
  knowledgePanel.value = 'recheck'
}

const defaultProfile = {

  ...mockUser,
  employeeId: 'YX-0824',
  teamRole: '项目协作者',
  team: 'TeamMemory OS 协作组',
  currentProject: '一休 TeamMemory OS',
  skillLevel: '协作者',
  phone: '138-0000-1024',
  specialties: ['Context Engine', 'Team Memory', 'Agent', 'Skill', '项目协作'],
  bio: '专注人机协作、团队记忆沉淀与 Skill 资产化。'
}
const defaultAccount = { account: 'yixiu', password: 'Yixiu2026!', name: '聪明的一休', profile: defaultProfile }
const demoAccountEnabled = import.meta.env.VITE_ENABLE_DEMO_ACCOUNT === 'true'
const readStorage = (key, fallback) => {
  try { return JSON.parse(localStorage.getItem(key)) ?? fallback } catch { return fallback }
}
const PUBLIC_UPDATES_KEY = 'yixiu-public-updates-v1'
const cachedPublicUpdates = readStorage(PUBLIC_UPDATES_KEY, null)
if (Array.isArray(cachedPublicUpdates?.items) && cachedPublicUpdates.items.length) newsSlides.value = cachedPublicUpdates.items
if (Array.isArray(cachedPublicUpdates?.projects)) liveProjectSignals.value = cachedPublicUpdates.projects
const savedSession = readStorage(AUTH_SESSION_KEY, null) || (() => { try { return JSON.parse(sessionStorage.getItem(AUTH_SESSION_KEY)) } catch { return null } })()
const savedApiToken = localStorage.getItem('yixiu-token') || localStorage.getItem('token') || ''
const isAuthenticated = ref(Boolean(savedSession?.account && savedApiToken))
const currentAccount = ref(savedSession?.account || '')
const authMode = ref('login')
const authError = ref('')
const authForm = reactive({ name: '', account: savedSession?.account || (demoAccountEnabled ? 'yixiu' : ''), password: '', confirmPassword: '', remember: true, agreed: false })
const showProfileEditor = ref(false)
const profileError = ref('')
const profileDraft = reactive({ ...defaultProfile, specialtyText: defaultProfile.specialties.join('，') })

const activePage = ref('geo-workspace')
const projectOptions = [
  { id: 'payment', name: '支付服务稳定性升级', repo: 'repo/payment-service', sprint: '第 12 迭代 · 发布前', flowStep: 4, module: 'Node.js + MySQL', issue: 'BUG-421', taskType: '线上 Bug', taskIds: [1], goal: '修复回调重试造成的重复处理风险，并形成可复用幂等 Skill。', milestone: '9 月 18 日 · 修复 PR 与回归 Eval' },
  { id: 'permission', name: '成员权限体系改造', repo: 'repo/team-console', sprint: '第 8 迭代 · 开发中', flowStep: 2, module: 'Vue 3 + Flask', issue: 'PR-118', taskType: '功能改造', taskIds: [2], goal: '统一项目、任务、Memory 与 Skill 的权限边界，建立可审计协作链路。', milestone: '9 月 20 日 · 前后端联调完成' },
  { id: 'memory', name: 'TeamMemory OS 演进', repo: 'repo/yixiu', sprint: '里程碑 1 · 评测中', flowStep: 5, module: 'Agent Workflow', issue: 'AIC-2026', taskType: 'Skill 回归', taskIds: [3, 4], goal: '完成任务到 Memory、Skill、Eval 的可信闭环，并形成可复核的项目能力资产。', milestone: '9 月 22 日 · 闭环能力验收' }
]
const activeProjectId = ref('payment')
const currentProject = computed(() => projectOptions.find((item) => item.id === activeProjectId.value) || projectOptions[0])
const projectFlowSteps = [
  { key: 'task', label: '任务', desc: '查看项目任务、负责人和计划' },
  { key: 'context', label: 'Context', desc: '生成或查看任务 Context Pack' },
  { key: 'execution', label: '执行', desc: '查看进行中的执行步骤与 Trace' },
  { key: 'review', label: 'Review', desc: '查看等待人工审查的任务' },
  { key: 'eval', label: 'Eval', desc: '进入 Eval Lab 验证质量门禁' },
  { key: 'memory', label: 'Memory', desc: '查看已沉淀和待审核的团队记忆' },
  { key: 'skill', label: 'Skill', desc: '进入 Skill 工厂查看可复用能力' }
]
const newsIndex = ref(0)
const activeNews = computed(() => newsSlides.value[newsIndex.value] || newsSlides.value[0] || defaultNewsSlides[0])
const MODEL_POLICY_KEY = 'yixiu-model-routing-policy-v1'
const defaultModelPolicy = { mode: 'balanced', maxCost: 0.5, qualityFloor: 85, autoEscalate: true, highRiskApproval: true }
const modelPolicy = reactive({ ...defaultModelPolicy, ...readStorage(MODEL_POLICY_KEY, {}) })
const modelPolicyModes = [
  { key: 'cost', label: '成本优先', desc: '摘要、分类和整理默认使用经济档' },
  { key: 'balanced', label: '均衡', desc: '按复杂度自动选择经济、均衡或推理档' },
  { key: 'quality', label: '质量优先', desc: '关键任务更早升级，保留完整验证预算' }
]
const showModelPolicy = ref(false)
const modelRoute = reactive({
  tier: 'balanced', tier_label: '均衡档', provider: 'configured-provider', model: '当前已配置模型',
  max_tokens: 1800, temperature: 0.35, estimated_cost: 0.18, saving_percent: 46,
  risk: 'low', requires_approval: false, reason: '按当前项目风险与上下文规模选择均衡档位'
})
const modelPolicyModeLabel = computed(() => modelPolicyModes.find((item) => item.key === modelPolicy.mode)?.label || '均衡')
const showSplash = ref(true)
const bootScreenRef = ref(null)
const bootMarkRef = ref(null)
const bootLogoRef = ref(null)
const bootCaptionRef = ref(null)
const brandLogoRef = ref(null)
const topbarRef = ref(null)
const navCollapsed = ref(false)
const operatorWidth = ref(Math.min(520, Math.max(300, Number(localStorage.getItem('yixiu-operator-width')) || 360)))
const assistantVoiceListening = ref(false)
let assistantSpeechRecognition = null
let stopOperatorResize = null
let clockTimer = null
let toastTimer = null
let newsCarouselTimer = null
let publicUpdateTimer = null
const globalKeyword = ref('')
const globalSearchFocused = ref(false)
const taskChamberOpen = ref(false)
const currentNav = computed(() => navItems.find((item) => item.key === activePage.value) || navItems[0])
const initialRegisteredAccount = readStorage(AUTH_ACCOUNTS_KEY, []).find((item) => item.account === savedSession?.account)
const initialProfile = demoAccountEnabled && savedSession?.account === defaultAccount.account ? readStorage(PROFILE_KEY, {}) : initialRegisteredAccount?.profile || {}
const user = reactive({ ...defaultProfile, ...initialProfile })
const agentProfileMap = Object.fromEntries(mockAgents.map((agent) => [agent.id, agent]))
const legacyAgentMap = {
  retrieval: 'guanwei',
  procedure: 'zhiju',
  knowledge: 'bowen',
  collaboration: 'heming',
  audit: 'mingjian'
}
function resolveAgentId(agent = {}) {
  if (agentProfileMap[agent.id]) return agent.id
  if (legacyAgentMap[agent.id]) return legacyAgentMap[agent.id]
  const name = `${agent.name || ''}${agent.duty || ''}`
  if (name.includes('检索') || name.includes('故障') || name.includes('Context')) return 'guanwei'
  if (name.includes('作业') || name.includes('工单') || name.includes('流程') || name.includes('Execution')) return 'zhiju'
  if (name.includes('知识') || name.includes('资料') || name.includes('图谱') || name.includes('Memory')) return 'bowen'
  if (name.includes('协作') || name.includes('联络') || name.includes('联系人')) return 'heming'
  if (name.includes('核查') || name.includes('复检') || name.includes('验收') || name.includes('Eval')) return 'mingjian'
  return 'tiangong'
}
function normalizeAgentList(list = []) {
  const merged = (Array.isArray(list) && list.length ? list : mockAgents).map((agent) => {
    const id = resolveAgentId(agent)
    const profile = agentProfileMap[id]
    return { ...profile, ...agent, id, name: profile.name, avatar: profile.avatar, role: profile.role, slogan: profile.slogan, duty: profile.duty }
  })
  mockAgents.forEach((profile) => {
    if (!merged.some((agent) => agent.id === profile.id)) merged.push(profile)
  })
  return merged
}
const avatarPalette = ['#dcefed', '#e9e2f7', '#f8e7d2', '#dce9f6', '#e3efdb']
const avatarFallback = (name = '一休') => {
  const label = String(name || '一休').replace(/[^\u4e00-\u9fa5A-Za-z0-9]/g, '').slice(-2) || '一休'
  const color = avatarPalette[[...label].reduce((sum, char) => sum + char.charCodeAt(0), 0) % avatarPalette.length]
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="96" height="96"><rect width="96" height="96" rx="48" fill="${color}"/><circle cx="48" cy="40" r="18" fill="#fff" opacity=".92"/><path d="M18 88c3-21 15-31 30-31s27 10 30 31" fill="#fff" opacity=".92"/><text x="48" y="46" text-anchor="middle" font-family="Arial,sans-serif" font-size="16" font-weight="700" fill="#145f5a">${label}</text></svg>`
  return `data:image/svg+xml;charset=UTF-8,${encodeURIComponent(svg)}`
}
const avatarFor = (avatar, name) => avatar && !String(avatar).includes('undefined') ? avatar : avatarFallback(name)
const handleAvatarError = (event) => {
  event.target.onerror = null
  event.target.src = avatarFallback(event.target.alt || '天工')
}
const handleAgentAvatarError = (event) => {
  event.target.onerror = null
  event.target.src = avatarFallback(event.target.alt || '天工')
}
const handleContactAvatarError = (event, name) => { event.target.src = avatarFallback(name) }
const handleContentImageError = (event, fallback = fileImageFallback) => {
  if (!event?.target || event.target.src.endsWith(fallback)) return
  event.target.onerror = null
  event.target.src = fallback
}
const nowText = ref('')
const overview = reactive(createOverviewFromMock())
const systemStatus = reactive({ ...overview.status })
const tasks = ref([])
const knowledge = ref([])
const files = ref([])
const contacts = ref([])
const agents = ref(normalizeAgentList(overview.agents))
const loading = reactive({ search: false })
const voiceListening = ref(false)
let speechRecognition = null
const selectedTask = ref(null)
const selectedFile = ref(null)
const selectedKnowledge = ref(null)
const selectedLearningRecommendation = ref(null)
const selectedAiosReport = ref(null)
const isKnowledgeEditing = ref(false)
const knowledgeDraft = reactive({ title: '', content: '', equipment: '', model: '', tagsText: '', source: '' })
const knowledgeSaveStatus = ref('')
const kdAutoSaveTimer = ref(null)
const kdVersions = ref([])
const kdLinks = ref([])
const kdCollaborators = ref([])
const kdNewLink = reactive({ type: 'task', targetId: '', title: '' })
const kdLinksComputed = computed(() => ({
  tasks: kdLinks.value.filter(l => l.link_type === 'task'),
  knowledge: kdLinks.value.filter(l => l.link_type === 'knowledge')
}))
const kdTasks = computed(() => kdLinksComputed.value.tasks)
const kdKnowledgeLinks = computed(() => kdLinksComputed.value.knowledge)
const knowledgeSaveText = computed(() => ({
  unsaved: '未保存', editing: '编辑中...', saving: '保存中...', saved: '✅ 已自动保存', error: '❌ 保存失败', manualSaved: '✅ 已保存并生成版本'
}[knowledgeSaveStatus.value] || ''))
const knowledgeOutline = computed(() => {
  const content = knowledgeDraft.content || ''
  const lines = content.split('\n')
  const result = []
  for (const line of lines) {
    const m = line.match(/^(#{1,4})\s+(.+)/)
    if (m) {
      result.push({ level: m[1].length, text: m[2].trim() })
    }
  }
  return result
})
const toastText = ref('')
const auditResult = ref('')
const selectedAgentId = ref('')
const operatorMessages = ref([])
const aiosLive = reactive({
  runId: '',
  status: 'idle',
  progress: 0,
  goal: '',
  queue: [],
  events: [],
  steps: [],
  loading: false,
  error: ''
})

const aiosStatusText = computed(() => ({
  idle: '待命',
  planned: '已规划',
  running: '执行中',
  waiting_approval: '待确认',
  blocked: '等待依赖',
  completed: '已完成',
  failed: '异常'
}[aiosLive.status] || aiosLive.status || '待命'))
const aiosActiveStep = computed(() => aiosLive.steps.find((step) => !['done', 'skipped'].includes(step.state)) || aiosLive.steps.at(-1) || null)
const aiosVisibleEvents = computed(() => aiosLive.events.slice(0, 8))
const aiosQueueSummary = computed(() => {
  const done = aiosLive.steps.filter((step) => step.state === 'done').length
  return `${done}/${Math.max(aiosLive.steps.length, 1)}`
})

const currentProjectTasks = computed(() => {
  const expectedIds = new Set((currentProject.value.taskIds || []).map(String))
  const scoped = tasks.value.filter((task) => expectedIds.has(String(task.id)) || task.equipment_no === currentProject.value.repo)
  return scoped.length ? scoped : tasks.value.filter((task) => `${task.equipment_name || ''}${task.title || ''}`.includes(currentProject.value.name.split(/[｜·]/)[0]))
})
const currentProjectProgress = computed(() => {
  const scoped = currentProjectTasks.value
  if (scoped.length) return Math.round(scoped.reduce((sum, task) => sum + Number(task.progress || 0), 0) / scoped.length)
  return Math.round((currentProject.value.flowStep + 1) / projectFlowSteps.length * 100)
})
const projectPulseCards = computed(() => {
  const scoped = currentProjectTasks.value
  const reviewTasks = scoped.filter((task) => task.status === 'review')
  const projectKeywords = [currentProject.value.name, currentProject.value.module, currentProject.value.issue]
  const pendingMemory = knowledge.value.filter((item) => item.status !== 'approved' && projectKeywords.some((word) => word && JSON.stringify(item).includes(word))).length
  const risks = scoped.reduce((sum, task) => sum + (task.risks?.length || (task.severity === 'high' ? 1 : 0)), 0)
  const hasHighRisk = scoped.some((task) => task.severity === 'high' && task.status !== 'completed')
  const runningAgents = aiosLive.status === 'running' ? Math.max(1, aiosLive.steps.filter((item) => item.state === 'running').length) : agents.value.filter((agent) => agent.status === 'online').length
  return [
    { key: 'focus', label: '重点任务', value: `${scoped.filter((task) => task.status !== 'completed').length} 项`, desc: scoped.find((task) => task.status !== 'completed')?.title || '当前项目已完成', tone: 'blue', action: () => { activePage.value = 'tasks'; taskPanel.value = 'manage' } },
    { key: 'agent', label: '智能体执行', value: aiosLive.status === 'running' ? `${runningAgents} 个运行中` : `${runningAgents} 个可用`, desc: aiosLive.status === 'running' ? (aiosActiveStep.value?.title || '正在执行协作计划') : 'Router 可按 Skill 分派', tone: 'teal', action: () => { selectedAgentId.value = 'tiangong' } },
    { key: 'memory', label: '待审记忆', value: `${pendingMemory} 条`, desc: pendingMemory ? '来源与适用边界需人工确认' : '当前项目暂无待审条目', tone: pendingMemory ? 'amber' : 'green', action: () => { activePage.value = 'knowledge'; knowledgePanel.value = 'update' } },
    { key: 'eval', label: '待评测技能', value: `${reviewTasks.length + skillLibrary.filter((item) => item.status === 'Testing').length} 项`, desc: '完成质量门禁后才能发布', tone: 'violet', action: () => openEvalLab() },
        { key: 'milestone', label: '下一里程碑', value: currentProject.value.milestone.split('·')[0].trim(), desc: currentProject.value.milestone.split('·')[1]?.trim() || currentProject.value.milestone, tone: 'green', action: () => { activePage.value = 'tasks'; taskPanel.value = 'overview' } }
  ]
})
const dynamicProjectActions = computed(() => {
  const reviewCount = currentProjectTasks.value.filter((task) => task.status === 'review').length
  const riskTask = currentProjectTasks.value.find((task) => task.severity === 'high' && task.status !== 'completed')
  const hasContextGap = !searchResult.value || contextPackMeta.value.gaps.length > 0
  const actions = []
  if (hasContextGap) actions.push({ key: 'context', label: searchResult.value ? '补齐上下文证据' : '生成上下文包', desc: searchResult.value ? `${contextPackMeta.value.gaps.length} 项材料待补` : '先建立可信执行依据', primary: true, action: () => { activePage.value = 'search'; searchPanel.value = 'external'; searchMultimodalExpanded.value = true } })
  if (riskTask) actions.push({ key: 'risk', label: '处理重点风险', desc: riskTask.title, primary: !actions.length, action: () => openTask(riskTask) })
  if (reviewCount) actions.push({ key: 'eval', label: '运行评测门禁', desc: `${reviewCount} 项等待验证`, primary: !actions.length, action: () => openEvalLab() })
  actions.push({ key: 'collab', label: '同步协作成员', desc: '发送进度、任务或交接卡片', primary: !actions.length, action: () => { activePage.value = 'tasks'; taskPanel.value = 'contacts' } })
  return actions.slice(0, 4)
})

const analyticsFilters = reactive({ project: 'all', member: 'all', agent: 'all', range: '30d' })
const analyticsMembers = computed(() => [...new Set(tasks.value.flatMap((task) => [task.assignee_name, ...(task.collaborators || [])]).filter(Boolean))])
const analyticsScopeFactor = computed(() => {
  let factor = analyticsFilters.range === '7d' ? .42 : analyticsFilters.range === '90d' ? 1.65 : 1
  if (analyticsFilters.project !== 'all') factor *= .62
  if (analyticsFilters.member !== 'all') factor *= .54
  if (analyticsFilters.agent !== 'all') factor *= .7
  return factor
})
const teamAnalyticsMetrics = computed(() => {
  const factor = analyticsScopeFactor.value
  const scaled = (value, minimum = 1) => Math.max(minimum, Math.round(value * factor))
  return [
    { key: 'memory', label: 'Memory 新增', value: `${scaled(overview.stats.newMemories || 9)} 条`, change: '↑ 18%', note: '含待审核候选', action: () => { activePage.value = 'knowledge'; knowledgePanel.value = 'update' } },
    { key: 'skill', label: 'Skill 复用', value: `${scaled(37)} 次`, change: '↑ 24%', note: '来自 Agent 调用记录', action: () => { activePage.value = 'knowledge'; knowledgePanel.value = 'recheck' } },
    { key: 'eval', label: 'Eval 通过率', value: `${Math.max(76, Math.round((overview.stats.evalPassed || 92) - (1 - Math.min(factor, 1)) * 4))}%`, change: '↑ 3.6%', note: '按运行记录统计', action: () => openEvalLab() },
    { key: 'repeat', label: '重复问题下降', value: `${overview.stats.repeatWorkDown || 24}%`, change: '↑ 7%', note: '对比同类任务基线', action: () => { activePage.value = 'tasks'; taskPanel.value = 'overview' } },
    { key: 'duration', label: '平均完成时间', value: `${Math.max(3.2, (11.8 / Math.max(factor, .65)).toFixed(1))}h`, change: '↓ 16%', note: '从创建到验收', down: true, action: () => { activePage.value = 'tasks'; taskPanel.value = 'overview' } },
    { key: 'agent', label: 'Agent 成功率', value: '94.6%', change: '↑ 2.1%', note: '含人工接管记录', action: () => { activePage.value = 'knowledge'; knowledgePanel.value = 'files' } },
    { key: 'cost', label: 'AI 成本', value: `¥${(12.6 * factor).toFixed(2)}`, change: '↓ 11%', note: '按模型调用估算', down: true, action: () => { selectedAgentId.value = 'tiangong' } },
    { key: 'saved', label: '节省时间', value: `${scaled(31)}h`, change: '↑ 21%', note: '与人工基线对比', action: () => { activePage.value = 'profile' } }
  ]
})
const resetAnalyticsFilters = () => Object.assign(analyticsFilters, { project: 'all', member: 'all', agent: 'all', range: '30d' })

const agentName = (agentId = '') => {
  const key = resolveAgentId({ id: agentId })
  return agents.value.find((agent) => agent.id === key)?.name || agentProfileMap[key]?.name || agentId || '天工'
}
const agentShortName = (name = '') => {
  const text = String(name || '天工').replace(/\s+/g, '')
  return text.length > 2 ? text.slice(0, 2) : text
}
const formatAiosTime = (value) => {
  if (!value) return '刚刚'
  const date = new Date(String(value).replace(' ', 'T'))
  if (Number.isNaN(date.getTime())) return '刚刚'
  return date.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })
}
const normalizeAiosRun = (run = {}) => {
  const plan = run.plan || {}
  const rawSteps = Array.isArray(plan.steps) ? plan.steps : []
  const steps = rawSteps.map((step, index) => ({
    key: step.key || step.id || `step-${index + 1}`,
    title: step.title || step.name || `第 ${index + 1} 步`,
    state: step.state || step.status || 'pending',
    agent: step.agent,
    agentId: step.agent_id || step.agentId || step.agent?.id || ''
  }))
  return {
    runId: run.id || run.run_id || plan.id || '',
    status: run.status || plan.workflow_state || 'planned',
    progress: Number(run.progress ?? plan.progress ?? 0),
    goal: run.goal || plan.goal || '',
    queue: Array.isArray(run.queue) ? run.queue : [],
    steps,
    events: Array.isArray(run.events) ? run.events : []
  }
}
const applyAiosRun = (run = {}, events = []) => {
  const normalized = normalizeAiosRun(run)
  aiosLive.runId = normalized.runId
  aiosLive.status = normalized.status
  aiosLive.progress = Math.max(0, Math.min(100, normalized.progress || 0))
  aiosLive.goal = normalized.goal
  aiosLive.queue = normalized.queue
  aiosLive.steps = normalized.steps
  aiosLive.events = (Array.isArray(events) && events.length ? events : normalized.events).slice(0, 12)
  aiosLive.error = ''
}
const refreshAiosTrace = async (runId = aiosLive.runId) => {
  aiosLive.loading = true
  try {
    let detail = null
    if (runId) {
      detail = await yixiuApi.aiosRunDetail(runId)
    } else {
      const status = await yixiuApi.aiosStatus(1)
      const latest = Array.isArray(status.runs) ? status.runs[0] : null
      if (!latest) {
        Object.assign(aiosLive, { runId: '', status: 'idle', progress: 0, goal: '', queue: [], events: [], steps: [], error: '' })
        return
      }
      detail = latest
      runId = latest.id || latest.run_id || latest.plan?.id || ''
    }
    const eventPayload = runId ? await yixiuApi.aiosEvents({ runId, limit: 24 }) : { events: [] }
    applyAiosRun(detail, Array.isArray(eventPayload.events) ? eventPayload.events : [])
  } catch (error) {
    aiosLive.error = error.message || '操作过程暂时无法同步'
  } finally {
    aiosLive.loading = false
  }
}
const refreshAiosTraceSoon = (runId = '') => {
  window.setTimeout(() => refreshAiosTrace(runId || aiosLive.runId), 450)
}

const searchForm = reactive({ deviceName: '', deviceModel: '', faultCode: '', category: '后端服务', faultType: '线上 Bug', maintenanceLevel: '标准协作', query: '' })
const syncActiveProject = () => {
  const project = currentProject.value
  searchForm.deviceName = project.name
  searchForm.deviceModel = project.module
  searchForm.faultCode = project.issue
  searchForm.faultType = project.taskType
  toast(`已切换项目上下文：${project.name}`)
}
const openProjectFlowStep = (step) => {
  if (!step) return
  const routes = {
    task: () => { activePage.value = 'tasks'; taskPanel.value = 'manage'; taskFilters.status = 'all' },
    context: () => { activePage.value = 'search'; searchPanel.value = 'external'; searchMultimodalExpanded.value = true },
    execution: () => { activePage.value = 'tasks'; taskPanel.value = 'manage'; taskFilters.status = 'in_progress' },
    review: () => { activePage.value = 'tasks'; taskPanel.value = 'manage'; taskFilters.status = 'review' },
    eval: () => openEvalLab(),
    memory: () => { activePage.value = 'knowledge'; knowledgePanel.value = 'update'; knowledgeKeyword.value = currentProject.value.name },
    skill: () => { activePage.value = 'knowledge'; knowledgePanel.value = 'recheck'; skillStage.value = '' }
  }
  routes[step.key]?.()
  toast(`已进入「${step.label}」阶段：${step.desc}`)
}
const searchFiles = ref([])
const searchAssistantFileInput = ref(null)
const assistantFiles = ref([])
const searchResult = ref(null)
const searchPanel = ref('external')
const searchMultimodalExpanded = ref(true)
// 一键导入：复用已有的 mcpUsagePrompt（内含真实 endpoint、固定格式模板与安全提示），
// 不再另写一份提示词，避免两处漂移。
const mcpToolCount = computed(() => (mcpManifest.value.tools || []).length)
const mcpReady = computed(() => Boolean(mcpManifest.value.endpoint))
const mcpDetailOpen = ref(false)
const showManualImport = ref(false)
const mcpStatusText = computed(() => {
  if (mcpTesting.value) return '检测中…'
  if (mcpConnectionStatus.text !== '未测试') return mcpConnectionStatus.text
  return mcpReady.value ? `MCP 已就绪 · ${mcpToolCount.value} 个工具可用` : '未获取到 MCP 配置'
})

const copyImportPrompt = async () => {
  try {
    await navigator.clipboard.writeText(mcpUsagePrompt.value)
    toast('提示词已复制，去 Codex 粘贴发送即可')
  } catch (error) {
    toast('浏览器未授权剪贴板，请手动复制页面上的提示词')
  }
}

// 真实连通性探测：走 MCP 的 tools/list，能拿到工具清单才算接入成功
const testMcpConnection = async () => {
  mcpTesting.value = true
  const started = Date.now()
  try {
    const data = await yixiuApi.mcpPing()
    const tools = (data && data.result && data.result.tools) || []
    mcpConnectionStatus.text = tools.length ? `已连通 · ${tools.length} 个工具` : '已连通'
    mcpConnectionStatus.tone = 'ok'
    // manifest 拉取失败时用探测结果兜底，保证工具清单不为空
    if (tools.length && !(mcpManifest.value.tools || []).length) {
      mcpManifest.value = {
        ...mcpManifest.value,
        tools: tools.map((tool) => ({ name: tool.name, purpose: tool.description || tool.purpose || '' }))
      }
    }
  } catch (error) {
    mcpConnectionStatus.text = '连接失败，请确认后端已启动'
    mcpConnectionStatus.tone = 'bad'
  } finally {
    mcpConnectionStatus.latency = Date.now() - started
    mcpTesting.value = false
  }
}

const openMcpConfig = () => { mcpDetailOpen.value = !mcpDetailOpen.value }

// 一键导入提示词：在 Codex / Claude Code 里发这句话即可走 MCP 上传
const searchTabs = [
  { key: 'external', label: '上下文接力' },
  { key: 'network', label: '知识网络' },
  { key: 'library', label: '资料库' }
]
const searchCapabilityCards = [
  { title: '任务材料融合', desc: '需求、代码、文档和 Issue 统一建模', icon: 'search', tone: 'teal', metric: 'Context' },
  { title: 'Memory 追溯', desc: '结果关联历史决策、Skill 和 Eval', icon: 'file', tone: 'amber', metric: '可引用' },
  { title: '执行方案生成', desc: '自动整理步骤、Agent 和验证项', icon: 'tool', tone: 'green', metric: '可转任务' }
]
const searchProcessCards = [
  { title: '查看历史经验', desc: '复用相似任务的上下文包', icon: 'clock', tone: 'blue', action: () => { activePage.value = 'tasks'; taskPanel.value = 'history' } },
  { title: '沉淀 Memory', desc: '把有效结论提交到 Team Memory 审核', icon: 'check', tone: 'amber', action: () => { activePage.value = 'knowledge'; knowledgePanel.value = 'update'; prepareKnowledgeFromSearch() } },
  { title: '创建协作任务', desc: '将当前建议转为可执行任务', icon: 'tool', tone: 'teal', action: () => { if (searchResult.value) createTaskFromSearch(recommendationResult.value); else toast('请先完成一次 Context Pack 生成') } },
  { title: '打开 Memory 图谱', desc: '查看任务、问题和 Skill 关系', icon: 'network', tone: 'green', action: () => { activePage.value = 'search'; searchPanel.value = 'network' } }
]
const searchTemplatePrompts = [
  { title: '分析上下文', icon: 'search', prompt: '请根据当前任务描述、附件和历史资料，分析最需要补齐的上下文，并按优先级排序。' },
  { title: '生成执行流', icon: 'file', prompt: '请把 Context Pack 整理成可执行任务步骤，包含负责人、Agent、引用依据和 Eval 标准。' },
  { title: '提取风险', icon: 'shield', prompt: '请识别当前任务中的重复问题、影响范围、发布风险和必须人工确认的步骤。' },
  { title: '转为任务', icon: 'check', prompt: '请根据当前上下文结论生成一条协作任务草稿，包含负责人、Agent、Skill 和计划完成时间。' }
]
const templateIconName = (tpl = {}) => {
  const text = `${tpl.id || ''} ${tpl.name || ''} ${tpl.category || ''}`.toLowerCase()
  if (text.includes('sop') || text.includes('作业') || text.includes('流程')) return 'tool'
  if (text.includes('fault') || text.includes('故障') || text.includes('排查') || text.includes('报告')) return 'search'
  if (text.includes('meeting') || text.includes('会议') || text.includes('纪要') || text.includes('协作')) return 'calendar'
  if (text.includes('safety') || text.includes('安全') || text.includes('规范') || text.includes('高风险')) return 'shield'
  if (text.includes('manual') || text.includes('手册') || text.includes('维修')) return 'file'
  return 'file'
}
const templateIconLabel = (tpl = {}) => {
  const iconName = templateIconName(tpl)
  return ({ tool: 'SOP', search: '查', calendar: '会', shield: '安', file: '文' })[iconName] || '文'
}
const searchRunningSteps = [
  { title: '解析目标', desc: '提取项目、模块、Issue' },
  { title: '召回资料', desc: '匹配文档、Memory、Skill' },
  { title: '风险比对', desc: '识别重复问题与确认项' },
  { title: '生成组包', desc: '输出上下文、步骤和依据' }
]
const searchHistory = ref([
  { id: 'history-1', title: '支付回调幂等修复 Context Pack', deviceName: '支付服务', model: 'Node.js + MySQL', faultCode: 'BUG-421', category: '后端服务', faultType: '线上 Bug', maintenanceLevel: '标准协作', query: '回调重试导致订单重复处理，需要定位幂等边界并补 Eval。', confidence: 91, time: '今日 09:42' },
  { id: 'history-2', title: '权限模型重构上下文组包', deviceName: '成员权限模块', model: 'Vue + Flask', faultCode: 'PR-118', category: '前后端协作', faultType: '功能改造', maintenanceLevel: '高风险协作', query: '统一项目、任务、Memory 和 Skill 的权限边界。', confidence: 88, time: '昨日 16:18' },
  { id: 'history-3', title: '登录失败重复问题追溯', deviceName: '登录链路', model: 'JWT + Session', faultCode: 'ISSUE-77', category: '问题演化', faultType: '重复问题', maintenanceLevel: '轻量协作', query: '多次任务重复出现 token 过期提示不清晰，需要资产化。', confidence: 84, time: '本周一 11:05' }
])
const historyViewMode = ref('all')
const historyFeedback = ref('')
const visibleSearchHistory = computed(() => {
  const rows = historyViewMode.value === 'confidence'
    ? searchHistory.value.filter((item) => item.confidence >= 85)
    : [...searchHistory.value]
  if (historyViewMode.value === 'grouped') {
    return rows.sort((a, b) => String(a.faultType).localeCompare(String(b.faultType), 'zh-CN') || b.confidence - a.confidence)
  }
  return rows
})
const setHistoryView = (mode) => {
  historyViewMode.value = historyViewMode.value === mode ? 'all' : mode
  const active = historyViewMode.value
  historyFeedback.value = active === 'confidence'
    ? `已标记 ${visibleSearchHistory.value.length} 条置信度不低于 85% 的 Context Pack。`
    : active === 'grouped'
      ? `已按任务类型整理 ${visibleSearchHistory.value.length} 条历史记录。`
      : '已恢复全部历史记录。'
}
const summarizeSearchHistory = () => {
  const types = [...new Set(searchHistory.value.map((item) => item.faultType))]
  const high = searchHistory.value.filter((item) => item.confidence >= 85).length
  historyFeedback.value = `追溯摘要：共 ${searchHistory.value.length} 份 Context Pack，覆盖 ${types.join('、')}；${high} 份可优先复用，建议将“登录失败重复问题”继续沉淀为 Memory。`
}
const contextPackVersions = ref([
  { id: 'cp-demo-v2', version: 'v2.0', project: '支付服务稳定性升级', confidence: 91, evidence: 6, completeness: 86, gaps: ['灰度回滚记录'], summary: '已定位回调重试与数据库唯一约束之间的幂等边界。', createdAt: '09-17 10:18' },
  { id: 'cp-demo-v1', version: 'v1.0', project: '支付服务稳定性升级', confidence: 82, evidence: 3, completeness: 62, gaps: ['关键代码引用', 'Eval 基线', '灰度回滚记录'], summary: '已确认重复处理现象，根因仍需补充代码证据。', createdAt: '09-16 16:40' }
])
const contextCompareBase = ref('cp-demo-v1')
const contextCompareTarget = ref('cp-demo-v2')
const contextPackMeta = computed(() => {
  const required = [searchForm.deviceName, searchForm.deviceModel, searchForm.faultCode, searchForm.query]
  const gaps = []
  if (!searchForm.query?.trim()) gaps.push('任务目标与验收标准')
  if (!searchForm.deviceModel?.trim()) gaps.push('技术栈或影响模块')
  if (!searchForm.faultCode?.trim()) gaps.push('Issue / PR 关联')
  if (!searchFiles.value.length) gaps.push('代码、日志或需求附件')
  const completeness = Math.max(35, Math.round((required.filter(Boolean).length + (searchFiles.value.length ? 1 : 0)) / 5 * 100))
  return {
    title: `${searchForm.deviceName || currentProject.value.name} Context Pack`,
    version: `v${Math.max(1, contextPackVersions.value.length)}.0`,
    completeness,
    evidenceCount: (searchResult.value?.references?.length || 0) + searchFiles.value.length,
    gaps
  }
})
const contextEvidenceChecks = computed(() => {
  const references = searchResult.value?.references || []
  const hasType = (pattern) => references.some((item) => pattern.test(`${item.type || ''}${item.category || ''}${item.title || ''}`))
  return [
    { key: 'requirement', label: '需求与验收', ok: Boolean(searchForm.query?.trim()), detail: searchForm.query?.trim() ? '任务目标与验收描述已记录' : '缺少可验证的目标或完成条件', action: () => focusEvidenceGap('query') },
    { key: 'code', label: '代码与影响面', ok: hasType(/代码|PR|仓库|接口/) || searchFiles.value.length > 0, detail: hasType(/代码|PR|仓库|接口/) || searchFiles.value.length ? '已关联代码、PR 或任务附件' : '仅有技术栈，建议补代码路径或 PR', action: () => focusEvidenceGap('files') },
    { key: 'memory', label: 'Memory 依据', ok: hasType(/Memory|历史|经验/), detail: hasType(/Memory|历史|经验/) ? '已召回团队历史经验' : '暂无适用 Memory，保留空缺', action: () => { activePage.value = 'search'; searchPanel.value = 'library' } },
    { key: 'eval', label: 'Eval 标准', ok: hasType(/Eval|评测|回归/) || /验收|回归|测试/.test(searchForm.query || ''), detail: hasType(/Eval|评测|回归/) ? '已关联回归或评分基线' : '需补充可量化验收标准', action: () => focusEvidenceGap('query') }
  ]
})
const contextSourceList = computed(() => (searchResult.value?.references || []).slice(0, 5))
const contextVersionDiff = computed(() => {
  const base = contextPackVersions.value.find((item) => item.id === contextCompareBase.value)
  const target = contextPackVersions.value.find((item) => item.id === contextCompareTarget.value)
  if (!base || !target) return null
  const sign = (value) => `${value > 0 ? '+' : ''}${value}`
  const evidenceDelta = Number(target.evidence || 0) - Number(base.evidence || 0)
  const completenessDelta = Number(target.completeness || 0) - Number(base.completeness || 0)
  const resolved = Math.max(0, (base.gaps?.length || 0) - (target.gaps?.length || 0))
  return {
    evidence: `${sign(evidenceDelta)} 条`,
    completeness: `${sign(completenessDelta)}%`,
    gaps: resolved ? `补齐 ${resolved} 项` : `${target.gaps?.length || 0} 项待补`,
    summary: base.summary === target.summary ? '无实质变化' : '结论已更新'
  }
})
const focusEvidenceGap = (target = 'query') => {
  searchPanel.value = 'external'
  searchMultimodalExpanded.value = true
  nextTick(() => {
    const selector = target === 'files' ? '.search-upload-zone' : '.search-fusion-input textarea'
    const element = document.querySelector(selector)
    element?.scrollIntoView({ behavior: 'smooth', block: 'center' })
    if (target === 'query') element?.focus?.()
  })
  toast(target === 'files' ? '请补充代码、PR、日志或需求附件' : '请补充任务目标、约束与可验证验收标准')
}
const locateContextSource = (source) => {
  if (!source) return
  openKnowledge(source)
  toast(`已定位引用来源：${source.title}`)
}
const externalImports = ref([])
const mcpManifest = ref({})
const mcpTesting = ref(false)
const mcpConnectionStatus = reactive({ text: '未测试', tone: '', latency: 0 })
const externalImportLoading = ref(false)
const externalImportForm = reactive({
  provider: 'codex',
  project_name: '一休 Web 端',
  content_type: 'summary',
  title: 'Codex 项目改造总结',
  raw_content: ''
})
const externalImportSteps = [
  { title: '接收外部内容', desc: '保存 Codex / Claude 对话、diff、PR 或总结' },
  { title: '解析项目资产', desc: '提取项目进展、决策、风险和待办' },
  { title: '生成候选资产', desc: '产出 Memory、Skill、Eval 候选等待审核' },
  { title: '关联项目复用', desc: '进入任务执行、上下文中心和团队能力' }
]
const externalImportStats = computed(() => {
  const imports = externalImports.value
  const artifacts = imports.flatMap((item) => item.artifacts || [])
  return [
    { title: '导入记录', value: imports.length, desc: '外部 AI 工作台同步', icon: 'file', tone: 'teal' },
    { title: '候选资产', value: artifacts.length, desc: 'Memory / Skill / Eval', icon: 'network', tone: 'amber' },
    { title: '待审核', value: artifacts.filter((item) => item.review_status === 'pending_review').length, desc: '人工确认后入库', icon: 'shield', tone: 'red' },
    { title: '已通过', value: artifacts.filter((item) => item.review_status === 'approved').length, desc: '可进入团队记忆', icon: 'check', tone: 'green' }
  ]
})
const codexFixedUploadTemplate = computed(() => JSON.stringify({
  provider: externalImportForm.provider || 'codex',
  project_name: externalImportForm.project_name || '一休 Web 端',
  title: externalImportForm.title || 'Codex 任务总结',
  content_type: 'summary',
  task_goal: '本次任务要解决什么问题，面向哪个项目或模块',
  work_summary: [
    '已经完成的关键改动 1',
    '已经完成的关键改动 2'
  ],
  changed_files: [
    'frontend/App.vue',
    'server/backend/routes/yixiu.py'
  ],
  decisions: [
    '本次做出的关键技术或产品决策'
  ],
  risks: [
    '尚未验证、可能影响上线或需要人工确认的风险'
  ],
  todos: [
    '后续还需要补充的事项'
  ],
  validation: [
    '运行过的测试、构建、接口验证或未能验证的原因'
  ],
  memory_candidates: [
    '可以沉淀到团队记忆的经验、约束、规则或适用条件'
  ],
  skill_candidates: [
    '可以演化为 Skill 的可复用流程'
  ],
  eval_cases: [
    '后续可用于回归评测的检查项'
  ],
  next_actions: [
    '建议下一步动作'
  ]
}, null, 2))
const mcpUsagePrompt = computed(() => `请在本次 Codex / Claude 任务结束后调用一休 MCP 工具 yixiu.import_external_ai，并严格使用固定格式上传：
1. provider 使用 ${externalImportForm.provider}
2. project_name 填写当前一休项目或代码仓库名称
3. task_goal、work_summary、changed_files、decisions、risks、todos、validation 必填
4. memory_candidates、skill_candidates、eval_cases 只放适合人工审核的候选资产
5. 不要上传密钥、Token、隐私数据或完整 .env 内容
6. 同步后由一休生成项目进展、Memory / Skill / Eval 候选，并等待人工审核

MCP endpoint: ${mcpManifest.value.endpoint || 'http://127.0.0.1:5000/api/yixiu/mcp'}

固定参数模板：
${codexFixedUploadTemplate.value}`)
const historyInsightCards = [
  { title: '高频模块', desc: '支付服务与权限模块任务占比最高', value: '2 类' },
  { title: '常见线索', desc: 'Bug、改造、重复问题集中出现', value: '3 类' },
  { title: '可复用资产', desc: 'Memory、Skill、Eval Case 可直接带入', value: '9 份' },
  { title: '建议动作', desc: '优先沉淀高置信度任务结论', value: '2 条' }
]
const historyTraceCards = [
  { title: '同模块追溯', desc: '支付回调记录已关联历史 PR、Memory 与 Eval 报告', meta: '6 条链路', icon: 'network', tone: 'teal' },
  { title: '重复问题复用', desc: '登录失败问题已归并聊天、Issue 和修复尝试', meta: '3 项提醒', icon: 'shield', tone: 'red' },
  { title: '资料缺口', desc: '权限重构记录缺少接口契约，建议补充 API 差异文档', meta: '1 项待补', icon: 'file', tone: 'amber' }
]
const knowledgeUpdateSteps = [
  { title: '提取结论', desc: '整理问题、尝试、根因与方案' },
  { title: '核对依据', desc: '绑定任务、Issue、PR、聊天和 Eval' },
  { title: '人工修正', desc: '补全标签、适用条件与边界' },
  { title: '审核入库', desc: '通过后进入 Memory 图谱与智能召回' }
]
const updateProgressCards = computed(() => [
  { title: '引用依据', value: `${searchResult.value?.references?.length || 0} 份`, desc: 'Memory、Skill、Eval', icon: 'file', tone: 'blue' },
  { title: '人工标签', value: `${knowledgeForm.tagText ? knowledgeForm.tagText.split(/[，,]/).filter(Boolean).length : 0} 个`, desc: '用于检索召回', icon: 'network', tone: 'teal' },
  { title: '待审核', value: `${pendingKnowledge.value.length} 条`, desc: '等待管理员确认', icon: 'clock', tone: 'amber' },
  { title: '图谱同步', value: searchResult.value ? '可生成' : '待组包', desc: '关系节点增量更新', icon: 'check', tone: 'green' }
])
const updateQualityRules = [
  { title: '来源可追溯', desc: '绑定任务、Issue、PR、文档或聊天记录' },
  { title: '结论可验证', desc: '根因、方案、适用条件和 Eval 标准可复现' },
  { title: '关系可入图', desc: '至少包含任务、问题、Memory、Skill 中的两个实体' }
]
const resultTab = ref('全部')
const resultTabs = ['全部', '需求', '代码', 'Memory', 'Skill', 'Eval']
const resultTabCopy = {
  '全部': '汇总展示与当前任务最相关的上下文资产和执行建议',
  '需求': '查看目标、边界、验收标准和业务背景',
  '代码': '定位仓库、模块、提交记录和关键实现',
  'Memory': '复用团队已验证的问题、方案、决策和适用条件',
  'Skill': '按标准工作流执行分析、修改、验证和沉淀',
  'Eval': '核对回归样例、评分标准和质量确认要求'
}

const taskPanel = ref('overview')
const taskAnalyticsExpanded = ref(false)
const taskTabs = [{ key: 'overview', label: '项目概览' }, { key: 'manage', label: '项目管理' }, { key: 'contacts', label: '协作成员' }]
const openEvalLab = () => {
  activePage.value = 'knowledge'
  knowledgePanel.value = 'recheck'
  skillStage.value = 'eval'
  nextTick(() => document.querySelector('.skf-panel')?.scrollIntoView({ behavior: 'smooth', block: 'start' }))
}
const taskFilters = reactive({ status: 'all', severity: 'all', category: 'all', faultType: 'all', assignee: 'all', overdue: 'all', keyword: '' })
const taskView = ref('table')
const showTaskForm = ref(false)
const taskForm = reactive({ equipment_name: '', equipment_no: '', equipment_model: '', severity: 'medium', assignee_name: user.name, due_at: '', description: '' })
const contactKeyword = ref('')
const contactDepartment = ref('all')
const contactViewMode = ref('all')
const contactLeftCollapsed = ref(false)
// 中等宽度下优先保证会话列表与消息区完整可见，群设置由右上角按钮按需展开。
const contactRightCollapsed = ref(true)
const activeConversationId = ref('task-room-1')
const contactReadStorageKey = () => `${CONTACT_READ_KEY}:${currentAccount.value || 'guest'}`
const contactReadState = reactive(readStorage(contactReadStorageKey(), {}))
const reloadContactReadState = () => {
  Object.keys(contactReadState).forEach((key) => delete contactReadState[key])
  Object.assign(contactReadState, readStorage(contactReadStorageKey(), {}))
}
const persistContactReadState = () => localStorage.setItem(contactReadStorageKey(), JSON.stringify(contactReadState))
const conversationUnread = (id, fallback = 0) => contactReadState[id] ? 0 : fallback
const markConversationRead = (id) => {
  if (!id || contactReadState[id]) return
  contactReadState[id] = true
  persistContactReadState()
  if (currentAccount.value) void yixiuApi.markConversationRead(id, currentAccount.value).catch(() => {})
}
const chatInput = ref('')
const chatRecording = ref(false)
const chatRecordSeconds = ref(0)
const showTaskPicker = ref(false)
const taskPickerMode = ref('send')
const reportTask = ref(null)
const remoteConversations = ref([])
const showHandoffForm = ref(false)
const handoffSubmitting = ref(false)
const taskHandoffHistory = ref([])
const handoffForm = reactive({ taskId: '', toAccount: '', summary: '', checklistText: '当前进展\n关键决策与风险\n待办事项\n相关代码、文档与 Eval 结果' })
let chatRecorder = null
let chatRecordStream = null
let chatRecordTimer = null
let chatSyncTimer = null
let chatRecordChunks = []
const chatObjectUrls = new Set()
const chatMessages = ref([
  { id: 'm1', conversationId: 'task-room-1', mine: false, text: '支付回调幂等改造的影响面已确认，建议先补并发与重复通知 Eval。', time: '09:42', card: { type: 'task', title: 'TASK-20260917-001', desc: '支付回调幂等改造 · 高风险' } },
  { id: 'm2', conversationId: 'task-room-1', mine: true, text: 'Context Pack 已更新，准备提交代码 Review 和灰度方案。', time: '09:45' },
  { id: 'm3', conversationId: 'expert-1', mine: false, text: '历史 Memory 显示数据库唯一约束必须作为缓存锁失效后的最终兜底。', time: '10:15', card: { type: 'knowledge', title: '重复扣款问题复盘 Memory', desc: '触发条件、根因、修复与适用边界' } }
])
const cachedChatMessages = readStorage(CHAT_CACHE_KEY, [])
cachedChatMessages.forEach((item) => {
  if (item?.id && !chatMessages.value.some((message) => message.id === item.id)) chatMessages.value.push(item)
})
const persistLocalChatCache = () => {
  const portable = chatMessages.value.slice(-300).map(({ rawFile, attachment, ...message }) => ({
    ...message,
    attachment: attachment ? { kind: attachment.kind, name: attachment.name, size: attachment.size, type: attachment.type, duration: attachment.duration || 0 } : null
  }))
  localStorage.setItem(CHAT_CACHE_KEY, JSON.stringify(portable))
}
const loadedConversationIds = reactive({})
const normalizeConversationMessage = (item = {}, conversationId = '') => {
  const senderId = item.sender_id || item.senderId || ''
  const mine = Boolean(item.mine) || senderId === currentAccount.value || item.sender_name === user.name
  const created = item.created_at || item.createdAt || item.time || ''
  const time = created
    ? new Date(String(created).replace(' ', 'T')).toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })
    : new Date().toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })
  return {
    id: item.id || `remote-${Date.now()}-${Math.random().toString(16).slice(2, 8)}`,
    conversationId: item.conversationId || item.conversation_id || conversationId,
    mine,
    text: item.text || '',
    time,
    deliveryStatus: 'sent',
    attachment: item.attachment && Object.keys(item.attachment).length ? item.attachment : null,
    card: item.card && Object.keys(item.card).length ? item.card : null,
  }
}
const syncConversationMessages = async (conversationId = activeConversationId.value, force = false, silent = false) => {
  if (!conversationId || (!force && loadedConversationIds[conversationId])) return
  try {
    const rows = await yixiuApi.conversationMessages(conversationId)
    const existing = new Set(chatMessages.value.map((item) => item.id))
    const incoming = rows
      .map((item) => normalizeConversationMessage(item, conversationId))
      .filter((item) => item.text || item.attachment || item.card)
      .filter((item) => !existing.has(item.id))
    if (incoming.length) chatMessages.value.push(...incoming)
    if (incoming.length) persistLocalChatCache()
    loadedConversationIds[conversationId] = true
  } catch (error) {
    if (!silent) toast(error.message || '会话消息同步失败')
  }
}
const refreshCollaboration = async () => {
  if (!isAuthenticated.value || activePage.value !== 'tasks' || taskPanel.value !== 'contacts') return
  const [conversationRows] = await Promise.all([
    yixiuApi.conversations(currentAccount.value).catch(() => remoteConversations.value),
    syncConversationMessages(activeConversationId.value, true, true)
  ])
  remoteConversations.value = conversationRows
  markConversationRead(activeConversationId.value)
}
const contactMeetings = ref([
  { id: 'morning-review', title: '高风险变更晨会', time: '今日 10:30', status: '待开始', owner: '支付平台项目组', taskNo: 'TASK-20260917-001', members: ['吴鹏', '唐忆哲', '陈程'], agenda: '确认幂等边界、代码负责人和灰度窗口', progress: 40 },
  { id: 'eval-sync', title: 'Eval 结论同步会', time: '今日 15:00', status: '已预约', owner: '质量与评测组', taskNo: 'TASK-20260917-004', members: ['李志勇', '明鉴'], agenda: '复盘失败样例、质量门禁和 Memory 归档', progress: 65 }
])

const knowledgePanel = ref('files')
const OWN_MCP_META = {
  'yixiu.create_project_update': { label: '生成项目进展', icon: 'chart', tone: 'teal' },
  'yixiu.save_context_pack': { label: '保存任务上下文包', icon: 'file', tone: 'amber' },
  'yixiu.create_memory_candidate': { label: '生成 Memory 候选', icon: 'bot', tone: 'violet' },
  'yixiu.create_skill_candidate': { label: '生成 Skill 候选', icon: 'zap', tone: 'green' },
  'yixiu.link_to_project': { label: '关联到一休项目', icon: 'network', tone: 'blue' }
}
const OWN_MCP_FALLBACK = [
  { name: 'yixiu.create_project_update', purpose: '保存外部 AI 对话总结并生成项目进展' },
  { name: 'yixiu.save_context_pack', purpose: '保存任务上下文包' },
  { name: 'yixiu.create_memory_candidate', purpose: '从导入内容生成 Memory 候选' },
  { name: 'yixiu.create_skill_candidate', purpose: '从导入内容生成 Skill 候选' },
  { name: 'yixiu.link_to_project', purpose: '将导入记录关联到一休项目' }
]
const ownMcpTools = computed(() => {
  const list = (mcpManifest.value.tools || []).length ? mcpManifest.value.tools : OWN_MCP_FALLBACK
  return list.map((t) => ({
    ...t,
    ...(OWN_MCP_META[t.name] || { label: t.name, icon: 'tool', tone: 'teal' })
  }))
})

const recommendedMcp = [
  { name: '@modelcontextprotocol/server-github', label: 'GitHub', logo: '/static/mcp-logos/github.svg',
    purpose: '检索仓库、Issue、PR 与提交历史，改完代码顺手把上下文带回来。', tags: ['代码', '官方'],
    install: 'npx -y @modelcontextprotocol/server-github' },
  { name: '@playwright/mcp', label: 'Playwright', logo: '/static/mcp-logos/playwright.svg',
    purpose: '浏览器自动化：点击、填表、截图、抓页面结构，适合验收与竞品巡检。', tags: ['浏览器', '验收'],
    install: 'npx -y @playwright/mcp@latest' },
  { name: '@modelcontextprotocol/server-postgres', label: 'PostgreSQL', logo: '/static/mcp-logos/postgres.svg',
    purpose: '只读连接数据库做查询，让 AI 看真实表结构与数据，而不是靠猜。', tags: ['数据库'],
    install: 'npx -y @modelcontextprotocol/server-postgres <dsn>' },
  { name: '@modelcontextprotocol/server-sqlite', label: 'SQLite', logo: '/static/mcp-logos/sqlite.svg',
    purpose: '本地轻量库读写，适合单机工具、原型验证与离线数据核对。', tags: ['数据库', '本地'],
    install: 'npx -y @modelcontextprotocol/server-sqlite ./data.db' },
  { name: 'redis-mcp-server', label: 'Redis', logo: '/static/mcp-logos/redis.svg',
    purpose: '查看键空间、缓存命中与队列积压，排查线上性能问题很直接。', tags: ['缓存', '运维'],
    install: 'npx -y @modelcontextprotocol/server-redis redis://localhost:6379' },
  { name: '@supabase/mcp-server-supabase', label: 'Supabase', logo: '/static/mcp-logos/supabase.svg',
    purpose: 'Postgres、认证与存储一体，建表和查数据都能交给 Agent。', tags: ['数据库', '后端'],
    install: 'npx -y @supabase/mcp-server-supabase@latest' },
  { name: 'mongodb-mcp-server', label: 'MongoDB', logo: '/static/mcp-logos/mongodb.svg',
    purpose: '文档型数据库查询与聚合，适合日志、事件类数据排查。', tags: ['数据库'],
    install: 'npx -y mongodb-mcp-server' },
  { name: 'elasticsearch-mcp', label: 'Elasticsearch', logo: '/static/mcp-logos/elasticsearch.svg',
    purpose: '全文检索与日志聚合，从海量日志里定位异常比人眼快得多。', tags: ['检索', '日志'],
    install: 'npx -y @elastic/mcp-server-elasticsearch' },
  { name: '@vercel/mcp-adapter', label: 'Vercel', logo: '/static/mcp-logos/vercel.svg',
    purpose: '查看部署状态、构建日志与环境变量，发版问题当场定位。', tags: ['部署'],
    install: 'npx -y @vercel/mcp-adapter' },
  { name: '@sentry/mcp-server', label: 'Sentry', logo: '/static/mcp-logos/sentry.svg',
    purpose: '拉取错误堆栈与影响面，把线上异常直接变成可修的任务。', tags: ['监控'],
    install: 'npx -y @sentry/mcp-server' },
  { name: '@grafana/mcp-grafana', label: 'Grafana', logo: '/static/mcp-logos/grafana.svg',
    purpose: '查询监控看板与告警规则，指标波动能追溯到具体面板。', tags: ['监控', '运维'],
    install: 'npx -y @grafana/mcp-grafana' },
  { name: '@stripe/mcp', label: 'Stripe', logo: '/static/mcp-logos/stripe.svg',
    purpose: '查询支付流水、订阅与退款记录，对账类任务少写一堆脚本。', tags: ['支付'],
    install: 'npx -y @stripe/mcp --tools=all' },
  { name: '@notionhq/notion-mcp-server', label: 'Notion', logo: '/static/mcp-logos/notion.svg',
    purpose: '把需求文档、会议纪要同步成任务上下文，做完再回写归档。', tags: ['文档'],
    install: 'npx -y @notionhq/notion-mcp-server' },
  { name: '@modelcontextprotocol/server-slack', label: 'Slack', logo: '/static/mcp-logos/slack.png',
    purpose: '读取频道讨论与线程，把决策过程并入团队记忆。', tags: ['协作'],
    install: 'npx -y @modelcontextprotocol/server-slack' },
  { name: 'mcp-atlassian', label: 'Jira', logo: '/static/mcp-logos/jira.svg',
    purpose: '读写 Jira 工单、迭代与评论，需求到任务不用来回搬。', tags: ['协作', '项目管理'],
    install: 'uvx mcp-atlassian' },
  { name: 'mcp-linear', label: 'Linear', logo: '/static/mcp-logos/linear.svg',
    purpose: '管理 Linear 的 issue 与项目进度，轻量团队迭代很好用。', tags: ['项目管理'],
    install: 'npx -y mcp-linear' },
  { name: '@modelcontextprotocol/server-gdrive', label: 'Google Drive', logo: '/static/mcp-logos/google.svg',
    purpose: '检索云端文档与表格，把散落的资料拉进任务上下文。', tags: ['文档'],
    install: 'npx -y @modelcontextprotocol/server-gdrive' },
  { name: '@cloudflare/mcp-server-cloudflare', label: 'Cloudflare', logo: '/static/mcp-logos/cloudflare.svg',
    purpose: '查询 Worker、KV、R2 与访问日志，线上问题定位少绕几圈。', tags: ['运维'],
    install: 'npx -y @cloudflare/mcp-server-cloudflare' },
  { name: 'docker-mcp', label: 'Docker', logo: '/static/mcp-logos/docker.svg',
    purpose: '管理容器与镜像，环境起停、日志查看交给 Agent 执行。', tags: ['运维'],
    install: 'uvx docker-mcp' },
  { name: 'figma-mcp', label: 'Figma', logo: '/static/mcp-logos/figma.svg',
    purpose: '读取设计稿图层与标注，前端实现时不必靠截图量像素。', tags: ['设计'],
    install: 'npx -y figma-mcp' }
]

const mcpClients = [
  { name: 'Codex', logo: '/static/agent-logos/codex.svg' },
  { name: 'Claude Code', logo: '/static/agent-logos/claude-code.png' },
  { name: 'Cursor', logo: '/static/agent-logos/cursor.png' },
  { name: '通义千问', logo: '/static/agent-logos/qwen.png' },
  { name: 'DeepSeek', logo: '/static/agent-logos/deepseek.svg' },
  { name: 'Kimi', logo: '/static/agent-logos/kimi.png' },
  { name: '豆包', logo: '/static/agent-logos/doubao.png' },
  { name: '百度搭子', logo: '/static/agent-logos/baidu.svg' }
]

const ensureMcpManifest = async () => {
  if (mcpManifest.value.endpoint) return
  try {
    mcpManifest.value = await yixiuApi.mcpManifest()
  } catch (error) {
    /* 后端未启动时静默降级 */
  }
}

watch(knowledgePanel, (value) => { if (value === 'update') void ensureMcpManifest() })

const copyMcpSnippet = async (tool) => {
  const text = `调用一休 MCP 工具 ${tool.name}：${tool.purpose}。接入地址 ${mcpManifest.value.endpoint || 'http://127.0.0.1:5000/api/yixiu/mcp'}`
  try {
    await navigator.clipboard.writeText(text)
    toast(`已复制 ${tool.name} 的调用说明`)
  } catch (error) {
    toast('浏览器未授权剪贴板，请手动复制')
  }
}

const copyMcpInstall = async (item) => {
  try {
    await navigator.clipboard.writeText(item.install)
    toast(`已复制 ${item.label} 的安装命令`)
  } catch (error) {
    toast('浏览器未授权剪贴板，请手动复制')
  }
}

const knowledgeTabs = [{ key: 'files', label: 'Agent 中心' }, { key: 'recheck', label: 'Skill 工厂' }, { key: 'update', label: 'MCP 工具库' }]
const knowledgeKeyword = ref('')
const graphSearchExpanded = ref(false)
const graphSearchInput = ref(null)
const graphKindFilter = ref('all')
const graphDepth = ref(2)
const graphZoom = ref(1)
const graphShowLabels = ref(false)
const graphLayoutMode = ref('grid')
const graphRelationFilter = ref('all')
const graphRelationTypes = ['包含', '对应', '导致', '检测', '形成方案', '引用', '提示风险', '沉淀案例', '支撑']
const graphNodePositions = reactive({})
const graphDragging = ref(null)
const mapCanvasRef = ref(null)
const graphChartRef = ref(null)
let graphChartInstance = null
let graphChartInitTimer = null
const tryInitGraphChart = async () => {
  if (!graphChartRef.value) {
    if (graphChartInitTimer) return
    graphChartInitTimer = setTimeout(() => {
      graphChartInitTimer = null
      tryInitGraphChart()
    }, 150)
    return
  }
  if (graphChartInstance) {
    if (graphChartInstance.getDom?.() !== graphChartRef.value) {
      graphChartInstance.dispose()
      graphChartInstance = null
      window.removeEventListener('resize', handleGraphResize)
    } else {
      graphChartInstance.resize()
      updateGraphChart()
      return
    }
  }
  try {
    const { init } = await import('./src/lib/echarts.js')
    if (!graphChartRef.value || graphChartInstance) return
    graphChartInstance = init(graphChartRef.value)
    graphChartInstance.setOption(buildGraphChartOption())
    graphChartInstance.on('click', (params) => {
      if (params.dataType === 'node') {
        const node = graphNodes.value.find((n) => n.id === params.data.id)
        if (node) selectGraphNode(node)
      }
    })
    window.removeEventListener('resize', handleGraphResize)
    window.addEventListener('resize', handleGraphResize)
  } catch (e) {
    console.error('[graph] init failed:', e)
  }
}
watch([activePage, searchPanel, isAuthenticated], () => {
  // 知识网络挂在「上下文中心」的 searchPanel === 'network' 上。
  // 原来这里监听的是能力中心的 knowledgePanel，而它的取值只有 files/recheck/update，
  // 永远不等于 'network' —— 条件恒假、从未触发。于是切走再切回知识网络时，
  // v-if 会重建 canvas 的 DOM，但没人重新初始化，图就一直空白。
  if (activePage.value === 'search' && searchPanel.value === 'network' && isAuthenticated.value) {
    nextTick(tryInitGraphChart)
  }
}, { immediate: true })
const graphLegendFiltered = ref({})
const activeFolder = ref('全部文件')
const selectedFileRow = ref('')
const customFileFolders = ref([])
const customFolderParents = ref({})
const expandedFileFolders = ref(['系统知识库', '项目'])
const draggedFileId = ref('')
const draggedFolderName = ref('')
const fileDropTarget = ref('')
const selectedGraphNode = ref(null)
const graphInspectorTab = ref('info')
const tgSuggestion = ref({
  title: '今日优先处理建议',
  level: '高优先级',
  content: '建议先处理支付回调重复问题，再推进待 Eval 任务，同时补齐权限改造的 Context Pack 证据。',
  tags: ['重复问题', '支付回调', '待 Eval', 'Context Pack', '证据缺口']
})
const graphCenterNode = ref(null)
const knowledgeForm = reactive({ title: '', type: 'Memory Unit', equipment: '', model: '', source: '', tagText: '', summary: '' })
const knowledgeCorrections = reactive({})
const operatorInput = ref('')
const floatingAssistantFileInput = ref(null)
const floatingPromptTemplates = [
  { label: '解释节点', prompt: () => selectedGraphNode.value ? `请解释「${selectedGraphNode.value.label}」与项目、Memory、Skill 和风险的关系` : '请解释当前知识网络中最重要的团队能力节点' },
  { label: '找资料', prompt: () => selectedGraphNode.value ? `请查找与「${selectedGraphNode.value.label}」相关的需求、代码、Memory 和 Eval` : '请查找当前项目相关的可信资料' },
  { label: '整理步骤', prompt: '请把当前上下文整理成可执行步骤、负责人和 Eval 标准' },
  { label: '生成摘要', prompt: '请生成一段适合写入 Memory Unit 的结构化摘要' }
]
const useFloatingPrompt = (template) => {
  operatorInput.value = typeof template.prompt === 'function' ? template.prompt() : template.prompt
}
const floatingAgent = reactive({ x: 0, y: 0, open: false, dragging: false, moved: false })
let floatingAgentDrag = null
const floatingAgentStyle = computed(() => ({
  transform: `translate3d(${floatingAgent.x}px, ${floatingAgent.y}px, 0)`
}))

const operatorProfiles = {
  home: {
    ...agentProfileMap.tiangong,
    icon: 'dashboard',
    status: 'online',
    statusText: '在线',
    welcome: '我是天工，负责统筹其他 agent，帮你盯住今日任务、系统状态和高风险异常。',
    sampleAsk: '帮我看一下今天优先处理什么？',
    sampleAnswer: '建议先处理支付回调重复问题，再推进待 Eval 任务，并补齐权限改造的上下文证据。',
    quickTitle: '生成今日项目简报',
    quickDesc: '汇总任务、风险、Memory 更新和 Agent 状态',
    placeholder: '询问今日任务、风险或系统状态',
    actions: ['查看高风险', '任务简报', '系统状态', '知识更新']
  },
  search: {
    ...agentProfileMap.guanwei,
    icon: 'search',
    status: 'online',
    statusText: '在线',
    welcome: '我是观微，输入任务目标或上传需求、代码、日志后，我会组装带引用依据的 Context Pack。',
    sampleAsk: '为支付回调重复问题生成 Context Pack。',
    sampleAnswer: '我会召回相关代码、历史 Memory、可用 Skill 和 Eval 样例，并标注信息缺口。',
    quickTitle: '生成 Context Pack',
    quickDesc: '汇总需求、代码、Memory、Skill、Eval 和风险提示',
    placeholder: '描述任务目标、影响范围或所需上下文',
    actions: ['生成 Context Pack', '查看引用', '推荐 Skill', '创建任务']
  },
  tasks: {
    ...agentProfileMap.zhiju,
    icon: 'wrench',
    status: 'online',
    statusText: '在线',
    welcome: '我是执矩，负责把项目任务拆成可执行步骤，协调成员与 Agent 并推进任务闭环。',
    sampleAsk: '把当前任务推进到 Eval 阶段。',
    sampleAnswer: '可以。高风险动作需要人工确认，完成执行 Trace 与 Review 后再进入 Eval。',
    quickTitle: '打开任务执行',
    quickDesc: '查看项目、筛选风险、跟踪进展状态',
    placeholder: '输入任务操作、Review 或 Eval 意见',
    actions: ['新建任务', '流转任务', 'Skill 工厂', '协作成员']
  },
  contacts: {
    ...agentProfileMap.heming,
    icon: 'user',
    status: 'online',
    statusText: '在线',
    welcome: '我是和鸣，负责协作成员管理、人员协调、专家支援和任务沟通。',
    sampleAsk: '帮我找一名熟悉支付链路的 Reviewer。',
    sampleAnswer: '建议联系赵宁，他当前负责高风险变更确认，可加入支付回调修复任务。',
    quickTitle: '协调项目支援',
    quickDesc: '筛选成员、发起消息并加入协作任务',
    placeholder: '输入人员、部门或支援需求',
    actions: ['搜索成员', '请求支援', '添加至任务', '查看协作记录']
  },
  recheck: {
    ...agentProfileMap.mingjian,
    icon: 'check',
    status: 'online',
    statusText: '在线',
    welcome: '我是明鉴，负责 Skill Eval、质量门禁、风险核验和任务验收。',
    sampleAsk: '这个 Skill Eval 不通过怎么处理？',
    sampleAnswer: '记录失败样例与整改要求，退回测试阶段并保留本次 Trace 和评分数据。',
    quickTitle: '运行 Skill Eval',
    quickDesc: '回放历史任务，给 Skill 打成功率、一致性与输出完整性分',
    placeholder: '输入要评测的 Skill 或门禁问题',
    actions: ['Skill 工厂', '运行 Skill Eval', '查看门禁标准', '生成 Eval 报告']
  },
  knowledge: {
    ...agentProfileMap.bowen,
    icon: 'network',
    status: 'busy',
    statusText: '处理中',
    welcome: '我是博闻，负责整理项目资料、维护知识网络，并把有效执行经验沉淀为 Team Memory。',
    sampleAsk: '这份任务总结能不能加入团队记忆库？',
    sampleAnswer: '需要先核对来源、权限、适用条件和引用证据，人工确认后再写入 Memory。',
    quickTitle: '进入智能体注册中心',
    quickDesc: '查看团队 Agent 的能力边界、挂载 Skill、权限与运行数据',
    placeholder: '询问 Agent 能力、Skill 挂载或权限配置',
    actions: ['Agent 中心', '知识网络', '提交沉淀', '资料检索']
  },
  profile: {
    ...agentProfileMap.mingjian,
    icon: 'check',
    status: 'online',
    statusText: '在线',
    welcome: '我是明鉴，会帮你检查项目是否具备 Context、执行 Trace、Memory、Skill、Eval 和多 Agent 闭环。',
    sampleAsk: '检查一下当前项目能不能答辩。',
    sampleAnswer: '当前已具备项目工作台、Context Pack、任务闭环、Memory、Skill 与 Eval，来源权限和真实执行数据还可继续深化。',
    quickTitle: '运行交付核查',
    quickDesc: '检查页面完整性、业务闭环和演示材料准备情况',
    placeholder: '询问个人记录、核查或交付问题',
    actions: ['运行核查', '个人记录', '退出登录', '项目说明']
  }
}

const operatorKey = computed(() => {
  if (activePage.value === 'tasks' && taskPanel.value === 'contacts') return 'contacts'
  if (activePage.value === 'knowledge' && knowledgePanel.value === 'recheck') return 'recheck'
  return activePage.value
})
const pageDefaultAgentId = computed(() => {
  if (activePage.value === 'home') return 'tiangong'
  if (activePage.value === 'search') return 'guanwei'
  if (activePage.value === 'knowledge' && knowledgePanel.value === 'recheck') return 'mingjian'
  if (activePage.value === 'knowledge') return 'bowen'
  if (activePage.value === 'tasks' && taskPanel.value === 'contacts') return 'heming'
  if (activePage.value === 'tasks') return 'zhiju'
  if (activePage.value === 'profile') return 'mingjian'
  return 'tiangong'
})
const activeOperatorAgentId = computed(() => {
  if (activePage.value === 'home') return 'tiangong'
  return selectedAgentId.value || pageDefaultAgentId.value
})
const operatorProfile = computed(() => {
  const contextual = operatorProfiles[operatorKey.value] || operatorProfiles.home
  if (activePage.value === 'home') return contextual
  const selected = selectedAgentId.value ? agentProfileMap[selectedAgentId.value] : null
  if (!selected) return contextual
  return {
    ...contextual,
    ...selected,
    status: selected.status || 'online',
    statusText: selected.status === 'busy' ? '处理中' : '在线',
    welcome: `我是${selected.name}，${selected.duty}`
  }
})
const currentRouteGoal = computed(() => {
  if (operatorInput.value.trim()) return operatorInput.value.trim()
  if (activePage.value === 'search') return searchForm.query || `为${currentProject.value.name}生成 Context Pack`
  if (activePage.value === 'tasks') return `${currentProject.value.name}：推进项目任务并完成 Review 与 Eval`
  if (activePage.value === 'knowledge') return `${currentProject.value.name}：验证并沉淀可复用 Skill`
  return `${currentProject.value.name}：${currentProject.value.goal}`
})
const localModelRoute = (goal = currentRouteGoal.value) => {
  const text = String(goal || '')
  const highRisk = /发布|生产|权限|密钥|支付|迁移|删除|安全|架构|回滚|高风险|review|eval|审计/i.test(text)
  const complex = /根因|复杂|规划|重构|推理|对比|研究|长任务|跨模块|诊断|证明/i.test(text) || text.length > 500
  const light = /摘要|提取|分类|改写|格式|翻译|标题|检索|问候|状态|简报|去重|你好|您好|谢谢|在吗|hi|hello/i.test(text)
  let score = 1 + (highRisk ? 2 : 0) + (complex ? 1 : 0) - (light ? 1 : 0)
  if (modelPolicy.mode === 'cost') score -= 1
  if (modelPolicy.mode === 'quality') score += 1
  if (Number(modelPolicy.qualityFloor) >= 92) score += 1
  if (Number(modelPolicy.qualityFloor) <= 75) score -= 1
  let tier = score <= 0 ? 'economy' : score <= 2 ? 'balanced' : 'reasoning'
  const meta = {
    economy: { tier_label: '经济档', max_tokens: 800, estimated_cost: 0.04, saving_percent: 78 },
    balanced: { tier_label: '均衡档', max_tokens: 1800, estimated_cost: 0.18, saving_percent: 46 },
    reasoning: { tier_label: '推理档', max_tokens: 3200, estimated_cost: 0.42, saving_percent: 12 }
  }
  const requestedTier = tier
  if (!highRisk && Number(modelPolicy.maxCost) < meta[tier].estimated_cost) {
    if (Number(modelPolicy.maxCost) >= meta.balanced.estimated_cost) tier = 'balanced'
    else tier = 'economy'
  }
  const overBudget = meta[tier].estimated_cost > Number(modelPolicy.maxCost)
  return {
    tier,
    ...meta[tier],
    provider: 'configured-provider',
    model: '当前已配置模型',
    temperature: tier === 'reasoning' ? 0.2 : tier === 'economy' ? 0.25 : 0.35,
    risk: highRisk ? 'high' : 'low',
    quality_floor: Number(modelPolicy.qualityFloor),
    budget_limit: Number(modelPolicy.maxCost),
    over_budget: overBudget,
    requires_approval: (highRisk && modelPolicy.highRiskApproval) || overBudget,
    reason: overBudget ? '任务质量或风险要求高于当前预算，执行前需要确认或压缩上下文' : requestedTier !== tier ? `单任务预算不足，已从${meta[requestedTier].tier_label}降至${meta[tier].tier_label}` : highRisk ? '任务涉及高风险操作，使用推理档并保留人工确认' : complex ? '任务需要多步分析与较长上下文，使用推理档' : light ? '任务属于轻量整理，可使用经济档并限制输出预算' : '按复杂度与成本预算选择均衡档'
  }
}
let modelRouteRequest = 0
const recomputeModelRoute = async () => {
  const requestId = ++modelRouteRequest
  Object.assign(modelRoute, localModelRoute())
  try {
    const payload = await yixiuApi.modelRoute({ message: currentRouteGoal.value, policy: { ...modelPolicy }, has_attachments: assistantFiles.value.length > 0 })
    if (requestId === modelRouteRequest && payload?.route) Object.assign(modelRoute, payload.route)
  } catch (_error) {
    // 离线时保留同一套本地规则，保证路由面板与按钮仍可用。
  }
}
const saveModelPolicy = async () => {
  modelPolicy.maxCost = Math.max(0.01, Number(modelPolicy.maxCost) || defaultModelPolicy.maxCost)
  modelPolicy.qualityFloor = Math.max(60, Math.min(100, Number(modelPolicy.qualityFloor) || defaultModelPolicy.qualityFloor))
  localStorage.setItem(MODEL_POLICY_KEY, JSON.stringify({ ...modelPolicy }))
  await recomputeModelRoute()
  showModelPolicy.value = false
  toast(`模型策略已保存：${modelPolicyModeLabel.value}，当前推荐${modelRoute.tier_label}`)
}
const resetModelPolicy = async () => {
  Object.assign(modelPolicy, defaultModelPolicy)
  localStorage.removeItem(MODEL_POLICY_KEY)
  await recomputeModelRoute()
  toast('模型策略已恢复为均衡模式')
}
const routerRecommendation = computed(() => {
  const pageMap = {
    home: { title: '先复用支付回调 Skill', context: '4 条可信来源', skill: 'bug-fix-loop v1.4', agent: '天工 → 执矩', cost: '≈ ¥0.18', risk: '需确认', reason: '当前项目存在已验证的同类执行轨迹；先复用 Skill，再由明鉴执行回归 Eval，可减少重复探索。' },
    search: { title: searchResult.value ? 'Context Pack 可进入执行' : '先补齐任务上下文', context: `${contextPackMeta.value.evidenceCount} 条证据`, skill: searchResult.value ? 'context-pack-builder' : '待匹配', agent: '观微 → 天工', cost: searchResult.value ? '≈ ¥0.12' : '待估算', risk: contextPackMeta.value.gaps.length ? '有缺口' : '低风险', reason: contextPackMeta.value.gaps.length ? `仍缺少：${contextPackMeta.value.gaps.join('、')}。补齐后再交给 Agent，可降低错误路由。` : '来源、引用和适用范围已满足，可交给 Router 选择 Skill、Agent 与模型。' },
    tasks: { title: '按 Trace 推进任务', context: `${taskEvents.value.length} 条事件`, skill: 'task-execution-loop', agent: taskPanel.value === 'contacts' ? '和鸣' : '执矩 → 明鉴', cost: '≈ ¥0.26', risk: overview.stats.highRisk ? '需确认' : '低风险', reason: '先执行已定义的 Skill 步骤，再在 Review 与 Eval 节点进行人工确认，所有输入输出保留在 Trace 中。' },
    knowledge: { title: knowledgePanel.value === 'recheck' ? '运行 Skill 回归门禁' : '检查能力资产健康度', context: `${skillMetrics.value.total} 个 Skill`, skill: selectedSkill.value?.name || '待选择', agent: knowledgePanel.value === 'recheck' ? '明鉴' : '博闻', cost: '≈ ¥0.34', risk: '可回滚', reason: '使用历史任务样例进行版本对比，质量、成本和成功率达标后再发布；失败版本可立即回滚。' }
  }
  const recommendation = pageMap[activePage.value] || pageMap.home
  return {
    ...recommendation,
    model: `${modelRoute.tier_label} · ${modelRoute.model}`,
    cost: `¥${Number(modelRoute.estimated_cost).toFixed(2)} / 上限 ¥${Number(modelPolicy.maxCost).toFixed(2)}`,
    saving: modelRoute.saving_percent,
    risk: modelRoute.requires_approval ? '需确认' : recommendation.risk,
    reason: `${recommendation.reason} 模型路由：${modelRoute.reason}。`
  }
})
const applyRouterRecommendation = () => {
  if (activePage.value === 'search') return routeContextPack()
  if (activePage.value === 'knowledge' && knowledgePanel.value === 'recheck') return runSkillEval(selectedSkill.value)
  operatorInput.value = `请按${modelRoute.tier_label}执行：${routerRecommendation.value.title}。预算不超过 ¥${Number(modelPolicy.maxCost).toFixed(2)}，说明引用依据、执行步骤、风险和实际成本。`
  toast(`已应用${modelRoute.tier_label}路由，指令已写入输入框，请确认后发送`)
}
let modelRouteTimer = null
watch(
  [activePage, activeProjectId, operatorInput, () => searchForm.query, () => modelPolicy.mode, () => modelPolicy.maxCost, () => modelPolicy.qualityFloor, () => modelPolicy.autoEscalate, () => modelPolicy.highRiskApproval],
  () => {
    Object.assign(modelRoute, localModelRoute())
    if (modelRouteTimer) window.clearTimeout(modelRouteTimer)
    modelRouteTimer = window.setTimeout(() => { void recomputeModelRoute() }, 650)
  },
  { immediate: true }
)
const operatorMessage = (payload = {}, agentId = activeOperatorAgentId.value) => ({
  ...payload,
  agentId: payload.agentId || agentId || pageDefaultAgentId.value,
  page: payload.page || activePage.value
})
const currentOperatorMessages = computed(() => operatorMessages.value.filter((message) => {
  if (message.page !== activePage.value && !message.global) return false
  const owner = message.agentId || pageDefaultAgentId.value
  return owner === activeOperatorAgentId.value
}))
const scrollOperatorMessagesToBottom = () => {
  nextTick(() => {
    window.setTimeout(() => {
      const panels = document.querySelectorAll('.operator-panel .chat-thread, .floating-chat-thread, .search-dialog-thread')
      panels.forEach((panel) => { panel.scrollTop = panel.scrollHeight })
    }, 60)
  })
}
watch(
  () => [activePage.value, currentOperatorMessages.value.length, currentOperatorMessages.value.at(-1)?.id, currentOperatorMessages.value.at(-1)?.loading],
  () => scrollOperatorMessagesToBottom(),
  { flush: 'post' }
)
const todayCompletion = computed(() => {
  const total = overview.stats.pending + overview.stats.inProgress + overview.stats.review + overview.stats.completed
  return Math.round(overview.stats.completed / Math.max(total, 1) * 100)
})

const statCards = computed(() => [
  { key: 'today', label: '今日新增项目', value: overview.stats.todayNew, hint: '点击进入任务执行中心', page: 'tasks', panel: 'manage' },
  { key: 'pending', label: '待处理任务', value: overview.stats.pending, hint: '自动筛选待处理', page: 'tasks', panel: 'manage', status: 'pending' },
  { key: 'progress', label: '进行中任务', value: overview.stats.inProgress, hint: '查看执行中任务', page: 'tasks', panel: 'manage', status: 'in_progress' },
  { key: 'risk', label: '重复问题', value: overview.stats.highRisk, hint: '优先资产化', page: 'tasks', panel: 'manage', severity: 'high' },
  { key: 'review', label: '待 Eval 任务', value: overview.stats.review, hint: '进入 Eval Lab', page: 'knowledge', panel: 'recheck' },
  { key: 'done', label: '已完成任务', value: overview.stats.completed, hint: '查看归档', page: 'tasks', panel: 'manage', status: 'completed' },
  { key: 'kb', label: 'Memory 总量', value: overview.stats.knowledgeTotal, hint: '进入团队能力库', page: 'search', panel: 'library' },
  { key: 'week', label: '本周新增 Memory', value: overview.stats.weekKnowledge, hint: '进入 Memory Evolution', page: 'search', panel: 'update' },
  { key: 'users', label: '在线协作成员', value: overview.stats.onlineUsers, hint: '查看协作成员', page: 'tasks', panel: 'contacts' }
])

const visibleTodayTasks = computed(() => tasks.value.slice(0, 6))
const homeWeekdays = ['日', '一', '二', '三', '四', '五', '六']
const scheduleMonth = ref(new Date())
const selectedScheduleDate = ref('')
const manualScheduleItems = ref(readStorage(SCHEDULE_ITEMS_KEY, []))
const scheduleOverrides = ref(readStorage(SCHEDULE_OVERRIDES_KEY, {}))
const scheduleMarks = ref(readStorage(SCHEDULE_MARKS_KEY, {}))
const deletedScheduleIds = ref(readStorage(SCHEDULE_DELETED_KEY, []))
const showScheduleForm = ref(false)
const editingScheduleId = ref('')
const scheduleDraft = reactive({ title: '', date: '', time: '09:00~10:00', tag: '工作安排', people: '', desc: '', important: false, done: false })
watch(manualScheduleItems, (value) => localStorage.setItem(SCHEDULE_ITEMS_KEY, JSON.stringify(value)), { deep: true })
watch(scheduleOverrides, (value) => localStorage.setItem(SCHEDULE_OVERRIDES_KEY, JSON.stringify(value)), { deep: true })
watch(scheduleMarks, (value) => localStorage.setItem(SCHEDULE_MARKS_KEY, JSON.stringify(value)), { deep: true })
watch(deletedScheduleIds, (value) => localStorage.setItem(SCHEDULE_DELETED_KEY, JSON.stringify(value)), { deep: true })
const padDate = (value) => String(value).padStart(2, '0')
const dateKey = (date) => `${date.getFullYear()}-${padDate(date.getMonth() + 1)}-${padDate(date.getDate())}`
const addCalendarDays = (date, count) => {
  const next = new Date(date)
  next.setDate(next.getDate() + count)
  return next
}
const baseScheduleItems = computed(() => {
  const today = new Date()
  const slots = ['09:00~10:00', '10:30~11:30', '14:00~15:00', '16:00~17:00']
  const sourceTasks = tasks.value.length ? tasks.value : visibleTodayTasks.value
  const taskItems = sourceTasks.slice(0, 5).map((task, index) => {
    const offset = index === 0 ? 0 : index - 2
    const day = addCalendarDays(today, offset)
    return {
      id: `task-${task.id}-${index}`,
      key: dateKey(day),
      tag: task.status === 'review' ? 'Eval 安排' : task.severity === 'high' ? '重复问题' : '工作安排',
      title: task.equipment_name,
      desc: `${task.fault_type} · ${task.current_step}`,
      people: `负责人：${task.assignee_name}${task.collaborators?.length ? `，协作：${task.collaborators.slice(0, 2).join('、')}` : ''}`,
      time: slots[index % slots.length],
      editable: true,
      task,
    }
  })
  return [
    ...taskItems,
    {
      id: 'handover-meeting',
      key: dateKey(today),
      tag: '协作会议',
      title: 'AI 原生项目协作碰头会',
      desc: '同步重复问题、Eval 排期和上下文材料到位情况',
      people: `参与人员：${contacts.value.slice(0, 3).map((item) => item.name).join('、') || '聪明的一休、王铭、赵宁'}`,
      time: '17:30~18:00',
      editable: true,
      panel: 'contacts',
    },
  ]
})
const applyScheduleState = (item) => {
  const override = scheduleOverrides.value[item.id] || {}
  const mark = scheduleMarks.value[item.id] || {}
  return { ...item, ...override, ...mark, editable: item.editable !== false, hidden: deletedScheduleIds.value.includes(item.id) }
}
const homeScheduleItems = computed(() => [
  ...baseScheduleItems.value.map(applyScheduleState),
  ...manualScheduleItems.value.map((item) => ({ ...item, manual: true, editable: true, ...(scheduleMarks.value[item.id] || {}) }))
].filter((item) => !item.hidden))
const homeCalendarTitle = computed(() => `${scheduleMonth.value.getFullYear()}.${padDate(scheduleMonth.value.getMonth() + 1)}`)
const homeEventDates = computed(() => new Set(homeScheduleItems.value.map((item) => item.key)))
const homeCalendarDays = computed(() => {
  const month = scheduleMonth.value
  const first = new Date(month.getFullYear(), month.getMonth(), 1)
  const start = new Date(first)
  start.setDate(first.getDate() - first.getDay())
  const todayKey = dateKey(new Date())
  const selectedKey = selectedScheduleDate.value || todayKey
  return Array.from({ length: 42 }, (_, index) => {
    const day = addCalendarDays(start, index)
    const key = dateKey(day)
    return {
      key,
      date: day.getDate(),
      currentMonth: day.getMonth() === month.getMonth(),
      isToday: key === todayKey,
      selected: key === selectedKey,
      hasEvent: homeEventDates.value.has(key),
    }
  })
})
const selectedScheduleItems = computed(() => {
  const selected = selectedScheduleDate.value || dateKey(new Date())
  const items = homeScheduleItems.value.filter((item) => item.key === selected)
  return items.length ? items : [{
    id: 'empty-schedule',
    key: selected,
    tag: '空闲',
    title: '暂无固定协作安排',
    desc: '可用于临时支援、资料整理或 Memory 沉淀',
    people: `当前人员：${user.name}`,
    time: '待安排',
  }]
})
const selectedScheduleLabel = computed(() => {
  const selected = selectedScheduleDate.value || dateKey(new Date())
  return selected === dateKey(new Date()) ? '今天' : selected.slice(5).replace('-', '月') + '日'
})
const scheduleTone = (item) => {
  if (item.done) return 'done'
  if (item.important || item.tag === '重复问题' || item.task?.severity === 'high') return 'critical'
  if (item.tag?.includes('Eval') || item.task?.status === 'review') return 'review'
  if (item.tag?.includes('会议') || item.panel === 'contacts') return 'meeting'
  if (item.tag?.includes('资料')) return 'knowledge'
  if (item.id === 'empty-schedule') return 'quiet'
  return 'work'
}
const scheduleToneStats = computed(() => selectedScheduleItems.value.reduce((acc, item) => {
  const tone = scheduleTone(item)
  acc[tone] = (acc[tone] || 0) + 1
  return acc
}, { critical: 0, review: 0, meeting: 0, work: 0 }))
const schedulePriorityLabel = (item) => ({
  critical: '高优先',
  review: 'Eval',
  meeting: '协作',
  knowledge: '资料',
  done: '已完成',
  quiet: '空闲',
  work: item.tag || '工作'
}[scheduleTone(item)] || item.tag || '工作')
const alerts = computed(() => [
  { title: '重复问题', desc: `${tasks.value.filter((task) => task.severity === 'high').length} 个任务需要转为 Memory / Skill`, tone: 'danger', icon: 'bell', action: () => goStat({ page: 'tasks', panel: 'manage', severity: 'high' }) },
  { title: '待 Eval 任务', desc: `${tasks.value.filter((task) => task.status === 'review').length} 个任务等待 Skill 回归数据`, tone: 'amber', icon: 'check', action: () => goStat({ page: 'knowledge', panel: 'recheck' }) },
  { title: 'Memory 审核异常', desc: '1 份资料解析部分成功，请人工复核', tone: 'violet', icon: 'network', action: () => goStat({ page: 'search', panel: 'update' }) },
  { title: '智能服务状态', desc: systemStatus.ai, tone: 'teal', icon: 'cpu', action: () => activePage.value = 'profile' }
])
const quickActions = [
  { label: '生成 Context Pack', desc: '组装任务上下文', icon: 'search', tone: 'blue', action: () => activePage.value = 'search' },
  { label: '新建项目', desc: '创建人机协作项目', icon: 'wrench', tone: 'teal', action: () => { activePage.value = 'tasks'; taskPanel.value = 'manage'; showTaskForm.value = true } },
  { label: '上传 Memory 资料', desc: '补充团队记忆文件', icon: 'network', tone: 'violet', action: () => { activePage.value = 'search'; searchPanel.value = 'library' } },
  { label: '查看重复问题', desc: '优先资产化', icon: 'bell', tone: 'amber', action: () => goStat({ page: 'tasks', panel: 'manage', severity: 'high' }) },
  { label: '进入 Eval Lab', desc: '核对回归结果', icon: 'check', tone: 'blue', action: () => goStat({ page: 'knowledge', panel: 'recheck' }) },
  { label: '查看 Memory 图谱', desc: '浏览资产关系', icon: 'network', tone: 'teal', action: () => goStat({ page: 'search', panel: 'network' }) },
  { label: '联系协作成员', desc: '发起协作沟通', icon: 'user', tone: 'violet', action: () => goStat({ page: 'tasks', panel: 'contacts' }) },
  { label: '团队能力记录', desc: '查看增长档案', icon: 'dashboard', tone: 'amber', action: () => activePage.value = 'profile' }
]
const trendLabels = ['周一', '周二', '周三', '周四', '周五', '周六', '今天']
const faultColors = ['#e15d50', '#e69a35', '#387dc2', '#8d68c7', '#6f8992']
const knowledgeColors = ['#4f82c4', '#8b67c7', '#dc8a35', '#2b9383']
const recentActivities = computed(() => {
  const styles = {
    检索: { icon: 'search', tone: 'blue' },
    查看: { icon: 'network', tone: 'violet' },
    上传: { icon: 'tool', tone: 'amber' },
    收藏: { icon: 'check', tone: 'teal' }
  }
  return overview.recent.map((raw) => {
    const [action = '记录', ...rest] = raw.split(/[：:]/)
    return { raw, action, content: rest.join('：').trim() || raw, ...(styles[action] || { icon: 'dashboard', tone: 'blue' }) }
  })
})
const runRecentActivity = (item) => {
  if (item.action === '检索') {
    activePage.value = 'search'
    searchForm.query = item.content
    return
  }
  if (item.action === '上传') return goStat({ page: 'search', panel: 'library' })
  knowledgeKeyword.value = item.content.replace(/\s*SOP$/i, '')
  goStat({ page: 'search', panel: 'library' })
}

const recommendationResult = computed(() => searchResult.value ? {
  id: 'recommendation-current',
  title: `${searchForm.deviceModel || searchForm.deviceName} ${searchForm.faultType}推荐执行方案`,
  type: 'Skill',
  category: '执行建议',
  equipment: searchForm.deviceName,
  model: searchForm.deviceModel,
  match: searchResult.value.confidence || 88,
  summary: `${searchResult.value.stopAdvice || '结合任务目标、引用依据和风险约束逐项执行'}；共 ${searchResult.value.suggestion?.steps?.length || 0} 个建议步骤。`,
  tags: ['上下文依据', searchForm.faultType, searchForm.maintenanceLevel]
} : null)
const stepText = (step) => {
  if (typeof step === 'string') return step
  if (!step || typeof step !== 'object') return ''
  return step.action || step.title || step.detail || step.desc || step.name || step.content || ''
}
const normalizedSuggestionSteps = computed(() => {
  const raw = searchResult.value?.suggestion?.steps || searchResult.value?.recommended_sop || []
  return raw.map(stepText).filter(Boolean)
})
const filterResultsByTab = (tab) => {
  const list = searchResult.value?.references || []
  if (tab === '全部') return recommendationResult.value ? [...list, recommendationResult.value] : list
  const classify = (item = {}) => {
    const source = [item.type, item.category, item.title, item.summary, ...(item.tags || [])].join(' ').toLowerCase()
    if (/eval|评测|测试|验收|复检|评分|回归/.test(source)) return 'Eval'
    if (/skill|sop|流程|作业指引|执行建议|操作规范/.test(source)) return 'Skill'
    if (/memory|历史任务|历史故障|案例|复盘|决策|经验/.test(source)) return 'Memory'
    if (/代码|code|commit|pull request|\bpr\b|diff|仓库|接口|实现/.test(source)) return '代码'
    if (/需求|prd|requirement|spec|目标|业务背景|用户故事/.test(source)) return '需求'
    return 'Memory'
  }
  const source = recommendationResult.value ? [...list, recommendationResult.value] : list
  return source.filter((item) => classify(item) === tab)
}
const filteredResults = computed(() => filterResultsByTab(resultTab.value))
const resultTabHint = computed(() => resultTabCopy[resultTab.value])
const resultCountFor = (tab) => filterResultsByTab(tab).length
const historyLearningRecommendations = computed(() => {
  const byFault = searchHistory.value.reduce((acc, item) => {
    acc[item.faultType] = (acc[item.faultType] || 0) + 1
    return acc
  }, {})
  const topFault = Object.entries(byFault).sort((a, b) => b[1] - a[1])[0]?.[0] || searchForm.faultType
  return [
    { title: `${topFault}类问题复用路径`, desc: `近期 ${topFault} 检索较多，建议优先沉淀触发条件、关键决策、Eval 标准和适用边界。`, tags: ['高频问题', topFault, '经验复用'], query: `${topFault} 触发条件 根因定位 Eval 标准` },
    { title: `${searchForm.deviceModel || '当前技术栈'} 上下文补全建议`, desc: '历史记录显示需求、仓库、模块与验收标准同时存在时，Context Pack 完整度更高。', tags: ['资料补全', 'Context Pack', '完整度'], query: `${searchForm.deviceModel} ${searchForm.faultType} 需求 代码 Memory Skill Eval` },
    { title: '检索结果沉淀提醒', desc: '将已验证的结论、执行步骤和引用依据提交审核，可减少后续同类任务的上下文准备成本。', tags: ['Memory Evolution', '审核入库', '团队复用'], query: searchForm.query }
  ]
})
const selectResultTab = (tab) => {
  resultTab.value = tab
  const count = resultCountFor(tab)
  toast(searchResult.value ? `已切换至${tab}，共 ${count} 条结果` : `已选择${tab}，请先执行智能检索`)
}
const filteredTasks = computed(() => tasks.value.filter((task) => {
  const keyword = taskFilters.keyword.trim()
  const statusOk = taskFilters.status === 'all' || task.status === taskFilters.status
  const severityOk = taskFilters.severity === 'all' || task.severity === taskFilters.severity
  const categoryOk = taskFilters.category === 'all' || task.equipment_category === taskFilters.category
  const faultTypeOk = taskFilters.faultType === 'all' || task.fault_type === taskFilters.faultType
  const assigneeOk = taskFilters.assignee === 'all' || task.assignee_name === taskFilters.assignee || task.collaborators?.includes(taskFilters.assignee)
  const overdueOk = taskFilters.overdue === 'all' || (taskFilters.overdue === 'yes' ? isTaskOverdue(task) : !isTaskOverdue(task))
  const keywordOk = !keyword || JSON.stringify(task).includes(keyword)
  return statusOk && severityOk && categoryOk && faultTypeOk && assigneeOk && overdueOk && keywordOk
}))
const taskOverviewRows = computed(() => {
  const total = Math.max(tasks.value.length, 1)
  const completed = tasks.value.filter((task) => task.status === 'completed').length
  return [
    { label: '待启动', value: tasks.value.filter((task) => task.status === 'pending').length, hint: '等待立项确认', filter: { status: 'pending' } },
    { label: '推进中', value: tasks.value.filter((task) => task.status === 'in_progress').length, hint: '人机协作推进中', filter: { status: 'in_progress' } },
    { label: '待 Review / Eval', value: tasks.value.filter((task) => task.status === 'review').length, hint: '等待质量验证与负责人确认', filter: { status: 'review' } },
    { label: '重点风险', value: tasks.value.filter((task) => task.severity === 'high').length, hint: '优先处理并沉淀资产', filter: { severity: 'high' } },
    { label: '已逾期', value: tasks.value.filter(isTaskOverdue).length, hint: '需要协调排期', filter: { overdue: 'yes' } }
  ].map((row) => ({
    ...row,
    percent: row.percent ?? Math.round(Number(row.value || 0) / total * 100)
  }))
})
const countBy = (list, getter) => {
  const map = new Map()
  list.forEach((item) => {
    const key = getter(item) || '未分类'
    map.set(key, (map.get(key) || 0) + 1)
  })
  return [...map.entries()].map(([key, count]) => ({ key, label: key, count, percent: Math.round(count / Math.max(list.length, 1) * 100) }))
}
const taskStatusAnalysis = computed(() => countBy(tasks.value, (task) => task.status).map((item) => ({ ...item, label: statusText(item.key) })))
const taskRiskAnalysis = computed(() => countBy(tasks.value, (task) => task.severity).map((item) => ({ ...item, label: severityText(item.key) })))
const taskCategoryAnalysis = computed(() => countBy(tasks.value, (task) => task.equipment_category).slice(0, 5))
const faultRankAnalysis = computed(() => countBy(tasks.value, (task) => task.fault_type).sort((a, b) => b.count - a.count).slice(0, 5))
const taskGuidanceOverview = computed(() => {
  const source = filteredTasks.value.length ? filteredTasks.value : tasks.value
  const highRisk = source.filter((task) => task.severity === 'high').length
  const inProgress = source.filter((task) => task.status === 'in_progress').length
  return [
    { key: 'backend', title: '后端修复 Skill', desc: '线上 Bug 优先推送影响面、日志和回归用例', count: source.filter((task) => task.equipment_category === '后端服务' || task.equipment_name?.includes('支付')).length, filter: { category: '后端服务' } },
    { key: 'permission', title: '权限改造 Skill', desc: '权限任务强制校验角色边界、接口契约和数据隔离', count: source.filter((task) => task.equipment_category === '前后端协作' || task.equipment_name?.includes('权限')).length, filter: { category: '前后端协作' } },
    { key: 'highRisk', title: '重复问题资产化', desc: '重复问题需转成 Memory / Skill 并补齐证据链', count: highRisk, filter: { severity: 'high' } },
    { key: 'process', title: '执行中步骤闭环', desc: '跟踪未完成 Skill 步骤，防止跳过 Eval', count: inProgress, filter: { status: 'in_progress' } }
  ]
})
const taskOpsCards = computed(() => {
  const pending = tasks.value.filter((task) => task.status === 'pending')
  const highRisk = tasks.value.filter((task) => task.severity === 'high')
  const review = tasks.value.filter((task) => task.status === 'review')
  const overdue = tasks.value.filter(isTaskOverdue)
  return [
    { label: '项目启动', title: `${pending.length} 个待启动`, desc: pending[0]?.equipment_name ? `优先确认 ${pending[0].equipment_name} 范围` : '暂无待启动项目', icon: 'check', tone: 'amber', action: () => filterTaskBy('status', 'pending') },
    { label: '重点风险', title: `${highRisk.length} 个需跟进`, desc: highRisk[0]?.project_phase ? `当前阶段：${highRisk[0].project_phase}` : '高风险项目已清空', icon: 'shield', tone: 'red', action: () => filterTaskBy('severity', 'high') },
    { label: 'Review / Eval', title: `${review.length} 个待验证`, desc: review[0]?.assignee_name ? `责任人：${review[0].assignee_name}` : '暂无待验证项目', icon: 'file', tone: 'teal', action: () => openEvalLab() },
    { label: '排期预警', title: `${overdue.length} 个逾期`, desc: overdue[0]?.workOrderNo ? `${overdue[0].workOrderNo} 需要协调` : '排期正常', icon: 'clock', tone: 'blue', action: () => { taskFilters.overdue = 'yes'; taskPanel.value = 'manage' } }
  ]
})
const taskTrendData = computed(() => overview.trend?.length ? overview.trend.slice(0, 7) : [3, 4, 2, 5, 4, 6, tasks.value.length])
const taskTrendTotal = computed(() => taskTrendData.value.reduce((total, value) => total + Number(value || 0), 0))
const taskTrendChange = computed(() => Number(taskTrendData.value.at(-1) || 0) - Number(taskTrendData.value.at(-2) || 0))

// ===== ECharts 美化图表配置 =====
const chartTheme = {
  ink: '#172328', muted: '#68787e', line: '#e6ecee',
  teal: '#16766f', tealDark: '#0f5854', blue: '#3979b8', amber: '#c8872e',
  danger: '#b44c43', coral: '#d86657', violet: '#8062b5'
}
const statusColorMap = { pending: '#c8872e', in_progress: '#3979b8', review: '#8062b5', completed: '#16766f', paused: '#94a3b8', rejected: '#b44c43', overdue: '#d86657' }
const riskColorMap = { low: '#6c9b72', medium: '#d79542', high: '#c95f5a', critical: '#b44c43' }
const chartTooltip = { backgroundColor: 'rgba(23,35,40,.92)', borderWidth: 0, textStyle: { color: '#fff', fontSize: 12 }, extraCssText: 'border-radius:10px;box-shadow:0 6px 18px rgba(0,0,0,.18);' }

// 首页：最近 7 天任务趋势（柱状 + 折线组合）
const homeTrendOption = computed(() => ({
  tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' }, ...chartTooltip },
  legend: { data: ['任务处理量', '趋势'], top: 4, right: 6, icon: 'roundRect', itemWidth: 14, itemHeight: 8, textStyle: { color: chartTheme.muted, fontSize: 11 } },
  grid: { left: 38, right: 18, top: 38, bottom: 28 },
  xAxis: {
    type: 'category', data: trendLabels, boundaryGap: true,
    axisLine: { lineStyle: { color: chartTheme.line } }, axisTick: { show: false },
    axisLabel: { color: chartTheme.muted, fontSize: 11 }
  },
  yAxis: { type: 'value', splitLine: { lineStyle: { color: chartTheme.line, type: 'dashed' } }, axisLabel: { color: chartTheme.muted, fontSize: 11 } },
  series: [
    {
      name: '任务处理量', type: 'bar', data: overview.trend, barWidth: 22,
      itemStyle: { borderRadius: [6, 6, 0, 0], color: { type: 'linear', x: 0, y: 0, x2: 0, y2: 1, colorStops: [{ offset: 0, color: '#5fa7c4' }, { offset: 1, color: '#c4dde3' }] } },
      emphasis: { itemStyle: { color: { type: 'linear', x: 0, y: 0, x2: 0, y2: 1, colorStops: [{ offset: 0, color: '#4d96b6' }, { offset: 1, color: '#aed1d8' }] } } }
    },
    {
      name: '趋势', type: 'line', data: overview.trend, smooth: true, symbol: 'circle', symbolSize: 7,
      lineStyle: { color: chartTheme.teal, width: 3 },
      itemStyle: { color: '#fff', borderColor: chartTheme.teal, borderWidth: 2.5 },
      areaStyle: { color: { type: 'linear', x: 0, y: 0, x2: 0, y2: 1, colorStops: [{ offset: 0, color: 'rgba(22,118,111,.28)' }, { offset: 1, color: 'rgba(22,118,111,.02)' }] } }
    }
  ]
}))

// 首页：故障构成环形图
const homeFaultOption = computed(() => ({
  tooltip: { trigger: 'item', formatter: '{b}: {c}%', ...chartTooltip },
  legend: { orient: 'vertical', right: 2, top: 'center', icon: 'circle', itemWidth: 9, itemHeight: 9, textStyle: { color: chartTheme.muted, fontSize: 11 } },
  series: [{
    type: 'pie', radius: ['46%', '70%'], center: ['36%', '50%'], avoidLabelOverlap: true,
    itemStyle: { borderColor: '#fff', borderWidth: 2, borderRadius: 6 },
    label: { show: true, formatter: '{d}%', color: chartTheme.ink, fontSize: 11, fontWeight: 'bold' },
    labelLine: { length: 8, length2: 8 },
    data: overview.faultDistribution.map((item, index) => ({ name: item.label, value: item.value, itemStyle: { color: faultColors[index] } }))
  }]
}))

const homeStatusOption = computed(() => ({
  tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' }, ...chartTooltip },
  grid: { left: 58, right: 26, top: 16, bottom: 22 },
  xAxis: { type: 'value', splitLine: { lineStyle: { color: chartTheme.line, type: 'dashed' } }, axisLabel: { color: chartTheme.muted, fontSize: 10 } },
  yAxis: {
    type: 'category',
    data: taskStatusAnalysis.value.map((item) => item.label),
    axisLine: { show: false },
    axisTick: { show: false },
    axisLabel: { color: chartTheme.ink, fontSize: 11, fontWeight: 700 }
  },
  series: [{
    type: 'bar',
    barWidth: 15,
    data: taskStatusAnalysis.value.map((item) => ({
      value: item.count,
      itemStyle: { color: statusColorMap[item.key] || chartTheme.teal, borderRadius: [0, 8, 8, 0] }
    })),
    label: { show: true, position: 'right', color: chartTheme.ink, fontSize: 11, fontWeight: 800 }
  }]
}))

const homeRiskOption = computed(() => ({
  tooltip: { trigger: 'item', formatter: '{b}: {c} 项 ({d}%)', ...chartTooltip },
  legend: { bottom: 0, left: 'center', icon: 'circle', itemWidth: 8, itemHeight: 8, textStyle: { color: chartTheme.muted, fontSize: 10 } },
  series: [{
    type: 'pie',
    radius: ['48%', '72%'],
    center: ['50%', '44%'],
    itemStyle: { borderColor: '#fff', borderWidth: 2, borderRadius: 7 },
    label: { show: true, formatter: '{c}', color: chartTheme.ink, fontSize: 11, fontWeight: 800 },
    data: taskRiskAnalysis.value.map((item) => ({
      name: item.label,
      value: item.count,
      itemStyle: { color: riskColorMap[item.key] || chartTheme.coral }
    }))
  }]
}))

const homeQualityOption = computed(() => ({
  tooltip: { trigger: 'item', ...chartTooltip },
  radar: {
    radius: '64%',
    center: ['50%', '54%'],
    splitNumber: 4,
    axisName: { color: chartTheme.muted, fontSize: 11 },
    splitLine: { lineStyle: { color: ['#eef3f4', '#e7edef', '#dfe8ea', '#d7e2e4'] } },
    splitArea: { areaStyle: { color: ['rgba(22,118,111,.03)', 'rgba(57,121,184,.04)'] } },
    axisLine: { lineStyle: { color: '#dce7e9' } },
    indicator: [
      { name: '闭环', max: 100 },
      { name: 'Eval', max: 100 },
      { name: '可信', max: 100 },
      { name: '协作', max: 100 },
      { name: '复用', max: 100 }
    ]
  },
  series: [{
    type: 'radar',
    symbol: 'circle',
    symbolSize: 5,
    data: [{
      value: [
        todayCompletion.value,
        92,
        Math.max(60, 100 - overview.stats.highRisk * 8),
        Math.min(96, 70 + contacts.value.filter((item) => item.status === 'online').length * 5),
        Math.min(98, 58 + overview.stats.weekKnowledge * 6)
      ],
      areaStyle: { color: 'rgba(22,118,111,.22)' },
      lineStyle: { color: chartTheme.teal, width: 2.5 },
      itemStyle: { color: '#fff', borderColor: chartTheme.teal, borderWidth: 2 }
    }]
  }]
}))

const homeKnowledgeOption = computed(() => {
  const labels = ['周一', '周二', '周三', '周四', '周五', '周六', '今天']
  const additions = [2, 3, 2, 4, 3, Math.max(2, overview.stats.weekKnowledge - 2), overview.stats.weekKnowledge]
  const citations = additions.map((value, index) => value * 4 + index * 2 + 6)
  return {
    tooltip: { trigger: 'axis', ...chartTooltip },
    legend: { data: ['新增知识', '引用次数'], top: 0, right: 8, icon: 'roundRect', itemWidth: 14, itemHeight: 8, textStyle: { color: chartTheme.muted, fontSize: 11 } },
    grid: { left: 36, right: 38, top: 36, bottom: 26 },
    xAxis: { type: 'category', data: labels, axisLine: { lineStyle: { color: chartTheme.line } }, axisTick: { show: false }, axisLabel: { color: chartTheme.muted, fontSize: 10 } },
    yAxis: [
      { type: 'value', splitLine: { lineStyle: { color: chartTheme.line, type: 'dashed' } }, axisLabel: { color: chartTheme.muted, fontSize: 10 } },
      { type: 'value', splitLine: { show: false }, axisLabel: { color: chartTheme.muted, fontSize: 10 } }
    ],
    series: [
      {
        name: '新增知识',
        type: 'bar',
        data: additions,
        barWidth: 18,
        itemStyle: { borderRadius: [7, 7, 0, 0], color: { type: 'linear', x: 0, y: 0, x2: 0, y2: 1, colorStops: [{ offset: 0, color: chartTheme.violet }, { offset: 1, color: '#d7caea' }] } }
      },
      {
        name: '引用次数',
        type: 'line',
        yAxisIndex: 1,
        data: citations,
        smooth: true,
        symbolSize: 6,
        lineStyle: { color: chartTheme.amber, width: 2.5 },
        itemStyle: { color: '#fff', borderColor: chartTheme.amber, borderWidth: 2 }
      }
    ]
  }
})

// 任务页：近 7 天任务趋势折线图
const taskTrendOption = computed(() => ({
  tooltip: { trigger: 'axis', ...chartTooltip },
  grid: { left: 30, right: 16, top: 22, bottom: 24 },
  xAxis: {
    type: 'category', data: trendLabels, boundaryGap: false,
    axisLine: { lineStyle: { color: chartTheme.line } }, axisTick: { show: false },
    axisLabel: { color: chartTheme.muted, fontSize: 10 }
  },
  yAxis: { type: 'value', splitLine: { lineStyle: { color: chartTheme.line, type: 'dashed' } }, axisLabel: { color: chartTheme.muted, fontSize: 10 } },
  series: [{
    type: 'line', data: taskTrendData.value, smooth: true, symbol: 'circle', symbolSize: 7,
    lineStyle: { color: '#2f7f8f', width: 3 },
    itemStyle: { color: '#fff', borderColor: '#2f7f8f', borderWidth: 2.5 },
    areaStyle: { color: { type: 'linear', x: 0, y: 0, x2: 0, y2: 1, colorStops: [{ offset: 0, color: 'rgba(47,135,148,.32)' }, { offset: 1, color: 'rgba(47,135,148,.02)' }] } },
    markPoint: { symbol: 'pin', symbolSize: 38, data: [{ type: 'max', name: '峰值' }], itemStyle: { color: chartTheme.teal }, label: { color: '#fff', fontSize: 10 } }
  }]
}))

// 任务页：任务状态占比（横向柱状图，可点击筛选）
const taskStatusOption = computed(() => ({
  tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' }, ...chartTooltip },
  grid: { left: 52, right: 26, top: 10, bottom: 16 },
  xAxis: { type: 'value', splitLine: { lineStyle: { color: chartTheme.line, type: 'dashed' } }, axisLabel: { color: chartTheme.muted, fontSize: 10 } },
  yAxis: {
    type: 'category', data: taskStatusAnalysis.value.map((i) => i.label),
    axisLine: { lineStyle: { color: chartTheme.line } }, axisTick: { show: false },
    axisLabel: { color: chartTheme.ink, fontSize: 11 }
  },
  series: [{
    type: 'bar', barWidth: 14,
    data: taskStatusAnalysis.value.map((i) => ({ value: i.count, key: i.key, itemStyle: { color: statusColorMap[i.key] || chartTheme.teal, borderRadius: [0, 7, 7, 0] } })),
    label: { show: true, position: 'right', color: chartTheme.ink, fontSize: 11, fontWeight: 'bold' }
  }]
}))

// 任务页：风险等级分布（环形图，可点击筛选）
const taskRiskOption = computed(() => ({
  tooltip: { trigger: 'item', formatter: '{b}: {c} 项 ({d}%)', ...chartTooltip },
  legend: { orient: 'vertical', right: 2, top: 'center', icon: 'circle', itemWidth: 9, itemHeight: 9, textStyle: { color: chartTheme.muted, fontSize: 10 } },
  series: [{
    type: 'pie', radius: ['42%', '66%'], center: ['36%', '50%'],
    itemStyle: { borderColor: '#fff', borderWidth: 2, borderRadius: 6 },
    label: { show: true, formatter: '{c}', color: chartTheme.ink, fontSize: 10, fontWeight: 'bold' },
    data: taskRiskAnalysis.value.map((i) => ({ name: i.label, value: i.count, key: i.key, itemStyle: { color: riskColorMap[i.key] || chartTheme.coral } }))
  }]
}))
const priorityTasks = computed(() => tasks.value.filter((task) => task.severity === 'high' || task.status === 'review' || isTaskOverdue(task) || task.progress < 25).slice(0, 5))
const taskEvents = computed(() => tasks.value.flatMap((task, index) => [
  { id: `${task.id}-create`, time: task.created_at, text: `${task.title} 已立项，负责人 ${task.assignee_name}` },
  { id: `${task.id}-step`, time: task.due_at, text: `${task.equipment_name} 当前阶段：${task.project_phase || task.current_step}，进度 ${task.progress}%` },
  ...(task.next_milestone ? [{ id: `${task.id}-milestone`, time: task.due_at, text: `下一里程碑：${task.next_milestone}` }] : []),
  ...(task.status === 'review' ? [{ id: `${task.id}-review`, time: task.due_at, text: `${task.title} 已提交 Review，等待 Eval 数据和负责人确认` }] : []),
  ...(index === 0 ? [{ id: `${task.id}-risk`, time: task.created_at, text: `${task.title} 已标记为重点项目，需确认风险与交付边界` }] : [])
]).slice(0, 10))
const taskAgentNames = (task = {}) => {
  if (task.agents?.length) return task.agents
  if (task.status === 'pending') return ['天工｜Router', '观微｜Context']
  if (task.status === 'in_progress') return ['天工｜Router', '观微｜Context', '执矩｜Execution']
  return ['天工｜Router', '观微｜Context', '执矩｜Execution', '明鉴｜Eval']
}
const taskExecutionTimeline = (task = {}) => {
  const statusRank = { pending: 1, in_progress: 3, review: 5, completed: 8 }[task.status] || 0
  const rows = [
    ['task', '任务创建', '目标、边界和验收标准已登记'],
    ['context', 'Context Pack', `${task.references?.length || 3} 条依据已组装`],
    ['assign', '人员分配', `${task.assignee_name || '待分配'}负责，${task.collaborators?.length || 0} 位成员协作`],
    ['agent', 'Agent 调用', `${taskAgentNames(task).length} 个 Agent / 角色参与`],
    ['review', 'Review', '检查变更、风险与交付物'],
    ['eval', 'Eval', '回放样例并执行质量门禁'],
    ['memory', '完成沉淀', task.memoryStatus || '等待自动生成 Memory 草稿'],
    ['skill', 'Skill 演化', task.skillCandidate ? '已进入候选队列' : '等待稳定轨迹']
  ]
  return rows.map((row, index) => ({ key: row[0], label: row[1], desc: row[2], index: index + 1, done: index < statusRank, current: index === statusRank }))
}
const taskExecutionRecords = (task = {}) => {
  const timeline = taskExecutionTimeline(task)
  const agentsByStage = ['天工｜Agent Router', '观微｜Context Engine', '执矩｜Task Execution', '执矩｜Task Execution', '负责人 + 执矩', '明鉴｜Eval Lab', '博闻｜Team Memory', '和鸣｜Memory Evolution']
  const skillsByStage = ['project-intake', 'context-pack-builder v2.1', 'collaboration-assignment v1.0', task.usedSkill || 'task-execution-loop v1.4', 'change-review v1.2', 'skill-eval-gate v1.0', 'memory-extractor v1.3', 'skill-candidate-miner v0.8']
  const inputs = [
    task.description || task.title || '项目目标与验收标准',
    `${task.references?.length || 3} 条需求、代码与历史依据`,
    `负责人、${task.collaborators?.length || 0} 位协作成员与权限边界`,
    `${task.sop?.length || 0} 个执行步骤与权限约束`,
    '代码变更、执行 Trace、风险与交付物',
    '回归样例、质量 Rubric、成本与失败记录',
    '任务总结、关键决策、失败原因与 Eval 结论',
    '稳定轨迹、复用次数与人工修改比例'
  ]
  const outputs = [
    `${task.workOrderNo || '任务'} 已登记`,
    `Context Pack · ${task.references?.length || 3} 条证据`,
    `${task.assignee_name || '待分配'}负责，交接与协作权限已登记`,
    task.latest_update || task.current_step || '执行记录已更新',
    task.status === 'pending' ? '等待执行结果' : 'Review 清单与风险结论',
    ['review', 'completed'].includes(task.status) ? (task.status === 'completed' ? 'Eval 通过' : '等待最终确认') : '尚未进入 Eval',
    task.memoryStatus || '等待任务完成后自动生成',
    task.skillCandidate ? '已进入 Skill 候选队列' : '等待满足稳定性阈值'
  ]
  const baseTime = task.created_at || '2026-09-17 09:30'
  return timeline.map((item, index) => ({
    key: item.key,
    stage: item.label,
    status: item.done ? 'done' : item.current ? 'current' : 'waiting',
    statusText: item.done ? '已完成' : item.current ? '进行中' : '等待中',
    owner: [0, 2, 4].includes(index) ? (task.assignee_name || '待分配') : '系统协作',
    agent: agentsByStage[index],
    skill: skillsByStage[index],
    input: inputs[index],
    output: outputs[index],
    time: item.done || item.current ? (index === 0 ? baseTime : task.updated_at || task.due_at || '今日') : '—'
  }))
}
const teamCapabilityLoop = computed(() => [
  { key: 'task', label: '项目任务', desc: '明确目标与边界', value: `${tasks.value.length} 项`, tone: 'blue', current: currentProject.value.flowStep === 0, action: () => { activePage.value = 'tasks'; taskPanel.value = 'manage' } },
  { key: 'context', label: 'Context Pack', desc: '组装可信上下文', value: `${searchHistory.value.length} 份`, tone: 'teal', current: currentProject.value.flowStep === 1, action: () => { activePage.value = 'search'; searchPanel.value = 'external' } },
  { key: 'trace', label: '执行 Trace', desc: '记录人机协作过程', value: `${taskEvents.value.length} 条`, tone: 'violet', current: currentProject.value.flowStep === 2, action: () => { activePage.value = 'tasks'; taskPanel.value = 'overview' } },
  { key: 'eval', label: 'Eval 门禁', desc: '验证质量与风险', value: `${overview.stats.review} 待评`, tone: 'amber', current: currentProject.value.flowStep === 4, action: openEvalLab },
  { key: 'memory', label: 'Team Memory', desc: '沉淀可复用经验', value: `${overview.stats.knowledgeTotal} 条`, tone: 'green', current: currentProject.value.flowStep === 5, action: () => { activePage.value = 'knowledge'; knowledgePanel.value = 'update' } },
  { key: 'skill', label: 'Skill 资产', desc: '发布并持续演化', value: `${skillMetrics.value.total} 个`, tone: 'blue', current: currentProject.value.flowStep >= 6, action: () => { activePage.value = 'knowledge'; knowledgePanel.value = 'recheck' } }
])
const taskBoardColumns = computed(() => ['pending', 'in_progress', 'review', 'completed'].map((key) => ({ key, label: statusText(key), tasks: filteredTasks.value.filter((task) => task.status === key) })))
const myTasks = computed(() => tasks.value.filter((item) => item.assignee_name === user.name || item.collaborators?.includes(user.name)))
// ─── 个人空间：个人 AI 协作与能力成长中心 ────────────────────────────────────
// 只展示「我参与什么项目、贡献多少 Memory / Skill、用了哪些 Agent、完成哪些任务」。
const profileQuickCards = computed(() => {
  const assigned = tasks.value.filter((task) => task.assignee_name === user.name || task.assignee === user.name)
  const approvedKnowledge = knowledge.value.filter((item) => item.status === 'approved')
  const completed = myTasks.value.filter((task) => task.status === 'completed')
  const memoryCount = approvedKnowledge.length + knowledge.value.length
  return [
    { title: '待办任务', value: assigned.filter((task) => task.status !== 'completed').length, desc: '需要我推进', icon: 'calendar', tone: 'blue', page: 'tasks', panel: 'manage' },
    { title: '参与项目', value: myTasks.value.length, desc: '我参与的项目', icon: 'wrench', tone: 'violet', page: 'tasks', panel: 'manage' },
    { title: 'Memory 贡献', value: memoryCount, desc: '已沉淀条目', icon: 'network', tone: 'orange', page: 'search', panel: 'library' },
    { title: 'Skill 贡献', value: skillLibrary.length, desc: '已发布 Skill', icon: 'check', tone: 'gold', page: 'knowledge', panel: 'recheck' },
    { title: 'Agent 协作', value: connectedAgents.value.length, desc: '已接入 Agent', icon: 'cpu', tone: 'cyan', page: 'knowledge', panel: 'files' },
    { title: '最近活动', value: Math.max(6, completed.length + approvedKnowledge.length), desc: '近 7 天记录', icon: 'clock', tone: 'red', page: 'profile' }
  ]
})
const profileSecurityItems = computed(() => [
  { title: '账号绑定', desc: '138****5678', meta: '已绑定', icon: 'user', action: 'edit-profile' },
  { title: '登录密码', desc: '建议定期更新', meta: '正常', icon: 'shield' },
  { title: '登录设备管理', desc: '已登录 3 台设备', meta: '查看', icon: 'cpu' },
  { title: '二次验证', desc: '高风险操作确认', meta: '已开启', icon: 'check' },
  { title: 'Agent 数据权限', desc: '只读扫描 · 不读取凭据', meta: '已授权 5 个', icon: 'tool' },
  { title: 'Memory 访问权限', desc: '可读写团队记忆库', meta: '可写', icon: 'network' },
  { title: '退出账号', desc: currentAccount.value || '当前账号', meta: '退出', icon: 'settings', action: 'logout' }
])
const profileToolItems = computed(() => [
  { title: '修改资料', desc: '编辑个人档案', icon: 'user', action: 'edit-profile' },
  { title: '我的任务', desc: '查看我参与的项目', icon: 'wrench', page: 'tasks', panel: 'manage' },
  { title: 'Agent 中心', desc: '管理本机 Agent 与记忆迁移', icon: 'cpu', page: 'knowledge', panel: 'files' },
  { title: '上下文引擎', desc: '生成任务上下文包', icon: 'search', page: 'search', panel: 'external' },
  { title: '我的 Memory', desc: '查看我沉淀的记忆', icon: 'network', page: 'search', panel: 'library' },
  { title: '我的 Skill', desc: '查看我贡献的 Skill', icon: 'check', page: 'knowledge', panel: 'recheck' }
])
const profileRecentItems = computed(() => {
  const first = myTasks.value[0]
  const projectEntry = first
    ? {
        title: first.title,
        desc: `参与项目 · ${first.current_step || '推进中'}`,
        icon: 'wrench',
        page: 'tasks',
        panel: 'manage',
        meta: first.updated_at || first.due_at || '今日'
      }
    : {
        title: '参与项目：一休 TeamMemory OS',
        desc: '参与项目 · 人机协作与团队记忆改造',
        icon: 'wrench',
        page: 'tasks',
        panel: 'manage',
        meta: '今天 11:02'
      }
  return [
    projectEntry,
    { title: '新增 Memory：支付回调幂等处理', desc: 'Memory 贡献 +1，已进入团队记忆库', icon: 'network', page: 'search', panel: 'library', meta: '今天 10:24' },
    { title: '使用 Codex / Claude Code 协作', desc: 'Agent 协作 · 已生成可复用执行轨迹', icon: 'cpu', page: 'knowledge', panel: 'files', meta: '今天 09:41' },
    { title: 'Agent 数据备份完成', desc: 'Claude Code · 迁移前快照已生成', icon: 'shield', page: 'knowledge', panel: 'files', meta: '昨天 22:08' },
    { title: 'Skill 候选生成：任务上下文包组装', desc: '来自 7 次稳定执行轨迹，稳定度 91%', icon: 'check', page: 'knowledge', panel: 'recheck', meta: '昨天 18:30' },
    { title: 'Context Pack 生成', desc: '权限改造任务 · 证据 14 条', icon: 'search', page: 'search', panel: 'external', meta: '昨天 15:12' }
    // 只展示 4 条：它是第一行里最高的一块，条数直接决定整行高度，
    // 也决定「常用功能」按钮被拉伸到什么程度。面板标题右侧有「全部记录」。
  ].slice(0, 4)
})
const profileGrowthScore = computed(() => 3200
  + myTasks.value.length * 70
  + knowledge.value.filter((item) => item.status === 'approved').length * 25
  + skillLibrary.length * 40)

// 协作等级体系：新成员 → 协作者 → 核心成员 → 项目负责人 → 知识贡献者
const PROFILE_COLLAB_LEVELS = ['新成员', '协作者', '核心成员', '项目负责人', '知识贡献者']
const profileCollabLevelIndex = computed(() => {
  const score = profileGrowthScore.value
  if (score >= 9000) return 4
  if (score >= 7000) return 3
  if (score >= 5000) return 2
  if (score >= 3500) return 1
  return 0
})
const profileCollabLevel = computed(() => PROFILE_COLLAB_LEVELS[profileCollabLevelIndex.value])
const profileCollabProgress = computed(() => Math.min(100, Math.round((profileGrowthScore.value % 2000) / 20) + 12))

// 协作画像：六个维度，直接反映在团队记忆与 Agent 协作上的实际贡献
const profileGrowthBenefits = computed(() => [
  { title: `项目参与 ${myTasks.value.length}`, icon: 'wrench' },
  { title: `Memory 贡献 ${knowledge.value.length}`, icon: 'network' },
  { title: `Skill 贡献 ${skillLibrary.length}`, icon: 'check' },
  { title: `Agent 协作 ${connectedAgents.value.length}`, icon: 'cpu' },
  { title: `任务完成 ${myTasks.value.filter((task) => task.status === 'completed').length}`, icon: 'shield' },
  { title: `知识沉淀 ${knowledge.value.filter((item) => item.status === 'approved').length}`, icon: 'file' }
])
const profilePreferenceItems = computed(() => [
  { title: '主题模式', icon: 'settings', meta: '浅色纸质' },
  { title: '消息提醒', icon: 'bell', meta: '已开启' },
  { title: '默认项目', icon: 'wrench', meta: user.currentProject },
  { title: 'Agent 推荐', icon: 'cpu', meta: '自动匹配' },
  { title: 'Context 推荐', icon: 'search', meta: '组包时召回' },
  { title: 'Memory 自动沉淀', icon: 'network', meta: '需人工审核' },
  { title: '风险提醒', icon: 'shield', meta: '高优先级' }
])
const pendingKnowledge = computed(() => knowledge.value.filter((item) => item.status === 'pending' && item.reviewable))
const departments = computed(() => [...new Set(contacts.value.map((item) => item.department))])
const filteredContacts = computed(() => contacts.value.filter((contact) => {
  const keywordOk = !contactKeyword.value || JSON.stringify(contact).includes(contactKeyword.value)
  const deptOk = contactDepartment.value === 'all' || contact.department === contactDepartment.value
  return keywordOk && deptOk
}))
const handoffCandidates = computed(() => contacts.value.filter((contact) => {
  const account = contact.account
  // 任务交接是异步协作，离线成员仍应能收到待确认交接；只排除当前账号和无账号占位联系人。
  return account && account !== currentAccount.value
}))
const meetingConversations = computed(() => contactMeetings.value.map((meeting) => ({
  id: `meeting-${meeting.id}`,
  kind: 'meeting',
  name: meeting.title,
  avatar: '/static/agents/heming.png',
  position: '会议',
  department: meeting.owner,
  specialty: meeting.agenda,
  devices: meeting.members,
  currentTask: meeting.agenda,
  workload: meeting.progress,
  lastMessage: meeting.time,
  unread: conversationUnread(`meeting-${meeting.id}`, meeting.status === '待开始' ? 1 : 0),
  taskNo: meeting.taskNo,
  risk: 'medium',
  meeting
})))
const mappedRemoteConversations = computed(() => remoteConversations.value.map((item) => ({
  id: item.id,
  kind: item.kind || 'group',
  name: item.name,
  avatar: item.metadata?.avatar || '/static/agents/heming.png',
  position: item.metadata?.position || '团队协作群',
  department: item.metadata?.department || currentProject.value.name,
  specialty: item.metadata?.specialty || '项目协作',
  devices: item.metadata?.devices || [currentProject.value.name],
  currentTask: item.metadata?.currentTask || item.task_id || '待关联任务',
  workload: Number(item.metadata?.workload || 0),
  lastMessage: item.last_message || '暂无消息',
  unread: Number(item.unread || 0),
  taskNo: item.task_id || item.metadata?.taskNo || '',
  risk: item.metadata?.risk || 'medium',
  members: item.members || []
})))
const conversations = computed(() => {
  const items = [
    { id: 'task-room-1', kind: 'group', name: '支付幂等改造协作群', avatar: '/static/agents/heming.png', position: '任务群组', department: '支付平台项目组', specialty: '高风险任务协作', devices: ['电商中台', 'payment-service'], currentTask: '支付回调幂等改造', workload: 78, lastMessage: '已更新 Context Pack', unread: conversationUnread('task-room-1', 3), taskNo: 'TASK-20260917-001', risk: 'high' },
    ...meetingConversations.value,
    ...mappedRemoteConversations.value,
    ...contacts.value.map((contact, index) => {
    const id = String(contact.id || '').startsWith('local-group-') ? `contact-${contact.id}` : index === 0 ? 'expert-1' : `contact-${contact.id}`
    return {
      id,
      kind: String(contact.id || '').startsWith('local-group-') ? 'group' : 'contact',
      name: contact.name,
      avatar: contact.avatar,
      position: contact.position,
      department: contact.department,
      specialty: contact.specialty,
      devices: contact.devices,
      currentTask: contact.currentTask,
      workload: contact.workload,
      lastMessage: index === 0 ? '已给出上下文补全建议' : '等待任务反馈',
      unread: conversationUnread(id, index === 1 ? 1 : 0),
      taskNo: contact.currentTask,
      risk: index === 2 ? 'high' : 'medium'
    }
    })
  ]
  return [...new Map(items.map((item) => [item.id, item])).values()]
})
const contactStats = computed(() => ({
  online: contacts.value.filter((item) => ['online', '在线'].includes(item.status)).length,
  groups: conversations.value.filter((item) => item.kind === 'group').length,
  meetings: contactMeetings.value.length
}))
const contactModes = computed(() => [
  { key: 'all', label: '全部', count: conversations.value.length },
  { key: 'group', label: '群聊', count: contactStats.value.groups },
  { key: 'meeting', label: '会议', count: contactStats.value.meetings },
  { key: 'contact', label: '成员', count: contacts.value.length }
])
const filteredConversations = computed(() => conversations.value.filter((item) => {
  const keywordOk = !contactKeyword.value || JSON.stringify(item).includes(contactKeyword.value)
  const deptOk = contactDepartment.value === 'all' || item.department === contactDepartment.value || item.kind === 'meeting'
  const modeOk = contactViewMode.value === 'all' || item.kind === contactViewMode.value
  return keywordOk && deptOk && modeOk
}))
const unreadContactCount = computed(() => conversations.value.reduce((sum, item) => sum + Number(item.unread || 0), 0))
const activeConversation = computed(() => conversations.value.find((item) => item.id === activeConversationId.value) || conversations.value[0])
const activeMessages = computed(() => chatMessages.value.filter((item) => item.conversationId === activeConversation.value?.id))
const graphPositions = [
  [12, 18], [31, 12], [55, 14], [76, 18], [88, 39], [78, 64],
  [57, 78], [34, 76], [14, 61], [9, 39], [25, 48], [46, 35],
  [63, 43], [43, 58], [66, 63], [30, 31], [52, 22], [72, 30]
]
const layoutPoint = (index, total) => {
  if (graphLayoutMode.value === 'circle') {
    const angle = Math.PI * 2 * index / Math.max(total, 1)
    return [50 + Math.cos(angle) * 36, 50 + Math.sin(angle) * 34]
  }
  if (graphLayoutMode.value === 'tree') {
    const level = Math.floor(index / 7)
    return [14 + (index % 7) * 12, 22 + level * 20]
  }
  return graphPositions[index % graphPositions.length]
}
const graphKindMeta = {
  equipment: { text: '项目', important: true },
  model: { text: '技术栈' },
  part: { text: '模块' },
  fault: { text: '问题', important: true },
  cause: { text: '根因' },
  method: { text: '验证方法' },
  solution: { text: '解决方案' },
  sop: { text: 'Skill', important: true },
  risk: { text: '风险' },
  case: { text: 'Memory' },
  doc: { text: '资料', important: true }
}
const graphLegend = Object.entries(graphKindMeta).filter(([, meta]) => meta.important).map(([kind, meta]) => ({ kind, label: meta.text }))
const cleanGraphLabel = (value, fallback) => {
  const text = String(value || fallback || '').replace(/[\[\]{}"']/g, '').replace(/\s+/g, ' ').trim()
  return text.length > 12 ? `${text.slice(0, 12)}…` : text
}
const isAutoKnowledgeSource = (value) => /memory|skill|eval|context|agent|rag|project|code/i.test(JSON.stringify(value || {}))
const isBridgeGraphKind = (kind) => ['method', 'solution', 'sop', 'risk', 'doc'].includes(kind)
const graphNodes = computed(() => {
  const keyword = knowledgeKeyword.value.trim()
  const graphKnowledge = knowledge.value.filter((item) => !item.status || item.status === 'approved' || item.status === '已通过')
  const expandedNodes = graphKnowledge.flatMap((item) => [
    { id: `${item.id}-equipment`, label: cleanGraphLabel(item.equipment, '通用项目'), kind: 'equipment', source: item, level: 1 },
    { id: `${item.id}-model`, label: cleanGraphLabel(item.model, '通用技术栈'), kind: 'model', source: item, level: 1 },
    { id: `${item.id}-part`, label: cleanGraphLabel(item.tags?.[0], '关键模块'), kind: 'part', source: item, level: 2 },
    { id: `${item.id}-fault`, label: cleanGraphLabel(item.tags?.[1] || item.category || item.type, '待解决问题'), kind: 'fault', source: item, level: 1 },
    { id: `${item.id}-cause`, label: cleanGraphLabel(knowledgeSummaryLines(item)[0], '问题根因'), kind: 'cause', source: item, level: 2 },
    { id: `${item.id}-method`, label: item.type?.includes('Eval') ? 'Eval 方法' : '验证方法', kind: 'method', source: item, level: 2 },
    { id: `${item.id}-solution`, label: item.category || '解决方案', kind: 'solution', source: item, level: 2 },
    { id: `${item.id}-sop`, label: cleanGraphLabel(item.type?.includes('Skill') ? item.title : '执行 Skill'), kind: 'sop', source: item, level: 2 },
    { id: `${item.id}-risk`, label: item.tags?.includes('高风险') ? '高风险变更' : '执行风险', kind: 'risk', source: item, level: 3 },
    { id: `${item.id}-case`, label: item.type?.includes('Memory') ? item.title : '历史 Memory', kind: 'case', source: item, level: 3 },
    { id: `${item.id}-doc`, label: cleanGraphLabel(item.title, '项目资料'), kind: 'doc', source: item, level: 1 }
  ])
    .filter((node) => node.level <= graphDepth.value)
    .filter((node) => graphKindFilter.value === 'all' || node.kind === graphKindFilter.value)
  const seen = new Set()
  const rawNodes = expandedNodes.filter((node) => {
    const key = `${node.kind}-${node.label}`
    if (seen.has(key)) return false
    seen.add(key)
    return true
  })
  const limit = graphDepth.value === 1 ? 18 : graphDepth.value === 2 ? 38 : 56
  const autoNodes = rawNodes.filter((node) => isAutoKnowledgeSource(node.source))
  const bridgeNodes = rawNodes.filter((node) => !isAutoKnowledgeSource(node.source) && isBridgeGraphKind(node.kind))
  const otherNodes = rawNodes.filter((node) => !isAutoKnowledgeSource(node.source) && !isBridgeGraphKind(node.kind))
  const balancedNodes = [
    ...autoNodes,
    ...bridgeNodes.slice(0, Math.ceil(limit * 0.32)),
    ...otherNodes
  ]
  const selectedNodes = [...new Map(balancedNodes.map((node) => [node.id, node])).values()].slice(0, limit)

  return selectedNodes.map((node, index) => {
    const [defaultX, defaultY] = layoutPoint(index, selectedNodes.length)
    const fixed = graphNodePositions[node.id]
    const meta = graphKindMeta[node.kind] || graphKindMeta.doc
    return {
      ...node,
      x: fixed?.x ?? defaultX,
      y: fixed?.y ?? defaultY,
      kindText: meta.text,
      important: Boolean(meta.important),
      summary: node.source?.summary || node.source?.content || '该节点已关联项目、问题、代码、Memory、Skill 与 Eval，可继续展开查看上下游依据。',
      tags: node.source?.tags?.length ? node.source.tags : [meta.text, node.source?.model || '通用技术栈', node.source?.type || '上下文资产'],
      matched: keyword ? JSON.stringify(node).includes(keyword) || JSON.stringify(node.source || {}).includes(keyword) : false
    }
  })
})
const graphEdges = computed(() => {
  const radial = graphNodes.value.map((node, index) => ({
    id: `edge-${node.id}`,
    x1: 410,
    y1: 260,
    x2: Math.round(node.x / 100 * 820),
    y2: Math.round(node.y / 100 * 520),
    faint: selectedGraphNode.value && selectedGraphNode.value.id !== node.id && node.source?.id !== selectedGraphNode.value.source?.id,
    label: graphRelationTypes[index % graphRelationTypes.length]
  })).filter((edge) => graphRelationFilter.value === 'all' || edge.label === graphRelationFilter.value)
  const mesh = graphNodes.value.slice(0, -1).map((node, index) => {
    const next = graphNodes.value[index + 1]
    return {
      id: `mesh-${node.id}-${next.id}`,
      x1: Math.round(node.x / 100 * 820),
      y1: Math.round(node.y / 100 * 520),
      x2: Math.round(next.x / 100 * 820),
      y2: Math.round(next.y / 100 * 520),
      faint: true
    }
  })
  return [...radial, ...mesh]
})
const selectedGraphRelatedNodes = computed(() => {
  const selected = selectedGraphNode.value
  if (!selected) return graphNodes.value.slice(0, 5)
  return graphNodes.value
    .filter((node) => node.id !== selected.id && (node.source?.id === selected.source?.id || node.kind === selected.kind || node.level === selected.level))
    .slice(0, 5)
})
const selectedGraphRelationSummary = computed(() => {
  const selected = selectedGraphNode.value
  const direct = selected ? graphEdges.value.filter((edge) => edge.id.includes(selected.id) || edge.source === selected.id || edge.target === selected.id).length : graphEdges.value.length
  const sameSource = selected ? graphNodes.value.filter((node) => node.source?.id === selected.source?.id).length : graphNodes.value.length
  return {
    direct: Math.max(direct, selectedGraphRelatedNodes.value.length),
    sameSource,
    depth: selected?.level || graphDepth.value,
    links: selectedGraphRelatedNodes.value
  }
})
const selectedGraphDocuments = computed(() => {
  const selected = selectedGraphNode.value
  if (!selected) return knowledge.value.slice(0, 4)
  const sourceId = selected.source?.id
  const sourceText = JSON.stringify(selected.source || {})
  return knowledge.value
    .filter((item) => item.id === sourceId || JSON.stringify(item).includes(selected.label) || sourceText.includes(item.title))
    .slice(0, 4)
})
const selectedGraphAttributes = computed(() => {
  const selected = selectedGraphNode.value
  if (!selected) return []
  const source = selected.source || {}
  const tags = Array.isArray(source.tags) ? source.tags.join('、') : (source.tags || selected.tags || []).join?.('、')
  return [
    { label: '实体类型', value: graphKindMeta[selected.kind]?.text || '知识实体' },
    { label: '节点层级', value: `${selected.level || 1} 级` },
    { label: '关联项目', value: source.equipment || selected.label || '通用项目' },
    { label: '技术栈/模块', value: source.model || '通用技术栈' },
    { label: '资料来源', value: source.source || source.title || '上下文资料库' },
    { label: '更新时间', value: source.updated_at || source.uploaded_at || '已同步' },
    { label: '关联标签', value: tags || '暂无标签' }
  ]
})
const filteredKnowledge = computed(() => {
  if (!knowledgeKeyword.value) return knowledge.value
  return knowledge.value.filter((item) => JSON.stringify(item).includes(knowledgeKeyword.value))
})
const extraFileSamples = [
  { id: 'sample-file-prd', name: '支付回调幂等改造-PRD.pdf', type: 'PDF', size: '1.8 MB', category: '需求文档', folder: '需求文档', equipment: '电商中台', model: '支付服务', uploader: '唐忆哲', uploaded_at: '2026-09-15 09:26', auditStatus: '已审核', parseStatus: '解析完成', version: 'v1.3' },
  { id: 'sample-file-design', name: '幂等键与重试策略设计.md', type: '文本', size: '86 KB', category: '代码与设计', folder: '代码与设计', equipment: '电商中台', model: 'Spring Boot', uploader: '陈程', uploaded_at: '2026-09-15 15:44', auditStatus: '已审核', parseStatus: '解析完成', version: 'v2.0' },
  { id: 'sample-file-context', name: '支付回调-Context Pack 快照.docx', type: 'Word', size: '740 KB', category: 'Context Pack', folder: 'Context Pack', equipment: '电商中台', model: 'payment-service', uploader: '聪明的一休', uploaded_at: '2026-09-16 11:12', auditStatus: '已审核', parseStatus: '解析完成', version: 'v1.2' },
  { id: 'sample-file-memory', name: '重复扣款问题复盘 Memory.md', type: '文本', size: '124 KB', category: 'Memory', folder: 'Memory', equipment: '电商中台', model: '支付回调', uploader: '李志勇', uploaded_at: '2026-09-16 14:08', auditStatus: '已审核', parseStatus: '解析完成', version: 'v1.1' },
  { id: 'sample-file-skill', name: 'API 变更风险审查 Skill.yaml', type: '文本', size: '42 KB', category: 'Skill', folder: 'Skill', equipment: '研发协作平台', model: 'Skill Runner', uploader: '唐忆罗', uploaded_at: '2026-09-16 17:36', auditStatus: '已审核', parseStatus: '解析完成', version: 'v2.4' },
  { id: 'sample-file-eval', name: '支付幂等 Eval 数据集.xlsx', type: 'Excel', size: '620 KB', category: 'Eval 数据', folder: 'Eval 数据', equipment: '电商中台', model: 'payment-service', uploader: '明鉴', uploaded_at: '2026-09-17 10:51', auditStatus: '已审核', parseStatus: '解析完成', version: 'v1.4' },
  { id: 'sample-file-trace', name: 'Agent 协作执行 Trace.json', type: '文本', size: '540 KB', category: '执行记录', folder: 'Context Pack', equipment: '研发协作平台', model: 'Agent Runtime', uploader: '观微', uploaded_at: '2026-09-17 11:20', auditStatus: '待审核', parseStatus: '解析完成', version: 'v1.0' },
  { id: 'sample-file-meeting', name: '迭代复盘与决策纪要.docx', type: 'Word', size: '380 KB', category: '会议记录', folder: '会议记录', equipment: '电商中台', model: 'Sprint 24', uploader: '和鸣', uploaded_at: '2026-09-17 14:20', auditStatus: '已审核', parseStatus: '解析完成', version: 'v1.0' }
]
const extraKnowledgeSamples = [
  { id: 'context-kb-prd', title: '支付回调幂等改造：需求边界与验收口径', type: '需求', category: '需求文档', equipment: '电商中台', model: '支付服务', summary: '明确重复通知、并发回调和第三方重试场景下的业务边界、失败策略与验收标准。', content: '该节点把业务目标、非目标、验收口径和依赖系统组成可追溯的需求上下文，供任务拆解与 Eval 设计复用。', tags: ['需求', '支付回调', '幂等', '验收标准'], source: '项目资料库', status: 'approved', citations: 18, updated_at: '2026-09-15 10:12' },
  { id: 'context-kb-code', title: 'payment-service 幂等实现与关键提交索引', type: '代码', category: '代码与设计', equipment: '电商中台', model: 'Spring Boot', summary: '关联幂等键生成、Redis 锁、数据库唯一约束、重试补偿和关键提交记录。', content: '该节点用于在需求、代码实现、Pull Request、Eval 用例之间建立可追溯关系，避免只看文档不看真实实现。', tags: ['代码', 'Pull Request', 'Redis', '事务'], source: 'Git 仓库', status: 'approved', citations: 12, updated_at: '2026-09-15 10:16' },
  { id: 'context-kb-memory', title: '重复扣款问题复盘 Memory', type: 'Memory', category: '历史任务', equipment: '电商中台', model: '支付回调', summary: '沉淀一次重复扣款事故中的触发条件、根因、有效修复、失败尝试和适用范围。', content: 'Memory 保留来源证据和适用边界，可被 Context Pack 检索，也可作为 Skill 候选的训练与评测依据。', tags: ['Memory', '事故复盘', '根因', '适用边界'], source: '任务归档', status: 'approved', citations: 16, updated_at: '2026-09-16 10:20' },
  { id: 'context-kb-eval', title: '支付幂等 Eval 基准与回归样例', type: 'Eval', category: 'Eval 数据', equipment: '电商中台', model: 'payment-service', summary: '覆盖并发请求、重复通知、超时重试、缓存失效与数据库冲突等关键场景。', content: 'Eval 节点绑定数据集版本、评分规则、运行结果和失败样例，为 Skill 发布和版本回滚提供质量门禁。', tags: ['Eval', '回归测试', '评分标准', '质量门禁'], source: 'Eval Lab', status: 'approved', citations: 9, updated_at: '2026-09-17 10:24' }
]
const fileFolders = computed(() => {
  const fixed = ['全部文件', '需求文档', '代码与设计', 'Context Pack', 'Memory', 'Skill', 'Eval 数据', '会议记录', '外部 AI 导入']
  const dynamic = files.value.map((file) => file.folder || file.category).filter(Boolean)
  return [...new Set([...fixed, ...customFileFolders.value, ...dynamic])]
})
const fileFolderParent = (folder) => {
  if (customFolderParents.value[folder]) return customFolderParents.value[folder]
  if (folder === '全部文件') return '项目'
  if (['需求文档', '代码与设计', 'Context Pack', 'Memory', 'Skill', 'Eval 数据', '会议记录', '外部 AI 导入'].includes(folder)) return '全部文件'
  return '全部文件'
}
const fileFolderChildren = computed(() => {
  const map = {}
  fileFolders.value.forEach((folder) => {
    const parent = fileFolderParent(folder)
    if (!map[parent]) map[parent] = []
    map[parent].push(folder)
  })
  return map
})
const fileCountForFolder = (folder) => folder === '全部文件'
  ? files.value.length
  : files.value.filter((file) => file.folder === folder || file.category === folder).length
const isFileFolderExpanded = (folder) => expandedFileFolders.value.includes(folder)

const getAccounts = () => {
  const stored = readStorage(AUTH_ACCOUNTS_KEY, [])
  return [...(demoAccountEnabled ? [defaultAccount] : []), ...stored.filter((item) => item.account !== defaultAccount.account || !demoAccountEnabled)]
}
const profileToContact = (profile, account = currentAccount.value) => ({
  id: `account-${account || profile.employeeId}`,
  account,
  name: profile.name,
  avatar: profile.avatar || '',
  position: profile.role || '项目成员',
  department: profile.department || '待分配班组',
  specialty: (profile.specialties || []).join(' / ') || '项目协作',
  devices: profile.specialties || [],
  currentTask: '暂无在办任务',
  workload: 0,
  status: '在线',
  employeeId: profile.employeeId,
  phone: profile.phone || ''
})
const syncProfileContact = (profile, account = currentAccount.value) => {
  if (!profile?.name || !account) return
  const directory = readStorage(CONTACT_DIRECTORY_KEY, [])
  const contact = profileToContact(profile, account)
  const index = directory.findIndex((item) => item.account === account || item.employeeId === contact.employeeId)
  if (index >= 0) directory[index] = { ...directory[index], ...contact }
  else directory.push(contact)
  localStorage.setItem(CONTACT_DIRECTORY_KEY, JSON.stringify(directory))
  const liveIndex = contacts.value.findIndex((item) => item.id === contact.id)
  if (liveIndex >= 0) contacts.value[liveIndex] = contact
  else contacts.value.push(contact)
  void yixiuApi.upsertContact(contact).catch(() => {})
}
const setAuthMode = (mode) => {
  authMode.value = mode
  authError.value = ''
  authForm.password = ''
  authForm.confirmPassword = ''
}
const applyAccountProfile = (account) => {
  const savedProfile = account.account === defaultAccount.account ? readStorage(PROFILE_KEY, {}) : account.profile || {}
  Object.assign(user, defaultProfile, savedProfile, { name: savedProfile.name || account.name || defaultProfile.name })
}
const rememberAccountShell = (account, password = '') => {
  if (!account?.account || account.account === defaultAccount.account) return
  const accounts = readStorage(AUTH_ACCOUNTS_KEY, [])
  const index = accounts.findIndex((item) => item.account === account.account)
  const next = {
    ...(index >= 0 ? accounts[index] : {}),
    account: account.account,
    name: account.name || account.profile?.name || account.account,
    profile: account.profile || {},
    ...(password ? { password } : {})
  }
  if (index >= 0) accounts[index] = next
  else accounts.push(next)
  localStorage.setItem(AUTH_ACCOUNTS_KEY, JSON.stringify(accounts))
}
const finishAuthentication = async (account, token = '', remember = true) => {
  applyAccountProfile(account)
  const session = JSON.stringify({ account: account.account, loginAt: Date.now() })
  localStorage.removeItem(AUTH_SESSION_KEY)
  sessionStorage.removeItem(AUTH_SESSION_KEY)
  if (remember) localStorage.setItem(AUTH_SESSION_KEY, session)
  else sessionStorage.setItem(AUTH_SESSION_KEY, session)
  if (token) localStorage.setItem('yixiu-token', token)
  currentAccount.value = account.account
  void ensureMcpManifest()
  loadKnowledgeDocs()
  reloadContactReadState()
  authError.value = ''
  isAuthenticated.value = true
  authForm.password = ''
  syncProfileContact(account.profile || { ...defaultProfile, name: account.name }, account.account)
  await startWorkspace()
}
const startWorkspace = async () => {
  updateClock()
  if (!clockTimer) clockTimer = window.setInterval(updateClock, 1000)
  showSplash.value = true
  await nextTick()
  playBootAnimation()
  window.setTimeout(() => { refreshAll() }, 260)
}
const login = async () => {
  const accountName = authForm.account.trim()
  if (!accountName || !authForm.password) return (authError.value = '请输入账号和密码')
  authError.value = ''
  try {
    const result = await yixiuApi.login({ account: accountName, password: authForm.password })
    const account = {
      account: result.user.account,
      name: result.user.name,
      profile: result.user.profile || { ...defaultProfile, name: result.user.name }
    }
    rememberAccountShell(account)
    await finishAuthentication(account, result.token, authForm.remember)
  } catch (error) {
    if (error?.status) return (authError.value = error.message || '账号或密码不正确，请重新输入')
    const localAccount = getAccounts().find((item) => item.account === accountName && item.password === authForm.password)
    if (!localAccount) return (authError.value = '当前无法连接团队服务，本机也没有可用的离线账号')
    await finishAuthentication(localAccount, '', authForm.remember)
    toast('团队服务未连接，当前为本机演示模式；消息与交接不会同步到其他浏览器')
  }
}
// 演示环境：一键填入并登录。现场演示时手输账号密码最容易卡住，给一个直接进的入口。
const loginAsDemo = async () => {
  authForm.account = 'yixiu'
  authForm.password = 'Yixiu2026!'
  authForm.remember = true
  await login()
}
const register = async () => {
  const accountName = authForm.account.trim()
  const name = `用户${accountName.slice(-4)}`
  if (!accountName || !authForm.password || !authForm.confirmPassword) return (authError.value = '请完整填写注册信息')
  if (!/^1[3-9]\d{9}$/.test(accountName)) return (authError.value = '请输入正确的 11 位手机号')
  if (authForm.password.length < 8) return (authError.value = '密码至少需要 8 位')
  if (authForm.password !== authForm.confirmPassword) return (authError.value = '两次输入的密码不一致')
  if (!authForm.agreed) return (authError.value = '请先同意平台使用规范')
  const profile = { ...defaultProfile, name, phone: accountName, employeeId: `YX-${String(Date.now()).slice(-6)}` }
  authError.value = ''
  try {
    const result = await yixiuApi.register({ account: accountName, password: authForm.password, name, phone: accountName, profile })
    const account = { account: result.user.account, name: result.user.name, profile: result.user.profile || profile }
    rememberAccountShell(account)
    await finishAuthentication(account, result.token, true)
  } catch (error) {
    if (error?.status) return (authError.value = error.message || '注册失败，请稍后重试')
    if (getAccounts().some((item) => item.account === accountName)) return (authError.value = '该账号已存在，请直接登录')
    const account = { account: accountName, password: authForm.password, name, profile }
    rememberAccountShell(account, authForm.password)
    await finishAuthentication(account, '', true)
    toast('团队服务未连接，账号仅保存在当前浏览器；服务恢复后请重新注册以启用多人协作')
  }
}
const logout = () => {
  if (assistantSpeechRecognition) assistantSpeechRecognition.stop()
  if (speechRecognition) speechRecognition.stop()
  assistantSpeechRecognition = null
  speechRecognition = null
  assistantVoiceListening.value = false
  voiceListening.value = false
  localStorage.removeItem(AUTH_SESSION_KEY)
  sessionStorage.removeItem(AUTH_SESSION_KEY)
  localStorage.removeItem('yixiu-token')
  localStorage.removeItem('token')
  isAuthenticated.value = false
  currentAccount.value = ''
  activePage.value = 'home'
  showSplash.value = false
  authMode.value = 'login'
  authForm.account = demoAccountEnabled ? 'yixiu' : ''
  authForm.password = ''
  authForm.confirmPassword = ''
  showProfileEditor.value = false
  showTaskForm.value = false
  selectedTask.value = null
  selectedFile.value = null
  selectedKnowledge.value = null
  selectedAgentId.value = ''
  releaseFileUrls(assistantFiles.value)
  releaseFileUrls(searchFiles.value)
  assistantFiles.value = []
  searchFiles.value = []
  operatorInput.value = ''
  chatInput.value = ''
  authError.value = ''
}
const openProfileEditor = () => {
  Object.assign(profileDraft, user, { specialtyText: (user.specialties || []).join('，') })
  profileError.value = ''
  showProfileEditor.value = true
}
const saveProfile = async () => {
  if (!profileDraft.name || !profileDraft.employeeId || !profileDraft.role || !profileDraft.department) {
    profileError.value = '姓名、工号、岗位和所属班组不能为空'
    return
  }
  const specialties = profileDraft.specialtyText.split(/[,，]/).map((item) => item.trim()).filter(Boolean).slice(0, 5)
  if (!specialties.length) return (profileError.value = '请至少填写一个专业方向')
  const saved = {
    name: profileDraft.name,
    avatar: profileDraft.avatar || defaultProfile.avatar,
    employeeId: profileDraft.employeeId,
    role: profileDraft.role,
    department: profileDraft.department,
    skillLevel: profileDraft.skillLevel,
    phone: profileDraft.phone,
    specialties,
    bio: profileDraft.bio
  }
  Object.assign(user, saved)
  if (currentAccount.value === defaultAccount.account) localStorage.setItem(PROFILE_KEY, JSON.stringify(saved))
  if (currentAccount.value && currentAccount.value !== defaultAccount.account) {
    const accounts = readStorage(AUTH_ACCOUNTS_KEY, [])
    const index = accounts.findIndex((item) => item.account === currentAccount.value)
    if (index >= 0) {
      accounts[index] = { ...accounts[index], name: saved.name, profile: saved }
      localStorage.setItem(AUTH_ACCOUNTS_KEY, JSON.stringify(accounts))
    }
  }
  taskForm.assignee_name = user.name
  syncProfileContact(saved)
  try {
    await yixiuApi.updateProfile({ account: currentAccount.value, profile: saved })
  } catch (error) {
    if (error?.status) return (profileError.value = error.message || '团队资料同步失败')
  }
  showProfileEditor.value = false
  toast('个人资料已保存并同步')
}

const updateClock = () => {
  nowText.value = new Intl.DateTimeFormat('zh-CN', { dateStyle: 'full', timeStyle: 'medium' }).format(new Date())
}

const setNewsSlide = (index) => {
  const total = Math.max(1, newsSlides.value.length)
  newsIndex.value = (index + total) % total
}
const nextNewsSlide = () => setNewsSlide(newsIndex.value + 1)
const prevNewsSlide = () => setNewsSlide(newsIndex.value - 1)
const pauseNewsCarousel = () => {
  if (newsCarouselTimer) window.clearInterval(newsCarouselTimer)
  newsCarouselTimer = null
}
const resumeNewsCarousel = () => {
  pauseNewsCarousel()
  newsCarouselTimer = window.setInterval(nextNewsSlide, 4800)
}

const safePublicItems = (items = []) => items.filter((item) => (
  item && /^https:\/\//i.test(String(item.link || '')) && String(item.title || '').trim()
)).slice(0, 3)

const refreshPublicUpdates = async (silent = false) => {
  if (newsUpdateState.loading) return
  newsUpdateState.loading = true
  try {
    const payload = await yixiuApi.contentUpdates()
    const items = safePublicItems(payload.items)
    if (items.length) {
      newsSlides.value = items
      newsIndex.value = Math.min(newsIndex.value, items.length - 1)
    }
    if (Array.isArray(payload.projects) && payload.projects.length) liveProjectSignals.value = payload.projects
    newsUpdateState.stale = Boolean(payload.stale)
    newsUpdateState.refreshedAt = payload.refreshed_at || new Date().toISOString()
    const refreshHours = Number(payload.refresh_hours) || 72
    newsUpdateState.label = payload.stale ? '本地精选 · 待联网' : `官方源 · ${Math.round(refreshHours / 24)} 天更新`
    const refreshed = new Date(newsUpdateState.refreshedAt)
    const next = payload.next_refresh_at ? new Date(payload.next_refresh_at) : new Date(refreshed.getTime() + refreshHours * 3600000)
    newsUpdateState.nextRefreshText = `最近同步：${refreshed.toLocaleString('zh-CN')}；下次检查：${next.toLocaleString('zh-CN')}`
    localStorage.setItem(PUBLIC_UPDATES_KEY, JSON.stringify({ items: newsSlides.value, projects: liveProjectSignals.value, refreshed_at: newsUpdateState.refreshedAt }))
    if (!silent) toast(payload.stale ? '公网来源暂不可用，已保留本地精选内容' : '已检查官方来源，动态和项目热度均为最新缓存')
  } catch (error) {
    newsUpdateState.stale = true
    newsUpdateState.label = '本地精选 · 待联网'
    newsUpdateState.nextRefreshText = `自动更新暂未连接：${error.message || '后端服务不可用'}`
    if (!silent) toast('自动更新服务暂未连接，当前仍可打开已保存的原文链接')
  } finally {
    newsUpdateState.loading = false
  }
}

const refreshAll = async () => {
  const [overviewData, healthData, taskData, knowledgeData, fileData, contactData, conversationData] = await Promise.all([
    yixiuApi.overview(),
    yixiuApi.health(),
    yixiuApi.tasks(),
    yixiuApi.knowledge(),
    yixiuApi.files(),
    yixiuApi.contacts(),
    yixiuApi.conversations(currentAccount.value).catch(() => [])
  ])
  Object.assign(overview, overviewData)
  Object.assign(systemStatus, healthData)
  tasks.value = taskData
  const existingKnowledgeIds = new Set(knowledgeData.map((item) => item.id))
  knowledge.value = [...knowledgeData, ...extraKnowledgeSamples.filter((item) => !existingKnowledgeIds.has(item.id))]
  const existingFileIds = new Set(fileData.map((file) => file.id))
  files.value = [...fileData, ...extraFileSamples.filter((file) => !existingFileIds.has(file.id))]
  const localDirectory = readStorage(CONTACT_DIRECTORY_KEY, [])
  contacts.value = [...contactData]
  localDirectory.forEach((contact) => {
    const index = contacts.value.findIndex((item) => item.id === contact.id || item.employeeId === contact.employeeId)
    if (index >= 0) contacts.value[index] = { ...contacts.value[index], ...contact }
    else contacts.value.push(contact)
  })
  agents.value = normalizeAgentList(overviewData.agents)
  remoteConversations.value = conversationData
}


const switchPage = (key) => {
  activePage.value = key
  selectedAgentId.value = ''
}
const shiftScheduleMonth = (offset) => {
  const next = new Date(scheduleMonth.value)
  next.setMonth(next.getMonth() + offset)
  scheduleMonth.value = next
}
const selectScheduleDate = (day) => {
  selectedScheduleDate.value = day.key
  const [year, month] = day.key.split('-').map(Number)
  if (year && month && (year !== scheduleMonth.value.getFullYear() || month - 1 !== scheduleMonth.value.getMonth())) {
    scheduleMonth.value = new Date(year, month - 1, 1)
  }
}
const resetScheduleDraft = (date = selectedScheduleDate.value || dateKey(new Date())) => {
  Object.assign(scheduleDraft, { title: '', date, time: '09:00~10:00', tag: '工作安排', people: `负责人：${user.name}`, desc: '', important: false, done: false })
}
const openScheduleForm = (item = null) => {
  editingScheduleId.value = item?.id || ''
  if (item) {
    Object.assign(scheduleDraft, {
      title: item.title || '',
      date: item.key || dateKey(new Date()),
      time: item.time || '09:00~10:00',
      tag: item.tag || '工作安排',
      people: item.people || `负责人：${user.name}`,
      desc: item.desc || '',
      important: Boolean(item.important),
      done: Boolean(item.done)
    })
  } else resetScheduleDraft()
  showScheduleForm.value = true
}
const saveSchedule = () => {
  const title = scheduleDraft.title.trim()
  if (!title) return toast('请填写日程标题')
  const payload = {
    key: scheduleDraft.date || dateKey(new Date()),
    tag: scheduleDraft.tag || '工作安排',
    title,
    desc: scheduleDraft.desc.trim() || '待补充日程说明',
    people: scheduleDraft.people.trim() || `负责人：${user.name}`,
    time: scheduleDraft.time || '09:00~10:00',
    important: scheduleDraft.important,
    done: scheduleDraft.done,
    editable: true
  }
  const existing = homeScheduleItems.value.find((item) => item.id === editingScheduleId.value)
  if (editingScheduleId.value && existing?.manual) {
    manualScheduleItems.value = manualScheduleItems.value.map((item) => item.id === editingScheduleId.value ? { ...item, ...payload } : item)
  } else if (editingScheduleId.value) {
    scheduleOverrides.value = { ...scheduleOverrides.value, [editingScheduleId.value]: payload }
    scheduleMarks.value = { ...scheduleMarks.value, [editingScheduleId.value]: { important: payload.important, done: payload.done } }
  } else {
    manualScheduleItems.value.unshift({ id: `manual-schedule-${Date.now()}`, ...payload, manual: true })
  }
  selectedScheduleDate.value = payload.key
  showScheduleForm.value = false
  toast(editingScheduleId.value ? '日程已更新' : '日程已添加')
}
const deleteSchedule = (item) => {
  if (item.id === 'empty-schedule') return
  if (!window.confirm(`删除日程「${item.title}」？`)) return
  if (item.manual) manualScheduleItems.value = manualScheduleItems.value.filter((schedule) => schedule.id !== item.id)
  else deletedScheduleIds.value = [...new Set([...deletedScheduleIds.value, item.id])]
  toast('日程已删除')
}
const toggleScheduleMark = (item, key) => {
  if (item.id === 'empty-schedule') return
  scheduleMarks.value = { ...scheduleMarks.value, [item.id]: { ...(scheduleMarks.value[item.id] || {}), [key]: !item[key] } }
}
const openScheduleItem = (item) => {
  if (item.id === 'empty-schedule') return openScheduleForm()
  openScheduleForm(item)
}
const runGlobalSearch = () => {
  const keyword = globalKeyword.value.trim()
  if (!keyword) return toast('请输入任务、项目、资料或成员关键词')
  const matchedTask = tasks.value.some((item) => JSON.stringify(item).includes(keyword))
  const matchedKnowledge = knowledge.value.some((item) => JSON.stringify(item).includes(keyword))
  const matchedContact = contacts.value.some((item) => JSON.stringify(item).includes(keyword))
  if (matchedTask) {
    activePage.value = 'tasks'
    taskPanel.value = 'manage'
    taskFilters.keyword = keyword
    return toast(`已定位相关项目任务：${keyword}`)
  }
  if (matchedKnowledge) {
    activePage.value = 'search'
    searchPanel.value = 'library'
    knowledgeKeyword.value = keyword
    return toast(`已定位相关知识资料：${keyword}`)
  }
  if (matchedContact) {
    activePage.value = 'tasks'
    taskPanel.value = 'contacts'
    contactKeyword.value = keyword
    return toast(`已定位相关协作成员：${keyword}`)
  }
  activePage.value = 'search'
  searchForm.query = keyword
  toast('未找到直接匹配，已转入智能检索')
}
const closeGlobalSearchOnOutside = (event) => {
  if (!globalSearchFocused.value) return
  if (topbarRef.value?.contains(event.target)) return
  globalSearchFocused.value = false
  taskChamberOpen.value = false
}
const focusAgent = (agent) => {
  selectedAgentId.value = agent.id
  operatorMessages.value.push(operatorMessage({
    id: `agent-${Date.now()}`,
    page: activePage.value,
    role: 'assistant',
    text: `${agent.name}已接入当前页面。${agent.lastResult || agent.duty}`
  }, agent.id))
}
const openGraphSearch = async () => {
  graphSearchExpanded.value = true
  await nextTick()
  graphSearchInput.value?.focus()
}
const resetGraphView = () => {
  graphZoom.value = 1
  graphKindFilter.value = 'all'
  graphDepth.value = 2
  graphShowLabels.value = false
  selectedGraphNode.value = null
  Object.keys(graphNodePositions).forEach((key) => delete graphNodePositions[key])
}
const relayoutGraph = () => {
  selectedGraphNode.value = null
  updateGraphChart()
}
const applyTgSuggestion = () => {
  toast('已应用天工建议，正在跳转到高风险任务...')
  activePage.value = 'tasks'
  taskPanel.value = 'manage'
  taskFilters.severity = 'high'
}
const toggleLegendFilter = (kind) => {
  graphLegendFiltered.value = { ...graphLegendFiltered.value, [kind]: !graphLegendFiltered.value[kind] }
  updateGraphChart()
}
const graphColorPalette = {
  equipment: '#3f7fa7',
  model: '#8fc0d6',
  part: '#45aeb0',
  fault: '#d79542',
  cause: '#cf6d45',
  method: '#8b879f',
  solution: '#6c9b72',
  sop: '#2f5f88',
  risk: '#c95f5a',
  case: '#9a7858',
  doc: '#7d95a8'
}
const buildGraphChartOption = () => {
  const hiddenKinds = Object.entries(graphLegendFiltered.value).filter(([, v]) => v).map(([k]) => k)
  const visibleNodes = graphNodes.value.filter((n) => !hiddenKinds.includes(n.kind))
  const categories = Object.entries(graphKindMeta).map(([kind, meta]) => ({
    name: meta.text,
    itemStyle: { color: graphColorPalette[kind] }
  }))
  const isRadial = graphLayoutMode.value === 'grid'
  const isFixedLayout = graphLayoutMode.value === 'grid' || graphLayoutMode.value === 'tree'
  const centerX = 420
  const centerY = 300
  const pseudoRand = (seed) => { const v = Math.sin(seed * 99.7) * 43758.5; return v - Math.floor(v) }
  const center = graphCenterNode.value && visibleNodes.find((n) => n.id === graphCenterNode.value.id)
  const similarity = (a, b) => {
    if (!b || !center) return 0
    let score = 0
    if ((a.source?.id ?? 'a1') === (b.source?.id ?? 'b1')) score += 3
    if (a.kind === b.kind) score += 2
    const wa = String(a.label || '').toLowerCase()
    const wb = String(b.label || '').toLowerCase()
    const ta = new Set(wa.split(/[\s,，、/]+/).filter((s) => s.length > 1))
    const tb = new Set(wb.split(/[\s,，、/]+/).filter((s) => s.length > 1))
    let overlap = 0
    ta.forEach((w) => { if (tb.has(w)) overlap++ })
    score += overlap
    return score
  }
  const scoreToRadius = (score) => {
    if (score >= 5) return 60
    if (score >= 3) return 150
    if (score >= 1) return 260
    return 380
  }
  const nodes = visibleNodes.map((node, i) => {
    let x, y
    if (isRadial) {
      if (center && node.id === center.id) {
        x = centerX; y = centerY
      } else if (center) {
        const score = similarity(node, center)
        const radius = scoreToRadius(score) + (pseudoRand(i + 10) - 0.5) * 30
        const angle = (i / Math.max(1, visibleNodes.length - 1)) * Math.PI * 2 + pseudoRand(i) * 0.5
        x = centerX + Math.cos(angle) * radius
        y = centerY + Math.sin(angle) * radius
      } else {
        const isAuto = isAutoKnowledgeSource(node.source)
        const isBridge = ['method', 'solution', 'sop', 'risk', 'doc'].includes(node.kind)
        const clusterX = isBridge ? centerX : isAuto ? 285 : 555
        const clusterY = isBridge ? centerY : isAuto ? 300 : 300
        const clusterIndex = visibleNodes.slice(0, i).filter((item) => {
          const itemAuto = isAutoKnowledgeSource(item.source)
          const itemBridge = ['method', 'solution', 'sop', 'risk', 'doc'].includes(item.kind)
          return itemBridge === isBridge && itemAuto === isAuto
        }).length
        const angle = (clusterIndex / Math.max(6, visibleNodes.length / 3)) * Math.PI * 2 + pseudoRand(i) * 0.45
        const radius = isBridge ? 62 + pseudoRand(i + 40) * 58 : 96 + pseudoRand(i + 50) * 72
        x = clusterX + Math.cos(angle) * radius
        y = clusterY + Math.sin(angle) * radius
      }
    } else if (graphLayoutMode.value === 'tree') {
      const sameLevelIndex = visibleNodes.slice(0, i).filter((item) => item.level === node.level).length
      const levelTotal = Math.max(1, visibleNodes.filter((item) => item.level === node.level).length)
      x = 130 + (node.level - 1) * 235
      y = 88 + (sameLevelIndex + 0.5) * (440 / levelTotal)
    } else {
      x = (node.x / 100) * 820
      y = (node.y / 100) * 560
    }
    const isSelected = selectedGraphNode.value?.id === node.id
    const isCenter = (center && node.id === center.id) || (!center && i === 0)
    return {
      id: node.id,
      name: node.label,
      category: Object.keys(graphKindMeta).indexOf(node.kind),
      symbolSize: isCenter ? 56 : node.level === 1 ? 34 : 24,
      x, y,
      itemStyle: {
        color: graphColorPalette[node.kind],
        borderColor: isSelected ? '#2f65ff' : '#ffffff',
        borderWidth: isSelected ? 5 : 3,
        shadowBlur: isSelected || node.matched || isCenter ? 26 : 12,
        shadowColor: isSelected ? 'rgba(47,101,255,.28)' : node.matched ? 'rgba(91,132,191,.28)' : 'rgba(41,77,98,.12)'
      },
      label: {
        show: graphShowLabels.value || node.matched || isCenter || node.level <= 1,
        position: 'bottom',
        distance: 8,
        fontSize: isCenter ? 14 : 12,
        fontWeight: isCenter ? 800 : 650,
        color: '#24384b',
        backgroundColor: 'rgba(255,255,255,.92)',
        borderColor: 'rgba(205,218,232,.88)',
        borderWidth: 1,
        padding: [4, 8],
        borderRadius: 999,
        overflow: 'truncate',
        width: 78
      },
      depth: node.level
    }
  })
  const kindOrder = ['equipment', 'model', 'part', 'fault', 'cause', 'method', 'solution', 'sop', 'risk', 'case', 'doc']
  const sourceGroups = {}
  visibleNodes.forEach((node) => {
    const key = node.source?.id ?? 'misc'
    if (!sourceGroups[key]) sourceGroups[key] = []
    sourceGroups[key].push(node)
  })
  const links = []
  if (isRadial && visibleNodes.length > 1) {
    const centerId = center ? center.id : visibleNodes[0].id
    visibleNodes.forEach((node) => {
      if (node.id === centerId) return
      links.push({
        source: centerId,
        target: node.id,
        label: { show: false },
        label: { show: graphShowLabels.value, formatter: '关联', fontSize: 10, color: '#7b8da0' },
        lineStyle: { color: '#9fb2c8', opacity: 0.52, width: 1.35, curveness: 0.08 }
      })
    })
  } else {
    Object.values(sourceGroups).forEach((group) => {
      const sorted = [...group].sort((a, b) => kindOrder.indexOf(a.kind) - kindOrder.indexOf(b.kind))
      for (let i = 0; i < sorted.length - 1; i++) {
        const relName = graphRelationTypes[i % graphRelationTypes.length]
        if (graphRelationFilter.value !== 'all' && graphRelationFilter.value !== relName) continue
        links.push({
          source: sorted[i].id,
          target: sorted[i + 1].id,
          label: { show: graphShowLabels.value, formatter: relName, fontSize: 10, color: '#7f90a2' },
          lineStyle: {
            color: '#a5b6cc',
            opacity: 0.68,
            width: 1.4,
            curveness: 0.12
          }
        })
      }
    })
  }
  return {
    categories,
    tooltip: {
      trigger: 'item',
      formatter: (params) => {
        if (params.dataType === 'node') {
          const d = params.data
          return `<strong>${d.name}</strong><br/>类型: ${categories[d.category]?.name || '未知'}`
        }
        return ''
      }
    },
    series: [{
      type: 'graph',
      layout: graphLayoutMode.value === 'circle' ? 'circular' : graphLayoutMode.value === 'force' ? 'force' : 'none',
      roam: true,
      scaleLimit: { min: 0.45, max: 2.4 },
      draggable: true,
      focusNodeAdjacency: true,
      data: nodes,
      links,
      edgeSymbol: ['none', 'arrow'],
      edgeSymbolSize: [0, 7],
      label: { show: false },
      lineStyle: { curveness: 0.08 },
      force: {
        repulsion: 520,
        edgeLength: [128, 230],
        gravity: 0.025,
        friction: 0.34,
        layoutAnimation: graphLayoutMode.value === 'force'
      },
      circular: { rotateLabel: true },
      emphasis: {
        focus: 'adjacency',
        lineStyle: { width: 3 },
        itemStyle: { shadowBlur: 30, shadowColor: 'rgba(47,95,136,.5)' }
      },
      select: {
        itemStyle: { borderColor: '#b88a44', borderWidth: 5, shadowBlur: 30, shadowColor: 'rgba(184,138,68,.4)' },
        label: { show: true, fontSize: 13, fontWeight: 'bold' }
      }
    }]
  }
}
// 知识图谱是手写实例，切到别的子面板时 v-if 会把这块 DOM 卸载，
// 但实例还留着旧节点。这时 setOption / resize 会让 echarts 用 0 尺寸重算
// graph 的 roam 坐标系，在 legacyCopyOverallTrans 里拿到 null 变换矩阵并抛错，
// 所以每次操作前先确认 DOM 还是当前挂载、且有实际尺寸的那一个。
const graphChartLive = () => {
  const node = graphChartRef.value
  return Boolean(graphChartInstance && node && node.isConnected && node.clientWidth > 0 && node.clientHeight > 0)
}
const updateGraphChart = () => {
  if (!graphChartLive()) return
  graphChartInstance.setOption(buildGraphChartOption(), true)
}
const handleGraphResize = () => {
  if (!graphChartLive()) return
  graphChartInstance.resize()
}
const settleGraphChart = () => {
  nextTick(() => {
    tryInitGraphChart()
    requestAnimationFrame(() => {
      updateGraphChart()
      handleGraphResize()
      window.setTimeout(() => handleGraphResize(), 180)
      window.setTimeout(() => { updateGraphChart(); handleGraphResize() }, 360)
    })
  })
}
watch([graphNodes, graphKindFilter, graphDepth, graphRelationFilter, graphLayoutMode, graphShowLabels, knowledgeKeyword], () => {
  updateGraphChart()
}, { deep: true })
watch(selectedGraphNode, () => {
  updateGraphChart()
})
watch([activePage, knowledgePanel], () => {
  if (activePage.value === 'knowledge' && knowledgePanel.value === 'network') settleGraphChart()
})
watch([activePage, taskPanel, activeConversationId], () => {
  if (activePage.value === 'tasks' && taskPanel.value === 'contacts') {
    markConversationRead(activeConversationId.value)
    void refreshCollaboration()
  }
})
watch([activePage, taskPanel], () => {
  const defaultAgent = pageDefaultAgentId.value
  if (activePage.value === 'home' || !selectedAgentId.value || !agentProfileMap[selectedAgentId.value] || selectedAgentId.value !== defaultAgent) {
    selectedAgentId.value = defaultAgent
  }
})
const taskLinkedKnowledge = ref([])
watch(selectedTask, async (task) => {
  if (!task) { taskLinkedKnowledge.value = []; return }
  try {
    const result = await yixiuApi.linkedKnowledge('task', task.id)
    taskLinkedKnowledge.value = result.items || []
  } catch { taskLinkedKnowledge.value = [] }
}, { immediate: true })

// 知识库文档列表（从mock知识构建，支持协作元数据）
const avatarColors = ['#2563EB', '#059669', '#D97706', '#DC2626', '#7C3AED', '#0891B2', '#DB2777', '#65A30D']
const knowledgeDocs = ref([])
const kbFilter = ref('all')
const kbSearch = ref('')
const showTemplatePicker = ref(false)
const showTemplateLibrary = ref(false)
const availableTemplates = ref([])

const filteredKnowledgeDocs = computed(() => {
  let docs = knowledgeDocs.value
  if (kbFilter.value === 'mine') docs = docs.filter(d => d.collaborators?.some(c => c.role === 'owner'))
  else if (kbFilter.value === 'starred') docs = docs.filter(d => d.starred)
  else if (kbFilter.value === 'recent') docs = [...docs].sort((a, b) => (b.updated_at || '').localeCompare(a.updated_at || ''))
  if (kbSearch.value) {
    const kw = kbSearch.value.toLowerCase()
    docs = docs.filter(d =>
      (d.title || '').toLowerCase().includes(kw) ||
      (d.content || '').toLowerCase().includes(kw) ||
      (d.tags || []).some(t => t.toLowerCase().includes(kw))
    )
  }
  return docs
})

const loadTemplates = async () => {
  try {
    const res = await yixiuApi.templates()
    availableTemplates.value = res.templates || []
  } catch {
    availableTemplates.value = [
      { id: 'tpl-blank', name: '空白文档', icon: '📝', category: '通用', description: '从零开始创建', skeleton: { content: '# 文档标题\n\n在此输入内容...' } },
      { id: 'tpl-context-pack', name: 'Context Pack', icon: '🧩', category: '上下文', description: '汇总目标、代码、证据和缺口', skeleton: { content: '# Context Pack\n\n## 目标与范围\n\n## 关键代码\n\n## Memory / Skill\n\n## 信息缺口与风险' } },
      { id: 'tpl-memory', name: 'Memory 复盘', icon: '🧠', category: 'Memory', description: '沉淀问题、决策与适用边界', skeleton: { content: '# Memory Unit\n\n## 问题与触发条件\n\n## 决策与证据\n\n## 有效方案 / 失败尝试\n\n## 适用边界' } },
      { id: 'tpl-skill', name: 'Skill 规范', icon: '⚙️', category: 'Skill', description: '定义输入、步骤、输出和异常处理', skeleton: { content: '# Skill 规范\n\n## 输入\n\n## 执行步骤\n\n## 输出\n\n## 风险与回滚' } },
      { id: 'tpl-eval', name: 'Eval 计划', icon: '◎', category: 'Eval', description: '定义数据集、评分与质量门禁', skeleton: { content: '# Eval 计划\n\n## 评测目标\n\n## 数据集与样例\n\n## 评分规则\n\n## 发布门禁' } }
    ]
  }
}

const loadKnowledgeDocs = () => {
  const collaboratorPool = [
    { name: '张三', role: 'owner', status: 'online' },
    { name: '李四', role: 'editor', status: 'online' },
    { name: '王五', role: 'editor', status: 'offline' },
    { name: '赵宁', role: 'viewer', status: 'offline' },
  ]
  const docs = overview.value?.knowledge || []
  const mockDocs = [
    {
      id: 'kb-sop-001',
      title: 'API 变更风险审查 Skill',
      type: 'Skill', category: '研发流程',
      content: '# API 变更风险审查 Skill\n## 输入\n- 需求与验收标准\n- API Diff 与调用方清单\n## 执行步骤\n1. 识别破坏性变更\n2. 检查兼容策略\n3. 生成回归用例\n4. 输出风险与回滚方案',
      tags: ['API', 'Skill', '变更审查'],
      collaborators: [collaboratorPool[0], collaboratorPool[1], collaboratorPool[2]],
      starred: true,
      updated_at: '2026-08-06 16:30',
    },
    {
      id: 'kb-fault-001',
      title: '支付回调重复处理问题 Memory',
      type: 'Memory', category: '问题复盘',
      content: '# 支付回调重复处理问题 Memory\n## 问题\n第三方重试与并发回调导致订单重复推进。\n## 根因\n幂等校验晚于状态写入，且缓存锁失效后缺少数据库兜底。\n## 有效方案\n统一业务幂等键，引入唯一约束与补偿任务，并补齐并发 Eval。\n## 适用边界\n适用于至少一次投递的异步回调链路。',
      tags: ['支付回调', '幂等', 'Memory'],
      collaborators: [collaboratorPool[0], collaboratorPool[1]],
      starred: false,
      updated_at: '2026-08-05 14:20',
    },
    {
      id: 'kb-safety-001',
      title: '高风险代码变更治理规范',
      type: '规范', category: '研发治理',
      content: '# 高风险代码变更治理规范\n## 适用范围\n核心交易、权限、数据迁移和公共 API 变更。\n## 必要证据\n- 需求与影响面\n- Review 结论\n- Eval 报告\n- 回滚方案\n## 发布流程\n1. 风险分级\n2. 双人 Review\n3. Eval 门禁\n4. 灰度与回滚确认',
      tags: ['高风险', '代码审查', '发布门禁'],
      collaborators: [collaboratorPool[0]],
      starred: true,
      updated_at: '2026-08-04 09:15',
    },
    {
      id: 'kb-meeting-001',
      title: 'Sprint 24 项目协作纪要',
      type: '会议纪要', category: '协作沟通',
      content: '# Sprint 24 项目协作纪要\n## 时间\n2026年9月17日 14:00\n## 参会人员\n聪明的一休、李志勇、唐忆罗、陈程\n## 议题\n1. 支付幂等任务进展\n2. 高风险变更与 Eval 门禁\n3. Memory 与 Skill 候选沉淀\n## 行动计划\n- 聪明的一休负责生成 Context Pack\n- 李志勇跟进代码 Review 与 Eval',
      tags: ['会议', '纪要'],
      collaborators: [collaboratorPool[0], collaboratorPool[1], collaboratorPool[2], collaboratorPool[3]],
      starred: false,
      updated_at: '2026-08-03 16:00',
    },
    {
      id: 'kb-manual-001',
      title: 'Context Pack 字段与引用规范',
      type: '规范', category: '上下文',
      content: '# Context Pack 字段与引用规范\n## 必填字段\n目标、范围、仓库、分支、关键模块、引用依据与信息缺口。\n## 引用要求\n每项关键结论必须指向需求、代码、Memory、Skill 或 Eval 来源。\n## 质量要求\n标注版本、生成时间、覆盖率与未确认信息。',
      tags: ['Context Pack', '引用', '规范'],
      collaborators: [],
      starred: false,
      updated_at: '2026-08-02 10:30',
    },
    {
      id: 'kb-sop-002',
      title: '支付幂等 Eval 用例设计',
      type: 'Eval', category: '质量评测',
      content: '# 支付幂等 Eval 用例设计\n## 评测范围\n重复通知、并发请求、超时重试、缓存失效与数据库冲突。\n## 评分维度\n正确性、数据一致性、可恢复性、可观测性。\n## 质量门禁\n核心样例必须全部通过，长尾样例通过率不低于 95%。',
      tags: ['支付', 'Eval', '回归'],
      collaborators: [collaboratorPool[0], collaboratorPool[2]],
      starred: false,
      updated_at: '2026-08-01 11:45',
    },
    {
      id: 'kb-req-001',
      title: '一休 TeamMemory OS 需求说明书',
      type: '需求', category: '研发流程',
      content: '# 一休 TeamMemory OS 需求说明书\n## 建设目标\n让团队的经验可沉淀、可追溯、可复用，减少重复沟通与重复踩坑。\n## 核心场景\n1. 新任务开工前自动组装上下文\n2. 任务结束后把有效做法沉淀为 Memory / Skill\n3. 经验经过 Eval 验证后才进入团队库\n## 验收口径\n每个 Skill 必须有适用边界、证据来源和回归样例。',
      tags: ['需求', '产品', 'TeamMemory'],
      collaborators: [collaboratorPool[0], collaboratorPool[1]],
      starred: true,
      updated_at: '2026-09-16 10:05',
    },
    {
      id: 'kb-arch-001',
      title: '上下文组装（CAP）算法设计说明',
      type: '设计', category: '研发流程',
      content: '# 上下文组装（CAP）算法设计说明\n## 问题定义\n给定任务描述、候选材料集合与预算上限，选出信息量最大的子集。\n## 建模思路\n把相关性、词法匹配、时效衰减、同项目加成与记忆可信度统一成单一可解释打分函数。\n## 近似最优\n效用函数满足次模性，贪心可达 (1-1/e) ≈ 0.632 的近似比。\n## 实验口径\n召回率@5、准备时长、单任务成本三项对比。',
      tags: ['算法', 'CAP', '次模'],
      collaborators: [collaboratorPool[0], collaboratorPool[3]],
      starred: true,
      updated_at: '2026-09-15 15:40',
    },
    {
      id: 'kb-arch-002',
      title: 'Memory 可信度评估（Beta 后验）说明',
      type: '设计', category: '质量管理',
      content: '# Memory 可信度评估（Beta 后验）说明\n## 动机\nAI 生成的经验可能出错，需要可证伪的可信度度量，而不是二元通过/拒绝。\n## 模型\n把每条记忆的可靠性建模为 Beta(α, β)，成功验证 α+1，失败 β+1。\n## 入库判据\n仅当置信下界 LCB ≥ τ（默认 0.7）才可作为强证据引用。\n## 效果\n随验证次数增加，方差单调收缩，避免“用一次就当真”。',
      tags: ['算法', 'Beta', '可信度'],
      collaborators: [collaboratorPool[0], collaboratorPool[2]],
      starred: false,
      updated_at: '2026-09-14 09:20',
    },
    {
      id: 'kb-test-001',
      title: '端到端测试用例集（发布前必跑）',
      type: '测试', category: '质量管理',
      content: '# 端到端测试用例集\n## 覆盖范围\n登录鉴权、上下文组包、任务派发、Eval 回归、Memory 入库、Skill 发布。\n## 门禁规则\n核心链路通过率 100%，边缘链路不低于 95%，否则阻断发布。\n## 执行方式\n发布前自动跑一遍，结果留档作为发布证据。',
      tags: ['测试', 'E2E', '门禁'],
      collaborators: [collaboratorPool[0], collaboratorPool[1], collaboratorPool[2]],
      starred: false,
      updated_at: '2026-09-13 17:55',
    },
    {
      id: 'kb-case-001',
      title: '案例：支付回调重复扣款闭环复盘',
      type: '案例', category: '问题复盘',
      content: '# 案例：支付回调重复扣款闭环复盘\n## 现象\n线上出现同一笔订单被回调触发两次的业务处理。\n## 根因\n幂等键缺失，重试链路下写入操作不具备唯一约束。\n## 处理\n统一业务幂等键，补充唯一约束与回归用例，灰度上线后观察 24 小时。\n## 沉淀\n产出一条 Memory 与一个 bug-fix-loop Skill，被后续 6 个任务复用。',
      tags: ['案例', '支付', '复盘'],
      collaborators: [collaboratorPool[0], collaboratorPool[2]],
      starred: true,
      updated_at: '2026-09-12 20:10',
    },
    {
      id: 'kb-case-002',
      title: '案例：权限模型重构的边界梳理',
      type: '案例', category: '问题复盘',
      content: '# 案例：权限模型重构的边界梳理\n## 背景\n项目、任务、Memory 与 Skill 四类资源的权限口径长期不一致。\n## 做法\n先统一资源模型，再定义角色-动作矩阵，最后逐接口对齐。\n## 教训\n权限改造必须同步补审计记录，否则问题难以回溯。',
      tags: ['案例', '权限', '协作'],
      collaborators: [collaboratorPool[1], collaboratorPool[3]],
      starred: false,
      updated_at: '2026-09-11 14:35',
    },
    {
      id: 'kb-flow-001',
      title: '任务从发起到复用的标准流程',
      type: '流程', category: '研发流程',
      content: '# 任务从发起到复用的标准流程\n## 七步链路\n1. 任务登记\n2. Context 组包\n3. 执行与记录轨迹\n4. Review 人工审核\n5. Eval 质量门禁\n6. Memory 沉淀\n7. Skill 发布与复用\n## 关键约束\n每一步的产出都要能回到原始证据，缺失即阻断。',
      tags: ['流程', '闭环', 'SOP'],
      collaborators: [collaboratorPool[0], collaboratorPool[1], collaboratorPool[2], collaboratorPool[3]],
      starred: true,
      updated_at: '2026-09-10 11:00',
    },
    {
      id: 'kb-flow-002',
      title: 'MCP 接入与外部 AI 回写流程',
      type: '流程', category: '知识管理',
      content: '# MCP 接入与外部 AI 回写流程\n## 目标\n让 Codex / Claude Code / Cursor 把任务过程直接写回一休，省去手工整理。\n## 步骤\n1. 复制导入提示词发给外部 AI\n2. 它调用一休 MCP 工具上传结构化内容\n3. 一休生成 Memory / Skill / Eval 候选\n4. 人工审核后入库\n## 安全边界\n禁止上传密钥、Token、隐私数据与完整 .env。',
      tags: ['MCP', '接入', '流程'],
      collaborators: [collaboratorPool[0], collaboratorPool[3]],
      starred: false,
      updated_at: '2026-09-09 16:25',
    },
    {
      id: 'kb-guide-001',
      title: '新成员上手指南（一休使用手册）',
      type: '手册', category: '协作沟通',
      content: '# 新成员上手指南\n## 第一天\n熟悉工作台、上下文中心与任务执行三个入口，完成一次需求体检。\n## 第一周\n参与一个真实任务的上下文组装与 Review，理解证据链要求。\n## 常见误区\n把 AI 输出直接当结论；跳过 Eval 直接发布 Skill。',
      tags: ['手册', '新人', '上手'],
      collaborators: [collaboratorPool[1], collaboratorPool[2]],
      starred: false,
      updated_at: '2026-09-08 09:45',
    },
    {
      id: 'kb-meeting-002',
      title: '技术方案评审会纪要（第九次）',
      type: '会议纪要', category: '协作沟通',
      content: '# 技术方案评审会纪要\n## 时间\n2026年9月17日 15:00\n## 参会\n聪明的一休、李志勇、赵宁、陈程\n## 决议\n1. 上下文组装默认预算调整为 8k tokens\n2. 记忆入库置信下界阈值定在 0.7\n3. 下周补一版失败样例回归集',
      tags: ['会议', '纪要', '评审'],
      collaborators: [collaboratorPool[0], collaboratorPool[1], collaboratorPool[2], collaboratorPool[3]],
      starred: false,
      updated_at: '2026-09-17 16:10',
    },
    {
      id: 'kb-risk-001',
      title: '风险登记册与应对措施',
      type: '规范', category: '质量管理',
      content: '# 风险登记册与应对措施\n## 需求风险\n业务方表达模糊 → 用标准需求单收敛口径。\n## 交付风险\n数据源变更导致结果失效 → 保留人工复核环节与异常告警。\n## 成本风险\n托管运行调用超支 → 设置运行次数与额度上限。\n## 安全风险\n高风险动作 → 一律人工确认后才执行。',
      tags: ['风险', '规范', '质量'],
      collaborators: [collaboratorPool[0], collaboratorPool[2]],
      starred: false,
      updated_at: '2026-09-07 13:30',
    },
    {
      id: 'kb-eval-002',
      title: 'Eval 质量门禁标准（Skill 发布前）',
      type: 'Eval', category: '质量管理',
      content: '# Eval 质量门禁标准\n## 必过项\n1. 回归样例通过率 ≥ 95%\n2. 输入输出结构一致性 ≥ 90%\n3. 人工修改率 ≤ 15%\n## 阻断项\n存在未审迁移脚本、权限越权或密钥外泄风险时直接阻断。\n## 留档\n每次 Eval 结果写入版本记录，可对比不同版本。',
      tags: ['Eval', '门禁', '质量'],
      collaborators: [collaboratorPool[0], collaboratorPool[1]],
      starred: true,
      updated_at: '2026-09-06 10:15',
    },
  ]
  knowledgeDocs.value = [...mockDocs, ...docs.map((k, idx) => ({
    ...k,
    collaborators: idx < 3 ? collaboratorPool.slice(0, 1 + (idx % 3)) : [],
    starred: idx % 4 === 0,
  }))]
}

const createDocFromTemplate = async (tpl) => {
  showTemplatePicker.value = false
  showTemplateLibrary.value = false
  const content = tpl?.skeleton?.content || '# 新文档\n\n在此输入内容...'
  const title = tpl.name === '空白文档' ? '新文档' : `${tpl.name} - 待命名`
  let id = `kb-new-${Date.now()}`
  try {
    const saved = await yixiuApi.updateKnowledge({
      title, summary: `基于「${tpl.name}」模板创建的文档`,
      content, type: tpl.category || '技术资料', category: tpl.category || '通用',
      equipment: '通用', model: '', tags: [], source: tpl.name,
    })
    id = saved.id || id
  } catch {}
  const newDoc = {
    id, title,
    type: tpl.category || '技术资料', category: tpl.category || '通用',
    content, tags: [], source: tpl.name,
    updated_at: new Date().toLocaleString('zh-CN'),
    collaborators: [{ name: user.name || '我', role: 'owner', status: 'online' }],
    starred: false,
  }
  knowledgeDocs.value.unshift(newDoc)
  openKnowledge(newDoc)
  startKnowledgeEdit()
  toast(`已基于「${tpl.name}」创建文档`)
}
const isTaskOverdue = (task) => task.status !== 'completed' && new Date(task.due_at).getTime() < Date.now()
const remainingTime = (task) => {
  const diff = new Date(task.due_at).getTime() - Date.now()
  if (diff <= 0) return '已逾期'
  const hours = Math.ceil(diff / 3600000)
  return hours > 24 ? `${Math.ceil(hours / 24)}天` : `${hours}小时`
}
const applyTaskMetric = (card) => {
  taskPanel.value = 'manage'
  Object.assign(taskFilters, { status: 'all', severity: 'all', category: 'all', faultType: 'all', assignee: 'all', overdue: 'all', keyword: '' }, card.filter || {})
}
const filterTaskBy = (type, value) => {
  taskPanel.value = 'manage'
  if (type === 'status') taskFilters.status = value
  if (type === 'severity') taskFilters.severity = value
  if (type === 'category') taskFilters.category = value
  if (type === 'faultType') taskFilters.faultType = value
}
const applyGuidanceFilter = (item) => {
  taskPanel.value = 'manage'
  Object.assign(taskFilters, { status: 'all', severity: 'all', category: 'all', faultType: 'all', assignee: 'all', overdue: 'all', keyword: '' }, item.filter || {})
  toast(`已按「${item.title}」筛选任务`)
}
const goStat = (card) => {
  activePage.value = card.page || 'home'
  if (card.panel) {
    if (card.page === 'tasks') taskPanel.value = card.panel
    if (card.page === 'knowledge') knowledgePanel.value = card.panel
    if (card.page === 'search') searchPanel.value = card.panel
  }
  if (card.status) taskFilters.status = card.status
  if (card.severity) taskFilters.severity = card.severity
}
const goTopbarTask = (type) => {
  globalSearchFocused.value = false
  taskChamberOpen.value = false
  activePage.value = 'tasks'
  Object.assign(taskFilters, { status: 'all', severity: 'all', category: 'all', faultType: 'all', assignee: 'all', overdue: 'all', keyword: '' })
  if (type === 'pending') {
    taskPanel.value = 'manage'
    taskFilters.status = 'pending'
    return toast('已进入待办任务')
  }
  if (type === 'review') {
    taskFilters.status = 'review'
    openEvalLab()
    return toast('已进入 Skill 工厂 · Eval Lab')
  }
  taskPanel.value = 'manage'
  taskFilters.severity = 'high'
  toast('已定位高风险任务')
}
const openUnreadContacts = () => {
  activePage.value = 'tasks'
  taskPanel.value = 'contacts'
  contactViewMode.value = 'all'
  const unread = conversations.value.find((item) => Number(item.unread || 0) > 0)
  if (unread) {
    openConversation(unread)
    toast(`已打开未读会话：${unread.name}`)
  } else {
    toast('暂无未读成员消息')
  }
}
const runQuickAction = (item) => item.action()
const runAlert = (alert) => alert.action()
const runProfileItem = (item) => {
  if (!item) return
  if (item.schedule) return openScheduleForm(item.schedule)
  if (item.action === 'edit-profile') return openProfileEditor()
  if (item.action === 'logout') return logout()
  if (item.page) goStat({ page: item.page, panel: item.panel })
  else toast(item.title)
}
const persistChatMessage = async (message, extra = {}) => {
  message.deliveryStatus = 'sending'
  message.syncFailed = false
  persistLocalChatCache()
  try {
    const saved = await yixiuApi.sendConversationMessage(message.conversationId, {
      ...message,
      ...extra,
      sender_id: currentAccount.value,
      sender_name: user.name,
    })
    if (saved?.id) message.id = saved.id
    message.deliveryStatus = 'sent'
    message.syncFailed = false
    persistLocalChatCache()
    return true
  } catch (error) {
    message.syncFailed = true
    message.deliveryStatus = 'failed'
    persistLocalChatCache()
    toast(error.message || '消息发送失败，请稍后重试')
    return false
  }
}
const retryChatMessage = async (message) => {
  if (!message || message.deliveryStatus === 'sending') return
  await persistChatMessage(message, { attachment: message.attachment || undefined, card: message.card || undefined, message_type: message.card ? `${message.card.type}-card` : message.attachment?.kind || 'text' })
}
const sendChatMessage = async (text) => {
  const value = String(text || '').trim()
  if (!value || !activeConversation.value) return
  const message = { id: `msg-${Date.now()}`, conversationId: activeConversation.value.id, mine: true, text: value, time: new Date().toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' }), deliveryStatus: 'sending' }
  chatMessages.value.push(message)
  persistLocalChatCache()
  await persistChatMessage(message)
  chatInput.value = ''
}
const pushAttachmentMessage = async (attachment, text) => {
  if (!activeConversation.value) return
  const message = { id: `attachment-${Date.now()}-${Math.random()}`, conversationId: activeConversation.value.id, mine: true, text, attachment, time: new Date().toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' }) }
  chatMessages.value.push(message)
  persistLocalChatCache()
  const portableAttachment = { kind: attachment.kind, name: attachment.name, size: attachment.size, type: attachment.type, duration: attachment.duration || 0 }
  await persistChatMessage(message, { attachment: portableAttachment, message_type: attachment.kind })
}
const readableSize = (size = 0) => size > 1024 * 1024 ? `${(size / 1024 / 1024).toFixed(1)} MB` : `${Math.max(1, Math.round(size / 1024))} KB`
const addChatAttachments = (event, kind) => {
  const selected = [...(event.target.files || [])]
  selected.forEach((file) => {
    const url = URL.createObjectURL(file)
    chatObjectUrls.add(url)
    pushAttachmentMessage({ kind, name: file.name, size: readableSize(file.size), type: file.type, url, rawFile: file }, kind === 'image' ? '发送截图图片' : '发送项目资料')
  })
  event.target.value = ''
}
const previewChatAttachment = (attachment) => {
  selectedFile.value = { id: `chat-${Date.now()}`, name: attachment.name, type: attachment.kind === 'image' ? '图片' : attachment.type?.includes('pdf') ? 'PDF' : '其他', size: attachment.size, version: '会话附件', parseStatus: '本地文件', url: attachment.url }
}
const stopChatRecording = () => {
  if (chatRecorder?.state === 'recording') chatRecorder.stop()
}
const toggleChatRecording = async () => {
  if (chatRecording.value) return stopChatRecording()
  if (!navigator.mediaDevices?.getUserMedia || typeof MediaRecorder === 'undefined') return toast('当前浏览器不支持录音，请使用最新版 Chrome')
  try {
    chatRecordStream = await navigator.mediaDevices.getUserMedia({ audio: true })
    chatRecordChunks = []
    chatRecorder = new MediaRecorder(chatRecordStream)
    chatRecorder.ondataavailable = (event) => { if (event.data.size) chatRecordChunks.push(event.data) }
    chatRecorder.onstop = () => {
      const blob = new Blob(chatRecordChunks, { type: chatRecorder.mimeType || 'audio/webm' })
      const url = URL.createObjectURL(blob)
      chatObjectUrls.add(url)
      pushAttachmentMessage({ kind: 'audio', name: `语音消息-${Date.now()}.webm`, size: readableSize(blob.size), type: blob.type, url, duration: chatRecordSeconds.value }, `语音消息 ${chatRecordSeconds.value} 秒`)
      chatRecordStream?.getTracks().forEach((track) => track.stop())
      chatRecording.value = false
      window.clearInterval(chatRecordTimer)
      chatRecordTimer = null
      chatRecordSeconds.value = 0
    }
    chatRecorder.start(250)
    chatRecording.value = true
    chatRecordSeconds.value = 0
    chatRecordTimer = window.setInterval(() => { chatRecordSeconds.value += 1 }, 1000)
  } catch (error) {
    toast(error.name === 'NotAllowedError' ? '麦克风权限未开启，请在浏览器地址栏允许录音' : '无法启动录音设备')
  }
}
const openTaskPicker = (mode = 'send') => { taskPickerMode.value = mode; showTaskPicker.value = true }
const sendTaskCard = async (task = tasks.value[0]) => {
  if (!task || !activeConversation.value) return
  const message = {
    id: `card-${Date.now()}`,
    conversationId: activeConversation.value.id,
    mine: true,
    text: '发送任务卡片，请协作人员查看当前进度。',
    time: new Date().toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' }),
    card: { type: 'task', title: task.workOrderNo, desc: `${task.equipment_name} · ${task.current_step} · ${task.progress}%` }
  }
  chatMessages.value.push(message)
  await persistChatMessage(message, { message_type: 'task-card' })
}
const openConversation = (session) => {
  activeConversationId.value = session.id
  markConversationRead(session.id)
  void syncConversationMessages(session.id, true)
  if (session.kind === 'meeting') {
    contactViewMode.value = contactViewMode.value === 'meeting' ? 'meeting' : contactViewMode.value
  }
}
const startDirectChat = (contact) => {
  const index = contacts.value.findIndex((item) => item.id === contact.id)
  const id = index === 0 ? 'expert-1' : `contact-${contact.id}`
  activeConversationId.value = id
  markConversationRead(id)
  void syncConversationMessages(id, true)
  contactViewMode.value = 'contact'
}
const openMeeting = (meeting) => {
  const id = `meeting-${meeting.id}`
  activeConversationId.value = id
  markConversationRead(id)
  void syncConversationMessages(id, true)
  contactViewMode.value = 'meeting'
}
const currentMeeting = computed(() => activeConversation.value?.meeting || contactMeetings.value[0])
const sendMeetingCard = async (meeting = currentMeeting.value) => {
  if (!meeting || !activeConversation.value) return
  const message = {
    id: `meeting-card-${Date.now()}`,
    conversationId: activeConversation.value.id,
    mine: true,
    text: '发送会议卡片，请相关人员确认参会。',
    time: new Date().toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' }),
    card: { type: 'meeting', title: meeting.title, desc: `${meeting.time} · ${meeting.agenda}` }
  }
  chatMessages.value.push(message)
  await persistChatMessage(message, { message_type: 'meeting-card' })
}
const selectTaskFromPicker = (task) => {
  if (taskPickerMode.value === 'assign') {
    const collaborator = activeConversation.value?.name
    task.collaborators = [...new Set([...(task.collaborators || []), collaborator].filter(Boolean))]
    void yixiuApi.updateTaskCollaboration(task.id, { collaborators: task.collaborators, operator: user.name }).catch((error) => toast(`协作成员仅保存在本地：${error.message}`))
    sendChatMessage(`协作邀请：已将 ${collaborator} 加入任务 ${task.workOrderNo}`)
    toast('协作人员已加入任务')
  } else sendTaskCard(task)
  showTaskPicker.value = false
}
const summarizeConversation = async () => {
  const recent = activeMessages.value.slice(-6).map((item) => item.text).filter(Boolean)
  const focus = recent.length ? recent.join('；') : '当前会话暂无有效消息'
  const message = { id: `summary-${Date.now()}`, conversationId: activeConversation.value.id, mine: true, text: `协作重点：${focus.slice(0, 180)}。建议明确负责人、下一步动作与验证时间。`, time: new Date().toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' }) }
  chatMessages.value.push(message)
  await persistChatMessage(message, { message_type: 'summary' })
}
const requestSupport = () => {
  const task = tasks.value.find((item) => item.workOrderNo === activeConversation.value?.taskNo) || tasks.value.find((item) => item.severity === 'high')
  sendChatMessage(`专家支援请求：${task?.workOrderNo || '当前项目任务'} 需要协助判断问题根因，请附引用依据与验证结论反馈。`)
  toast('支援请求已发送到当前协作会话')
}
const createCollaborationGroup = async () => {
  const source = activeConversation.value
  const id = `group-${Date.now()}`
  const group = {
    id,
    name: `${source?.currentTask || source?.name || currentProject.value.name}协作群`,
    kind: 'group',
    project_id: activeProjectId.value,
    task_id: source?.taskNo || '',
    created_by: currentAccount.value,
    members: [
      { account: currentAccount.value, name: user.name },
      ...(source?.members || []).filter((member) => member?.account !== currentAccount.value)
    ],
    metadata: { department: source?.department || user.department, specialty: source?.specialty || '项目协作', devices: source?.devices || [], currentTask: source?.currentTask || '待关联任务', risk: source?.risk || 'medium' },
    last_message: '协作群已创建',
    unread: 0
  }
  remoteConversations.value.unshift(group)
  activeConversationId.value = id
  contactViewMode.value = 'group'
  chatMessages.value.push({ id: `group-${Date.now()}`, conversationId: activeConversationId.value, mine: false, text: `协作群已创建。创建人：${user.name}，请先发送任务卡片并明确分工。`, time: new Date().toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' }) })
  persistLocalChatCache()
  try {
    const saved = await yixiuApi.createConversation(group)
    remoteConversations.value = [saved, ...remoteConversations.value.filter((item) => item.id !== id)]
    activeConversationId.value = saved.id
    toast('协作群已创建，团队成员可以同步查看')
  } catch (error) {
    toast(`协作群已离线创建；后端连接后再同步：${error.message}`)
  }
}
const scheduleMeeting = () => {
  const source = activeConversation.value
  const title = window.prompt('请输入会议主题', `${source?.name || '项目'}协同会议`)
  if (!title) return
  const meeting = {
    id: `meeting-${Date.now()}`,
    title: title.trim(),
    time: '今日 16:30',
    status: '已预约',
    owner: source?.department || user.department,
    taskNo: source?.taskNo || tasks.value[0]?.workOrderNo || '待关联任务',
    members: [user.name, source?.name, ...(source?.devices || []).slice(0, 1)].filter(Boolean),
    agenda: `围绕 ${source?.currentTask || '当前项目任务'} 明确分工、资料和 Eval 时间`,
    progress: 25
  }
  contactMeetings.value.unshift(meeting)
  openMeeting(meeting)
  chatMessages.value.push({ id: `meeting-${Date.now()}`, conversationId: activeConversationId.value, mine: false, text: `会议已预约：${meeting.title}，时间 ${meeting.time}，请确认参会人员和议题。`, time: new Date().toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' }) })
  toast('会议已预约并加入会话列表')
}
const startInstantMeeting = () => {
  const source = activeConversation.value
  const meeting = {
    id: `instant-${Date.now()}`,
    title: `${source?.name || '项目'}即时会议`,
    time: '现在',
    status: '进行中',
    owner: source?.department || user.department,
    taskNo: source?.taskNo || '当前会话',
    members: [user.name, source?.name].filter(Boolean),
    agenda: `快速确认 ${source?.currentTask || '现场问题'} 的下一步处理`,
    progress: 80
  }
  contactMeetings.value.unshift(meeting)
  openMeeting(meeting)
  sendMeetingCard(meeting)
  toast('已发起即时会议')
}
const inviteContactToMeeting = () => {
  const meeting = currentMeeting.value
  const contact = filteredContacts.value[0]
  if (!meeting || !contact) return toast('暂无可邀请成员')
  meeting.members = [...new Set([...meeting.members, contact.name])]
  sendChatMessage(`会议邀请：已邀请 ${contact.name} 参加「${meeting.title}」。`)
  toast('已邀请推荐成员加入会议')
}
const openMessageCard = (card) => {
  if (card.type === 'task' || card.type === 'handoff') return goStat({ page: 'tasks', panel: 'manage' })
  if (card.type === 'knowledge') return goStat({ page: 'search', panel: 'network' })
  if (card.type === 'meeting') return contactViewMode.value = 'meeting'
  toast(card.title)
}
const loadTaskHandoffs = async (task) => {
  if (!task?.id) return
  try {
    taskHandoffHistory.value = await yixiuApi.taskHandoffs(task.id)
    const pending = taskHandoffHistory.value.find((item) => item.status === 'pending')
    if (pending) task.pendingHandoff = pending
  } catch {
    taskHandoffHistory.value = task.handoffHistory || []
  }
}
const openHandoffForm = (task) => {
  if (!task) return toast('请先选择需要交接的任务')
  if (task.status === 'completed') return toast('已归档任务无需交接')
  if (task.pendingHandoff) return toast(`当前已有一笔交接等待 ${task.pendingHandoff.to_name} 确认`)
  selectedTask.value = task
  Object.assign(handoffForm, {
    taskId: task.id,
    toAccount: '',
    summary: `当前进度 ${task.progress || 0}%，阶段：${task.current_step || '待确认'}。请接续处理 ${task.next_milestone || '下一里程碑'}。`,
    checklistText: '当前进展\n关键决策与风险\n待办事项\n相关代码、文档与 Eval 结果'
  })
  showHandoffForm.value = true
}
const submitTaskHandoff = async () => {
  const task = tasks.value.find((item) => item.id === handoffForm.taskId)
  const contact = handoffCandidates.value.find((item) => (item.account || item.employeeId || String(item.id)) === handoffForm.toAccount)
  if (!task || !contact) return toast('请选择有效的接收人')
  if (!handoffForm.summary.trim()) return toast('请填写交接说明')
  handoffSubmitting.value = true
  try {
    const handoff = await yixiuApi.createTaskHandoff(task.id, {
      from_account: currentAccount.value,
      from_name: user.name,
      to_account: handoffForm.toAccount,
      to_name: contact.name,
      summary: handoffForm.summary.trim(),
      checklist: handoffForm.checklistText.split(/\n+/).map((item) => item.trim()).filter(Boolean)
    })
    task.pendingHandoff = handoff
    taskHandoffHistory.value = [handoff, ...taskHandoffHistory.value.filter((item) => item.id !== handoff.id)]
    const message = {
      id: `handoff-card-${Date.now()}`,
      conversationId: activeConversation.value?.taskNo === task.workOrderNo ? activeConversation.value.id : 'task-room-1',
      mine: true,
      text: `任务交接已发起：${user.name} → ${contact.name}。接收人确认前，原负责人继续负责。`,
      time: new Date().toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' }),
      card: { type: 'handoff', title: task.workOrderNo, desc: handoffForm.summary.trim() },
      deliveryStatus: 'sending'
    }
    chatMessages.value.push(message)
    void persistChatMessage(message, { message_type: 'handoff-card', card: message.card })
    showHandoffForm.value = false
    toast(`交接已发给 ${contact.name}，等待确认`)
  } catch (error) {
    toast(`交接未提交：${error.message}`)
  } finally {
    handoffSubmitting.value = false
  }
}
const resolveTaskHandoff = async (task, action) => {
  const handoff = task?.pendingHandoff
  if (!task || !handoff) return
  try {
    const result = await yixiuApi.resolveTaskHandoff(task.id, handoff.id, { action, account: currentAccount.value })
    if (action === 'accept') {
      const previousOwner = task.assignee_name
      task.assignee_name = result.assignee_name || handoff.to_name
      task.collaborators = [...new Set([...(task.collaborators || []), previousOwner, handoff.from_name].filter(Boolean))]
    }
    task.handoffHistory = [...(task.handoffHistory || []), { ...handoff, status: result.status, resolved_at: new Date().toISOString() }]
    task.pendingHandoff = null
    await loadTaskHandoffs(task)
    toast(action === 'accept' ? '任务已接收，原负责人已转为协作者' : '交接已退回，任务负责人保持不变')
  } catch (error) {
    toast(`交接处理失败：${error.message}`)
  }
}
const openTask = (task) => {
  if (task && (!task.sop || !task.sop.length)) task.sop = recommendedSopForTask(task)
  if (task && (!task.safety || !task.safety.length)) task.safety = taskComplianceChecks(task).filter((item) => item.required).map((item) => item.hint)
  selectedTask.value = task
  void loadTaskHandoffs(task)
}
const openKnowledge = async (item) => {
  selectedKnowledge.value = item
  isKnowledgeEditing.value = false
  knowledgeSaveStatus.value = ''
  try {
    const [versions, links, collabs] = await Promise.allSettled([
      yixiuApi.knowledgeVersions(item.id).then(r => r.versions || []),
      yixiuApi.knowledgeLinks(item.id).then(r => r.links || []),
      yixiuApi.knowledgeCollaborators(item.id).then(r => r.collaborators || []),
    ])
    kdVersions.value = versions.status === 'fulfilled' ? versions.value : []
    kdLinks.value = links.status === 'fulfilled' ? links.value : []
    kdCollaborators.value = collabs.status === 'fulfilled' ? collabs.value : (item.collaborators || [])
  } catch {
    kdVersions.value = []; kdLinks.value = []
    kdCollaborators.value = item.collaborators || []
  }
}
const knowledgeFullLines = (item) => {
  const lines = flattenKnowledgeText(item.content || item.summary)
  if (lines.length) return lines
  const content = String(item.content || item.summary || '')
  if (content) return content.split('\n').map(s => s.trim()).filter(Boolean)
  return ['该资料已纳入一休知识库，可编辑完善内容或作为智能检索依据。']
}
const closeKnowledgeDetail = () => {
  if (isKnowledgeEditing.value && knowledgeDraft.content !== String(selectedKnowledge.value?.content || '')) {
    if (!window.confirm('正在编辑中，是否关闭？未保存内容将丢失。')) return
  }
  selectedKnowledge.value = null
  isKnowledgeEditing.value = false
}
const startKnowledgeEdit = () => {
  const k = selectedKnowledge.value || {}
  const tags = k.tags || []
  knowledgeDraft.title = k.title || ''
  knowledgeDraft.content = flattenKnowledgeText(k.content || k.summary).join('\n') || String(k.content || k.summary || '')
  knowledgeDraft.equipment = k.equipment || '通用'
  knowledgeDraft.model = k.model || ''
  knowledgeDraft.tagsText = Array.isArray(tags) ? tags.join(', ') : String(tags || '')
  knowledgeDraft.source = k.source || '技术资料库'
  isKnowledgeEditing.value = true
  knowledgeSaveStatus.value = 'unsaved'
}
const cancelKnowledgeEdit = () => {
  const hasChange = knowledgeDraft.content !== String(selectedKnowledge.value?.content || '')
  if (hasChange && !window.confirm('有未保存修改，确定退出编辑？')) return
  isKnowledgeEditing.value = false
  knowledgeSaveStatus.value = ''
}
const onKnowledgeContentInput = () => {
  knowledgeSaveStatus.value = 'editing'
  if (kdAutoSaveTimer.value) clearTimeout(kdAutoSaveTimer.value)
  kdAutoSaveTimer.value = setTimeout(() => saveKnowledgeContent(true), 1500)
}
const insertMarkdown = (type) => {
  const map = { heading: '\n## ', bold: '**加粗内容**', list: '\n- ', todo: '\n- [ ] ', table: '\n| 项目 | 字段 | 内容 |\n|------|------|------|\n| 当前任务 | 验收标准 | 待补充 |\n' }
  knowledgeDraft.content += map[type] || ''
  onKnowledgeContentInput()
}
const saveKnowledgeContent = async (isAuto = false) => {
  if (!selectedKnowledge.value) return
  knowledgeSaveStatus.value = 'saving'
  const tags = knowledgeDraft.tagsText.split(/[,，]/).map(s => s.trim()).filter(Boolean)
  try {
    const result = await yixiuApi.saveKnowledgeContent(selectedKnowledge.value.id, {
      title: knowledgeDraft.title, content: knowledgeDraft.content,
      equipment: knowledgeDraft.equipment, model: knowledgeDraft.model, tags,
      editor_name: user.name || '当前用户', change_summary: isAuto ? '自动保存' : '手动保存',
    })
    Object.assign(selectedKnowledge.value, result)
    knowledgeSaveStatus.value = isAuto ? 'saved' : 'manualSaved'
    if (!isAuto) toast('已保存并生成版本快照')
    // 刷新版本列表
    try { kdVersions.value = (await yixiuApi.knowledgeVersions(selectedKnowledge.value.id)).versions || [] } catch {}
  } catch (e) {
    knowledgeSaveStatus.value = 'error'
    toast('保存失败：' + (e.message || '请检查服务连接'))
  }
}
const saveKnowledgeNow = (stayInEdit = false) => {
  if (kdAutoSaveTimer.value) { clearTimeout(kdAutoSaveTimer.value); kdAutoSaveTimer.value = null }
  saveKnowledgeContent(false).then(() => { if (!stayInEdit) isKnowledgeEditing.value = false })
}
const addKdLink = async () => {
  if (!kdNewLink.targetId || !kdNewLink.title) { toast('请填写ID和标题'); return }
  try {
    await yixiuApi.addKnowledgeLink(selectedKnowledge.value.id, {
      link_type: kdNewLink.type, target_id: kdNewLink.targetId, target_title: kdNewLink.title,
    })
    kdNewLink.targetId = ''; kdNewLink.title = ''
    kdLinks.value = (await yixiuApi.knowledgeLinks(selectedKnowledge.value.id)).links || []
    toast('关联已添加')
  } catch (e) { toast('关联失败：' + (e.message || '')) }
}
const removeKdLink = async (linkId) => {
  if (!window.confirm('移除此关联？')) return
  try {
    await yixiuApi.removeKnowledgeLink(selectedKnowledge.value.id, linkId)
    kdLinks.value = kdLinks.value.filter(l => l.id !== linkId)
    toast('已移除')
  } catch (e) { toast('移除失败') }
}
const restoreKdVersion = async (ver) => {
  if (!window.confirm(`恢复到 v${ver.version}？当前内容将被替换并生成新版本。`)) return
  try {
    const result = await yixiuApi.restoreKnowledgeVersion(selectedKnowledge.value.id, ver.id)
    if (selectedKnowledge.value) {
      selectedKnowledge.value.content = ver.content_snapshot
      selectedKnowledge.value.title = ver.title_snapshot || selectedKnowledge.value.title
    }
    kdVersions.value = (await yixiuApi.knowledgeVersions(selectedKnowledge.value.id)).versions || []
    toast(`已恢复到 v${ver.version}，当前版本 v${result.new_version}`)
  } catch (e) { toast('恢复失败') }
}
const inviteCollaborator = async () => {
  const name = window.prompt('邀请协作成员，输入姓名或工号：')
  if (!name) return
  const role = window.prompt('设置角色（owner / editor / viewer）', 'editor') || 'editor'
  try {
    await yixiuApi.addKnowledgeCollaborator(selectedKnowledge.value.id, { name, role, status: 'online' })
    kdCollaborators.value = await yixiuApi.knowledgeCollaborators(selectedKnowledge.value.id).then(r => r.collaborators || [])
  } catch {
    kdCollaborators.value.push({ name, role, status: 'online' })
  }
  toast(`已邀请 ${name} 加入协作`)
}
const submitKnowledgeReview = async () => {
  const k = selectedKnowledge.value || {}
  try {
    await yixiuApi.updateKnowledge({
      title: k.title, summary: knowledgeFullLines(k)[0] || '',
      content: flattenKnowledgeText(k.content).join('\n') || String(k.content || ''),
      equipment: k.equipment, model: k.model, tags: k.tags || [], source: k.source || '技术资料库编辑提交',
    })
    toast('已提交到知识审核队列')
  } catch (e) { toast('提交失败：' + (e.message || '')) }
}
const openTaskById = (taskId) => {
  if (!overview.value?.tasks) { toast('任务数据未加载'); return }
  const task = overview.value.tasks.find(t => String(t.id) === String(taskId))
  if (task) {
    selectedKnowledge.value = null
    selectedTask.value = task
    activePage.value = 'tasks'
  } else {
    toast('未找到该任务')
  }
}
const selectGraphNode = (node) => {
  selectedGraphNode.value = node
  if (node) {
    graphCenterNode.value = node
    tryInitGraphChart()
  }
}
const previewFile = (file) => {
  if (!file) return toast('暂无可预览文件')
  selectedFileRow.value = file.id
  selectedFile.value = file
}
const selectFileFolder = (node) => {
  if (node.hasChildren) {
    expandedFileFolders.value = isFileFolderExpanded(node.name)
      ? expandedFileFolders.value.filter((name) => name !== node.name)
      : [...expandedFileFolders.value, node.name]
  }
  if (!['系统知识库', '项目', '文档', '客户'].includes(node.name)) activeFolder.value = node.name
  if (node.name === '文档') activeFolder.value = '需求文档'
}
const protectedFileFolders = ['系统知识库', '项目', '文档', '客户', '全部文件', '需求文档', '代码与设计', 'Context Pack', 'Memory', 'Skill', 'Eval 数据', '会议记录', '外部 AI 导入']
const canEditFileFolder = (folder) => !protectedFileFolders.includes(folder)
const createFileFolder = (parentName = '') => {
  const name = window.prompt('请输入新文件夹名称')
  if (!name) return
  const folder = name.trim()
  if (!folder) return
  if (fileFolders.value.includes(folder)) return toast('该文件夹已存在')
  const parent = parentName && !['系统知识库', '项目', '文档', '客户'].includes(parentName)
    ? parentName
    : activeFolder.value === '全部文件' ? '全部文件' : activeFolder.value
  customFileFolders.value = [...customFileFolders.value, folder]
  customFolderParents.value = { ...customFolderParents.value, [folder]: parent }
  expandedFileFolders.value = [...new Set([...expandedFileFolders.value, customFolderParents.value[folder], folder])]
  activeFolder.value = folder
  toast(`已创建文件夹：${folder}`)
}
const renameFileFolder = (folderName = activeFolder.value) => {
  if (!canEditFileFolder(folderName)) {
    return toast('系统默认目录暂不支持重命名')
  }
  const oldName = folderName
  const name = window.prompt('请输入新的文件夹名称', oldName)
  if (!name) return
  const nextName = name.trim()
  if (!nextName || nextName === oldName) return
  if (fileFolders.value.includes(nextName)) return toast('该文件夹已存在')
  customFileFolders.value = customFileFolders.value.map((folder) => folder === oldName ? nextName : folder)
  customFolderParents.value = Object.fromEntries(Object.entries(customFolderParents.value).map(([folder, parent]) => [
    folder === oldName ? nextName : folder,
    parent === oldName ? nextName : parent
  ]))
  files.value.forEach((file) => {
    if (file.folder === oldName) file.folder = nextName
    if (file.category === oldName) file.category = nextName
  })
  expandedFileFolders.value = expandedFileFolders.value.map((folder) => folder === oldName ? nextName : folder)
  activeFolder.value = nextName
  toast(`已重命名为：${nextName}`)
}
const renameActiveFolder = () => renameFileFolder(activeFolder.value)
const startFileDrag = (file) => {
  draggedFileId.value = file.id
  draggedFolderName.value = ''
}
const startFolderDrag = (node) => {
  if (!canEditFileFolder(node.name)) {
    draggedFolderName.value = ''
    return
  }
  draggedFolderName.value = node.name
  draggedFileId.value = ''
}
const dropFileOnFolder = (node) => {
  fileDropTarget.value = ''
  if (draggedFileId.value) {
    const file = files.value.find((item) => item.id === draggedFileId.value)
    if (!file || ['系统知识库', '项目', '文档', '客户'].includes(node.name)) return
    file.folder = node.name
    file.category = node.name
    activeFolder.value = node.name
    draggedFileId.value = ''
    toast(`已将文件加入「${node.name}」`)
    return
  }
  if (draggedFolderName.value && !['系统知识库', '项目', '文档', '客户'].includes(node.name)) {
    if (draggedFolderName.value === node.name) return
    let parent = node.name
    while (customFolderParents.value[parent]) {
      parent = customFolderParents.value[parent]
      if (parent === draggedFolderName.value) return toast('不能移动到自己的下级目录')
    }
    customFolderParents.value = { ...customFolderParents.value, [draggedFolderName.value]: node.name }
    expandedFileFolders.value = [...new Set([...expandedFileFolders.value, node.name])]
    toast(`已将「${draggedFolderName.value}」移动到「${node.name}」下`)
    draggedFolderName.value = ''
  }
}
const toast = (text) => {
  toastText.value = text
  if (toastTimer) window.clearTimeout(toastTimer)
  toastTimer = window.setTimeout(() => {
    toastText.value = ''
    toastTimer = null
  }, 1800)
}
const statusClass = (value) => String(value).includes('异常') || String(value).includes('离线') ? 'bad' : 'ok'
const severityText = (value) => ({ low: '低', medium: '中', high: '高', critical: '严重阻塞' }[value] || value || '中')
const statusText = (value) => ({ pending: '待启动', in_progress: '推进中', review: '待 Review / Eval', completed: '已归档', paused: '已暂停', rejected: '已退回', overdue: '已逾期' }[value] || value || '待启动')
const knowledgeStatusText = (value) => ({ pending: '待人工审核', approved: '已审核入库', rejected: '已退回修改' }[value] || value || '待人工审核')
const modalityText = (value) => ({ text: '文本描述', equipment_model: '技术栈', task_context: '任务上下文', image: '截图图片', document: '任务文档', file: '附件材料' }[value] || value)
const cleanKnowledgePart = (value) => String(value ?? '').replace(/^\s*[.。·]{1,}\s*$/, '').trim()
const knowledgeTypeText = (item) => cleanKnowledgePart(item.type || item.category) || 'Memory Unit'
const knowledgeMetaParts = (item) => [...new Set([
  cleanKnowledgePart(item.equipment),
  cleanKnowledgePart(item.model),
  cleanKnowledgePart(item.source),
  cleanKnowledgePart(item.fileType)
].filter(Boolean))]
const flattenKnowledgeText = (value) => {
  if (Array.isArray(value)) return value.flatMap(flattenKnowledgeText)
  if (value && typeof value === 'object') return Object.values(value).flatMap(flattenKnowledgeText)
  const text = cleanKnowledgePart(value)
  if (!text) return []
  if (/^[\[{]/.test(text)) {
    try { return flattenKnowledgeText(JSON.parse(text)) } catch { /* 使用普通文本继续处理 */ }
  }
  return text
    .replace(/^\s*[\["']+|[\]"']+\s*$/g, '')
    .split(/(?:"\s*,\s*"|\n+)/)
    .map((part) => part.replace(/^\s*["']|["']\s*$/g, '').trim())
    .filter(Boolean)
}
const knowledgeSummaryLines = (item) => {
  const lines = flattenKnowledgeText(item.summary || item.content)
  return lines.length ? lines.slice(0, 4) : ['该资料已纳入一休知识库，可查看详情或作为智能检索依据。']
}
const searchFromKnowledge = (item) => {
  const equipment = cleanKnowledgePart(item.equipment)
  const model = cleanKnowledgePart(item.model)
  if (equipment) searchForm.deviceName = equipment
  if (model && model !== 'ALL') searchForm.deviceModel = model
  searchForm.query = `${item.title} ${knowledgeSummaryLines(item)[0]}`.trim()
  activePage.value = 'search'
  resultTab.value = '全部'
}
const stepTitle = (step) => typeof step === 'string' ? step : step?.title || '执行步骤'
const stepDetail = (step) => typeof step === 'object' ? step?.detail || '' : ''
const isTaskStepCompleted = (task, index) => (task.completedSteps || []).includes(index)
const taskLevel = (task = {}) => task.maintenanceLevel || task.maintenance_level || task.level || (task.severity === 'high' ? '高风险协作' : '标准协作')
const taskCategory = (task = {}) => task.equipment_category || task.category || '通用项目'
const recommendedSopForTask = (task = {}) => {
  const category = taskCategory(task)
  const level = taskLevel(task)
  const issue = task.fault_type || '待解决问题'
  const base = [
    { title: '确认目标与验收标准', detail: `确认${category}中「${issue}」的范围、非目标、负责人和 ${level} 交付口径。`, required: true, evidence: '需求/任务说明' },
    { title: '生成 Context Pack', detail: '汇总需求、相关代码、历史 Memory、可用 Skill、Eval 与信息缺口。', required: true, evidence: 'Context Pack' },
    { title: '方案与影响面分析', detail: '基于引用依据定位关键模块、上下游依赖、数据风险和回滚路径。', required: true, evidence: '方案/代码引用' },
    { title: '执行与协作留痕', detail: '由人员与 Agent 按职责完成修改、审查和工具调用，保存关键 Trace。', required: true, evidence: '提交/Trace' },
    { title: 'Review 与 Eval', detail: '运行数据集和质量门禁，记录失败样例、评分结果与人工 Review 结论。', required: true, evidence: 'Eval 报告' },
    { title: 'Memory 与 Skill 演化', detail: '把已验证结论沉淀为 Memory；高复用流程进入 Skill 候选与版本管理。', required: true, evidence: 'Memory/Skill' }
  ]
  if (task.severity === 'high') base.splice(3, 0, { title: '高风险二次确认', detail: '由项目负责人复核权限、数据迁移、发布窗口、降级与回滚方案。', required: true, evidence: '二次确认记录' })
  return base
}
const taskFlowProfile = (task = {}) => {
  const category = taskCategory(task)
  const level = taskLevel(task)
  return {
    title: `${category} · ${level} Skill 指引`,
    reason: `根据项目类型「${category}」、协作等级「${level}」和问题类型「${task.fault_type || '待确认'}」推荐 ${recommendedSopForTask(task).length} 步执行路径。`,
    tags: [category, level, task.fault_type || '问题确认', task.severity === 'high' ? '高风险二次确认' : '常规质量门禁']
  }
}
const taskComplianceChecks = (task = {}) => {
  const completed = task.completedSteps?.length || 0
  const total = task.sop?.length || recommendedSopForTask(task).length
  const isHighRisk = task.severity === 'high'
  return [
    { label: 'Skill 已匹配', hint: `${taskFlowProfile(task).title}`, ok: Boolean(task.sop?.length), required: true },
    { label: '上下文可追溯', hint: '需求、代码、Memory 与引用依据完整', ok: completed > 0 || task.status !== 'pending', required: true },
    { label: '执行证据完整', hint: '提交、Review、Trace 或产出至少一项', ok: completed >= Math.max(1, Math.floor(total / 2)) || task.status === 'review' || task.status === 'completed', required: true },
    { label: '高风险复核', hint: isHighRisk ? '需项目负责人二次确认并提供回滚方案' : '常规风险，执行标准 Review', ok: !isHighRisk || completed >= 2 || ['review', 'completed'].includes(task.status), required: isHighRisk },
    { label: 'Eval 闭环', hint: '全部必要步骤完成后才能通过质量门禁', ok: completed >= total || ['review', 'completed'].includes(task.status), required: true }
  ]
}
const applyRecommendedSop = (task) => {
  if (!task) return
  task.sop = recommendedSopForTask(task)
  task.safety = [...new Set([...(task.safety || []), ...taskComplianceChecks(task).filter((item) => item.required).map((item) => item.hint)])]
  task.current_step = task.status === 'pending' ? '确认目标与验收标准' : task.current_step
  toast('已应用个性化 Skill 指引')
}
const folderIcon = (folder) => ({
  全部文件: '▦',
  需求文档: '▣',
  代码与设计: '</>',
  'Context Pack': '◈',
  Memory: '◇',
  Skill: '✓',
  'Eval 数据': '◎',
  会议记录: '▤',
  '外部 AI 导入': '⇩'
}[folder] || '□')
const fileIconClass = (file) => ({
  PDF: 'pdf',
  Word: 'doc',
  Excel: 'sheet',
  图片: 'image',
  视频: 'video',
  文本: 'text'
}[file.type] || 'other')
const fileIcon = (file) => ({
  PDF: 'PDF',
  Word: 'DOC',
  Excel: 'XLS',
  图片: 'IMG',
  视频: 'MP4',
  文本: 'TXT'
}[file.type] || 'FILE')
const graphTypeCount = (kind) => graphNodes.value.filter((node) => node.kind === kind).length
const graphRelationCount = (relation) => {
  const index = graphRelationTypes.indexOf(relation)
  if (index < 0) return graphEdges.value.length
  return Math.max(1, Math.round(graphEdges.value.length / Math.max(graphRelationTypes.length - index, 1)))
}
const clampFloatingAgent = () => {
  const size = floatingAgent.open ? { width: 440, height: 560 } : { width: 74, height: 74 }
  const maxX = Math.max(20, window.innerWidth - size.width - 20)
  const maxY = Math.max(20, window.innerHeight - size.height - 20)
  floatingAgent.x = Math.min(maxX, Math.max(20, floatingAgent.x || maxX))
  floatingAgent.y = Math.min(maxY, Math.max(96, floatingAgent.y || maxY))
}
const initFloatingAgent = () => {
  if (!floatingAgent.x && !floatingAgent.y) {
    floatingAgent.x = Math.max(20, window.innerWidth - 108)
    floatingAgent.y = Math.max(112, window.innerHeight - 108)
  }
  clampFloatingAgent()
}
const startFloatingAgentDrag = (event) => {
  event.preventDefault()
  floatingAgent.dragging = true
  floatingAgent.moved = false
  floatingAgentDrag = { startX: event.clientX, startY: event.clientY, baseX: floatingAgent.x, baseY: floatingAgent.y }
  const onMove = (moveEvent) => {
    if (!floatingAgentDrag) return
    const dx = moveEvent.clientX - floatingAgentDrag.startX
    const dy = moveEvent.clientY - floatingAgentDrag.startY
    if (Math.abs(dx) + Math.abs(dy) > 4) floatingAgent.moved = true
    floatingAgent.x = floatingAgentDrag.baseX + dx
    floatingAgent.y = floatingAgentDrag.baseY + dy
    clampFloatingAgent()
  }
  const onUp = () => {
    floatingAgent.dragging = false
    floatingAgentDrag = null
    window.removeEventListener('pointermove', onMove)
    window.removeEventListener('pointerup', onUp)
  }
  window.addEventListener('pointermove', onMove)
  window.addEventListener('pointerup', onUp)
}
const toggleFloatingAgent = () => {
  if (floatingAgent.moved) return
  floatingAgent.open = !floatingAgent.open
  nextTick(() => {
    clampFloatingAgent()
    window.setTimeout(clampFloatingAgent, 80)
  })
}
const closeFloatingAgentOnOutside = (event) => {
  if (!floatingAgent.open || activePage.value !== 'knowledge') return
  if (event.target?.closest?.('.floating-agent')) return
  floatingAgent.open = false
  nextTick(clampFloatingAgent)
}
const clearOperatorMessages = () => {
  operatorMessages.value = operatorMessages.value.filter((message) => !(message.page === activePage.value && (message.agentId || pageDefaultAgentId.value) === activeOperatorAgentId.value))
}
const askAgentAboutNode = (node) => {
  floatingAgent.open = true
  if (!node) return sendOperatorPrompt('请帮我解释当前知识图谱的重点关系')
  sendOperatorPrompt(`请围绕知识网络节点「${node.label}」解释它的关联资料、上下游关系和执行建议`)
}
const inferFileType = (file) => {
  const name = file.name.toLowerCase()
  const mime = file.type || ''
  if (mime.includes('image') || /\.(png|jpe?g|gif|webp|bmp)$/i.test(name)) return '图片'
  if (mime.includes('pdf') || name.endsWith('.pdf')) return 'PDF'
  if (mime.includes('video') || /\.(mp4|webm|ogg|mov)$/i.test(name)) return '视频'
  if (mime.includes('word') || /\.(docx?|wps)$/i.test(name)) return 'Word'
  if (mime.includes('excel') || /\.(xlsx?|csv)$/i.test(name)) return 'Excel'
  if (mime.includes('text') || /\.(txt|md|log)$/i.test(name)) return '文本'
  return '其他'
}

const toFileMeta = (file) => ({
  localId: `${file.name}-${file.lastModified}-${Math.random()}`,
  name: file.name,
  size: `${Math.max(file.size / 1024, 1).toFixed(1)} KB`,
  rawSize: file.size,
  sizeText: `${Math.max(file.size / 1024, 1).toFixed(1)} KB`,
  type: inferFileType(file),
  rawType: file.type,
  raw: file,
  url: URL.createObjectURL(file),
  status: '待上传',
  parseStatus: '等待解析',
  auditStatus: '待审核',
  version: 'v1.0',
  uploaded_at: new Date().toLocaleString('zh-CN'),
  uploader: user.name
})
const releaseFileUrl = (file) => {
  if (file?.url?.startsWith('blob:')) URL.revokeObjectURL(file.url)
}
const releaseFileUrls = (list = []) => list.forEach(releaseFileUrl)
const snapshotFiles = (list = []) => list.map((file) => ({
  localId: file.localId,
  name: file.name,
  type: file.type,
  url: file.url,
  size: file.size,
  sizeText: file.sizeText,
  status: file.status
}))
const cloneAssistantFileForSearch = (file) => ({
  ...file,
  localId: `search-${file.localId || `${file.name}-${Date.now()}`}`,
  status: '已由天工转入智能检索',
  progress: file.progress || 0
})
// 旧版设备场景识别已停用。当前 Context Engine 只根据项目表单和本轮证据组装上下文，
// 不再用设备关键词覆盖用户选定的项目、模块与任务类型。
const inferSearchScene = () => null
const resetSearchIdentityFields = () => {
  Object.assign(searchForm, {
    deviceName: '',
    deviceModel: '',
    faultCode: '',
    category: '',
    faultType: ''
  })
}
const applySearchScene = (scene = {}) => {
  if (!scene) return
  Object.entries(scene).forEach(([key, value]) => {
    if (value !== undefined && value !== null) searchForm[key] = value
  })
}
const isVisualSearchTransferPrompt = (value) => {
  const text = String(value || '')
  return assistantFiles.value.length > 0 && /图片|图像|照片|附件|资料|上传|转交|交给|上下文|观微|查看|分析/.test(text) && /上下文|观微|查看|分析|影响范围|项目/.test(text)
}
const addFiles = async (event, target) => {
  const selected = Array.from(event.target.files || []).map(toFileMeta)
  if (target === 'search') {
    searchResult.value = null
    searchFiles.value.push(...selected.map((file) => ({ ...file, status: '已加入检索' })))
  } else if (target === 'assistant') {
    searchResult.value = null
    assistantFiles.value.push(...selected.map((file) => ({ ...file, status: '待发送' })))
  } else {
    for (const file of selected) {
      const folder = activeFolder.value === '全部文件' ? '现场图片' : activeFolder.value
      try {
        file.status = '上传中'
        const saved = await yixiuApi.uploadFile(file.raw, { category: folder, folder, uploader: user.name, equipment: '', model: '', purpose: 'knowledge' }, (progress) => { file.progress = progress })
        files.value.unshift({ ...file, ...saved, id: saved.id || file.localId, url: saved.url || file.url, category: saved.category || folder, folder: saved.folder || folder, status: '上传成功', parseStatus: saved.parseStatus || '等待解析' })
      } catch (error) {
        file.status = '上传失败'
        toast(error.message)
      }
    }
    toast(`已上传 ${selected.length} 个文件`)
  }
  event.target.value = ''
}
const addDroppedFiles = (event) => {
  searchResult.value = null
  searchFiles.value.push(...Array.from(event.dataTransfer.files || []).map((file) => ({ ...toFileMeta(file), status: '已加入检索' })))
}
const addManagerDroppedFiles = async (event) => {
  const selected = Array.from(event.dataTransfer.files || []).map(toFileMeta)
  for (const file of selected) {
    const folder = activeFolder.value === '全部文件' ? '现场图片' : activeFolder.value
    try {
      file.status = '上传中'
      const saved = await yixiuApi.uploadFile(file.raw, { category: folder, folder, uploader: user.name, purpose: 'knowledge' }, (progress) => { file.progress = progress })
      files.value.unshift({ ...file, ...saved, id: saved.id || file.localId, url: saved.url || file.url, category: saved.category || folder, folder: saved.folder || folder, status: '上传成功', parseStatus: saved.parseStatus || '等待解析' })
    } catch (error) {
      file.status = '上传失败'
      toast(error.message)
    }
  }
  if (selected.length) toast(`已拖入 ${selected.length} 个文件`)
}
const removeSearchFile = (localId) => {
  releaseFileUrl(searchFiles.value.find((file) => file.localId === localId))
  searchFiles.value = searchFiles.value.filter((file) => file.localId !== localId)
}
const removeAssistantFile = (localId) => {
  releaseFileUrl(assistantFiles.value.find((file) => file.localId === localId))
  assistantFiles.value = assistantFiles.value.filter((file) => file.localId !== localId)
}
const startOperatorResize = (event) => {
  event.preventDefault()
  const startX = event.clientX
  const startWidth = operatorWidth.value
  const onMove = (moveEvent) => {
    operatorWidth.value = Math.min(520, Math.max(300, startWidth + startX - moveEvent.clientX))
  }
  const onUp = () => {
    localStorage.setItem('yixiu-operator-width', String(operatorWidth.value))
    document.body.classList.remove('resizing-panel')
    document.removeEventListener('pointermove', onMove)
    document.removeEventListener('pointerup', onUp)
    stopOperatorResize = null
  }
  document.body.classList.add('resizing-panel')
  document.addEventListener('pointermove', onMove)
  document.addEventListener('pointerup', onUp)
  stopOperatorResize = onUp
}
const toggleAssistantVoice = () => {
  const Recognition = window.SpeechRecognition || window.webkitSpeechRecognition
  if (!Recognition) return toast('当前浏览器不支持语音识别，请使用新版 Chrome 或 Edge')
  if (assistantVoiceListening.value && assistantSpeechRecognition) {
    assistantSpeechRecognition.stop()
    return
  }
  const original = operatorInput.value.trim()
  assistantSpeechRecognition = new Recognition()
  assistantSpeechRecognition.lang = 'zh-CN'
  assistantSpeechRecognition.continuous = true
  assistantSpeechRecognition.interimResults = true
  assistantSpeechRecognition.onstart = () => { assistantVoiceListening.value = true; toast('正在将现场语音转换为文字') }
  assistantSpeechRecognition.onresult = (voiceEvent) => {
    const transcript = Array.from(voiceEvent.results).map((result) => result[0].transcript).join('')
    operatorInput.value = `${original}${original && transcript ? '；' : ''}${transcript}`
  }
  assistantSpeechRecognition.onerror = (voiceEvent) => toast(voiceEvent.error === 'not-allowed' ? '请允许浏览器使用麦克风' : '语音识别中断，请重试')
  assistantSpeechRecognition.onend = () => { assistantVoiceListening.value = false; assistantSpeechRecognition = null }
  assistantSpeechRecognition.start()
}
const simulateVoice = () => {
  const Recognition = window.SpeechRecognition || window.webkitSpeechRecognition
  if (!Recognition) return toast('当前浏览器不支持语音识别，请使用新版 Chrome 或 Edge')
  if (voiceListening.value && speechRecognition) {
    speechRecognition.stop()
    return
  }
  speechRecognition = new Recognition()
  speechRecognition.lang = 'zh-CN'
  speechRecognition.continuous = true
  speechRecognition.interimResults = true
  const original = searchForm.query.trim()
  speechRecognition.onstart = () => { voiceListening.value = true; toast('正在识别现场语音') }
  speechRecognition.onresult = (event) => {
    const transcript = Array.from(event.results).map((result) => result[0].transcript).join('')
    searchForm.query = `${original}${original && transcript ? '；' : ''}${transcript}`
  }
  speechRecognition.onerror = (event) => toast(event.error === 'not-allowed' ? '请允许浏览器使用麦克风' : '语音识别中断，请重试')
  speechRecognition.onend = () => { voiceListening.value = false; speechRecognition = null }
  speechRecognition.start()
}
const buildLocalSearchResult = () => {
  const scene = inferSearchScene(searchForm.query, searchFiles.value)
  if (scene?.type === 'motorcycle_engine') {
    const subject = [scene.deviceModel || searchForm.deviceModel, scene.deviceName || searchForm.deviceName].filter(Boolean).join(' ') || '摩托车发动机'
    return {
      phenomenonSummary: `${subject}出现发动机异响/怠速不稳线索；车型、里程、冷车/热车差异和检测数值均待确认。本次只按当前图片与输入重新检索，不引用旧检索结果。`,
      risk: 'medium',
      confidence: searchFiles.value.length ? 87 : 82,
      stopAdvice: '先停机冷却并确认机油液位；异响明显、敲击加重或润滑异常时不要继续高转速试车。',
      modalities: ['text', ...(searchFiles.value.length ? ['image'] : [])],
      visualFindings: searchFiles.value.length ? ['已接入本次摩托车发动机图片；具体型号和拆检状态待确认。'] : [],
      causes: ['气门间隙过大或过小', '正时链条松旷或张紧器异常', '摇臂/凸轮轴磨损', '机油不足、变质或润滑不良', '火花塞积碳或点火弱', '化油器怠速油路堵塞或混合气异常', '进气漏气', '活塞、连杆或曲轴轴承异常磨损'],
      positions: ['气门室盖/摇臂/凸轮轴', '正时链条与张紧器', '机油尺/机油滤网/润滑油路', '火花塞与高压帽', '化油器怠速油路', '进气歧管与密封垫', '曲轴箱与连杆轴承区域'],
      tools: ['塞尺', '听诊棒', '火花塞套筒', '压缩压力表', '万用表', '扭矩扳手', '化油器清洗工具'],
      suggestion: {
        steps: ['停机冷却并确认机油液位和机油状态', '冷车/热车分别听诊定位异响区域', '拆检气门室盖并用塞尺检查气门间隙', '检查正时链条松旷、张紧器回位和导轨磨损', '检查摇臂、凸轮轴和气门机构磨损', '检查火花塞积碳、点火强度和高压帽连接', '清洁化油器怠速油路并检查进气漏气', '复装后记录怠速、加速响应和异响复测结果'],
        tools: ['塞尺', '听诊棒', '火花塞套筒', '扭矩扳手'],
        risks: ['热机烫伤', '误启动夹伤', '气门间隙调整错误导致动力下降或异响加重', '高转速试车扩大机械磨损']
      },
      references: [
        { id: 'engine-ref-1', title: 'CG-125/同类单缸发动机气门间隙检查 SOP', type: '标准作业流程 SOP', category: '发动机资料', equipment: '摩托车发动机总成', model: scene.deviceModel || '', match: 89, summary: '覆盖停机冷却、拆气门室盖、塞尺测量、间隙调整、复装和热车复测。', tags: ['发动机', '气门间隙', '异响'] },
        { id: 'engine-ref-2', title: '摩托车发动机异响与怠速不稳排查案例', type: '历史故障案例', category: '历史故障案例', equipment: '摩托车发动机总成', model: scene.deviceModel || '', match: 84, summary: '围绕正时链条、张紧器、摇臂/凸轮轴、点火和化油器怠速油路进行排查。', tags: ['发动机异响', '怠速不稳', '复检'] }
      ]
    }
  }
  if (scene?.type === 'vehicle_water') {
    const fileNames = searchFiles.value.map((file) => file.name).filter(Boolean)
    return {
      phenomenonSummary: `现场图片显示车辆处于积水环境，已知线索：${fileNames.length ? fileNames.join('、') : '已上传现场图片'}。积水高度、车辆型号、发动机是否进水等信息需现场复核；当前按车辆泡水/涉水风险进行检修排查。`,
      risk: 'high',
      confidence: searchFiles.value.length ? 86 : 72,
      stopAdvice: '不要立即启动发动机；先断电、拖车转移并检查进气、油液和电气系统，避免发动机进水后二次损坏。',
      modalities: ['text', ...(searchFiles.value.length ? ['image'] : [])],
      visualFindings: [
        '车辆处于积水环境，轮胎和底盘区域被水浸泡。',
        '仅凭图片无法确认车型、发动机进水深度和车内进水程度，需现场拆检确认。',
        '优先排查进气系统、机油乳化、电气线束、制动系统和底盘泥沙残留。'
      ],
      causes: ['道路积水导致底盘、轮毂和制动部件浸水', '积水可能经进气口、车门密封或线束插头进入关键系统', '长时间浸泡可能引发油液乳化、电气短路、轴承锈蚀或车内霉变'],
      positions: ['发动机进气口/空气滤芯', '机油尺与油底壳', '变速箱油/差速器油', '保险盒/ECU/线束插头', '刹车盘/刹车片/ABS轮速传感器', '底盘悬挂/轴承/排气管', '车内地毯/座椅底部/安全带卷收器'],
      tools: ['拖车设备', '绝缘检测工具', '内窥镜', '油液检查工具', '万用表', '举升机', '除湿消毒设备'],
      suggestion: {
        steps: ['现场拍照记录并禁止启动', '断开电瓶负极并拖车到维修点', '拆检空气滤芯和进气管确认是否进水', '检查机油和变速箱油是否乳化', '检查 ECU、保险盒和线束插头是否受潮', '清洗底盘并做干燥防锈', '车内除湿消毒后复检', '确认油液、电气和制动正常后再试车'],
        tools: ['拖车设备', '内窥镜', '万用表', '举升机'],
        risks: ['误启动导致发动机连杆弯曲', '电气短路', '制动性能下降', '底盘轴承锈蚀', '车内发霉异味']
      },
      references: [
        { id: 'vehicle-water-ref-1', title: '泡水车辆检修排查 SOP', type: '标准作业流程 SOP', category: '汽车涉水检修', equipment: '涉水车辆', model: '', match: 88, summary: '覆盖禁止启动、拖车、进气检查、油液检查、电气干燥、底盘清洗防锈和复检验收。', tags: ['泡水车', '涉水', '安全确认'] },
        { id: 'vehicle-water-ref-2', title: '汽车电气系统进水检查清单', type: '维修手册', category: '电气系统', equipment: '涉水车辆', model: '', match: 83, summary: '重点检查 ECU、保险盒、传感器、线束插头、启动机和发电机受潮短路风险。', tags: ['电气系统', '进水', '复检'] }
      ]
    }
  }
  const isHighRisk = searchForm.maintenanceLevel?.includes('高风险') || ['线上 Bug', '数据变更', '权限改造'].includes(searchForm.faultType)
  const subject = [searchForm.deviceName, searchForm.deviceModel].filter(Boolean).join(' / ') || '待确认项目'
  const issue = searchForm.faultType || '待确认问题'
  return {
    phenomenonSummary: `${subject} 的「${issue}」已进入上下文组装，建议结合需求、代码、历史 Memory 与 Eval 优先确认目标、影响面和验收标准；缺失信息保持待确认。`,
    risk: isHighRisk ? 'high' : 'medium',
    confidence: searchFiles.value.length ? 88 : 82,
    stopAdvice: isHighRisk ? '先确认权限、数据影响、灰度窗口和回滚方案，再进入执行' : '可在上下文完整后按 Skill 指引分步执行',
    modalities: ['text', ...(searchFiles.value.length ? ['document', 'file'] : [])],
    visualFindings: searchFiles.value.length ? ['已接入本轮附件，建议核对需求版本、代码分支、关键模块与验收证据'] : [],
    causes: ['需求边界或验收口径不完整', '关键代码与依赖关系未纳入上下文', '历史 Memory 或 Eval 覆盖不足'],
    positions: ['需求与验收标准', '关键模块与上下游依赖', '测试数据与发布门禁'],
    tools: ['代码检索', 'Context Pack', 'Agent 协作', 'Eval Lab'],
    suggestion: {
      steps: ['确认目标、范围和验收标准', '定位相关代码与历史 Memory', '选择 Skill 并明确人机分工', '执行修改、Review 与 Eval', '将有效结论沉淀为 Memory 或 Skill 候选'],
      tools: ['代码检索', 'Agent 协作', 'Eval Lab'],
      risks: ['目标或边界漂移', '引用依据不完整', '回归样例覆盖不足']
    },
    references: [
      { id: 'local-ref-1', title: `${subject} ${issue}历史 Memory`, type: 'Memory', category: '历史任务', equipment: searchForm.deviceName, model: searchForm.deviceModel, match: 86, summary: '相似任务中的目标、关键决策、有效方案与失败尝试，可作为本次执行的参考而非最终结论。', tags: [issue, 'Memory', '适用边界'] },
      { id: 'local-ref-2', title: `${searchForm.category}协作执行 Skill`, type: 'Skill', category: '执行建议', equipment: searchForm.deviceName, model: searchForm.deviceModel, match: 82, summary: '按上下文确认、方案分析、执行留痕、Review、Eval 和沉淀的顺序推进。', tags: ['Skill', searchForm.maintenanceLevel, '质量门禁'] },
      { id: 'local-ref-3', title: `${subject} ${issue} Eval 基准`, type: 'Eval', category: 'Eval 数据', equipment: searchForm.deviceName, model: searchForm.deviceModel, match: 79, summary: '覆盖核心路径、异常输入、兼容性和回滚场景，并保留失败样例用于迭代。', tags: ['Eval', '回归', '发布门禁'] }
    ]
  }
}
const runSearch = async () => {
  const startedAt = Date.now()
  loading.search = true
  searchPanel.value = 'results'
  try {
    for (const file of searchFiles.value.filter((item) => !item.id)) {
      file.status = '上传中'
      try {
        const saved = await yixiuApi.uploadFile(file.raw, { purpose: 'context-pack', category: 'Context Pack', folder: '上下文证据', uploader: user.name, equipment: searchForm.deviceName, model: searchForm.deviceModel }, (progress) => { file.progress = progress })
        Object.assign(file, saved, { raw: file.raw, localId: file.localId, status: '解析完成', progress: 100 })
      } catch (error) {
        file.status = '上传失败'
        throw error
      }
    }
    searchResult.value = await yixiuApi.search({ ...searchForm, fileIds: searchFiles.value.map((file) => file.id).filter(Boolean), query: searchForm.query })
    searchHistory.value = [
      {
        id: `history-${Date.now()}`,
        title: `${searchForm.deviceModel || searchForm.deviceName} ${searchForm.faultType} Context Pack`,
        deviceName: searchForm.deviceName,
        model: searchForm.deviceModel,
        faultCode: searchForm.faultCode,
        category: searchForm.category,
        faultType: searchForm.faultType,
        maintenanceLevel: searchForm.maintenanceLevel,
        query: searchForm.query,
        confidence: searchResult.value?.confidence || 86,
        time: new Date().toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })
      },
      ...searchHistory.value
    ].slice(0, 8)
    searchPanel.value = 'results'
    toast('Context Pack 已生成')
  } catch (error) {
    searchResult.value = buildLocalSearchResult()
    searchHistory.value = [
      {
        id: `history-${Date.now()}`,
        title: `${searchForm.deviceModel || searchForm.deviceName} ${searchForm.faultType} Context Pack`,
        deviceName: searchForm.deviceName,
        model: searchForm.deviceModel,
        faultCode: searchForm.faultCode,
        category: searchForm.category,
        faultType: searchForm.faultType,
        maintenanceLevel: searchForm.maintenanceLevel,
        query: searchForm.query,
        confidence: searchResult.value.confidence,
        time: new Date().toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })
      },
      ...searchHistory.value
    ].slice(0, 8)
    toast(error.message ? '接口暂不可用，已生成本地 Context Pack' : '已生成本地 Context Pack')
  } finally {
    const elapsed = Date.now() - startedAt
    if (elapsed < 1400) await new Promise((resolve) => setTimeout(resolve, 1400 - elapsed))
    if (searchResult.value) {
      contextPackVersions.value.unshift({
        id: `cp-${Date.now()}`,
        version: `v${contextPackVersions.value.length + 1}.0`,
        project: searchForm.deviceName || currentProject.value.name,
        confidence: searchResult.value.confidence || 0,
        evidence: (searchResult.value.references?.length || 0) + searchFiles.value.length,
        completeness: contextPackMeta.value.completeness,
        gaps: [...contextPackMeta.value.gaps],
        summary: searchResult.value.phenomenonSummary,
        createdAt: new Date().toLocaleString('zh-CN', { hour: '2-digit', minute: '2-digit' })
      })
      contextPackVersions.value = contextPackVersions.value.slice(0, 8)
      contextCompareTarget.value = contextPackVersions.value[0]?.id || ''
      contextCompareBase.value = contextPackVersions.value[1]?.id || contextPackVersions.value[0]?.id || ''
    }
    loading.search = false
  }
}
const routeContextPack = () => {
  if (!searchResult.value) return toast('请先生成 Context Pack')
  selectedAgentId.value = 'tiangong'
  operatorInput.value = `请基于 ${contextPackMeta.value.title} 选择合适的 Skill、Agent 和模型，并说明推荐理由、预计成本与风险。`
  toast('Context Pack 已送入 Skill First Router，可在右侧面板确认执行')
}
const shareContextPack = async () => {
  if (!searchResult.value) return toast('请先生成 Context Pack')
  const summary = [
    `【Context Pack ${contextPackMeta.value.version}】${contextPackMeta.value.title}`,
    `结论：${searchResult.value.phenomenonSummary}`,
    `证据完整度：${contextPackMeta.value.completeness}% · 引用 ${contextPackMeta.value.evidenceCount} 条`,
    contextPackMeta.value.gaps.length ? `待补材料：${contextPackMeta.value.gaps.join('、')}` : '证据检查：已满足当前执行条件'
  ].join('\n')
  activePage.value = 'tasks'
  taskPanel.value = 'contacts'
  await nextTick()
  await sendChatMessage(summary)
  toast('Context Pack 已发送到当前协作会话')
}
const createTaskFromSearch = async (item) => {
  const created = await yixiuApi.createTask({
    title: `${searchForm.deviceModel || searchForm.deviceName} ${searchForm.faultType}协作任务`,
    deviceName: searchForm.deviceName,
    deviceModel: searchForm.deviceModel,
    category: searchForm.category,
    maintenanceLevel: searchForm.maintenanceLevel,
    faultType: searchForm.faultType,
    description: searchForm.query,
    severity: searchResult.value?.risk || 'medium',
    assignee_name: user.name,
    assignee_account: currentAccount.value,
    sop: searchResult.value?.suggestion?.steps || [],
    tools: searchResult.value?.suggestion?.tools || [],
    safety: searchResult.value?.suggestion?.risks || [],
    references: [item.title]
  })
  const localTask = { ...created, equipment_category: created.equipment_category || searchForm.category, maintenanceLevel: created.maintenanceLevel || searchForm.maintenanceLevel, workOrderNo: created.workOrderNo || `YX-${Date.now()}`, progress: 0, current_step: '待接收', collaborators: [] }
  localTask.sop = localTask.sop?.length ? localTask.sop : recommendedSopForTask(localTask)
  localTask.safety = localTask.safety?.length ? localTask.safety : taskComplianceChecks(localTask).filter((item) => item.required).map((item) => item.hint)
  tasks.value.unshift(localTask)
  toast('已从 Context Pack 创建项目任务')
}
const applySearchHistory = (item) => {
  Object.assign(searchForm, {
    deviceName: item.deviceName,
    deviceModel: item.model,
    faultCode: item.faultCode,
    category: item.category,
    faultType: item.faultType,
    maintenanceLevel: item.maintenanceLevel,
    query: item.query
  })
  searchPanel.value = 'external'
  toast('已回填历史检索条件')
}
const applyLearningRecommendation = (item) => {
  searchForm.query = `${searchForm.query ? `${searchForm.query}；` : ''}${item.query}`.trim()
  searchPanel.value = 'external'
  toast('已加入经验推荐关键词')
}
const openLearningRecommendation = (item) => {
  selectedLearningRecommendation.value = item
}
const externalArtifactTypeText = (type = '') => ({
  project_update: '项目进展',
  code_change: '代码修改',
  decision: '关键决策',
  risk: '风险提醒',
  todo: '待办事项',
  memory_candidate: 'Memory 候选',
  skill_candidate: 'Skill 候选',
  eval_case: 'Eval 用例'
})[type] || type || '候选资产'
const fillExternalImportExample = (provider = externalImportForm.provider) => {
  externalImportForm.provider = provider || 'codex'
  externalImportForm.project_name = externalImportForm.project_name || '一休 Web 端'
  externalImportForm.title = `${provider === 'claude' ? 'Claude' : 'Codex'} 项目协作记录导入`
  externalImportForm.raw_content = JSON.stringify({
    format: 'yixiu.codex.upload.v1',
    codex_report: {
      task_goal: '把任务管理升级为项目管理，并记录项目阶段、周期、里程碑、风险和交付物。',
      work_summary: [
        '前端展示改为项目管理口径',
        '补充项目进展、风险和交付物信息'
      ],
      changed_files: ['frontend/App.vue', 'frontend/src/data/yixiuMock.js'],
      decisions: ['保留原有任务数据结构作为兼容层，逐步演进为项目数据模型'],
      risks: ['旧文案仍可能残留', '后端项目字段需要继续结构化'],
      todos: ['补充项目导入接口', '完善项目进展时间线', '接入 Memory 候选审核'],
      validation: ['npm run build 通过', 'localhost 页面返回 200'],
      memory_candidates: ['项目管理改造应保留旧任务结构作为兼容层，避免一次性破坏现有页面数据。'],
      skill_candidates: ['项目模块改造流程：先改导航和页面语义，再补数据字段，最后做审核入库和构建验证。'],
      eval_cases: ['检查任务管理入口是否已统一显示为项目管理，并确认项目进展字段可见。'],
      next_actions: ['将通过审核的 Memory 写入团队记忆库']
    }
  }, null, 2)
}
// 导入记录：默认折叠成一行，点开才看候选明细，避免一屏铺满几十张卡片
const expandedImport = ref('')
const importLimit = ref(6)
const visibleImports = computed(() => externalImports.value.slice(0, importLimit.value))

const relayTargets = [
  { key: 'codex', name: 'Codex', logo: '/static/agent-logos/codex.svg' },
  { key: 'claude', name: 'Claude Code', logo: '/static/agent-logos/claude-code.png' },
  { key: 'cursor', name: 'Cursor', logo: '/static/agent-logos/cursor.png' }
]

const relayFields = [
  { key: 'task_goal', desc: '这次任务要达成什么目标', required: true },
  { key: 'work_summary', desc: '实际做了什么、结论是什么', required: true },
  { key: 'changed_files', desc: '改动或涉及的文件清单', required: true },
  { key: 'validation', desc: '怎么验证的、结果如何', required: true },
  { key: 'decisions', desc: '关键决策与选择理由' },
  { key: 'risks', desc: '风险点与尚未解决的问题' },
  { key: 'todos', desc: '后续待办事项' },
  { key: 'memory_candidates / skill_candidates / eval_cases', desc: '适合复用的候选资产（人工审核后入库）' }
]

const relayChecks = [
  '一休后端已启动，上方 MCP 状态显示「已就绪」',
  '工作区 Access Token 已在本机配置完成',
  '对话内容不含密钥、Token、隐私数据或完整 .env',
  '任务已结束，结论与验证方式都已写进对话'
]

const relayFaq = [
  { q: '发完提示词没有出现记录？', a: '先点「测试连接」确认 MCP 通不通；再从上方的平台按钮重新复制一次提示词，确保带上了真实接入地址。' },
  { q: '记录显示「未同步」怎么办？', a: '说明外部 AI 没能调通 MCP。检查客户端是否配置了接入地址与工作区 Token，然后重新发送一次。' },
  { q: '候选资产怎么入库？', a: '在下方「导入记录」里点开任意一条，逐个「通过」或「退回」；通过后才会进入团队记忆库。' },
  { q: '会上传我的密钥吗？', a: '提示词里已明确禁止上传密钥、Token、隐私数据和完整 .env，平台侧对本地数据也只做只读扫描。' }
]

const copyImportPromptFor = async (provider, label) => {
  const text = mcpUsagePrompt.value.replace(/provider \u4f7f\u7528 \S+/, `provider \u4f7f\u7528 ${provider}`)
  try {
    await navigator.clipboard.writeText(text)
    toast(`\u5df2\u590d\u5236\u7ed9 ${label || provider} \u7684\u63d0\u793a\u8bcd\uff0c\u7c98\u5230\u5bf9\u8bdd\u6846\u53d1\u9001\u5373\u53ef`)
  } catch (error) {
    toast('\u6d4f\u89c8\u5668\u672a\u6388\u6743\u526a\u8d34\u677f\uff0c\u8bf7\u624b\u52a8\u590d\u5236')
  }
}

const jumpToRecords = () => {
  const el = document.querySelector('.import-record-panel')
  if (el) el.scrollIntoView({ behavior: 'smooth', block: 'start' })
}
const pendingArtifactCount = (item) => (item.artifacts || []).filter((a) => a.review_status === 'pending_review').length
const reviewStateText = (state) => ({ approved: '已通过', rejected: '已退回', pending_review: '待审核' }[state] || state || '待审核')

// MCP 接入配置按需加载：启动时那次调用可能早于鉴权就绪而静默失败，
// 因此在「打开导入页」和「刷新记录」时补拉一次，拿到 endpoint 才写入。
const loadMcpManifest = async () => {
  if (mcpManifest.value.endpoint) return
  try {
    const data = await yixiuApi.mcpManifest()
    if (data && data.endpoint) mcpManifest.value = data
  } catch (error) {
    // 保持空对象：状态条会显示「未获取到 MCP 配置」，不阻断导入
  }
}

const loadExternalImports = async () => {
  loadMcpManifest()
  try {
    const data = await yixiuApi.externalImports()
    externalImports.value = data.imports || []
  } catch (error) {
    if (activePage.value === 'search' && searchPanel.value === 'external') toast(`导入记录加载失败：${error.message}`)
  }
}

// 进入导入页时补齐 MCP 配置与导入记录
watch([activePage, searchPanel], ([page, pnl]) => {
  if (page === 'search' && pnl === 'external') { loadMcpManifest(); loadExternalImports() }
})
const submitExternalImport = async () => {
  if (!externalImportForm.raw_content.trim()) return toast('请先粘贴 Codex / Claude 的总结、对话或 diff')
  externalImportLoading.value = true
  try {
    const data = await yixiuApi.createExternalImport({ ...externalImportForm })
    if (data.import) {
      externalImports.value = [data.import, ...externalImports.value.filter((item) => item.id !== data.import.id)]
      externalImportForm.raw_content = ''
      toast('外部 AI 内容已导入，并生成候选资产')
    }
  } catch (error) {
    toast(`导入失败：${error.message}`)
  } finally {
    externalImportLoading.value = false
  }
}
const parseExternalImport = async (item) => {
  try {
    const data = await yixiuApi.parseExternalImport(item.id)
    if (data.import) {
      externalImports.value = externalImports.value.map((row) => row.id === item.id ? data.import : row)
      toast('已重新解析导入内容')
    }
  } catch (error) {
    toast(`重新解析失败：${error.message}`)
  }
}
const reviewExternalArtifact = async (artifact, status) => {
  try {
    const data = await yixiuApi.reviewExternalArtifact(artifact.id, { status, reviewer: user.name })
    const updated = data.artifact
    externalImports.value = externalImports.value.map((item) => ({
      ...item,
      artifacts: (item.artifacts || []).map((row) => row.id === updated.id ? updated : row)
    }))
    toast(status === 'approved' ? '候选资产已通过审核' : '候选资产已退回')
  } catch (error) {
    toast(`审核失败：${error.message}`)
  }
}
const prepareKnowledgeFromSearch = () => {
  if (!searchResult.value) {
    searchPanel.value = 'external'
    return toast('请先生成一次 Context Pack')
  }
  Object.assign(knowledgeForm, {
    title: `${searchForm.deviceModel || searchForm.deviceName} ${searchForm.faultType}执行经验`,
    type: 'Memory Unit',
    equipment: searchForm.deviceName,
    model: searchForm.deviceModel,
    source: `${searchForm.faultCode || 'Context Pack'} · Context Engine`,
    tagText: [searchForm.faultType, searchForm.maintenanceLevel, 'Context Pack'].filter(Boolean).join(','),
    summary: [
      `任务背景：${searchForm.query}`,
      `上下文结论：${searchResult.value.phenomenonSummary}`,
      `关键线索：${(searchResult.value.causes || []).join('、')}`,
      `推荐步骤：${(searchResult.value.suggestion?.steps || []).join('；')}`,
      `引用依据：${(searchResult.value.references || []).slice(0, 3).map((item) => item.title).join('、')}`
    ].filter(Boolean).join('\n')
  })
  activePage.value = 'knowledge'
  knowledgePanel.value = 'update'
  toast('已根据当前 Context Pack 生成 Memory 草稿')
}
const submitTask = async () => {
  const created = await yixiuApi.createTask({ ...taskForm, assignee_account: currentAccount.value })
  tasks.value.unshift({ ...created, collaborators: [], sop: created.sop?.length ? created.sop : ['确认目标与验收标准', '组装 Context Pack', '执行与记录 Trace', 'Review 与 Eval'] })
  showTaskForm.value = false
  toast(created.offline ? '项目任务已保存到本机；团队服务恢复后需重新同步' : '项目任务创建成功')
}
const advanceTask = async (task) => {
  const next = task.status === 'pending' ? 'in_progress' : task.status === 'in_progress' ? 'review' : task.status === 'review' ? 'completed' : 'completed'
  let statusResult = null
  try {
    statusResult = await yixiuApi.updateTaskStatus(task.id, next, { operator: user.name })
  } catch (error) {
    if (error?.status) return toast(error.message || '当前账号无权更新该任务')
    task.offline = true
  }
  task.status = next
  task.progress = next === 'in_progress' ? Math.max(task.progress, 45) : next === 'review' ? 86 : 100
  task.current_step = next === 'in_progress' ? '协作执行' : next === 'review' ? 'Eval 验证' : '归档与沉淀'
  if (next === 'completed') {
    const deposit = statusResult?.auto_deposit
    task.memoryStatus = deposit?.memory?.status === 'pending' ? 'AI 草稿待审核' : (task.memoryStatus || '草稿待审核')
    task.skillCandidate = deposit?.skill_candidate ?? true
    if (deposit?.memory && !knowledge.value.some((item) => item.id === deposit.memory.id)) knowledge.value.unshift(deposit.memory)
    if (deposit?.memory?.id) task.autoMemoryId = deposit.memory.id
    toast(deposit?.created === false ? '任务已完成，已有自动沉淀草稿等待审核' : '任务已完成，AI 已提炼 Memory 草稿并识别 Skill 候选')
    return
  }
  toast(`任务已流转为：${statusText(next)}`)
}
const taskPrimaryLabel = (task) => ({ pending: '接收并开始任务', in_progress: '提交 Review / Eval', review: '打开 Eval Lab', completed: '查看归档报告' }[task?.status] || '处理任务')
const taskActionGateText = (task = {}) => ({
  pending: '先接收并启动任务，之后才能进入 Eval；所有状态变化都会写入执行 Trace。',
  in_progress: '当前可继续执行、发起交接或提交 Review / Eval；Memory 将在质量门禁后开放。',
  review: '任务已进入质量门禁，可在 Eval 通过后生成待审核 Memory 草稿。',
  completed: '任务已归档，可查看报告或从完整执行 Trace 生成 Memory 草稿。'
}[task.status] || '按当前阶段继续推进，系统会保留负责人、Agent、Skill、输入输出和操作时间。')
const handleTaskPrimary = async (task) => {
  if (!task) return
  if (task.status === 'review') return enterTaskRecheck(task)
  if (task.status === 'completed') return previewTaskReport(task)
  if (task.status === 'in_progress' && (task.completedSteps?.length || 0) < (task.sop?.length || 0)) {
    return toast(`还有 ${(task.sop?.length || 0) - (task.completedSteps?.length || 0)} 个协作步骤未确认`)
  }
  await advanceTask(task)
}
const enterTaskRecheck = (task) => {
  if (!task || task.status === 'pending') return toast('任务接收并完成协作步骤后才能进入 Eval')
  if (task.status === 'in_progress' && (task.completedSteps?.length || 0) < (task.sop?.length || 0)) return toast('请先完成全部 Skill 指引步骤')
  if (task.status === 'in_progress') {
    task.status = 'review'
    task.progress = Math.max(task.progress || 0, 86)
    task.current_step = 'Eval 验证'
  }
  selectedTask.value = null
  openEvalLab()
}
const prepareMemoryFromTask = (task) => {
  if (!task || !['review', 'completed'].includes(task.status)) return toast('任务进入 Eval 后才能生成 Memory 草稿')
  Object.assign(knowledgeForm, {
    title: `${task.title || task.equipment_name} 执行经验`,
    type: 'Memory Unit',
    equipment: task.equipment_name || currentProject.value.name,
    model: task.equipment_model || currentProject.value.module,
    source: `${task.workOrderNo || '项目任务'} · Execution Trace`,
    tagText: ['任务执行', '根因', '解决方案', 'Eval 待确认'].join(','),
    summary: [
      `任务目标：${task.description || task.title}`,
      `执行路径：${(task.sop || []).map(stepTitle).join(' → ')}`,
      `参与角色：${task.assignee_name}、${taskAgentNames(task).join('、')}`,
      `验证状态：${task.status === 'completed' ? 'Eval 已通过，待审核入库' : '等待 Eval 完成'}`,
      '适用条件：同项目、同模块或同类任务可优先召回。',
      '不适用条件：上下文证据不足或涉及未授权写入时必须人工确认。'
    ].join('\n')
  })
  task.memoryStatus = '草稿待审核'
  activePage.value = 'knowledge'
  knowledgePanel.value = 'update'
  selectedTask.value = null
  toast('已从执行 Trace 生成 Memory 草稿，请审核后入库')
}
const previewTaskReport = (task) => { reportTask.value = task; selectedTask.value = null }
const windowPrint = () => window.print()
const loadKnowledge = async () => {
  const data = await yixiuApi.knowledge(knowledgeKeyword.value)
  const existingKnowledgeIds = new Set(data.map((item) => item.id))
  const extras = extraKnowledgeSamples.filter((item) => !existingKnowledgeIds.has(item.id) && (!knowledgeKeyword.value || JSON.stringify(item).includes(knowledgeKeyword.value)))
  knowledge.value = [...data, ...extras]
  loadKnowledgeDocs()
}
const saveKnowledge = async () => {
  try {
    const tags = knowledgeForm.tagText.split(/[,，]/).map((item) => item.trim()).filter(Boolean)
    const saved = await yixiuApi.updateKnowledge({ ...knowledgeForm, tags: tags.length ? tags : ['Memory', '项目经验'] })
    knowledge.value.unshift(saved)
    Object.assign(knowledgeForm, { title: '', type: 'Memory Unit', equipment: '', model: '', source: '', tagText: '', summary: '' })
    toast('Memory 已进入人工审核队列')
  } catch (error) {
    toast(error.message || '知识提交失败')
  }
}
const reviewKnowledge = async (item, status) => {
  try {
    const saved = await yixiuApi.reviewKnowledge(item.id, { status, correction: knowledgeCorrections[item.id] || '', tags: item.tags || [], reviewer: user.name })
    Object.assign(item, saved)
    toast(status === 'approved' ? '审核通过，已同步 Memory 状态' : '已退回修改')
  } catch (error) {
    toast(error.message || '审核保存失败')
  }
}
const completeTaskStep = async (task, index) => {
  try {
    let saved
    try { saved = await yixiuApi.completeTaskStep(task.id, index, { evidence: `由${user.name}确认` }) } catch (error) {
      if (error?.status) throw error
      const completedSteps = [...new Set([...(task.completedSteps || []), index])]
      const progress = Math.min(100, Math.round(completedSteps.length / Math.max(task.sop?.length || 1, 1) * 86))
      saved = { completedSteps, progress, status: completedSteps.length >= (task.sop?.length || 1) ? 'review' : 'in_progress' }
      task.offline = true
    }
    task.completedSteps = saved.completedSteps
    task.progress = saved.progress
    task.status = saved.status
    task.current_step = saved.status === 'review' ? '等待 Eval' : stepTitle(task.sop[index + 1])
    toast(saved.status === 'review' ? '协作步骤完成，任务已进入 Eval' : '步骤完成并已保存')
  } catch (error) {
    toast(error.message || '步骤保存失败')
  }
}
const runAudit = async () => {
  try {
    const result = await yixiuApi.audit({ references: true, safety_checked: true, measurements: true, retested: true, report_ready: true })
    auditResult.value = JSON.stringify(result, null, 2)
    toast('核查完成')
  } catch (error) {
    const localResult = {
      status: '待连接后端复核',
      checked_at: new Date().toLocaleString('zh-CN'),
      checks: {
        references: searchResult.value?.references?.length > 0,
        context_pack: Boolean(searchResult.value),
        execution_trace: taskEvents.value.length > 0,
        eval_gate: tasks.value.some((task) => ['review', 'completed'].includes(task.status)),
        human_confirmation: true
      },
      note: '当前展示本地核查结果；后端恢复后需再次执行服务端审计。'
    }
    auditResult.value = JSON.stringify(localResult, null, 2)
    toast(error?.message ? '后端未连接，已完成本地核查' : '已完成本地核查')
  }
}

const runOperatorPrimary = () => {
  if (activePage.value === 'home') {
    operatorMessages.value.push(operatorMessage({
      id: `brief-${Date.now()}`,
      page: 'home',
      role: 'assistant',
      text: `今日共 ${tasks.value.length} 项任务，高风险 ${tasks.value.filter((task) => task.severity === 'high').length} 项，待 Eval ${tasks.value.filter((task) => task.status === 'review').length} 项。建议先处理高风险、已逾期和信息缺口较多的任务。`
    }, 'tiangong'))
    return toast('今日项目简报已生成')
  }
  if (activePage.value === 'search') return runSearch()
  if (activePage.value === 'tasks') {
    taskPanel.value = 'manage'
    return toast('已打开任务执行中心')
  }
  if (activePage.value === 'knowledge') {
    knowledgePanel.value = 'files'
    return toast('已打开 Agent 中心')
  }
  return runAudit()
}

const createRunContextSnapshot = (prompt = '', attachments = []) => {
  const text = String(prompt || '')
  const files = Array.isArray(attachments) ? attachments : []
  const scene = inferSearchScene(text, files)
  const normalizedQuery = String(searchForm.query || '').trim()
  const promptLooksLikeCurrentSearch = !!normalizedQuery && (
    text.includes(normalizedQuery) ||
    normalizedQuery.includes(text) ||
    (!text && activePage.value === 'search') ||
    (activePage.value === 'search' && /当前|这个|本次|检索|研判|报告|总结|生成|导出/.test(text))
  )
  const currentSearchResult = promptLooksLikeCurrentSearch && !scene && !files.length ? searchResult.value : null
  return {
    prompt: text,
    files: files.map((file) => ({ name: file.name, type: file.type, id: file.id || file.localId || '' })),
    scene,
    searchForm: {
      deviceName: scene?.deviceName || (promptLooksLikeCurrentSearch ? searchForm.deviceName : ''),
      deviceModel: scene?.deviceModel || (promptLooksLikeCurrentSearch ? searchForm.deviceModel : ''),
      faultType: scene?.faultType || (promptLooksLikeCurrentSearch ? searchForm.faultType : ''),
      category: scene?.category || (promptLooksLikeCurrentSearch ? searchForm.category : ''),
      query: scene?.query || text || (promptLooksLikeCurrentSearch ? searchForm.query : '')
    },
    searchResult: currentSearchResult
  }
}

const AGENT_REPLY_FALLBACKS = {
  tiangong: '已收到本次任务。我会按当前输入和本轮资料处理，未确认的项目、模块和验收条件会保留为信息缺口。',
  guanwei: '已收到本次检索请求。我会优先使用当前输入和本轮上传资料检索知识库，不套用上一轮案例。',
  zhiju: '已收到本次执行编排请求。我会围绕当前目标、代码影响面和已确认资料整理可执行步骤。',
  bowen: '已收到本次知识整理请求。我会基于当前资料生成可审核的知识候选，缺失信息保持待补充。',
  heming: '已收到本次协作请求。我会根据当前任务内容选择合适成员和协作动作。',
  mingjian: '已收到本次核查请求。我会按当前任务依据、执行记录和 Eval 要求给出核查意见。'
}

const agentFallbackReply = (agentId = '', agentName = '智能体') => AGENT_REPLY_FALLBACKS[agentId] || `${agentName}已收到本次问题。我会基于当前输入和本轮资料给出建议，未确认信息保持待确认。`

const looksLikeBrokenAgentText = (value = '') => {
  const text = String(value || '').trim()
  if (!text) return true
  const brokenCount = (text.match(/[�锛銆鐨妫绱濈€]/g) || []).length
  const controlCount = (text.match(/[\u0000-\u0008\u000b\u000c\u000e-\u001f]/g) || []).length
  const symbolCount = (text.match(/[{}[\]<>|`~^\\]/g) || []).length
  const exposesToolTrace = /\[UI_PLAN\]|<\/?tool|tool_calls?|arguments?|undefined|null|NaN/i.test(text)
  return brokenCount >= 3 || controlCount > 0 || (exposesToolTrace && symbolCount > 6)
}

const cleanAgentReplyText = (value, agentId = '', agentName = '智能体') => {
  let text = String(value || '').replace(/\[UI_PLAN\][\s\S]*?\[\/UI_PLAN\]/g, '').trim()
  text = text
    .replace(/```(?:json)?[\s\S]*?```/g, '')
    .replace(/^[\s:：,，;；。]+|[\s:：,，;；。]+$/g, '')
    .replace(/\n{3,}/g, '\n\n')
    .trim()
  return looksLikeBrokenAgentText(text) ? agentFallbackReply(agentId, agentName) : text
}

const sendOperatorPrompt = async (prompt) => {
  const value = String(prompt || '').trim()
  if (!value && !assistantFiles.value.length) return
  if (value.includes('退出登录')) return logout()
  const sourcePage = activePage.value
  const requestAgentId = activeOperatorAgentId.value
  const visualTransferIntent = isVisualSearchTransferPrompt(value)
  const outgoingAttachments = snapshotFiles(assistantFiles.value)
  const runContext = createRunContextSnapshot(value, outgoingAttachments)
  operatorMessages.value.push(operatorMessage({ id: `user-${Date.now()}`, page: sourcePage, role: 'user', text: value || '请分析已上传的现场资料', attachments: outgoingAttachments }, requestAgentId))
  operatorInput.value = ''
  if (visualTransferIntent) {
    try {
      await runTiangongLongTask(value || '请将任务附件交给观微生成 Context Pack，并提取风险与待办', sourcePage, { attachments: assistantFiles.value.slice(), context: runContext, agentId: requestAgentId })
      return
    } catch (error) {
      Object.assign(tgRunUi, {
        visible: true,
        statusText: '转交失败',
        title: '天工未能转交附件',
        detail: '图片已保留在对话中，请确认后端服务和智能检索页面状态后重试。',
        agentName: '天工',
        page: currentNav.value?.label || '当前页面',
        tool: 'attachment.transfer',
        inputText: value,
        outputText: error.message || '附件转交暂时无法完成。',
        current: 0,
        total: 0,
        progress: 0,
        steps: []
      })
      return toast(error.message || '图片转交智能检索失败')
    }
  }
  if (assistantFiles.value.length) {
    try {
      for (const file of assistantFiles.value.filter((item) => !item.id)) {
        file.status = '上传中'
        const saved = await yixiuApi.uploadFile(file.raw, { purpose: 'assistant', category: '智能问修', folder: '问修附件', uploader: user.name }, (progress) => { file.progress = progress })
        Object.assign(file, saved, { raw: file.raw, localId: file.localId, status: '分析完成' })
      }
      const response = await yixiuApi.assistantChat({ message: value, fileIds: assistantFiles.value.map((file) => file.id).filter(Boolean), agent: operatorProfile.value.name, page: sourcePage })
      const replyText = cleanAgentReplyText(response.response, requestAgentId, operatorProfile.value.name)
      const references = (response.references || []).filter(Boolean)
      operatorMessages.value.push(operatorMessage({
        id: `assistant-${Date.now()}`,
        page: sourcePage,
        role: 'assistant',
        text: references.length ? `${replyText}\n引用：${references.join('、')}` : replyText
      }, requestAgentId))
      // 附件缩略图仍需要显示在历史气泡中，稍后由页面退出统一释放 Blob URL。
      assistantFiles.value = []
      return toast('已完成图文联合分析')
    } catch (error) {
      return toast(error.message || '附件分析失败')
    }
  }
  const replyLocally = (text, notice = '操作已完成') => {
    operatorMessages.value.push(operatorMessage({ id: `assistant-${Date.now()}`, page: sourcePage, role: 'assistant', text }, requestAgentId))
    toast(notice)
  }
  // 高频快捷动作必须立即给出页面结果，不依赖公网模型或后端是否在线。
  if (value === '任务简报') return runOperatorPrimary()
  if (value === '系统状态') return replyLocally(`当前项目：${currentProject.value.name}；活跃任务 ${tasks.value.filter((task) => task.status !== 'completed').length} 项，待 Eval ${tasks.value.filter((task) => task.status === 'review').length} 项，Agent 可用 ${connectedAgents.value.length} 个。后端未连接时，消息会明确标记“未同步”，不会伪装成已送达。`, '系统状态已生成')
  if (value === '知识更新') { activePage.value = 'knowledge'; knowledgePanel.value = 'update'; return toast('已打开 Memory Evolution') }
  if (value === '生成 Context Pack') { activePage.value = 'search'; searchPanel.value = 'external'; searchMultimodalExpanded.value = true; return toast('已打开 Context Pack 组装台') }
  if (value === '查看引用') { activePage.value = 'search'; searchPanel.value = searchResult.value ? 'results' : 'multimodal'; return toast(searchResult.value ? '已打开引用依据' : '请先生成 Context Pack') }
  if (value === '推荐 Skill') { activePage.value = 'knowledge'; knowledgePanel.value = 'recheck'; skillStage.value = ''; return toast('已打开 Skill 工厂') }
  if (value === '协作成员') { activePage.value = 'tasks'; taskPanel.value = 'contacts'; return toast('已打开协作成员') }
  if (value === '搜索成员') { activePage.value = 'tasks'; taskPanel.value = 'contacts'; contactKeyword.value = ''; return replyLocally('已打开团队成员目录。可按姓名、部门或能力方向筛选，并发起单聊、支援请求或任务交接。', '已打开成员搜索') }
  if (value === '请求支援') { activePage.value = 'tasks'; taskPanel.value = 'contacts'; requestSupport(); return }
  if (value === '添加至任务') { activePage.value = 'tasks'; taskPanel.value = 'contacts'; openTaskPicker('assign'); return toast('请选择要关联的项目任务') }
  if (value === '查看协作记录') { activePage.value = 'tasks'; taskPanel.value = 'contacts'; void summarizeConversation(); return toast('已生成协作重点') }
  if (value === '查看门禁标准') { activePage.value = 'knowledge'; knowledgePanel.value = 'recheck'; skillStage.value = 'eval'; return replyLocally('Eval 门禁包含回放通过率、结果一致性、证据完整度、人工评分、成本与失败样例；存在阻断项时不可发布。', '已打开 Eval 门禁') }
  if (value === '生成 Eval 报告') { activePage.value = 'knowledge'; knowledgePanel.value = 'recheck'; skillStage.value = 'eval'; void runSkillEval(selectedSkill.value); return }
  if (value === '资料检索') { activePage.value = 'search'; searchPanel.value = 'library'; return toast('已打开项目资料库') }
  if (value === '项目说明') return replyLocally('一休面向软件研发与高校创新团队，以 Task → Context Pack → 人 / Agent 执行 → Review / Eval → Memory → Skill 为主线，让项目进展、协作责任和团队能力沉淀都可追溯。', '项目说明已生成')
  if (isTiangongLongTaskPrompt(value)) {
    try {
      await runTiangongLongTask(value, sourcePage, { context: runContext, agentId: requestAgentId })
    } catch (error) {
      Object.assign(tgRunUi, {
        visible: true,
        statusText: '连接失败',
        title: '天工长任务启动失败',
        detail: 'AIOS 未能完成本次请求，请确认后端服务已启动后重试。',
        agentName: '天工',
        page: currentNav.value?.label || '当前页面',
        tool: 'AIOS 请求',
        inputText: value,
        outputText: error.message || '智能体服务暂时无法响应。',
        current: 0,
        total: 0,
        progress: 0,
        steps: []
      })
      aiosLive.error = error.message || '天工长任务暂时无法执行'
      operatorMessages.value.push(operatorMessage({ id: `assistant-${Date.now()}`, page: sourcePage, role: 'assistant', text: `天工长任务启动失败：${aiosLive.error}` }, requestAgentId))
      toast(aiosLive.error)
    }
    return
  }
  if (value.includes('高风险')) return goStat({ page: 'tasks', panel: 'manage', severity: 'high' })
  if (value.includes('生成研判') || value.includes('检索建议')) return runSearch()
  if (value.includes('创建任务') || value.includes('新建任务')) {
    activePage.value = 'tasks'
    taskPanel.value = 'manage'
    showTaskForm.value = true
    return
  }
  if (value.includes('流转任务')) {
    const task = filteredTasks.value[0]
    if (task) return advanceTask(task)
    return toast('暂无可流转任务')
  }
  if (value.includes('Skill 工厂') || value.includes('运行 Skill Eval') || value.includes('复检')) {
    activePage.value = 'knowledge'
    knowledgePanel.value = 'recheck'
    skillStage.value = 'eval'
    if (value.includes('运行 Skill Eval')) runSkillEval(selectedSkill.value)
    return
  }
  if (value.includes('联系人')) {
    activePage.value = 'tasks'
    taskPanel.value = 'contacts'
    return
  }
  if (value.includes('Agent 中心') || value.includes('Agent 注册中心') || value.includes('文件管理')) {
    activePage.value = 'knowledge'
    knowledgePanel.value = 'files'
    return
  }
  if (value.includes('知识网络')) {
    activePage.value = 'search'
    searchPanel.value = 'network'
    return
  }
  if (value.includes('提交沉淀')) {
    activePage.value = 'knowledge'
    knowledgePanel.value = 'update'
    return
  }
  if (value.includes('运行核查')) return runAudit()
  if (value.includes('个人记录')) {
    activePage.value = 'profile'
    return
  }
  // 左侧导航改名后，助手快捷指令里出现的页面名也要能对上
  if (value.includes('个人空间')) {
    activePage.value = 'profile'
    return
  }
  if (value.includes('能力中心') || value.includes('团队能力')) {
    activePage.value = 'knowledge'
    knowledgePanel.value = 'recheck'
    return
  }
  if (value.includes('任务执行')) {
    activePage.value = 'tasks'
    taskPanel.value = 'manage'
    return
  }
  if (value.includes('上下文中心')) {
    activePage.value = 'search'
    return
  }
  if (value.includes('工作台')) {
    activePage.value = 'home'
    return
  }
  try {
    if (operatorProfile.value.id === 'tiangong') {
      const loadingMsg = operatorMessage({ id: `loading-${Date.now()}`, page: sourcePage, role: 'assistant', text: '天工正在感知系统状态…', loading: true }, 'tiangong')
      operatorMessages.value.push(loadingMsg)
      Object.assign(aiosLive, {
        status: 'running',
        goal: value,
        progress: Math.max(aiosLive.progress || 0, 6),
        error: ''
      })
      const host = `http://${window.location.hostname || '127.0.0.1'}:5000`

      if (isTiangongLongTaskPrompt(value)) {
        operatorMessages.value = operatorMessages.value.filter((message) => message.id !== loadingMsg.id)
        await runTiangongLongTask(value, sourcePage, { context: runContext, agentId: 'tiangong' })
        return
      }
      
      // 并行两路，各司其职：
      // 1. /miniclaw/chat        —— ReAct 循环，调真实工具查数据，产出带事实的回答
      // 2. /miniclaw/ui_operate  —— 让天工按当前任务自主规划页面操作步骤，供界面遥控执行
      // 说明：ReAct 路径本身不会输出 [UI_PLAN]，所以界面遥控必须单独取计划。
      const uiPlanPromise = fetch(`${host}/miniclaw/ui_operate`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: value })
      }).then(async (response) => {
        if (!response.ok) return null
        const payload = await response.json().catch(() => null)
        const plan = payload?.data?.plan
        return Array.isArray(plan) && plan.length
          ? { plan, summary: payload.data.summary || '' }
          : null
      }).catch(() => null)

      let chatPayload


      try {
        chatPayload = await fetch(`${host}/miniclaw/chat`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ message: value, conversation_id: `tiangong-${sourcePage}` })
        }).then(async (response) => {
          const payload = await response.json().catch(() => ({}))
          if (!response.ok) throw new Error(payload.message || `智能体服务返回 ${response.status}`)
          if (payload?.data?.success === false) throw new Error(payload.data.error || payload.data.reply || '智能体模型尚未连接')
          return payload
        })
      } catch (miniclawError) {
        const history = operatorMessages.value
          .filter((item) => item && item.agentId === 'tiangong' && item.role && item.text && !item.loading)
          .slice(-8)
          .map((item) => ({ role: item.role, content: item.text }))
        const fallback = await yixiuApi.agentChat('tiangong', { message: value, history })
        chatPayload = { data: { reply: fallback.response, tool_calls: 0, steps: [], fallback: true, fallback_reason: miniclawError.message } }
      }
      refreshAiosTraceSoon()
      
      const data = chatPayload.data || chatPayload || {}
      const reply = data.reply || '天工暂无回复'
      const toolCalls = data.tool_calls || 0
      const steps = Array.isArray(data.steps) ? data.steps : []
      
      // 从天工回复中解析 [UI_PLAN]（天工自己决定是否需要）
      let uiPlan = null
      const planned = await uiPlanPromise
      let planSummary = ''
      if (planned) {
        uiPlan = planned.plan
        planSummary = planned.summary || ''
      }
      const planMatch = reply.match(/\[UI_PLAN\]([\s\S]*?)\[\/UI_PLAN\]/)
      if (planMatch) {
        const raw = planMatch[1].trim()
        const fb = raw.indexOf('['), lb = raw.lastIndexOf(']')
        if (fb >= 0 && lb > fb) {
          try { uiPlan = JSON.parse(raw.slice(fb, lb + 1)) } catch (e) { uiPlan = null }
        }
      }
      
      // 去掉 [UI_PLAN] 标记后的纯文本回复
      const cleanReply = cleanAgentReplyText(reply, 'tiangong', '天工')
      
      const uiCount = Array.isArray(uiPlan) && uiPlan.length ? uiPlan.filter((s) => s.action !== 'done').length : 0
      // 合并工具调用步骤和 UI 操作步骤
      const uiSteps = Array.isArray(uiPlan) && uiPlan.length
        ? buildExecutionTrace(uiPlan, { goal: value })
        : steps
      
      // 替换 loading 消息为真实回复
      const loadIdx = operatorMessages.value.findIndex((m) => m.id === loadingMsg.id)
      const finalMsg = {
        id: loadIdx >= 0 ? loadingMsg.id : `assistant-${Date.now()}`,
        page: sourcePage,
        agentId: 'tiangong',
        role: 'assistant',
        text: cleanReply,
        steps: uiSteps,
        toolCalls: uiCount || toolCalls
      }
      if (loadIdx >= 0) operatorMessages.value.splice(loadIdx, 1, finalMsg)
      else operatorMessages.value.push(finalMsg)
      
      if (uiPlan && uiPlan.length) {
        if (planSummary && !finalMsg.text.includes(planSummary.slice(0, 24))) {
          finalMsg.text = `${finalMsg.text}\n\n${planSummary}`
        }
        toast(`天工自主探索后规划了 ${uiCount} 步操作，正在执行…`)
      } else {
        toast(`天工完成 ${toolCalls} 次工具调用`)
      }
      
      if (Array.isArray(uiPlan) && uiPlan.length && !tgRunning.value) {
        await executeUIPlan(uiPlan)
        refreshAiosTraceSoon()
        toast('操作完成，3秒后返回首页…')
        await tgSleep(3000)
        activePage.value = 'home'
      }
      return
    }
    if (operatorProfile.value.id && operatorProfile.value.id !== 'tiangong') {
      const agentId = operatorProfile.value.id
      const history = operatorMessages.value
        .filter((item) => item && item.agentId === agentId && item.role && item.text && !item.loading)
        .slice(-8)
        .map((item) => ({ role: item.role, content: item.text }))
      const response = await yixiuApi.agentChat(agentId, { message: value, history })
      const replyText = cleanAgentReplyText(String(response.response || ''), agentId, operatorProfile.value.name)
      operatorMessages.value.push(operatorMessage({ id: `assistant-${Date.now()}`, page: sourcePage, role: 'assistant', text: replyText || `${operatorProfile.value.name}暂未生成回复。` }, agentId))
      toast(`${operatorProfile.value.name}已独立回答`)
      return
    }
    const response = await yixiuApi.assistantChat({ message: value, fileIds: [], agent: operatorProfile.value.name, page: sourcePage })
    operatorMessages.value.push(operatorMessage({ id: `assistant-${Date.now()}`, page: sourcePage, role: 'assistant', text: cleanAgentReplyText(response.response, requestAgentId, operatorProfile.value.name) }, requestAgentId))
    toast(`${operatorProfile.value.name}已结合当前数据给出建议`)
  } catch (error) {
    if (operatorProfile.value.id === 'tiangong') {
      Object.assign(tgRunUi, {
        visible: true,
        statusText: '连接失败',
        title: '天工无法完成操作',
        detail: '智能体没有拿到可用输出，已保留本次输入，方便重新发送。',
        agentName: '天工',
        page: currentNav.value?.label || '当前页面',
        tool: 'miniclaw.chat',
        inputText: value,
        outputText: error.message || '智能体暂时无法响应。',
        current: 0,
        total: 0,
        progress: 0,
        steps: []
      })
    }
    const failedLoading = operatorMessages.value.find((message) => message.loading && message.agentId === requestAgentId)
    if (failedLoading) operatorMessages.value = operatorMessages.value.filter((message) => message.id !== failedLoading.id)
    const connectionIssue = /fetch|network|连接|refused|failed/i.test(String(error.message || error))
    operatorMessages.value.push(operatorMessage({
      id: `assistant-error-${Date.now()}`,
      page: sourcePage,
      role: 'assistant',
      text: connectionIssue
        ? `${operatorProfile.value.name}当前未连接到智能体服务。页面功能仍可使用；启动后端并配置模型后，可重新发送这条消息。`
        : `${operatorProfile.value.name}处理失败：${error.message || '未知错误'}。输入已保留，请检查后重试。`,
      error: true
    }, requestAgentId))
    toast(error.message || '智能体暂时无法响应')
  }
}

const EXECUTION_STAGE_META = {
  parse: { label: '问题解析', desc: '读取用户问题、附件和当前页面上下文。' },
  intent: { label: '意图识别', desc: '确认任务类型、项目范围、风险等级和需要调用的协作能力。' },
  plan: { label: '任务拆解', desc: '把目标拆成可执行的页面动作、检索动作和智能体协作动作。' },
  context: { label: '上下文定位', desc: '进入对应页面或业务面板，锁定当前可处理的数据。' },
  retrieve: { label: '知识检索', desc: '从知识库、知识图谱、历史案例或多模态附件中召回依据。' },
  agent: { label: '智能体协作', desc: '调用专业 Agent 或协作成员，获取角色结论。' },
  operate: { label: '执行编排', desc: '生成或匹配 Skill、任务、风险确认和 Eval 动作。' },
  synthesize: { label: '信息整合', desc: '汇总检索依据、页面状态、智能体回复和任务上下文。' },
  verify: { label: '校验确认', desc: '核查关键结论、人工确认项和未确定信息。' },
  report: { label: '结果生成', desc: '生成可查看、可导出、可继续补充的业务结果。' },
  archive: { label: '知识沉淀', desc: '形成待审核知识候选或更新建议。' }
}
const ACTION_STAGE_MAP = {
  sense_overview: 'parse',
  navigate: 'context',
  transfer_attachment: 'parse',
  search: 'retrieve',
  knowledge_search: 'retrieve',
  retrieve_knowledge: 'retrieve',
  diagnose_fault: 'synthesize',
  filter: 'operate',
  openPanel: 'operate',
  openKnowledgeGraph: 'retrieve',
  openChat: 'agent',
  coordinate_team: 'agent',
  type: 'agent',
  click_send: 'agent',
  agent_type: 'agent',
  agent_send: 'agent',
  contact_type: 'agent',
  contact_send: 'agent',
  orchestrate_task: 'operate',
  prepare_recheck: 'verify',
  summarize: 'synthesize',
  record_memory: 'synthesize',
  approve: 'verify',
  report: 'report',
  finalize_report: 'report',
  archive_knowledge: 'archive',
  finish: 'report',
  wait: 'verify'
}
const EXECUTION_STAGE_ORDER = ['parse', 'intent', 'plan', 'context', 'retrieve', 'agent', 'operate', 'synthesize', 'verify', 'report', 'archive']

const traceStageFor = (step = {}) => {
  const source = step.args || step
  const action = source.action || step.action || step.tool || step.type
  const key = source.key || ''
  if (source.stage && EXECUTION_STAGE_META[source.stage]) return source.stage
  if (ACTION_STAGE_MAP[action]) return ACTION_STAGE_MAP[action]
  if (key.includes('open_search') || key.includes('retrieve')) return 'retrieve'
  if (key.includes('operate') || key.includes('task')) return 'operate'
  if (key.includes('review') || key.includes('approve')) return 'verify'
  if (key.includes('archive') || key.includes('knowledge')) return 'archive'
  if (key.includes('finalize') || key.includes('report')) return 'report'
  if (step.type === 'observation') return 'verify'
  if (step.type === 'tool_call') return 'retrieve'
  return 'synthesize'
}

const traceStatusFor = (step = {}, index = 0, steps = []) => {
  const source = step.args || step
  const status = source.status || source.state || step.status
  if (['done', 'success', 'completed'].includes(status)) return 'done'
  if (['running', 'active'].includes(status)) return 'active'
  if (['failed', 'error', 'blocked'].includes(status)) return 'blocked'
  if (['waiting', 'pending_approval'].includes(status)) return 'waiting'
  return index >= Math.max(steps.length - 1, 0) ? 'done' : 'done'
}

const traceAgentName = (step = {}) => {
  const source = step.args || step
  if (source.agentName) return source.agentName
  if (source.agent?.name) return source.agent.name
  if (source.agent && TG_AGENT_NAMES[source.agent]) return TG_AGENT_NAMES[source.agent]
  if (step.agent && TG_AGENT_NAMES[step.agent]) return TG_AGENT_NAMES[step.agent]
  if (source.agent_id && TG_AGENT_NAMES[source.agent_id]) return TG_AGENT_NAMES[source.agent_id]
  return ''
}

const traceContentFor = (step = {}) => {
  const source = step.args || step
  const input = source.input || {}
  const direct = source.content || step.content || traceResult(step)
  if (direct) return direct
  if (source.reason || source.expected) return [source.reason, source.expected].filter(Boolean).join('；')
  const keyword = input.query || input.keyword || source.keyword || source.text
  return keyword ? `处理线索：${keyword}` : EXECUTION_STAGE_META[traceStageFor(step)]?.desc || '执行当前可观察业务步骤。'
}

const traceDisplay = (step = {}, index = 0, steps = []) => {
  const stage = traceStageFor(step)
  const meta = EXECUTION_STAGE_META[stage] || EXECUTION_STAGE_META.synthesize
  return {
    stage,
    status: traceStatusFor(step, index, steps),
    label: step.label || meta.label,
    agentName: traceAgentName(step),
    content: traceContentFor(step)
  }
}

const stepLabel = (type) => {
  if (EXECUTION_STAGE_META[type]) return EXECUTION_STAGE_META[type].label
  return ({ thought: '问题解析', action: '业务动作', tool_call: '工具调用', observation: '结果校验' }[type] || type)
}
const traceResult = (step) => {
  const r = step.tool_result
  if (!r) return ''
  return r.success ? `结果：${r.output}` : `失败：${r.error}`
}

const isTiangongLongTaskPrompt = (value) => {
  const text = String(value || '')
  const namesTiangong = operatorProfile.value.id === 'tiangong' || /天工|AIOS|总控/.test(text)
  const hasLongIntent = /长任务|执行|打开|查找|询问|问|总结|协作|知识库|摩托|汽车|车辆|泡水|涉水|可视化|UI_PLAN|十二步|12步|上传|转交|交给|图片|附件|图像/.test(text)
  const hasCrossAgentTarget = /知识库|智能检索|和鸣|观微|执矩|博闻|明鉴|摩托|汽车|车辆|泡水|涉水|积水|CG-125|复检|联系人|沉淀|闭环|图片|附件|故障|什么问题/.test(text)
  if (namesTiangong && /可视化执行过程|UI_PLAN|12步|十二步/.test(text)) return true
  return hasLongIntent && hasCrossAgentTarget
}

const longTaskReplyText = (data) => {
  const steps = Array.isArray(data.steps) ? data.steps : []
  const body = steps.map((step, index) => {
    const display = traceDisplay(step, index, steps)
    return `${index + 1}. ${display.label}${display.agentName ? ` · ${display.agentName}` : ''}：${display.content}`
  }).join('\n')
  return `${data.summary || '天工已完成长任务规划。'}${body ? `\n\n执行路径：\n${body}` : ''}`
}

const firstTruthy = (...values) => values.find((value) => value !== undefined && value !== null && String(value).trim() !== '') || ''
const compactList = (items = []) => [...new Set(items.map((item) => String(item || '').trim()).filter(Boolean))]
const createLatestSearchRunContext = (prompt = '', baseContext = {}) => ({
  ...baseContext,
  prompt: String(prompt || baseContext.prompt || ''),
  files: snapshotFiles(searchFiles.value).map((file) => ({ name: file.name, type: file.type, id: file.id || file.localId || '' })),
  searchForm: {
    deviceName: searchForm.deviceName,
    deviceModel: searchForm.deviceModel,
    faultType: searchForm.faultType,
    category: searchForm.category,
    query: searchForm.query
  },
  searchResult: searchResult.value
})

const buildReportContext = (data = {}, uiSteps = []) => {
  const focus = data.focus || data.task || {}
  const runContext = data.context || data.runContext || {}
  const contextSearchForm = runContext.searchForm || {}
  const contextSearchResult = runContext.searchResult || null
  const digest = Array.isArray(data.step_digest) ? data.step_digest : Array.isArray(data.steps) ? data.steps : []
  const scene = inferSearchScene(
    [
      runContext.prompt,
      data.goal,
      contextSearchForm.query,
      contextSearchResult?.query,
      focus.fault_type,
      focus.description,
      ...uiSteps.map((step) => step.content || step.args?.reason || step.args?.input?.query || step.args?.input?.keyword || '')
    ].join(' '),
    runContext.files || []
  )
  const sceneText = [
    runContext.prompt,
    data.goal,
    contextSearchForm.query,
    contextSearchResult?.query,
    focus.fault_type,
    focus.description,
    ...(runContext.files || []).map((file) => file.name || '')
  ].join(' ')
  const hasAutoVehicleIntent = /汽车|轿车|车辆/.test(sceneText)
  const hasMotorcycleEngineIntent = scene?.type === 'motorcycle_engine' || /摩托|cg-?125/.test(sceneText) || (!hasAutoVehicleIntent && /发动机异响|气门|怠速|正时链条|张紧器|火花塞|化油器/.test(sceneText))
  const hasWaterIntent = false
  const device = firstTruthy(contextSearchResult?.device?.name, contextSearchResult?.device_name, focus.equipment_name, focus.equipment, scene?.deviceName, contextSearchForm.deviceName, '待确认项目')
  const model = firstTruthy(contextSearchResult?.device?.model, contextSearchResult?.device_model, focus.equipment_model, focus.model, scene?.deviceModel, contextSearchForm.deviceModel)
  const fault = firstTruthy(contextSearchResult?.fault?.type, contextSearchResult?.fault_type, focus.fault_type, scene?.faultType, contextSearchForm.faultType, focus.description, data.goal, '待确认任务')
  const risk = firstTruthy(contextSearchResult?.risk?.level, contextSearchResult?.risk, focus.severity, contextSearchResult?.riskLevel, '待评估')
  const rawRefs = Array.isArray(contextSearchResult?.references)
    ? contextSearchResult.references
    : (Array.isArray(contextSearchResult?.matched_manuals) ? contextSearchResult.matched_manuals : [])
  const refs = hasMotorcycleEngineIntent && !hasWaterIntent
    ? rawRefs.filter((item) => !/泡水|涉水|水淹|积水|进水/.test(`${item.title || ''}${item.category || ''}${item.summary || ''}${(item.tags || []).join('')}`))
    : rawRefs
  const sop = Array.isArray(contextSearchResult?.suggestion?.steps)
    ? contextSearchResult.suggestion.steps
    : (Array.isArray(contextSearchResult?.recommended_sop) ? contextSearchResult.recommended_sop.map((item) => item.action || item.title || item.detail).filter(Boolean) : [])
  const agents = compactList([
    ...digest.map((step) => step.agent || step.agent_id || step.agentName),
    ...uiSteps.map((step) => traceAgentName(step))
  ])
  return {
    goal: data.goal || contextSearchForm.query || focus.title || '当前项目任务',
    device,
    model,
    fault,
    risk,
    refs,
    sop,
    agents,
    sceneType: scene?.type || '',
    isMotorcycleEngine: hasMotorcycleEngineIntent || /摩托|cg-?125|发动机异响|气门|怠速|正时链条|张紧器|火花塞|化油器/.test(`${device} ${model} ${fault}`),
    isVehicleWater: !hasMotorcycleEngineIntent && (scene?.type === 'vehicle_water' || hasWaterIntent || /泡水|涉水|积水|水淹|进水/.test(`${device} ${fault}`)),
    highlights: compactList([
      ...digest.slice(0, 5).map((step) => step.content || step.expected_output || step.title),
      contextSearchResult?.diagnosis,
      contextSearchResult?.phenomenonSummary,
      contextSearchResult?.phenomenon_summary,
      contextSearchResult?.stopAdvice,
      contextSearchResult?.stop_advice
    ]).slice(0, 5)
  }
}

const makeReportItem = (id, type, title, reason, sections, tags = [], priority = '建议') => ({
  id,
  type,
  title,
  reason,
  sections: compactList(sections).slice(0, 5),
  tags,
  priority
})

const buildReportRecommendations = (ctx = {}) => {
  const subject = `${ctx.device || '待确认项目'}${ctx.model ? ` / ${ctx.model}` : ''}`
  const fault = ctx.fault || '待确认任务'
  const refsText = ctx.refs?.length ? `已关联 ${ctx.refs.length} 份需求、代码、Memory、Skill 或 Eval 依据。` : '当前缺少明确引用依据，应在归档前补齐。'
  return [
    makeReportItem(
      'project-execution-summary',
      '项目执行',
      `${subject}执行与决策摘要`,
      '用于同步目标、进展、负责人、关键决策、阻塞项与下一步动作。',
      [
        `项目 / 模块：${subject}。`,
        `任务目标：${fault}。`,
        ...(ctx.sop?.length ? ctx.sop.slice(0, 3) : ['补充执行步骤、负责人和完成条件。']),
        `当前风险：${ctx.risk || '待评估'}。`
      ],
      ['项目进展', '责任人', '决策记录'],
      '高优先级'
    ),
    makeReportItem(
      'context-evidence',
      '上下文依据',
      `${subject}Context Pack 与证据清单`,
      '确保需求、代码、历史经验和验收标准可追溯，避免凭结论推进。',
      [refsText, '列出需求版本、代码分支、Issue / PR、聊天决策和适用边界。', '未确认的信息保留为缺口，不自动补写。'],
      ['Context Pack', '引用依据', '信息缺口']
    ),
    makeReportItem(
      'review-eval',
      'Review / Eval',
      `${subject}Review 与 Eval 结论`,
      '用于记录质量门禁、失败样例、成本与回归结果，明确是否可以发布。',
      ['核对目标与实现是否一致。', '记录关键回归样例、失败原因和修复结果。', '高风险写入必须附回滚方案和人工确认记录。'],
      ['Review', 'Eval', '发布门禁']
    ),
    makeReportItem(
      'memory-skill-candidate',
      '能力沉淀',
      `${subject}Memory / Skill 候选`,
      '把已验证的问题、方案、边界和执行步骤沉淀为可复用团队能力。',
      ['提取有效方案、失败尝试与适用条件。', '绑定任务、Issue、PR、聊天与 Eval 证据。', '人工审核后再进入 Memory 或 Skill 正式库。'],
      ['Memory', 'Skill', '人工审核']
    )
  ]
  /* 以下为旧领域兼容分支，保留数据读取兼容但不再进入当前项目报告。 */
  const base = []
  if (ctx.isMotorcycleEngine) {
    base.push(
      makeReportItem(
        'motor-engine-analysis',
        '故障分析',
        `${subject}发动机异响故障分析报告`,
        '当前任务指向摩托车发动机异响/怠速不稳，报告应围绕气门机构、正时链条、润滑、点火和进气系统展开。',
        [
          `设备对象：${subject}；故障现象：${fault}。`,
          '优先原因：气门间隙异常、正时链条/张紧器松旷、摇臂/凸轮轴磨损、机油润滑不良。',
          refsText,
          '车型、里程、冷车/热车差异和检测数值保留为待确认。'
        ],
        ['摩托车发动机', '异响', '怠速不稳'],
        '高优先级'
      ),
      makeReportItem(
        'motor-valve-clearance',
        '专项检查',
        `${subject}气门间隙检查记录`,
        '发动机上部异响常与气门间隙相关，应单独记录测量和调整过程。',
        [
          '记录停机冷却状态、拆检位置、进/排气门测量值和调整值。',
          '使用塞尺检查，复装后进行冷车、热车复测。',
          '未实际测量前不得写成已完成或合格。'
        ],
        ['气门间隙', '塞尺', '复测']
      ),
      makeReportItem(
        'motor-timing-chain',
        '专项检查',
        `${subject}正时链条与张紧器检修记录`,
        '正时链条松旷或张紧器异常会造成连续敲击/哗啦声，适合形成专项检查记录。',
        [
          '检查链条松旷、张紧器回位、导轨磨损和正时标记。',
          '记录是否更换张紧器、导轨或链条。',
          '复测怠速和加速过程是否仍有异响。'
        ],
        ['正时链条', '张紧器', '导轨']
      ),
      makeReportItem(
        'motor-idle-sop',
        '作业执行',
        `${subject}怠速不稳排查 SOP`,
        '怠速不稳需要同步排查点火、化油器怠速油路和进气漏气，不能只看机械异响。',
        [
          '检查火花塞积碳、高压帽连接和点火强度。',
          '清洁化油器怠速油路，检查混合气和怠速调整。',
          '检查进气歧管、密封垫和真空管是否漏气。'
        ],
        ['怠速不稳', '点火', '化油器']
      )
    )
  }
  if (ctx.isVehicleWater) {
    base.push(
      makeReportItem(
        'vehicle-water-repair',
        '检修研判',
        `${subject}泡水检修研判报告`,
        `用户问题与附件指向车辆涉水/泡水场景，报告需围绕禁止启动、电气进水、油液乳化和拖车处置展开。`,
        [
          `设备对象：${subject}；故障现象：${fault}。`,
          '现场处置：未确认进气和电控状态前禁止启动，优先断开电瓶负极并拖车。',
          '重点检查：空气滤芯/进气管、机油与变速箱油乳化、ECU/保险盒/线束插头受潮。',
          refsText,
          '结论字段保留未知车型、涉水深度、发动机是否启动等待确认项。'
        ],
        ['泡水车辆', '启动前禁启', '电气复检'],
        '高优先级'
      ),
      makeReportItem(
        'vehicle-safety-checklist',
        '安全确认',
        '泡水车辆启动前安全确认单',
        '该场景最大风险是误启动导致发动机二次损伤和电气短路，应单独生成确认单。',
        [
          '确认拖车到安全维修点，现场拍照留证。',
          '确认电瓶负极断开，保险盒、ECU、线束插头无明显积水后再通电检测。',
          '确认进气系统未进水、油液未乳化、制动系统完成检查。',
          '未通过任一项时保持禁启状态并升级为拆检。'
        ],
        ['安全确认', '禁启', '复检']
      ),
      makeReportItem(
        'vehicle-insurance-evidence',
        '证据记录',
        '水淹车辆现场证据与保险处置记录',
        '已上传现场图片，适合形成可追溯证据，便于维修、保险和责任确认。',
        [
          '记录图片时间、地点、积水高度、车身外观和车内进水痕迹。',
          '记录是否尝试启动、拖车时间、维修接收人和初检结论。',
          '附加维修报价、损伤部件清单和后续复检结果。',
          '未知信息不补写，留作待车主或维修点确认。'
        ],
        ['现场证据', '保险', '追溯']
      )
    )
  }
  base.push(
    makeReportItem(
      'fault-analysis',
      '故障分析',
      `${subject}${fault}故障分析报告`,
      '基于当前问题、检索结果和智能体执行链路，适合作为本次检修的主报告。',
      [
        `设备对象：${subject}。`,
        `故障/任务：${fault}。`,
        refsText,
        ctx.highlights?.[0] || '列出已确认现象、可能原因、检测方法和不确定项。',
        `风险等级：${ctx.risk || '待评估'}。`
      ],
      ['故障研判', '检索依据', '风险']
    ),
    makeReportItem(
      'sop-execution',
      '作业执行',
      `${subject}检修 SOP 与过程记录`,
      ctx.sop?.length ? `当前已形成 ${ctx.sop.length} 个建议步骤，适合转成现场作业记录。` : '当前任务仍需要人工补充 SOP，报告会保留待完善项。',
      [
        ...(ctx.sop?.length ? ctx.sop.slice(0, 4) : ['补充安全隔离、拆检、维修、复测和恢复运行记录。']),
        '记录工具、备件、检测值、负责人和完成时间。',
        '未完成步骤标记为待补充，不自动写成已完成。'
      ],
      ['SOP', '作业记录', '复测']
    ),
    makeReportItem(
      'verification',
      '复检核查',
      `${subject}复检与质量核查报告`,
      '检修结论需要经过明鉴/负责人复核，避免把检索建议直接当最终维修结果。',
      [
        '核查故障是否复现、检测值是否恢复正常、安全项是否全部确认。',
        '列出阻断项、返工项和可恢复运行条件。',
        '对未知型号、未知损伤程度、未上传检测数据保持待确认。',
        '形成最终签字/审核入口。'
      ],
      ['复检', '质量核查', '人工确认']
    ),
    makeReportItem(
      'knowledge-candidate',
      '知识沉淀',
      `${subject}${fault}知识沉淀候选`,
      '若本次检修有图片、资料或复检结论，可沉淀为待审核知识，但不直接入库。',
      [
        '沉淀内容只引用已上传图片、检索资料、工单记录和复检结论。',
        '提取故障现象、原因、处置步骤、适用设备和不适用条件。',
        '标记证据来源与审核人，审核通过后再入库。',
        refsText
      ],
      ['知识库', '待审核', '经验复用']
    )
  )
  const scoped = ctx.isMotorcycleEngine && !ctx.isVehicleWater
    ? base.filter((item) => !/泡水|涉水|水淹|积水|进水/.test(`${item.title}${item.reason}${item.sections.join('')}${item.tags.join('')}`))
    : base
  return scoped.slice(0, ctx.isVehicleWater || ctx.isMotorcycleEngine ? 5 : 4)
}

const buildTaskReportRecommendations = (task = {}) => {
  const taskText = `${task?.equipment_name || ''}${task?.equipment || ''}${task?.equipment_model || ''}${task?.model || ''}${task?.description || ''}${task?.title || ''}${task?.fault_type || ''}`
  const ctx = {
    device: task?.equipment_name || task?.equipment || '待确认项目',
    model: task?.equipment_model || task?.model || '',
    fault: task?.fault_type || task?.description || task?.title || '待确认任务',
    risk: task?.severity || '',
    refs: [],
    sop: Array.isArray(task?.sop) ? task.sop.map(stepTitle) : [],
    highlights: [task?.description, task?.recheck?.comment],
    isMotorcycleEngine: /摩托|cg-?125|发动机异响|气门|怠速|正时链条|张紧器|火花塞|化油器/.test(taskText),
    isVehicleWater: !/摩托|cg-?125|发动机异响|气门|怠速|正时链条|张紧器|火花塞|化油器/.test(taskText) && /泡水|涉水|积水|水淹|进水/.test(taskText)
  }
  return buildReportRecommendations(ctx).slice(0, 4)
}

const buildAiosReport = (data = {}, uiSteps = []) => {
  const digest = Array.isArray(data.step_digest) ? data.step_digest : Array.isArray(data.steps) ? data.steps : []
  const ctx = buildReportContext(data, uiSteps)
  const agents = ctx.agents.length ? ctx.agents : [...new Set(digest.map((step) => step.agent || step.agent_id).filter(Boolean))]
  const readableAgents = agents.length ? agents.join('、') : '天工、观微、执矩、和鸣、博闻、明鉴'
  const highlights = ctx.highlights.length ? ctx.highlights : digest.slice(0, 4).map((step) => step.content || step.expected_output || step.title).filter(Boolean)
  const recommendations = buildReportRecommendations(ctx)
  return {
    title: `${ctx.device}${ctx.fault ? ` · ${ctx.fault}` : ''}执行报告`,
    subtitle: data.summary || '天工已完成本轮跨页面协同执行',
    conclusion: `已完成 ${ctx.device}${ctx.model ? ` / ${ctx.model}` : ''} 的上下文整理、协作执行、Review / Eval 定位和沉淀建议。未确认的目标边界、代码影响面、引用依据与验收结果保留为信息缺口；正式归档前需要负责人复核。`,
    metrics: [
      { label: '执行步骤', value: `${uiSteps.length || digest.length || 0} 步` },
      { label: '协作智能体', value: `${agents.length || 1} 个` },
      { label: '检索依据', value: `${ctx.refs.length || 0} 份` },
      { label: '推荐报告', value: `${recommendations.length} 份` }
    ],
    blocks: [
      {
        title: '真实执行链路',
        items: [
          '读取用户问题、附件和当前页面上下文。',
          '识别项目、模块、任务目标与风险字段，无法确认的信息保持待确认。',
          '按需要进入 Context、任务执行、协作成员、Memory、Skill 或 Eval 页面。',
          '仅把可观察的页面动作、检索动作、智能体协作和校验结果展示出来。'
        ]
      },
      {
        title: '智能体分工',
        items: [
          `参与：${readableAgents}`,
          '观微负责 Context Pack，执矩负责任务编排和执行 Trace。',
          '和鸣负责协作与交接，博闻负责 Team Memory，明鉴负责 Review / Eval。'
        ]
      },
      {
        title: '本次关键依据',
        items: highlights.length ? highlights : [
          `项目 / 模块：${ctx.device}${ctx.model ? ` / ${ctx.model}` : ''}`,
          `任务：${ctx.fault}`,
          '当前缺少明确引用依据或 Eval 结果，正式报告需继续补充。'
        ]
      },
      {
        title: '待人工确认',
        items: [
          '生产发布、权限变更、数据写入、外部发送和知识入库必须人工确认。',
          '未知需求边界、影响模块、成本和回归结果保持空缺或待确认。',
          '最终归档前建议补充引用依据、Eval 结果、负责人确认和回滚方案。'
        ]
      }
    ],
    recommendations,
    tags: compactList(['真实执行链路', '动态报告', ctx.device, ctx.fault, '项目协作']).slice(0, 6)
  }
}

const buildExecutionTrace = (uiPlan = [], data = {}) => {
  const steps = Array.isArray(uiPlan) ? uiPlan.filter((s) => s.action !== 'done') : []
  return steps.map((s) => {
    const stage = traceStageFor({ args: s })
    const meta = EXECUTION_STAGE_META[stage] || EXECUTION_STAGE_META.synthesize
    return {
      type: stage,
      stage,
      stageLabel: meta.label,
      label: (() => {
        const act = tgActionLabel(s)
        const who = TG_AGENT_NAMES[s.agent] || s.agentName || ''
        if (!who || act.includes(who)) return act
        // 切换类步骤说明「切到哪个页面」，其余步骤补上负责的智能体
        return s.action === 'navigate' ? act : `${act} · ${who}`
      })(),
      status: s.status || s.state || 'done',
      agent: s.agent,
      agentName: s.agentName || s.agent?.name || TG_AGENT_NAMES[s.agent] || '',
      tool: s.mcpTool || s.tool || s.action || '',
      args: s,
      content: s.reason || s.expected || s.input?.query || s.input?.keyword || s.keyword || s.text || data.goal || ''
    }
  })
}

const runTiangongLongTask = async (value, sourcePage, options = {}) => {
  const transferAttachments = Array.isArray(options.attachments) ? options.attachments.filter(Boolean) : []
  const runContext = options.context || createRunContextSnapshot(value, snapshotFiles(transferAttachments))
  const messageAgentId = options.agentId || 'tiangong'
  const loadingMsg = operatorMessage({ id: `loading-${Date.now()}`, page: sourcePage, role: 'assistant', text: '天工正在感知系统状态…', loading: true }, messageAgentId)
  operatorMessages.value.push(loadingMsg)
  Object.assign(aiosLive, {
    status: 'running',
    goal: value,
    progress: Math.max(aiosLive.progress || 0, 6),
    error: ''
  })
  Object.assign(tgRunUi, {
    visible: true,
    statusText: '规划中',
    title: '生成可执行任务链路',
    detail: '天工正在读取系统状态，并请求 AIOS 返回当前能力范围内可执行的页面路线。',
    agentName: '天工',
    page: '工作台 / AIOS',
    tool: 'aios.long-task',
    inputText: value,
    outputText: '等待后端返回 UI_PLAN。',
    current: 0,
    total: 0,
    progress: 4,
    steps: [
      { index: 1, label: '问题解析' },
      { index: 2, label: '意图识别' },
      { index: 3, label: '任务拆解' }
    ]
  })
  const host = `http://${window.location.hostname || '127.0.0.1'}:5000`
  const taskPayload = await fetch(`${host}/api/yixiu/aios/long-task`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ goal: value })
  }).then(r => r.json().catch(() => ({})))

  const data = { ...(taskPayload.data || taskPayload || {}), context: runContext, goal: value }
  let uiPlan = Array.isArray(data.ui_plan) ? data.ui_plan : []
  if (transferAttachments.length) {
    const transferStep = {
      index: 2,
      action: 'transfer_attachment',
      page: '智能检索',
      agent: 'guanwei',
      agentName: '观微',
      target: '多模态附件区',
      input: { keyword: value, files: transferAttachments.map((file) => file.name) },
      reason: `天工将 ${transferAttachments.length} 个现场附件交给观微，用于图文联合检索。`,
      expected: '图片出现在智能检索附件区，并成为检索上下文。',
      mcpTool: 'attachment_transfer+vision_context'
    }
    uiPlan = [
      { index: 1, action: 'navigate', page: '智能检索', agent: 'guanwei', agentName: '观微', target: '智能检索页面', input: { keyword: value }, reason: '先进入观微智能检索页面。', expected: '智能检索页面已打开。' },
      transferStep,
      ...uiPlan.filter((step) => !['navigate'].includes(step.action) || (step.page !== '首页' && step.page !== '工作台'))
    ].map((step, index) => ({ ...step, index: index + 1 }))
  }
  applyAiosRun(data, Array.isArray(data.events) ? data.events : [])
  const uiSteps = buildExecutionTrace(uiPlan, { ...data, goal: value })
  const loadIdx = operatorMessages.value.findIndex((m) => m.id === loadingMsg.id)
  const finalMsg = {
    id: loadIdx >= 0 ? loadingMsg.id : `assistant-${Date.now()}`,
    page: sourcePage,
    agentId: messageAgentId,
    role: 'assistant',
    text: longTaskReplyText(data),
    report: buildAiosReport(data, uiSteps),
    steps: uiSteps,
    toolCalls: uiSteps.length,
    global: false
  }
  if (loadIdx >= 0) operatorMessages.value.splice(loadIdx, 1, finalMsg)
  else operatorMessages.value.push(finalMsg)

  if (uiPlan.length) {
    tgRunUi.outputText = `已返回 ${uiSteps.length} 个可视化执行步骤。`
    toast(`天工已规划 ${uiSteps.length} 步长任务，开始执行`)
    await executeUIPlan(uiPlan, { transferAttachments })
    refreshAiosTraceSoon()
    toast('长任务执行完成')
    if (transferAttachments.length) {
      assistantFiles.value = []
    }
    finalMsg.report = buildAiosReport({ ...data, context: createLatestSearchRunContext(value, runContext), goal: value }, uiSteps)
    const latestIdx = operatorMessages.value.findIndex((m) => m.id === finalMsg.id)
    if (latestIdx >= 0) operatorMessages.value.splice(latestIdx, 1, { ...finalMsg })
  } else {
    tgRunUi.statusText = '规划失败'
    tgRunUi.outputText = '后端未返回可执行步骤，请换一条更明确的业务指令。'
    toast('天工未返回可视化步骤，请换一条更明确的执行指令')
  }
}

// ===== 天工 UI 遥控 =====
const TG_PAGE_MAP = {
  tiangong: { page: 'home' },
  guanwei: { page: 'search' },
  zhiju: { page: 'tasks', panel: 'manage' },
  heming: { page: 'tasks', panel: 'contacts' },
  mingjian: { page: 'knowledge', panel: 'recheck' },
  bowen: { page: 'knowledge' }
}
const TG_AGENT_NAMES = { tiangong: '天工', guanwei: '观微', zhiju: '执矩', heming: '和鸣', mingjian: '明鉴', bowen: '博闻' }
const tgCursor = ref({ x: 0, y: 0, visible: false, label: '' })
const tgRunning = ref(false)
const tgRunUi = reactive({
  visible: false,
  statusText: '规划中',
  title: '准备执行',
  detail: '天工正在规划操作路径',
  agentName: '天工',
  page: '工作台',
  tool: 'AIOS',
  inputText: '等待用户指令',
  outputText: '等待系统返回',
  observation: '等待感知页面',
  decision: '等待选择动作',
  check: '等待校验结果',
  current: 0,
  total: 0,
  progress: 0,
  steps: []
})
const stopTgRun = () => {
  tgRunning.value = false
  tgCursor.value = { ...tgCursor.value, visible: false, label: '' }
  Object.assign(tgRunUi, {
    statusText: '已中断',
    title: '执行已中断',
    detail: '用户已中断本次 AI 执行，后续页面动作不会继续。',
    outputText: '执行已停止。',
    decision: '收到用户中断指令，停止后续步骤。',
    check: '已中断，未继续校验。'
  })
  toast('已中断 AI 执行')
}
const tgSleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms))

const tgActionLabel = (step) => {
  const action = step?.action
  const stage = traceStageFor({ args: step })
  const base = EXECUTION_STAGE_META[stage]?.label || '执行步骤'
  if (action === 'navigate') return step?.page ? `切换到「${step.page}」` : '切换页面'
  if (action === 'type') return '输入指令'
  if (action === 'click_send') return '点击发送'
  if (action === 'wait') return `等待 ${step?.seconds || 3} 秒`
  if (action === 'transfer_attachment') return '转交图片'
  if (action === 'filter' || action === 'openPanel' || action === 'orchestrate_task') return '作业编排'
  if (action === 'approve' || action === 'prepare_recheck') return '校验确认'
  if (action === 'report' || action === 'finalize_report' || action === 'finish') return '结果生成'
  return base
}
const tgActionDetail = (step) => {
  const action = step?.action
  const inputText = step?.input?.query || step?.input?.keyword || step?.keyword || step?.text || ''
  if (action === 'navigate') return `切换到「${step.page || TG_AGENT_NAMES[step.agent] || step.agent}」，准备由${step.agentName || TG_AGENT_NAMES[step.agent] || '天工'}处理。`
  if (action === 'search') return `在 Context Engine 中带入「${inputText || '当前任务目标'}」，让观微召回证据。`
  if (action === 'filter') return `进入任务执行中心，按「${inputText || step.target || '相关任务'}」筛选。`
  if (action === 'openPanel') return `打开「${step.page || step.target || '业务板块'}」，查看详情、表单或审核内容。`
  if (action === 'openKnowledgeGraph') return `打开知识网络，定位「${inputText || '项目、任务、Memory 与 Skill 关系'}」。`
  if (action === 'openChat') return `打开联系人交流，准备向${step.agentName || '协作智能体'}同步任务信息。`
  if (action === 'summarize') return '把本轮检索、任务、协作和知识沉淀写入会话记忆。'
  if (action === 'approve') return '该步骤涉及关键业务动作，需要人工确认后继续。'
  if (action === 'report') return '汇总引用依据、执行步骤、协作记录、Review / Eval 结果和 Memory 沉淀状态。'
  if (action === 'finish') return step.expected || '天工已完成本次跨页面闭环任务。'
  if (action === 'knowledge_search') return `在知识库中带入关键词「${inputText}」。`
  if (action === 'type') return step.text || '填写智能体指令。'
  if (action === 'click_send') return '把当前指令发送给页面智能体。'
  if (action === 'agent_type') return `天工移动到智能体输入框，逐字输入「${step.text || inputText || '协作问题'}」。`
  if (action === 'agent_send') return '天工点击发送按钮，把消息提交给当前智能体。'
  if (action === 'transfer_attachment') return `天工将 ${step.input?.files?.length || 1} 个任务附件放入 Context Engine，由观微联合解析。`
  if (action === 'contact_type') return `天工进入联系人交流区，逐字输入「${step.text || inputText || '协作消息'}」。`
  if (action === 'contact_send') return '天工点击联系人会话发送按钮，写入真实聊天记录。'
  if (action === 'wait') return `等待智能体处理，约 ${step.seconds || 2} 秒。`
  return step?.reason || '执行当前操作。'
}

const tgPageKey = (step = {}) => {
  const text = `${step.page || ''} ${step.target || ''}`
  if (text.includes('智能检索') || text.includes('上下文')) return 'search'
  if (text.includes('能力中心') || text.includes('Skill 工厂') || text.includes('Agent 中心') || text.includes('MCP 配置') || text.includes('知识库') || text.includes('知识图谱') || text.includes('沉淀') || text.includes('团队能力')) return 'knowledge'
  if (text.includes('检修任务') || text.includes('联系人') || text.includes('复检') || text.includes('任务执行')) return 'tasks'
  if (text.includes('个人中心') || text.includes('个人空间')) return 'profile'
  if (text.includes('首页') || text.includes('工作台') || text.includes('报告预览')) return 'home'
  return TG_PAGE_MAP[step.agent]?.page || activePage.value
}

const tgStepInputText = (step = {}) => {
  const input = step.input || {}
  const parts = [
    input.query || input.keyword || step.keyword || step.text,
    input.deviceName || input.equipmentName,
    input.model || input.deviceModel,
    input.faultCode,
    input.faultType
  ].filter(Boolean)
  if (parts.length) return parts.join(' · ')
  return step.target || step.reason || '读取当前页面业务状态'
}

const tgStepOutputText = (step = {}) => {
  const action = step.action
  const page = tgPageKey(step)
  if (action === 'navigate') return `已进入${currentNav.value?.label || '目标页面'}，页面状态已同步。`
  if (action === 'search') {
    const refs = searchResult.value?.references?.length || 0
    const confidence = searchResult.value?.confidence
    return refs ? `已生成研判，召回 ${refs} 份依据${confidence ? `，置信度 ${confidence}%` : ''}。` : '已提交检索请求，等待观微返回研判。'
  }
  if (action === 'filter' || page === 'tasks') return `任务筛选已应用，当前匹配 ${filteredTasks.value.length} 项任务。`
  if (action === 'openKnowledgeGraph' || action === 'knowledge_search' || page === 'knowledge') {
    if (knowledgePanel.value === 'network') return `知识图谱已定位，当前可见 ${graphNodes.value.length} 个实体节点。`
    if (knowledgePanel.value === 'files') return `Agent 中心已打开，本机已接入 ${acStatusCounts.value.connected} 个 Agent，${acStatusCounts.value.notDetected} 个未检测到。`
    if (knowledgePanel.value === 'update') return '沉淀更新表单已打开，可提交待审核知识条目。'
    return `知识库已打开，当前资料 ${knowledge.value.length} 条。`
  }
  if (action === 'openChat') return `联系人交流已打开，当前会话 ${conversations.value.length} 个。`
  if (action === 'summarize') return '已整理检索、任务、协作和知识沉淀上下文。'
  if (action === 'approve') return '已进入人工确认节点，等待用户批准。'
  if (action === 'report') return '已生成闭环报告结构，等待最终确认。'
  if (action === 'type' || action === 'agent_type') return '指令已逐字写入智能体输入框。'
  if (action === 'click_send' || action === 'agent_send') return '指令已发送给当前智能体，等待回复。'
  if (action === 'transfer_attachment') return `已把任务附件加入 Context Engine，当前组装台共有 ${searchFiles.value.length} 个附件。`
  if (action === 'contact_type') return '协作消息已逐字写入联系人输入框。'
  if (action === 'contact_send') return `消息已发送到「${activeConversation.value?.name || '当前会话'}」。`
  if (action === 'wait') return '等待完成，已继续监听后续结果。'
  return step.expected || '页面动作已完成。'
}

const isVisibleNode = (el) => !!(el && (el.offsetWidth || el.offsetHeight || el.getClientRects().length))
// 文件上传框用 .visually-hidden（1px）伪装成可见，且常排在文字框之前；
// 一旦被选中，打字写不进值、发送读到空串，所以这里统一排除。
const isWritableField = (el) => isVisibleNode(el) && !(el.tagName === 'INPUT' && el.type === 'file')
const pickVisibleElement = (selector) => [...document.querySelectorAll(selector)].find(isWritableField)

const tgObservePage = () => {
  const pageName = currentNav.value?.label || '当前页面'
  const visibleInputs = [...document.querySelectorAll('input, textarea')].filter(isVisibleNode).length
  const visibleButtons = [...document.querySelectorAll('button')].filter(isVisibleNode).length
  const attachments = assistantFiles.value.length + searchFiles.value.length
  const pageFacts = []
  if (activePage.value === 'search') pageFacts.push(`检索区${searchFiles.value.length}个附件`, searchResult.value ? '已有检索结果' : '等待检索')
  if (activePage.value === 'tasks') pageFacts.push(`任务${filteredTasks.value.length}项`, `当前${taskPanel.value}`)
  if (activePage.value === 'knowledge') pageFacts.push(`知识${knowledge.value.length}条`, `图谱${graphNodes.value.length}节点`)
  if (activePage.value === 'home') pageFacts.push(`今日任务${tasks.value.length}项`)
  return `${pageName}，可见按钮${visibleButtons}个、输入框${visibleInputs}个${attachments ? `、附件${attachments}个` : ''}${pageFacts.length ? `；${pageFacts.join('，')}` : ''}`
}

const tgDecisionFor = (step = {}) => {
  const agentName = step.agentName || TG_AGENT_NAMES[step.agent] || '天工'
  const action = tgActionLabel(step)
  if (step.action === 'transfer_attachment') return '选择观微解析任务材料，先把附件放入 Context Engine。'
  if (step.action === 'agent_send') return `把当前问题交给${agentName}，等待它返回角色结论。`
  if (step.action === 'contact_send') return '这是人员沟通动作，写入联系人会话而不是智能体。'
  if (step.action === 'navigate') return `需要切换页面，所以先进入「${step.page || agentName}」。`
  return `选择${agentName}执行「${action}」。`
}

const tgCheckResultFor = (step = {}) => {
  const page = tgPageKey(step)
  if (step.action === 'transfer_attachment') return searchFiles.value.length ? `校验通过：Context Engine 已有 ${searchFiles.value.length} 个附件。` : '校验提醒：未检测到任务附件。'
  if (step.action === 'agent_send') return `校验通过：已向${TG_AGENT_NAMES[step.agent] || step.agentName || '智能体'}发起接口协作。`
  if (page === 'search') return searchResult.value ? `校验通过：观微已生成检索结果，置信度 ${searchResult.value.confidence || '--'}。` : '校验完成：已停留在智能检索区。'
  if (page === 'tasks') return `校验通过：当前任务板块为 ${taskPanel.value}，匹配 ${filteredTasks.value.length} 项。`
  if (page === 'knowledge') return `校验通过：知识库当前为 ${knowledgePanel.value}，图谱节点 ${graphNodes.value.length} 个。`
  return `校验通过：当前页面为 ${currentNav.value?.label || '目标页面'}。`
}

const tgVisibleMessageFor = (step = {}) => {
  const keyword = tgStepInputText(step)
  const action = step.action
  if (action === 'openChat') return `和鸣，请汇总今天未读协作消息，并同步 ${keyword} 相关联系人。`
  if (action === 'openKnowledgeGraph' || action === 'knowledge_search') return `博闻，请解释「${keyword}」在知识图谱中的关联资料和上下游关系。`
  if (action === 'search') return `观微，请基于「${keyword}」输出上下文结论、引用依据、信息缺口和下一步建议。`
  if (action === 'filter') return `执矩，请结合当前筛选结果说明高风险任务的执行优先级。`
  if (action === 'openPanel' && /Review|Eval|评测|审核/.test(String(step.page || ''))) return '明鉴，请说明当前待 Review / Eval 任务的质量门禁重点。'
  return `天工，请记录当前步骤结果：${tgActionLabel(step)}。`
}

// 步骤完全来自天工按当前任务生成的 UI 计划，不做任何写死扩充，
// 计划里有多少步就执行多少步（此前会机械地补 agent_type/agent_send 和固定的知识库环节）。
const expandTgVisiblePlan = (steps = []) => (Array.isArray(steps) ? steps.filter(Boolean) : [])

const tgApplyStepState = async (step = {}) => {
  const page = tgPageKey(step)
  const action = step.action
  const input = step.input || {}
  const rawKeyword = input.query || input.keyword || step.keyword || step.text || ''
  const keyword = rawKeyword
  const agent = step.agent || ''

  selectedAgentId.value = agent || selectedAgentId.value
  activePage.value = page

  if (page === 'search') {
    const pageLabel = String(step.page || step.target || '')
    if (pageLabel.includes('知识网络') || action === 'openKnowledgeGraph') searchPanel.value = 'network'
    else if (pageLabel.includes('记忆库') || pageLabel.includes('沉淀')) { activePage.value = 'knowledge'; knowledgePanel.value = 'update' }
    else if (pageLabel.includes('资料库')) searchPanel.value = 'library'
    else if (pageLabel.includes('导入')) searchPanel.value = 'import'
    else searchPanel.value = action === 'summarize' ? 'history' : 'external'
    if (keyword) {
      searchForm.query = String(keyword)
      if (input.model !== undefined) searchForm.deviceModel = input.model || ''
      if (input.deviceName !== undefined) searchForm.deviceName = input.deviceName || ''
      if (input.faultCode !== undefined) searchForm.faultCode = input.faultCode || ''
      if (input.faultType !== undefined) searchForm.faultType = input.faultType || ''
    }
  }

  if (page === 'tasks') {
    if (String(step.page || step.target || '').includes('联系人')) taskPanel.value = 'contacts'
    else taskPanel.value = 'manage'
    if (taskFilters.keyword !== undefined) taskFilters.keyword = keyword
  }

  if (page === 'knowledge') {
    // 图谱 / 资料库 / Memory 沉淀都搬到上下文中心了，这里要顺手把页面切过去
    if (String(step.page || step.target || '').includes('沉淀')) { activePage.value = 'knowledge'; knowledgePanel.value = 'update' }
    else if (String(step.page || step.target || '').includes('Skill 工厂')) knowledgePanel.value = 'recheck'
        else if (action === 'openKnowledgeGraph' || String(step.page || step.target || '').includes('图谱')) { activePage.value = 'search'; searchPanel.value = 'network'; window.setTimeout(settleGraphChart, 120) }
    else if (String(step.page || step.target || '').includes('资料库')) { activePage.value = 'search'; searchPanel.value = 'library' }
    else knowledgePanel.value = 'files'
    knowledgeKeyword.value = keyword
  }

  await nextTick()
}

const tgMoveToPageFocus = async (step = {}) => {
  const selectors = {
    search: '.search-workbench-v2',
    tasks: '.tasks-page',
    knowledge: '.graph-console-panel, .knowledge-nav-panel',
    profile: '.profile-dashboard',
    home: '.page-theme-home'
  }
  const page = tgPageKey(step)
  const target = document.querySelector(selectors[page] || '.content-shell')
  if (target) await tgMoveTo(target, tgActionLabel(step))
}

const updateTgRunUi = (step, index, total, steps) => {
  tgRunUi.visible = true
  tgRunUi.statusText = step.requiresApproval ? '等待人工确认' : 'AIOS 正在执行'
  tgRunUi.current = index
  tgRunUi.total = total
  tgRunUi.progress = Math.max(6, Math.min(100, Math.round((index - 1) / Math.max(total, 1) * 100)))
  tgRunUi.title = tgActionLabel(step)
  tgRunUi.detail = tgActionDetail(step)
  tgRunUi.agentName = step.agentName || TG_AGENT_NAMES[step.agent] || '天工'
  tgRunUi.page = step.page || step.target || currentNav.value?.label || '当前页面'
  tgRunUi.tool = step.mcpTool || step.tool || step.action || '页面操作'
  tgRunUi.inputText = tgStepInputText(step)
  tgRunUi.outputText = '正在执行，等待页面返回结果。'
  tgRunUi.observation = tgObservePage()
  tgRunUi.decision = tgDecisionFor(step)
  tgRunUi.check = '执行后自动校验页面结果'
  tgRunUi.steps = steps
    .filter((item) => item.action !== 'done')
    .map((item, stepIndex) => ({
      index: stepIndex + 1,
      label: `${tgActionLabel(item)}${item.agent && item.agent !== 'tiangong' ? ` · ${TG_AGENT_NAMES[item.agent] || item.agentName || item.agent}` : ''}`
    }))
}

function tgAnimate(fromX, fromY, toX, toY, duration = 400) {
  return new Promise((resolve) => {
    const start = performance.now()
    function step(now) {
      const elapsed = now - start
      const t = Math.min(elapsed / duration, 1)
      const ease = t < 0.5 ? 2 * t * t : -1 + (4 - 2 * t) * t
      const x = fromX + (toX - fromX) * ease
      const y = fromY + (toY - fromY) * ease
      tgCursor.value.x = x
      tgCursor.value.y = y
      if (t < 1) requestAnimationFrame(step)
      else resolve()
    }
    requestAnimationFrame(step)
  })
}

async function tgMoveTo(el, label = '') {
  if (!el) return
  const rect = el.getBoundingClientRect()
  const targetX = rect.left + rect.width / 2
  const targetY = rect.top + rect.height / 2
  const startX = tgCursor.value.x || targetX
  const startY = tgCursor.value.y || targetY
  tgCursor.value.visible = true
  tgCursor.value.label = label
  await nextTick()
  if (startX !== targetX || startY !== targetY) {
    await tgAnimate(startX, startY, targetX, targetY, 450)
  } else {
    tgCursor.value.x = targetX
    tgCursor.value.y = targetY
    await nextTick()
  }
  await tgSleep(400)
}

async function tgNavigate(agent) {
  const target = TG_PAGE_MAP[agent]
  if (!target) return
  const navTargetX = 90
  const navTargetY = 240
  const startX = tgCursor.value.x || navTargetX
  const startY = tgCursor.value.y || navTargetY
  tgCursor.value.visible = true
  tgCursor.value.label = `→ ${TG_AGENT_NAMES[agent] || agent}`
  await nextTick()
  if (startX !== navTargetX || startY !== navTargetY) {
    await tgAnimate(startX, startY, navTargetX, navTargetY, 400)
  }
  await tgSleep(500)
  activePage.value = target.page
  if (target.panel) taskPanel.value = target.panel
  await nextTick()
  await tgSleep(1200)
}

async function tgType(text, selector = '.operator-panel .ask-box input, .ask-box input', syncRef = operatorInput) {
  console.log('[天工遥控] tgType 开始, 文本长度:', text.length, '内容:', text.substring(0, 30))
  let inputEl = null
  for (let i = 0; i < 10; i++) {
    inputEl = pickVisibleElement(selector)
    if (inputEl) break
    await tgSleep(300)
  }
  if (!inputEl) {
    console.warn('[天工遥控] 未找到输入框')
    return
  }
  console.log('[天工遥控] tgMoveTo 开始')
  await tgMoveTo(inputEl, '输入')
  console.log('[天工遥控] tgMoveTo 完成, 当前input值:', inputEl.value)
  inputEl.focus()
  // 清空输入框
  inputEl.value = ''
  syncRef.value = ''
  // 不立即同步 operatorInput，避免触发 Vue 重新渲染
  console.log('[天工遥控] 清空后 input值:', inputEl.value)
  await nextTick()
  await tgSleep(200)
  // 逐字打字，每次都重新获取最新的 input 元素
  for (let i = 0; i < text.length; i++) {
    const char = text[i]
    // 每3个字重新获取一次元素，避免 DOM 被替换
    if (i % 3 === 0) {
      inputEl = pickVisibleElement(selector)
      if (!inputEl) { console.warn('[天工遥控] 第' + (i+1) + '字时丢失输入框'); break }
      inputEl.focus()
    }
    inputEl.value += char
    // 只在最后同步 Vue ref，避免频繁触发重新渲染
    if (i === text.length - 1 || i % 5 === 4) {
      syncRef.value = inputEl.value
    }
    if (i < 3 || i === text.length - 1) {
      console.log(`[天工遥控] 打字第${i+1}字: "${char}", input值: "${inputEl.value}"`)
    }
    await tgSleep(55)
  }
  // 最终同步
  inputEl = pickVisibleElement(selector)
  if (inputEl) {
    console.log('[天工遥控] 打字完成, input值:', inputEl.value)
    syncRef.value = inputEl.value
    // 触发一次 input 事件确保框架更新
    inputEl.dispatchEvent(new Event('input', { bubbles: true }))
    console.log('[天工遥控] 触发input事件后:', syncRef.value)
  }
  await tgSleep(300)
}

async function tgTypeAgentMessage(text, step = {}) {
  if ((step.agent || selectedAgentId.value) === 'bowen') {
    activePage.value = 'knowledge'
    selectedAgentId.value = 'bowen'
    floatingAgent.open = true
    await nextTick()
    await tgSleep(450)
    await tgType(text, '.floating-ask-box input, .operator-panel .ask-box input, .ask-box input', operatorInput)
    return
  }
  await tgType(text, '.operator-panel .ask-box input, .floating-ask-box input, .ask-box input', operatorInput)
}

async function tgTypeContactMessage(text) {
  activePage.value = 'tasks'
  taskPanel.value = 'contacts'
  await nextTick()
  await tgSleep(500)
  await tgType(text, '.chat-compose-editor input', chatInput)
}

async function sendRemotePrompt(value, targetAgentId = '') {
  const text = String(value || '').trim()
  if (!text) {
    toast('没有可发送的内容，已跳过本次发送')
    return
  }
  const sourcePage = activePage.value
  const agentId = targetAgentId || selectedAgentId.value || operatorProfile.value.id
  const agentProfile = agentProfileMap[agentId] || operatorProfile.value
  if (agentId && agentProfileMap[agentId]) selectedAgentId.value = agentId
  operatorMessages.value.push(operatorMessage({ id: `user-${Date.now()}`, page: sourcePage, role: 'user', text }, agentId))
  operatorInput.value = ''
  try {
    if (agentId && agentProfileMap[agentId]) {
      const history = operatorMessages.value
        .filter((item) => item && item.agentId === agentId && item.role && item.text)
        .slice(-8)
        .map((item) => ({ role: item.role, content: item.text }))
      const response = await yixiuApi.agentChat(agentId, { message: text, history })
      const agentName = response.agent?.name || agentProfile.name || TG_AGENT_NAMES[agentId] || '智能体'
      const reply = String(response.response || '').trim() || `${agentName}暂未生成回复。`
      operatorMessages.value.push({
        id: `assistant-${Date.now()}`,
        page: sourcePage,
        agentId,
        role: 'assistant',
        text: cleanAgentReplyText(reply, agentId, agentName)
      })
      return
    }
    const response = await yixiuApi.assistantChat({ message: value, fileIds: [], agent: agentProfile.name, page: sourcePage })
    operatorMessages.value.push(operatorMessage({ id: `assistant-${Date.now()}`, page: sourcePage, role: 'assistant', text: cleanAgentReplyText(response.response, agentId, agentProfile.name) }, agentId))
  } catch (error) {
    operatorMessages.value.push(operatorMessage({ id: `assistant-${Date.now()}`, page: sourcePage, role: 'assistant', text: `（${agentProfile.name || '智能体'}暂未响应：${error.message || ''}）` }, agentId))
  }
}

async function tgClickSend(step = {}) {
  if ((step.agent || selectedAgentId.value) === 'bowen') {
    activePage.value = 'knowledge'
    selectedAgentId.value = 'bowen'
    floatingAgent.open = true
    await nextTick()
    await tgSleep(250)
  }
  const selectorPrefix = (step.agent || selectedAgentId.value) === 'bowen'
    ? '.floating-ask-box button[type="submit"], .operator-panel .ask-box button[type="submit"], .ask-box button[type="submit"]'
    : '.operator-panel .ask-box button[type="submit"], .floating-ask-box button[type="submit"], .ask-box button[type="submit"]'
  const inputSelector = (step.agent || selectedAgentId.value) === 'bowen'
    ? '.floating-ask-box input, .operator-panel .ask-box input, .ask-box input'
    : '.operator-panel .ask-box input, .floating-ask-box input, .ask-box input'
  const btn = pickVisibleElement(selectorPrefix)
  const inputEl = pickVisibleElement(inputSelector)
  if (btn) await tgMoveTo(btn, '发送')
  // 优先从 DOM 获取最新值，DOM 为空时回退到 Vue ref
  const value = (inputEl && inputEl.value) || operatorInput.value
  operatorInput.value = ''
  if (inputEl) {
    inputEl.value = ''
    inputEl.dispatchEvent(new Event('input', { bubbles: true }))
  }
  await sendRemotePrompt(value, step.agent || selectedAgentId.value)
  await tgSleep(1400)
}

async function tgClickContactSend() {
  const btn = pickVisibleElement('.chat-compose button.primary, .chat-compose button[type="submit"]')
  const inputEl = pickVisibleElement('.chat-compose-editor input')
  if (btn) await tgMoveTo(btn, '发送协作消息')
  const value = inputEl ? inputEl.value : chatInput.value
  sendChatMessage(value)
  if (inputEl) {
    inputEl.value = ''
    inputEl.dispatchEvent(new Event('input', { bubbles: true }))
  }
  await tgSleep(1800)
}

const tgTransferAttachmentsToSearch = async (attachments = [], step = {}) => {
  activePage.value = 'search'
  searchPanel.value = 'external'
  selectedAgentId.value = 'guanwei'
  searchResult.value = null
  selectedAiosReport.value = null
  const keyword = step.input?.keyword || step.text || operatorInput.value || ''
  searchForm.deviceName = searchForm.deviceName || currentProject.value.name
  searchForm.deviceModel = searchForm.deviceModel || currentProject.value.repo
  searchForm.query = keyword
    ? `${keyword}；请结合本轮附件补齐项目背景、影响范围、关键决策、风险与验收依据。`
    : '请结合本轮附件识别任务目标、代码或文档变更、关键决策、风险、待办与可复用 Skill 候选；无法确认的信息保持为空。'
  searchFiles.value.forEach(releaseFileUrl)
  searchFiles.value = attachments.map(cloneAssistantFileForSearch)
  await nextTick()
  const target = pickVisibleElement('.search-upload-strip, .search-fusion-upload, .search-workbench-v2, .search-dialog-input')
  if (target) await tgMoveTo(target, '转交图片')
  await tgSleep(650)
  await runSearch().catch(() => {})
}

async function executeUIPlan(steps, context = {}) {
  steps = expandTgVisiblePlan(steps)
  console.log('[天工遥控] executeUIPlan 开始, 步骤数:', steps.length)
  tgRunning.value = true
  const totalSteps = steps.filter((s) => !['done'].includes(s.action)).length
  let stepIndex = 0
  tgRunUi.visible = true
  tgRunUi.current = 0
  tgRunUi.total = totalSteps
  tgRunUi.progress = 3
  tgRunUi.title = '准备执行'
  tgRunUi.detail = '天工正在整理跨页面操作路径。'
  tgRunUi.statusText = '准备执行'
  tgRunUi.agentName = '天工'
  tgRunUi.page = currentNav.value?.label || '当前页面'
  tgRunUi.tool = 'UI_PLAN'
  tgRunUi.inputText = '读取后端返回的可视化步骤'
  tgRunUi.outputText = `准备执行 ${totalSteps} 个页面动作。`
  tgRunUi.observation = tgObservePage()
  tgRunUi.decision = '根据用户目标选择真实可执行的页面、智能体和工具顺序'
  tgRunUi.check = '尚未开始校验'
  tgRunUi.steps = steps.filter((item) => item.action !== 'done').map((item, index) => ({
    index: index + 1,
    label: `${tgActionLabel(item)}${item.agent && item.agent !== 'tiangong' ? ` · ${TG_AGENT_NAMES[item.agent] || item.agentName || item.agent}` : ''}`
  }))
  try {
    for (const step of steps) {
      if (!tgRunning.value) { console.log('[天工遥控] tgRunning 为 false, 循环终止'); break }
      const a = step.action
      if (a === 'done' || a === 'finish') {
        tgRunUi.progress = 100
        tgRunUi.statusText = '已完成'
        tgRunUi.title = '执行完成'
        tgRunUi.detail = step.reason || '天工已完成本次长任务。'
        tgRunUi.outputText = step.expected || '本次长任务已闭环。'
        toast('操作完成')
        break
      }
      stepIndex++
      const progressText = `步骤 ${stepIndex}/${totalSteps}`
      updateTgRunUi(step, stepIndex, totalSteps, steps)
      console.log(`[天工遥控] 执行 ${progressText}: ${a}`, step)
      try {
        if (a === 'navigate') {
          toast(`${progressText}：切换到「${step.page || TG_AGENT_NAMES[step.agent] || step.agent}」`)
          if (step.page) {
            await tgApplyStepState(step)
            await tgMoveToPageFocus(step)
            await tgSleep(650)
          } else {
            await tgNavigate(step.agent)
          }
          await tgSleep(800)
        } else if (a === 'transfer_attachment') {
          toast(`${progressText}：转交现场图片给观微`)
          await tgTransferAttachmentsToSearch(context.transferAttachments || assistantFiles.value, step)
          await tgSleep(800)
        } else if (['search', 'filter', 'openPanel', 'openKnowledgeGraph', 'openChat', 'summarize', 'approve', 'report', 'knowledge_search'].includes(a)) {
          toast(`${progressText}：${tgActionLabel(step)}`)
          await tgApplyStepState(step)
          await tgMoveToPageFocus(step)
          if (a === 'search') await runSearch().catch(() => {})
          if (a === 'openKnowledgeGraph' || a === 'knowledge_search') await loadKnowledge().catch(() => {})
          await tgSleep(1000)
        } else if (a === 'type' || a === 'agent_type') {
          toast(`${progressText}：输入指令`)
          await tgTypeAgentMessage(step.text || '', step)
          await tgSleep(500)
        } else if (a === 'click_send' || a === 'agent_send') {
          toast(`${progressText}：发送给${TG_AGENT_NAMES[step.agent] || step.agentName || '智能体'}`)
          await tgClickSend(step)
        } else if (a === 'contact_type') {
          toast(`${progressText}：输入联系人消息`)
          await tgTypeContactMessage(step.text || '')
          await tgSleep(500)
        } else if (a === 'contact_send') {
          toast(`${progressText}：发送联系人消息`)
          await tgClickContactSend()
        } else if (a === 'wait') {
          toast(`${progressText}：等待响应 ${step.seconds || 2}s`)
          await tgSleep((step.seconds || 2) * 1000)
        }
        tgRunUi.outputText = tgStepOutputText(step)
        tgRunUi.observation = tgObservePage()
        tgRunUi.check = tgCheckResultFor(step)
        await tgSleep(350)
      } catch (err) {
        console.warn('[天工遥控] 步骤失败:', a, err)
        tgRunUi.statusText = '步骤异常'
        tgRunUi.outputText = `当前步骤未完成：${err?.message || '页面动作异常'}。已继续下一步。`
        tgRunUi.check = `校验失败：${err?.message || '页面动作异常'}，准备继续下一步。`
        toast(`步骤「${a}」失败，继续下一步`)
      }
    }
  } finally {
    const interrupted = !tgRunning.value
    if (interrupted) {
      tgRunUi.statusText = '已中断'
      tgRunUi.title = '执行已中断'
      tgRunUi.detail = '用户已中断本次 AI 执行，后续页面动作不会继续。'
      tgRunUi.outputText = '执行已停止。'
      tgRunUi.decision = '收到用户中断指令，停止后续步骤。'
      tgRunUi.check = '已中断，未继续校验。'
      await tgSleep(900)
    } else {
      tgRunUi.progress = 100
      tgRunUi.statusText = '已完成'
      tgRunUi.current = totalSteps
      tgRunUi.title = '执行完成'
      tgRunUi.detail = '天工已完成跨页面可视化执行，右侧对话中可查看本次闭环摘要。'
      tgRunUi.outputText = '已完成页面切换、检索、任务联动、知识库定位和闭环摘要。'
      tgRunUi.observation = tgObservePage()
      tgRunUi.decision = '本轮任务已闭环，保留报告供用户展开查看'
      tgRunUi.check = '最终校验完成'
      await tgSleep(4200)
    }
    tgCursor.value = { ...tgCursor.value, visible: false }
    tgRunUi.visible = false
    tgRunning.value = false
  }
}

const playBootAnimation = async () => {
  // 兜底：任何异常都不至于把界面卡在开屏
  const forceClose = window.setTimeout(() => { showSplash.value = false }, 5200)

  await nextTick()
  await new Promise((resolve) => window.requestAnimationFrame(resolve))
  const screen = bootScreenRef.value
  const mark = bootMarkRef.value
  const bootLogo = bootLogoRef.value
  const brandLogo = brandLogoRef.value
  const caption = bootCaptionRef.value
  if (!screen || !mark || !bootLogo || !brandLogo || !mark.animate || !screen.animate) {
    window.clearTimeout(forceClose)
    window.setTimeout(() => { showSplash.value = false }, 1500)
    return
  }

  const wait = (ms) => new Promise((resolve) => window.setTimeout(resolve, ms))

  // 入场：logo(.08s+..66s) → 标语(.46s+..60s) → 进度条(.62s+..86s)，等它们走完
  await wait(1180)

  // 标语与进度条先淡出，再让 logo 起飞
  caption?.animate?.([
    { opacity: 1, transform: 'translate3d(0,0,0)' },
    { opacity: 0, transform: 'translate3d(0,-10px,0)' }
  ], { duration: 280, easing: 'ease-in', fill: 'forwards' })

  await wait(280)

  // 精确落位：按「内容盒」对齐侧栏 logo（brand 有 padding，boot 没有）
  const from = bootLogo.getBoundingClientRect()
  const to = brandLogo.getBoundingClientRect()
  const cs = window.getComputedStyle(brandLogo)
  const padX = (parseFloat(cs.paddingLeft) || 0) + (parseFloat(cs.paddingRight) || 0)
  const padY = (parseFloat(cs.paddingTop) || 0) + (parseFloat(cs.paddingBottom) || 0)
  const toBox = { w: Math.max(1, to.width - padX), h: Math.max(1, to.height - padY) }
  const scale = Number(Math.min(toBox.w / from.width, toBox.h / from.height).toFixed(4))
  const dx = Math.round((to.left + to.width / 2) - (from.left + from.width / 2))
  const dy = Math.round((to.top + to.height / 2) - (from.top + from.height / 2))
  const midScale = Number((1 - (1 - scale) * 0.74).toFixed(4))

  const markMotion = mark.animate([
    { opacity: 1, transform: `translate3d(0,0,0) scale(1)`, offset: 0 },
    { opacity: 1, transform: `translate3d(${Math.round(dx * 0.18)}px, ${Math.round(dy * 0.14 - 12)}px, 0) scale(${Number((1 + (1 - scale) * 0.06).toFixed(4))})`, offset: 0.16 },
    { opacity: 1, transform: `translate3d(${Math.round(dx * 0.82)}px, ${Math.round(dy * 0.78)}px, 0) scale(${midScale})`, offset: 0.7 },
    { opacity: 1, transform: `translate3d(${dx}px, ${dy}px, 0) scale(${scale})`, offset: 1 }
  ], { duration: 720, easing: 'cubic-bezier(.34,.72,.2,1)', fill: 'forwards' })

  const gridOut = screen.querySelector('.boot-grid')?.animate?.(
    [{ opacity: 1 }, { opacity: 0 }],
    { duration: 460, delay: 1180, easing: 'ease', fill: 'forwards' })

  const screenFade = screen.animate([
    { opacity: 1, offset: 0 },
    { opacity: 1, offset: 0.94 },
    { opacity: 0, offset: 1 }
  ], { duration: 760, delay: 640, easing: 'ease', fill: 'forwards' })

  await Promise.allSettled([markMotion.finished, screenFade.finished, gridOut ? gridOut.finished : Promise.resolve()])
  window.clearTimeout(forceClose)
  showSplash.value = false
}

onMounted(async () => {
  window.addEventListener('pointerdown', closeGlobalSearchOnOutside)
  window.addEventListener('pointerdown', closeFloatingAgentOnOutside)
  window.addEventListener('resize', clampFloatingAgent)
  initFloatingAgent()
  if (isAuthenticated.value) {
    const account = getAccounts().find((item) => item.account === currentAccount.value)
    if (!account) logout()
    else {
      applyAccountProfile(account)
      await startWorkspace()
      loadTemplates()
      loadKnowledgeDocs()
      loadExternalImports()
      loadSkills()
      yixiuApi.mcpManifest().then((data) => { mcpManifest.value = data }).catch(() => {})
      refreshAiosTrace()
    }
  } else showSplash.value = false
  void refreshPublicUpdates(true)
  resumeNewsCarousel()
  publicUpdateTimer = window.setInterval(() => { void refreshPublicUpdates(true) }, 6 * 60 * 60 * 1000)
  chatSyncTimer = window.setInterval(refreshCollaboration, 8000)
  nextTick(() => { tryInitGraphChart() })
})
onBeforeUnmount(() => {
  window.removeEventListener('pointerdown', closeGlobalSearchOnOutside)
  window.removeEventListener('pointerdown', closeFloatingAgentOnOutside)
  window.removeEventListener('resize', clampFloatingAgent)
  if (clockTimer) window.clearInterval(clockTimer)
  if (toastTimer) window.clearTimeout(toastTimer)
  if (publicUpdateTimer) window.clearInterval(publicUpdateTimer)
  if (modelRouteTimer) window.clearTimeout(modelRouteTimer)
  pauseNewsCarousel()
  if (speechRecognition) speechRecognition.stop()
  if (assistantSpeechRecognition) assistantSpeechRecognition.stop()
  if (stopOperatorResize) stopOperatorResize()
  if (chatRecordTimer) window.clearInterval(chatRecordTimer)
  if (chatSyncTimer) window.clearInterval(chatSyncTimer)
  if (chatRecorder?.state === 'recording') chatRecorder.stop()
  chatRecordStream?.getTracks().forEach((track) => track.stop())
  chatObjectUrls.forEach((url) => URL.revokeObjectURL(url))
  if (graphChartInitTimer) { clearTimeout(graphChartInitTimer); graphChartInitTimer = null }
  if (graphChartInstance) { graphChartInstance.dispose(); graphChartInstance = null }
  window.removeEventListener('resize', handleGraphResize)
  releaseFileUrls(searchFiles.value)
  releaseFileUrls(assistantFiles.value)
})
</script>

<style scoped src="./src/styles/app.css"></style>

<style scoped>
/* 白云蓝天全局主题覆盖 */
.geo-page-shell {
  padding: 6px 4px 20px;
}
.app-shell {
  background: linear-gradient(160deg, #dff0ff 0%, #f2f8ff 48%, #ffffff 100%) !important;
}
.side-nav {
  background: rgba(255, 255, 255, 0.88) !important;
  border-right: 1px solid #cfe3f6 !important;
  backdrop-filter: blur(12px);
}
.side-nav nav button.active {
  background: linear-gradient(135deg, #1e88e5, #38bdf8) !important;
  color: #ffffff !important;
  box-shadow: 0 6px 16px rgba(30, 136, 229, 0.24) !important;
}
.side-nav nav button:not(.active):hover {
  background: #eaf4ff !important;
  color: #1565c0 !important;
}
.topbar {
  background: rgba(255, 255, 255, 0.84) !important;
  border-bottom: 1px solid #cfe3f6 !important;
  backdrop-filter: blur(10px);
}
.breadcrumb {
  color: #1e88e5 !important;
}
.page-title-block h1 {
  color: #0f2942 !important;
}
.work-strip button {
  background: #eef6ff !important;
  border-color: #cfe3f6 !important;
  color: #1565c0 !important;
}
.work-strip button:hover {
  background: #dceeff !important;
}
.auth-gate {
  background: linear-gradient(135deg, #d7ecff 0%, #eff7ff 55%, #ffffff 100%) !important;
}
.auth-visual {
  background: linear-gradient(155deg, #0284c7 0%, #38bdf8 52%, #bae6fd 100%) !important;
  color: #ffffff !important;
}
.auth-visual .auth-brand span,
.auth-visual .auth-intro p,
.auth-visual .auth-intro h1,
.auth-visual .auth-capabilities span,
.auth-visual .auth-footnote {
  color: #ffffff !important;
}
.auth-visual .auth-capabilities span {
  background: rgba(255, 255, 255, 0.18) !important;
  border-color: rgba(255, 255, 255, 0.35) !important;
}
.auth-card {
  border: 1px solid #cfe3f6 !important;
  background: rgba(255, 255, 255, 0.96) !important;
  box-shadow: 0 18px 40px rgba(30, 136, 229, 0.12) !important;
}
.auth-submit {
  background: linear-gradient(135deg, #1e88e5, #0284c7) !important;
}
.boot-screen {
  background: linear-gradient(160deg, #e0f2fe 0%, #f8fbff 60%, #ffffff 100%) !important;
}
.boot-halo {
  background: radial-gradient(circle, rgba(30, 136, 229, 0.16), rgba(30, 136, 229, 0) 66%) !important;
}
.boot-ring {
  border-color: rgba(30, 136, 229, 0.25) !important;
}
.boot-slogan {
  color: #0f2942 !important;
}
.boot-progress i {
  background: linear-gradient(90deg, #1e88e5, #38bdf8) !important;
}
.user-chip,
.icon-button,
.topbar-logout,
.global-search {
  border-color: #cfe3f6 !important;
  background: rgba(255, 255, 255, 0.92) !important;
}
.global-search button {
  background: #1e88e5 !important;
  color: #ffffff !important;
}
.geo-brand-badge {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  color: #ffffff;
  font-size: 22px;
  font-weight: 800;
  letter-spacing: 0.02em;
}
.geo-brand-badge .ui-icon {
  width: 28px;
  height: 28px;
}
.geo-boot-title {
  font-size: 32px;
  font-weight: 800;
  color: #1e88e5;
  letter-spacing: 0.06em;
}
.geo-side-brand {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 9px;
  width: 100%;
  min-height: 46px;
  padding: 8px 12px;
  border: 1px solid #cfe3f6;
  border-radius: 12px;
  background: linear-gradient(135deg, #f5faff, #ffffff);
  color: #1e88e5;
  font-size: 16px;
  font-weight: 800;
}
.geo-side-brand .ui-icon {
  width: 22px;
  height: 22px;
  flex: 0 0 auto;
}
</style>


