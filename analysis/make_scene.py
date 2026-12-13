"""Runs inside Blender: builds a tiny demo scene with ONE deliberate overlap.
   blender -b --python make_scene.py -- out.blend
A red ball rolls along x through a grey pillar (the overlap, mid-animation); a blue cube sits clear of everything."""
import math
import sys

import bpy

out = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.frame_start, sc.frame_end = 1, 48
sc.render.fps = 24
sc.render.resolution_x, sc.render.resolution_y = 480, 270
sc.render.engine = "CYCLES"
sc.cycles.samples = 16
sc.cycles.device = "CPU"


def mat(name, rgb):
    m = bpy.data.materials.new(name)
    try:
        m.use_nodes = True  # deprecated in 5.x but harmless
    except Exception:
        pass
    n = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    n.inputs["Base Color"].default_value = (*rgb, 1)
    return m


def put(obj, name, m):
    obj.name = name
    obj.data.materials.append(m)
    return obj


bpy.ops.mesh.primitive_plane_add(size=14)
put(bpy.context.object, "Floor", mat("floor", (0.25, 0.25, 0.27)))
bpy.ops.mesh.primitive_cylinder_add(radius=0.4, depth=2.4, location=(0, 0, 1.2))
put(bpy.context.object, "Pillar", mat("pillar", (0.7, 0.7, 0.72)))
bpy.ops.mesh.primitive_cube_add(size=0.9, location=(1.8, -1.6, 0.45))
put(bpy.context.object, "Crate", mat("crate", (0.1, 0.3, 0.9)))
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.5, location=(-3, 0, 0.5))
ball = put(bpy.context.object, "Ball", mat("ball", (0.9, 0.12, 0.08)))
ball.location.x = -3
ball.keyframe_insert("location", frame=1)
ball.location.x = 3
ball.keyframe_insert("location", frame=48)
act = ball.animation_data.action  # constant speed; 5.x actions keep fcurves in channelbags
fcs = [fc for ly in act.layers for st in ly.strips for cb in st.channelbags for fc in cb.fcurves] if hasattr(act, "layers") else act.fcurves
for fc in fcs:
    for k in fc.keyframe_points:
        k.interpolation = "LINEAR"

bpy.ops.object.light_add(type="SUN", location=(2, -3, 6))
bpy.context.object.data.energy = 4
bpy.context.object.rotation_euler = (math.radians(50), 0, math.radians(30))
bpy.ops.object.camera_add(location=(0, -7, 2.6))
cam = bpy.context.object
cam.rotation_euler = (math.radians(75), 0, 0)
sc.camera = cam
w = bpy.data.worlds.new("w")
sc.world = w
try:
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.05, 0.06, 0.08, 1)
except Exception:
    pass
bpy.ops.wm.save_as_mainfile(filepath=out)
print("saved", out)
