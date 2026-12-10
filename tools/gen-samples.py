"""Write tables/samples: the library's worn materials side by side at several
normal strengths, to choose them by eye.

    python tools/gen-samples.py
    ./tools/np.ps1 player --table C:/work/vpp/tables/samples --shot s.png --shot-camera 2

Each row is one material on a part that wears it; the leftmost column is the
strength the library has now, the rightmost none at all. The table's own
materials.ron holds the copies, named `<material>_<strength in hundredths>`,
each the library's entry with only `normal_strength` changed.
"""

import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIBRARY = os.path.join(ROOT, "library", "vpp", "materials.ron")
OUT = os.path.join(ROOT, "tables", "samples")

METAL = [0.35, 0.10, 0.05, 0.02, 0.01, 0.0]
PLASTIC = [0.20, 0.10, 0.05, 0.02, 0.01, 0.0]
CLEAR = [0.12, 0.06, 0.03, 0.02, 0.01, 0.0]
WOOD = [3.0, 1.0, 0.6, 0.3, 0.15, 0.0]

#: (material, strengths, what wears it: a vpp mesh, or None for a wall
#: block, ornament turn deg, ornament dz mm)
ROWS = [
    ("steel", METAL, "scoop_vuk", 90.0, 0.0),
    ("aluminium_polished", METAL, "scoop_capcom_hood", 90.0, 0.0),
    ("plastic_white", PLASTIC, "spinner_stern_plate", 0.0, 0.0),
    ("clear_amber", CLEAR, "lane_guide_hood_model", 0.0, 0.0),
    ("wood_wall", WOOD, None, 0.0, 0.0),
    ("wood_painted_black", WOOD, None, 0.0, 0.0),
    ("wood_painted_black_smooth", WOOD, None, 0.0, 0.0),
]

COLUMN_X0, COLUMN_DX = 60.0, 80.0
ROW_Y0, ROW_DY = 130.0, 260.0
WALL = (60.0, 40.0, 50.0)  # x, y, height mm
#: A row's camera: behind it toward the player mm, up mm, vertical fov deg.
EYE = (300.0, 260.0, 45.0)
#: A sample's lamp, from its centre: x, y mm (behind it, up the table).
LAMP = (28.0, -45.0)

PROJECT = """#![enable(implicit_some)]
(
    format_version: 5,
    name: "samples",
    author: "",
    min_player_version: "0.0.1",
    layers: {
        "playfield": (
            name: "Playfield",
            visible: true,
            order: 0,
        ),
    },
    assets: {},
    libraries: [
        (name: "vpp", version: "0.1.0")
    ],
    fallback: None,
    version: None,
)
"""


def library_entries():
    text = open(LIBRARY, encoding="utf-8").read()
    return {m.group(1): m.group(2) for m in re.finditer(r'\n        "(\w+)": \((.*?)\n        \),', text, re.S)}


def variant(body, strength):
    body = re.sub(r'(_texture): "(\w+)"', r'\1: "vpp::\2"', body)
    return re.sub(r"normal_strength: [\d.]+", "normal_strength: %.2f" % strength, body)


def name_of(material, strength):
    return "%s_%03d" % (material, round(strength * 100))


def ornament(key, x, y, mesh, material, turn, dz):
    item = ['                    kind: "Ornament",',
            "                    center: (x: %.1f, y: %.1f)," % (x, y)]
    if dz:
        item.append("                    dz_mm: %.1f," % dz)
    if turn:
        item.append("                    rotation_deg: %.1f," % turn)
    item.append("                    collidable: false,")
    return "\n".join([
        '            "%s": (' % key,
        '                layer: "playfield",',
        "                item: (", *item, "                ),",
        '                visual: {"model": (mesh: "vpp::%s", material: "%s")},' % (mesh, material),
        "            ),"])


def lamp(key, x, y):
    """A white bulb behind a sample, for the highlight its scratches show in
    (lit by the player's `--lamps 1`)."""
    return "\n".join([
        '            "%s": (' % key,
        '                layer: "playfield",',
        "                item: (",
        '                    kind: "Light",',
        "                    center: (x: %.1f, y: %.1f)," % (x, y),
        "                    offset_mm: (x: 0.0, y: 0.0, z: 6.3),",
        '                    style: "base::bulb_white",',
        "                ),",
        '                visual: {',
        '                    "bulb": (mesh: "base::lamp_bulb", bind: (effect: "Emission")),',
        '                    "mount": (mesh: "base::lamp_bulb_mount", material: "base::lamp_mount"),',
        "                },",
        "            ),"])


