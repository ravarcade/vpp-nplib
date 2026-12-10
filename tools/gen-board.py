"""Write a board: a bare playfield with library kits stamped on it in rows,
to see and play parts that have no table of their own.

    python tools/gen-board.py           # every board below
    ./tools/np.ps1 player --table C:/work/vpp/tables/fittings --shot f.png --shot-camera 2

A kit is stamped as the editor stamps it: each of its elements under
`<kit>_<element>`, moved to where the board puts the kit, its names
reached through `vpp::`. A board's cameras: the whole board, then one per
row, from the player's end.
"""

import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KITS = os.path.join(ROOT, "library", "vpp", "kits.ron")

#: Boards: name -> (playfield width, rows: (y, [(kit, x), ...])), mm.
BOARDS = {
    "fittings": (520.0, [
        (180.0, [("inlane_guide_stern_upper", 110.0), ("inlane_guide_stern_upper_mirrored", 410.0)]),
        (400.0, [("inlane_guide_metal_1", 40.0), ("inlane_guide_metal_1_mirrored", 480.0)]),
        (560.0, [("inlane_guide_metal_2", 60.0), ("inlane_guide_metal_2_mirrored", 460.0)]),
        (700.0, [("flat_rail", 80.0), ("ball_guide_bracket", 220.0), ("ramp_stop_rubber", 320.0)]),
        (820.0, [("ramp_start_1", 120.0), ("ramp_start_2", 220.0), ("wpc_trough", 380.0)]),
        (950.0, [("ball_silver", 50.0), ("leveler", 100.0), ("magnet_core", 150.0), ("em_wheel", 220.0),
                 ("solenoid", 320.0), ("wire_collar", 400.0), ("wires", 460.0)]),
        (1080.0, [("bulb_555_sleeved", 50.0), ("bulb_86", 90.0), ("light_socket", 140.0), ("spotlight", 210.0),
                  ("flasher_rivet", 280.0), ("bumper_gottlieb_screw", 400.0)]),
        (1210.0, [("bumper_sun", 50.0), ("bumper_1000", 130.0), ("bumper_1000_small", 210.0),
                  ("bumper_de_stippled", 290.0), ("bumper_flat_decal", 380.0), ("bumper_flat_decal_hole", 470.0)]),
        (1330.0, [("scoop_vuk", 150.0), ("scoop_square", 350.0)]),
        (1460.0, [("bumper_clear", 90.0), ("bumper_clear_bulb", 200.0), ("bumper_clear_led", 310.0),
                  ("bumper_clear_led_upper", 420.0)]),
        (1620.0, [("slingshot_left", 30.0), ("slingshot_right", 140.0), ("slingshot_bally_em_left", 190.0),
                  ("slingshot_bally_em_right", 300.0), ("slingshot_gottlieb_em_left", 350.0),
                  ("slingshot_gottlieb_em_right", 460.0)]),
        (1760.0, [("rollover_1in", 200.0), ("rollover_star", 320.0), ("insert_arrow_starburst_1", 420.0),
                  ("insert_circle_translucent_1", 480.0)]),
        (1880.0, [("target_static_williams", 200.0), ("target_static_bally", 320.0)]),
        (2000.0, [("wire_guide_1in", 30.0), ("wire_guide_1_3_8in", 80.0), ("wire_guide_1_1_2in", 130.0),
                  ("wire_guide_2in", 180.0), ("wire_guide_2_1_2in", 230.0), ("wire_guide_3_1_4in", 280.0),
                  ("wire_guide_1in_thin", 330.0), ("wire_guide_2in_thin", 380.0), ("inlane_guide_wire_de", 450.0)]),
    ]),
    "bats": (520.0, [
        (110.0, [("flipper_2in_left", 60.0), ("flipper_2in_right", 220.0),
                 ("flipper_2_1_4in_left", 280.0), ("flipper_2_1_4in_right", 440.0)]),
        (220.0, [("flipper_3in_left", 60.0), ("flipper_3in_right", 220.0),
                 ("flipper_2in_text_left", 280.0), ("flipper_2in_text_right", 440.0)]),
        (330.0, [("flipper_gottlieb_3_v2_left", 60.0), ("flipper_gottlieb_3_v2_right", 220.0),
                 ("flipper_gottlieb_3_v3_left", 280.0), ("flipper_gottlieb_3_v3_right", 440.0)]),
        (440.0, [("flipper_mini_1_left", 60.0), ("flipper_mini_1_right", 220.0),
                 ("flipper_mini_2_left", 280.0), ("flipper_mini_2_right", 440.0)]),
        (550.0, [("flipper_bally_3_left", 60.0), ("flipper_bally_3_right", 220.0)]),
    ]),
}

