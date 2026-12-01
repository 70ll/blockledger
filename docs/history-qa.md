# 往期账单页验收

日期：2026-11-13。参考图：`docs/design-reference/往期账单.jpg`（1672×941）。视觉母体是 Minecraft 的雕纹书架（chiseled bookshelf）：一格书架上层放三本书、下层三个空格。

## 页面结构

| 区域 | 内容 |
| --- | --- |
| 页头 | 与本月记账左页标题同坐标同尺寸（54px 书本图标在 x=487/y=259，39px 黑体「往期账单」在 x=551/y=267），右侧提示「点击书本查看该月账本」，底部 3px 棕色分隔线 |
| 书架 | 三列书架格；每格是一层雕纹书架，三个书格各放一本账本月书并把格子填满（没有空白格）；木框用 `chiseled_bookshelf_side.png` 平铺 + 内层压边 + 底部暗边 |
| 书本 | 每本书代表一个自然月：上半部分年份、下半部分月份，白色像素数字 + 硬投影；书脊用整数像素硬条纹与左右明暗做出像素风，右侧露出书页侧面；颜色由「年 × 12 + 月」确定性映射到 10 色书脊，相邻月份不撞色；悬停微抬升、键盘可聚焦 |
| 滚动 | 右侧复古滚动条：上/下按钮 + 轨道 + 滑块，按整屏翻动；书本超过可视区域时可滚动 |
| 月份弹窗 | 点击书本打开该月「账本」：标题「2026 年 11 月」、收入/支出/结余（结余带绿宝石图标）、该月流水列表（日期、备注、带符号金额，收入绿支出红） |
| 空状态 | 没有任何账目时显示虚线占位框与「书架上还没有账本，本月记账保存后会出现在这里。」 |

## 数据来源

新增 `GET /api/v1/months`（契约见 `docs/api-contract.md`）：按用户时区把账目归到自然月，返回 `[{month, transaction_count, income, expense, balance}]`，最新月份在前。书架按返回顺序排布，点击后复用 `GET /transactions?month=` 读取该月流水。

## 截图

| 状态 | 截图 |
| --- | --- |
| 默认（1672×941，最近 24 个月） | [history-1672.png](visual-evidence/history-1672.png) |
| 月份弹窗 | [history-dialog.png](visual-evidence/history-dialog.png) |
| 1920×1080 | [history-1920.png](visual-evidence/history-1920.png) |
| 1366×768 | [history-1366.png](visual-evidence/history-1366.png) |
| 420×900（单列书架） | [history-420.png](visual-evidence/history-420.png) |
| 空数据（`visual_empty`） | [history-empty-1672.png](visual-evidence/history-empty-1672.png) |

截图数据由 `frontend/tools/capture-ui.mjs --seed-history` 写入测试账号 `visual_history`：最近 24 个月，每月 2 笔收入 + 3 笔支出，金额按月错开；不触碰其他账号。

## 验证结果

- 后端 `pytest` **30/30** 通过，其中新增 `tests/test_history_api.py` 4 项：未登录 401、新账号空列表、跨月聚合与时区边界（+08:00 的 2 月 1 日 00:30 归 2 月）、用户隔离。
- 前端 Vitest **31/31** 通过，其中新增 `features/history.test.ts` 4 项：年月解析、书脊颜色确定性、每层 3 本补空位、空书架。
- `npm run build`（含 vue-tsc）通过；Playwright **2/2** 通过；浏览器脚本错误 0。
- 1672 / 1920 / 1366 / 420 四个视口截图确认书架在书页内、滚动正常；420 下单列每格三本仍可读。

## 与参考图仍有的差异

1. 参考图的书本有更丰富的手绘阴影与页边细节，这里是 CSS 渐变 + 像素条纹近似，不是原版书本纹理。
2. 参考图书架格是整块雕纹书架贴图，这里用木纹平铺 + CSS 压边拼出同样的三格书架结构，书本是 CSS 像素风绘制。
3. 参考图右上角说明文字位置固定；这里同样右对齐，但会随视口宽度略微内缩。
4. 未实现"翻页动画"与"书本抽出"动效；点击直接打开该月账本弹窗。
