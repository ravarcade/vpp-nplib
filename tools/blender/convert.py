"""Turn the parts one .blend holds into the intermediate Neopin's cook reads.

    blender --background --disable-autoexec <file.blend> --python convert.py -- \\
        <parts.toml> <profile> <out dir> <neopin root> <report.jsonl> <upstream dir>

Run by `tools/convert.py`, once per .blend the parts list names. For each part
taken from this file it works on a copy, so the upstream file is never changed
(it is not saved either):

1. **One mesh.** A curve becomes the mesh its bevel draws; with `join`, the
   object's children are joined into it, each in place.
2. **Its origin.** `base` — the middle of its footprint, on its lowest point —
   is how a Neopin part stands on what hosts it. `top` puts the highest point
   there instead, for a part set into the playfield; `object` keeps upstream's
   own. `offset_mm` then moves the model by that much in Blender's axes.
   `turn_deg` turns it about the vertical first.
3. **Its budget.** Over the smallest of the profile's triangle count, its
   kind's in that profile and its own, a collapse decimation brings it down
   to it, applied as the render applies modifiers. A corner the collapse
   leaves without a normal (a fold: faces that cancel) takes its face's.
4. **Export.** Neopin's own `asset-gen/blender/export.py` writes it: authoring
   axes, millimetres, the model's unwrap, one file per material it wears.

A row per part goes to the report: triangles before and after, the size in
millimetres, the files written.
"""

import json
import math
import os
import sys
import tomllib

import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

args = sys.argv[sys.argv.index("--") + 1 :]
parts_path, profile, out_dir, np_root, report_path, upstream = args
sys.path.append(os.path.join(np_root, "asset-gen", "blender"))
import export  # noqa: E402  (Neopin's, found through the path above)

with open(parts_path, "rb") as f:
    parts = tomllib.load(f)
budget = parts["profile"][profile]["tris"]
kind_budget = parts["profile"][profile].get("kinds", {})
here = os.path.normcase(os.path.abspath(bpy.data.filepath))
deps = bpy.context.evaluated_depsgraph_get


def mine(part):
    return os.path.normcase(os.path.abspath(os.path.join(upstream, part["blend"]))) == here


def triangles(obj):
    ev = obj.evaluated_get(deps())
    me = ev.to_mesh()
    n = sum(len(p.vertices) - 2 for p in me.polygons)
    ev.to_mesh_clear()
    return n


def as_mesh(obj, name, subsurf=None, node_group=None):
    """A new mesh object of what `obj` draws, with its world matrix: its
    modifiers as the render applies them, as export.py would evaluate them —
    the copy carries none, so it is evaluated here or nowhere. `subsurf`, a
    level of the part's own: a subdivided part the budget would otherwise
    decimate from many times its triangles, which broke its curves.
    `node_group`, the group a geometry-nodes modifier upstream left without
    one is given: a wire whose curve draws nothing without it."""
    for modifier in obj.modifiers:
        if modifier.type == "NODES" and modifier.node_group is None and node_group:
            group = bpy.data.node_groups.get(node_group)
            if group is None:
                sys.exit("%s: node_group %r is no group in %s" % (name, node_group, bpy.data.filepath))
            modifier.node_group = group
        modifier.show_viewport = modifier.show_render
        if modifier.type in ("SUBSURF", "MULTIRES"):
            modifier.levels = modifier.render_levels if subsurf is None else subsurf
    if obj.type == "CURVE" and obj.data.bevel_depth > 0.0:
        # A wire's ends closed: upstream leaves its tube open there, which
        # its renders never show and a gate's swinging wire does.
        obj.data.use_fill_caps = True
    bevels = [i for i, m in enumerate(obj.modifiers) if m.type == "BEVEL" and m.show_viewport]
    if obj.type == "MESH" and bevels and obj.data.uv_layers:
        me = bevelled(obj, bevels[-1])
    else:
        ev = obj.evaluated_get(deps())
        me = bpy.data.meshes.new_from_object(ev, preserve_all_data_layers=True, depsgraph=deps())
    made = bpy.data.objects.new(name, me)
    made.matrix_world = obj.matrix_world.copy()
    bpy.context.scene.collection.objects.link(made)
    return made


#: The prefix a UV map is kept under while a bevel runs (bevelled).
UNMERGED = "vpp unmerged "


