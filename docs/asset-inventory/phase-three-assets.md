# 第三阶段素材整理与缺口记录

日期：2026-11-12。范围仅为素材盘点、复制筛选和来源登记；未改动记账、认证、数据库或页面业务代码。

## 输入与边界

- 原始目录：`frontend/src/assets/minecraft/textures/`，由用户复制到本地。扫描到 **2504 个文件、1,587,074 字节**，其中 PNG 2431 个、`.mcmeta` 73 个。`block` 977 个、`item` 582 个、`gui` 89 个；其他目录包括 `entity`、`particle`、`font` 等。2431 个 PNG 均可解码；84 个非 2 的幂尺寸属于整个原始包，不能据此推断损坏。没有项目规定的文件大小预算，因此大小合规性未评估。
- 设计参考：`docs/design-reference/` 的八张 JPG。主页面为六张；`本月记账添加记录页面.jpg` 与 `成就弹出.jpg` 是交互状态参考。参考图原样保留，未复制或切片到运行时。
- 筛选目录：`frontend/ui-assets/minecraft/`，从原始目录复制 **27 个 PNG、43,967 字节**，保持相对路径及原文件名；未修改像素。逐文件尺寸、大小、SHA-256、用途和来源见 [selected-assets.csv](selected-assets.csv)。本月记账在后续实施中按用户明确要求，将其中少量纹理复制或裁切到独立运行时目录 `frontend/src/assets/minecraft/ledger/`；具体文件和裁切坐标见 [SOURCE.md](../../frontend/src/assets/minecraft/ledger/SOURCE.md)。筛选目录本身仍不自动进入构建。小玻璃瓶与玻璃方块已从筛选副本中撤出，原始文件仍保留。
- [not-selected-source-files.txt](not-selected-source-files.txt) 逐项列出其余 **2477** 个原始文件。它是将来清理工作区的**待审候选清单**，不是已删除清单；目前保留完整原始目录，不执行删除。

待审清单按原始目录分布：`block` 970、`item` 573、`gui` 78、`entity` 497、`particle` 195，其余 164。清单列出每个具体相对路径，便于逐项复核。

## 页面与素材对应

下表路径以 `frontend/ui-assets/minecraft/` 为根。GUI 图集须通过受控的裁切、`background-position` 或组件渲染具体区域，不能直接把整张图集铺在界面上。

| 界面 | 已筛选的原版纹理 | 实现方式及限制 |
| --- | --- | --- |
| 主界面（六页共用） | `gui/book.png`、`gui/widgets.png`、`block/stone_bricks.png`、`block/oak_planks.png`、`item/emerald.png` | 书本、石质导航及木牌可取色或纹理细节；`gui/book.png` 是**单页**图集，预览图的双页书和中缝需要 Vue/CSS 布局。石按钮需要图集状态切片及 CSS 边框；顶部 BlockLedger 字样不能使用 `gui/title/minecraft.png` 冒充。 |
| 本月记账与添加记录 | `gui/book.png`、`gui/widgets.png`、`gui/container/inventory.png`、`gui/container/generic_54.png`、`item/writable_book.png`、`item/feather.png`、`item/paper.png`、`item/emerald.png` | 账目列表、预算控件、汇总和模态表单仍是 Vue 可交互内容；羊皮纸弹层、输入框、收支色彩与响应布局由 CSS 和组件完成。绿宝石仅是金额图标，不能代替数值。 |
| 往期账单 | `block/chiseled_bookshelf_empty.png`、`block/chiseled_bookshelf_occupied.png`、`block/chiseled_bookshelf_side.png`、`block/chiseled_bookshelf_top.png`、`item/book.png`、`item/written_book.png` | 16×16 纹理可提供雕纹书架外观，但不包含预览图中的可变年月书脊。每行三个书架方块、每个槽位的键盘/鼠标操作、月份排序与取书由 Vue 组件实现；月份文字及书脊色带由 CSS/自绘分层完成。 |
| 存钱罐 | `item/emerald.png`、`block/emerald_block.png`、`block/oak_planks.png` | 绿宝石可以作为动态实例，木纹可用于页面装饰。罐体必须使用独立自定义透明 PNG 的后层与前层；内腔蒙版裁切绿宝石，不能用小玻璃瓶或玻璃方块拼罐。具体交付规格见 [savings-jar-asset-spec.md](../savings-jar-asset-spec.md)。 |
| 统计与图表 | `item/emerald.png`、`item/gold_ingot.png`、`gui/widgets.png` | 收支数字来自 API；饼图、柱图、趋势图用 ECharts 渲染，并设置像素化边框/颜色。参考图的图表和统计图标不在原版纹理中。 |
| 成就与弹出通知 | `gui/advancements/window.png`、`gui/advancements/widgets.png`、`gui/advancements/tabs.png`、`gui/advancements/backgrounds/husbandry.png`、`gui/advancements/backgrounds/stone.png`、`gui/toasts.png`、`item/enchanted_book.png`、`item/diamond.png` | 进度窗口、标签、节点、通知底框可裁切复用；成就树连接线、布局、条件、进度文字与通知触发由 Vue/CSS 实现。背景图与预览图颜色还需视觉校对。 |
| 设置 | `gui/widgets.png`、`gui/slider.png`、`block/stone_bricks.png` | 控件轨道与按钮状态可裁切；开关、亮度、语言、备份及退出登录仍需语义化表单和 CSS。音乐、齿轮、日历等预览图图标未在本次筛选中找到一一对应的可直接使用纹理。 |

