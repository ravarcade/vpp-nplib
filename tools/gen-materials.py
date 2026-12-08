"""Write library/vpp/materials.ron from the palette below.

    python tools/gen-materials.py

Upstream's materials are Cycles node trees; what survives into Neopin is a
colour, how metallic, how rough, and how see-through. The palette keeps
upstream's own numbers where it has plain ones — the colour groups' RGB
nodes, a Principled BSDF's inputs — in Blender's **linear** values, and this
turns them into the **sRGB** a `materials.ron` is written in.

Metals take their colour from upstream's "Metal Colors" group, which holds the
usual reflectance at normal incidence of each metal (steel 0.56/0.57/0.58 and
so on); upstream's metal materials reach theirs through a thin-film group this
library does not use (CREDITS.md), and nothing of it is read here. A metal's
roughness upstream is a base value lifted by a scratch map; the numbers here
are that base and a typical lift together, to be tuned against stills.

What is here is the set every kind shares — metals, plastics, rubbers, the
clear coloured plastic of posts and pegs. A kind's own (a bumper cap, an
insert, a flasher dome) is added with the kind.
"""

import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "library", "vpp", "materials.ron")

#: Upstream's colour groups for clear plastic, linear (Peg/Lane/Bumper Cap - Colors).
CLEAR_COLOURS = {
    "clear": (0.9, 0.9, 0.9),
    "red": (0.9, 0.0, 0.0),
    "amber": (0.9, 0.1865, 0.0),
    "orange": (0.9, 0.3772, 0.0),
    "yellow": (0.9, 0.78, 0.0),
    "green": (0.0, 0.9, 0.0),
    "blue": (0.0348, 0.2821, 0.9),
    "teal": (0.0, 0.5193, 0.9),
}

#: Metals: (comment, linear colour, roughness).
METALS = {
    "steel": ("Bare steel: posts, studs, brackets.", (0.56, 0.57, 0.58), 0.25),
    "steel_dirty": ("Steel under a table's dust, as upstream's AO-dirt variant: darker and duller.",
                    (0.45, 0.455, 0.46), 0.32),
    "chrome": ("Chromium plating: polished and nearly a mirror.", (0.55, 0.556, 0.554), 0.06),
    "zinc": ("Zinc-plated hardware: screws, nuts, washers.", (0.617, 0.577, 0.54), 0.2),
    "zinc_dirty": ("Zinc under dust.", (0.5, 0.47, 0.44), 0.35),
    "aluminium": ("Aluminium: rails, guides, brackets.", (0.913, 0.921, 0.925), 0.18),
    "aluminium_polished": ("Polished aluminium.", (0.913, 0.921, 0.925), 0.08),
    "aluminium_dirty": ("Aluminium under dust.", (0.75, 0.755, 0.76), 0.34),
    "copper": ("Copper: coil wire, contacts.", (0.955, 0.637, 0.538), 0.15),
    "silver": ("Silver: switch contacts.", (0.972, 0.96, 0.915), 0.08),
    "brass": ("Brass and gold-plated parts.", (1.0, 0.766, 0.366), 0.15),
}

#: How metallic a metal is drawn. Below a true metal's 1: a table's room is
#: dark, and a metal that only mirrors it reads black where upstream's, under
#: a bright sky, reads silver (first post stills); Neopin's own rails are 0.85.
METALLIC = 0.85

#: Opaque plastics: (comment, linear colour, roughness), from upstream's Principled values.
PLASTICS = {
    "plastic_black": ("Black glossy plastic: sockets, covers, caps.", (0.01, 0.01, 0.01), 0.14),
    "plastic_gray": ("Grey glossy plastic.", (0.1457, 0.1457, 0.1457), 0.14),
    "plastic_white": ("White glossy plastic.", (0.4336, 0.4336, 0.4336), 0.14),
    "plastic_white_translucent": ("Milky white plastic: spools, solenoid sleeves. Upstream lets "
                                  "light through it; here it is opaque, a little brighter.",
                                  (0.6, 0.6, 0.6), 0.14),
    "plastic_nylon": ("White nylon: spacers, nylon nuts.", (0.8, 0.8, 0.8), 0.1),
    "plastic_yellow": ("Yellow plastic: a post's sleeve.", (0.2049, 0.1741, 0.0), 0.14),
}

#: Rubbers: (comment, linear colour, roughness).
RUBBERS = {
    "rubber_black": ("Black rubber.", (0.0093, 0.0092, 0.009), 0.6),
    "rubber_white": ("White rubber: the usual ring on a post.", (0.5713, 0.5554, 0.5356), 0.5),
    "rubber_blue": ("Blue rubber.", (0.0199, 0.0197, 0.1565), 0.6),
    "rubber_magenta": ("Magenta rubber.", (0.1353, 0.0306, 0.0318), 0.6),
    "rubber_red": ("Red rubber: a bat's band.", (0.5, 0.0, 0.0), 0.6),
}

#: How much a clear coloured plastic covers what is behind it. Colourless
#: plastic gets far less: at the coloured plastics' cover its near-white reads
#: as milk, not as something seen through (first post stills).
CLEAR_ALPHA = 0.5
COLOURLESS_ALPHA = 0.2
CLEAR_ROUGHNESS = 0.1


def srgb(c):
    c = max(0.0, min(1.0, c))
    return 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055


def rgba(lin, a=1.0):
    r, g, b = (srgb(x) for x in lin)
    return "(r: %.3f, g: %.3f, b: %.3f, a: %.2f)" % (r, g, b, a)


def entry(name, comment, fields):
    lines = ["        // %s" % line for line in comment.split("\n")]
    lines.append('        "%s": (' % name)
    lines += ["            %s: %s," % kv for kv in fields]
    lines.append("        ),")
    return "\n".join(lines)


def main():
    out = []
    out.append("        // --- metals " + "-" * 60)
    for name, (comment, lin, rough) in METALS.items():
        out.append(entry(name, comment, [("albedo", rgba(lin)), ("metallic", "%.2f" % METALLIC), ("roughness", "%.2f" % rough)]))
    out.append("        // --- plastics " + "-" * 58)
    for name, (comment, lin, rough) in PLASTICS.items():
        out.append(entry(name, comment, [("albedo", rgba(lin)), ("metallic", "0.0"), ("roughness", "%.2f" % rough)]))
    out.append("        // --- clear coloured plastic: posts, pegs, lane guides " + "-" * 17)
    for colour, lin in CLEAR_COLOURS.items():
        comment = "Clear %s plastic, seen through." % colour if colour != "clear" else "Clear plastic, seen through."
        out.append(entry("clear_" + colour, comment, [
            ("albedo", rgba(lin, COLOURLESS_ALPHA if colour == "clear" else CLEAR_ALPHA)), ("metallic", "0.0"),
            ("roughness", "%.2f" % CLEAR_ROUGHNESS), ("transparency", '"Blend"')]))
    out.append("        // --- rubbers " + "-" * 59)
    for name, (comment, lin, rough) in RUBBERS.items():
        out.append(entry(name, comment, [("albedo", rgba(lin)), ("metallic", "0.0"), ("roughness", "%.2f" % rough)]))

    text = (
        "#![enable(implicit_some)]\n"
        "// Written by tools/gen-materials.py from its palette: edit that, not this.\n"
        "(\n"
        "    format_version: 1,\n"
        "    materials: {\n"
        + "\n".join(out)
        + "\n    },\n)\n"
    )
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print("%s: %d materials" % (os.path.relpath(OUT, ROOT), text.count('": (')))


if __name__ == "__main__":
    main()
