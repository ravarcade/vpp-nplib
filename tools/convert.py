"""Build the library's models from upstream/pinball-parts.

    python tools/convert.py [--profile full|lite] [--only <name> ...] [--steady]
    python tools/convert.py --index     # project.ron alone, both profiles

Reads tools/parts.toml. For every .blend it names, one Blender run
(tools/blender/convert.py) writes the parts as Neopin's intermediate into
build/<profile>/; Neopin's `cook-mesh` then turns each into
library/<library>/assets/<file>.npmesh. A report per part goes to
build/<profile>/report.jsonl and is printed.

Blender is $BLENDER, else the usual install; Neopin is $NEOPIN_ROOT, else ../np.
Every .blend is opened with --disable-autoexec: a .blend can carry scripts
that run on load.
"""

import argparse
import json
import math
import os
import shutil
import struct
import subprocess
import sys
import tomllib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UPSTREAM = os.path.join(ROOT, "upstream", "pinball-parts")
NP = os.environ.get("NEOPIN_ROOT") or os.path.join(os.path.dirname(ROOT), "np")
BLENDER = os.environ.get("BLENDER") or r"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--profile", default="full")
    ap.add_argument("--only", nargs="*", help="build only these parts")
    ap.add_argument("--index", action="store_true", help="write project.ron alone, from the models there")
    ap.add_argument("--steady", action="store_true",
                    help="build the same parts a second time, apart, and fail on any model not the same bytes")
    a = ap.parse_args()

    parts_path = os.path.join(ROOT, "tools", "parts.toml")
    with open(parts_path, "rb") as f:
        parts = tomllib.load(f)
    if a.index:
        for profile in parts["profile"].values():
            write_project(parts, profile, os.path.join(ROOT, "library", profile["library"]))
        return
    profile = parts["profile"][a.profile]
    chosen = [p for p in parts["part"] if not a.only or p["name"] in a.only]
    if a.only and len(chosen) != len(set(a.only)):
        sys.exit("no such part: %s" % sorted(set(a.only) - {p["name"] for p in chosen}))
    names = [p["name"] for p in parts["part"]]
    if len(names) != len(set(names)):
        sys.exit("a part name is given twice in parts.toml")

    build = os.path.join(ROOT, "build", a.profile)
    shutil.rmtree(build, ignore_errors=True)
    os.makedirs(build)
    report = os.path.join(build, "report.jsonl")
    open(report, "w").close()

    # The Blender side reads the parts list itself; a narrowed run hands it a
    # list holding only the chosen parts.
    listed = parts_path
    if a.only:
        listed = os.path.join(build, "parts.toml")
        with open(listed, "w", encoding="utf-8") as f:
            f.write(to_toml({"profile": parts["profile"], "part": chosen}))

    blender(chosen, listed, a.profile, build, report)
    wrong = misshapen(report, {p["name"]: p for p in chosen})
    if wrong:
        sys.exit("the budget broke them (nothing written to the library):\n  " + "\n  ".join(wrong))

    cook = cook_mesh()
    library = os.path.join(ROOT, "library", profile["library"])
    assets = os.path.join(library, "assets")
    if not a.only:
        # A whole run is the whole library: a model no part names any more
        # goes with it.
        shutil.rmtree(assets, ignore_errors=True)
    os.makedirs(assets, exist_ok=True)
    rows = [json.loads(l) for l in open(report, encoding="utf-8")]
    for row in rows:
        for ron in row["files"]:
            out = os.path.join(assets, os.path.splitext(ron)[0] + ".npmesh")
            done = subprocess.run([cook, os.path.join(build, ron), out], capture_output=True, text=True)
            if done.returncode != 0:
                sys.exit("%s: %s" % (ron, done.stderr.strip()))
            wrong = unsound(out)
            if wrong:
                sys.exit("%s: %s" % (os.path.relpath(out, ROOT), wrong))
            row.setdefault("cooked", []).append(done.stdout.strip().split(" — ")[-1])
        cut = "" if row["tris"] == row["tris_before"] else " (from %d)" % row["tris_before"]
        mended = " (%d normals mended)" % row["normals_mended"] if "normals_mended" in row else ""
        print("%-24s %6d tris%s  %s mm%s" % (row["name"], row["tris"], cut,
                                           "x".join("%g" % v for v in row["size_mm"]), mended))
        for ron, cooked in zip(row["files"], row["cooked"]):
            print("    %-36s %s" % (os.path.splitext(ron)[0], cooked))
    with open(report, "w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row) + "\n")

    write_project(parts, profile, library)
    if profile["library"] == MAIN:
        keep_outlines(report, os.path.join(ROOT, "tools", "outlines.json"))
    if profile["library"] != MAIN:
        # A second build is the same library at another budget: everything
        # that is not a model is the main one's, by the same names.
        for name in SHARED:
            src = os.path.join(ROOT, "library", MAIN, name)
            if os.path.exists(src):
                shutil.copyfile(src, os.path.join(library, name))
    if a.steady:
        steady(chosen, listed, a.profile, rows, assets, cook)


def blender(chosen, listed, profile, build, report):
    """One Blender run per .blend the chosen parts come from, writing their
    intermediates into `build` and a row each to `report`."""
    for blend in sorted({p["blend"] for p in chosen}):
        path = os.path.join(UPSTREAM, blend)
        if not os.path.exists(path):
            sys.exit("%s: not in upstream (tools/fetch-upstream.ps1)" % blend)
        # One thread: a subdivision's UVs, worked out on several, come out a
        # float's last bit apart from run to run, and so would the models.
        run = subprocess.run(
            [BLENDER, "--background", "--threads", "1", "--disable-autoexec", path,
             "--python", os.path.join(ROOT, "tools", "blender", "convert.py"),
             "--", listed, profile, build, NP, report, UPSTREAM],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        )
        said = [l for l in run.stdout.splitlines() if l.startswith(("VPP", "Error", "Traceback"))]
        print("\n".join(said) or blend)
        if run.returncode != 0 or not any(l.startswith("VPP") for l in said):
            sys.stderr.write(run.stdout[-3000:] + run.stderr[-3000:])
            sys.exit("%s: Blender failed" % blend)


#: How far, mm, the budget's decimate may move any point of a model (from
#: before it to after it, or back) unless the part allows more (`departs_mm`).
#: Over every part in both builds the most, but one, is 1.5 mm, a ridge's
#: rounded end gone sharp; a round target's plate collapsed to a triangle
#: moved 7.9.
DEPARTS_MM = 2.0


def misshapen(report, parts):
    """What the budget broke, a line each: a part the collapse could not bring
    down to its limit (it goes on collapsing what it still can, flat faces
    first, and eats their outlines), and a role it moved farther than allowed
    or left nothing of."""
    wrong = []
    with open(report, encoding="utf-8") as f:
        rows = [json.loads(line) for line in f]
    for row in rows:
        name = row["name"]
        if row["tris"] > row["limit"]:
            wrong.append("%s: %d triangles, over its limit of %d: the collapse goes no lower"
                         % (name, row["tris"], row["limit"]))
        allowed = float(parts[name].get("departs_mm", DEPARTS_MM))
        for role, far in row.get("departs_mm", {}).items():
            if far is None:
                wrong.append("%s: %s has no face left" % (name, role))
            elif far > allowed:
                wrong.append("%s: %s moved %.2f mm, over %.2f" % (name, role, far, allowed))
    return wrong


def steady(chosen, listed, profile, rows, assets, cook):
    """The same parts built again, into build/<profile>-again, and each model
    held against the one just written to the library: a build is the same
    bytes every time, or a rebuild changes models nobody changed."""
    again = os.path.join(ROOT, "build", profile + "-again")
    shutil.rmtree(again, ignore_errors=True)
    os.makedirs(again)
    report = os.path.join(again, "report.jsonl")
    open(report, "w").close()
    blender(chosen, listed, profile, again, report)
    differ = []
    # What the report keeps for the kits is built too: an insert's outline.
    with open(report, encoding="utf-8") as f:
        kept = {row["name"]: row for row in map(json.loads, f)}
    for row in rows:
        if any(row.get(k) != kept[row["name"]].get(k) for k in ("outline_mm", "floor_mm")):
            differ.append(row["name"] + " (outline)")
    for ron in [ron for row in rows for ron in row["files"]]:
        stem = os.path.splitext(ron)[0]
        out = os.path.join(again, stem + ".npmesh")
        done = subprocess.run([cook, os.path.join(again, ron), out], capture_output=True, text=True)
        if done.returncode != 0:
            sys.exit("%s (again): %s" % (ron, done.stderr.strip()))
        with open(out, "rb") as f, open(os.path.join(assets, stem + ".npmesh"), "rb") as g:
            if f.read() != g.read():
                differ.append(stem)
    if differ:
        sys.exit("not the same twice: %s" % " ".join(differ))
    print("steady: %d models the same twice" % sum(len(row["files"]) for row in rows))


#: The library the documents are written into; other profiles copy them.
MAIN = "vpp"
#: What a second build takes from the main one unchanged.
SHARED = ("LICENSE.md", "CREDITS.md", "materials.ron", "kits.ron", "physics.ron", "lights.ron")


#: The per-vertex blocks of a cooked model (Neopin's docs/notes/mesh-container.md),
#: by tag: floats per vertex, and whether each is a direction that must not be
#: zero.
BLOCKS = {b"POSI": (3, False), b"NORM": (3, True), b"TANG": (4, True), b"UVSF": (2, False), b"UVMD": (2, False)}


def unsound(path):
    """What is wrong with a cooked model, or "" when nothing is: a float that
    is not finite, or a normal or tangent of no length. Either is NaN in the
    renderer, which its glow spreads over the whole picture."""
    with open(path, "rb") as f:
        data = f.read()
    vertices = struct.unpack_from("<I", data, 8)[0]
    at, wrong = 16, []
    while at + 8 <= len(data):
        tag, size = data[at:at + 4], struct.unpack_from("<I", data, at + 4)[0]
        body, at = data[at + 8:at + 8 + size], at + 8 + size
        if tag not in BLOCKS:
            continue
        width, direction = BLOCKS[tag]
        values = struct.unpack("<%df" % (len(body) // 4), body)
        bad = sum(not math.isfinite(v) for v in values)
        if bad:
            wrong.append("%d %s values not finite" % (bad, tag.decode()))
        if direction:
            flat = sum(sum(c * c for c in values[i:i + 3]) < 1e-12 for i in range(0, len(values), width))
            if flat:
                wrong.append("%d of %d %s of no length" % (flat, vertices, tag.decode()))
    return "; ".join(wrong)


def keep_outlines(report, path):
    """Each converted part's lens outline (outline_of), and how deep its lens
    reaches (split_top), into tools/outlines.json, which gen-kits reads; a
    narrowed run keeps the others'."""
    known = {}
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            known = json.load(f)
    with open(report, encoding="utf-8") as f:
        for line in f:
            row = json.loads(line)
            if "outline_mm" in row:
                known[row["name"]] = {"outline": row["outline_mm"], "floor_mm": row.get("floor_mm")}
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(dict(sorted(known.items())), f, indent=1)
        f.write("\n")


def write_project(parts, profile, library):
    """project.ron: the library's header, and an asset per model in assets/.

    Every part's models are found by name — `<name>.npmesh`, or
    `<name>_<role>.npmesh` for each role its slots give — so a narrowed run
    still writes the whole index, of whatever the directory holds."""
    present = set(os.listdir(os.path.join(library, "assets")))
    head = parts["library"]
    rows = []
    for part in parts["part"]:
        roles = set(part.get("slots", {}).values())
        if "split_top" in part:
            roles.add(part["split_top"]["under"])
        roles = sorted(roles)
        found = []
        if part["name"] + ".npmesh" in present:
            found.append((part["name"], part.get("slot", "body")))
        found += [(part["name"] + "_" + r, r) for r in roles if "%s_%s.npmesh" % (part["name"], r) in present]
        for stem, slot in found:
            fields = ['path: "assets/%s.npmesh"' % stem, 'kind: "Mesh"']
            if "kind" in part:
                fields.append('fits: (kind: "%s", slot: "%s")' % (part["kind"], slot))
            if part.get("params"):
                fields.append("params: {%s}" % ", ".join(
                    '"%s": %s' % (k, float(v)) for k, v in sorted(part["params"].items())))
            if part.get("collision") == "self" and (len(found) == 1 or slot == part.get("collision_role")):
                # The model is what the ball meets, as one closed surface (ADR-0056).
                fields.append('collision: [(kind: "Mesh", mesh: "%s")]' % stem)
            boxes = [b for b in part.get("boxes", []) if b.get("role", slot) == slot]
            if boxes:
                fields.append("collision: [%s]" % ", ".join(box(b) for b in boxes))
            rows.append('        "%s": (%s),' % (stem, ", ".join(fields)))
    # Textures beside the models: written by tools/gen-textures.py into
    # textures/, which a full run's wipe of assets/ leaves alone.
    pictures = os.path.join(library, "textures")
    for png in sorted(os.listdir(pictures)) if os.path.isdir(pictures) else []:
        if png.endswith((".png", ".jpg")):
            rows.append('        "%s": (path: "textures/%s", kind: "Texture"),' % (png[:-4], png))
    text = "\n".join([
        "#![enable(implicit_some)]",
        "// Written by tools/convert.py from tools/parts.toml: edit that, not this.",
        "// CC BY-SA 4.0, as the models are: LICENSE.md and CREDITS.md beside this",
        "// file travel in the package.",
        "(",
        "    format_version: 5,",
        '    name: "%s",' % profile.get("name", profile["library"]),
        '    author: "%s",' % head["author"],
        '    version: "%s",' % head["version"],
        '    min_player_version: "0.0.1",',
        "    layers: {},",
        "    assets: {",
        *rows,
        "    },",
        "    libraries: [],",
        ")",
        "",
    ])
    with open(os.path.join(library, "project.ron"), "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print("%s: %d models" % (os.path.relpath(os.path.join(library, "project.ron"), ROOT), len(rows)))


def box(b):
    """A `boxes` entry of parts.toml as a collision entry (ADR-0056): a box,
    or a cylinder where it gives a radius and a length."""
    vec = lambda v: "(x: %s, y: %s, z: %s)" % tuple(float(c) for c in v)
    tilt, spin = float(b.get("tilt_deg", 0.0)), float(b.get("turn_deg", 0.0))
    turn = ", rotation_deg: (x: %s, y: 0.0, z: %s)" % (tilt, spin) if tilt or spin else ""
    if "radius" in b:
        return '(kind: "Cylinder", center_mm: %s, radius_mm: %s, length_mm: %s%s)' % (
            vec(b["center"]), float(b["radius"]), float(b["length"]), turn)
    return '(kind: "Box", center_mm: %s, size_mm: %s%s)' % (vec(b["center"]), vec(b["size"]), turn)


def cook_mesh():
    """Neopin's cook, built if need be (cargo does nothing when it is current)."""
    subprocess.run(["cargo", "build", "-q", "-p", "asset-gen", "--bin", "cook-mesh"], cwd=NP, check=True)
    exe = os.path.join(NP, "target", "debug", "cook-mesh" + (".exe" if os.name == "nt" else ""))
    return exe


def to_toml(data):
    """Just enough TOML for a narrowed parts list: profiles and parts."""
    def value(v):
        if isinstance(v, bool):
            return "true" if v else "false"
        if isinstance(v, (int, float)):
            return repr(v)
        if isinstance(v, str):
            return json.dumps(v)
        if isinstance(v, list):
            return "[" + ", ".join(value(x) for x in v) + "]"
        if isinstance(v, dict):
            return "{ " + ", ".join("%s = %s" % (json.dumps(k), value(x)) for k, x in v.items()) + " }"
        raise TypeError(v)

    out = []
    for name, prof in data["profile"].items():
        out.append("[profile.%s]" % name)
        out += ["%s = %s" % (k, value(v)) for k, v in prof.items()]
    for part in data["part"]:
        out.append("[[part]]")
        out += ["%s = %s" % (k, value(v)) for k, v in part.items()]
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    main()