def bevelled(obj, last):
    """What `obj` draws, as as_mesh evaluates it, for a mesh whose modifiers
    bevel it (`last`, the index of the last Bevel) and which wears UV maps:
    the same mesh, the same each run.

    Blender's bevel averages the UVs that meet at a corner it makes in an
    order that follows where its loops lie in memory, which changes from run
    to run: the average comes out a float's last bit apart. A subdivision
    after it smooths the UVs and its positions with them, and the budget's
    collapse, given points a last bit apart, collapses other edges: another
    model each build. So the stack is evaluated in two: up to the last bevel,
    with a copy of each UV map carried beside it as a plain corner attribute,
    which the bevel interpolates and does not average; then each group of
    corners the bevel gave one UV is given the mean of their copies, summed
    in corner order (merge_uvs), and the rest of the stack runs on that."""
    names = [uv.name for uv in obj.data.uv_layers]
    first = obj.copy()
    first.data = obj.data.copy()
    bpy.context.scene.collection.objects.link(first)
    me = first.data
    for name in names:
        flat = [0.0] * (2 * len(me.loops))
        me.uv_layers[name].data.foreach_get("uv", flat)
        me.attributes.new(UNMERGED + name, "FLOAT_VECTOR", "CORNER").data.foreach_set(
            "vector", [c for i in range(0, len(flat), 2) for c in (flat[i], flat[i + 1], 0.0)])
    for i, modifier in enumerate(first.modifiers):
        if i > last:
            modifier.show_viewport = False
    mid = bpy.data.meshes.new_from_object(first.evaluated_get(deps()), preserve_all_data_layers=True,
                                          depsgraph=deps())
    copied = first.data
    bpy.data.objects.remove(first)
    bpy.data.meshes.remove(copied)
    for name in names:
        merge_uvs(mid, name, UNMERGED + name)
    second = obj.copy()
    second.data = mid
    for modifier in list(second.modifiers)[:last + 1]:
        second.modifiers.remove(modifier)
    bpy.context.scene.collection.objects.link(second)
    me = bpy.data.meshes.new_from_object(second.evaluated_get(deps()), preserve_all_data_layers=True,
                                         depsgraph=deps())
    bpy.data.objects.remove(second)
    bpy.data.meshes.remove(mid)
    return me


def merge_uvs(me, name, copy):
    """Set UV map `name` from the attribute `copy` and drop the copy: each
    group of corners of one vertex that the map gives one UV (as the bevel
    merged them, a float's last bit apart from run to run but one value
    within a run) gets the mean of their copies, summed in corner order; a
    corner alone, its own copy."""
    layer = me.uv_layers[name]
    merged = [0.0] * (2 * len(me.loops))
    layer.data.foreach_get("uv", merged)
    attr = me.attributes[copy]
    flat = [0.0] * (3 * len(me.loops))
    attr.data.foreach_get("vector", flat)
    groups = {}
    for li, loop in enumerate(me.loops):
        groups.setdefault((loop.vertex_index, merged[2 * li], merged[2 * li + 1]), []).append(li)
    for members in groups.values():
        u = sum(flat[3 * li] for li in members) / len(members)
        v = sum(flat[3 * li + 1] for li in members) / len(members)
        for li in members:
            merged[2 * li], merged[2 * li + 1] = u, v
    me.attributes.remove(attr)
    me.uv_layers[name].data.foreach_set("uv", merged)


def join(target, others, from_origin=False):
    """Join `others` into `target`, each keeping where it stands — or, if
    `from_origin`, standing in `target`'s frame where it stands in the
    world's: a child upstream left at the world origin, its parent's inverse
    undoing the parent's place."""
    import bmesh

    bm = bmesh.new()
    bm.from_mesh(target.data)
    inv = target.matrix_world.inverted()
    for other in others:
        tmp = as_mesh(other, other.name + ".vpp")
        tmp.data.transform(tmp.matrix_world if from_origin else inv @ tmp.matrix_world)
        # Materials by name, appended to the target's slots as needed.
        remap = []
        for slot in tmp.material_slots:
            names = [s.material.name if s.material else None for s in target.material_slots]
            mname = slot.material.name if slot.material else None
            if mname not in names:
                target.data.materials.append(slot.material)
                names.append(mname)
            remap.append(names.index(mname))
        for poly in tmp.data.polygons:
            if remap:
                poly.material_index = remap[poly.material_index]
        bm.from_mesh(tmp.data)
        bpy.data.objects.remove(tmp)
    bm.to_mesh(target.data)
    bm.free()


def roles(obj, slots):
    """Rename what the part wears by the role each material plays in it —
    `slots = { "Plastic - Peg Clear" = "plastic" }` — so the files the export
    writes are named for the slot they will hang in, not for a colour. Two
    materials given one role become one model, and so do two slots wearing
    one material. A material not listed keeps its own name."""
    names = [s.material.name if s.material else "" for s in obj.material_slots]
    wanted = []
    index_of = []
    for name in names:
        role = slots.get(name, name)
        if role not in wanted:
            wanted.append(role)
        index_of.append(wanted.index(role))

    # The polygons' slots are read before the list changes and written after:
    # Blender clamps them to the list as it shrinks.
    me = obj.data
    indices = [0] * len(me.polygons)
    me.polygons.foreach_get("material_index", indices)
    indices = [index_of[i] if i < len(index_of) else 0 for i in indices]
    me.materials.clear()
    for role in wanted:
        mat = bpy.data.materials.get(role)
        if mat is None:
            # A material of its own, named exactly for the role: export.py
            # takes the file name from it, and nothing else reads it.
            mat = bpy.data.materials.new(role)
        me.materials.append(mat)
    me.polygons.foreach_set("material_index", indices)
    me.update()


