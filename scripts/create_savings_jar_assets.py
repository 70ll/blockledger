"""Build aligned savings-jar sprites from the approved visual drafts.

The drafts are based on docs/design-reference/存钱罐.jpg. This script keeps
the runtime sprites on one 96x104 logical grid and exports with nearest-neighbor
scaling. It also checks the requested PNG invariants with Pillow.
"""

from collections import deque
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "docs" / "asset-sources" / "savings-jar"
OUTPUT = ROOT / "frontend" / "src" / "assets" / "minecraft" / "savings" / "glass_jar"
PREVIEW = ROOT / "docs" / "asset-inventory" / "savings-jar-composite-preview.png"
SCALE = 4
JAR_SIZE = (96, 104)
BASE_SIZE = (128, 40)


def scaled(image: Image.Image) -> Image.Image:
    return image.resize((image.width * SCALE, image.height * SCALE), Image.Resampling.NEAREST)


def clean_alpha(image: Image.Image) -> Image.Image:
    image = image.convert("RGBA")
    pixels = image.load()
    for y in range(image.height):
        for x in range(image.width):
            red, green, blue, alpha = pixels[x, y]
            pixels[x, y] = (red, green, blue, 0 if alpha < 128 else 255)
    return image


def interior_coordinates(front: Image.Image) -> set[tuple[int, int]]:
    """Find the enclosed transparent cavity, excluding transparent exterior."""
    start = (48, 60)
    pixels = front.load()
    assert pixels[start][3] == 0, "The source jar's center is not transparent"
    queue = deque([start])
    found = {start}
    while queue:
        x, y = queue.popleft()
        for neighbor in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            nx, ny = neighbor
            if (
                0 <= nx < front.width
                and 0 <= ny < front.height
                and neighbor not in found
                and pixels[nx, ny][3] == 0
            ):
                found.add(neighbor)
                queue.append(neighbor)
    assert (0, 0) not in found, "Jar cavity is open to the exterior"
    return found


def make_gem(draw: ImageDraw.ImageDraw, x: int, y: int) -> None:
    """Draw a simulated gem for the documentation preview only."""
    draw.polygon([(x + 2, y), (x + 7, y), (x + 10, y + 3), (x + 9, y + 8),
                  (x + 5, y + 11), (x + 1, y + 8), (x, y + 3)], fill="#053b24")
    draw.polygon([(x + 3, y + 1), (x + 7, y + 1), (x + 9, y + 4),
                  (x + 7, y + 8), (x + 3, y + 9), (x + 1, y + 6)], fill="#16b75b")
    draw.polygon([(x + 3, y + 2), (x + 6, y + 2), (x + 7, y + 4),
                  (x + 4, y + 6), (x + 2, y + 5)], fill="#b9fff1")
    draw.polygon([(x + 7, y + 3), (x + 9, y + 5), (x + 7, y + 8),
                  (x + 5, y + 9), (x + 5, y + 6)], fill="#027a3a")


