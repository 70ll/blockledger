# 设置页视觉与交互验收

日期：2026-11-13。参考图：`frontend/src/assets/minecraft/references/设置.jpg`（1670×942）。范围：`/settings` 双页内容与导航中的设置齿轮图标；书本外壳、品牌、导航按钮与玩家栏与其余五页共用同一套样式。

同一轮把书本外壳从「仅 /ledger 生效」改为六页共用（`world-shell--book` / `book--open` / `book-spread` / `book-pane`），因此往期账单、存钱罐、统计与图表、成就四页的占位内容现在也落在打开的书本里，而不再是阶段一的深色封面布局。改名过程与逐像素回归见 `docs/ledger-visual-qa.md` 的「六页共用书本外壳与样式表修复」。

## 页面结构

| 位置 | 内容 |
| --- | --- |
| 左页 | 页头「设置」；「声音设置」面板（背景音乐 / 音效）；「显示设置」面板（界面缩放 / 界面亮度）；底部一行说明 |
| 右页 | 「数据与账户」面板（账号信息 / 数据备份 / 退出账号）；「其他」面板（记账提醒 / 语言 / 关于本应用）；右下角版本号 |
| 导航图标 | 重绘的蓝色像素齿轮，与参考图的分齿、配色和中心轴孔一致 |

## 图标

参考图里除绿宝石、木箱外都是定制像素图标，原版纹理包里没有对应素材，因此本轮按参考图自绘 SVG（32×32、`shape-rendering="crispEdges"`），存放在 `frontend/src/assets/blockledger/ledger/`：

| 文件 | 用途 |
| --- | --- |
| `gear_icon.svg` | 导航「设置」与设置页页头（本轮重绘） |
| `icon_music.svg` / `icon_sound.svg` | 声音设置面板标题、背景音乐、音效 |
| `icon_display.svg` / `icon_book_user.svg` / `icon_brightness.svg` | 显示设置面板标题、界面缩放、界面亮度 |
| `icon_person.svg` / `icon_book_red.svg` / `icon_wrench.svg` / `icon_globe.svg` / `icon_books.svg` | 数据与账户、退出账号、其他、语言、关于本应用 |

数据备份沿用既有的 `chest_icon.png`，记账提醒沿用 `calendar.svg`。没有新增原版纹理，也没有用生成图替代参考元素；运行时素材登记见 `frontend/src/assets/minecraft/ledger/SOURCE.md`。

齿轮按参考图重绘为蓝钢色、八齿、中心镂空（遮罩挖空，露出的底色随按钮或书页变化），外圈深色描边加内圈浅蓝高光；参考图与实现的对照见 [settings-gear-compare.png](visual-evidence/settings-gear-compare.png)（从左到右：参考导航图标、实现导航图标、参考页头图标、实现页头图标）。

## 真实生效的部分

- 四个开关（背景音乐、音效、记账提醒，以及后续复用同一 store 的项）写入 `localStorage` 的 `blockledger_settings`，刷新后保持。
- 界面缩放（90%–110%）与界面亮度（70%–120%）即时作用在书页外壳上（`zoom` 与 `filter: brightness()`），同样持久化；默认值不改变任何外观。
- 账号信息读取真实登录用户；退出登录调用真实登出；关于弹窗显示 `package.json` 里的版本号（当前 0.1.0）。

## 仍是占位的部分

音频素材、备份/恢复接口、提醒推送和多语言尚未接入，因此：声音设置两个开关只保存偏好，界面底部用一行小字说明；「备份/恢复」「简体中文」按钮为禁用态并在 `title` 里写明原因；不伪造任何导出、提醒或语言切换行为。

## 截图

| 视口/状态 | 截图 |
| --- | --- |
| 1670×942（与参考图同尺寸） | [settings-final-1670.png](visual-evidence/settings-final-1670.png) |
| 1920×1080 | [settings-final-1920.png](visual-evidence/settings-final-1920.png) |
| 1366×768（压缩行高，两组面板都完整可见） | [settings-final-1366.png](visual-evidence/settings-final-1366.png) |
| 420×900（书页竖排） | [settings-final-420.png](visual-evidence/settings-final-420.png) |
| 界面亮度 70% | [settings-dimmed-1670.png](visual-evidence/settings-dimmed-1670.png) |
| 关于本应用弹窗 | [settings-about-1670.png](visual-evidence/settings-about-1670.png) |

## 验证结果

- `npm run build`（含 vue-tsc）通过；Vitest 11/11（新增 `stores/settings.test.ts` 4 项：默认值、持久化与外观作用、区间夹取、损坏存档回退与重置）；Playwright 2/2。
- 浏览器脚本实测：背景音乐开关 `aria-checked` true→false 且 `localStorage` 同步；亮度拖到 70% 后外壳获得 `ui-dimmed` 与 `filter: brightness(0.7)`；刷新后开关与亮度保持；关于弹窗可打开；页面错误 0。
- 四个视口均无横向溢出；1366×768 下右页面板、版本号均完整显示。

## 与参考图仍有的差异

1. 参考图的面板边角与阴影更圆润厚重，本实现用 10px 圆角与双描边近似。
2. 参考图版本号为 v1.0.0，页面显示真实版本 0.1.0。
3. 参考图没有底部说明行与版本号以外的额外文字，本实现多一行说明，用于说明占位功能。
