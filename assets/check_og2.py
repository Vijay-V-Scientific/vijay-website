"""Verify the text layout of the generated og.png: every text band has clear
empty gap above and below it (no overlap), and the rightmost extent of each
band is reported so a too-long line would show up. Usage:
python3 check_og2.py [path/to/og.png]"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
DEFAULT = HERE / "og.png"

# (label, top, bottom) of each text band, as drawn by make_og.py
BANDS = [
    ("title", 262, 360),
    ("sub1", 382, 420),
    ("sub2", 442, 478),
    ("sub3", 498, 532),
    ("pill", 552, 612),
]
GAPS = [
    ("title", 237, 262),
    ("sub1", 360, 382),
    ("sub2", 420, 442),
    ("sub3", 478, 498),
    ("pill", 532, 552),
]


def measure(png=DEFAULT):
    img = np.array(Image.open(png).convert("RGB")).astype(int)
    out = {"size": img.shape[:2][::-1], "band_ink": {}, "gap_ink": {}, "band_xmax": {}}
    for label, y0, y1 in BANDS:
        band = (img[y0:y1, :1000, :].max(axis=2) > 140)
        out["band_ink"][label] = int(band.sum())
        xs = np.where(band.any(axis=0))[0]
        out["band_xmax"][label] = int(xs.max()) if len(xs) else 0
    for label, y0, y1 in GAPS:
        out["gap_ink"][label] = int(((img[y0:y1, :1000, :].max(axis=2) > 140)).sum())
    return out


if __name__ == "__main__":
    m = measure(Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT)
    print("band_ink:", m["band_ink"])
    print("gap_ink:", m["gap_ink"])
    print("band_xmax:", m["band_xmax"])
