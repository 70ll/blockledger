# Minecraft 运行时素材

这里的 `gui/`、`blocks/`、`items/`、`savings/`、`audio/` 是未来运行时素材入口。整体页面预览图在仓库根目录的 `docs/design-reference/`，不可复制到这里当作页面背景。

用户提供的完整原始纹理暂存于 `textures/`，用于离线筛选，不整体导入页面。第三阶段筛选副本位于 `frontend/ui-assets/minecraft/`（前端源码目录之外），不会自动进入构建。根据用户本次本月记账视觉还原要求，已从筛选副本中仅取用 8 个原样复制或受控裁切的运行时纹理，位于 `ledger/`；逐文件来源、处理方式和使用边界见 [ledger/SOURCE.md](ledger/SOURCE.md)。其余筛选候选仍不自动加入构建。原始纹理未删除；公开使用条件仍需确认。

- `gui/book/`：书与笔界面元素
- `gui/buttons/`：石质按钮状态
- `gui/advancements/`：进度界面元素
- `blocks/chiseled_bookshelf/`：雕纹书架元素
- `items/`：绿宝石等物品图标
- `savings/glass_jar/`：已按用户授权制作自定义透明 PNG（后层、内腔蒙版、前层及底座），并接入 `SavingsJar.vue`。来源及验证见 `docs/asset-inventory/custom-savings-jar.md`；小玻璃瓶和玻璃方块不用于拼罐体。
- `audio/`：背景音乐与音效