## 缺失与不能直接复用的部分

1. **黄昏方块世界背景**：`gui/title/background/panorama_0.png` 至 `panorama_5.png` 及 overlay 均为 **1×1** 像素占位，不能生成预览图里的场景。需另行确认可用的游戏截图或自行绘制场景；不得用 AI 图替代指定原版元素。
2. **完整双页书、书脊和弹层**：原版 `gui/book.png` 提供单页与翻页箭头，缺少参考图中的宽幅双页封皮、木牌、装订中缝和弹层。可用原纹理细节配合 CSS/Vue 拼装，仍需逐像素对照。
3. **动态月份书籍**：雕纹书架纹理是固定的空/满面，无法显示任意年月，也不能提供每本书独立点击区域。需 Vue 数据映射和分层书脊。
4. **大玻璃存钱罐**：原始目录虽有玻璃方块与小玻璃瓶图标，却没有预览图所示的独立玻璃罐轮廓、瓶塞、光照和底座。按用户确认的方向另行制作透明 PNG 分层；小瓶和玻璃方块不作为罐体候选。
5. **品牌字样、导航及设置特定图标**：BlockLedger 标识、日历、彩色柱图、奖杯、齿轮、储蓄目标等预览图元素没有在本次原版纹理中找到精确对应。使用项目自有文字/CSS/自行绘制的像素图标，并保持可访问名称。`gui/title/minecraft.png` 是 Minecraft 品牌图，不纳入本项目素材。
6. **中文像素字体与音频**：`textures/font/` 主要是游戏字形图集，不能直接当作网页中文字体；本次收到的 `textures/` 没有背景音乐或音效。字体、音频需要单独确定来源和使用条件。

## 来源与发布状态

后续更新：第 4 项缺口已由用户授权制作的四张自定义透明 PNG 填补，详见 [custom-savings-jar.md](custom-savings-jar.md)。原版纹理的来源及发布条件仍待确认；储蓄后端数据与绿宝石动态层仍未实现。

来源记录目前只能确认为“用户本地提供的 Minecraft `textures` 文件夹”；未收到游戏版本、原始存档/资源包来源及校验信息，**不能确认精确版本或公开发布权利**。筛选副本放在前端源码目录外，并被 `.gitignore` 排除；本月记账仅将 [SOURCE.md](../../frontend/src/assets/minecraft/ledger/SOURCE.md) 登记的必要纹理接入运行时。公开部署或分发前仍需确认适用条件。

整理阶段的验证记录：27 个筛选副本与原始文件逐字节一致，清单 SHA-256 全部匹配；当时构建产物中 PNG 为 0。后续本月记账视觉实施引入了少量登记过的运行时 PNG，因此该旧构建计数不再代表当前产物。原始 `textures/` 路径不应出现在构建中；本月页面最终构建和回归结果另见视觉验收记录。

Minecraft 官方[使用指南](https://www.minecraft.net/en-us/usage-guidelines)将纹理列为游戏资产，说明个人自用与向社区分享适用不同条件，并要求避免让人误以为官方认可；指南也限制重新分发游戏文件。由此推断，若未来公开部署或分发含原版纹理的前端包，需要先核对具体使用场景与条件；本次本地整理不等于获得发布许可。不要将完整 `textures` 或筛选副本直接公开分发。

## 保留与清理建议

- **保留**：八张参考图、原始 `textures/` 全量文件（直到用户确认处理方式）、`frontend/ui-assets/minecraft/` 的 27 个候选纹理，以及两份完整清单。
- **待确认后再从工作区移出**：清单 [not-selected-source-files.txt](not-selected-source-files.txt) 中的 2477 项。这些文件目前不属于已确认的 UI 候选，但可能支持未来场景或图标；清单是审阅依据，不表示安全可立即删除。
- 不删除、不覆盖、不移动任何原始文件。确认来源和发布条件后，再决定运行时实际引入哪些候选纹理。