def drop(obj, names):
    """Leave out every face wearing one of these upstream materials."""
    worn = [s.material.name if s.material else "" for s in obj.material_slots]
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    gone = [f for f in bm.faces if f.material_index < len(worn) and worn[f.material_index] in names]
    bmesh.ops.delete(bm, geom=gone, context="FACES")
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.update()


def place(obj, part):
    """Bake rotation and scale into the mesh, then put the origin where the
    part asks, leaving the object at the world origin unrotated."""
    mw = obj.matrix_world.copy()
    floor = mw.translation.z
    turn = Matrix.Rotation(math.radians(part.get("turn_deg", 0.0)), 4, "Z")
    origin_mode = part.get("origin", "base")
    if origin_mode == "pivot":
        # Another object's origin, in the world's axes: a bracket placed on
        # the axis its flap turns on. Turned about the vertical there, then
        # tilted about X, which after the turn is that axis.
        pivot = bpy.data.objects.get(part.get("pivot", ""))
        if pivot is None:
            sys.exit("%s: origin pivot names no object (pivot = %r)" % (part["name"], part.get("pivot")))
        tilt = Matrix.Rotation(math.radians(part.get("tilt_deg", 0.0)), 4, "X")
        at_pivot = pivot.matrix_world.translation.copy()
        if part.get("pivot_floor", False):
            # The pivot's axis at upstream's z = 0: a kicker's stopper placed
            # by its cup, whose own origin lies under the playfield.
            at_pivot.z = 0.0
        obj.data.transform(tilt @ turn @ Matrix.Translation(-at_pivot) @ mw)
    else:
        # Rotation and scale into the mesh; the object's own location becomes
        # the reference `object` keeps.
        obj.data.transform(turn @ mw.to_3x3().to_4x4())
    if mw.to_3x3().determinant() < 0.0:
        # A mirrored object: baked into the mesh, the mirror turns every
        # triangle inside out, which the object's own matrix used to undo.
        obj.data.flip_normals()
    obj.matrix_world = Matrix.Identity(4)
    coords = [v.co for v in obj.data.vertices]
    lo = Vector(tuple(min(c[i] for c in coords) for i in range(3)))
    hi = Vector(tuple(max(c[i] for c in coords) for i in range(3)))
    if origin_mode == "base":
        at = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))
    elif origin_mode == "top":
        at = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, hi.z))
    elif origin_mode in ("object", "pivot"):
        at = Vector((0.0, 0.0, 0.0))
    elif origin_mode == "middle":
        # The middle of the box round the mesh, or round what one role wears:
        # a target's plate rides a frame whose origin is its collider's middle.
        role = part.get("middle_of")
        names = [s.material.name if s.material else "" for s in obj.material_slots]
        if role is not None and role not in names:
            sys.exit("%s: middle_of %r is none of its roles %s" % (part["name"], role, names))
        picked = {v for p in obj.data.polygons
                  if role is None or names[p.material_index] == role for v in p.vertices}
        pts = [obj.data.vertices[i].co for i in picked]
        at = Vector(tuple((min(c[i] for c in pts) + max(c[i] for c in pts)) / 2 for i in range(3)))
    elif origin_mode == "axis":
        # The object's own axis, at upstream's z = 0: parts of one assembly
        # (a bumper's body, ring, skirt and cap) keep their heights.
        at = Vector((0.0, 0.0, -floor))
    else:
        sys.exit("%s: origin %r is none of base, top, object, axis, pivot, middle" % (part["name"], origin_mode))
    offset = Vector(part.get("offset_mm", (0.0, 0.0, 0.0))) / 1000.0
    obj.data.transform(Matrix.Translation(offset - at))
    if part.get("mirror_x", False):
        # The other hand: mirrored across its own axis, its faces turned back
        # out, as a mirror turns them in.
        me = obj.data
        # flip_normals reorders each face's corners and leaves the custom
        # normals where they were, each on another corner: kept by (face,
        # vertex), mirrored, and set back after it.
        kept = None
        if me.has_custom_normals:
            kept = {}
            for poly in me.polygons:
                for li in poly.loop_indices:
                    n = me.corner_normals[li].vector
                    kept[(poly.index, me.loops[li].vertex_index)] = (-n.x, n.y, n.z)
        me.transform(Matrix.Scale(-1.0, 4, Vector((1.0, 0.0, 0.0))))
        me.flip_normals()
        if kept is not None:
            normals = [None] * len(me.loops)
            for poly in me.polygons:
                for li in poly.loop_indices:
                    normals[li] = kept[(poly.index, me.loops[li].vertex_index)]
            me.normals_split_custom_set(normals)
        lo, hi = Vector((-hi.x, lo.y, lo.z)), Vector((-lo.x, hi.y, hi.z))
    # Larger than upstream drew it, about where it now stands: a scoop a ball
    # does not fit under.
    scale = float(part.get("scale", 1.0))
    if scale != 1.0:
        obj.data.transform(Matrix.Scale(scale, 4))
    # How high above upstream's z = 0 the origin ends up (pivot: the pivot's).
    rise = (at.z - offset.z + (0.0 if origin_mode == "pivot" else floor))
    return (lo - at + offset) * scale, (hi - at + offset) * scale, rise


