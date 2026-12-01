# 存钱罐页验收

日期：2026-11-13。参考图：`docs/design-reference/存钱罐.jpg`（1672×941），分层素材规格见 `docs/savings-jar-asset-spec.md`。

## 页面结构

| 区域 | 内容 |
| --- | --- |
| 左页 | 标题区与本月记账左页标题同坐标同尺寸：54px 图标在 x=487/y=259，39px 黑体标题在 x=551/y=267（1672×941 实测），底部一条 3px 棕色分隔线；下方是 `SavingsJar` 组件：底座、后层玻璃、被内腔蒙版裁切的绿宝石层、前层玻璃四层叠加，底座铭牌左对齐显示「总储蓄：<放大绿宝石><像素数字>」；罐体两侧有装饰闪光（尊重 `prefers-reduced-motion`） |
| 右页（左右两页对称分栏，右页卡片左缘距中间书脊约 18px、右缘距书页装饰边约 12px，不跨越书脊也不越过书本） | 标靶图标 + 「储蓄目标」，右上「编辑」；显示目标名称、`目标：<绿宝石><金额>`、进度条（绿色填充 + 中央 `当前 / 目标` 像素数字），进度条带 `role="progressbar"` 与百分比 aria 值；未设置目标时目标值显示「未设置」、进度条内显示「还没有设置储蓄目标」 |
| 右页 · 快速操作 | 羽毛图标 + 「快速操作」；绿色「+ 存入」与红色「− 取出」按钮，余额为 0 时取出按钮禁用 |
| 右页 · 最近记录 | 绿宝石图标 + 「最近记录」；最新 8 条储蓄流水，标签「存入 / 取出」+ 备注（无备注时显示日期）+ 带符号像素金额，列表内部滚动 |
| 弹窗 | 存入 / 取出：金额（两位小数校验）+ 备注；目标编辑：名称 + 目标金额。金额非法、超出余额、请求失败都会在弹窗内用中文提示 |

绿宝石层数量只表达视觉密度：按「余额 / 目标」比例铺 1–14 颗，不代替金额；真实金额始终以服务端返回的十进制字符串为准。存取成功后页面用接口返回的新汇总刷新，并触发成就统计重新拉取（储蓄类成就因此可解锁）。

## 数据来源

新增接口（契约见 `docs/api-contract.md`）：

- `GET /api/v1/savings`：`{currency, balance, total_deposited, total_withdrawn, goal: {name, target_amount}|null, entries: [...]}`
- `POST /api/v1/savings/deposits`、`POST /api/v1/savings/withdrawals`：`{amount, note?, occurred_at?}`，返回同样的汇总；取出超过余额返回 422 且不写入
- `PUT /api/v1/savings/goal`：`{name, target_amount}`

储蓄流水记在 `savings_entries`，目标在 `savings_goals`（每用户一条），迁移 `0004_savings`。存入/取出是内部资金划转，**不计入**普通收入、支出、预算与月结余；`GET /achievements/stats` 现在返回真实 `savings_total`（余额）与 `savings_goal_completed`，储蓄类成就与「梦想实现」因此可正常统计。

## 截图

| 状态 | 截图 |
| --- | --- |
| 默认（1672×941，余额 3,450 / 目标 5,000） | [savings-1672.png](visual-evidence/savings-1672.png) |
| 1366×768 | [savings-1366.png](visual-evidence/savings-1366.png) |
| 1920×1080 | [savings-1920.png](visual-evidence/savings-1920.png) |
| 420×900（单列堆叠） | [savings-420.png](visual-evidence/savings-420.png) |
| 存入弹窗 | [savings-dialog.png](visual-evidence/savings-dialog.png) |

截图数据由 `frontend/tools/capture-ui.mjs --seed-savings` 写入测试账号 `visual_qa`：首次运行时设置目标「新键盘 / 5,000」并存入 5 笔共 3,450（余额不为 0 时不重复写入）。

## 验证结果

- 后端 `pytest` **26/26** 通过，其中新增 `tests/test_savings_api.py` 7 项：未登录 401、空账户零余额、存取后余额与流水、超余额取出 422、非法金额 422、目标保存与读取、账户隔离。
- 前端 Vitest **27/27** 通过；Playwright **2/2** 通过；`npm run build`（含 vue-tsc）通过；浏览器脚本错误 0。
- 浏览器冒烟（真实接口 + 真实页面）：存入 10.00 → 铭牌 3,450 → 3,460、最近记录出现「存入 冒烟测试 +10」；取出 999,999.00 → 弹窗提示「取出的金额不能超过当前储蓄余额」；再取出 10.00 → 回到 3,450。
- MySQL 已执行 `alembic upgrade head`（0003 → 0004_savings），`savings_entries` / `savings_goals` 表已创建。

## 与参考图仍有的差异

1. 参考图的绿宝石堆更满、更密集；这里按余额比例放 1–14 颗，余额很高时也不会铺满整罐（避免用数量暗示精确金额）。
2. 参考图目标卡右侧有一个键盘物品图标，当前没有对应素材，只显示目标名称与金额。
3. 参考图罐体周围的闪光更多；这里用两个 CSS ✦ 点缀，减少动效时静止显示。
4. 未实现「达成目标时自动提示/庆祝」，只在成就页的「梦想实现」里体现。
