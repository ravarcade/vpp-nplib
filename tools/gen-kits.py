"""Write library/vpp/kits.ron: what the editor puts down from this library.

    python tools/gen-kits.py

A kit is one element as it stands before the author changes anything,
authored at the origin (Neopin's kits.ron says why). Here they are made from
tables, because most differ only in the model and the material: one per post
shape, a few colours of the commonest, and the rubber posts. A model's
measurements are tools/parts.toml's `params`, which is also what the element
is given, so a kit draws its model unscaled.
"""

import json
import os
import tomllib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "library", "vpp", "kits.ron")

with open(os.path.join(ROOT, "tools", "parts.toml"), "rb") as f:
    PARTS = {p["name"]: p for p in tomllib.load(f)["part"]}
#: Each insert's lens outline, Neopin's frame, mm: written by tools/convert.py.
with open(os.path.join(ROOT, "tools", "outlines.json"), encoding="utf-8") as f:
    OUTLINES = json.load(f)

#: Plastic posts: a clear body with its steel screw. (part, comment)
PLASTIC_POSTS = [
    ("post_star_1in", 'A star post, 1" tall.'),
    ("post_star_1_1_16", 'A star post, 1 1/16" tall: the commonest.'),
    ("post_star_1_3_16", 'A star post, 1 3/16" tall.'),
    ("post_star_double_1_1_16", 'A double star post, 1 1/16" tall.'),
    ("post_star_double_1_1_2", 'A double star post, 1 1/2" tall.'),
    ("post_faceted_1in", 'A faceted post, 1" tall.'),
    ("post_faceted_1_3_16", 'A faceted post, 1 3/16" tall.'),
    ("post_fin_1in", 'A post with concentric fins, 1" tall.'),
    ("post_fin_1_1_8", 'A post with concentric fins, 1 1/8" tall.'),
    ("post_mini_plastic", "A mini plastic post."),
    ("peg_1_1_16", 'A T14 peg, 1 1/16" tall.'),
    ("peg_1_1_4", 'A T14 peg, 1 1/4" tall.'),
]
#: The colours the commonest star post also comes in.
STAR_COLOURS = ["red", "amber", "yellow", "green", "blue"]

#: Metal posts: (part, comment, sleeve material or None)
METAL_POSTS = [
    ("post_hex_1_1_4", 'A hex metal post, 1 1/4".', None),
    ("post_round_1_1_4", 'A round metal post, 1 1/4".', None),
    ("post_hex_1_3_16", 'A hex metal post, 1 3/16".', None),
    ("post_hex_1_1_4_sleeved", 'A hex metal post, 1 1/4", in a black sleeve.', "plastic_black"),
    ("post_round_1_1_4_sleeved", 'A round metal post, 1 1/4", in a yellow sleeve.', "plastic_yellow"),
    ("post_hex_1_3_16_sleeved", 'A hex metal post, 1 3/16", in a black sleeve.', "plastic_black"),
    ("post_mini_1in", 'A mini metal post, 1", cut away where its rubber sits.', None),
    ("post_mini_1in_full", 'A mini metal post, 1", not cut away.', None),
    ("post_mini_10", "A mini metal post, #10 thread.", None),
    ("post_thick", "A thick metal post.", None),
    ("post_bell_fat_1_2", 'A fat bell post, 1/2".', None),
    ("post_bell_thin_1_2", 'A thin bell post, 1/2".', None),
    ("post_bell_thin_1_1_8", 'A thin bell post, 1 1/8".', None),
    ("post_double_hex", 'A double-bumper post on a hex base, 1 3/16".', None),
    ("post_double_round", 'A double-bumper post on a round base, 1 3/16".', None),
    ("post_fastener_long", 'A fastener post, 1 1/4", long thread.', None),
    ("post_fastener_short", 'A fastener post, 1 1/4", short thread.', None),
    ("post_wood_screw_1in", 'A metal post on a wood screw, 1".', None),
]

#: Rubber posts: a metal post and the ring Neopin lays round it, sized as
#: upstream's rings are: the width runs from the post where a ball meets it
#: out to the ring's outside. (kit, part, comment, width, height)
RUBBER_POSTS = [
    ("rubber_post", "post_hex_1_3_16",
     'A hex post, 1 3/16", in a white ring 5/16" inside, 18 mm across.', 6.15, 5.5),
    ("rubber_post_round", "post_round_1_1_4",
     'A round post, 1 1/4", in the same ring.', 5.9, 5.5),
    ("rubber_post_mini", "post_mini_1in",
     'A mini post, 1", in a small white ring 7/16" across.', 3.35, 4.7),
]


#: Slingshots: a rubber round three 1 1/4" posts, kicked by an arm behind its
#: long run and reporting by a leaf switch near each end. (kit, comment, side,
#: arm slots as (slot, part, role, material, bind))
SLINGSHOTS = [
    ("slingshot_left", "A left slingshot: a white rubber on three posts, a plastic-tipped arm, two leaf switches.",
     1, [("kicker", "sling_arm_plastic", "kicker", "steel_dirty", None),
         ("kicker_tip", "sling_arm_plastic", "kicker_tip", "plastic_white", "Ride")]),
    ("slingshot_right", "A right slingshot: a white rubber on three posts, a plastic-tipped arm, two leaf switches.",
     -1, [("kicker", "sling_arm_plastic", "kicker", "steel_dirty", None),
          ("kicker_tip", "sling_arm_plastic", "kicker_tip", "plastic_white", "Ride")]),
    ("slingshot_bally_em_left", "A left slingshot kicked by a Bally EM arm.", 1,
     [("kicker", "sling_arm_bally_em", None, "steel_dirty", None)]),
    ("slingshot_bally_em_right", "A right slingshot kicked by a Bally EM arm.", -1,
     [("kicker", "sling_arm_bally_em", None, "steel_dirty", None)]),
    ("slingshot_gottlieb_em_left", "A left slingshot kicked by a Gottlieb EM arm.", 1,
     [("kicker", "sling_arm_gottlieb_em", None, "steel_dirty", None)]),
    ("slingshot_gottlieb_em_right", "A right slingshot kicked by a Gottlieb EM arm.", -1,
     [("kicker", "sling_arm_gottlieb_em", None, "steel_dirty", None)]),
]

#: The left slingshot's three posts, and its band as Neopin's reshape lays it
#: round them (np_build::reshaped, the editor's reshape): (x, y, smooth, role,
#: thrown). The right one is its mirror. With reshape on, the editor lays it
#: again whenever a post moves.
SLING_POSTS = [("post_top", (0.0, -55.0)), ("post_outer", (0.0, 30.0)), ("post_inner", (38.0, 57.0))]
SLING_PEGS = ["post_top", "post_inner", "post_outer"]
SLING_BAND = [
    (-5.7, -55.0, False, None, None),
    (-5.612, -55.998, True, None, None),
    (-4.346, -58.688, True, None, None),
    (-0.928, -60.624, True, None, None),
    (2.931, -59.889, True, None, None),
    (4.994, -57.748, True, None, None),
    (5.398, -56.831, False, None, None),
    (13.758, -32.191, False, 'Detect', (17.747, -34.367)),
    (21.827, -8.407, False, None, (30.052, -11.198)),
    (24.398, -0.831, True, 'Kick', (33.868, -4.044)),
    (26.968, 6.744, False, None, (35.193, 3.954)),
    (35.038, 30.529, False, 'Detect', (39.528, 29.828)),
    (43.398, 55.169, False, None, None),
    (43.618, 56.036, True, None, None),
    (43.442, 58.694, True, None, None),
    (41.404, 61.572, True, None, None),
    (38.064, 62.7, True, None, None),
    (35.467, 62.106, True, None, None),
    (34.699, 61.647, False, None, None),
    (-3.301, 34.647, False, None, None),
    (-4.305, 33.736, True, None, None),
    (-5.539, 31.345, True, None, None),
    (-5.7, 30.0, False, None, None),
]

#: The holes the arm and the switches rise through, in their frames at the
#: node: +y toward the band. Round the arm's sweep, round the switch's blades.
SLING_ARM_HOLE = [(-7.0, -12.0), (7.0, -12.0), (7.0, 4.0), (-7.0, 4.0)]
SLING_SWITCH_HOLE = [(-5.0, -7.0), (5.0, -7.0), (5.0, 2.0), (-5.0, 2.0)]
CUT_EDGE = "edge: [(at: (x: 0.0, y: 0.0)), (at: (x: 1.0, y: 0.0)), (at: (x: 1.0, y: -10.0))]"


#: Lenses of a look of their own, whatever colour lights them: (top, moulding).
LENS_LOOK = {"insert_circle_translucent_1": ("insert_milky", "insert_milky_moulding")}

