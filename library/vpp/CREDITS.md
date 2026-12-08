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
