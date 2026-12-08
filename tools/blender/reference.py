"""Render upstream parts as upstream draws them, to hold a Neopin still against.

    blender -b --disable-autoexec <file.blend> --python tools/blender/reference.py -- \\
        <out.png> <spacing mm> <object> [<object> ...]

Spacing 0 stands them on one axis, at the heights they have in the file: one
assembly (a bumper's base, ring, skirt and cap). Otherwise the named objects are lined up along X,
`spacing` apart, standing on a flat
wooden-brown floor, lit by a soft sky and one sun, and seen from in front and
above — roughly the angle a player has. Cycles, few samples, denoised: a
reference for shape and material, not a beauty shot. Nothing is saved.
"""
import math
import sys

import bpy
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:]
out, spacing, names = args[0], float(args[1]) / 1000.0, args[2:]

scene = bpy.context.scene
keep = [bpy.data.objects[n] for n in names]
for obj in list(scene.objects):
    if obj not in keep:
        obj.hide_render = True

if spacing > 0.0:
    for i, obj in enumerate(keep):
        obj.hide_render = False
        corners = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
        lo = Vector([min(c[k] for c in corners) for k in range(3)])
        hi = Vector([max(c[k] for c in corners) for k in range(3)])
        obj.parent = None
        obj.location += Vector((i * spacing - (lo.x + hi.x) / 2, -(lo.y + hi.y) / 2, -lo.z))
    width = (len(keep) - 1) * spacing
else:
    # Spacing 0: one assembly. Every object's own axis goes to the middle and
    # upstream's own z = 0 stays the floor, so parts lying apart in the file
    # stand together as they would on a playfield.
    for obj in keep:
        obj.hide_render = False
        obj.parent = None
        m = obj.matrix_world.copy()
        m.translation.x, m.translation.y = 0.0, 0.0
        obj.matrix_world = m
    spacing, width = 0.1, 0.0

floor_mesh = bpy.data.meshes.new("vpp floor")
floor_mesh.from_pydata([(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [], [(0, 1, 2, 3)])
floor = bpy.data.objects.new("vpp floor", floor_mesh)
scene.collection.objects.link(floor)
wood = bpy.data.materials.new("vpp floor")
wood.use_nodes = True
bsdf = wood.node_tree.nodes["Principled BSDF"]
bsdf.inputs["Base Color"].default_value = (0.42, 0.2, 0.07, 1.0)
bsdf.inputs["Roughness"].default_value = 0.35
floor_mesh.materials.append(wood)

sun = bpy.data.objects.new("vpp sun", bpy.data.lights.new("vpp sun", "SUN"))
sun.data.energy = 3.0
sun.rotation_euler = (math.radians(40), 0, math.radians(30))
scene.collection.objects.link(sun)
world = bpy.data.worlds.new("vpp sky")
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.6, 0.65, 0.75, 1.0)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.8
scene.world = world

cam = bpy.data.objects.new("vpp camera", bpy.data.cameras.new("vpp camera"))
cam.data.lens = 50
scene.collection.objects.link(cam)
middle = Vector((width / 2, 0, 0.012))
span = width + 2 * spacing
cam.location = middle + Vector((0, -max(0.12, span * 1.5), max(0.07, span * 0.6)))
cam.rotation_euler = (middle - cam.location).to_track_quat("-Z", "Y").to_euler()
scene.camera = cam

scene.render.engine = "CYCLES"
scene.cycles.samples = 64
scene.cycles.use_denoising = True
scene.render.resolution_x, scene.render.resolution_y = 1600, 700
scene.render.image_settings.file_format = "PNG"
scene.render.filepath = out
bpy.ops.render.render(write_still=True)
print("REFERENCE", out)