#: Rollovers: (kit, comment, insert part, colour, the trigger's radius and
#: height mm, the star riding it or None).
ROLLOVERS = [
    ("rollover_1in", 'A 1" rollover button, amber, half a millimetre proud of the playfield.',
     "insert_rollover_1", "amber", 8.5, 1.0, None),
    ("rollover_star", "A star rollover: a white star on a green lens, pushed down as the ball rolls over.",
     "insert_star_rollover", "green", 11.0, 4.2, "star_rollover_switch"),
]

#: Bumpers: the body each era's caps sit on, and the kits. A kit's slots are
#: (slot, part, role, material); the element takes the body's measurements and
#: the skirt's and ring's radii. (kit, comment, body part, slots)
RING_DROP_MM = 18.0
#: The drive profile in physics.ron every bumper kicks by.
BUMPER_PROFILE = "pop"
MODERN = [("skirt", "bumper_skirt", None, "bumper_red"), ("ring", "bumper_ring", None, "bumper_ring")]
WHITE_SKIRT = [("skirt", "bumper_skirt", None, "bumper_white"), ("ring", "bumper_ring", None, "bumper_ring")]


def lamp_inside(part, filament):
    """The lamp a clear cap shows: its holder, mount and socket, its glass lit
    with the bumper's lamp, and the filament where it has one."""
    slots = [("holder", part, "holder", "bumper_body"), ("lamp_mount", part, "mount", "steel_dirty"),
             ("lamp_socket", part, "socket", "plastic_black"), ("glass", part, "glass", "bulb_clear")]
    return slots + ([("filament", part, "filament", "steel")] if filament else [])
BUMPERS = [
    ("bumper_red", 'A bumper under a clear red 3" cap, on a red skirt.', "bumper_body",
     MODERN + [("cap", "bumper_cap_3in", None, "bumper_cap_red")]),
    *[("bumper_" + c, 'A bumper under a clear %s 3" cap.' % c, "bumper_body",
       WHITE_SKIRT + [("cap", "bumper_cap_3in", None, "bumper_cap_" + c)])
      for c in ("amber", "yellow", "green", "blue", "clear")],
    ("bumper_clear_bulb", 'A bumper under a clear 3" cap, the bulb inside seen through it.', "bumper_body",
     WHITE_SKIRT + [("cap", "bumper_cap_3in", None, "bumper_cap_clear")] + lamp_inside("bumper_lamp_bulb", True)),
    ("bumper_clear_led", 'A bumper under a clear 3" cap, a low LED inside seen through it.', "bumper_body",
     WHITE_SKIRT + [("cap", "bumper_cap_3in", None, "bumper_cap_clear")] + lamp_inside("bumper_lamp_led", False)),
    ("bumper_clear_led_upper", 'A bumper under a clear 3" cap, a high LED inside seen through it.',
     "bumper_body", WHITE_SKIRT + [("cap", "bumper_cap_3in", None, "bumper_cap_clear")]
     + lamp_inside("bumper_lamp_led_upper", True)),
    ("bumper_sharp", 'A bumper under a sharp-edged clear 3" cap.', "bumper_body",
     WHITE_SKIRT + [("cap", "bumper_cap_sharp_3in", None, "bumper_cap_clear")]),
    ("bumper_circled", "A bumper under a red cap ringed with circles.", "bumper_body",
     MODERN + [("cap", "bumper_cap_circled", None, "bumper_cap_red")]),
    ("bumper_daisy", "An older bumper under a red daisy cap with a white dome.", "bumper_body_classic",
     MODERN + [("cap", "bumper_cap_daisy", "cap", "bumper_red"),
               ("dome", "bumper_cap_daisy", "dome", "bumper_white")]),
    ("bumper_daisy_inclined", "An older bumper under a red daisy cap, its petals sloped.", "bumper_body_classic",
     MODERN + [("cap", "bumper_cap_daisy_inclined", "cap", "bumper_red"),
               ("dome", "bumper_cap_daisy_inclined", "dome", "bumper_white")]),
    ("bumper_deco", "An older bumper under a black-rimmed white cap.", "bumper_body_classic",
     WHITE_SKIRT + [("cap", "bumper_cap_deco", "cap", "bumper_black"),
                    ("dome", "bumper_cap_deco", "dome", "bumper_white")]),
    ("bumper_deco_inclined", "An older bumper under a black-rimmed white cap, sloped.", "bumper_body_classic",
     WHITE_SKIRT + [("cap", "bumper_cap_deco_inclined", "cap", "bumper_black"),
                    ("dome", "bumper_cap_deco_inclined", "dome", "bumper_white")]),
    ("bumper_white", "An older bumper under a white cap.", "bumper_body_classic",
     WHITE_SKIRT + [("cap", "bumper_cap_white", None, "bumper_white")]),
    # No skirt and no ring: the wide flange of the body is what a ball meets.
    ("bumper_gottlieb", "A Gottlieb-style bumper: a wide body under a stippled clear cap.",
     "bumper_body_gottlieb",
     [("base", "bumper_base_gottlieb", None, "bumper_body"), ("cap", "bumper_cap_gottlieb", None, "bumper_cap_clear")]),
    ("bumper_sun", "An older bumper under a sun cap: black rays on white.", "bumper_body_classic",
     MODERN + [("cap", "bumper_cap_sun", None, "bumper_cap_sun")]),
    ("bumper_1000", "A bumper under a clear cap printed 1000 points.", "bumper_body",
     MODERN + [("cap", "bumper_cap_1000", None, "bumper_cap_1000")]),
    ("bumper_1000_small", "A bumper under a small clear cap printed 1000 points.", "bumper_body",
     MODERN + [("cap", "bumper_cap_1000_small", None, "bumper_cap_1000")]),
    ("bumper_de_stippled", "A bumper under a two-layer stippled violet cap.", "bumper_body",
     MODERN + [("cap", "bumper_cap_de_stippled", None, "bumper_cap_violet")]),
    ("bumper_flat_decal", "An older bumper under a flat clear cap: lay a picture on its decal.",
     "bumper_body_classic", MODERN + [("cap", "bumper_cap_flat", "cap", "bumper_cap_glass"),
                                      ("decal", "bumper_cap_flat", "decal", "bumper_decal")]),
    ("bumper_flat_decal_hole", "An older bumper under a flat clear cap with a hole: lay a picture on its decal.",
     "bumper_body_classic", MODERN + [("cap", "bumper_cap_flat_hole", "cap", "bumper_cap_glass"),
                                      ("decal", "bumper_cap_flat_hole", "decal", "bumper_decal")]),
    ("bumper_gottlieb_screw", "A Gottlieb-style bumper, its body screwed down with a copper screw.",
     "bumper_body_gottlieb_screw",
     [("screw", "bumper_body_gottlieb_screw", "screw", "copper"), ("base", "bumper_base_gottlieb", None, "bumper_body"),
      ("cap", "bumper_cap_gottlieb", None, "bumper_cap_clear")]),
]
#: What moves and glows, as Neopin's base bumper binds it.
BUMPER_BIND = {"skirt": "Tilt", "ring": "Stroke", "cap": "Emission", "dome": "Emission", "glass": "Emission"}


#: Neopin's own heights, mm: where a gate's plate foot and a spinner's hang
#: over the playfield with no axis_offset_mm (np-core's gate.rs, spinner.rs).
GATE_CLEARANCE_MM = 2.0
SPINNER_CLEARANCE_MM = 11.0
#: The posts a bracket's feet stand on: (post part, its height mm, its kit's
#: slots). Upstream sets each bracket at the top of one of these.
HEX_POST = ("post_hex_1_1_4", 31.8, {"body": ("post_hex_1_1_4", "steel")})
STAR_POST = ("post_star_1_1_16", 27.0, {"body": ("post_star_1_1_16_body", "clear_clear"),
                                        "screw": ("post_star_1_1_16_screw", "steel")})
#: Gates: (kit, comment, plate part, bracket part, axis height above the
#: playfield mm, posts or None, the feet's x mm). The axis is upstream's: on a
#: bracket standing on the playfield, or on its posts' tops plus the 7.3 or
#: 8.7 mm the bracket holds it above its feet.
GATES = [
    ("gate_a8096", "A one-way gate: a flap hung from one side bracket.", "gate_flap_a8096",
     "gate_bracket_a8096", 40.6, None, ()),
    ("gate_flap", 'A one-way gate: a wide flap under a bridge on two 1 1/16" star posts.', "gate_flap",
     "gate_bracket_3", 27.0 + 8.7, STAR_POST, (-28.8, 28.8)),
    ("gate_wire_u", 'A wire gate, U-shaped, under a low bridge on two 1 1/4" posts.', "gate_wire_u",
     "gate_bracket_2", 31.8 + 7.3, HEX_POST, (-25.0, 25.0)),
    ("gate_wire_u2", 'A wire gate, U-shaped, under a tall bridge on two 1 1/4" posts.', "gate_wire_u2",
     "gate_bracket_1", 31.8 + 7.3, HEX_POST, (-31.0, 31.0)),
    ("gate_wire_w", 'A wire gate, W-shaped, under a tall bridge on two 1 1/4" posts.', "gate_wire_w",
     "gate_bracket_1", 31.8 + 7.3, HEX_POST, (-31.0, 31.0)),
]
#: Spinners: (kit, comment, plate part, stand part, axis height mm). Stern's
#: stand is lowered the 4.2 mm upstream holds it over the playfield.
SPINNERS = [
    ("spinner_stern", "A spinner on a stand with its switch beside it.", "spinner_stern",
     "spinner_stern_stand", 42.3 - 4.2),
    ("spinner_capcom", "A spinner in a wide frame, its switch on the post.", "spinner_capcom",
     "spinner_capcom_stand", 39.3),
]


