"""Pack both libraries for handing out, and a demo of them for a Neopin
Player, into build/dist/<version>/:

    vpp.nplib, vpp_lite.nplib          the libraries
    neopin-vpp-demo-<version>.zip      the demo, laid out as a Player's folder

    python tools/pack.py

Each library package is named after its library, as a host looks one up in its
roots (`<name>.nplib`), so either can be dropped into a library folder as it
is, or put there with `np install`. The version, parts.toml's, names the folder.

The lite build is checked first against the full one: the same documents
(kits, materials, lights, physics, credits, licence) and the same models and
pictures by name, so a table moved from one to the other finds everything.

The demo holds both libraries, the tables of DEMO_TABLES packed, the terms of
both and docs/testing.md and docs/using.md as text. Each table is checked as it
is packed, finding `vpp` in the demo and nowhere else, and again with
vpp_lite.nplib named vpp.nplib, as docs/testing.md has a tester swap them: a
warning the table does not already give in this repository, on the same
library, fails the build.

Neopin is the checkout beside this one (`../np`), or `$env:NEOPIN_ROOT`; its
`np` is built in release first. docs/testing.md names the Player build the demo
asks for, and that build has to be the checkout's or an older one.
"""

import filecmp
import os
import re
import shutil
import subprocess
import sys
import tempfile
import tomllib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIBRARY = os.path.join(ROOT, "library")
SHARED = ["kits.ron", "materials.ron", "lights.ron", "physics.ron", "CREDITS.md", "LICENSE.md"]

#: The tables the demo carries, in the order docs/testing.md tells of them.
#: tables/samples and tables/samples_brushed are for working on the library.
DEMO_TABLES = ["showcase", "demo", "lamps", "guides", "flippers", "fittings", "bats"]


def neopin():
    np_root = os.environ.get("NEOPIN_ROOT") or os.path.join(os.path.dirname(ROOT), "np")
    if not os.path.exists(os.path.join(np_root, "Cargo.toml")):
        sys.exit("no Neopin checkout at %s (set NEOPIN_ROOT)" % np_root)
    subprocess.run(["cargo", "build", "--release", "-p", "np-cli"], cwd=np_root, check=True)
    return np_root, os.path.join(np_root, "target", "release", "np.exe" if os.name == "nt" else "np")


def asked_build(np_root):
    """The Player build docs/testing.md asks for, once the checkout is shown to hold it."""
    with open(os.path.join(ROOT, "docs", "testing.md"), encoding="utf-8") as f:
        found = re.search(r"build ([0-9a-f]{7,40})\b", f.read())
    if not found:
        sys.exit("docs/testing.md names no Player build")
    build = found.group(1)
    held = subprocess.run(["git", "merge-base", "--is-ancestor", build, "HEAD"], cwd=np_root)
    if held.returncode != 0:
        sys.exit("docs/testing.md asks for Neopin build %s, which the checkout at %s does not hold"
                 % (build, np_root))
    return build


def warnings(np_exe, table, library_path):
    """`np check` of a table, or a packed one, finding libraries on library_path only."""
    env = dict(os.environ, NEOPIN_LIBRARY_PATH=os.pathsep.join(library_path))
    done = subprocess.run([np_exe, "check", table], env=env, capture_output=True, text=True,
                          encoding="utf-8", errors="replace")
    said = done.stdout + done.stderr
    if done.returncode != 0:
        sys.exit("np check %s failed:\n%s" % (table, said))
    return {line for line in said.splitlines() if line.startswith("warning")}


def pack(np_exe, source, to):
    if os.path.exists(to):
        os.remove(to)
    subprocess.run([np_exe, "pack", source, "--out", to], check=True)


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

    np_root, np_exe = neopin()
    build = asked_build(np_root)
    out = os.path.join(ROOT, "build", "dist", version)
    os.makedirs(out, exist_ok=True)
    for name in ("vpp", "vpp_lite"):
        pack(np_exe, os.path.join(LIBRARY, name), os.path.join(out, name + ".nplib"))

    # Laid out as the Player's own folder is, so that it unpacks over one.
    demo = os.path.join(out, "neopin-vpp-demo-%s" % version)
    if os.path.exists(demo):
        shutil.rmtree(demo)
    for folder in ("tables", "library", "licences/library-vpp", "licences/tables-vpp"):
        os.makedirs(os.path.join(demo, folder))
    for name in ("vpp", "vpp_lite"):
        shutil.copy(os.path.join(out, name + ".nplib"), os.path.join(demo, "library"))
    for terms in ("LICENSE.md", "CREDITS.md"):
        shutil.copy(os.path.join(full, terms), os.path.join(demo, "licences", "library-vpp"))
    shutil.copy(os.path.join(ROOT, "tables", "LICENSE.md"), os.path.join(demo, "licences", "tables-vpp"))
    for page in ("testing", "using"):
        shutil.copy(os.path.join(ROOT, "docs", page + ".md"), os.path.join(demo, "vpp-%s.txt" % page))

    # `vpp` from the demo and nowhere else; `base` is the Player's own.
    here = [LIBRARY, os.path.join(np_root, "library")]
    there = [os.path.join(demo, "library"), os.path.join(np_root, "library")]
    with tempfile.TemporaryDirectory() as swapped:
        shutil.copy(os.path.join(out, "vpp_lite.nplib"), os.path.join(swapped, "vpp.nplib"))
        lite = [swapped, os.path.join(np_root, "library")]
        for table in DEMO_TABLES:
            source = os.path.join(ROOT, "tables", table)
            packed = os.path.join(demo, "tables", "vpp-%s.nptable" % table)
            pack(np_exe, source, packed)
            # Against what the table gives here, on the same library: the lite
            # build's names are the full one's (above), so what is left to find
            # is a table the package lost something of.
            for how, at_home, packed_with in (("", here, there), (" on vpp_lite", lite, lite)):
                known, said = warnings(np_exe, source, at_home), warnings(np_exe, packed, packed_with)
                if said - known:
                    sys.exit("%s is not whole in the package%s:\n%s" % (table, how, "\n".join(sorted(said - known))))
                for line in sorted(said):
                    print("%s%s: %s (as in the repository)" % (table, how, line))

    zip_path = shutil.make_archive(demo, "zip", demo)
    for made in ("vpp.nplib", "vpp_lite.nplib", zip_path):
        made = os.path.join(out, made)
        print("%6.1f MB  %s" % (os.path.getsize(made) / 2**20, made))
    print("checked with Neopin at %s; docs/testing.md asks for build %s or newer"
          % (subprocess.run(["git", "describe", "--always", "--dirty"], cwd=np_root, capture_output=True,
                            text=True).stdout.strip(), build))


if __name__ == "__main__":
    main()
