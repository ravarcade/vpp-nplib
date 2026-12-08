"""List every marked asset of the open .blend as JSON lines.

    blender -b --disable-autoexec <file.blend> --python tools/blender/inventory.py -- <out.jsonl>

What the converter can be pointed at: every object, collection, material and
node group marked as an asset, with its tags, size, triangles and materials.
For finding an object's exact name and what it wears before adding it to
tools/parts.toml.
"""
import bpy, sys, json, os
from mathutils import Vector

out = sys.argv[sys.argv.index("--") + 1]
deps = bpy.context.evaluated_depsgraph_get()
scale = bpy.context.scene.unit_settings.scale_length
blend = os.path.basename(bpy.data.filepath)


def tris(obj):
    if obj.type != "MESH":
        return 0
    ev = obj.evaluated_get(deps)
    try:
        me = ev.to_mesh()
    except Exception:
        return -1
    n = sum(len(p.vertices) - 2 for p in me.polygons)
    ev.to_mesh_clear()
    return n


def images_of(mat):
    res = []
    if mat and mat.use_nodes and mat.node_tree:
        stack = [mat.node_tree]
        seen = set()
        while stack:
            t = stack.pop()
            if t.name in seen:
                continue
            seen.add(t.name)
            for n in t.nodes:
                if n.type == "TEX_IMAGE" and n.image:
                    res.append(f"{n.image.name}:{n.image.size[0]}x{n.image.size[1]}")
                if n.type == "GROUP" and n.node_tree:
                    stack.append(n.node_tree)
    return res


def groups_of(mat):
    res = set()
    if mat and mat.use_nodes and mat.node_tree:
        for n in mat.node_tree.nodes:
            if n.type == "GROUP" and n.node_tree:
                res.add(n.node_tree.name)
    return sorted(res)


def obj_info(obj):
    mats = [s.material.name for s in obj.material_slots if s.material]
    corners = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    return {
        "name": obj.name,
        "type": obj.type,
        "parent": obj.parent.name if obj.parent else None,
        "loc": [round(v, 5) for v in obj.matrix_world.translation],
        "min": [round(min(c[i] for c in corners), 5) for i in range(3)],
        "max": [round(max(c[i] for c in corners), 5) for i in range(3)],
        "tris": tris(obj),
        "mods": [m.type for m in obj.modifiers],
        "mats": mats,
    }


def asset_meta(idb):
    a = idb.asset_data
    return {
        "tags": [t.name for t in a.tags],
        "catalog": a.catalog_simple_name,
        "desc": a.description,
        "author": a.author,
    }


rows = []
for coll in bpy.data.collections:
    if coll.asset_data:
        objs = [obj_info(o) for o in coll.all_objects]
        rows.append({"blend": blend, "kind": "collection", "name": coll.name,
                     **asset_meta(coll), "objects": objs})
for obj in bpy.data.objects:
    if obj.asset_data:
        kids = [obj] + list(obj.children_recursive)
        rows.append({"blend": blend, "kind": "object", "name": obj.name,
                     **asset_meta(obj), "objects": [obj_info(o) for o in kids]})
for mat in bpy.data.materials:
    if mat.asset_data:
        rows.append({"blend": blend, "kind": "material", "name": mat.name,
                     **asset_meta(mat), "images": images_of(mat), "groups": groups_of(mat)})
for ng in bpy.data.node_groups:
    if ng.asset_data:
        rows.append({"blend": blend, "kind": "nodegroup", "name": ng.name, **asset_meta(ng)})

# Every material any listed object uses: its images and node groups.
used = {m for r in rows for o in r.get("objects", []) for m in o["mats"]}
mats = {m: {"images": images_of(bpy.data.materials[m]), "groups": groups_of(bpy.data.materials[m]),
            "lib": bpy.data.materials[m].library.filepath if bpy.data.materials[m].library else None}
        for m in used if m in bpy.data.materials}
rows.append({"blend": blend, "kind": "_file", "unit_scale": scale,
             "unit_system": bpy.context.scene.unit_settings.system,
             "libraries": [l.filepath for l in bpy.data.libraries],
             "materials": mats,
             "counts": {"objects": len(bpy.data.objects), "meshes": len(bpy.data.meshes),
                        "images": len(bpy.data.images)}})

with open(out, "w", encoding="utf-8") as f:
    for r in rows:
        f.write(json.dumps(r) + "\n")
print(f"INVENTORY {blend}: {len(rows) - 1} assets")