#: Drop targets: (kit, comment, part, colour).
DROP_TARGETS = [
    ("drop_target", "A drop target, white.", "drop_target", "white"),
    *[("drop_target_" + c, "A drop target, %s." % c, "drop_target", c) for c in ("yellow", "red", "blue", "green")],
    ("drop_target_beveled", "A drop target with a bevelled face, white.", "drop_target_beveled", "white"),
    ("drop_target_thick", "A thick drop target, white.", "drop_target_thick", "white"),
    ("drop_target_capcom", 'A 1" drop target, wide and tall, white.', "drop_target_capcom", "white"),
]
#: Standing targets, Neopin's leaf targets: (kit, comment, part, colour).
STANDING_TARGETS = [
    ("target_rect_fat", "A standing target with a fat rectangular face, red.", "target_rect_fat", "red"),
    ("target_rect_thin", "A standing target with a thin rectangular face, red.", "target_rect_thin", "red"),
    ("target_round", 'A standing target with a round 1" face, red.', "target_round", "red"),
    *[("target_round_" + c, 'A standing target with a round 1" face, %s.' % c, "target_round", c)
      for c in ("yellow", "white", "blue", "green", "orange")],
    ("target_round_80s", "A standing target with a round face on a tall spring, red.", "target_round_80s", "red"),
    ("target_thin", "A narrow standing target, red.", "target_thin", "red"),
    ("target_500_5835", "A standing target on its own bracket, red.", "target_500_5835", "red"),
]
#: Wire guides: a wire bent over two feet set in the playfield, which Neopin
#: draws itself; upstream's, its axis half an inch up, its feet as deep.
#: (kit, comment, feet apart mm, wire across mm)
WIRE_GUIDES = [
    ("wire_guide_1in", 'A wire guide, its feet 1" apart, of 1/8" wire.', 25.4, 3.175),
    ("wire_guide_1_3_8in", 'A wire guide, its feet 1 3/8" apart, of 1/8" wire.', 34.925, 3.175),
    ("wire_guide_1_1_2in", 'A wire guide, its feet 1 1/2" apart, of 1/8" wire.', 38.1, 3.175),
    ("wire_guide_2in", 'A wire guide, its feet 2" apart, of 1/8" wire.', 50.8, 3.175),
    ("wire_guide_2_1_2in", 'A wire guide, its feet 2 1/2" apart, of 1/8" wire.', 63.5, 3.175),
    ("wire_guide_3_1_4in", 'A wire guide, its feet 3 1/4" apart, of 1/8" wire.', 82.55, 3.175),
    ("wire_guide_1in_thin", 'A wire guide, its feet 1" apart, of 1/16" wire.', 25.4, 1.5875),
    ("wire_guide_2in_thin", 'A wire guide, its feet 2" apart, of 1/16" wire.', 50.8, 1.5875),
]
WIRE_GUIDE_AXIS_MM = 12.7

#: Static targets: the ball meets the leaf itself, which tilts back about
#: where the stack below clamps it. (kit, comment, part)
STATIC_TARGETS = [
    ("target_static_williams", "A Williams static target: a bare steel leaf standing 29 mm out of the playfield.",
     "target_static_williams"),
    ("target_static_bally", "A Bally static target: a bare steel leaf standing 17 mm out of the playfield.",
     "target_static_bally"),
]
STATIC_PIVOT_DEPTH_MM = 24.8
#: Kickers: (kit, comment, hole radius mm or a shaft's (across, along) mm,
#: turned deg, slots: slot -> (part,
#: role or None, material[, the slot turned back, deg])). A kicker's hole is
#: round, wider than its cup as a playfield's routed hole is; a scoop's is
#: the cup under its hood, or the rectangle of the shaft it drops into.
KICKERS = [
    # Kicking toward the player: its stopper stays up the table, where a ball
    # that overshoots the hole meets it and drops in, not in the kick's way.
    ("kicker_williams", "A kicker: a red cup, its blue stopper behind and its switch.", 20.5, 180.0, {
        "cup": ("kicker_williams", None, "kicker_red"),
        "stopper": ("kicker_williams_stop", "stopper", "rubber_blue", 180.0),
        "bracket": ("kicker_williams_stop", "bracket", "zinc", 180.0),
        "switch": ("kicker_williams_switch", None, "steel")}),
    ("kicker_de", "A kicker with an amber cup.", 23.0, 0.0, {"cup": ("kicker_de", None, "kicker_amber")}),
    ("kicker_sys7", "A kicker: a red cup and its blade.", 20.5, 0.0, {
        "cup": ("kicker_sys7", "cup", "kicker_red"), "blade": ("kicker_sys7", "blade", "steel")}),
    ("kicker_black", "A kicker: a deep black cup and its blade.", 20.5, 0.0, {
        "cup": ("kicker_plastic_1", "cup", "plastic_black"), "blade": ("kicker_plastic_1", "blade", "steel")}),
    ("kicker_black_crown", "A kicker: a shallow black cup with prongs.", 20.5, 0.0, {
        "cup": ("kicker_plastic_2", None, "plastic_black")}),
    ("scoop_capcom", "A scoop: a hood over a cup, kicking toward the player.", 16.0, 180.0, {
        "hood": ("scoop_capcom", "hood", "aluminium_polished"),
        "cup": ("scoop_capcom", "cup", "plastic_white_translucent")}),
    ("scoop_vuk", "A scoop over an oblong shaft, kicking toward the player.", (42.0, 54.0), 180.0, {
        "hood": ("scoop_vuk", None, "steel")}),
    ("scoop_square", "A scoop over a square shaft, kicking toward the player.", (40.8, 42.6), 180.0, {
        "hood": ("scoop_square", None, "steel")}),
]
#: How far a scoop shaft's corners are rounded, mm: for the look alone, and
#: more than the rim's 1 mm step in, which would close an arc to a point.
SHAFT_CORNER_MM = 2.0
#: The rim of a kicker's hole, as Neopin's base kicker cuts it.
KICKER_EDGE = "[(at: (x: 0.0, y: 0.0)), (at: (x: 1.0, y: 0.0)), (at: (x: 1.0, y: -10.0))]"

#: Bulbs: (kit, comment, part, glass material, light's height mm: the middle
#: of its glass's round top, over where it meets its socket).
BULBS = [
    ("bulb_44", "A #44 bulb, clear, standing out of its socket.", "bulb_44", "bulb_clear", 6.3),
    ("bulb_44_sleeved", "A #44 bulb in a red sleeve.", "bulb_44_sleeved", "bulb_clear", 6.3),
    ("bulb_555", "A #555 wedge bulb, clear.", "bulb_555", "bulb_clear", 6.3),
    ("bulb_89", "A #89 bulb, clear, large.", "bulb_89", "bulb_clear", 7.8),
    ("bulb_906", "A #906 wedge bulb, clear, tall.", "bulb_906", "bulb_clear", 12.9),
    ("bulb_flat_head", "A flat-headed bulb, frosted.", "bulb_flat_head", "bulb_frost", 6.7),
    ("bulb_555_sleeved", "A #555 wedge bulb in a red sleeve.", "bulb_555_sleeved", "bulb_clear", 6.3),
    ("bulb_86", "A #86 bulb, clear, small.", "bulb_86", "bulb_clear", 5.8),
    ("light_socket", "A lamp socket on its black base, its bulb left to the table.", "light_socket",
     "bulb_clear", 17.0),
    ("spotlight", "A spotlight: a reflector and its bulb on a black base.", "spotlight", "bulb_clear", 17.8),
]
#: Flashers: (kit, comment, slots {slot: (part, role, material or None for
#: the dome's colour)}, light's height mm).
FLASHERS = [
    ("flasher", "A flasher dome on its tabs", {"flasher": ("flasher", None, None)}, 10.0),
    ("flasher_dome", "A low flasher dome on its tabs", {"flasher": ("flasher_dome", None, None)}, 6.0),
    ("flasher_octo", "An octagonal flasher dome on its tabs", {"flasher": ("flasher_octo", None, None)}, 10.0),
    ("flasher_globe", "A flasher globe, its foot set into the playfield",
     {"flasher": ("flasher_globe", None, None), "foot": ("flasher_globe_foot", None, None)}, 15.0),
    ("flasher_lockable", "A flasher dome locked onto its base",
     {"flasher": ("flasher_lockable", None, None), "flange": ("flasher_lockable_base", "flange", None),
      "socket": ("flasher_lockable_base", "socket", "plastic_black")}, 7.0),
]
FLASHER_KIT_COLOURS = ["red", "amber", "yellow", "green", "blue", "purple", "white"]
#: Inserts: every one in clear white, and the 1" circle in every colour.
INSERT_KIT_COLOURS = ["red", "amber", "yellow", "green", "blue"]