PROJECT = """#![enable(implicit_some)]
(
    format_version: 5,
    name: "%s",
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


def kit_elements(kits, name):
    """The element blocks of kit `name`: (key, item lines, visual lines)."""
    m = re.search(r'\n        "%s": \(\n            category: "\w+",\n            elements: \{\n(.*?)\n            \},\n        \),'
                  % re.escape(name), kits, re.S)
    if m is None:
        raise SystemExit("no kit %s in kits.ron" % name)
    found = []
    for e in re.finditer(r'                "(\w+)": \(\n                    item: \(\n(.*?)\n                    \),\n'
                         r'                    visual: \{\n(.*?)\n                    \},\n                \),',
                         m.group(1), re.S):
        found.append((e.group(1), e.group(2).split("\n"), e.group(3).split("\n")))
    return found


def stamp(kits, name, x, y):
    out = []
    for key, item, visual in kit_elements(kits, name):
        lines = []
        for line in item:
            c = re.match(r'(\s*)center: \(x: ([-\d.]+), y: ([-\d.]+)\),', line)
            if c:
                line = "%scenter: (x: %.3f, y: %.3f)," % (c.group(1), x + float(c.group(2)), y + float(c.group(3)))
            if line.lstrip().startswith(("(at: ", "path: [")):
                # A band's own node, and where its kicker throws it, and a
                # wire guide's path: in the table's frame. A cutout's outline
                # is in its node's, and stays.
                line = re.sub(r'(at|thrown): \(x: ([-\d.]+), y: ([-\d.]+)\)',
                              lambda m: "%s: (x: %.3f, y: %.3f)" % (m.group(1), x + float(m.group(2)),
                                                                   y + float(m.group(3))), line)
            line = re.sub(r'\(post: "(\w+)"\)', r'(post: "%s_\1")' % name, line)
            line = re.sub(r'(style|physics_profile): "(\w+)"', r'\1: "vpp::\2"', line)
            lines.append(line)
        shown = [re.sub(r'(mesh|material): "(\w+)"', r'\1: "vpp::\2"', v) for v in visual]
        out += ['            "%s_%s": (' % (name, key), '                layer: "playfield",',
                "                item: (", *[l[4:] for l in lines], "                ),",
                "                visual: {", *[v[4:] for v in shown], "                },", "            ),"]
    return out


def main():
    kits = open(KITS, encoding="utf-8").read()
    for board, (width, rows) in BOARDS.items():
        out_dir = os.path.join(ROOT, "tables", board)
        height = max(y for y, _ in rows) + 220.0
        elements = ["\n".join([
            '            "playfield": (', '                layer: "playfield",', "                item: (",
            '                    kind: "Playfield",', "                    size: (x: %.1f, y: %.1f)," % (width, height),
            "                    slope_deg: 6.5,", "                    material: None,", "                ),",
            '                visual: {"bed": (material: "base::wood_tabletop")},', "            ),"])]
        cameras = ["\n".join([
            "        // The whole board, from the player's end.", "        (", '            name: "all",',
            "            eye: (x: %.1f, y: %.1f, z: 650.0)," % (width / 2, height + 400.0),
            "            target: (x: %.1f, y: %.1f, z: 0.0)," % (width / 2, height / 2),
            "            fov_deg: 45.0,", "        ),"])]
        for y, placed in rows:
            for name, x in placed:
                elements.append("\n".join(stamp(kits, name, x, y)))
            cameras.append("\n".join([
                "        // %s." % ", ".join(n for n, _ in placed), "        (",
                '            name: "row %d",' % y,
                "            eye: (x: %.1f, y: %.1f, z: 230.0)," % (width / 2, y + 300.0),
                "            target: (x: %.1f, y: %.1f, z: 0.0)," % (width / 2, y),
                "            fov_deg: 45.0,", "        ),"]))
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, "project.ron"), "w", encoding="utf-8", newline="\n") as f:
            f.write(PROJECT % board)
        with open(os.path.join(out_dir, "table.ron"), "w", encoding="utf-8", newline="\n") as f:
            f.write("#![enable(implicit_some)]\n// Written by tools/gen-board.py: edit that, not this.\n"
                    "(\n    format_version: 31,\n    table: (\n        elements: {\n%s\n        },\n    ),\n)\n"
                    % "\n".join(elements))
        with open(os.path.join(out_dir, "cameras.ron"), "w", encoding="utf-8", newline="\n") as f:
            f.write("#![enable(implicit_some)]\n(\n    format_version: 0,\n    presets: [\n%s\n    ],\n)\n"
                    % "\n".join(cameras))
        print("tables/%s: %d kits" % (board, sum(len(p) for _, p in rows)))


if __name__ == "__main__":
    main()
