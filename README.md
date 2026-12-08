# vpp

Pinball parts for Neopin: the models of the
[pinball-parts](https://github.com/vbousquet/pinball-parts) Blender library,
converted into a Neopin library, and the tables that show them.

```
library/vpp/   the library: kits, materials, meshes; CC BY-SA 4.0
tables/demo/   a table built from it
tools/         the converter and helpers
upstream/      the source .blend files (not committed: tools/fetch-upstream.ps1)
```

## Running

`tools/np.ps1` runs Neopin's own `tools/np.ps1` with `library/` in front of
Neopin's libraries, so a table here finds both `vpp` and `base`:

```powershell
./tools/np.ps1 editor --table tables/demo
./tools/np.ps1 check tables/demo
```

It expects the Neopin checkout beside this one (`../np`), or at
`$env:NEOPIN_ROOT`.

## Licence

`library/vpp` is CC BY-SA 4.0, as the models it is made from are: see its
`LICENSE.md` and `CREDITS.md`, which travel inside its package.
