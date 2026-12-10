"""Write the textures vpp draws itself, into each library's textures/.

    python tools/gen-textures.py

Two kinds. Ours: what upstream builds out of procedural nodes (a stippled
insert's grid is a bump there) is drawn again here from its look. And
upstream's own pictures its shared and wood materials read, taken from
upstream/pinball-parts (tools/fetch-upstream.ps1): resized to the library's
budget, and its OpenEXR normal maps written as PNG, which Neopin reads.
"""

import math
import os

os.environ["OPENCV_IO_ENABLE_OPENEXR"] = "1"
import cv2  # noqa: E402  (after the switch above, which it reads on import)
import numpy  # noqa: E402
from PIL import Image  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIBRARIES = ("vpp", "vpp_lite")
UPSTREAM = os.path.join(ROOT, "upstream", "pinball-parts")
#: Upstream's pictures: (written as, upstream file, longest side in the full
#: library, in the lite one). All but the maple are Poly Haven's (CC0) by
#: their names; the maple's source upstream does not say (CREDITS.md).
TAKEN = [
    ("wood_maple.jpg", "Shared/Textures/Natural-Maple.jpg", 4096, 2048),
    ("wood_plywood_n.png", "Shared/Textures/plywood_nor_gl_4k.exr", 2048, 1024),
    ("wood_planks_n.png", "Shared/Textures/blue_painted_planks_nor_gl_1k.exr", 1024, 512),
    ("wood_planks_rough.png", "Shared/Textures/blue_painted_planks_rough_1k.jpg", 1024, 512),
    ("wood_kitchen_n.png", "Shared/Textures/kitchen_wood_nor_gl_1k.exr", 1024, 512),
    ("wear_scratches_n.png", "Shared/Textures/Scratches.jpeg", 1024, 512),
    # Two bumper caps' prints, laid on the caps' own unwrap.
    ("bumper_cap_sun_print.png", "Bumpers/Textures/Bumper Cap T2.png", 256, 256),
    ("bumper_cap_1000_print.png", "Bumpers/Textures/Bumper Cap T5.png", 128, 128),
]
#: Upstream's speckles, white where clean, turned into a roughness map: half
#: the material's roughness where clean, all of it on a speck — Neopin
#: multiplies a roughness map in, so a material wearing it writes twice its
#: clean roughness.
SPECKLES = ("wear_speckles_rough.png", "Shared/Textures/Speckles.png", 1024, 512)


def speckles(src, out, longest):
    pic = cv2.imread(src, cv2.IMREAD_GRAYSCALE).astype(numpy.float32) / 255.0
    pic = cv2.resize(pic, (longest, longest), interpolation=cv2.INTER_AREA)
    rough = 0.5 + 0.5 * (1.0 - pic)
    cv2.imwrite(out, numpy.clip(rough * 255.0 + 0.5, 0, 255).astype(numpy.uint8))


def taken(src, out, longest):
    """Upstream's picture at most `longest` on its longer side; a float
    (OpenEXR) one written as 8-bit, as a normal map is read either way."""
    pic = cv2.imread(src, cv2.IMREAD_UNCHANGED)
    if pic.dtype != numpy.uint8:
        pic = numpy.clip(pic * 255.0 + 0.5, 0, 255).astype(numpy.uint8)
    h, w = pic.shape[:2]
    scale = min(1.0, longest / max(h, w))
    if scale < 1.0:
        pic = cv2.resize(pic, (round(w * scale), round(h * scale)), interpolation=cv2.INTER_AREA)
    if out.endswith(".jpg"):
        cv2.imwrite(out, pic, [cv2.IMWRITE_JPEG_QUALITY, 90])
    else:
        cv2.imwrite(out, pic)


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
        for name, src, full, lite in TAKEN:
            taken(os.path.join(UPSTREAM, src), os.path.join(out, name), full if lib == "vpp" else lite)
            print(os.path.relpath(os.path.join(out, name), ROOT))
        name, src, full, lite = SPECKLES
        speckles(os.path.join(UPSTREAM, src), os.path.join(out, name), full if lib == "vpp" else lite)
        print(os.path.relpath(os.path.join(out, name), ROOT))


if __name__ == "__main__":
    main()
