# BlockLedger API 契约

## 第一阶段已实现

| 方法 | 路径 | 响应 | 说明 |
| --- | --- | --- | --- |
| GET | `/api/v1/health` | `200 {"status":"ok"}` | 不检查 MySQL，供工程 smoke test 使用 |

前端开发服务器代理 `/api`。JSON 响应统一使用 UTF-8。

## 第二阶段接口合同（实施中）

除注册、登录和健康接口外，均需 `Authorization: Bearer <access_token>`。登录令牌是不透明随机值，服务端仅存摘要及到期时间；密码以带随机盐的 PBKDF2-HMAC-SHA256 哈希保存。未登录返回 401，跨用户资源按未找到处理为 404。

| 方法 | 路径 | 输入 | 输出 |
| --- | --- | --- | --- |
| POST | `/api/v1/auth/register` | `username`, `password` | 201 `User {id,username}` |
| POST | `/api/v1/auth/login` | `username`, `password` | `access_token`, `token_type: "bearer"` |
| GET | `/api/v1/auth/me` | Bearer token | `User {id,username}` |
| GET | `/api/v1/categories?kind=income\|expense` | Bearer token；`kind` 可选 | `Category[] {id,name,kind}` |
| GET | `/api/v1/transactions?month=YYYY-MM` | Bearer token；月份必填 | `Transaction[]` |
| POST | `/api/v1/transactions` | `kind`, `amount`, `category_id`, `occurred_at` 可选, `note` 可选 | 201 `Transaction` |
| GET / PATCH / DELETE | `/api/v1/transactions/{id}` | Bearer token；PATCH 为可更新字段 | 200 `Transaction` / 204 无内容 |
| GET / PUT | `/api/v1/budgets/{month}` | Bearer token；PUT 为 `planned_income`, `expense_budget`, `savings_goal` | `Budget {month,planned_income,expense_budget,savings_goal}` |
| GET | `/api/v1/summary?month=YYYY-MM` | Bearer token；月份必填 | `Summary {month,currency,actual_income,actual_expense,balance,planned_income,expense_budget}` |

`Transaction` 为 `{id,kind,amount,category_id,occurred_at,note}`。所有金额输入、输出都是两位小数的十进制字符串；`kind` 只允许 `income` 或 `expense`，金额必须为正。时间字段为含时区 ISO 8601，响应统一 UTC `Z`。本月实际结余 `balance = actual_income - actual_expense`；`planned_income` 与 `savings_goal` 均不进入实际值。`savings_goal` 是用户按月保存的目标金额，不代表已存入存钱罐；旧版预算 PUT 省略该字段时保留已有目标。没有单独月表，按用户时区月界查询同一张 `transactions` 表。储蓄划转不通过普通账目 API 表示。

## 第三阶段：成就与统计接口

| 方法 | 路径 | 输入 | 输出 |
| --- | --- | --- | --- |
| GET | `/api/v1/achievements/stats` | Bearer token | `AchievementStats` |
| GET | `/api/v1/statistics?period=YYYY\|YYYY-MM` | Bearer token；`period` 必填 | `Statistics` |

`Statistics` 为 `{period, scope, currency, totals:{income,expense,balance}, buckets:[{key,income,expense,balance}], categories:[{name,kind,amount}]}`。

- `scope` 由 `period` 长度决定：四位年份返回 `year`，`YYYY-MM` 返回 `month`；其它格式一律 422。
- 年度返回 12 个月桶（`key` 形如 `2026-01`），月度返回当月每日桶（`key` 形如 `2026-03-05`）；没有账目的桶也返回，值为 `"0.00"`。
- 统计在用户时区（`users.timezone`，默认 `Asia/Shanghai`）内归集；跨年/跨月边界按本地时区计算。
- `categories` 按金额降序，包含收入与支出两类；前端饼图优先取支出，没有支出时退回收入。
- 金额同样是两位小数字符串；`balance = income - expense`，不涉及预算与储蓄。

### AchievementStats

`AchievementStats` 为 `{currency, transaction_count, active_days, current_streak_days, longest_streak_days, months_with_records, budget_months, on_budget_streak_months, balanced_months, savings_total, savings_supported, savings_goal_completed}`。

- 只返回当前认证用户的事实；统计在用户时区内按自然日、自然月归集，与月账本的月界一致。
- `current_streak_days` 从最近一个有记账的日期往前数；`longest_streak_days` 取历史最长连续天数。
- `budget_months` 只统计至少有一项预算金额大于 0 的月份；`balanced_months` 只统计有账目且收入减支出非负的月份。
- `on_budget_streak_months` 要求「一直到最近一个有预算的月份都没有超支」，最近一个月超预算即归零。
- 储蓄接口接入后，`savings_total` 是储蓄流水汇总出的余额（存入减取出），`savings_supported` 恒为 `true`；`savings_goal_completed` 表示「当前余额已达到储蓄目标金额」。
- 成就名称、条件与解锁阈值保存在前端 `frontend/src/features/achievements.ts`；「查看 12 个月的统计」由统计页本地记录，当前恒为 0。

## 储蓄接口

| 方法 | 路径 | 输入 | 输出 |
| --- | --- | --- | --- |
| GET | `/api/v1/savings` | Bearer token | `Savings` |
| POST | `/api/v1/savings/deposits` | `{amount, note?, occurred_at?}` | `Savings`（201） |
| POST | `/api/v1/savings/withdrawals` | `{amount, note?, occurred_at?}` | `Savings`（201） |
| PUT | `/api/v1/savings/goal` | `{name, target_amount}` | `Savings` |

`Savings` 为 `{currency, balance, total_deposited, total_withdrawn, goal: {name, target_amount}|null, entries: [{id, kind, amount, occurred_at, note}]}`。

- `balance = total_deposited - total_withdrawn`；`entries` 按时间倒序返回最近 8 条。
- 金额同样是两位小数字符串且必须为正；取出金额超过当前余额返回 422，不写入任何记录。
- 存入/取出是内部资金划转，不写入 `transactions`，因此不影响普通收入、支出、预算与月结余。
- `goal` 每用户一条，`PUT /savings/goal` 不存在时创建、存在时覆盖；`target_amount` 允许为 `"0.00"`。
- 表：`savings_entries`（储蓄流水）、`savings_goals`（储蓄目标），迁移 `0004_savings`。

## 往期账单接口

| 方法 | 路径 | 输入 | 输出 |
| --- | --- | --- | --- |
| GET | `/api/v1/months` | Bearer token | `MonthSummary[]` |

`MonthSummary` 为 `{month, transaction_count, income, expense, balance}`。

- 按用户时区（`users.timezone`，默认 `Asia/Shanghai`）把账目归到自然月，只返回有账目的月份，最新月份在前。
- 金额为两位小数字符串，`balance = income - expense`；`transaction_count` 是该月账目笔数。
- 前端书架按返回顺序排布书本，点击书本再用 `GET /transactions?month=` 读取该月流水。

## 第二阶段以外的接口候选，尚未定稿或实现

| 领域 | 建议路径 | 待确认事项 |
| --- | --- | --- |
| 统计 | `/api/v1/statistics` | 时区、币种、分类规则 |
| 成就 | `/api/v1/achievements`（解锁记录） | 是否需要服务端持久化解锁时间与回溯规则；当前只按事实实时推导 |
| 设置 | `/api/v1/settings`、`/backup` | 提醒渠道、备份格式 |

储蓄与统计已按上文实现；此表保留其余尚未定稿的接口边界。
