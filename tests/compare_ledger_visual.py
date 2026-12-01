"""Create reproducible same-size visual evidence for the ledger reference.

Run with the system Python that has Pillow installed:
python tests/compare_ledger_visual.py ACTUAL_SCREENSHOT OUTPUT_PREFIX [REFERENCE_IMAGE]
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageOps, ImageStat


REFERENCE = Path(__file__).resolve().parents[1] / "docs/design-reference/本月记账.jpg"
REGIONS = {
    "header": (420, 0, 1320, 215),
    "navigation": (40, 220, 415, 810),
    "book": (415, 210, 1575, 905),
    "left_page": (445, 245, 960, 875),
    "right_page": (1000, 245, 1540, 875),
}


def mean_absolute_difference(image: Image.Image) -> float:
    return round(sum(ImageStat.Stat(image).mean) / 3, 2)


def main() -> None:
    if len(sys.argv) not in (3, 4):
        raise SystemExit("usage: compare_ledger_visual.py ACTUAL_SCREENSHOT OUTPUT_PREFIX [REFERENCE_IMAGE]")
    actual_path, prefix = Path(sys.argv[1]), Path(sys.argv[2])
    reference = Image.open(Path(sys.argv[3]) if len(sys.argv) == 4 else REFERENCE).convert("RGB")
    actual = Image.open(actual_path).convert("RGB")
    if actual.size != reference.size:
        raise SystemExit(f"size mismatch: reference {reference.size}, actual {actual.size}")

    prefix.parent.mkdir(parents=True, exist_ok=True)
    overlay = Image.blend(reference, actual, 0.5)
    overlay.save(prefix.with_name(prefix.name + "-overlay.png"))

    difference = ImageChops.difference(reference, actual)
    channels = difference.split()
    intensity = ImageChops.lighter(ImageChops.lighter(channels[0], channels[1]), channels[2])
    heatmap = ImageOps.colorize(
        intensity, black="#101a34", mid="#e53b3b", white="#ffe668", midpoint=92
    )
    heatmap.save(prefix.with_name(prefix.name + "-heatmap.png"))

    scores = {"size": list(reference.size), "mae": mean_absolute_difference(difference)}
    scores["regions"] = {
        name: mean_absolute_difference(difference.crop(box))
        for name, box in REGIONS.items()
    }
    print(json.dumps(scores, ensure_ascii=False))


if __name__ == "__main__":
    main()
