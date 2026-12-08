"""Write the textures vpp draws itself, into each library's textures/.

    python tools/gen-textures.py

Ours, not upstream's: what upstream builds out of procedural nodes (a
stippled insert's grid is a bump there) is drawn again here from its look.
"""

import math
import os

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIBRARIES = ("vpp", "vpp_lite")


def stipple(size=256, cells=8, flat=0.18, slope=0.9):
    """A stippled lens's grid as a tangent-space normal map (+Y up, as Godot
    reads one): each cell a shallow square pyramid, a flat rim between them.
    `cells` across the picture; its material lays the picture over 8 mm."""
    img = Image.new("RGB", (size, size))
    px = img.load()
    cell = size / cells
    for y in range(size):
        for x in range(size):
            u = (x % cell) / cell - 0.5
            v = (y % cell) / cell - 0.5
            nx = ny = 0.0
            if max(abs(u), abs(v)) < 0.5 - flat / 2:
                if abs(u) > abs(v):
                    nx = slope * (1 if u > 0 else -1)
                else:
                    ny = slope * (1 if v < 0 else -1)
            n = math.sqrt(nx * nx + ny * ny + 1.0)
            px[x, y] = tuple(int(round((c / n * 0.5 + 0.5) * 255)) for c in (nx, ny, 1.0))
    return img


def main():
    for lib in LIBRARIES:
        out = os.path.join(ROOT, "library", lib, "textures")
        if not os.path.isdir(os.path.join(ROOT, "library", lib)):
            continue
        os.makedirs(out, exist_ok=True)
        stipple().save(os.path.join(out, "insert_stipple_n.png"))
        print(os.path.relpath(os.path.join(out, "insert_stipple_n.png"), ROOT))


if __name__ == "__main__":
    main()
