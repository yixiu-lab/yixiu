# 一休项目架构与下游规划交接说明

> 用途：把现有项目的结构和可复用设计交给另一位智能体，为“【新系统主题】”做独立规划。
> 依据：当前源码、配置与 README，检查日期：2026-12-16。这里描述的是代码现状；旧方案文档中的建议不等同于已经完成的实现。

## 1. 项目概览

项目名称为“一休”。当前前端品牌和主要页面已采用“AI 原生项目协作与团队记忆系统”的定位，围绕项目工作台、任务协作、上下文组装、Agent、团队资产和 Eval 等概念组织界面。

它适合作为新系统的**前端框架与交互样式参考**，但不应把现有业务对象直接视为新系统的数据模型。当前代码同时包含：

- 一套面向项目协作的 Vue 工作台界面；
- Flask 统一后端，其中 /api/yixiu 提供一休 Web 的业务编排接口；
- 多个历史服务路由，包括饮食健康、餐饮、外卖、社区等；
- 演示数据与 API 回退逻辑，以及 SQLite、MySQL 两种数据存储路径。

## 2. 目录结构

~~~text
项目根目录/
├── README.md                       # 运行方式、锁定版本和目录说明
├── Dockerfile                      # Flask 后端镜像
├── docker-compose.yml              # 后端 + MySQL
├── .env.example                    # 环境变量模板
├── docs/architecture/
│   ├── PROJECT_OVERVIEW_HANDOFF.md # 本交接说明
│   └── TEAM_MEMORY_OS_REDESIGN.md  # 从旧检修系统转向 TeamMemory OS 的方案稿
├── frontend/
│   ├── index.html                  # HTML 壳；加载 /src/main.js
│   ├── App.vue                     # Vue 根组件、主导航和大部分页面
│   ├── src/
│   │   ├── main.js                 # 当前生效的 Vue 挂载入口
│   │   ├── api/yixiuWeb.js         # /api/yixiu 请求封装和部分 mock 回退
│   │   ├── data/yixiuMock.js       # 演示用用户、任务、Agent、知识等数据
│   │   ├── components/EChart.vue   # ECharts 封装
│   │   ├── views/ServiceDesk.vue   # 服务台独立页面
│   │   ├── styles/                 # 全局样式与根组件样式
│   │   ├── lib/                    # ECharts 初始化
│   │   └── utils/                  # Markdown 等工具
│   ├── static/                     # Logo、Agent 头像、图标、手册、样例等静态资源
│   ├── scripts/                    # 构建辅助脚本
│   ├── test/                        # 前端检查脚本
│   └── package.json / package-lock.json / vite.config.ts
└── server/
    ├── backend/
    │   ├── unified_app.py          # Flask 统一应用与 Blueprint 注册
    │   ├── routes/                 # 各 API Blueprint；含 routes/yixiu.py
    │   ├── services/               # AI 网关、模型路由、检索、解析等服务
    │   ├── aios_arch/              # AIOS 网关、MCP/A2A、Memory、Trace 等
    │   ├── miniclaw/               # 天工智能体网关
    │   ├── RAG/ prompts/           # 检索和提示词资源
    │   ├── data/                   # SQLite 运行库和本地数据
    │   ├── scripts/ tests/         # 工具脚本与后端检查
    │   └── requirements*.txt       # 后端依赖与锁文件
    ├── database/                   # MySQL schema 与迁移
    ├── map-agent/                  # 独立地图智能体
    └── takeout-agent/              # 独立外卖智能体及依赖
~~~

### 实际入口与容易混淆的文件

- Vite 从 frontend/index.html 加载 frontend/src/main.js，再挂载 frontend/App.vue。项目没有使用 Vue Router；导航由 App.vue 中的 activePage 状态和条件模板完成。
- frontend/main.js 是另一个根目录入口文件，但当前 HTML 没有引用它。它额外导入了 yixiu-ui-polish.css，因此不要仅凭文件存在就认定该样式当前生效。
- frontend/src/styles/yixiu-refinement.css 与 yixiu-ui-polish.css 在当前入口链路中没有被导入。若后续清理样式，先对照页面视觉确认其是否是待启用方案。

## 3. 技术栈和运行方式

