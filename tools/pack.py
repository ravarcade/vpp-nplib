"""Pack both libraries for handing out: build/dist/<version>/vpp.nplib and
vpp_lite.nplib.

    python tools/pack.py

Each package is named after its library, as a host looks one up in its roots
(`<name>.nplib`), so either can be dropped into a library folder as it is, or
put there with `np install`. The version, parts.toml's, names the folder.

The lite build is checked first against the full one: the same documents
(kits, materials, lights, physics, credits, licence) and the same models and
pictures by name, so a table moved from one to the other finds everything.
"""

import filecmp
import os
import subprocess
import sys
import tomllib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIBRARY = os.path.join(ROOT, "library")
SHARED = ["kits.ron", "materials.ron", "lights.ron", "physics.ron", "CREDITS.md", "LICENSE.md"]


def main():
    with open(os.path.join(ROOT, "tools", "parts.toml"), "rb") as f:
        version = tomllib.load(f)["library"]["version"]
    full, lite = os.path.join(LIBRARY, "vpp"), os.path.join(LIBRARY, "vpp_lite")
    apart = [name for name in SHARED if not filecmp.cmp(os.path.join(full, name), os.path.join(lite, name), False)]
    for folder in ("assets", "textures"):
        a, b = set(os.listdir(os.path.join(full, folder))), set(os.listdir(os.path.join(lite, folder)))
        apart += ["%s/%s" % (folder, n) for n in sorted(a ^ b)]
    if apart:
        sys.exit("the lite build is not the full one's: %s" % ", ".join(apart))
    out = os.path.join(ROOT, "build", "dist", version)
    os.makedirs(out, exist_ok=True)
    for name in ("vpp", "vpp_lite"):
        subprocess.run(["pwsh", "-NoProfile", "-File", os.path.join(ROOT, "tools", "np.ps1"), "pack",
                        os.path.join(LIBRARY, name), "--out", os.path.join(out, name + ".nplib")], check=True)


if __name__ == "__main__":
    main()
