# 第二阶段：账户与本月账目闭环

## 已确认规则

- 默认币种 CNY，界面用绿宝石表示金额，1 元为 1 个显示单位。金额在 MySQL 使用 `DECIMAL(15,2)`，Python 使用 `Decimal`，API 使用两位小数的十进制字符串。
- 本月实际结余 = 当月实际收入 − 当月实际支出。`planned_income` 是计划值，不进入实际收入或结余。
- 储蓄存入和取出是内部资金划转，不属于普通收入或支出。储蓄账户和流水留待后续阶段实现，不用普通账目伪装。
- 用户默认时区 `Asia/Shanghai`；发生和创建时间以 UTC 存储，月度查询先按用户时区确定半开区间 `[月初, 下月初)`，再转换为 UTC 过滤。
- 历史按年月过滤同一张 `transactions` 表，不为每月建表。

## 本阶段表结构

| 表 | 主要字段 | 约束与索引 |
| --- | --- | --- |
| `users` | `id BIGINT`、`username VARCHAR(64)`、`password_hash VARCHAR(255)`、`currency VARCHAR(3)`、`timezone VARCHAR(64)`、`created_at_utc DATETIME` | PK；用户名唯一 |
| `categories` | `id BIGINT`、`user_id BIGINT`、`kind VARCHAR(8)`、`name VARCHAR(64)` | FK `users.id`；`(user_id, kind, name)` 唯一；按用户和类型查询索引；同用户内类别 ID 可供复合外键引用 |
| `transactions` | `id BIGINT`、`user_id BIGINT`、`category_id BIGINT`、`kind VARCHAR(8)`、`amount DECIMAL(15,2)`、`occurred_at_utc DATETIME`、`note TEXT`、审计时间 | FK `users.id`；分类必须属于同一用户；金额为正、类型仅收入/支出；`(user_id, occurred_at_utc)` 索引 |
| `monthly_budgets` | `id BIGINT`、`user_id BIGINT`、`month DATE`、`planned_income DECIMAL(15,2)`、`expense_budget DECIMAL(15,2)` | FK `users.id`；`(user_id, month)` 唯一；金额非负；`month` 为用户时区本地月份第一天 |
| `auth_sessions` | `id BIGINT`、`user_id BIGINT`、`token_hash`、`expires_at_utc DATETIME`、`created_at_utc DATETIME` | FK `users.id`；令牌摘要唯一；按用户和到期时间索引；不存明文 bearer token |

`accounts`、`savings_transactions`、`savings_goals`、`achievements`、`user_achievements` 仅预留设计，不在本阶段建表。用户隔离同时通过认证依赖、查询条件和跨用户分类约束落实。不同用户同名分类可以共存。

## 实施顺序与验收

1. 后端创建模型、迁移、认证和分类；测试注册、登录与跨用户隔离。
2. 后端实现账目 CRUD、月度查询、预算和汇总；测试精度、跨月边界、编辑删除后的汇总。
3. 前端在现有书本内接入登录、账目和预算，操作成功后重新读取服务端列表与汇总，刷新后从持久化数据重建界面。
4. 运行 Alembic、Pytest、Vitest、类型检查、构建和实际 HTTP 联调；只有连接真实 MySQL 并重启验证后，才将 MySQL 持久化记为通过。

## 约束

不加入复杂动画、Redis、PixiJS 或成就业务；不把 `docs/design-reference/` 的整页预览图当运行时素材，也不更换现有书本布局。视觉还原可以继续细化，但本阶段以可验证的业务闭环为验收重点。
