# 本月记账运行时装饰素材

除 `chest_icon.png` 外，这些 PNG 和导航 SVG 是在用户明确要求“用你自己画的”后，依据 `docs/design-reference/本月记账.jpg` 为第三阶段制作的独立装饰层。箱子图标后来改用用户提供的 Minecraft 原版实体贴图图集重建。页面没有把整张参考图复制为网页背景。

| 文件 | 用途 | 动态内容 |
| --- | --- | --- |
| `sunset_scene.png` | 仅提供世界场景背景 | 无 |
| `blockledger_logo.png` | 石质标题字形 | 无 |
| `wood_plaque_blank.png` | 空白木牌；中文副标题由 DOM 绘制 | 无 |
| `stone_button_blank.png` | 空白石质按钮；图标与文字由 Vue 绘制 | 无 |
| `open_book_blank.png` | 空白双页书本；预算、流水和汇总由 Vue 绘制 | 无 |
| `red_bed_icon.png` | 住宿分类的独立红床图标；32×32 原创像素绘制，参考 `本月记账.jpg` 的床外形 | 无 |
| `chest_icon.png` | 本月记账汇总和设置页的独立箱子图标；从用户提供的原版 `textures/entity/chest/normal.png` 图集选取箱盖、箱身、金属锁并绘制成立体 32×32 图标，锁只位于左侧可见面；生成脚本为 `frontend/scripts/build_chest_icon.ps1` | 无 |
| `calendar.svg`、`journal.svg`、`savings_icon.svg`、`chart_icon.svg`、`trophy_icon.svg`、`gear_icon.svg` | 六个独立像素导航图标 | 无 |

除箱子图标外，这些素材的来源标注适用于本项目自己的生成图；不要将其标注为 Minecraft 官方纹理。箱子使用原版图集，公开发布条件待确认。项目原有纹理和八张设计参考图分别保留在 `frontend/src/assets/minecraft/` 与 `docs/design-reference/`，未被覆盖。

红床图标是透明 RGBA 的 32×32 像素绘制。箱子图标同为透明 RGBA 32×32，但使用了用户提供的原版实体图集 `textures/entity/chest/normal.png`。两者均可使用最近邻缩放，没有固定文字和金额。原版纹理仅供本地预览，公开发布条件待确认。


player_heads.png：用户于本次头像任务提供的 14 个生物头像合集，原样复制。Sidebar.vue 通过 SVG viewBox 显示所选区域，未重新绘制。登录账号首次随机选择，按用户 ID 本地保存；原始来源与公开分发许可待确认。

设置图标优化：icon_music、icon_person、icon_wrench、icon_globe、icon_books 为按用户设置页参考图重画的 32×32 网格 SVG；显示器和太阳强化高光与配色。均为代码绘制矢量图，不声称为 Minecraft 官方纹理。
