# 自定义存钱罐素材记录

设计对照：`docs/design-reference/存钱罐.jpg`。用户称《存钱罐.png》，项目实际保存格式为 JPG。参考图只作外观依据，不参与运行时渲染。

制作方式：根据用户本次明确授权，使用内置图像生成工具产生空罐和空白底座草稿，保存于 `docs/asset-sources/savings-jar/`；完整提示词见 `docs/asset-sources/savings-jar/prompts.md`。使用 Pillow 在 96×104 逻辑网格建立同一玻璃罐坐标系，再用最近邻插值放大四倍。底座采用 128×40 逻辑网格。可用 `python scripts/create_savings_jar_assets.py` 重新导出和验证。该组素材为 BlockLedger 自定义绘制，不是 Minecraft 原版纹理；发布前仍需由项目负责人确认参考图与生成稿的权利范围。

| 运行时素材 | 尺寸 | 用途 |
| --- | --- | --- |
| `frontend/src/assets/minecraft/savings/glass_jar/glass_jar_back.png` | 384×416 | 玻璃罐背壁与内部空间 |
| `frontend/src/assets/minecraft/savings/glass_jar/glass_jar_interior_mask.png` | 384×416 | 动态绿宝石层 CSS 遮罩，不作可见图层 |
| `frontend/src/assets/minecraft/savings/glass_jar/glass_jar_front.png` | 384×416 | 玻璃前壁、高光和关闭瓶盖 |
| `frontend/src/assets/minecraft/savings/glass_jar/glass_jar_pedestal.png` | 512×160 | 深色底座及无字金额铭牌 |

组合预览：`docs/asset-inventory/savings-jar-composite-preview.png`。预览中的绿宝石由验证脚本临时绘制在独立层，只用于展示遮罩效果，不存在于四张运行时素材。存钱罐页面没有储蓄 API，因此运行时不生成绿宝石，也不使用示例金额。

与参考图差异：参考图使用较复杂的透视、反光和环境光；交付素材为严格网格化的正面二维像素图，轮廓、宽棕色瓶盖、蓝白玻璃和深灰金牌底座保持一致。页面其他视觉元素仍按后续逐像素还原阶段处理。
