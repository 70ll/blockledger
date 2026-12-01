# BlockLedger 架构方案

## 系统边界

```mermaid
flowchart LR
  Browser[Vue 3 + Pinia + Router] -->|/api/v1| FastAPI[FastAPI API]
  FastAPI --> Service[业务服务]
  Service --> ORM[SQLAlchemy]
  ORM --> MySQL[(MySQL)]
  Alembic[Alembic 迁移] --> MySQL
```

`frontend/` 是 Vite 单页应用，开发时代理 `/api` 到 `http://127.0.0.1:8000`；生产部署需将同一路径转发到 FastAPI。页面由 `views` 组合 `components`；`Sidebar.vue` 管理主导航，`BookLayout.vue` 管理书本外壳。`docs/design-reference/` 保存整体预览图；`frontend/src/assets/minecraft/` 仅用于运行时素材，二者不混放。

`backend/` 按 `api`、`schemas`、`services`、`repositories`、`models`、`db`、`core` 分层。`db` 提供数据库连接和会话，`core` 提供配置；`api` 处理 HTTP，`schemas` 定义输入输出，`services` 保存月界和金额格式等业务规则，`models` 定义持久化结构。`repositories` 目前只有预留目录，现阶段 API 使用 SQLAlchemy 会话直接查询。Alembic 从同一 `DATABASE_URL` 读取数据库连接参数。

## 已实现的数据与接口

阶段一建立 `GET /api/v1/health`，响应 `200 {"status":"ok"}`，不访问数据库。阶段二增加用户、分类、账目、月度预算与认证会话五张表，并提供注册、登录、分类查询、账目 CRUD、月度预算和汇总接口；准确路径和输入输出见 `api-contract.md`。用户隔离由 Bearer 身份验证、查询中的 `user_id` 条件及账目分类复合外键共同保证。金额为 `DECIMAL(15,2)` / Python `Decimal` / API 十进制字符串；预计收入不参与实际结余。

## 后续数据域

`accounts`、`savings_transactions`、`savings_goals`、`achievements`、`user_achievements` 留待后续阶段。储蓄转入转出是内部划转，不进入普通账目。当前默认币种为 CNY，默认时区为 `Asia/Shanghai`；UTC 存储账目时间，月度筛选依据用户时区转换为 UTC 半开区间。往期账本按年月筛选同一张账目表。

## 部署与运行

本地 FastAPI 通过 `backend/.env` 中的 `DATABASE_URL` 连接 MySQL。Windows 本机 MySQL 可使用 `127.0.0.1:3306`；`compose.yaml` 保留为可选容器方案，不是运行依赖。`.env.example` 是模板，真实 `.env` 不提交。在线迁移和真实持久化验收必须在配置有效账号后执行。