def validate(back: Image.Image, mask: Image.Image, front: Image.Image, base: Image.Image,
             cavity: set[tuple[int, int]]) -> None:
    for image, size, name in ((back, (384, 416), "back"),
                              (mask, (384, 416), "mask"),
                              (front, (384, 416), "front"),
                              (base, (512, 160), "pedestal")):
        assert image.size == size and image.mode == "RGBA", (name, image.size, image.mode)
        assert image.getpixel((0, 0))[3] == 0, f"{name}: background is not transparent"
        assert image.getpixel((size[0] - 1, size[1] - 1))[3] == 0
    # The back, mask and front are all derived on the same logical grid. Every
    # mask pixel lies inside the front's enclosed cavity, with a one-pixel inset.
    mask_low = mask.resize(JAR_SIZE, Image.Resampling.NEAREST)
    mask_pixels = mask_low.load()
    active = {(x, y) for y in range(104) for x in range(96) if mask_pixels[x, y][3] == 255}
    assert active and active < cavity
    assert all(all((x + dx, y + dy) in cavity for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
               for x, y in active)
    assert front.getpixel((192, 240))[3] < 64, "Front glass blocks the emerald cavity"
    assert back.getpixel((192, 240))[3] > 0, "Back wall is missing"
    back_low = back.resize(JAR_SIZE, Image.Resampling.NEAREST)
    front_low = front.resize(JAR_SIZE, Image.Resampling.NEAREST)
    assert all(
        back_low.getpixel((x, y))[3] == 0
        or (x, y) in cavity
        or front_low.getpixel((x, y))[3] > 0
        for y in range(104) for x in range(96)
    ), "Back layer extends outside the shared jar contour"
    for image in (back, mask, front, base):
        logical = image.resize((image.width // SCALE, image.height // SCALE), Image.Resampling.NEAREST)
        assert scaled(logical).tobytes() == image.tobytes(), "Sprite is not aligned to the 4x pixel grid"
        assert not any(
            pixel[3] and pixel[1] > pixel[0] * 1.4 and pixel[1] > pixel[2] * 1.2 and pixel[1] > 70
            for y in range(logical.height)
            for x in range(logical.width)
            for pixel in (logical.getpixel((x, y)),)
        ), "A runtime jar sprite contains emerald-like green pixels"
    # The plaque's writable center contains only warm gold pixels, no glyphs.
    plaque = base.crop((112, 76, 400, 116))
    assert all(
        pixel[0] > 145 and pixel[1] > 75 and pixel[2] < 150 and pixel[3] == 255
        for y in range(plaque.height)
        for x in range(plaque.width)
        for pixel in (plaque.getpixel((x, y)),)
    ), "Pedestal plaque is not blank"


def main() -> None:
    OUTPUT.mkdir(parents=True, exist_ok=True)
    PREVIEW.parent.mkdir(parents=True, exist_ok=True)

    front_low = clean_alpha(Image.open(SOURCE / "empty-jar-draft.png").resize(
        JAR_SIZE, Image.Resampling.NEAREST))
    cavity = interior_coordinates(front_low)
    # Keep the center clear while adding a small transparent front-wall glint.
    front_glint = Image.new("RGBA", JAR_SIZE)
    glint = ImageDraw.Draw(front_glint)
    glint.rectangle((26, 44, 27, 76), fill=(245, 255, 255, 32))
    glint.rectangle((66, 43, 66, 79), fill=(232, 251, 255, 20))
    front_low = Image.alpha_composite(front_low, front_glint)

    back_low = Image.new("RGBA", JAR_SIZE)
    back_pixels = back_low.load()
    for x, y in cavity:
        # Shaded rear wall, independent of the emerald layer.
        tone = max(0, min(40, y - 37))
        back_pixels[x, y] = (36 + tone // 3, 53 + tone // 2, 61 + tone // 2, 158 - tone // 2)
    rear = ImageDraw.Draw(back_low)
    rear.rectangle((27, 31, 68, 36), fill=(64, 104, 129, 92))
    rear.line((24, 86, 71, 86), fill=(104, 180, 205, 150), width=1)

    mask_low = Image.new("RGBA", JAR_SIZE)
    mask_pixels = mask_low.load()
    for x, y in cavity:
        if all((x + dx, y + dy) in cavity for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            mask_pixels[x, y] = (255, 255, 255, 255)

    base_low = clean_alpha(Image.open(SOURCE / "blank-pedestal-draft.png").resize(
        BASE_SIZE, Image.Resampling.NEAREST))

    back, mask, front, base = map(scaled, (back_low, mask_low, front_low, base_low))
    validate(back, mask, front, base, cavity)
    for filename, image in (("glass_jar_back.png", back),
                            ("glass_jar_interior_mask.png", mask),
                            ("glass_jar_front.png", front),
                            ("glass_jar_pedestal.png", base)):
        image.save(OUTPUT / filename)

    # Preview gems are deliberately absent from the four runtime PNGs.
    gems_low = Image.new("RGBA", JAR_SIZE)
    gem_draw = ImageDraw.Draw(gems_low)
    for x, y in ((23, 74), (33, 76), (43, 74), (53, 75), (62, 74),
                 (28, 66), (40, 65), (52, 67), (59, 64), (35, 57), (48, 58)):
        make_gem(gem_draw, x, y)
    gems_low.putalpha(ImageChops.multiply(gems_low.getchannel("A"), mask_low.getchannel("A")))

    preview = Image.new("RGBA", (512, 510), (238, 229, 202, 255))
    preview.alpha_composite(base, (0, 350))
    preview.alpha_composite(back, (64, 0))
    preview.alpha_composite(scaled(gems_low), (64, 0))
    preview.alpha_composite(front, (64, 0))
    preview.save(PREVIEW)
    print("Validated: 4 RGBA PNGs; transparent corners; shared 96x104 contour; cavity mask; blank plaque.")
    print(f"Preview: {PREVIEW}")


if __name__ == "__main__":
    main()
