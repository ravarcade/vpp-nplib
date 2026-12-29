# Licences

This repository holds work under two sets of terms.

## The library, the tables and the documents: CC BY-SA 4.0

- `library/vpp/` and `library/vpp_lite/`: the models are adapted from the
  [Blender Pinball Parts library](https://github.com/vbousquet/pinball-parts),
  which is licensed CC BY-SA 4.0, and so is everything here made from them.
  `library/vpp/LICENSE.md` is the licence's full text, and
  `library/vpp/CREDITS.md` says whose the models are, which commit they were
  taken from, and what was changed. Both travel inside each package.
- `tables/`: the tables are built from the library and shared on its terms.
  `tables/LICENSE.md` says so, and which files of a table are under the code's
  terms instead.
- `docs/` and the README files.

[Creative Commons Attribution-ShareAlike 4.0 International](https://creativecommons.org/licenses/by-sa/4.0/):
you may share and adapt this material for any purpose, including
commercially, if you credit its authors, say what you changed and share what
you make from it under the same licence.

## The code: MIT or Apache 2.0

`tools/` (the converter and every generator and helper) and the tables' rules
(`tables/*/scripts/`), at your choice under either of:

- the MIT licence: `LICENSE-MIT`
- the Apache License, Version 2.0: `LICENSE-APACHE`

Copyright (c) 2026 Rafal Janicki. These are the terms Neopin's own code is
under.

## Not here

The source `.blend` files that `tools/fetch-upstream.ps1` clones into
`upstream/` are pinball-parts' own and are never committed here. Its
"Thin Film Interaction" node group, licensed CC BY-NC-SA 4.0, is not used,
copied or baked in any form.

There is no warranty of any kind.
