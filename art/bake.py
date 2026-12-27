"""Builds the whole house, lights it with Cycles and bakes the result to one
texture per room, so the game only has to show finished pictures on simple
geometry.

    python art/bake.py [texture size] [samples] [room,room,...]
"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from PIL import Image

import common
import kit
import preview

ROOMS = ["kitchen", "living", "hall", "bathroom", "bedroom", "landing", "shell"]
OUT = os.path.join(HERE, "..", "assets", "house")
# Everywhere the game camera and the close-up camera can look from (x, y, z).
EYES = [(5.6, 3.9, 14.2), (10, 3.9, 14.2), (14.4, 3.9, 14.2), (10, 4.3, 21.5), (5.5, 4.3, 20)]


def build_all():
    kit.reset()
    for r in ROOMS:
        __import__(r).build()
    for level in (0, 1):
        common.fill_light(level)
    kit.area((6, 14, 20), (10, 0, 0), 5200, (14, 6), "#ffd9b0")
    preview.tag_random()
    preview.setup(64)
    preview.camera(10, 3.9, 14.2)


def merge():
    """Applies modifiers and joins parts into one mesh per room and group."""
    groups = {}
    deps = bpy.context.evaluated_depsgraph_get()
    for ob in [o for o in bpy.data.objects if o.type == "MESH"]:
        me = bpy.data.meshes.new_from_object(ob.evaluated_get(deps))
        groups.setdefault((ob["room"], ob["group"]), []).append((me, ob.name))
    for ob in [o for o in bpy.data.objects if o.type == "MESH"]:
        bpy.data.objects.remove(ob)
    merged = {}
    for key, parts in groups.items():
        obs = []
        for me, name in parts:
            ob = bpy.data.objects.new("m", me)
            bpy.context.scene.collection.objects.link(ob)
            obs.append(ob)
        bpy.ops.object.select_all(action="DESELECT")
        for ob in obs:
            ob.select_set(True)
        bpy.context.view_layer.objects.active = obs[0]
        if len(obs) > 1:
            bpy.ops.object.join()
        obs[0].name = "%s:%s" % key
        merged[key] = obs[0]
    return merged


def split_hidden(merged):
    """Moves faces no camera can see into light-blocking leftovers."""
    verts, polys = [], []
    for ob in merged.values():
        base = len(verts)
        verts += [v.co.copy() for v in ob.data.vertices]
        polys += [[base + i for i in p.vertices] for p in ob.data.polygons]
    tree = BVHTree.FromPolygons(verts, polys)
    eyes = [Vector((x, -z, y)) for x, y, z in EYES]
    kept = total = 0
    for key, ob in merged.items():
        me = ob.data
        hidden = []
        for p in me.polygons:
            c = p.center
            seen = False
            close = Vector((c.x, c.y - 4.0, c.z + 0.5))
            pts = [c] + [c.lerp(me.vertices[i].co, 0.92) for i in p.vertices[:8]]
            if p.area > 0.4:
                a = [me.vertices[i].co for i in p.vertices]
                pts += [a[0].lerp(a[2], t).lerp(a[1].lerp(a[-1], t), s) for t in np.linspace(0.05, 0.95, 9) for s in np.linspace(0.05, 0.95, 5)]
            for eye in eyes + [close]:
                if p.normal.dot(eye - c) <= 0:
                    continue
                for q in pts:
                    d = eye - q
                    if tree.ray_cast(q + p.normal * 0.002, d.normalized(), d.length)[0] is None:
                        seen = True
                        break
                if seen:
                    break
            hidden.append(not seen)
        total += len(hidden)
        kept += len(hidden) - sum(hidden)
        if any(hidden):
            rest = ob.copy()
            rest.data = me.copy()
            rest.name = "hidden"
            bpy.context.scene.collection.objects.link(rest)
            for target, drop in ((ob.data, True), (rest.data, False)):
                bm = bmesh.new()
                bm.from_mesh(target)
                bm.faces.ensure_lookup_table()
                bmesh.ops.delete(bm, geom=[f for f in bm.faces if hidden[f.index] == drop], context="FACES")
                bm.to_mesh(target)
                bm.free()
    print("faces kept %d of %d" % (kept, total), flush=True)


def unwrap(obs):
    bpy.ops.object.select_all(action="DESELECT")
    for ob in obs:
        ob.select_set(True)
        uv = ob.data.uv_layers.new(name="bake")
        ob.data.uv_layers.active = uv
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=0.0, area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.average_islands_scale()
    bpy.ops.uv.pack_islands(rotate=True, margin_method="FRACTION", margin=0.0012, shape_method="AABB")
    bpy.ops.object.mode_set(mode="OBJECT")


def bake(obs, size, kind, passes, samples):
    s = bpy.context.scene
    img = bpy.data.images.new("bake", size, size, float_buffer=True, alpha=True)
    for ob in obs:
        for slot in ob.material_slots:
            t = slot.material.node_tree
            node = t.nodes.get("bake_target") or t.nodes.new("ShaderNodeTexImage")
            node.name = "bake_target"
            node.image = img
            t.nodes.active = node
    bpy.ops.object.select_all(action="DESELECT")
    for ob in obs:
        ob.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    s.cycles.samples = samples
    s.render.bake.view_from = "ACTIVE_CAMERA"
    kw = {"pass_filter": passes} if passes else {}
    bpy.ops.object.bake(type=kind, margin=6, margin_type="EXTEND", use_clear=True, **kw)
    out = np.empty(size * size * 4, np.float32)
    img.pixels.foreach_get(out)
    bpy.data.images.remove(img)
    return out.reshape(size, size, 4)[..., :3]


def denoise(a, strength):
    """Smooths light within its own detail: a guided filter on log brightness."""
    from scipy.ndimage import uniform_filter
    x = np.log1p(np.clip(a, 0, 50) * 8)
    guide = x.mean(-1)
    for r in (2, 4):
        m = uniform_filter(guide, 2 * r + 1)
        var = uniform_filter(guide * guide, 2 * r + 1) - m * m
        k = var / (var + strength)
        out = np.empty_like(x)
        for c in range(3):
            mc = uniform_filter(x[..., c], 2 * r + 1)
            cov = uniform_filter(guide * x[..., c], 2 * r + 1) - m * mc
            q = cov / (var + strength)
            b = mc - q * m
            out[..., c] = uniform_filter(q, 2 * r + 1) * guide + uniform_filter(b, 2 * r + 1)
        x, guide = out, out.mean(-1)
    return np.expm1(x) / 8


def export(room, obs, spots):
    for ob in obs:
        name = ob.name.split(":")[1]
        ob.name = name
        at = Vector((0, 0, 0))
        if name in spots:
            s = spots[name]
            at = Vector((s["x"], -s["z"], s["floor"] * common.H))
        ob.data.transform(__import__("mathutils").Matrix.Translation(-at))
        ob.location = at
        ob.data.materials.clear()
        for layer in [u for u in ob.data.uv_layers if u.name != "bake"]:
            ob.data.uv_layers.remove(layer)
    bpy.ops.object.select_all(action="DESELECT")
    for ob in obs:
        ob.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, room + ".glb"), use_selection=True, export_materials="NONE",
                              export_normals=False, export_attributes=False, export_yup=True)


def main():
    size = int(sys.argv[1]) if len(sys.argv) > 1 else 2048
    samples = int(sys.argv[2]) if len(sys.argv) > 2 else 128
    only = sys.argv[3].split(",") if len(sys.argv) > 3 else ROOMS
    os.makedirs(OUT, exist_ok=True)
    import shell
    shell.backdrop(os.path.join(OUT, "backdrop.webp"))
    with open(os.path.join(HERE, "..", "data", "levels", "couch_dweller.json")) as f:
        spots = {s["id"]: s for s in json.load(f)["spots"]}
    t = time.time()
    build_all()
    merged = merge()
    print("merged %.0fs" % (time.time() - t), flush=True)
    split_hidden(merged)
    for room in only:
        obs = [o for k, o in merged.items() if k[0] == room and len(o.data.polygons)]
        tris = sum(len(p.vertices) - 2 for o in obs for p in o.data.polygons)
        unwrap(obs)
        color = bake(obs, size, "DIFFUSE", {"COLOR"}, 4)
        light = denoise(bake(obs, size, "DIFFUSE", {"DIRECT", "INDIRECT"}, samples), 0.02)
        shine = denoise(bake(obs, size, "GLOSSY", {"DIRECT", "INDIRECT", "COLOR"}, max(16, samples // 3)), 0.02)
        emit = bake(obs, size, "EMIT", None, 1)
        x = np.clip((color * light + shine + emit) * 1.25, 0, None)
        # Gentle shoulder, so lamps glow without hard clipped edges.
        x = np.where(x > 0.7, 0.7 + 0.3 * (1 - np.exp(-(x - 0.7) / 0.3)), x)
        srgb = np.where(x <= 0.0031308, x * 12.92, 1.055 * np.maximum(x, 1e-6) ** (1 / 2.4) - 0.055)
        im = Image.fromarray((np.clip(srgb, 0, 1)[::-1] * 255 + 0.5).astype(np.uint8))
        im.save(os.path.join(OUT, room + ".webp"), quality=88, method=6)
        export(room, obs, spots)
        print("%s: %d triangles, %.0fs" % (room, tris, time.time() - t), flush=True)


if __name__ == "__main__":
    main()