#: Lane guides: (kit, comment, part, material, mounting holes apart mm, post
#: part under them or None). The holes are on the guide's axis, along its
#: length; a guide 11 mm up sits on 1 1/4" posts, one 25 mm up on 1" ones.
LANE_GUIDES = [
    ("lane_guide_2_1_8", 'A lane guide 2 1/8" long, clear red, on two posts 1 1/2" apart.', "lane_guide_2_1_8",
     "clear_red", 38.1, "post_round_1_1_4"),
    ("lane_guide_2_3_4", 'A lane guide 2 3/4" long, clear yellow, on two posts 2 1/8" apart.', "lane_guide_2_3_4",
     "clear_yellow", 53.975, "post_round_1_1_4"),
    ("lane_guide_3_1_8", 'A lane guide 3 1/8" long, clear blue, on two posts 2 1/2" apart.', "lane_guide_3_1_8",
     "clear_blue", 63.5, "post_round_1_1_4"),
    ("lane_guide_2_1_8_single", 'A single-sided lane guide 2 1/8" long, white.', "lane_guide_2_1_8_single",
     "plastic_white", 38.1, "post_round_1_1_4"),
    ("lane_guide_2_1_8_em", 'An EM lane guide 2 1/8" long, clear green.', "lane_guide_2_1_8_em",
     "clear_green", 38.1, "post_round_1_1_4"),
    ("lane_guide_stippled", 'A stippled lane guide 1 3/4" long, red, on posts 1 1/4" apart.', "lane_guide_stippled",
     "lane_stippled_red", 31.75, "post_round_1_1_4"),
    ("lane_guide_pyramid", "A pyramid lane guide, clear yellow, on 1\" posts.", "lane_guide_pyramid",
     "clear_yellow", 38.1, "post_thick"),
    ("lane_guide_tent_long", "A long tent lane guide, white, on 1\" posts.", "lane_guide_tent_long",
     "plastic_white", 65.0, "post_thick"),
    ("lane_guide_tent_medium", "A medium tent lane guide, clear red, on 1\" posts.", "lane_guide_tent_medium",
     "clear_red", 52.0, "post_thick"),
    ("lane_guide_hood", "A lane guide hooding a lamp, clear amber.", "lane_guide_hood", "clear_amber", 38.1,
     "post_thick"),
    ("inlane_guide_stern", "An inlane guide, clear yellow, standing on the playfield.", "inlane_guide_stern",
     "clear_yellow", 0.0, None),
    ("inlane_guide_williams", "An inlane guide, clear blue, standing on the playfield.", "inlane_guide_williams",
     "clear_blue", 0.0, None),
    ("inlane_guide_stern_mirrored", "The Stern inlane guide for the other side, clear yellow.",
     "inlane_guide_stern_mirrored", "clear_yellow", 0.0, None),
    ("inlane_guide_williams_mirrored", "The Williams inlane guide for the other side, clear blue.",
     "inlane_guide_williams_mirrored", "clear_blue", 0.0, None),
    ("lane_guide_2_1_8_single_em", 'A single-sided EM lane guide 2 1/8" long, blue.', "lane_guide_2_1_8_single_em",
     "clear_blue", 38.1, "post_round_1_1_4"),
    ("lane_guide_2_3_4_em", 'An EM lane guide 2 3/4" long, yellow.', "lane_guide_2_3_4_em",
     "clear_yellow", 53.975, "post_round_1_1_4"),
    ("lane_guide_2_3_4_single", 'A single-sided lane guide 2 3/4" long, clear yellow.', "lane_guide_2_3_4_single",
     "clear_yellow", 53.975, "post_round_1_1_4"),
    ("lane_guide_2_3_4_single_em", 'A single-sided EM lane guide 2 3/4" long, red.', "lane_guide_2_3_4_single_em",
     "clear_red", 53.975, "post_round_1_1_4"),
    ("lane_guide_3_1_8_em", 'An EM lane guide 3 1/8" long, red.', "lane_guide_3_1_8_em",
     "clear_red", 63.5, "post_round_1_1_4"),
    ("lane_guide_3_1_8_single", 'A single-sided lane guide 3 1/8" long, clear green.', "lane_guide_3_1_8_single",
     "clear_green", 63.5, "post_round_1_1_4"),
    ("lane_guide_3_1_8_single_em", 'A single-sided EM lane guide 3 1/8" long, white.', "lane_guide_3_1_8_single_em",
     "plastic_white", 63.5, "post_round_1_1_4"),
]
#: Guides and fittings of several models: (kit, comment, slots: slot -> (part,
#: role or None, material), collidable, posts: (part, [(x, y) mm]) or None).
#: The metal inlane guides lie 11 mm up on 1 1/4" posts through their holes,
#: found in the models.
FITTINGS = [
    ("inlane_guide_wire_de", "The wire over a DE/Sega/Stern inlane guide: its eye over a post, its foot on the guide.", {
        "model": ("inlane_guide_wire_de", None, "steel")}, False, None),
    ("inlane_guide_stern_upper", "The DE/Sega/Stern inlane guide, clear yellow, with its clear upper.", {
        "model": ("inlane_guide_stern", None, "clear_yellow"),
        "upper": ("inlane_guide_stern_upper", None, "clear_clear")}, True, None),
    ("inlane_guide_stern_upper_mirrored", "The capped DE/Sega/Stern inlane guide for the other side.", {
        "model": ("inlane_guide_stern_mirrored", None, "clear_yellow"),
        "upper": ("inlane_guide_stern_upper_mirrored", None, "clear_clear")}, True, None),
    ("inlane_guide_metal_1", "A steel inlane guide on one post.", {
        "model": ("inlane_guide_metal_1", None, "steel_dirty")}, True,
     ("post_round_1_1_4", [(57.72, 21.95)])),
    ("inlane_guide_metal_2", "A steel inlane guide on two posts.", {
        "model": ("inlane_guide_metal_2", None, "steel_dirty")}, True,
     ("post_round_1_1_4", [(61.17, 23.08), (28.36, 1.69)])),
    ("inlane_guide_metal_1_mirrored", "The steel inlane guide on one post, for the other side.", {
        "model": ("inlane_guide_metal_1_mirrored", None, "steel_dirty")}, True,
     ("post_round_1_1_4", [(-57.72, 21.95)])),
    ("inlane_guide_metal_2_mirrored", "The steel inlane guide on two posts, for the other side.", {
        "model": ("inlane_guide_metal_2_mirrored", None, "steel_dirty")}, True,
     ("post_round_1_1_4", [(-61.17, 23.08), (-28.36, 1.69)])),
    ("flat_rail", "An aluminium flat rail on its brackets.", {
        "rail": ("flat_rail", "rail", "aluminium"), "trim": ("flat_rail", "trim", "aluminium_polished"),
        "bracket": ("flat_rail", "bracket", "aluminium_dirty")}, True, None),
    ("ramp_start_1", "A ramp's metal start flap, riveted.", {
        "flap": ("ramp_start_1", "flap", "steel_dirty"), "rivets": ("ramp_start_1", "rivets", "zinc_dirty")},
     False, None),
    ("ramp_start_2", "A ramp's metal start flap, its rivets aluminium.", {
        "flap": ("ramp_start_2", "flap", "steel_dirty"), "rivets": ("ramp_start_2", "rivets", "aluminium_dirty")},
     False, None),
    ("ramp_stop_rubber", "A blue rubber stop at a ramp's end.", {
        "model": ("ramp_stop_rubber", None, "rubber_blue")}, True, None),
    ("ball_guide_bracket", "A steel bracket holding a ball guide wire, with its clip.", {
        "model": ("ball_guide_bracket", None, "steel_dirty"),
        "fixture": ("ball_guide_fixture", None, "steel_dirty")}, True, None),
    ("wpc_trough", "A WPC ball trough, under the playfield.", {
        "model": ("wpc_trough", "model", "steel"), "rubber": ("wpc_trough", "rubber", "rubber_blue")},
     True, None),
    ("ball_silver", "A pinball, still: for a toy or a display.", {"model": ("ball_silver", None, "silver")},
     False, None),
    ("leveler", "A bubble level, as on an apron.", {
        "body": ("leveler", "body", "plastic_black"), "liquid": ("leveler", "liquid", "clear_green"),
        "bubble": ("leveler", "bubble", "clear_clear")}, False, None),
    ("magnet_core", "A magnet's core, under the playfield.", {"model": ("magnet_core", None, "steel_dirty")},
     False, None),
    ("em_wheel", "An EM game's rubber wheel on its hub, its rubber met.", {
        "rubber": ("em_wheel", "rubber", "rubber_magenta"), "hub": ("em_wheel", "hub", "steel_dirty"),
        "nut": ("em_wheel", "nut", "zinc_dirty")}, True, None),
    ("solenoid", "A coil on its frame, its wrap plain.", {
        "frame": ("solenoid", "frame", "steel"), "wrap": ("solenoid", "wrap", "plastic_white"),
        "bobbin": ("solenoid", "bobbin", "plastic_white_translucent")}, False, None),
    ("wire_collar", "A white collar on a wire.", {"model": ("wire_collar", None, "plastic_white")}, False, None),
    ("wires", "A run of wires through the playfield, white and green.", {
        "white": ("wires", "white", "plastic_wire_white"), "green": ("wires", "green", "plastic_wire_green")},
     False, None),
]
#: Hardware, the ball passing through: (kit, comment, part).
HARDWARE = [
    ("screw_8", "A #8 pan-head screw.", "screw_8"), ("screw_8_flat", "A #8 flat-head screw.", "screw_8_flat"),
    ("screw_8_washer", "A #8 screw with its washer.", "screw_8_washer"),
    ("screw_8_stop_washer", "A #8 screw with a stop washer.", "screw_8_stop_washer"),
    ("nut_8", "A #8 nut.", "nut_8"), ("nut_8_washer", "A #8 nut with its washer.", "nut_8_washer"),
    ("keps_nut_8", "A #8 keps nut.", "keps_nut_8"), ("stop_nut_8", "A #8 stop nut.", "stop_nut_8"),
    ("stop_nut_8_washer", "A #8 stop nut with its washer.", "stop_nut_8_washer"),
    ("bolt_8", "A #8 hex bolt head.", "bolt_8"), ("bolt_8_flanged", "A #8 flanged hex bolt head.", "bolt_8_flanged"),
    ("post_cap_hex", "A plastic cap on a hex post's top.", "post_cap_hex"),
    ("post_cap_round", "A plastic cap on a round post's top.", "post_cap_round"),
    ("rivet_1", "A rivet.", "rivet_1"), ("rivet_2", "A rivet, domed.", "rivet_2"),
    ("retaining_ring", "A retaining ring.", "retaining_ring"),
    ("flasher_rivet", "The rivet that locks a flasher dome.", "flasher_rivet"),
    ("screw_6", "A #6 pan-head screw.", "screw_6"),
    ("screw_6_flat", "A #6 flat-head screw.", "screw_6_flat"),
    ("screw_6_washer", "A #6 screw with its washer.", "screw_6_washer"),
    ("screw_6_stop_washer", "A #6 screw with a stop washer.", "screw_6_stop_washer"),
    ("nut_6", "A #6 nut.", "nut_6"),
    ("nut_6_washer", "A #6 nut with its washer.", "nut_6_washer"),
    ("keps_nut_6", "A #6 keps nut.", "keps_nut_6"),
    ("stop_nut_6", "A #6 stop nut.", "stop_nut_6"),
    ("stop_nut_6_washer", "A #6 stop nut with its washer.", "stop_nut_6_washer"),
    ("bolt_6", "A #6 hex bolt head.", "bolt_6"),
    ("bolt_6_flanged", "A #6 flanged hex bolt head.", "bolt_6_flanged"),
    ("screw_6_flat_washer", "A #6 flat-head screw with its washer.", "screw_6_flat_washer"),
    ("nut_6_filled", "A #6 nut, its thread filled.", "nut_6_filled"),
    ("nut_6_filled_washer", "A #6 nut, filled, with its washer.", "nut_6_filled_washer"),
    ("keps_nut_6_filled", "A #6 keps nut, filled.", "keps_nut_6_filled"),
    ("stop_nut_6_filled", "A #6 stop nut, filled.", "stop_nut_6_filled"),
    ("stop_nut_6_filled_washer", "A #6 stop nut, filled, with its washer.", "stop_nut_6_filled_washer"),
    ("bolt_6_slotted", "A #6 slotted hex bolt head.", "bolt_6_slotted"),
    ("bolt_6_slotted_flanged", "A #6 slotted, flanged hex bolt head.", "bolt_6_slotted_flanged"),
    ("thread_6_1in", "A #6 thread, 1\" of it.", "thread_6_1in"),
    ("thread_6_half", "A #6 thread, 1/2\" of it.", "thread_6_half"),
    ("screw_8_flat_washer", "A #8 flat-head screw with its washer.", "screw_8_flat_washer"),
    ("nut_8_filled", "A #8 nut, its thread filled.", "nut_8_filled"),
    ("nut_8_filled_washer", "A #8 nut, filled, with its washer.", "nut_8_filled_washer"),
    ("keps_nut_8_filled", "A #8 keps nut, filled.", "keps_nut_8_filled"),
    ("stop_nut_8_filled", "A #8 stop nut, filled.", "stop_nut_8_filled"),
    ("stop_nut_8_filled_washer", "A #8 stop nut, filled, with its washer.", "stop_nut_8_filled_washer"),
    ("bolt_8_slotted", "A #8 slotted hex bolt head.", "bolt_8_slotted"),
    ("bolt_8_slotted_flanged", "A #8 slotted, flanged hex bolt head.", "bolt_8_slotted_flanged"),
    ("thread_8_1in", "A #8 thread, 1\" of it.", "thread_8_1in"),
    ("thread_8_half", "A #8 thread, 1/2\" of it.", "thread_8_half"),
    ("screw_10", "A #10 pan-head screw.", "screw_10"),
    ("screw_10_flat", "A #10 flat-head screw.", "screw_10_flat"),
    ("screw_10_washer", "A #10 screw with its washer.", "screw_10_washer"),
    ("screw_10_stop_washer", "A #10 screw with a stop washer.", "screw_10_stop_washer"),
    ("nut_10", "A #10 nut.", "nut_10"),
    ("nut_10_washer", "A #10 nut with its washer.", "nut_10_washer"),
    ("keps_nut_10", "A #10 keps nut.", "keps_nut_10"),
    ("stop_nut_10", "A #10 stop nut.", "stop_nut_10"),
    ("stop_nut_10_washer", "A #10 stop nut with its washer.", "stop_nut_10_washer"),
    ("bolt_10", "A #10 hex bolt head.", "bolt_10"),
    ("bolt_10_flanged", "A #10 flanged hex bolt head.", "bolt_10_flanged"),
    ("screw_10_flat_washer", "A #10 flat-head screw with its washer.", "screw_10_flat_washer"),
    ("nut_10_filled", "A #10 nut, its thread filled.", "nut_10_filled"),
    ("nut_10_filled_washer", "A #10 nut, filled, with its washer.", "nut_10_filled_washer"),
    ("keps_nut_10_filled", "A #10 keps nut, filled.", "keps_nut_10_filled"),
    ("stop_nut_10_filled", "A #10 stop nut, filled.", "stop_nut_10_filled"),
    ("stop_nut_10_filled_washer", "A #10 stop nut, filled, with its washer.", "stop_nut_10_filled_washer"),
    ("bolt_10_slotted", "A #10 slotted hex bolt head.", "bolt_10_slotted"),
    ("bolt_10_slotted_flanged", "A #10 slotted, flanged hex bolt head.", "bolt_10_slotted_flanged"),
    ("thread_10_1in", "A #10 thread, 1\" of it.", "thread_10_1in"),
    ("thread_10_half", "A #10 thread, 1/2\" of it.", "thread_10_half"),
    ("bolt_6_filled", "A #6 hex bolt head, filled.", "bolt_6_filled"),
    ("washer_6_small", "A small #6 washer.", "washer_6_small"),
    ("washer_6_large", "A large #6 washer.", "washer_6_large"),
    ("washer_8", "A #8 washer.", "washer_8"),
    ("washer_10", "A #10 washer.", "washer_10"),
]
HARDWARE_LOOK = {"model": "zinc", "nylon": "plastic_nylon"}
ONE_LOOK = {"post_cap_hex": "plastic_white_translucent", "post_cap_round": "plastic_white_translucent",
            "rivet_1": "zinc", "rivet_2": "zinc", "retaining_ring": "zinc",
            "bolt_6_filled": "zinc", "flasher_rivet": "zinc"}