def wall(key, x, y, material):
    w, d, h = WALL
    pts = [(x - w / 2, y - d / 2), (x + w / 2, y - d / 2), (x + w / 2, y + d / 2), (x - w / 2, y + d / 2)]
    points = "".join("                            (at: (x: %.1f, y: %.1f)),\n" % p for p in pts)
    return "\n".join([
        '            "%s": (' % key,
        '                layer: "playfield",',
        "                item: (",
        '                    kind: "Wall",',
        "                    shape: (",
        '                        kind: "Polygon",',
        "                        points: [",
        points.rstrip("\n"),
        "                        ],",
        "                    ),",
        "                    top_mm: %.1f," % h,
        "                ),",
        '                visual: {"body": (material: "%s")},' % material,
        "            ),"])


def main():
    entries = library_entries()
    materials, elements, cameras = [], [], []
    width = COLUMN_X0 * 2 + COLUMN_DX * 5
    for row, (material, strengths, mesh, turn, dz) in enumerate(ROWS):
        y = ROW_Y0 + ROW_DY * row
        for col, strength in enumerate(strengths):
            x = COLUMN_X0 + COLUMN_DX * col
            name = name_of(material, strength)
            materials.append('        "%s": (%s\n        ),' % (name, variant(entries[material], strength)))
            key = "%s_%d" % (material, col)
            elements.append(ornament(key, x, y, mesh, name, turn, dz) if mesh else wall(key, x, y, name))
            elements.append(lamp(key + "_lamp", x + LAMP[0], y + LAMP[1]))
        cameras.append("\n".join([
            "        // %s: %s" % (material, ", ".join("%g" % s for s in strengths)),
            "        (",
            '            name: "%s",' % material,
            "            eye: (x: %.1f, y: %.1f, z: %.1f)," % (width / 2, y + EYE[0], EYE[1]),
            "            target: (x: %.1f, y: %.1f, z: 15.0)," % (width / 2, y),
            "            fov_deg: %.1f," % EYE[2],
            "        ),"]))
    height = ROW_Y0 * 2 + ROW_DY * (len(ROWS) - 1) + 200.0
    playfield = "\n".join([
        '            "playfield": (',
        '                layer: "playfield",',
        "                item: (",
        '                    kind: "Playfield",',
        "                    size: (x: %.1f, y: %.1f)," % (width, height),
        "                    slope_deg: 6.5,",
        "                    material: None,",
        "                ),",
        '                visual: {"bed": (material: "base::wood_tabletop")},',
        "            ),"])
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "project.ron"), "w", encoding="utf-8", newline="\n") as f:
        f.write(PROJECT)
    with open(os.path.join(OUT, "materials.ron"), "w", encoding="utf-8", newline="\n") as f:
        f.write("// Written by tools/gen-samples.py: the library's worn materials at several\n"
                "// normal strengths, `<name>_<hundredths>`.\n"
                "(\n    format_version: 0,\n    materials: {\n%s\n    },\n)\n" % "\n".join(materials))
    with open(os.path.join(OUT, "table.ron"), "w", encoding="utf-8", newline="\n") as f:
        f.write("#![enable(implicit_some)]\n(\n    format_version: 31,\n    table: (\n        elements: {\n"
                "%s\n%s\n        },\n    ),\n)\n" % (playfield, "\n".join(elements)))
    with open(os.path.join(OUT, "cameras.ron"), "w", encoding="utf-8", newline="\n") as f:
        f.write("#![enable(implicit_some)]\n(\n    format_version: 0,\n    presets: [\n"
                "        // Every row, from the player's end.\n        (\n"
                '            name: "all",\n'
                "            eye: (x: %.1f, y: %.1f, z: 700.0),\n" % (width / 2, height + 450.0) +
                "            target: (x: %.1f, y: %.1f, z: 0.0),\n" % (width / 2, height / 2) +
                "            fov_deg: 42.0,\n        ),\n%s\n    ],\n)\n" % "\n".join(cameras))
    print("tables/samples: %d materials, %d rows" % (len(materials), len(ROWS)))


if __name__ == "__main__":
    main()
