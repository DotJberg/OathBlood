"""Which packed recruiting sheets have a body that touches the edge of its cell at any moment: python3 art/recruit_edges.py
A pike whose tip leaves the picture at the top is no fault; a creature cut off outside is: render it again."""
import numpy as np, sys
from PIL import Image
from pathlib import Path
D = Path("data/art/recruit")
for line in (D / "units.txt").read_text().split("\n"):
    p = line.split()
    if len(p) < 11 or p[0] == "#": continue
    name, w, h, cols = p[0], int(p[1]), int(p[2]), int(p[3]); n = sum(int(r.split(":")[1]) for r in p[10].split(","))
    a = np.asarray(Image.open(D / f"units/{name}.alpha.png").convert("L"))
    hit = {}
    for i in range(n):
        c = a[(i // cols) * h:(i // cols + 1) * h, (i % cols) * w:(i % cols + 1) * w] > 150
        for side, edge in (("top", c[:2]), ("bottom", c[-2:]), ("left", c[:, :2]), ("right", c[:, -2:])):
            if edge.sum() > 3: hit[side] = max(hit.get(side, 0), int(edge.sum() // 2))
    if hit: print(name, hit, "at", int(p[6]) / 10, int(p[7]) / 10, "foot", int(p[4]) / 10, int(p[5]) / 10, "cell", w, h, "depth", p[8])
