"""Copy a table onto the lite library, to hold its frame time against the full.

    python tools/lite-table.py tables/demo      # -> build/tables/demo_lite

The copy declares `vpp_lite` under the alias `vpp`, so every `vpp::` name the
table writes reaches the lite build's model of the same name; nothing else in
it changes. It lands in build/, which is not committed: it is made again from
the table whenever a comparison is wanted, so it never drifts from it.
"""
import os
import re
import shutil
import sys
import tomllib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
with open(os.path.join(ROOT, "tools", "parts.toml"), "rb") as f:
    #: Both builds publish the version parts.toml gives the library.
    VERSION = tomllib.load(f)["library"]["version"]


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    table = os.path.abspath(sys.argv[1])
    out = os.path.join(ROOT, "build", "tables", os.path.basename(table) + "_lite")
    shutil.rmtree(out, ignore_errors=True)
    shutil.copytree(table, out, ignore=shutil.ignore_patterns(".np"))
    project = os.path.join(out, "project.ron")
    with open(project, encoding="utf-8") as f:
        text = f.read()
    swapped, count = re.subn(r'\(name: "vpp"(, version: "[^"]*")?\)', '(name: "vpp_lite", version: "%s", alias: "vpp")' % VERSION, text)
    if count != 1:
        sys.exit("%s: no single `vpp` library line to swap" % project)
    with open(project, "w", encoding="utf-8", newline="") as f:
        f.write(swapped)
    print(out)


if __name__ == "__main__":
    main()