#: Flippers: (kit stem, comment, part, plastic, rubber). Each a left and a
#: right kit, the right wearing the part's mirror.
BATS = [
    ("flipper_williams_3", 'A Williams 3" bat, yellow, red rubber.', "bat_williams_3", "bat_yellow", "rubber_red"),
    ("flipper_williams_2", 'A Williams 2" bat, yellow, red rubber.', "bat_williams_2", "bat_yellow", "rubber_red"),
    ("flipper_williams_lightning", 'A Williams 2 7/8" lightning bat, yellow, red rubber.', "bat_williams_lightning",
     "bat_yellow", "rubber_red"),
    ("flipper_bally_3_80s", "A Bally 3\" 80's bat, yellow, red rubber.", "bat_bally_3_80s", "bat_yellow",
     "rubber_red"),
    ("flipper_data_east_3", 'A Data East 3" bat, white, black rubber.', "bat_data_east_3", "bat_white",
     "rubber_black"),
    ("flipper_capcom_3", 'A Capcom 3" bat, yellow, black rubber.', "bat_capcom_3", "bat_yellow", "rubber_black"),
    ("flipper_capcom_2_35", 'A Capcom 2.35" bat, yellow, black rubber.', "bat_capcom_2_35", "bat_yellow",
     "rubber_black"),
    ("flipper_gottlieb_3", 'A Gottlieb 3" bat, white, red rubber.', "bat_gottlieb_3", "bat_white", "rubber_red"),
    ("flipper_gottlieb_mini", "A Gottlieb mini bat, white, red rubber.", "bat_gottlieb_mini", "bat_white",
     "rubber_red"),
    ("flipper_2in", 'A 2" bat, yellow, red rubber.', "bat_2in", "bat_yellow", "rubber_red"),
    ("flipper_2_1_4in", 'A 2 1/4" bat, white, red rubber.', "bat_2_1_4in", "bat_white", "rubber_red"),
    ("flipper_3in", 'A 3" bat, white, blue rubber.', "bat_3in", "bat_white", "rubber_blue"),
    ("flipper_2in_text", 'A 2" bat with raised text, white, black rubber.', "bat_2in_text", "bat_white",
     "rubber_black"),
    ("flipper_gottlieb_3_v2", 'A Gottlieb 3" bat, second style, white, red rubber.', "bat_gottlieb_3_v2",
     "bat_white", "rubber_red"),
    ("flipper_gottlieb_3_v3", 'A Gottlieb 3" bat, third style, white, red rubber.', "bat_gottlieb_3_v3",
     "bat_white", "rubber_red"),
    ("flipper_mini_1", "A mini bat, white, red rubber.", "bat_mini_1", "bat_white", "rubber_red"),
    ("flipper_mini_2", "A mini bat, white, black rubber.", "bat_mini_2", "bat_white", "rubber_black"),
    ("flipper_bally_3", 'A Bally 3" bat, white, red rubber.', "bat_bally_3", "bat_white", "rubber_red"),
    ("flipper_bally_2", 'A Bally 2" bat, white, white rubber.', "bat_bally_2", "bat_white", "rubber_white"),
    ("flipper_bally_2_text", 'A Bally 2" bat with its name raised in blue, white rubber.', "bat_bally_2_text",
     "bat_white", "rubber_white"),
]
#: Where the bats rest and how far they throw: Neopin's base flipper, and its
#: mirror for the right hand.
BAT_LEFT = (115.0, -55.0)
BAT_RIGHT = (-115.0, 55.0)

