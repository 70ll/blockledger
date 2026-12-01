# 存钱罐玻璃质感候选版

状态：仅供视觉确认，尚未接入正式页面。四张候选 PNG 与 `docs/asset-inventory/savings-jar-revision-2-preview.png` 由 `python scripts/preview_savings_jar_revision.py` 导出。

修改范围：保留运行时素材中的木盖、蓝色边缘、底座和空白铭牌；仅在共同内腔坐标内把后壁调成淡蓝色低透明度，并给前壁增加更低透明度的蓝色玻璃与离散像素高光。绿宝石只出现在右侧组合预览的独立模拟层，候选 PNG 不含固定绿宝石或金额。

使用内置 `image_gen` 对现有前层和 `docs/design-reference/存钱罐.jpg` 生成玻璃质感草稿 `glass-tint-draft.png`。该草稿中央偏不透明，因此**不直接作为交付图层**；最终候选由 Pillow 在原有 96×104 网格上构建，保证中心透明度、蒙版和轮廓。

提示词：

> Use case: precise-object-edit. Image 1 is the existing transparent front-layer jar sprite to improve; image 2 is the BlockLedger savings-page design reference. Preserve image 1's exact jar silhouette, cap position and shape, blue pixel-glass border, front view, and hard pixel-art shading. Improve only its transparent central pane: add a very light pale-blue glass tint at low alpha and a few narrow pixel highlights, so an emerald layer placed BEHIND remains clearly visible. Do not add an opaque gray or black fill, no emeralds, no base, no text, no scenery. Keep outside the jar fully transparent. This is a visual draft; exact aligned layers will be rebuilt on the existing 96x104 grid.
