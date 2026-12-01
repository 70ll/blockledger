# BlockLedger 筛选素材暂存区

`minecraft/` 中的文件是从用户本地提供的 `frontend/src/assets/minecraft/textures/` 原样复制的 27 个候选纹理，保留相同相对路径和原始文件名。它们不是设计参考图，也尚未被 Vue 或 CSS 引用。小玻璃瓶与玻璃方块未列为存钱罐罐体候选。

逐文件尺寸、SHA-256、用途及来源路径见 `docs/asset-inventory/selected-assets.csv`。原始文件未删除。确认具体 Minecraft 版本、来源和发布使用条件后，才能决定哪些资源接入运行时。请勿整目录导入 Vite。
