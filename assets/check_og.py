"""Verify overall geometry of the generated og.png: canvas size, that the logo
mark actually rendered, and that no bright ink runs off the right edge or is
clipped at the bottom. Usage: python3 check_og.py [path/to/og.png]"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
DEFAULT = HERE / "og.png"


def measure(png=DEFAULT):
    img = np.array(Image.open(png).convert("RGB")).astype(int)
    H, W, _ = img.shape

    def ink(x0, x1, y0, y1, thr):
        return int(((img[y0:y1, x0:x1].max(axis=2) > thr)).sum())

    return {
        "size": (W, H),
        "mark_ink": ink(90, 222, 105, 237, 60),       # logo box top-left
        "right_edge_bright": ink(1050, W, 0, H, 140), # any bright ink near right edge
        "bottom_row_bright": ink(0, W, H - 1, H, 140),# ink in the very last row
    }


if __name__ == "__main__":
    for k, v in measure(Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT).items():
        print(f"{k}: {v}")