def outward(obj):
    """Turn right side out every closed piece upstream drew inside out (a
    gate flap's axle, a spinner's plate): Cycles draws both sides of a face,
    Neopin only its front, and such a piece showed its far inside. A piece
    is inside out when its volume comes out negative, unless it lies inside
    another piece: a hollow's wall faces in. Custom normals are turned with
    their faces. Returns how many pieces were turned."""
    me = obj.data
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.faces.ensure_lookup_table()
    pieces, seen = [], set()
    for face in bm.faces:
        if face.index in seen:
            continue
        piece, todo = [], [face]
        seen.add(face.index)
        while todo:
            f = todo.pop()
            piece.append(f)
            for e in f.edges:
                for g in e.link_faces:
                    if g.index not in seen:
                        seen.add(g.index)
                        todo.append(g)
        pieces.append(piece)

    def closed(piece):
        return all(len(e.link_faces) == 2 for f in piece for e in f.edges)

    def volume(piece):
        v = 0.0
        for f in piece:
            a = f.verts[0].co
            for b, c in zip(f.verts[1:-1], f.verts[2:]):
                v += a.dot(b.co.cross(c.co)) / 6.0
        return v

    # Against its area: a flat sheet with two sides in one place (a
    # spotlight mount's, 0.0005) has no inside to face; the thinnest solid
    # turned so far, a Capcom spinner's plate, is 0.020.
    def flat(piece):
        return -volume(piece) < 0.005 * sum(f.calc_area() for f in piece) ** 1.5

    turned = [p for p in pieces if closed(p) and volume(p) < 0.0 and not flat(p)]
    if not turned:
        bm.free()
        return 0
    flip = []
    for piece in turned:
        mine = {f.index for f in piece}
        coords, polys = [], []
        for f in bm.faces:
            if f.index not in mine:
                polys.append(list(range(len(coords), len(coords) + len(f.verts))))
                coords.extend(v.co.copy() for v in f.verts)
        tree = BVHTree.FromPolygons(coords, polys) if polys else None
        # Inside another piece when a ray from it crosses the rest an odd
        # number of times.
        crossings = 0
        if tree is not None:
            at, ray = piece[0].calc_center_median(), Vector((0.31, 0.47, 0.83)).normalized()
            while True:
                hit = tree.ray_cast(at, ray)
                if hit[0] is None:
                    break
                crossings += 1
                at = hit[0] + ray * 1e-7
        if crossings % 2 == 0:
            flip.append(piece)
    flip_ids = {f.index for piece in flip for f in piece}
    kept = None
    if me.has_custom_normals:
        kept = {}
        for poly in me.polygons:
            sign = -1.0 if poly.index in flip_ids else 1.0
            for li in poly.loop_indices:
                kept[(poly.index, me.loops[li].vertex_index)] = tuple(sign * c for c in me.corner_normals[li].vector)
    bmesh.ops.reverse_faces(bm, faces=[f for piece in flip for f in piece])
    bm.to_mesh(me)
    bm.free()
    if kept is not None:
        normals = [None] * len(me.loops)
        for poly in me.polygons:
            for li in poly.loop_indices:
                normals[li] = kept[(poly.index, me.loops[li].vertex_index)]
        me.normals_split_custom_set(normals)
    me.update()
    return len(flip)


