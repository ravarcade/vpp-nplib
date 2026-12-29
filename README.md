# vpp

Pinball parts for Neopin: the models of the
[pinball-parts](https://github.com/vbousquet/pinball-parts) Blender library,
converted into a Neopin library, and the tables that show them.

```
library/vpp/   the library: kits, materials, meshes; CC BY-SA 4.0
tables/showcase/ a playable table of every kind, as a machine lays them out
tables/demo/   a table built from it
tables/lamps/  its bulbs, flashers and inserts, lit
tables/guides/ its lane guides, inlane guides and hardware
tables/flippers/ its bats, in pairs
tables/samples/ its worn materials at several normal strengths (tools/gen-samples.py)
tables/samples_brushed/ upstream's brushed metal maps tried on its metals (tools/gen-brushed.py)
tables/fittings/ its rails, ramp flaps, wooden guides, trough, on a board (tools/gen-board.py)
tables/bats/   the bats the flippers table has no room for, on a board
docs/          the library on a table of your own; the demo, and what to look at
tools/         the converter and helpers
upstream/      the source .blend files (not committed: tools/fetch-upstream.ps1)
```

- [docs/using.md](docs/using.md): the library on a table of your own, and all its parts
- [docs/testing.md](docs/testing.md): the demo in the Player, and what to look at

## Running

`tools/np.ps1` runs Neopin's own `tools/np.ps1` with `library/` in front of
Neopin's libraries, so a table here finds both `vpp` and `base`:

```powershell
./tools/np.ps1 editor --table tables/demo
./tools/np.ps1 check tables/demo
```

It expects the Neopin checkout beside this one (`../np`), or at
`$env:NEOPIN_ROOT`.

## Converting

`tools/parts.toml` lists what is taken out of upstream and as what: the
object, the role each of its materials plays, where its origin goes, its
triangle budget. `tools/convert.py` builds it:

```powershell
./tools/fetch-upstream.ps1              # once: upstream/pinball-parts
python tools/convert.py                 # library/vpp/assets, ≤ 10k triangles a part
python tools/convert.py --profile lite  # library/vpp_lite/assets, ≤ 2k
python tools/convert.py --only post_star_1in
```

One Blender run per .blend (`tools/blender/convert.py`), each opened with
scripts disabled, writes Neopin's intermediate through Neopin's own
`asset-gen/blender/export.py`; Neopin's `cook-mesh` makes the `.npmesh`. Both
come from the Neopin checkout. `tools/blender/inventory.py` lists what a .blend
holds, for finding an object's name and materials.

A build is the same bytes every time: `--steady` builds the chosen parts a
second time, into `build/<profile>-again`, and fails naming every model that
came out otherwise. Left to itself Blender is not the same twice: why, and
what is done about it, is said at `bevelled` in `tools/blender/convert.py`
and at the Blender call in `tools/convert.py`.

Materials are not converted: `library/vpp/materials.ron` is written by
`python tools/gen-materials.py` from a palette of upstream's own numbers,
which `tools/blender/materials.py` reads out of a .blend. The kits are
written by `python tools/gen-kits.py`, the lamp styles by
`python tools/gen-lights.py`, the few textures we draw ourselves by
`python tools/gen-textures.py` (into `library/*/textures/`, with the few
pictures taken from upstream's shared textures; `CREDITS.md` says whose), and
each bat's collider by `python tools/fit-bats.py`, fitted to its models' outline, and
`project.ron` by the converter, which also keeps each insert's lens outline
in `tools/outlines.json` for the kits.

`tools/blender/reference.py` renders upstream parts in Cycles, to hold a
Neopin still against (`./tools/np.ps1 player --table <dir> --shot <png>
--shot-camera 2`; the demo's cameras 2 and 3 look at the posts, 4 and 5 at the
bumpers, 6 and 7 at the gates and spinners,
8 and 9 at the targets,
10 and 11 at the kickers and scoops; `tables/lamps` 2 and 3 at the bulbs and
flashers and the inserts, and `--lamps 1` lights them; `tables/guides` 2, 3
and 4 at the lane guides, the hardware and the inlane guides; `tables/flippers`
2 at every pair, 3 and 4 at the first pair, 4 from above for `--colliders 1`, 5 at a right-hand bat close and low; `tables/samples` 2 to 8 at one material's row each, with `--lamps 1`; a board's 1 at all of it, then one per row). Spacing 0 stands the parts together, as one assembly.

## Two builds

`library/vpp_lite` is the same library at a lower triangle budget, by the same
names (`--profile lite`). A table takes it with one line,
`(name: "vpp_lite", version: "0.1.0", alias: "vpp")`, and
`python tools/lite-table.py tables/demo` makes such a copy in `build/tables/`,
to hold one GPU time against the other:

```powershell
./tools/np.ps1 player --table C:\work\vpp\build\tables\demo_lite --perf 600 --perf-size 3840x2160
```

Read `render_gpu_ms_mean`, not the frame time: at 240 Hz the frame is held to
4.17 ms by the display, whatever the scene costs.

Measured on `tables/showcase` (every kind, 3840x2160, an RX 7800 XT, the
second of two runs): the template alone 2.94 ms, 55 draw calls, 36k
primitives; with `vpp` 3.09 ms, 382 calls, 869k; with `vpp_lite` 3.03 ms,
382 calls, 320k. The triangles cost little on such a card; the draw calls,
which lite does not lower, are what a weak machine will feel first.

## Packing

`python tools/pack.py` writes into `build/dist/<version>/`:

- both builds as packages, `vpp.nplib` and `vpp_lite.nplib`, after checking
  that the lite build holds the same documents, models and pictures as the
  full one. Each is named after its library, as a host looks one up: drop it
  into a library folder as it is, or put it there with `np install`.
- `neopin-vpp-demo-<version>.zip`, to unpack into a Neopin Player's folder:
  both libraries, the tables but `samples` and `samples_brushed`, packed, the
  terms of both, and both documents of `docs/`. Each table is checked in the
  package, finding `vpp` there and nowhere else, and again on `vpp_lite`
  renamed `vpp.nplib`, as `docs/testing.md` has a tester swap them.

It builds Neopin's `np` in release first. `docs/testing.md` names the Player
build the demo asks for: the Neopin checkout has to hold that build.

## Licence

See [LICENSE.md](LICENSE.md). In short:

- `library/`, `tables/`, `docs/`: CC BY-SA 4.0, as the models the library is
  made from are. The library's `LICENSE.md` and `CREDITS.md` travel inside its
  package; `tables/LICENSE.md` says whose the tables are.
- `tools/` and the tables' scripts: MIT or Apache 2.0, at your choice
  (`LICENSE-MIT`, `LICENSE-APACHE`).
