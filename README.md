# BlockLedger · 我的像素账本

Minecraft 原版像素风个人记账 Web 应用。第二阶段的账户、账目、预算与汇总已接入真实 MySQL；第三阶段正在按参考图还原**本月记账**页面。其余五个主页面仍是后续阶段范围。

## 项目结构

```text
blockledger/
├── frontend/
│   ├── public/                      # 需要固定 URL 的公开文件
│   ├── ui-assets/                   # 第三阶段筛选纹理暂存区；不自动进入构建
│   └── src/
│       ├── assets/minecraft/       # 运行时素材入口；textures/ 为用户提供的原始备份
│       ├── components/             # Sidebar、BookLayout、PixelButton 等
│       ├── views/                  # 六个主页面
│       ├── animations/
│       ├── stores/
│       ├── services/
│       └── router/
├── backend/
│   ├── app/{api,models,schemas,services,repositories,db,core}/
│   ├── alembic/
│   └── tests/
├── docs/                       # 设计参考图、需求、UI、动效、架构、接口、计划
├── tests/                      # 跨项目结构检查
├── AGENTS.md
└── compose.yaml
```

## 本地启动（PowerShell）

要求：Node.js、npm、Python 3、MySQL 8.4。开发环境可分别启动前后端；健康接口不需要数据库在线。先在本机创建 `blockledger` 数据库及专用用户，再将实际连接参数写入 `backend/.env`（参考 `backend/.env.example`，不要提交密码）。Windows MySQL 服务通过 `127.0.0.1:3306` 连接。

```powershell
# 可选：使用 Docker 启动本地 MySQL（保留的另一种运行方式）
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
docker compose up -d db
```

```powershell
# 终端 1：后端
Set-Location backend
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
```

```powershell
# 终端 2：前端
Set-Location frontend
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
npm install
npm run dev
```

浏览器访问 Vite 显示的本地地址（默认通常为 `http://localhost:5173`）。健康接口：`http://127.0.0.1:8000/api/v1/health`。前端开发服务器会代理 `/api` 到后端。

若 `8000` 已被旧后端进程占用，可将新后端改为其他端口，并在 `frontend/.env` 中设置 `VITE_API_PROXY_TARGET=http://127.0.0.1:新端口`（参考 `frontend/.env.example`）。重新启动 Vite 后代理才会读取新值。

如果本机端口 5173 无法绑定，可在 `frontend/` 运行 `npm run dev -- --host 127.0.0.1 --port 5174`，并访问命令输出的地址。

## 检查命令

```powershell
Set-Location frontend
npm run build
npm run test
npm run test:e2e
```

```powershell
Set-Location backend
.\.venv\Scripts\python.exe -m pytest
```

```powershell
# 仓库根目录
python tests/verify_structure.py
```

Playwright 首次执行可能需要安装浏览器：在 `frontend/` 下运行 `npx playwright install chromium`。数据库配置和迁移命令见 `backend/README.md`；`compose.yaml` 仅供选择 Docker 时使用。

Windows 上若 Playwright 自动启动的 Vite 服务关闭超时，可先单独启动前端，再在 `frontend/` 中设置 `$env:PLAYWRIGHT_BASE_URL='http://127.0.0.1:前端端口'` 后运行 `npm run test:e2e`；测试会复用该服务。

## 文档与素材

需求与交付阶段见 [需求规格](docs/requirements.md)，视觉约束见 [UI 规格](docs/ui-spec.md)，动效边界见 [动效规格](docs/animation-spec.md)，架构与接口见 [架构方案](docs/architecture.md) 和 [API 契约](docs/api-contract.md)。八张页面预览图在 `docs/design-reference/`，用于视觉校对。本月记账的浏览器截图、差异和验收结果见 [第三阶段视觉验收](docs/ledger-visual-qa.md)。用户提供的原始纹理在 `frontend/src/assets/minecraft/textures/`，筛选副本在 `frontend/ui-assets/minecraft/`；本月记账使用的运行时纹理及图集裁切来源见 [素材来源记录](frontend/src/assets/minecraft/ledger/SOURCE.md)，完整筛选清单与缺口见 [第三阶段素材报告](docs/asset-inventory/phase-three-assets.md)。原始纹理目录不会整体进入前端构建。

