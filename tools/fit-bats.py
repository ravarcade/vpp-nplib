"""Measure each bat's collider off its models, into tools/parts.toml.

    python tools/fit-bats.py            # every bat: print, and write params
    python tools/fit-bats.py --dry-run  # print only

Neopin meets a bat as a base circle at the pivot, an end circle `length_mm`
along +X, and their outer tangents. Each left-hand bat's models (its core,
rubber and text, as the converter wrote them into library/vpp/assets) are
seen from above; their outline is what the ball touches, so the shape is
fitted round it: as close as it can lie with none of the outline outside
(the rubber's outer edge on its flat sides and round its ends), in
hundredths of a millimetre so rounding does not push the rubber out. The
right hand takes the same numbers. Tables already carrying a bat are not
touched: re-stamp or edit them.
"""

import math
import os
import re
import struct
import sys
import tomllib

import numpy
from scipy.optimize import minimize
from scipy.spatial import ConvexHull

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "library", "vpp", "assets")
PARTS = os.path.join(ROOT, "tools", "parts.toml")


def positions(path):
    """A .npmesh's positions, authoring mm: x, y down-table, z up."""
    data = open(path, "rb").read()
    at = 16
    while at < len(data):
        tag, size = data[at:at + 4], struct.unpack_from("<I", data, at + 4)[0]
        if tag == b"POSI":
            p = numpy.frombuffer(data[at + 8:at + 8 + size], "<f4").reshape(-1, 3) * 1000.0
            return p[:, [0, 2, 1]]
        at += 8 + size
    raise SystemExit("%s: no positions" % path)


def outline(part):
    """The bat's plan outline, densely sampled along its convex hull."""
    files = [os.path.join(ASSETS, "%s_%s.npmesh" % (part, role)) for role in ("core", "rubber", "text")]
    q = numpy.vstack([positions(f)[:, :2] for f in files if os.path.exists(f)])
    hull = q[ConvexHull(q).vertices]
    return numpy.vstack([numpy.linspace(a, b, 12, endpoint=False) for a, b in zip(hull, numpy.roll(hull, -1, 0))])


def distance(q, length, base, end):
    """Signed distance from plan points to the bat (negative inside)."""
    across, along = numpy.abs(q[:, 1]), q[:, 0]
    b = (base - end) / length
    a = math.sqrt(max(1e-9, 1.0 - b * b))
    k = -b * across + a * along
    return numpy.where(k < 0, numpy.hypot(across, along) - base,
                       numpy.where(k > a * length, numpy.hypot(across, along - length) - end,
                                   a * across + b * along - base))


#: How much more an outline point outside the shape costs than one inside.
OUTSIDE = 1000.0


def fit(part):
    """(length, base, end, worst gap inside, worst point outside), mm."""
    q = outline(part)
    tip = q[:, 0].max()
    near = lambda v: (distance(q, *v) ** 2).mean()
    start = min((minimize(near, s, method="Nelder-Mead", options={"xatol": 0.01, "fatol": 1e-7, "maxiter": 6000})
                 for s in ((tip - 5, 11, 5), (tip - 8, 11, 8), (tip - 3, 10, 3))), key=lambda r: r.fun).x

    def round_it(v):
        d = distance(q, *v)
        return (d ** 2).mean() + OUTSIDE * (numpy.maximum(d, 0.0) ** 2).mean()

    best = minimize(round_it, start, method="Nelder-Mead", options={"xatol": 0.005, "fatol": 1e-9, "maxiter": 8000})
    length, base, end = (round(float(v), 2) for v in best.x)
    d = distance(q, length, base, end)
    return length, base, end, float(-d.min()), float(d.max())


def main():
    dry = "--dry-run" in sys.argv
    with open(PARTS, "rb") as f:
        bats = [p["name"] for p in tomllib.load(f)["part"] if p.get("kind") == "Flipper"
                and not p["name"].endswith("_right")]
    text = open(PARTS, encoding="utf-8", newline="").read()
    nl = "\r\n" if "\r\n" in text else "\n"
    for part in bats:
        length, base, end, gap, out = fit(part)
        print("%-26s length %6.2f  base %5.2f  end %5.2f  gap to the rubber up to %.2f mm, outside %.2f"
              % (part, length, base, end, gap, out))
        for name in (part, part + "_right"):
            at = text.find('name = "%s"%s' % (name, nl))
            if at < 0:
                continue
            start = text.index("params = {", at)
            stop = text.index("}", start)
            text = text[:start] + re.sub(
                r"length_mm = [\d.]+, base_radius_mm = [\d.]+, end_radius_mm = [\d.]+",
                "length_mm = %s, base_radius_mm = %s, end_radius_mm = %s" % (length, base, end),
                text[start:stop]) + text[stop:]
    if not dry:
        open(PARTS, "w", encoding="utf-8", newline="").write(text)


if __name__ == "__main__":
    main()
