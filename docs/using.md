# Using the vpp parts on your own table

vpp is a Neopin library of pinball parts: 355 kits of posts, bumpers, targets,
flippers, lane guides, inserts, lamps and hardware, made of 552 models, 105
materials and 14 lamp styles. Its models come from the Blender Pinball Parts
library (https://github.com/vbousquet/pinball-parts), and it is shared on that
library's terms, CC BY-SA 4.0: see "Sharing a table made with it" at the end.

## 1. Put the library where Neopin looks

- **The Player**: copy vpp.nplib into the "library" folder beside
  neopin-player.exe.
- **The editor**: add it from disk, as in step 2; that installs it too.
- **The command line**: `np install vpp.nplib` puts it into the first folder
  that NEOPIN_LIBRARY_PATH names.

To replace an older one, delete it first: Neopin never overwrites a library.

## 2. Name it in the table

In the editor: Table, "Add library", then "Add a library from disk…" and
vpp.nplib.

On the command line:

```
np edit <table folder> add-library vpp
```

Or by hand, in the table's project.ron:

```ron
libraries: [(name: "vpp", version: "0.1.0")],
```

Keep any library already in that list. `np check <table folder>` says if the
library, or anything the table takes from it, is not found.

## 3. Place a part

In the editor: Table, "Add element", then pick a group and the part among its
pictures. It is put down where the pointer is, on the layer the Layers panel
points at. Each part is a kit: placing one copies its element into the table,
which is then the table's own to change. Nothing on the table changes when the
library does.

On the command line, a kit by name, a layer, and where it goes, in mm from the
playfield's top left corner:

```
np edit <table folder> place-kit vpp::post_star_1_1_16 playfield 120 400
```

## 4. Make a part another one

To swap the bumpers, bats or posts already on a table for others of the same
kind, select them and choose Table, "Change kit". Each keeps its name, its
place and which way it faces, and takes the new kit's look.

```
np edit <table folder> change-kit vpp::bumper_blue bumper_1 bumper_2 bumper_3
```

## 5. Use its materials and lamps on your own elements

An element's slot can wear any of the library's materials, and a lamp any of
its lamp styles, by name:

```ron
"body": (mesh: "my_mesh", material: "vpp::chrome"),
```

```ron
item: (kind: "Light", center: (x: 106.0, y: 762.0), style: "vpp::flasher_red"),
```

The lamp styles are `bulb_warm`, `flasher_` and `insert_` in white, red, amber,
yellow, green and blue, and `flasher_purple`.

## The parts

The groups "Add element" shows, and what is in each. The names are the kits':
type one after `vpp::` wherever a kit is asked for.

| Group | Kits | What |
|---|---|---|
| Post | 38 | star, faceted, fin, hex, round, bell and mini posts, pegs, fasteners, and posts with their rubber (`rubber_post`, `rubber_post_round`, `rubber_post_mini`); `post_star_1_1_16` is the commonest |
| Rubber | 6 | slingshots, `_left` and `_right`: `slingshot`, and Bally's and Gottlieb's electromechanical ones |
| Bumper | 24 | `bumper_red` … `bumper_blue`, clear caps with a bulb or LEDs, daisy, deco, sun, 1000, flat decal, Gottlieb, Data East |
| Gate | 5 | `gate_a8096`, `gate_flap`, wire gates `gate_wire_u`, `gate_wire_u2`, `gate_wire_w` |
| Spinner | 2 | `spinner_stern`, `spinner_capcom` |
| DropTarget | 8 | `drop_target` and its colours, bevelled, thick, Capcom |
| LeafTarget | 13 | standing targets, round and rectangular, in colours, and Williams' and Bally's static ones |
| WireGuide | 8 | wire guides from 1" to 3 1/4" |
| Kicker | 8 | Williams, Data East, System 7 and black kickers, and scoops: Capcom, VUK, square |
| Flipper | 40 | bats in pairs, `_left` and `_right`: Williams, Bally, Data East, Capcom, Gottlieb, from mini to 3" |
| Insert | 43 | arrows, circles, squares, rectangles and other shapes, clear, starburst or stippled, and rollovers |
| Light | 45 | bulbs (44, 555, 89, 906, sleeved), sockets, spotlights, and flashers: dome, octo, globe, lockable, in seven colours |
| Ornament | 115 | lane and inlane guides, a rail, ramp starts, a trough, mechanism parts, and screws, nuts, bolts and washers |

The tables of the demo (docs/testing.md) show most of them: open one in the
editor and select a part to see what it is made of.

### Lighter models

vpp_lite.nplib is the same library at a lower triangle budget, for a weak
graphics card: the same names, the same kits and materials, with fewer
triangles. A table takes it in place of vpp with one line, and nothing else
changes:

```ron
libraries: [(name: "vpp_lite", version: "0.1.0", alias: "vpp")],
```

## Sharing a table made with it

You may hand out vpp.nplib as it is, beside your table or in a pack of your
own, for any purpose, including a table that is sold. Keep LICENSE.md and
CREDITS.md, which are inside the package, with it.

- **Credit it.** Say in your table's notes that it uses the vpp library, made
  from the Blender Pinball Parts library by Niwak and others, CC BY-SA 4.0.
- **Share alike.** If you change the models, materials or pictures, or take
  them into your table's own files, share what you made from them under CC
  BY-SA 4.0 as well.

What is wholly your own in a table, such as its rules and artwork, you may license as you choose.

This is a summary; the licence itself is
https://creativecommons.org/licenses/by-sa/4.0/ .