#: How a standing target's face moves when hit, as Neopin's base leaf target.
LEAF_TRAVEL_MM = 3.0
LEAF_PIVOT_DEPTH_MM = 20.0


def model(part, role):
    """The asset a part's role is, as convert.py names it."""
    p = PARTS[part]
    roles = set(p.get("slots", {}).values())
    return part if len(roles) <= 1 else "%s_%s" % (part, role)


def radius(part):
    return float(PARTS[part]["params"]["radius_mm"])


def kit(name, comment, part, slots, rubber=None, physics=None):
    item = [
        '                        kind: "Post",',
        "                        center: (x: 0.0, y: 0.0),",
        "                        radius_mm: %s," % radius(part),
    ]
    if rubber:
        width, height = rubber
        item += [
            "                        rubber: (",
            "                            width_mm: %s," % width,
            "                            height_mm: %s," % height,
            "                            corner_mm: %s," % (min(width, height) / 2),
            "                        ),",
        ]
    visual = []
    for slot, (mesh, material) in slots.items():
        if mesh:
            visual.append('                        "%s": (mesh: "%s", material: "%s"),' % (slot, mesh, material))
        else:
            visual.append('                        "%s": (material: "%s"),' % (slot, material))
    out = ["        // %s" % comment,
           '        "%s": (' % name,
           '            category: "Post",',
           "            elements: {",
           '                "post": (',
           "                    item: (",
           *item,
           "                    ),",
           "                    visual: {",
           *visual,
           "                    },"]
    if physics:
        out.append('                    physics_material: "%s",' % physics)
    out += ["                ),", "            },", "        ),"]
    return "\n".join(out)


def bumper(name, comment, body, slots):
    def p(part, key):
        return float(PARTS[part]["params"][key])

    item = [
        '                        kind: "Bumper",',
        "                        center: (x: 0.0, y: 0.0),",
        "                        body_radius_mm: %s," % p(body, "body_radius_mm"),
        "                        skirt_radius_mm: %s," % p("bumper_skirt", "skirt_radius_mm"),
        "                        ring_radius_mm: %s," % p("bumper_ring", "ring_radius_mm"),
        "                        height_mm: %s," % p(body, "height_mm"),
    ]
    if any(slot == "ring" for slot, *_ in slots):
        item.append("                        ring_drop_mm: %s," % RING_DROP_MM)
    item.append('                        physics_profile: "%s",' % BUMPER_PROFILE)
    visual = ['                        "body": (mesh: "%s", material: "bumper_body"),' % model(body, "body")]
    for slot, part, role, material in slots:
        bind = ', bind: (effect: "%s")' % BUMPER_BIND[slot] if slot in BUMPER_BIND else ""
        visual.append('                        "%s": (mesh: "%s", material: "%s"%s),'
                      % (slot, model(part, role or slot), material, bind))
    return "\n".join(["        // %s" % comment,
                      '        "%s": (' % name,
                      '            category: "Bumper",',
                      "            elements: {",
                      '                "bumper": (',
                      "                    item: (",
                      *item,
                      "                    ),",
                      "                    visual: {",
                      *visual,
                      "                    },",
                      "                ),",
                      "            },",
                      "        ),"])


def collider(part):
    c = {k.split(".")[1]: float(v) for k, v in PARTS[part]["params"].items() if k.startswith("collider.")}
    return ("                        collider: (width_mm: %s, height_mm: %s, thickness_mm: %s, offset_mm: %s),"
            % (c["width_mm"], c["height_mm"], c["thickness_mm"], c["offset_mm"])), c


def element(key, item, visual):
    return ['                "%s": (' % key,
            "                    item: (", *item, "                    ),",
            "                    visual: {", *visual, "                    },",
            "                ),"]


def slot(name, mesh, material, bind=None, turn=0.0):
    b = ', bind: (effect: "%s")' % bind if bind else ""
    if turn:
        b += ", transform: (rotation_deg: (x: 0.0, y: 0.0, z: %s))" % turn
    return '                        "%s": (mesh: "%s", material: "%s"%s),' % (name, mesh, material, b)


def wrap(name, comment, category, blocks):
    return "\n".join(["        // %s" % comment, '        "%s": (' % name,
                      '            category: "%s",' % category, "            elements: {",
                      *blocks, "            },", "        ),"])


def gate(name, comment, plate, bracket, axis_mm, posts, feet):
    line, c = collider(plate)
    # The axis stands GATE_CLEARANCE_MM over the plate's depth unless moved:
    # moved here to upstream's height, where the bracket puts it.
    offset = round(axis_mm - GATE_CLEARANCE_MM - (c["height_mm"] - c["offset_mm"]), 2)
    blocks = element("gate", [
        '                        kind: "Gate",',
        "                        center: (x: 0.0, y: 0.0),",
        "                        rotation_deg: 0.0,",
        line,
        "                        axis_offset_mm: %s," % offset,
    ], [slot("plate", model(plate, "plate"), "steel", "Ride"), slot("bracket", model(bracket, "bracket"), "steel")])
    if posts:
        part, _, slots = posts
        for key, x in zip(("post_left", "post_right"), feet):
            blocks += element(key, [
                '                        kind: "Post",',
                "                        center: (x: %s, y: 0.0)," % x,
                "                        radius_mm: %s," % radius(part),
            ], [slot(k, m, mat) for k, (m, mat) in slots.items()])
    return wrap(name, comment, "Gate", blocks)


