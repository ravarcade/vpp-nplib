"""Write tables/samples_brushed: upstream's Brushed_Metal_1 maps tried on the
library's metals, to judge whether the library should take them.

    python tools/gen-brushed.py
    ./tools/np.ps1 player --table C:/work/vpp/tables/samples_brushed --lamps 1

Upstream keeps the four maps in Shared/Textures but no material of its own
reads them. Here each row is one metal on a curved part, and each column
lays more of the maps on it: the library's material as it is, then the
roughness map alone, the normal map alone, the colour map alone, all four,
and all four at twice the size. The maps live in the table's own textures/,
not in the library, until the library takes them. Lit with `--lamps 1`.
"""

import importlib.util
import os
import re

import cv2

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "tables", "samples_brushed")
UPSTREAM = os.path.join(ROOT, "upstream", "pinball-parts", "Shared", "Textures")

spec = importlib.util.spec_from_file_location("samples", os.path.join(ROOT, "tools", "gen-samples.py"))
samples = importlib.util.module_from_spec(spec)
spec.loader.exec_module(samples)

#: Upstream's maps, as the table's own textures: (name, file).
MAPS = [("brushed_colour", "Brushed_Metal_1_basecolor.jpg"), ("brushed_n", "Brushed_Metal_1_normal.jpg"),
        ("brushed_rough", "Brushed_Metal_1_roughness.jpg"), ("brushed_metal", "Brushed_Metal_1_metallic.jpg")]
#: How large one picture of them is laid, mm, and the last column's.
SIZE_MM, LARGE_MM = 60.0, 120.0
#: The columns: (label, fields set over the library's entry).
COLUMNS = [
    ("as now", {}),
    ("roughness map", {"roughness_texture": '"brushed_rough"', "roughness": "1.0"}),
    ("normal map", {"normal_texture": '"brushed_n"', "normal_strength": "1.0"}),
    ("colour map", {"albedo_texture": '"brushed_colour"'}),
    ("all four", {"roughness_texture": '"brushed_rough"', "roughness": "1.0", "normal_texture": '"brushed_n"',
                  "normal_strength": "1.0", "albedo_texture": '"brushed_colour"',
                  "metallic_texture": '"brushed_metal"', "metallic": "1.0"}),
    ("all four, twice the size", {"roughness_texture": '"brushed_rough"', "roughness": "1.0",
                                  "normal_texture": '"brushed_n"', "normal_strength": "1.0",
                                  "albedo_texture": '"brushed_colour"', "metallic_texture": '"brushed_metal"',
                                  "metallic": "1.0", "texture_size_mm": "(x: %.1f, y: %.1f)" % (LARGE_MM, LARGE_MM)}),
]
#: (material, what wears it, ornament turn deg)
ROWS = [("aluminium_polished", "scoop_vuk", 90.0), ("steel", "scoop_vuk", 90.0), ("zinc", "scoop_vuk", 90.0)]


def fields(body):
    """A library entry's body as ordered (field, value) pairs."""
    return [(m.group(1), m.group(2)) for m in re.finditer(r"\n\s*(\w+): (.*),", "\n" + body)]


def variant(body, over):
    kept = dict(fields(body))
    for key, value in list(kept.items()):
        if key.endswith("_texture"):
            kept[key] = re.sub(r'"(\w+)"', r'"vpp::\1"', value)
    kept.update(over)
    kept.setdefault("texture_size_mm", "(x: %.1f, y: %.1f)" % (SIZE_MM, SIZE_MM))
    return "\n".join("            %s: %s," % kv for kv in kept.items())


def main():
    entries = samples.library_entries()
    os.makedirs(os.path.join(OUT, "textures"), exist_ok=True)
    assets = []
    for name, src in MAPS:
        picture = cv2.imread(os.path.join(UPSTREAM, src), cv2.IMREAD_UNCHANGED)
        picture = cv2.resize(picture, (1024, 1024), interpolation=cv2.INTER_AREA)
        cv2.imwrite(os.path.join(OUT, "textures", name + ".png"), picture)
        assets.append('        "%s": (path: "textures/%s.png", kind: "Texture"),' % (name, name))
    materials, elements, cameras = [], [], []
    x0, dx, y0, dy = samples.COLUMN_X0, samples.COLUMN_DX, samples.ROW_Y0, samples.ROW_DY
    width = x0 * 2 + dx * (len(COLUMNS) - 1)
    for row, (material, mesh, turn) in enumerate(ROWS):
        y = y0 + dy * row
        for col, (label, over) in enumerate(COLUMNS):
            x = x0 + dx * col
            name = "%s_%d" % (material, col)
            materials.append('        // %s, %s.\n        "%s": (\n%s\n        ),'
                             % (material, label, name, variant(entries[material], over)))
            elements.append(samples.ornament(name, x, y, mesh, name, turn, 0.0))
            elements.append(samples.lamp(name + "_lamp", x + samples.LAMP[0], y + samples.LAMP[1]))
        cameras.append("\n".join([
            "        // %s: %s." % (material, "; ".join(label for label, _ in COLUMNS)), "        (",
            '            name: "%s",' % material,
            "            eye: (x: %.1f, y: %.1f, z: %.1f)," % (width / 2, y + samples.EYE[0], samples.EYE[1]),
            "            target: (x: %.1f, y: %.1f, z: 15.0)," % (width / 2, y),
            "            fov_deg: %.1f," % samples.EYE[2], "        ),"]))
    height = y0 * 2 + dy * (len(ROWS) - 1) + 200.0
    playfield = "\n".join([
        '            "playfield": (', '                layer: "playfield",', "                item: (",
        '                    kind: "Playfield",', "                    size: (x: %.1f, y: %.1f)," % (width, height),
        "                    slope_deg: 6.5,", "                    material: None,", "                ),",
        '                visual: {"bed": (material: "base::wood_tabletop")},', "            ),"])
    project = samples.PROJECT.replace('name: "samples"', 'name: "samples_brushed"').replace(
        "    assets: {},", "    assets: {\n%s\n    }," % "\n".join(assets))
    with open(os.path.join(OUT, "project.ron"), "w", encoding="utf-8", newline="\n") as f:
        f.write(project)
    with open(os.path.join(OUT, "materials.ron"), "w", encoding="utf-8", newline="\n") as f:
        f.write("// Written by tools/gen-brushed.py: the library's metals under upstream's\n"
                "// Brushed_Metal_1 maps, `<metal>_<column>`.\n"
                "(\n    format_version: 0,\n    materials: {\n%s\n    },\n)\n" % "\n".join(materials))
    with open(os.path.join(OUT, "table.ron"), "w", encoding="utf-8", newline="\n") as f:
        f.write("#![enable(implicit_some)]\n(\n    format_version: 31,\n    table: (\n        elements: {\n"
                "%s\n%s\n        },\n    ),\n)\n" % (playfield, "\n".join(elements)))
    with open(os.path.join(OUT, "cameras.ron"), "w", encoding="utf-8", newline="\n") as f:
        f.write("#![enable(implicit_some)]\n(\n    format_version: 0,\n    presets: [\n"
                "        // Every row, from the player's end.\n        (\n            name: \"all\",\n"
                "            eye: (x: %.1f, y: %.1f, z: 700.0),\n" % (width / 2, height + 450.0) +
                "            target: (x: %.1f, y: %.1f, z: 0.0),\n" % (width / 2, height / 2) +
                "            fov_deg: 42.0,\n        ),\n%s\n    ],\n)\n" % "\n".join(cameras))
    print("tables/samples_brushed: %d materials, %d rows" % (len(materials), len(ROWS)))


if __name__ == "__main__":
    main()
