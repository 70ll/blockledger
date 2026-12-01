"""Build a glass-tint candidate without changing Vue's active jar sprites.

Run: python scripts/preview_savings_jar_revision.py
Candidate PNGs and the comparison preview stay under docs/ until approved.
"""

from pathlib import Path

from PIL import Image, ImageChops, ImageDraw

from create_savings_jar_assets import (
    JAR_SIZE,
    ROOT,
    clean_alpha,
    interior_coordinates,
    make_gem,
    scaled,
    validate,
)


ACTIVE = ROOT / "frontend" / "src" / "assets" / "minecraft" / "savings" / "glass_jar"
CANDIDATE = ROOT / "docs" / "asset-sources" / "savings-jar" / "revision-2"
PREVIEW = ROOT / "docs" / "asset-inventory" / "savings-jar-revision-2-preview.png"
PALETTE_BACKGROUND = (238, 229, 202, 255)


def at_logical_size(filename: str) -> Image.Image:
    return Image.open(ACTIVE / filename).convert("RGBA").resize(JAR_SIZE, Image.Resampling.NEAREST)


def add_tinted_glass(front: Image.Image, cavity: set[tuple[int, int]]) -> Image.Image:
    pane = Image.new("RGBA", JAR_SIZE)
    pixels = pane.load()
    for x, y in cavity:
        # A nearly clear pane keeps the central pixels from becoming a flat fill.
        near_wall = any((x + dx, y + dy) not in cavity for dx, dy in
                        ((2, 0), (-2, 0), (0, 2), (0, -2)))
        alpha = 39 if near_wall else 17
        if y < 46:
            alpha += 5
        pixels[x, y] = (171, 222, 246, alpha)

    shine = Image.new("RGBA", JAR_SIZE)
    draw = ImageDraw.Draw(shine)
    draw.rectangle((29, 47, 29, 66), fill=(240, 252, 255, 96))
    draw.rectangle((32, 46, 32, 56), fill=(235, 250, 255, 55))
    draw.rectangle((66, 55, 66, 76), fill=(231, 250, 255, 74))
    draw.rectangle((36, 42, 41, 42), fill=(244, 255, 255, 86))
    # Sparse 1–2 pixel flecks echo Minecraft's glass texture without tiling a
    # glass block or hiding the emerald layer behind a flat blue sheet.
    for x, y, width, alpha in (
        (38, 48, 2, 98), (53, 47, 1, 86), (60, 52, 2, 110),
        (43, 55, 1, 91), (35, 61, 2, 105), (55, 62, 1, 92),
        (48, 69, 2, 93), (62, 71, 1, 103), (39, 77, 1, 101),
        (54, 80, 2, 87), (31, 72, 1, 84),
    ):
        draw.rectangle((x, y, x + width - 1, y), fill=(232, 250, 255, alpha))
    for x, y in ((41, 44), (57, 50), (36, 57), (61, 62), (46, 74), (57, 78)):
        draw.point((x, y), fill=(99, 166, 204, 77))
    shine_pixels = shine.load()
    for y in range(JAR_SIZE[1]):
        for x in range(JAR_SIZE[0]):
            if (x, y) not in cavity:
                shine_pixels[x, y] = (0, 0, 0, 0)
    return Image.alpha_composite(Image.alpha_composite(front, pane), shine)


def make_gems(mask_low: Image.Image) -> Image.Image:
    gems = Image.new("RGBA", JAR_SIZE)
    draw = ImageDraw.Draw(gems)
    for x, y in ((23, 74), (33, 76), (43, 74), (53, 75), (62, 74),
                 (28, 66), (40, 65), (52, 67), (59, 64), (35, 57), (48, 58)):
        make_gem(draw, x, y)
    gems.putalpha(ImageChops.multiply(gems.getchannel("A"), mask_low.getchannel("A")))
    return scaled(gems)


def render(back: Image.Image, front: Image.Image, base: Image.Image,
           gems: Image.Image | None = None) -> Image.Image:
    panel = Image.new("RGBA", (512, 510), PALETTE_BACKGROUND)
    panel.alpha_composite(base, (0, 350))
    panel.alpha_composite(back, (64, 0))
    if gems is not None:
        panel.alpha_composite(gems, (64, 0))
    panel.alpha_composite(front, (64, 0))
    return panel


def main() -> None:
    source_low = clean_alpha(Image.open(
        ROOT / "docs" / "asset-sources" / "savings-jar" / "empty-jar-draft.png"
    ).resize(JAR_SIZE, Image.Resampling.NEAREST))
    cavity = interior_coordinates(source_low)
    original_front = at_logical_size("glass_jar_front.png")
    original_back = at_logical_size("glass_jar_back.png")
    front_low = add_tinted_glass(original_front, cavity)
    back_low = original_back.copy()
    back_pixels = back_low.load()
    for x, y in cavity:
        # Rear wall reads as transparent pale-blue glass over the book page.
        alpha = 89 if y < 47 else 72
        back_pixels[x, y] = (144, 190, 205, alpha)

    mask_low = at_logical_size("glass_jar_interior_mask.png")
    base = Image.open(ACTIVE / "glass_jar_pedestal.png").convert("RGBA")
    back, mask, front = map(scaled, (back_low, mask_low, front_low))
    validate(back, mask, front, base, cavity)

    center_back = back_low.getpixel((48, 60))
    center_front = front_low.getpixel((48, 60))
    assert 0 < center_back[3] < 128 and 0 < center_front[3] < 64
    assert all(
        image.getpixel((x, y))[3] == 0 or min(image.getpixel((x, y))[:3]) > 40
        for image in (back_low, front_low) for x, y in cavity
    ), "Black pixels remain in the jar cavity"
    assert mask_low.getpixel((48, 60))[3] == 255
    assert all(
        front_low.getpixel((x, y)) == original_front.getpixel((x, y))
        and back_low.getpixel((x, y)) == original_back.getpixel((x, y))
        for y in range(JAR_SIZE[1]) for x in range(JAR_SIZE[0])
        if (x, y) not in cavity
    ), "Cap or glass outline changed outside the cavity"

    CANDIDATE.mkdir(parents=True, exist_ok=True)
    for filename, image in (("glass_jar_back.png", back),
                            ("glass_jar_interior_mask.png", mask),
                            ("glass_jar_front.png", front),
                            ("glass_jar_pedestal.png", base)):
        image.save(CANDIDATE / filename)

    empty = render(back, front, base)
    filled = render(back, front, base, make_gems(mask_low))
    assert sum(
        1 for y in range(160, 370) for x in range(120, 390)
        if (lambda pixel: pixel[1] > pixel[0] * 1.3 and pixel[1] > pixel[2] * 1.2)(
            filled.getpixel((x, y)))
    ) > 100, "Emeralds disappeared behind the front glass"
    preview = Image.new("RGBA", (1080, 542), PALETTE_BACKGROUND)
    preview.alpha_composite(empty, (20, 16))
    preview.alpha_composite(filled, (548, 16))
    preview.save(PREVIEW)
    print("Candidate validated: 4 RGBA PNGs, aligned mask, pale-blue alpha pane, no opaque black cavity.")
    print("Preview: left=empty, right=simulated emeralds; active Vue assets unchanged.")
    print(PREVIEW)


if __name__ == "__main__":
    main()
