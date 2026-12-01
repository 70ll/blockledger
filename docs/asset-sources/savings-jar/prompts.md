# 存钱罐草稿生成提示词

模式：内置 `image_gen`。输入图 `docs/design-reference/存钱罐.jpg` 仅作为设计参考。两张草稿分别保存在同目录 `empty-jar-draft.png` 与 `blank-pedestal-draft.png`；最终四张分层 PNG 由 `scripts/create_savings_jar_assets.py` 统一像素网格导出。

## 空罐

> Use case: stylized-concept. Input image role: design reference only, not an edit target. Create a standalone EMPTY savings glass jar sprite inspired closely by the large jar on the left page of the supplied BlockLedger screenshot. Preserve its squat, nearly square body with subtly sloped shoulders, blue-white thick glass edges, flat clear central cavity, broad closed brown cork/wood cap, and bold Minecraft-style pixel-art shading. Straight front view, symmetrical, exact square pixel edges, no antialias blur. Transparent background. No emeralds, no coins, no money, no liquid, no base/pedestal, no text, no panel, no scenery, no other objects. The jar should fill most of the frame. This is a visual source draft for constructing exact aligned 96x104 grid layers.

## 空白底座

> Use case: stylized-concept. Input image role: design reference only. Create ONLY the dark stone pedestal and broad blank gold nameplate beneath the large savings jar in the supplied screenshot. Straight front view, centered, wide and low, Minecraft-like pixel art, hard square stair-step pixels, deep charcoal stone upper plinth and lower bevel, warm gold framed plaque across most of front with small corner rivets. The plaque interior is EMPTY solid warm gold, completely free of writing, symbols, emeralds, numbers, decoration or markings so live HTML text can overlay it. Transparent background. No jar, no gems, no scenery, no book page, no shadows extending outside object. Target silhouette aspect ratio around 3.2:1, usable at logical 128x40 pixels.