def bake(obj):
    """Apply the object's modifiers (the budget's decimate) into its mesh, as
    the render applies them; nothing to do without any."""
    if not obj.modifiers:
        return
    dg = bpy.context.evaluated_depsgraph_get()
    baked = bpy.data.meshes.new_from_object(obj.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    obj.modifiers.clear()
    old, obj.data = obj.data, baked
    bpy.data.meshes.remove(old)


def mend_normals(obj):
    """Give a corner whose normal comes out zero its own face's normal, and
    say how many did. A collapse folds a thin piece flat onto itself, two
    faces back to back or a fin turned over, and a smooth corner there
    averages normals that cancel: a zero the renderer normalises into NaN,
    which its glow spreads over the whole picture. Every other corner keeps
    the normal it had, and a model without such a corner is not touched."""
    ev = obj.evaluated_get(deps())
    me = ev.to_mesh()
    flat = any(c.vector.length < 1e-6 for c in me.corner_normals)
    ev.to_mesh_clear()
    if not flat:
        return 0
    bake(obj)
    me = obj.data
    normals = [c.vector.copy() for c in me.corner_normals]
    mended = 0
    for poly in me.polygons:
        for li in poly.loop_indices:
            if normals[li].length < 1e-6:
                normals[li] = poly.normal.copy()
                mended += 1
    me.normals_split_custom_set([tuple(n) for n in normals])
    return mended


def keep_whole(obj, mod, roles):
    """Leave what `roles` wear above the origin out of the budget's collapse,
    so the rest is cut instead: for a part set into the playfield, the little
    of it that shows above it. A collapse weighs a shape by how far it moves,
    and a bulb's rim tops out in a ring 0.2 mm wide that moves no farther than
    that when it goes, though it is the edge that catches the light; with it
    gone, what was left of the rim showed in teeth."""
    names = [s.material.name if s.material else "" for s in obj.material_slots]
    missing = set(roles) - set(names)
    if missing:
        sys.exit("%s: keep_above %s are none of its roles %s" % (obj.name, sorted(missing), names))
    me = obj.data
    kept = {i for p in me.polygons if names[p.material_index] in roles
            and min(me.vertices[i].co.z for i in p.vertices) > -0.0005 for i in p.vertices}
    group = obj.vertex_groups.new(name="vpp kept")
    group.add(sorted(kept), 1.0, "REPLACE")
    # Inverted, a vertex of weight one is never collapsed; a lighter weight
    # was tried, and spared nothing.
    mod.vertex_group = group.name
    mod.invert_vertex_group = True


def face_normals(obj, cut_from):
    """Shade the decimated `obj` by its own faces, `cut_from` being the mesh
    it was cut from: each corner's normal weighted by the area of the faces
    round it, and sharp at an edge whose faces meet at over 30 degrees (the
    least a bevel takes by Blender's default) of which one at least is flat in
    `cut_from`.

    Upstream draws such an edge as a bevel, a strip of narrow faces turning
    from one side to the other; the collapse takes the strip down to one
    corner whose normal is the average of both sides, and a large flat face
    reaching that corner shades as if it bulged: a polished face reflecting in
    waves. A face is flat where `cut_from` under it, at its middle and halfway
    to each of its corners, faces within 10 degrees one way. A round surface
    the collapse cut into a few wide faces turns under each of them, and stays
    smooth across them."""
    bake(obj)
    if obj.data.has_custom_normals:
        bpy.context.view_layer.objects.active = obj
        bpy.ops.mesh.customdata_custom_splitnormals_clear()
    cut_from.calc_loop_triangles()
    tree = BVHTree.FromPolygons([v.co.copy() for v in cut_from.vertices],
                                [list(t.vertices) for t in cut_from.loop_triangles])
    me = obj.data
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.normal_update()
    # A face the collapse turned over: `cut_from` has a surface within 0.3 mm
    # of its middle facing the other way and none facing its way. Drawn from
    # its back, a fold in a narrow strip (a bulb's rim) showed the inside, in
    # teeth. Turned back; the other side of a thin sheet faces its own way.
    turned = []
    for face in bm.faces:
        near = tree.find_nearest_range(face.calc_center_median(), 0.0003)
        if near and not any(n.dot(face.normal) > 0.5 for _, n, _, _ in near) \
                and any(n.dot(face.normal) < -0.5 for _, n, _, _ in near):
            turned.append(face)
    if turned:
        bmesh.ops.reverse_faces(bm, faces=turned)
        bm.normal_update()
    bm.faces.index_update()
    flat = {}

    def is_flat(face):
        if face.index not in flat:
            middle = face.calc_center_median()
            seen = []
            for at in [middle] + [(middle + v.co) / 2.0 for v in face.verts]:
                hit = tree.find_nearest(at)
                if hit[0] is not None and hit[1].dot(face.normal) > 0.0:
                    seen.append(hit[1])
            flat[face.index] = len(seen) > 1 and all(n.angle(seen[0], 0.0) < math.radians(10.0) for n in seen)
        return flat[face.index]

    for edge in bm.edges:
        if len(edge.link_faces) != 2:
            continue
        f, g = edge.link_faces
        if f.normal.angle(g.normal, 0.0) > math.radians(30.0) and (is_flat(f) or is_flat(g)):
            edge.smooth = False
    for face in bm.faces:
        face.smooth = True
    bm.to_mesh(me)
    bm.free()
    mod = obj.modifiers.new("vpp normals", "WEIGHTED_NORMAL")
    mod.mode = "FACE_AREA"
    mod.keep_sharp = True
    bake(obj)
    return len(turned)


def departure(obj):
    """How far the budget's decimate moved the model, mm, by role: the
    farthest a point of the mesh before it lies from the same role's faces
    after it (an outline eaten away) or one after from those before (a corner
    pushed out), each triangle's corners and middle asked: in triangles, as
    the export writes them, since the middle of a face with a hole in it lies
    in the hole. A role the collapse left no face of is None."""
    def by_role(me):
        coords = [v.co.copy() for v in me.vertices]
        me.calc_loop_triangles()
        faces = {}
        for tri in me.loop_triangles:
            faces.setdefault(me.polygons[tri.polygon_index].material_index, []).append(list(tri.vertices))
        return coords, faces

    def farthest(coords, polys, tree):
        far = 0.0
        for poly in polys:
            pts = [coords[i] for i in poly]
            for p in pts + [sum(pts, Vector()) / len(pts)]:
                far = max(far, (tree.find_nearest(p)[0] - p).length)
        return far

    before_coords, before = by_role(obj.data)
    ev = obj.evaluated_get(deps())
    me = ev.to_mesh()
    after_coords, after = by_role(me)
    ev.to_mesh_clear()
    names = [s.material.name if s.material else "" for s in obj.material_slots]
    out = {}
    for index, polys in sorted(before.items()):
        role = names[index] if index < len(names) else str(index)
        if index not in after:
            out[role] = None
            continue
        far = max(farthest(before_coords, polys, BVHTree.FromPolygons(after_coords, after[index])),
                  farthest(after_coords, after[index], BVHTree.FromPolygons(before_coords, polys)))
        out[role] = round(far * 1000.0, 3)
    return out


def blend_order(obj):
    """Order the triangles for a see-through part, which Neopin composites in
    triangle order within one model: what lies inside first — a face looking
    at another part of the model, the wall of a hole, the underside of a lens
    over its well — then the outer skin; within each, what faces down or
    sideways first, then what faces up, each lowest first, so the outer top is
    drawn last, over the rest. Inside or out is asked of the model, not of a
    view: a ray along the face's normal that meets the model again. Sorted by
    height alone, a hole's wall drew over the skin in front of it, in
    triangles.

    The modifiers (the budget's decimate) are applied first: the order is the
    final mesh's."""
    bake(obj)
    mesh = obj.data
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bm.normal_update()
    bm.faces.index_update()
    tree = BVHTree.FromBMesh(bm)
    hit = set()
    for face in bm.faces:
        start = face.calc_center_median() + face.normal * 1e-5
        if tree.ray_cast(start, face.normal)[0] is not None:
            hit.add(face.index)
    # One answer for a whole smooth surface, by most of its faces: asked face
    # by face, the two triangles of one quad of a hole's wall could answer
    # apart, a ray from one grazing what the other's missed, and the wall
    # drew in teeth over what lay behind it.
    inside = set()
    seen = set()
    for face in bm.faces:
        if face.index in seen:
            continue
        surface, todo = [], [face]
        seen.add(face.index)
        while todo:
            f = todo.pop()
            surface.append(f)
            for e in f.edges:
                for g in e.link_faces:
                    if g.index not in seen and f.normal.angle(g.normal, 0.0) < math.radians(30.0):
                        seen.add(g.index)
                        todo.append(g)
        if 2 * sum(1 for f in surface if f.index in hit) > len(surface):
            inside.update(f.index for f in surface)
    # One number, as bmesh asks: facing up adds a metre, more than any part is
    # tall, and the outer skin two.
    bm.faces.sort(key=lambda f: (0.0 if f.index in inside else 2.0) + (1.0 if f.normal.z > 0.3 else 0.0)
                  + f.calc_center_median().z)
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()


def simplify(points, tolerance):
    """Ramer-Douglas-Peucker on an open run of points."""
    if len(points) < 3:
        return points
    (ax, ay), (bx, by) = points[0], points[-1]
    dx, dy = bx - ax, by - ay
    length = math.hypot(dx, dy) or 1e-9
    far, index = 0.0, 0
    for i, (px, py) in enumerate(points[1:-1], 1):
        d = abs(dy * px - dx * py + bx * ay - by * ax) / length
        if d > far:
            far, index = d, i
    if far <= tolerance:
        return [points[0], points[-1]]
    return simplify(points[:index + 1], tolerance)[:-1] + simplify(points[index:], tolerance)


def split_top(obj, spec):
    """Part the top of what `spec["role"]` wears from the rest of it, which
    becomes `spec["under"]`, turned inside out if `spec["flip"]`: an insert's
    lens is a flat top the eye looks through and a moulded underside that
    throws its lamp's light, and Neopin lets light through a surface only
    from behind it (`backlight`), so the underside faces up, toward the eye,
    with its lamp below it. Returns how deep the role reached, m."""
    names = [s.material.name if s.material else "" for s in obj.material_slots]
    role, under = spec["role"], spec["under"]
    if role not in names:
        sys.exit("%s: split_top %r is none of its roles %s" % (obj.name, role, names))
    mat = bpy.data.materials.get(under) or bpy.data.materials.new(under)
    obj.data.materials.append(mat)
    under_index = len(obj.data.materials) - 1
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    mine = [f for f in bm.faces if names[f.material_index] == role]
    # Outward first: upstream's oval has part of its underside turned in,
    # which the flip below would then hide from the eye.
    bmesh.ops.recalc_face_normals(bm, faces=mine)
    bm.normal_update()
    # An open lens has no outside to find: then its highest face says which
    # way is out.
    if max(mine, key=lambda f: f.calc_center_median().z).normal.z < 0.0:
        bmesh.ops.reverse_faces(bm, faces=mine)
        bm.normal_update()
    top = max(v.co.z for f in mine for v in f.verts)
    floor = min(v.co.z for f in mine for v in f.verts)
    tops = [f for f in mine if f.normal.z > 0.5 and all(v.co.z > top - 0.0005 for v in f.verts)]
    rest = [f for f in mine if f not in set(tops)]
    # The rim: the lens's own sides, standing on its outline, a fifth of a
    # millimetre inside the wall of its hole, which it fought.
    inside = set(tops)
    rim_edges = [e for f in tops for e in f.edges if sum(1 for g in e.link_faces if g in inside) == 1]
    segments = [(e.verts[0].co.xy.copy(), e.verts[1].co.xy.copy()) for e in rim_edges]

    def near_rim(p, reach=0.0004):
        for a, b in segments:
            ab = b - a
            t = 0.0 if ab.length_squared == 0 else max(0.0, min(1.0, (p - a).dot(ab) / ab.length_squared))
            if (a + ab * t - p).length < reach:
                return True
        return False

    clear = spec.get("clear")
    if clear:
        # What `clear` wears standing beside the lens, on its outline above its
        # underside: the hole's wall behind the lens's own edge, a fifth of a
        # millimetre off it, which fought it. The lens's edge is kept whole:
        # on a starburst it is its rays' ends, and taking it opened the rim.
        if clear not in names:
            sys.exit("%s: clear %r is none of its roles %s" % (obj.name, clear, names))
        beside = [f for f in bm.faces if names[f.material_index] == clear and abs(f.normal.z) < 0.3
                  and all(v.co.z > floor + 0.00005 and near_rim(v.co.xy) for v in f.verts)]
        if beside:
            bmesh.ops.delete(bm, geom=beside, context="FACES")
    sink = spec.get("sink")
    if sink:
        # What `sink` wears lying flat where the lens's underside lies (the
        # ledge an insert's lens sits on) goes a tenth of a millimetre down:
        # two surfaces in one place fought.
        if sink not in names:
            sys.exit("%s: sink %r is none of its roles %s" % (obj.name, sink, names))
        levels = {round(v.co.z, 5) for f in rest if abs(f.normal.z) > 0.9 for v in f.verts}
        ledge = {v for f in bm.faces if names[f.material_index] == sink and abs(f.normal.z) > 0.9
                 and all(any(abs(v.co.z - z) < 0.00005 for z in levels) for v in f.verts) for v in f.verts}
        for v in ledge:
            v.co.z -= 0.0001
    for f in rest:
        f.material_index = under_index
    if spec.get("flip", False):
        # What already faces up under the top (a step in the moulding) faces
        # the eye as it is; turned, it would face away and open a hole.
        bmesh.ops.reverse_faces(bm, faces=[f for f in rest if f.normal.z <= 0.2])
    if spec.get("top_uv", False):
        # The top's picture coordinates: one picture over it, square on its
        # longer side and centred, as Neopin fits a drawn lens's picture —
        # what a print laid on the lens's slot is drawn by.
        uv = bm.loops.layers.uv.get(obj.data.uv_layers.active_render.name) \
            if obj.data.uv_layers.active_render else bm.loops.layers.uv.new("UVMap")
        xs = [v.co.x for f in tops for v in f.verts]
        ys = [v.co.y for f in tops for v in f.verts]
        cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
        span = max(max(xs) - min(xs), max(ys) - min(ys)) or 1.0
        for f in tops:
            for loop in f.loops:
                loop[uv].uv = (0.5 + (loop.vert.co.x - cx) / span, 0.5 + (loop.vert.co.y - cy) / span)
    bm.to_mesh(obj.data)
    bm.free()
    if obj.data.has_custom_normals:
        # Custom normals do not turn with the faces: dropped, as the flip
        # would otherwise light the underside from the wrong side.
        bpy.context.view_layer.objects.active = obj
        bpy.ops.mesh.customdata_custom_splitnormals_clear()
    obj.data.update()
    return floor


def outline(obj, role, tolerance_mm=0.1):
    """The outline of the top of what `role` wears, in Neopin's frame (y
    mirrored, as the export mirrors it), mm: an insert's lens, which is the
    hole Neopin cuts for it. The loop round the most area, simplified."""
    names = [s.material.name if s.material else "" for s in obj.material_slots]
    if role not in names:
        sys.exit("%s: outline_of %r is none of its roles %s" % (obj.name, role, names))
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bm.normal_update()
    mine = [f for f in bm.faces if names[f.material_index] == role]
    top = max(v.co.z for f in mine for v in f.verts)
    faces = {f for f in mine if f.normal.z > 0.5 and all(v.co.z > top - 0.0005 for v in f.verts)}
    # In the mesh's own order: a set of edges iterates as they lie in memory,
    # and the loop would start, and be simplified, elsewhere each run.
    bm.edges.index_update()
    edges = sorted((e for e in {e for f in faces for e in f.edges} if sum(1 for f in e.link_faces if f in faces) == 1),
                   key=lambda e: e.index)
    nexts = {}
    for e in edges:
        a, b = e.verts
        nexts.setdefault(a, []).append(b)
        nexts.setdefault(b, []).append(a)
    loops, seen = [], set()
    for start in nexts:
        if start in seen:
            continue
        loop, prev, cur = [start], None, start
        seen.add(start)
        while True:
            step = [v for v in nexts[cur] if v is not prev]
            if not step or step[0] is start or step[0] in seen:
                break
            prev, cur = cur, step[0]
            seen.add(cur)
            loop.append(cur)
        loops.append([(v.co.x * 1000.0, -v.co.y * 1000.0) for v in loop])
    bm.free()

    def area(pts):
        return abs(sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]))) / 2.0

    best = max(loops, key=area)
    # Closed: split at the point farthest from the first, simplify each half.
    far = max(range(len(best)), key=lambda i: math.dist(best[0], best[i]))
    run = simplify(best[:far + 1], tolerance_mm)[:-1] + simplify(best[far:] + best[:1], tolerance_mm)[:-1]
    return [[round(x, 3), round(y, 3)] for x, y in run]