def spinner(name, comment, plate, stand, axis_mm):
    line, c = collider(plate)
    offset = round(axis_mm - SPINNER_CLEARANCE_MM - (c["height_mm"] - c["offset_mm"]), 2)
    return wrap(name, comment, "Spinner", element("spinner", [
        '                        kind: "Spinner",',
        "                        center: (x: 0.0, y: 0.0),",
        "                        rotation_deg: 0.0,",
        line,
        "                        axis_offset_mm: %s," % offset,
    ], [slot("plate", model(plate, "plate"), "plastic_white", "Ride"),
        slot("rod", model(plate, "rod"), "steel", "Ride"),
        slot("bracket", model(stand, "bracket"), "steel"),
        slot("switch", model(stand, "switch"), "plastic_black")]))


def drop_target(name, comment, part, colour):
    line, _ = collider(part)
    return wrap(name, comment, "DropTarget", element("drop_target", [
        '                        kind: "DropTarget",',
        "                        center: (x: 0.0, y: 0.0),",
        "                        rotation_deg: 0.0,",
        line,
    ], [slot("plate", model(part, "plate"), "target_" + colour, "Ride")]))


def standing_target(name, comment, part, colour):
    line, _ = collider(part)
    return wrap(name, comment, "LeafTarget", element("leaf_target", [
        '                        kind: "LeafTarget",',
        "                        center: (x: 0.0, y: 0.0),",
        "                        rotation_deg: 0.0,",
        line,
        "                        travel_mm: %s," % LEAF_TRAVEL_MM,
        "                        pivot_depth_mm: %s," % LEAF_PIVOT_DEPTH_MM,
    ], [slot("plate", model(part, "plate"), "target_" + colour, "Ride"),
        slot("pad", model(part, "pad"), "rubber_black", "Ride"),
        slot("spring", model(part, "spring"), "steel", "Ride")]))


def wire_guide(name, comment, apart, across):
    return wrap(name, comment, "WireGuide", element("wire_guide", [
        '                        kind: "WireGuide",',
        "                        path: [(at: (x: 0.0, y: %s)), (at: (x: 0.0, y: %s))]," % (-apart / 2, apart / 2),
        "                        width_mm: %s," % across,
        "                        bottom_mm: %s," % -WIRE_GUIDE_AXIS_MM,
        "                        top_mm: %s," % WIRE_GUIDE_AXIS_MM,
    ], ['                        "wire": (material: "steel"),']))


def static_target(name, comment, part):
    line, _ = collider(part)
    return wrap(name, comment, "LeafTarget", element("leaf_target", [
        '                        kind: "LeafTarget",',
        "                        center: (x: 0.0, y: 0.0),",
        "                        rotation_deg: 0.0,",
        line,
        "                        travel_mm: %s," % LEAF_TRAVEL_MM,
        "                        pivot_depth_mm: %s," % STATIC_PIVOT_DEPTH_MM,
    # Only the leaf: its contact and stack lie wholly below the playfield,
    # seen by nobody without a hole there; they stay in the library.
    ], [slot("plate", model(part, "plate"), "steel_dirty", "Ride")]))


def kicker(name, comment, radius_mm, turn, slots):
    item = [
        '                        kind: "Kicker",',
        "                        center: (x: 0.0, y: 0.0),",
    ]
    if turn:
        item.append("                        rotation_deg: %s," % turn)
    if isinstance(radius_mm, tuple):
        # A scoop's shaft: its hole the shaft's rectangle, a millimetre's
        # rounding at its corners for the look.
        item += ["                        hole_size_mm: (x: %s, y: %s)," % radius_mm,
                 "                        hole_corner_mm: %s," % SHAFT_CORNER_MM]
    else:
        item.append("                        radius_mm: %s," % radius_mm)
    item += [
        '                        role: "Kick",',
        "                        cutout: (edge: %s)," % KICKER_EDGE,
    ]
    visual = [slot(k, model(part, row[1] or k) if row[1] else part, row[2], turn=row[3] if len(row) > 3 else 0.0)
              for k, row in slots.items() for part in [row[0]]]
    visual.append('                        "cutout": (material: "wood_cut"),')
    return wrap(name, comment, "Kicker", element("kicker", item, visual))


def bulb(name, comment, part, glass, height):
    # The roles a bulb really wears, by the models the converter wrote: one
    # material is one model under the part's own name, and it is the glass.
    def made(stem):
        return os.path.exists(os.path.join(ROOT, "library", "vpp", "assets", stem + ".npmesh"))

    looks = {"bulb": (glass, "Emission"), "mount": ("steel", None), "sleeve": ("bulb_sleeve_red", "Emission"),
             "socket": ("plastic_black", None)}
    slots = [slot(role, "%s_%s" % (part, role), mat, bind) for role, (mat, bind) in looks.items()
             if made("%s_%s" % (part, role))]
    if not slots:
        slots = [slot("bulb", part, glass, "Emission")]
    return wrap(name, comment, "Light", element("bulb", [
        '                        kind: "Light",',
        "                        center: (x: 0.0, y: 0.0),",
        "                        offset_mm: (x: 0.0, y: 0.0, z: %s)," % height,
        '                        style: "bulb_warm",',
    ], slots))


def flasher(name, comment, slots, height, colour):
    visual = []
    for key, (part, role, material) in slots.items():
        visual.append(slot(key, model(part, role) if role else part, material or "flasher_" + colour,
                           None if material else "Emission"))
    return wrap(name, comment, "Light", element("flasher", [
        '                        kind: "Light",',
        "                        center: (x: 0.0, y: 0.0),",
        "                        offset_mm: (x: 0.0, y: 0.0, z: %s)," % height,
        '                        style: "flasher_%s",' % colour,
    ], visual))


#: Where an insert's lamp stands, mm: upstream's own, deep in the well under
#: the lens and under its diffuser, so it lights them through and nothing on
#: the playfield's top.
INSERT_LAMP_Z_MM = -19.2


def insert(name, comment, part, colour):
    return wrap(name, comment, "Insert", insert_element(part, colour))


def rollover(name, comment, part, colour, radius_mm, height_mm, star):
    """A rollover: its lens an insert, and over it the trigger the ball rolls
    over; a star stands on the trigger and rides it down."""
    item = ['                        kind: "Trigger",',
            "                        center: (x: 0.0, y: 0.0),",
            '                        shape: (kind: "Circle", center: (x: 0.0, y: 0.0), radius: %s),' % radius_mm,
            "                        height_mm: %s," % height_mm]
    visual = []
    if star:
        item.append("                        travel_mm: %s," % height_mm)
        visual.append(slot("star", star, "plastic_white_translucent", "Ride"))
    return wrap(name, comment, "Insert", insert_element(part, colour) + element("switch", item, visual))


def insert_element(part, colour):
    points = OUTLINES[part]["outline"]
    lamp_z = INSERT_LAMP_Z_MM
    xs = [x for x, _ in points]
    if part.startswith("insert_circle"):
        shape = "                        lens_diameter_mm: %s," % round(max(xs) - min(xs), 2)
    else:
        shape = ('                        shape: (kind: "Polygon", points: [%s]),'
                 % ", ".join("(at: (x: %s, y: %s))" % (x, y) for x, y in points))
    return element("insert", [
        '                        kind: "Insert",',
        "                        center: (x: 0.0, y: 0.0),",
        shape,
        "                        offset_mm: (x: 0.0, y: 0.0, z: %s)," % lamp_z,
        '                        style: "insert_%s",' % colour,
        # The model brings the hole's walls: the cut's rim runs a twentieth of
        # a millimetre down the outline, as little as a rim may (two points),
        # and wears the wall's black, so nothing of it fights the wall.
        "                        cutout: (edge: [(at: (x: 0.0, y: 0.0)), (at: (x: 0.0, y: -0.05))]),",
    ], [slot("lens", model(part, "lens"), LENS_LOOK.get(part, ("insert_" + colour,))[0]),
        slot("moulding", "%s_facets" % part, LENS_LOOK.get(part, (None, "insert_%s_%s" % (
            colour, "stipple" if PARTS[part].get("pattern") == "stipple" else "moulding")))[1], "Emission"),
        slot("wall", model(part, "wall"), "insert_wall"),
        slot("diffuser", model(part, "diffuser"), "insert_diffuser", "Emission"),
        '                        "cutout": (material: "insert_wall"),'])


