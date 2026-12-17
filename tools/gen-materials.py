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

#: Target plastics, opaque: upstream's target red 0.8274/0/0 and white 0.8,
#: the rest the clear plastics' hues.
TARGET_COLOURS = {
    "red": (0.8274, 0.0, 0.0),
    "white": (0.8, 0.8, 0.8),
    "yellow": (0.9, 0.78, 0.0),
    "orange": (0.9, 0.3772, 0.0),
    "green": (0.0, 0.9, 0.0),
    "blue": (0.0348, 0.2821, 0.9),
}
TARGET_ROUGHNESS = 0.2

#: Kickers' cups and the playfield's cut wood: (comment, linear colour,
#: roughness). Upstream's kicker seat is a glossy red plastic, Data East's an
#: amber one.
KICKER = {
    "kicker_red": ("A kicker's red plastic cup.", (0.35, 0.012, 0.01), 0.15),
    "kicker_amber": ("A kicker's amber plastic cup.", (0.55, 0.3, 0.02), 0.15),
    "wood_cut": ("The playfield's wood where a hole is cut through it.", (0.3, 0.17, 0.07), 0.8),
}

#: Lamps' glass, lit by their own light: every one casts no shadow (a table
#: carries a hundred) and names the diffuser it is, as Neopin's lamps do.
#: Upstream's colour groups, linear: Flasher - Colors and Insert - Colors.
FLASHER_COLOURS = {
    "white": (0.9, 0.9, 0.9), "red": (0.9, 0.03, 0.019), "amber": (1.0, 0.503, 0.25),
    "yellow": (0.8, 0.72, 0.202), "green": (0.25, 1.0, 0.25), "blue": (0.0, 0.062, 0.85),
    "purple": (0.653, 0.121, 0.8),
}
INSERT_COLOURS = {
    "white": (0.9, 0.9, 0.9), "red": (1.0, 0.153, 0.07), "amber": (1.0, 0.503, 0.25),
    "yellow": (1.0, 0.9, 0.25), "green": (0.25, 1.0, 0.25), "blue": (0.125, 0.5, 1.0),
}

#: Bats' plastics, upstream's bat colours (linear).
BAT_COLOURS = {"white": (0.9, 0.9, 0.9), "yellow": (1.0, 0.8, 0.1), "blue": (0.0093, 0.0122, 0.1956)}

#: Plastic insulation on a wire, upstream's eight (linear), roughness 0.27.
WIRE_COLOURS = {
    "black": (0.0, 0.0, 0.0), "brown": (0.0878, 0.0162, 0.0157), "green": (0.0048, 0.1295, 0.0044),
    "grey": (0.1354, 0.1354, 0.1354), "orange": (0.2686, 0.0945, 0.0101), "red": (0.2686, 0.0136, 0.0062),
    "white": (0.4105, 0.4105, 0.4105), "yellow": (0.6758, 0.5347, 0.0093),
}
#: How far one picture of the maple reaches, mm: upstream lays it on the
#: table's own coordinates at 1.5 and 0.75 repeats a metre.
MAPLE_MM = (667.0, 1333.0)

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
#: How much more every see-through plastic and glass covers than its first
#: numbers (author, by eye: all of them read 10-20% too clear).
DENSER = 0.12


def seen(alpha):
    """A see-through surface's alpha, made the denser `DENSER` says."""
    return min(1.0, alpha + DENSER)


#: The coloured ones: 200 of 255 (author, on tables/samples).
CLEAR_ALPHA = 200.0 / 255.0
COLOURLESS_ALPHA = seen(0.2)
CLEAR_ROUGHNESS = 0.1

#: The woods' grain, and the black they are painted: 40 of 255 in sRGB, as
#: linear (author, on tables/samples; 0.01 read as a hole).
WOOD_NORMAL = "0.3"
PAINTED_BLACK = (((40.0 / 255.0 + 0.055) / 1.055) ** 2.4,) * 3


