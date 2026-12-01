"""Preview a reference-matched pedestal with the approved original jar."""

from pathlib import Path

from PIL import Image, ImageChops, ImageDraw

from create_savings_jar_assets import ROOT, clean_alpha, make_gem, scaled


ACTIVE = ROOT / "frontend" / "src" / "assets" / "minecraft" / "savings" / "glass_jar"
CANDIDATE = ROOT / "docs" / "asset-sources" / "savings-jar" / "revision-3"
PREVIEW = ROOT / "docs" / "asset-inventory" / "savings-jar-pedestal-revision-preview.png"


def main() -> None:
    draft = clean_alpha(Image.open(CANDIDATE / "blank-pedestal-draft.png").resize(
        (128, 40), Image.Resampling.NEAREST))
    # The first draft had wide transparent margins, making the base look like a
    # thin bar. Fill the intended 128x40 grid with the reference's heavier slab.
    cropped = draft.crop(draft.getbbox()).resize((124, 38), Image.Resampling.NEAREST)
    pedestal_low = Image.new("RGBA", (128, 40))
    pedestal_low.paste(cropped, (2, 1))
    pixels = pedestal_low.load()
    for y in range(40):
        for x in range(128):
            red, green, blue, alpha = pixels[x, y]
            if alpha and red > 110 and red > green * 1.13 and green > 60:
                # Tan wood-gold, closer to the reference than bright yellow.
                pixels[x, y] = (int(red * 0.86 + 2), int(green * 0.85 + 3),
                                int(blue * 0.9 + 14), alpha)
    pedestal = scaled(pedestal_low)
    assert pedestal.size == (512, 160) and pedestal.mode == "RGBA"
    assert pedestal.getpixel((0, 0))[3] == 0
    assert all(
        pixel[0] > 150 and pixel[1] > 75 and pixel[2] < 160 and pixel[3] == 255
        for y in range(80, 108)
        for x in range(132, 380)
        for pixel in (pedestal.getpixel((x, y)),)
    ), "The new nameplate is not blank"
    pedestal.save(CANDIDATE / "glass_jar_pedestal.png")

    back = Image.open(ACTIVE / "glass_jar_back.png").convert("RGBA")
    front = Image.open(ACTIVE / "glass_jar_front.png").convert("RGBA")
    mask = Image.open(ACTIVE / "glass_jar_interior_mask.png").convert("RGBA")
    gems = Image.new("RGBA", (96, 104))
    draw = ImageDraw.Draw(gems)
    for x, y in ((23, 74), (33, 76), (43, 74), (53, 75), (62, 74),
                 (28, 66), (40, 65), (52, 67), (59, 64), (35, 57), (48, 58)):
        make_gem(draw, x, y)
    low_mask = mask.resize((96, 104), Image.Resampling.NEAREST)
    gems.putalpha(ImageChops.multiply(gems.getchannel("A"), low_mask.getchannel("A")))

    preview = Image.new("RGBA", (512, 510), (238, 229, 202, 255))
    preview.alpha_composite(pedestal, (0, 350))
    preview.alpha_composite(back, (64, 0))
    preview.alpha_composite(scaled(gems), (64, 0))
    preview.alpha_composite(front, (64, 0))
    preview.save(PREVIEW)
    print(f"Validated new blank pedestal and saved composite preview: {PREVIEW}")


if __name__ == "__main__":
    main()