def slingshot(name, comment, side, arm):
    band = [(side * x, y, smooth, role, thrown and (side * thrown[0], thrown[1]))
            for x, y, smooth, role, thrown in SLING_BAND]
    pegs = SLING_PEGS
    if side < 0:
        # Mirrored, the band runs the other way round.
        band, pegs = band[::-1], pegs[::-1]

    def node(x, y, smooth, role, thrown):
        out = "(at: (x: %s, y: %s)" % (x, y)
        out += ", smooth: true" if smooth else ""
        out += ', role: "%s"' % role if role else ""
        out += ", thrown: (x: %s, y: %s)" % thrown if thrown else ""
        return "                            %s)," % out

    def hole(points):
        return "cutout: (%s, shape: (kind: \"Polygon\", points: [%s]))" % (
            CUT_EDGE, ", ".join("(at: (x: %s, y: %s))" % p for p in points))

    item = ['                        kind: "Rubber",',
            '                        shape: (kind: "Polygon", alpha: 1.0, points: [',
            *[node(*n) for n in band],
            "                        ]),",
            "                        radius_mm: 2.5,",
            "                        axis_mm: 14.0,",
            "                        section: (width_mm: 5.0, height_mm: 8.0, corner_mm: 2.5),",
            "                        reshape: true,",
            "                        kicker: (offset_mm: 3.0, pivot_depth_mm: 20.0, %s)," % hole(SLING_ARM_HOLE),
            "                        detector: (offset_mm: 3.0, %s)," % hole(SLING_SWITCH_HOLE),
            "                        pegs: [%s]," % ", ".join('(post: "%s")' % p for p in pegs)]
    visual = ['                        "rubber": (material: "rubber_white"),',
              *[slot(s, model(part, role) if role else part, mat, bind) for s, part, role, mat, bind in arm],
              slot("detector", "sling_switch", "steel_dirty"),
              '                        "kicker_cutout": (material: "wood_cut"),',
              '                        "detector_cutout": (material: "wood_cut"),']
    blocks = element("rubber", item, visual)
    for key, (x, y) in SLING_POSTS:
        blocks += element(key, ['                        kind: "Post",',
                                "                        center: (x: %s, y: %s)," % (side * x, y),
                                "                        radius_mm: %s," % radius("post_round_1_1_4")],
                          [slot("body", model("post_round_1_1_4", "body"), "steel")])
    return wrap(name, comment, "Rubber", blocks)


def lane_guide(name, comment, part, material, apart, post):
    visual = [slot("model", model(part, "model"), material)]
    if "socket" in set(PARTS[part].get("slots", {}).values()):
        visual.append(slot("socket", model(part, "socket"), "steel"))
    blocks = element("guide", ['                        kind: "Ornament",',
                               "                        center: (x: 0.0, y: 0.0),"], visual)
    if post:
        for key, y in (("post_far", -apart / 2), ("post_near", apart / 2)):
            blocks += element(key, ['                        kind: "Post",',
                                    "                        center: (x: 0.0, y: %s)," % round(y, 3),
                                    "                        radius_mm: %s," % radius(post)],
                              [slot("body", model(post, "body"), "steel")])
    return wrap(name, comment, "Ornament", blocks)


def fitting(name, comment, slots, collidable, posts):
    visual = [slot(k, model(part, role) if role else part, mat) for k, (part, role, mat) in slots.items()]
    item = ['                        kind: "Ornament",', "                        center: (x: 0.0, y: 0.0),"]
    if not collidable:
        item.append("                        collidable: false,")
    blocks = element("guide", item, visual)
    if posts:
        post, places = posts
        for i, (x, y) in enumerate(places):
            blocks += element("post_%d" % (i + 1), ['                        kind: "Post",',
                                                    "                        center: (x: %s, y: %s)," % (x, y),
                                                    "                        radius_mm: %s," % radius(post)],
                              [slot("body", model(post, "body"), "steel")])
    return wrap(name, comment, "Ornament", blocks)


def hardware(name, comment, part):
    roles = set(PARTS[part].get("slots", {}).values()) or {"model"}

    def made(stem):
        return os.path.exists(os.path.join(ROOT, "library", "vpp", "assets", stem + ".npmesh"))

    if part in ONE_LOOK:
        visual = [slot("model", part, ONE_LOOK[part])]
    else:
        visual = [slot(r, "%s_%s" % (part, r), HARDWARE_LOOK[r]) for r in sorted(roles) if made("%s_%s" % (part, r))]
        if not visual:
            visual = [slot("model", part, "zinc")]
    return wrap(name, comment, "Ornament", element("hardware", [
        '                        kind: "Ornament",',
        "                        center: (x: 0.0, y: 0.0),",
        "                        collidable: false,"], visual))


def flipper(name, comment, part, plastic, rubber, hand):
    start, swing = BAT_LEFT if hand == "left" else BAT_RIGHT
    worn = part if hand == "left" else part + "_right"
    p = {k: float(v) for k, v in PARTS[worn]["params"].items()}
    visual = [slot("core", model(worn, "core"), plastic, "Ride"),
              slot("rubber", model(worn, "rubber"), rubber, "Ride")]
    if "text" in set(PARTS[worn]["slots"].values()) and os.path.exists(
            os.path.join(ROOT, "library", "vpp", "assets", "%s_text.npmesh" % worn)):
        visual.append(slot("text", model(worn, "text"), "bat_blue", "Ride"))
    return wrap("%s_%s" % (name, hand), "%s %s." % (comment[:-1], "Left" if hand == "left" else "Right"),
                "Flipper", element("flipper", [
                    '                        kind: "Flipper",',
                    "                        center: (x: 0.0, y: 0.0),",
                    "                        start_angle_deg: %s," % start,
                    "                        swing_angle_deg: %s," % swing,
                    "                        length_mm: %s," % p["length_mm"],
                    "                        base_radius_mm: %s," % p["base_radius_mm"],
                    "                        end_radius_mm: %s," % p["end_radius_mm"],
                    "                        height_mm: %s," % p["height_mm"],
                ], visual))


def main():
    kits = []
    for part, comment in PLASTIC_POSTS:
        kits.append(kit(part, comment + " Clear.", part, {
            "body": (model(part, "body"), "clear_clear"),
            "screw": (model(part, "screw"), "steel")}))
    for colour in STAR_COLOURS:
        part = "post_star_1_1_16"
        kits.append(kit("%s_%s" % (part, colour), 'A star post, 1 1/16" tall, %s.' % colour, part, {
            "body": (model(part, "body"), "clear_" + colour),
            "screw": (model(part, "screw"), "steel")}))
    for part, comment, sleeve in METAL_POSTS:
        # Clean steel: the dusty one's roughness lets the post reflect mostly
        # the dark around it, and it read black (first post stills).
        slots = {"body": (model(part, "body"), "steel")}
        if sleeve:
            slots["sleeve"] = (model(part, "sleeve"), sleeve)
        kits.append(kit(part, comment, part, slots))
    for name, part, comment, width, height in RUBBER_POSTS:
        # The element's radius is the core's, the post's own; the ring is
        # generated outside it, and the ball meets the ring.
        kits.append(kit(name, comment, part, {
            "body": (model(part, "body"), "steel"),
            "rubber": (None, "rubber_white")}, rubber=(width, height), physics="rubber"))

    for name, comment, body, slots in BUMPERS:
        kits.append(bumper(name, comment, body, slots))
    for row in GATES:
        kits.append(gate(*row))
    for row in SPINNERS:
        kits.append(spinner(*row))
    for row in DROP_TARGETS:
        kits.append(drop_target(*row))
    for row in STANDING_TARGETS:
        kits.append(standing_target(*row))
    for row in WIRE_GUIDES:
        kits.append(wire_guide(*row))
    for row in STATIC_TARGETS:
        kits.append(static_target(*row))
    for row in KICKERS:
        kits.append(kicker(*row))
    for row in SLINGSHOTS:
        kits.append(slingshot(*row))
    for row in LANE_GUIDES:
        kits.append(lane_guide(*row))
    for row in FITTINGS:
        kits.append(fitting(*row))
    for row in HARDWARE:
        kits.append(hardware(*row))
    for row in BATS:
        for hand in ("left", "right"):
            kits.append(flipper(*row, hand))
    for row in BULBS:
        kits.append(bulb(*row))
    for name, comment, slots, height in FLASHERS:
        for colour in FLASHER_KIT_COLOURS:
            kits.append(flasher("%s_%s" % (name, colour), "%s, %s." % (comment, colour), slots, height, colour))
    for part in sorted(OUTLINES):
        # Upstream's own name, its typos mended: "Starbust", "Lightn ing".
        words = (PARTS[part]["object"].replace("Insert - ", "").replace(" - High Poly", "")
                 .replace(" - High poly", "").replace("Starbust", "Starburst").replace("Lightn ing", "Lightning"))
        kits.append(insert(part, "An insert: %s, %s white." % (words, "milky" if part in LENS_LOOK else "clear"),
                           part, "white"))
    for row in ROLLOVERS:
        kits.append(rollover(*row))
    for colour in INSERT_KIT_COLOURS:
        kits.append(insert("insert_circle_starburst_1_" + colour, 'An insert: a 1" starburst circle, %s.' % colour,
                           "insert_circle_starburst_1", colour))

    text = (
        "#![enable(implicit_some)]\n"
        "// Written by tools/gen-kits.py: edit that, not this.\n"
        "(\n"
        "    format_version: 12,\n"
        "    kits: {\n"
        + "\n".join(kits)
        + "\n    },\n)\n"
    )
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print("%s: %d kits" % (os.path.relpath(OUT, ROOT), len(kits)))


if __name__ == "__main__":
    main()
