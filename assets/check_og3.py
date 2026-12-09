"""Verify that the only bright ink below the tagline pill in og.png is its own
anti-aliased bottom edge (a single fading row), not a stray element or a
clipped glyph. Usage: python3 check_og3.py [path/to/og.png]"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
DEFAULT = HERE / "og.png"

PILL_BOTTOM = 612  # pill y in make_og.py: 552..612
ROWS_BELOW = 18    # pill bottom .. canvas bottom (630)


def measure(png=DEFAULT):
    img = np.array(Image.open(png).convert("RGB")).astype(int)
    H, W, _ = img.shape
    region = (img[PILL_BOTTOM:H, :W, :].max(axis=2) > 140)
    per_row = [int(region[y].sum()) for y in range(region.shape[0])]
    return {
        "H": H,
        "total_below_pill": int(region.sum()),
        "per_row": per_row,
    }


if __name__ == "__main__":
    m = measure(Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT)
    print("total below pill:", m["total_below_pill"])
    print("per-row:", m["per_row"])
