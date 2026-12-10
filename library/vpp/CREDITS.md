# Credits

The models in this library are adapted from the **Blender Pinball Parts
library**, https://github.com/vbousquet/pinball-parts, at commit
`2500f3b1b598166bd66af30040cf53cb5aaca66c` (2025-03-10), licensed
CC BY-SA 4.0. This library is licensed under the same terms (`LICENSE.md`).

## Its authors

As that library credits them:

- Niwak: overall library, bulbs, flipper bats, kickers, reworked lots of
  parts, materials
- Visual Pinball X: parts from the default table (posts, bats)
- Pinball Maker: inserts, bumpers, lane guides
- Flupper: Williams 3" flipper bat, clear bumper cap, refractive materials,
  kickers, inserts
- Bord: lane guides, spot lights, 80's targets, Bally flippers
- BorgDog: faceted posts, 'Tent' lane guides, flat head screw, flipper bats,
  Gottlieb bumpers, aprons, posts
- Sixtoe: covered switch and lock base flasher, bell posts
- Tomate: ramp starts, flippers for Bally 80 and Data East, Data East
  stippled bumper cap, rivet, kickers, Williams lightning bats
- Freezy: 2.5" flipper bat, Williams lane guide, slingshot leaf switch
- Eskar: Williams lane guide
- ClakKent: Capcom spinner
- Gedankekojote97: Sys7 kicker, retaining ring, Stern apron, LED bulb

## What was changed

Each model was exported from Blender into Neopin's mesh format: moved to the
origin Neopin places it by, curves turned into meshes, and the heaviest
reduced to a triangle budget. The materials were not carried over: they are
written anew for Neopin's renderer. The library's "Thin Film Interaction"
node group, licensed CC BY-NC-SA 4.0, is not used, copied or baked in any
form.

## Pictures

Most textures here are drawn for this library (`tools/gen-textures.py`). Nine
are pictures taken from pinball-parts' `Shared/Textures` and
`Bumpers/Textures`, resized, and its OpenEXR normal maps written as PNG:

- `wood_planks_n`, `wood_planks_rough` (blue painted planks), `wood_kitchen_n`
  (kitchen wood) and `wood_plywood_n` (plywood): by their names, Poly Haven's
  textures, which are CC0.
- `wood_maple` (Natural-Maple): pinball-parts does not say where it comes
  from; it is shared here under pinball-parts' own CC BY-SA 4.0, as
  everything else taken from it is.
- `wear_scratches_n` (Scratches) and `wear_speckles_rough` (Speckles, turned
  into roughness), and the two bumper caps' prints `bumper_cap_sun_print` (Bumper
  Cap T2) and `bumper_cap_1000_print` (Bumper Cap T5): pinball-parts' own, under
  its CC BY-SA 4.0.