#: A bumper's own: (comment, linear colour, roughness, alpha, backlight).
#: **None of them casts a shadow.** The bumper's light stands among its parts,
#: and a light that sees the closest thing round it draws body, ring and cap as
#: one shadow over half the table (Neopin's base bumper says the same).
#: Upstream's bumper plastics: red 0.2809/0.01/0.0068, white 0.9 letting light
#: through; caps take the clear colours above.
BUMPER = {
    "bumper_body": ("A bumper's body, the white column under the cap.", (0.6, 0.6, 0.6), 0.3, 1.0, None),
    "bumper_red": ("A bumper's red plastic: the skirt, a daisy cap's petals.",
                   (0.2809, 0.01, 0.0068), 0.14, 1.0, None),
    "bumper_white": ("A bumper's white plastic: a skirt, a cap's dome, lit from inside.",
                     (0.8, 0.8, 0.8), 0.2, 1.0, 0.6),
    "bumper_black": ("A bumper's black glossy plastic: a deco cap's rim.", (0.01, 0.01, 0.01), 0.14, 1.0, None),
    "bumper_ring": ("A bumper's ring: steel, and the part seen moving.", (0.56, 0.57, 0.58), 0.25, 1.0, None),
}
#: The clear caps' colours, of CLEAR_COLOURS, and how much they cover: more than
#: a post's, a cap is thick moulding with its lamp behind it.
CAP_COLOURS = ["clear", "red", "amber", "yellow", "green", "blue"]
CAP_ALPHA = seen(0.6)
CAP_COLOURLESS_ALPHA = seen(0.3)


def srgb(c):
    c = max(0.0, min(1.0, c))
    return 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055


def rgba(lin, a=1.0):
    r, g, b = (srgb(x) for x in lin)
    return "(r: %.3f, g: %.3f, b: %.3f, a: %.2f)" % (r, g, b, a)


#: Wear: upstream's scratches as a normal map and its speckles as roughness
#: (gen-textures.py), laid on the surface's own millimetres. (normal
#: strength, speckled, mm a picture) by family; None wears nothing. The
#: strengths are the author's, chosen on tables/samples (gen-samples.py).
WEAR = {
    "metal": (0.02, True, 60.0),
    "plastic": (0.02, True, 80.0),
    "clear": (0.03, False, 80.0),
    "rubber": (None, True, 50.0),
}


def wear(family, rough):
    """The fields that lay `family`'s wear on a surface whose clean
    roughness is `rough`: its roughness is written twice that, as the
    speckle map halves it where the surface is clean."""
    strength, speckled, mm = WEAR[family]
    fields = []
    if strength is not None:
        fields += [("normal_texture", '"wear_scratches_n"'), ("normal_strength", "%.2f" % strength)]
    if speckled:
        fields += [("roughness_texture", '"wear_speckles_rough"'), ("roughness", "%.2f" % min(1.0, rough * 2.0))]
    else:
        fields.append(("roughness", "%.2f" % rough))
    return fields + [("texture_size_mm", "(x: %.1f, y: %.1f)" % (mm, mm))]


