# 本地背景音乐来源

用户指定的 Minecraft 1.20.1 Fabric 安装，资源索引 `D:/Minecraft/p c l/.minecraft/assets/indexes/5.json`。原文件按 SHA-1 存放在共享 assets/objects，复制时校验 OggS 与索引哈希。作者 C418；原文件未修改。

| 曲目 | 项目文件 | 索引名称 | SHA-1 |
|---|---|---|---|
| Sweden | `menu-1-sweden.ogg` | `minecraft/sounds/music/game/calm3.ogg` | `14ae57a6bce3d4254daa8be2b098c2d99743cc3f` |
| Minecraft | `menu-2-minecraft.ogg` | `minecraft/sounds/music/game/calm1.ogg` | `50a59a4f56e4046701b758ddbb1c1587efa4cadf` |
| Subwoofer Lullaby | `menu-3-subwoofer-lullaby.ogg` | `minecraft/sounds/music/game/hal1.ogg` | `df1ff11b79757432c5c3f279e5ecde7b63ceda64` |

曲目名称对应参考：https://minecraft.wiki/w/Music 。这三首属于游戏内环境音乐；menu 文件名前缀只是本项目播放器的加载约定。仅用于用户要求的本地项目，公开分发许可未确认。

## 原版按钮音效

- 项目文件：`ui-button-click.ogg`。
- 同一安装的资源索引 `5.json`；`minecraft/sounds.json` 明确将 `ui.button.click` 映射到 `random/click_stereo`。
- 索引名称：`minecraft/sounds/random/click_stereo.ogg`。
- SHA-1：`2fe092579d9637e2d160319820ee08e60a237bb7`，复制后已校验，原文件未修改。
- 用于按钮和选项选择，受设置中音效开关控制；运行时音量 15%。来源为用户提供的 Minecraft 安装，公开分发许可未确认。
