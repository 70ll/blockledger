# BlockLedger 后端

Python 3.14、FastAPI、SQLAlchemy 2.x、MySQL 和 Alembic 后端。第二阶段已包含账户登录、分类、账目、月度预算和汇总。健康检查不访问数据库；业务接口需要数据库与迁移就绪。

## 本地运行

在 `backend/` 目录执行（PowerShell）：

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
# 编辑 .env，填入已有本地 MySQL 用户的真实连接信息
python -m alembic upgrade head
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

访问 `http://127.0.0.1:8000/api/v1/health`，应返回 `{"status":"ok"}`。前端 Vite 将 `/api` 代理到 `http://127.0.0.1:8000`。注册、登录、账目和预算接口见项目根目录的 `docs/api-contract.md`。

## 数据库与迁移

在 `.env` 中把 `<set-local-password>` 换成已有本地 MySQL 用户的真实密码，并按本机实际情况修改用户名、数据库名和端口。示例采用 `mysql+pymysql` 驱动，直连 `127.0.0.1:3306`，不依赖 Docker。不要将真实密码提交到仓库。确认数据库和用户已存在后，在 `backend/` 目录执行：

```powershell
python -m alembic upgrade head
```

`0001_initial` 是空迁移；`0002_ledger_core` 建立 `users`、`categories`、`transactions`、`monthly_budgets`、`auth_sessions` 五张表。Alembic 和应用读取同一个 `DATABASE_URL`。离线生成 MySQL SQL 不连接数据库：

```powershell
python -m alembic upgrade head --sql
```

## 测试

```powershell
python -m pytest
```

自动测试使用 SQLite 临时数据库覆盖应用数据库依赖，不要求本机 MySQL 可用。2026-11-12 已另行完成本地 MySQL 8.4.10 的在线迁移、业务写入和读取验证，具体证据见 `docs/test-plan.md`。
