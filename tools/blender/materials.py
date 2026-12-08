"""Say what each material of the open .blend is made of, as numbers.

    blender -b --disable-autoexec <file.blend> --python tools/blender/materials.py -- <out.jsonl>

Upstream's materials are node trees written for Cycles; Neopin's are a handful
of numbers and textures (`materials.ron`). This reads what a re-authored
material needs to start from: walking back from the output, the shader it ends
in — a Principled BSDF, or a group upstream built one inside — and every input
that is a plain value, with what feeds each input that is not. Linked
materials are read where they are linked from.

It reads, and it reads nothing else: the "Thin Film Interference" group is
licensed CC BY-NC-SA, and a material using it is reported with that group's
name only, so nothing of it is copied into what is written from this.
"""
import bpy
import json
import sys

out = sys.argv[sys.argv.index("--") + 1]
NC_GROUP = "Thin Film Interference"
PRINCIPLED = ("Base Color", "Metallic", "Roughness", "IOR", "Alpha",
              "Transmission Weight", "Coat Weight", "Coat Roughness",
              "Subsurface Weight", "Emission Color", "Emission Strength",
              "Specular IOR Level", "Anisotropic", "Sheen Weight")


def plain(value):
    try:
        v = list(value)
        return [round(x, 4) for x in v]
    except TypeError:
        return round(value, 4) if isinstance(value, float) else value


def feed(socket):
    """What drives an input: its value, or the node behind the link."""
    if not socket.is_linked:
        return plain(socket.default_value) if hasattr(socket, "default_value") else None
    node = socket.links[0].from_node
    what = node.type
    if node.type == "TEX_IMAGE" and node.image:
        what = "image %s %dx%d" % (node.image.name, *node.image.size)
    elif node.type == "GROUP" and node.node_tree:
        what = "group %s" % node.node_tree.name
    elif node.type == "RGB":
        what = "rgb %s" % plain(node.outputs[0].default_value)
    elif node.type == "VALUE":
        what = "value %s" % plain(node.outputs[0].default_value)
    return "<- " + what


def inputs(node, names=None):
    got = {}
    for socket in node.inputs:
        if names and socket.name not in names:
            continue
        if socket.type in ("SHADER", "GEOMETRY"):
            continue
        value = feed(socket)
        if value is not None:
            got[socket.name] = value
    return got


def shader_behind(tree, socket, seen):
    """The shader nodes a socket draws from, groups opened."""
    found = []
    for link in socket.links:
        node = link.from_node
        if node.name in seen:
            continue
        seen.add(node.name)
        if node.type == "BSDF_PRINCIPLED":
            found.append({"node": "Principled", **inputs(node, PRINCIPLED)})
        elif node.type == "GROUP" and node.node_tree:
            name = node.node_tree.name
            entry = {"node": "group " + name, **inputs(node)}
            if name != NC_GROUP:
                inner_out = next((n for n in node.node_tree.nodes if n.type == "GROUP_OUTPUT"), None)
                if inner_out:
                    inner = []
                    for s in inner_out.inputs:
                        inner += shader_behind(node.node_tree, s, set())
                    entry["inside"] = inner
            found.append(entry)
        elif node.type in ("MIX_SHADER", "ADD_SHADER"):
            entry = {"node": node.type}
            if node.type == "MIX_SHADER":
                entry["Fac"] = feed(node.inputs[0])
            entry["shaders"] = []
            for s in node.inputs:
                if s.type == "SHADER":
                    entry["shaders"] += shader_behind(tree, s, seen)
            found.append(entry)
        elif node.type.startswith("BSDF_") or node.type in ("EMISSION", "HOLDOUT", "SUBSURFACE_SCATTERING"):
            found.append({"node": node.type, **inputs(node)})
        else:
            found.append({"node": node.type})
    return found


def groups_in(tree, acc):
    for n in tree.nodes:
        if n.type == "GROUP" and n.node_tree and n.node_tree.name not in acc:
            acc.add(n.node_tree.name)
            if n.node_tree.name != NC_GROUP:
                groups_in(n.node_tree, acc)
    return acc


def images_in(tree, acc, seen):
    for n in tree.nodes:
        if n.type == "TEX_IMAGE" and n.image:
            acc.add("%s %dx%d" % (n.image.name, *n.image.size))
        if n.type == "GROUP" and n.node_tree and n.node_tree.name not in seen and n.node_tree.name != NC_GROUP:
            seen.add(n.node_tree.name)
            images_in(n.node_tree, acc, seen)
    return acc


rows = []
for mat in bpy.data.materials:
    row = {"name": mat.name, "from": mat.library.filepath if mat.library else "",
           "users": mat.users, "viewport": plain(mat.diffuse_color),
           "blend": getattr(mat, "surface_render_method", "")}
    if mat.use_nodes and mat.node_tree:
        tree = mat.node_tree
        output = next((n for n in tree.nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output), None) \
            or next((n for n in tree.nodes if n.type == "OUTPUT_MATERIAL"), None)
        if output:
            row["surface"] = shader_behind(tree, output.inputs["Surface"], set())
            row["displaced"] = output.inputs["Displacement"].is_linked
        groups = groups_in(tree, set())
        row["groups"] = sorted(groups)
        row["thin_film"] = NC_GROUP in groups
        row["images"] = sorted(images_in(tree, set(), set()))
    rows.append(row)

with open(out, "w", encoding="utf-8") as f:
    for r in rows:
        f.write(json.dumps(r) + "\n")
print("MATERIALS %d" % len(rows))