def backlight(amount):
    """Light from behind let through, as Neopin's base bumper cap has it."""
    return [("backlight", "(r: %.2f, g: %.2f, b: %.2f)" % (amount, amount, amount)),
            ("backlight_scatter", "0.6"), ("backlight_clear", "0.3"), ("backlight_sharpness", "12.0")]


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
        out.append(entry(name, comment, [("albedo", rgba(lin)), ("metallic", "%.2f" % METALLIC), *wear("metal", rough)]))
    out.append("        // --- plastics " + "-" * 58)
    for name, (comment, lin, rough) in PLASTICS.items():
        out.append(entry(name, comment, [("albedo", rgba(lin)), ("metallic", "0.0"), *wear("plastic", rough)]))
    out.append("        // --- clear coloured plastic: posts, pegs, lane guides " + "-" * 17)
    for colour, lin in CLEAR_COLOURS.items():
        comment = "Clear %s plastic, seen through." % colour if colour != "clear" else "Clear plastic, seen through."
        out.append(entry("clear_" + colour, comment, [
            ("albedo", rgba(lin, COLOURLESS_ALPHA if colour == "clear" else CLEAR_ALPHA)), ("metallic", "0.0"),
            *wear("clear", CLEAR_ROUGHNESS), ("transparency", '"Blend"')]))
    out.append("        // --- bumpers: no shadow, see BUMPER " + "-" * 36)
    for name, (comment, lin, rough, alpha, back) in BUMPER.items():
        fields = [("albedo", rgba(lin, alpha)), ("metallic", "%.2f" % (METALLIC if name == "bumper_ring" else 0.0)),
                  ("roughness", "%.2f" % rough)]
        if back:
            fields += backlight(back)
        fields.append(("casts_shadow", "false"))
        out.append(entry(name, comment, fields))
    for colour in CAP_COLOURS:
        comment = "A clear %s bumper cap, lit from inside." % colour if colour != "clear" else             "A clear bumper cap, lit from inside."
        out.append(entry("bumper_cap_" + colour, comment, [
            ("albedo", rgba(CLEAR_COLOURS[colour], CAP_COLOURLESS_ALPHA if colour == "clear" else CAP_ALPHA)),
            ("metallic", "0.0"), ("roughness", "%.2f" % CLEAR_ROUGHNESS), ("transparency", '"Blend"'),
            *backlight(0.6), ("casts_shadow", "false")]))
    # Printed caps: the print on the cap's own unwrap (gen-textures.py).
    out.append(entry("bumper_cap_sun", "A bumper cap printed with a black sun on white, lit from inside.", [
        ("uv", '"Model"'), ("albedo", rgba((1.0, 1.0, 1.0))), ("albedo_texture", '"bumper_cap_sun_print"'),
        ("metallic", "0.0"), ("roughness", "%.2f" % CLEAR_ROUGHNESS), *backlight(0.6), ("casts_shadow", "false")]))
    out.append(entry("bumper_cap_1000", "A clear bumper cap printed 1000 points, lit from inside.", [
        ("uv", '"Model"'), ("albedo", rgba((1.0, 1.0, 1.0), CAP_ALPHA)), ("albedo_texture", '"bumper_cap_1000_print"'),
        ("metallic", "0.0"), ("roughness", "%.2f" % CLEAR_ROUGHNESS), ("transparency", '"Blend"'),
        *backlight(0.6), ("casts_shadow", "false")]))
    # Upstream's own colour darkened, thinner than a cap's cover and less lit
    # through: two layers of it, which upstream renders a dusky violet the
    # floor shows through.
    out.append(entry("bumper_cap_violet", "Data East's stippled violet cap, two layers, seen through.", [
        ("albedo", rgba((0.45, 0.22, 0.42), 0.45)), ("metallic", "0.0"), ("roughness", "%.2f" % CLEAR_ROUGHNESS),
        ("transparency", '"Blend"'), *backlight(0.3), ("casts_shadow", "false")]))
    out.append(entry("bumper_cap_glass", "A flat bumper cap's clear disc, seen through to its decal.", [
        ("albedo", rgba((0.9, 0.9, 0.9), 0.12)), ("metallic", "0.0"), ("roughness", "0.05"),
        ("transparency", '"Blend"'), ("casts_shadow", "false")]))
    out.append(entry("bumper_decal", "A bumper cap's decal: lay a picture on its slot; red with none.", [
        ("uv", '"Model"'), ("albedo", rgba((0.4172, 0.0073, 0.0079))), ("metallic", "0.0"), ("roughness", "0.2"),
        *backlight(0.6), ("casts_shadow", "false")]))
    out.append("        // --- targets: a drop target's plate, a standing target's face " + "-" * 9)
    for colour, lin in TARGET_COLOURS.items():
        out.append(entry("target_" + colour, "A target's %s plastic." % colour, [
            ("albedo", rgba(lin)), ("metallic", "0.0"), ("roughness", "%.2f" % TARGET_ROUGHNESS)]))
    out.append("        // --- kickers " + "-" * 59)
    for name, (comment, lin, rough) in KICKER.items():
        out.append(entry(name, comment, [("albedo", rgba(lin)), ("metallic", "0.0"), ("roughness", "%.2f" % rough)]))
    out.append("        // --- lamps: bulbs, flashers, inserts " + "-" * 35)
    lamp = [("casts_shadow", "false"), ("shadow_from_back", "false")]
    out.append(entry("bulb_clear", "A bulb's clear glass.", [
        ("albedo", rgba((0.95, 0.95, 0.95), seen(0.25))), *backlight(0.8), ("metallic", "0.0"), ("roughness", "0.05"),
        ("transparency", '"Blend"'), *lamp, ("diffuser", '"Glass"')]))
    out.append(entry("bulb_frost", "A bulb's frosted glass, seen at rather than through.", [
        ("albedo", rgba((0.8, 0.8, 0.8))), *backlight(0.8), ("metallic", "0.0"), ("roughness", "0.45"),
        *lamp, ("diffuser", '"Matte"')]))
    out.append(entry("bulb_sleeve_red", "A red sleeve over a bulb.", [
        ("albedo", rgba((0.8, 0.02, 0.02), seen(0.6))), *backlight(0.8), ("metallic", "0.0"), ("roughness", "0.1"),
        ("transparency", '"Blend"'), *lamp, ("diffuser", '"Glass"')]))
    for colour, lin in FLASHER_COLOURS.items():
        out.append(entry("flasher_" + colour, "A flasher's %s dome." % colour, [
            ("albedo", rgba(lin, seen(0.7))), *backlight(0.6), ("metallic", "0.0"), ("roughness", "0.15"),
            ("transparency", '"Blend"'), *lamp, ("diffuser", '"Glass"')]))
    # An insert's lens is two surfaces: a flat top the eye looks through,
    # nearly clear; and the moulding under it, turned to face the eye, whose
    # facets catch the light each its own way, which is what draws the
    # pattern. Both are glass (Neopin's `glass`): what they reflect stays
    # whole however clear they are. The facets are a tinted mirror, so unlit
    # they give the room back in the lens's colour; what is seen through them
    # is multiplied by that colour, never veiled in it; and their own lamp
    # lights them from inside on every face (`backlight_glow`), not only the
    # faces it shines through. The numbers are the author's, chosen on a bench
    # of inserts in room light, lit and unlit, a bulb beside, against renders
    # of real ones (2026-12-16).
    for colour, lin in INSERT_COLOURS.items():
        # On the model's own coordinates, which lay one picture over the top:
        # a print the author lays on the lens's slot.
        out.append(entry("insert_" + colour, "An insert's %s lens: its top, looked through." % colour, [
            ("uv", '"Model"'), ("albedo", rgba(lin, 0.08)), ("backlight", "(r: 1.00, g: 1.00, b: 1.00)"),
            # Its lamp's light through a print on it, in the print's colour:
            # a white legend lit, a black one not (the author, on a bench of
            # printed inserts, 2026-12-17).
            ("backlight_scatter", "1.5"), ("backlight_sharpness", "0.0"), ("metallic", "0.0"),
            # A print laid on it hides the moulding's light where it is whole
            # (author: prints read better so; Neopin's opaque_parts).
            ("roughness", "0.05"), ("transparency", '"Blend"'), ("opaque_parts", "true"), ("glass", "true"),
            *lamp]))
        moulding = [
            ("albedo", rgba(lin, 0.25)), ("backlight", "(r: 1.00, g: 1.00, b: 1.00)"),
            ("backlight_scatter", "0.42"), ("backlight_clear", "0.56"), ("backlight_sharpness", "12.46"),
            ("backlight_glow", "0.5"), ("metallic", "1.0"), ("roughness", "0.05"), ("transparency", '"Blend"'),
            ("glass", "true"), ("refraction", "0.01"), *lamp, ("diffuser", '"Patterned"')]
        out.append(entry("insert_%s_moulding" % colour, "The moulding under an insert's %s lens, lit through "
                         "from its lamp below." % colour, moulding))
        out.append(entry("insert_%s_stipple" % colour, "The %s moulding cast in a grid, as a stippled "
                         "lens is: our own normal map, 1 mm a cell." % colour, moulding + [
            ("normal_texture", '"insert_stipple_n"'), ("texture_size_mm", "(x: 8.0, y: 8.0)")]))
    # A milky lens, upstream's translucent white: seen at more than through,
    # its light spread soft and even rather than drawn into a pattern.
    out.append(entry("insert_milky", "An insert's milky white lens: its top, seen at more than through.", [
        ("uv", '"Model"'), ("albedo", rgba((0.9, 0.9, 0.9), seen(0.75))), ("backlight", "(r: 1.00, g: 1.00, b: 1.00)"),
        ("backlight_scatter", "0.8"), ("backlight_sharpness", "0.0"), ("metallic", "0.0"), ("roughness", "0.35"),
        ("transparency", '"Blend"'), *lamp, ("diffuser", '"Matte"')]))
    out.append(entry("insert_milky_moulding", "The moulding under an insert's milky lens: its light spread even.", [
        ("albedo", rgba((0.9, 0.9, 0.9), seen(0.85))), ("backlight", "(r: 1.00, g: 1.00, b: 1.00)"),
        ("backlight_scatter", "0.9"), ("backlight_sharpness", "0.0"), ("metallic", "0.0"), ("roughness", "0.5"),
        ("transparency", '"Blend"'), *lamp, ("diffuser", '"Matte"')]))
    # A printed lens: the top opaque, so a picture laid on its slot shows as
    # printed, its own alpha what lets the light and the moulding through, and
    # lit from below as the lens is. Worn in place of insert_<colour>.
    out.append(entry("insert_print", "An insert's lens printed: lay a picture on its slot; its alpha is the "
                     "clear part.", [
        ("uv", '"Model"'), ("albedo", rgba((1.0, 1.0, 1.0))), ("backlight", "(r: 0.70, g: 0.70, b: 0.70)"),
        ("backlight_scatter", "0.6"), ("metallic", "0.0"), ("roughness", "0.05"), ("transparency", '"Blend"'),
        # Where the print is whole it hides the moulding's light drawn after
        # it; where it is clear that light comes through (Neopin's
        # opaque_parts).
        ("opaque_parts", "true"), *lamp]))
    # Both sides: upstream models the well as a solid, and the eye sees its
    # inside through the lens.
    out.append(entry("insert_wall", "The wall of an insert's hole: black, lacquered, as upstream's.", [
        ("albedo", rgba((0.0, 0.0, 0.0))), ("metallic", "0.0"), ("roughness", "0.3"),
        ("clearcoat", "0.25"), *lamp, ("cull", '"Disabled"')]))
    # Dark, 0.15 as written (sRGB): seen through the clear glass above it, a
    # paler one lit the unlit insert from inside (the bench, 2026-12-16).
    out.append(entry("insert_diffuser", "The diffuser under an insert's lens: dark until its lamp, below "
                     "it, lights it through.", [
        ("albedo", rgba((0.0196, 0.0196, 0.0196))), *backlight(0.8), ("metallic", "0.0"), ("roughness", "1.0"),
        *lamp, ("cull", '"Disabled"'), ("diffuser", '"Matte"')]))
    out.append(entry("lane_stippled_red", "A lane guide's red plastic, cast in a grid: insert_stipple_n.", [
        ("albedo", rgba(CLEAR_COLOURS["red"], CLEAR_ALPHA)), ("metallic", "0.0"),
        ("roughness", "%.2f" % CLEAR_ROUGHNESS), ("transparency", '"Blend"'),
        ("normal_texture", '"insert_stipple_n"'), ("texture_size_mm", "(x: 8.0, y: 8.0)")]))
    out.append("        // --- bats " + "-" * 62)
    for colour, lin in BAT_COLOURS.items():
        out.append(entry("bat_" + colour, "A flipper bat's %s plastic." % colour, [
            ("albedo", rgba(lin)), ("metallic", "0.0"), ("roughness", "0.25")]))
    out.append("        // --- wood, wire, glass: upstream's shared materials " + "-" * 19)
    out.append(entry("wood_playfield", "A playfield's maple, lacquered: upstream's maple picture at its own pitch.", [
        ("albedo", rgba((1.0, 1.0, 1.0))), ("albedo_texture", '"wood_maple"'), ("metallic", "0.0"),
        ("roughness", "0.45"), ("clearcoat", "0.65"), ("clearcoat_roughness", "0.1"),
        ("texture_size_mm", "(x: %.1f, y: %.1f)" % MAPLE_MM)]))
    out.append(entry("wood_wall", "Bare maple with a plywood's grain: a wooden wall or guide.", [
        ("albedo", rgba((1.0, 1.0, 1.0))), ("albedo_texture", '"wood_maple"'), ("normal_texture", '"wood_plywood_n"'),
        ("normal_strength", WOOD_NORMAL), ("metallic", "0.0"), ("roughness", "0.25"), ("clearcoat", "0.075"),
        ("texture_size_mm", "(x: %.1f, y: %.1f)" % MAPLE_MM)]))
    out.append(entry("wood_painted_black", "Wood painted black over planks: a cabinet, a wooden guide.", [
        ("albedo", rgba(PAINTED_BLACK)), ("normal_texture", '"wood_planks_n"'), ("normal_strength", WOOD_NORMAL),
        ("roughness_texture", '"wood_planks_rough"'), ("metallic", "0.0"), ("roughness", "1.0"),
        ("clearcoat", "0.075"), ("clearcoat_roughness", "0.25"), ("texture_size_mm", "(x: 600.0, y: 600.0)")]))
    out.append(entry("wood_painted_black_smooth", "Wood painted black, smoother, its grain showing through.", [
        ("albedo", rgba(PAINTED_BLACK)), ("normal_texture", '"wood_kitchen_n"'), ("normal_strength", WOOD_NORMAL),
        ("metallic", "0.0"), ("roughness", "0.25"), ("clearcoat", "0.075"), ("clearcoat_roughness", "0.25"),
        ("texture_size_mm", "(x: 600.0, y: 600.0)")]))
    for colour, lin in WIRE_COLOURS.items():
        out.append(entry("plastic_wire_" + colour, "A wire's %s plastic insulation." % colour, [
            ("albedo", rgba(lin)), ("metallic", "0.0"), ("roughness", "0.27"), ("clearcoat", "0.05")]))
    out.append(entry("glass_pincab", "A cabinet's glass: clear, a mirror at a slant.", [
        ("albedo", rgba((0.8, 0.85, 0.9), 0.06)), ("metallic", "0.0"), ("roughness", "0.0"),
        ("transparency", '"Blend"'), ("casts_shadow", "false")]))
    out.append("        // --- rubbers " + "-" * 59)
    for name, (comment, lin, rough) in RUBBERS.items():
        out.append(entry(name, comment, [("albedo", rgba(lin)), ("metallic", "0.0"), *wear("rubber", rough)]))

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