以下是仓库 README 与依赖清单声明的版本，代表项目锁定值：

- 前端：Node.js 26.15.0、npm 11.21.3、Vue 3.5.47、Vite 8.4.4、ECharts 6.1.0。
- 后端：Python 3.15.3、Flask 3.1.3；AIOS 目录另含 FastAPI、LangChain 等依赖。
- 部署：Docker Compose 启动 Flask 后端和 MySQL；前端开发时单独运行 Vite，默认端口 5173，后端端口 5000。

关键运行命令见 [README.md](../../README.md)。Dockerfile 的启动目标是 unified_app:create_unified_app()。

### 数据边界

- 一休 Web API 以 /api/yixiu 为前缀；server/backend/routes/yixiu.py 的 _db() 会创建并使用 server/backend/data/yixiu_web.db（SQLite），其业务表由 Python 初始化。
- Compose 同时启动 MySQL，并挂载 server/database/ 下的 schema 文件。统一 Flask 应用还注册饮食健康、餐饮、外卖等旧服务，这些模块沿用各自的 SQL schema/配置。
- 因此，虽然 README 将整体描述为 Vue + Flask + MySQL，一休 Web 的项目协作数据当前明确走 SQLite；MySQL 主要是统一后端中其他服务的存储路径。设计新系统时需要单独决定是否沿用、迁移或统一数据库，不要默认现有所有模块共用 MySQL。

## 4. 前端总体设计

### 可保留的整体框架

1. **登录页与主工作区分离**：登录/注册态有独立的品牌介绍区域；进入系统后显示开屏过渡，再进入工作台。
2. **左侧可收起主导航**：收起后保留图标导航，展开后显示图标和文字。
3. **顶部工作栏**：展示面包屑、当前页面标题，并承载全局搜索、快捷入口和用户操作。
4. **页面内容使用卡片式工作区**：常见布局是 12 列网格，组合统计卡、信息面板、筛选区、表格、步骤流和图表；图表由 ECharts 组件承载。
5. **响应式与长页面滚动**：样式中有多个断点，主内容区域独立滚动；宽表格和复杂工作台会在窄屏调整或横向滚动。
6. **视觉基调**：浅色画布、暖白卡片、细边框、适度圆角和轻阴影；品牌强调色以赭金/琥珀色为主，图表与状态使用青绿、蓝、红等辅助色。整体偏清晰、克制的企业工作台，不是营销落地页。

建议新系统保留以上**外壳、层级、密度和组件节奏**，替换 Logo、品牌文案、导航名称、领域图表与业务组件。新主题若需要不同密度或工作流程，可在规划阶段提出局部调整及理由。

### 当前一级页面

导航在 frontend/App.vue 的 navItems 中定义：

| 页面 | 当前职责 |
| --- | --- |
| 工作台 | 项目概览、状态指标、风险和趋势图 |
| 能力中心 | Agent、Skill、团队资产与能力状态 |
| 任务执行 | 项目任务、人员/Agent 协作、阶段和执行记录 |
| 上下文中心 | 面向任务的搜索与 Context Pack 工作区 |
| 服务台 | 需求体检、自动化评估和提示词库 |
| 个人空间 | 用户资料、个人能力和核查信息 |

多数页面模板与状态逻辑集中在 App.vue；ECharts 和 ServiceDesk 使用异步组件。ServiceDesk.vue 是目前可见的独立业务视图，其余一级页面没有拆成独立 Vue 文件。

### 当前前端的数据模式

src/api/yixiuWeb.js 把浏览器请求发往 /api/yixiu，读取 localStorage 中的登录令牌，并为部分读取接口提供 yixiuMock.js 回退。首页概览、Agent、任务和知识等数据在接口失败或无数据时可能显示演示内容。App.vue 也直接导入了部分 mock 数据。

因此，屏幕上展示的样例项目、任务、Agent 状态和统计值不能自动当作后端真实数据。下游设计应先把新系统的真实数据源、空状态、错误状态和演示模式分开定义。

## 5. 后端结构与接口边界

unified_app.py 创建一个 Flask 应用并注册多组 Blueprint。一休 Web 的业务端集中在 routes/yixiu.py，覆盖概览、任务、知识、文件、成员协作、AIOS Agent/Team/Memory/Approval 等接口；请求客户端集中在 yixiuWeb.js。

