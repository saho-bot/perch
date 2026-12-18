import bpy, math, os
from mathutils import Vector
from math import pi, sin, cos

bpy.ops.wm.read_factory_settings(use_empty=True)
ctx = bpy.context
sc = ctx.scene
sc.render.engine = "CYCLES"
sc.cycles.samples = 11
sc.cycles.max_bounces = 3
sc.cycles.use_denoising = False
sc.render.film_transparent = True
sc.render.use_persistent_data = True
sc.render.resolution_x = sc.render.resolution_y = 680
sc.render.resolution_percentage = 100
sc.render.fps = 30
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Medium High Contrast"
sc.world = bpy.data.worlds.new("Periwinkle")
sc.world.color = (0.26, 0.29, 0.49)
sc.frame_start = 1
sc.frame_end = 110
bpy.ops.object.empty_add(type="PLAIN_AXES")
body = ctx.object
body.name = "Perch / flight control"


def mat(name, color, r=0.28, metal=0.04):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    node = m.node_tree.nodes.get("Principled BSDF")
    node.inputs["Base Color"].default_value = (*color, 1)
    node.inputs["Roughness"].default_value = r
    node.inputs["Metallic"].default_value = metal
    return m


ink = mat("Midnight lacquer", (0.006, 0.011, 0.056), 0.325, 0.22)
wing = mat("Indigo", (0.028, 0.065, 0.38), 0.31, 0.13)
eye = mat("Milk glass", (0.93, 0.97, 1), 0.16)
gold = mat("Tangerine", (1, 0.31, 0.006), 0.235, 0.09)


def form(n, l, s, m, cone=False):
    if cone:
        bpy.ops.mesh.primitive_cone_add(
            vertices=64, radius1=1, radius2=0.02, depth=2, location=l
        )
    else:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=48, location=l)
    o = ctx.object
    o.parent = body
    o.scale = s
    o.name = n
    o.data.materials.append(m)
    if cone:
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        mod = o.modifiers.new("Soft nose", "BEVEL")
        mod.width = 0.055
        mod.segments = 5
    bpy.ops.object.shade_smooth()
    return o


form("Round", (0, 0, 0), (0.98, 0.87, 1.01), ink)
bill = form("Beak", (1.02, 0, 0.225), (0.245, 0.27, 0.39), gold, True)
bill.rotation_euler[1] = 1.61
tail = form("Tail", (-0.95, 0, -0.535), (0.43, 0.23, 0.89), ink, True)
tail.rotation_euler[1] = -2.13
for side in [-1, 1]:
    e = form("Eye", (0.55, side * 0.629, 0.389), (0.13, 0.11, 0.13), eye)
    for k, f in [
        (1, 1),
        (9, 1),
        (11, 0.05),
        (13, 1),
        (60, 1),
        (62, 0.055),
        (64, 1),
        (110, 1),
    ]:
        e.scale.z = 0.13 * f
        e.keyframe_insert(data_path="scale", frame=k)
    bpy.ops.object.empty_add(location=(-0.19, side * 0.73, -0.12))
    hinge = ctx.object
    hinge.parent = body
    hinge.name = "Wing hinge"
    w = form("Wing", (-0.30, side * 0.054, 0), (0.555, 0.15, 0.318), wing)
    w.parent = hinge
    for i in range(1, 111):
        p = min(1, (i - 1) / 10, (110 - i) / 13)
        hinge.rotation_euler = (
            0,
            0.22 + p * (0.5 + 0.76 * sin(i * 0.42)),
            side * (-0.16 - 0.39 * p),
        )
        hinge.keyframe_insert(data_path="rotation_euler", frame=i)
for k, a, b, c in [
    (1, 0, 0, 0),
    (15, 8, 16, -21),
    (31, -12, -19, -78),
    (51, 8, 8, -235),
    (70, 8, -15, -343),
    (83, 0, 4, -362),
    (94, 0, -9, -376),
    (110, 0, 0, -360),
]:
    body.rotation_euler = [x * pi / 180 for x in (a, b, c)]
    body.keyframe_insert(data_path="rotation_euler", frame=k)


def light(name, pos, col, power, size):
    bpy.ops.object.light_add(type="AREA", location=pos)
    o = ctx.object
    o.name = name
    o.rotation_euler = (-o.location).to_track_quat("-Z", "Y").to_euler()
    o.data.energy = power
    o.data.color = col
    o.data.shape = "DISK"
    o.data.size = size


light("Softbox", (-3, -5, 6), (1, 0.9, 0.78), 680, 4.5)
light("Blue rim", (-3, 2, 2), (0.39, 0.57, 1), 850, 3.2)
light("Edge", (3, 3, 4), (1, 0.96, 1), 800, 2.5)
light("Bounce", (3, -3, -2), (0.56, 0.69, 1), 150, 3)
bpy.ops.object.camera_add(location=(0, -8, 0.62))
cam = ctx.object
cam.rotation_euler = (-cam.location).to_track_quat("-Z", "Y").to_euler()
cam.data.type = "ORTHO"
cam.data.ortho_scale = 3.96
sc.camera = cam
sc.render.filepath = "//flight/bird"
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath("Perch-Flight.blend"))
bpy.ops.render.render(animation=True)
