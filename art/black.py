"""Finds blobs of pure black in finished sheets: a hand or a face that Cycles lost its colours for.

    python3 art/black.py [unit ...]      from the top of the repo; without names it looks at every sheet in data/art/units

Prints a line for each sheet that has some: its name, how many pixels, and the cells as (row, column).
"""
import glob, os, sys
from multiprocessing import Pool

import numpy as np
from PIL import Image
from scipy.ndimage import binary_erosion


def blob(a):
    """Where a picture is pure black, outlines left out: they are thinner than this."""
    return binary_erosion((a[..., :3].max(-1) <= 3) & (a[..., 3] > 250), iterations=2)


def black(path):
    a = np.asarray(Image.open(path).convert("RGBA")); spot = blob(a)
    y, x = np.nonzero(spot); return path, len(y), sorted({(int(i), int(j)) for i, j in zip(y // (a.shape[0] // (6 if a.shape[0] % 5 else 5)), x // (a.shape[1] // 8))})


if __name__ == "__main__":
    sheets = [f"data/art/units/{n}.png" for n in sys.argv[1:]] or [p for p in sorted(glob.glob("data/art/units/*.png")) if ".mask" not in p]
    with Pool(2) as pool: bad = [r for r in pool.imap_unordered(black, sheets, 4) if r[1] > 8]
    for path, n, cells in sorted(bad): print(os.path.basename(path), n, "pixels in", *cells)
    print(f"{len(sheets)} sheets, {len(bad)} with black blobs")
