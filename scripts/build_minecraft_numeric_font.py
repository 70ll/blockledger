"""Derive the small ledger numeric font from the user-provided Minecraft ascii.png.

Optional regeneration requires Pillow and fontTools on the local Python used to
run this script. The generated TTF is committed for normal frontend builds.
"""

from pathlib import Path

from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "frontend/src/assets/minecraft/textures/font/ascii.png"
DESTINATION = ROOT / "frontend/src/assets/minecraft/ledger/minecraft_numeric.ttf"
CHARACTERS = "0123456789,.-+¥"
PIXEL = 100


def glyph_for(image: Image.Image, character: str):
    codepoint = ord(character)
    cell_x = (codepoint % 16) * 8
    cell_y = (codepoint // 16) * 8
    pen = TTGlyphPen(None)
    for row in range(8):
        for column in range(8):
            if image.getpixel((cell_x + column, cell_y + row))[3] <= 100:
                continue
            left = column * PIXEL
            bottom = (7 - row) * PIXEL
            pen.moveTo((left, bottom))
            pen.lineTo((left + PIXEL, bottom))
            pen.lineTo((left + PIXEL, bottom + PIXEL))
            pen.lineTo((left, bottom + PIXEL))
            pen.closePath()
    return pen.glyph()


def main() -> None:
    image = Image.open(SOURCE).convert("RGBA")
    if image.size != (128, 128):
        raise ValueError(f"unexpected ascii.png size: {image.size}")
    builder = FontBuilder(800, isTTF=True)
    names = [".notdef", *[f"uni{ord(character):04X}" for character in CHARACTERS]]
    builder.setupGlyphOrder(names)
    builder.setupCharacterMap({ord(c): f"uni{ord(c):04X}" for c in CHARACTERS})
    empty_pen = TTGlyphPen(None)
    glyphs = {".notdef": empty_pen.glyph()}
    glyphs.update({f"uni{ord(c):04X}": glyph_for(image, c) for c in CHARACTERS})
    builder.setupGlyf(glyphs)
    metrics = {".notdef": (600, 0)}
    metrics.update({
        f"uni{ord(character):04X}": (300 if character in ",." else 600, 0)
        for character in CHARACTERS
    })
    builder.setupHorizontalMetrics(metrics)
    builder.setupHorizontalHeader(ascent=800, descent=0)
    builder.setupNameTable({
        "familyName": "BlockLedger Minecraft Numeric",
        "styleName": "Regular",
        "uniqueFontIdentifier": "BlockLedger Minecraft Numeric 1.0",
        "fullName": "BlockLedger Minecraft Numeric",
        "psName": "BlockLedgerMinecraftNumeric",
        "version": "Version 1.0",
    })
    builder.setupOS2(sTypoAscender=800, sTypoDescender=0, usWinAscent=800, usWinDescent=0)
    builder.setupPost()
    builder.setupMaxp()
    DESTINATION.parent.mkdir(parents=True, exist_ok=True)
    builder.save(DESTINATION)
    print(f"generated {DESTINATION.name} from {SOURCE.name}")


if __name__ == "__main__":
    main()
