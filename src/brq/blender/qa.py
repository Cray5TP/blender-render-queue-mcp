"""Runs inside Blender: blender -b file.blend --python qa.py -- --out DIR [--step 0.25] [--ignore floor ground]
Samples frames every --step seconds and reports mesh pairs whose BVH trees intersect (parent/child pairs skipped).
Read-only: the scene is not modified. Writes DIR/report.json = {ok, overlaps:[{a,b,frames}]}."""
import argparse
import json
import os
import sys

import bpy
from mathutils.bvhtree import BVHTree


def world_tree(o, dg):
    """BVH in WORLD space. BVHTree.FromObject is local space, so every pair at the origin would 'overlap'."""
    eo = o.evaluated_get(dg)
    me = eo.to_mesh()
    me.transform(o.matrix_world)
    me.calc_loop_triangles()
    tree = BVHTree.FromPolygons([v.co.copy() for v in me.vertices], [t.vertices[:] for t in me.loop_triangles], all_triangles=True)
    eo.to_mesh_clear()
    return tree


ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True)
ap.add_argument("--step", type=float, default=0.25)
ap.add_argument("--ignore", nargs="*", default=[])
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])

sc = bpy.context.scene
fps = sc.render.fps / sc.render.fps_base
step = max(1, round(a.step * fps))
meshes = [o for o in sc.objects if o.type == "MESH" and not o.hide_render and not any(s in o.name for s in a.ignore)]
hits = {}
for f in sorted(set(list(range(sc.frame_start, sc.frame_end + 1, step)) + [sc.frame_end])):
    sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    trees = {o.name: world_tree(o, dg) for o in meshes}
    for i, x in enumerate(meshes):
        for y in meshes[i + 1:]:
            if x.parent is y or y.parent is x:
                continue
            if trees[x.name].overlap(trees[y.name]):
                hits.setdefault((x.name, y.name), []).append(f)
ov = [dict(a=x, b=y, frames=fs) for (x, y), fs in hits.items()]
os.makedirs(a.out, exist_ok=True)
with open(os.path.join(a.out, "report.json"), "w", encoding="utf-8") as fh:
    json.dump(dict(ok=not ov, objects=len(meshes), overlaps=ov), fh, indent=1)