同一个后端进程还挂载 MiniClaw（天工）和 aios_arch 网关。services/ 放共享服务实现，routes/ 按路由域拆分。项目中仍保留健康管理、餐饮、外卖等历史业务模块，因此根目录下后端不是只服务当前协作 UI 的纯净服务。

新系统规划阶段可以复用 Flask + Blueprint、API 客户端分层、AIOS/MCP 等能力作为候选；应把旧业务路由是否保留、删除或独立部署列为明确决策。

## 6. 现有设计文档的适用范围

[TEAM_MEMORY_OS_REDESIGN.md](TEAM_MEMORY_OS_REDESIGN.md) 记录了把旧设备检修流程映射为 TeamMemory OS 模块的方案，包括 Project Hub、Context Engine、Task Execution、Team Memory、Memory Evolution、Skill Factory 和 Eval Lab 等。它是改造方案参考，不是当前实现清单；文档开头关于“现有系统本质是设备检修系统”的描述已经落后于当前前端页面和品牌语义。

新系统主题不同的话，只借鉴其“先映射旧模块、再定义目标流程”的规划方法，不要继承 TeamMemory OS 的产品名或业务边界。

## 7. 给新系统规划者的建议

先完成产品与架构规划，再决定是否复用或拆分代码。规划时至少回答：

- 新系统的用户、核心目标和最高频的端到端工作流是什么？
- 当前六个一级页面中，哪些保留、改名、合并、拆分或移除？
- 哪些交互属于可复用外壳，哪些是旧业务内容？
- 新系统的核心实体、状态流、权限角色和审计需求是什么？
- 哪些页面数据是真实持久化，哪些可先做演示；API 与数据表如何对应？
- 是否沿用现有 Flask/AIOS，数据库用 SQLite、MySQL，或分阶段迁移？
- 如何避免把 App.vue 继续扩成巨型单文件；是否先抽离 Layout、导航、页面和通用组件？

建议首轮交付只包括：产品定位、用户与流程、导航信息架构、页面草图描述、核心数据模型、API 边界、复用/替换清单、MVP 阶段和主要风险。待用户确认规划后再实施代码。

## 8. 可复制给下游智能体的提示词

~~~text
请基于“一休”项目现有代码框架，为【填写新系统主题】做系统设计规划。当前项目的结构和事实见 docs/architecture/PROJECT_OVERVIEW_HANDOFF.md，请先阅读该文档，再检查需要引用的源码。

目标是尽量保留一休前端的总体设计：登录与主工作区分离、左侧可折叠导航、顶部标题/搜索工作栏、浅色卡片式工作区、图表与表格组合、现有圆角和间距节奏。可以替换品牌、领域文案、页面模块和数据表现；若建议改动整体骨架，请说明对应的新主题需求。

请先输出规划，不要直接改代码。内容包括：
1. 新系统定位、目标用户与核心价值；
2. 关键用户流程和状态流；
3. 一级导航与每个页面的信息结构；
4. 现有前端模块的保留、改造、替换和新增映射；
5. 核心实体、数据关系、权限角色与审计要求；
6. 前后端模块边界、API 草案和数据持久化建议；
7. MVP 范围、迭代顺序、主要风险及需要我决策的问题。

请区分代码已实现的能力、mock/演示能力和你的设计建议；不要把 mock 数据或旧的 TEAM_MEMORY_OS_REDESIGN.md 方案写成当前已完成事实。若发现目录中存在旧业务路由或多个数据库路径，请明确说明它们对新系统的影响。
~~~

## 9. 关键限制

- 根组件 frontend/App.vue 约 66 万字节，页面、交互状态和大部分业务逻辑高度集中；当前可用作行为参考，但不适合不加拆分地继续叠加新主题。
- 项目协作接口、旧业务 API 和 AIOS 网关共处于同一 Flask 应用；新系统应在规划阶段确定边界。
- SQLite 与 MySQL 并存；迁移数据或复用旧表前先确认实际读写方和备份方案。
- 旧改造文档、前端 mock 和页面展示只说明设计意图或演示效果，不足以证明某项能力已经稳定接入真实业务数据。

