"""Runs inside Blender: blender -b file.blend --python render.py -- --out DIR [--start N --end N --device cpu|gpu --samples N --percent N]
Renders the animation to DIR/f####.png using the scene's own engine and settings unless overridden."""
import argparse
import os
import sys

import bpy

ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True)
ap.add_argument("--start", type=int)
ap.add_argument("--end", type=int)
ap.add_argument("--device", choices=["cpu", "gpu"])
ap.add_argument("--samples", type=int)
ap.add_argument("--percent", type=int)
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])

sc = bpy.context.scene
if a.start is not None:
    sc.frame_start = a.start
if a.end is not None:
    sc.frame_end = a.end
if a.percent:
    sc.render.resolution_percentage = a.percent
if sc.render.engine == "CYCLES":
    if a.samples:
        sc.cycles.samples = a.samples
    if a.device:
        sc.cycles.device = a.device.upper()
sc.render.image_settings.file_format = "PNG"
sc.render.filepath = os.path.join(a.out, "f")
bpy.ops.render.render(animation=True)