def convert(part):
    src = bpy.data.objects.get(part["object"])
    if src is None:
        sys.exit("%s: no object %r in %s" % (part["name"], part["object"], bpy.data.filepath))
    obj = as_mesh(src, part["name"], part.get("subsurf"), part.get("node_group"))
    if part.get("join", False) or part.get("join_from_origin", False):
        join(obj, [c for c in src.children_recursive if c.type in ("MESH", "CURVE")],
             part.get("join_from_origin", False))
    if part.get("also"):
        # Objects upstream keeps beside it, not under it: a bat whose rubber
        # is an object of its own.
        others = [bpy.data.objects.get(name) for name in part["also"]]
        if None in others:
            sys.exit("%s: also names no object: %s" % (part["name"], part["also"]))
        join(obj, others)
    for slot_index, slot in enumerate(src.material_slots):
        if slot_index < len(obj.material_slots) and slot.link == "OBJECT":
            obj.material_slots[slot_index].material = slot.material
    worn = [s.material.name if s.material else None for s in obj.material_slots]
    if part.get("drop"):
        drop(obj, set(part["drop"]))
    if part.get("collision") == "self":
        # What the ball meets has to be closed: a mirror's seam upstream left
        # doubled corners there, which a weld of a hundredth of a millimetre
        # joins.
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.00001)
        bm.to_mesh(obj.data)
        bm.free()
        obj.data.update()
    roles(obj, part.get("slots", {}))
    lo, hi, rise = place(obj, part)
    turned = outward(obj)
    floor = split_top(obj, part["split_top"]) if "split_top" in part else None
    lens = outline(obj, part["outline_of"]) if "outline_of" in part else None

    before = triangles(obj)
    # The smallest that applies: the part's own, its kind's, the profile's.
    limit = min(part.get("tris", budget), kind_budget.get(part.get("kind"), budget), budget)
    if before > limit:
        mod = obj.modifiers.new("vpp budget", "DECIMATE")
        mod.decimate_type = "COLLAPSE"
        if part.get("keep_above"):
            keep_whole(obj, mod, part["keep_above"])
        mod.use_collapse_triangulate = True
        mod.ratio = limit / before
        # Collapse lands near the ratio, not on it: step down until it fits.
        while triangles(obj) > limit and mod.ratio > 0.01:
            mod.ratio *= 0.97
    after = triangles(obj)
    departs = departure(obj) if obj.modifiers else {}
    folds = 0
    if obj.modifiers:
        cut_from = obj.data.copy()
        folds = face_normals(obj, cut_from)
        bpy.data.meshes.remove(cut_from)
    if "smooth_deg" in part:
        # Smooth between faces meeting flatter than this, sharp beyond it:
        # upstream draws its hardware flat and smooths it with a normal map
        # this library does not take.
        bake(obj)
        if obj.data.has_custom_normals:
            bpy.context.view_layer.objects.active = obj
            bpy.ops.mesh.customdata_custom_splitnormals_clear()
        obj.data.shade_smooth()
        obj.data.set_sharp_from_angle(angle=math.radians(part["smooth_deg"]))
    if part.get("blend_order", False):
        blend_order(obj)
    # Last, on the mesh as it is exported: what came before may fold it.
    mended = mend_normals(obj)

    # The build directory starts empty each run (convert.ps1), so what is new
    # after the export is exactly what this part wrote.
    existing = set(os.listdir(out_dir))
    export.export(obj.name, os.path.join(out_dir, part["name"] + ".ron"))
    written = sorted(set(os.listdir(out_dir)) - existing)
    return {
        "name": part["name"],
        "object": part["object"],
        "tris_before": before,
        "tris": after,
        "limit": limit,
        **({"departs_mm": departs} if departs else {}),
        "size_mm": [round((hi[i] - lo[i]) * 1000.0, 1) for i in range(3)],
        "lo_mm": [round(lo[i] * 1000.0, 1) for i in range(3)],
        "hi_mm": [round(hi[i] * 1000.0, 1) for i in range(3)],
        "origin_z_mm": round(rise * 1000.0, 1),
        "upstream_materials": worn,
        "materials": [s.material.name if s.material else None for s in obj.material_slots],
        "files": written,
        **({"outline_mm": lens} if lens else {}),
        **({"floor_mm": round(floor * 1000.0, 2)} if floor is not None else {}),
        **({"turned_outward": turned} if turned else {}),
        **({"folds_turned_back": folds} if folds else {}),
        **({"normals_mended": mended} if mended else {}),
    }


os.makedirs(out_dir, exist_ok=True)
rows = [convert(p) for p in parts["part"] if mine(p)]
with open(report_path, "a", encoding="utf-8") as f:
    for row in rows:
        f.write(json.dumps(row) + "\n")
print("VPP %s: %d parts" % (os.path.basename(bpy.data.filepath), len(rows)))
