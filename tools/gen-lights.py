"""Write library/vpp/lights.ron: the lamp looks vpp's lamps are placed with.

    python tools/gen-lights.py

A style is the light, nothing about where it stands: a lamp's height and where
its light sits in its model are its kit's (Neopin's ADR-0042). Every entry
writes its purpose, which says which fixture it is drawn as. The colours are
upstream's flasher and insert colours, brightest channel one.
"""

import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "library", "vpp", "lights.ron")

#: Linear, as tools/gen-materials.py has them.
FLASHER_COLOURS = {
    "white": (0.9, 0.9, 0.9), "red": (0.9, 0.03, 0.019), "amber": (1.0, 0.503, 0.25),
    "yellow": (0.8, 0.72, 0.202), "green": (0.25, 1.0, 0.25), "blue": (0.0, 0.062, 0.85),
    "purple": (0.653, 0.121, 0.8),
}
INSERT_COLOURS = {
    "white": (0.9, 0.9, 0.9), "red": (1.0, 0.153, 0.07), "amber": (1.0, 0.503, 0.25),
    "yellow": (1.0, 0.9, 0.25), "green": (0.25, 1.0, 0.25), "blue": (0.125, 0.5, 1.0),
}


def colour(lin, bright=1.0):
    top = max(lin) or 1.0
    return "(r: %.2f, g: %.2f, b: %.2f)" % tuple(c / top * bright for c in lin)


def main():
    out = [
        "        // General illumination: a warm incandescent bulb, shadowless, as a",
        "        // table's hundred lamps must be (Neopin's docs/notes/lighting.md).",
        '        "bulb_warm": (purpose: "Bulb", light_color: (r: 1.00, g: 0.78, b: 0.52), energy: 0.8, range_mm: 210.0),',
        "        // Flashers: bright and far, and casting, the only lamps that do.",
    ]
    for name, lin in FLASHER_COLOURS.items():
        out.append('        "flasher_%s": (purpose: "Flasher", light_color: %s, energy: 4.0, range_mm: 700.0, '
                   'shadow: (kind: "Dynamic")),' % (name, colour(lin)))
    # Half bright: a full white light burns the lens it tints to white, and a
    # colour at half is the one the author changes (author, by eye).
    out.append("        // Inserts: a short reach keeps a lit insert off its neighbours.")
    for name, lin in INSERT_COLOURS.items():
        out.append('        "insert_%s": (purpose: "Insert", light_color: %s, range_mm: 60.0),'
                   % (name, colour(lin, 0.5)))
    text = ("#![enable(implicit_some)]\n"
            "// Written by tools/gen-lights.py: edit that, not this.\n"
            "(\n    format_version: 4,\n    lights: {\n" + "\n".join(out) + "\n    },\n)\n")
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print("%s: %d styles" % (os.path.relpath(OUT, ROOT), text.count('purpose:')))


if __name__ == "__main__":
    main()
