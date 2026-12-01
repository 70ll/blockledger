# 本月记账运行时纹理来源

这些纹理由用户提供的 `frontend/src/assets/minecraft/textures/` 原始备份取用。初始八个文件经 `frontend/ui-assets/minecraft/` 筛选副本取用；后续导航、分类纹理直接从原始备份按需复制。原始游戏版本和公开分发条件尚未确认；目前仅供本地界面实现。未使用整张设计参考 JPG，也未导入完整 `textures/` 目录。

| 运行时文件 | 筛选副本来源 | 处理方式 |
| --- | --- | --- |
| `emerald.png` | `item/emerald.png` | 原样复制；16×16 绿宝石图标 |
| `writable_book.png` | `item/writable_book.png` | 原样复制；16×16 账本图标 |
| `stone_bricks.png` | `block/stone_bricks.png` | 原样复制；16×16 石砖纹理 |
| `oak_planks.png` | `block/oak_planks.png` | 原样复制；16×16 木板纹理 |
| `book_page_right.png` | `gui/book.png` | 由 256×256 图集裁切像素矩形 `(19, 0, 167, 184)`，未缩放 |
| `book_page_left.png` | `gui/book.png` | 同上裁切后水平翻转，以使两页装订侧相向；未缩放 |
| `button_default.png` | `gui/widgets.png` | 由 256×256 图集裁切像素矩形 `(0, 66, 200, 86)`，未缩放 |
| `button_hover.png` | `gui/widgets.png` | 由 256×256 图集裁切像素矩形 `(0, 86, 200, 106)`，未缩放 |
| `minecraft_numeric.ttf` | 原始备份 `font/ascii.png` | 通过 `scripts/build_minecraft_numeric_font.py` 提取数字、逗号、小数点和正负号像素，转换为 3.2 KB 的本地字形文件；仅用于金额输入显示 |
| `options_background.png` | 原始备份 `gui/options_background.png` | 原样复制；16×16 原版 GUI 底纹，SHA-256 `FB0450253248276E0B8D653D5A4D21C59763CBF775C0E048469FF500AFAAEF68` |
| `clock_00.png`、`book.png`、`potion.png`、`filled_map.png`、`nether_star.png`、`comparator.png` | 原始备份 `item/` 同名文件 | 原样复制；导航现已改用独立 SVG，其中 `book.png` 仍供账目“学习”分类使用，其余暂未在本月记账视图引用 |
| `cooked_beef.png`、`iron_pickaxe.png`、`music_disc_13.png`、`purple_dye.png`、`gold_ingot.png` | 原始备份 `item/` 同名文件 | 原样复制，供记录分类选择区使用 |
| `oak_leaves.png`、`oak_log.png`、`grass_block_top.png` | 原始备份 `block/` 同名文件 | 曾用于 CSS 拼合场景，当前页面已停止引用；保留文件待素材整理，不参与构建 |
| `target.png` | 原始备份 `block/target_top.png` | 原样复制；16×16 标靶正面，供存钱罐页「储蓄目标」面板标题使用 |
| `feather.png` | 原始备份 `item/feather.png` | 原样复制；16×16 羽毛图标，供存钱罐页「快速操作」面板标题使用 |
| `shelf_wood.png` | 原始备份 `block/chiseled_bookshelf_side.png` | 原样复制；16×16 雕纹书架木纹，供往期账单页的书架木框平铺底纹使用 |

本月记账右页的箱子图标位于 `frontend/src/assets/blockledger/ledger/chest_icon.png`。它由用户提供的 `textures/entity/chest/normal.png` 原版实体 UV 图集，经 `frontend/scripts/build_chest_icon.ps1` 取样箱盖、左右箱身及金属锁后生成 32×32 透明 PNG；原图集不进入前端构建。按用户标注，金属锁为左侧上部的灰色竖向锁片、亮色竖芯和沿箱盖接缝错位的短深色固定片，右侧无锁。原始纹理版本及公开发布许可仍待确认。

通用页面仍通过 CSS 九宫格边框拉伸书页和按钮裁切件；本月记账弹窗使用原版书页裁切，通用按钮保留原版 GUI 按钮裁切，绿宝石、可书写的书和分类物品图标继续来自上述纹理。主页面的空白书本外框、石质导航按钮和黄昏场景使用 `frontend/src/assets/blockledger/ledger/` 的独立装饰层；六个导航图标为自绘 SVG。设计参考只用于视觉校对。公开部署或分发前须核对原版纹理的来源及适用许可。

- `chiseled_bookshelf_empty.png`：原样复制用户提供的 `textures/block/chiseled_bookshelf_empty.png`；往期账单空槽使用 CSS 按原版三列、两层布局定位纹理，未导入整套纹理。
