# 一休系统

## 当前 GIS 版本：光域 · 光伏选址内部预审

双击项目根目录的 **启动光域.cmd**，浏览器访问 **http://127.0.0.1:5000**。再次启动会复用正在运行的服务，停止请双击 **停止光域.cmd**；关闭浏览器不会删除项目或停止服务。首次准备环境需要联网安装依赖，安装完成后正常 GIS 分析与本地图显示不依赖网络。

当前网页为 `frontend/src/PvWorkbench.vue`，专用服务入口为 `server/backend/pv_app.py`，由同一地址提供网页及接口。工作区为 **项目总览 / 数据预检 / 空间方案 / 影像研判 / 复核成果**。空间方案支持修订红线再审；影像研判包含真实案例、自动/手动工具链、问题清单、内部处置和完整证据包。不需要启动旧 MySQL、Docker、视觉模型或额外前端服务。

启动条件、完整操作流程、天工工具能力、数据口径和备份方式见 [光伏预审使用说明](docs/architecture/PV_REVIEW_GUIDE.md)，本轮检查见 [改造与验收记录](docs/architecture/COMPETITION_REVIEW.md)。

真实案例的分析、数据来源及能力边界见 [遥感扩展说明](docs/architecture/REMOTE_SENSING_EXTENSION.md)。

本机已生成可直接阅览的 [天岗湖案例报告](artifacts/tiangang/report.html)、[专题图 PDF](artifacts/tiangang/thematic.pdf) 和 [完整影像证据包](artifacts/tiangang/evidence.zip)，使用口径与复现路径见 [案例材料说明](artifacts/tiangang/README.md)。

以下内容为原一休系统的历史结构和开发说明；运行当前 GIS 版本请使用上面的入口。

一休是 Vue 前端、Flask 后端和 MySQL 数据库组成的 AI 协作系统。本文记录代码包结构、运行入口和依赖锁定方式。

## 目录结构

```text
.
├── frontend/                      Vue 页面、API 客户端和静态资源
│   ├── App.vue                    应用入口组件
│   ├── src/                       api、components、data、lib、styles、utils、views
│   ├── static/                    agents、icons、manuals、test-data 等资源
│   └── test/                      前端检查脚本
├── server/
│   ├── backend/                   Flask API、AIOS、服务、路由和后端测试
│   │   ├── data/                  本地运行数据库和数据文件
│   │   └── requirements.lock.txt  Docker 使用的完整后端依赖锁
│   ├── database/                  SQL schema 与数据库迁移
│   └── map-agent/                 独立地图智能体及其依赖锁
├── docs/architecture/             架构方案文档
├── Dockerfile                     后端镜像
├── docker-compose.yml              后端与 MySQL 编排
└── README.md
```

`frontend/static/test-data/` 保存人工检查用样例；`server/backend/data/` 和 `server/backend/aios_arch/data/` 保存 SQLite 运行数据。不要把这些数据库当成构建缓存清理。

## 技术栈

版本按 2026-12-16 核对：Node.js 26.15.0、npm 11.21.3、Vue 3.5.47、Vite 8.4.4、`@vitejs/plugin-vue` 6.1.1、ECharts 6.1.0；Python 3.15.3、Flask 3.1.3、FastAPI 0.168.1、LangChain 1.7.0、MySQL 8.4.13.1 LTS。

前端 `package-lock.json` 锁定 npm 依赖。后端、地图智能体和外卖模块分别使用相邻目录中的 `requirements.lock.txt`，所有版本和制品哈希均已固定。

## 历史统一服务启动（当前 GIS 版无需使用）

先在项目根目录复制 `.env.example` 为 `.env`，再填入强密码和所需 API 密钥。不要把真实密钥提交到代码包。

PowerShell 窗口一：启动后端和 MySQL：

```powershell
docker compose up --build
```

PowerShell 窗口二：启动前端：

```powershell
Set-Location frontend
npm ci
npm run dev
```

前端开发服务器会连接本机 `127.0.0.1:5000` 的 API。生产前端构建命令为 `npm run build`，静态资源会复制到 `frontend/dist/static/`。

## 更新 Python 依赖锁

在对应服务目录修改 `requirements.txt` 后，使用 uv 重新解析并提交生成的锁文件：

```powershell
uv pip compile requirements.txt --python-version 3.15 --python-platform x86_64-unknown-linux-gnu --generate-hashes --upgrade --output-file requirements.lock.txt
```

升级数据库镜像前，应先备份已有 `mysql_data` 卷并检查升级兼容性；Compose 配置已指向 MySQL 8.4 LTS，本次整理没有启动容器或迁移数据库。
