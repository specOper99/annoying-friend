"""Builds the whole house, lights it with Cycles and bakes the result to one
texture per room, so the game only has to show finished pictures on simple
geometry.

    python art/bake.py [house|cabin|camp|gym] [texture size] [samples] [room,room,...]
"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy  # first: it provides the next one
import bmesh
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from PIL import Image

import common
import kit
import preview

# Everywhere the game camera and the close-up camera can look from (x, y, z).
EYES = [(5.6, 3.9, 14.2), (10, 3.9, 14.2), (14.4, 3.9, 14.2), (10, 4.3, 21.5), (5.5, 4.3, 20), (5, 6.9, 16), (8, 5.4, 14.4)]


def build_all(modules):
    kit.reset()
    for r in modules:
        __import__(r).build()
    for level in (0, 1):
        common.fill_light(level)
    common.key_light()
    preview.tag_random()
    preview.setup(64)
    bpy.context.scene.cycles.sample_clamp_indirect = 3.0
    bpy.context.scene.cycles.sample_clamp_direct = 12.0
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
        if key[1].startswith("wheel"):
            continue  # they turn
        me = ob.data
        hidden = []
        for p in me.polygons:
            c = p.center
            seen = False
            if key[1] == "static" and p.area < 0.12 and -0.06 < c.z % common.H - common.H < 0 and abs(p.normal.z) < 0.5 and c.y > -1.49:
                hidden.append(True)  # sides of floorboards, inside the gaps
                continue
            close = Vector((c.x, c.y - 4.0, c.z + 0.5))
            pts = [c] + [c.lerp(me.vertices[i].co, 0.92) for i in p.vertices[:8]]
            if p.area > 0.2:
                a = [me.vertices[i].co for i in p.vertices]
                pts += [a[0].lerp(a[2], t).lerp(a[1].lerp(a[-1], t), s) for t in np.linspace(0.05, 0.95, 9) for s in np.linspace(0.05, 0.95, 5)]
                if len(a) == 4:  # a wall behind furniture may show at its ends alone
                    pts += [a[0].lerp(a[1], t).lerp(a[3].lerp(a[2], t), s) for t in np.linspace(0.02, 0.98, 15) for s in np.linspace(0.03, 0.97, 15)]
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


def unwrap(obs, finer=lambda ob: {"static": 1.0, "sign": 3.0, "ground": 0.6}.get(ob.name.split(":")[-1], 1.4), gap=0.002):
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
    # Props get finer texels than walls and floors.
    bpy.ops.object.mode_set(mode="OBJECT")
    for ob in obs:
        data = ob.data.uv_layers["bake"].data
        co = np.empty(len(data) * 2, np.float32)
        data.foreach_get("uv", co)
        data.foreach_set("uv", co * finer(ob))
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.uv.select_all(action="SELECT")
    # The "fraction" margin lets thin pieces land on top of others; "add" does not.
    bpy.ops.uv.pack_islands(rotate=True, rotate_method="AXIS_ALIGNED", margin_method="ADD", margin=gap, shape_method="AABB")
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
    out = out.reshape(size, size, 4)
    # Fill the unused space with the nearest colour, so nothing dark bleeds
    # into thin pieces when the texture is smoothed or seen from afar.
    from scipy.ndimage import distance_transform_edt
    empty = out[..., 3] < 0.5
    print("  %s: %.0f%% of the sheet used" % (kind, 100 - 100 * empty.mean()), flush=True)
    if empty.all() or not empty.any():
        return out[..., :3]
    near = distance_transform_edt(empty, return_distances=False, return_indices=True)
    return out[near[0], near[1], :3]


def denoise(a, size):
    """Cleans up baked light with the Open Image Denoise library that ships
    inside Blender, then scales it up to the full texture size."""
    import ctypes as C
    import glob
    from scipy.ndimage import zoom
    a = np.ascontiguousarray(np.clip(np.nan_to_num(a, nan=0.0, posinf=20.0, neginf=0.0), 0, 20), np.float32)
    out = np.zeros_like(a)
    n = len(a)
    lib = C.CDLL(next(f for d in sys.path for f in glob.glob(os.path.join(d, "bpy", "lib", "libOpenImageDenoise.so*"))))
    ptr, size_t = C.c_void_p, C.c_size_t
    lib.oidnNewDevice.restype = lib.oidnNewFilter.restype = ptr
    lib.oidnNewDevice.argtypes = [C.c_int]
    lib.oidnNewFilter.argtypes = [ptr, C.c_char_p]
    lib.oidnSetSharedFilterImage.argtypes = [ptr, C.c_char_p, ptr, C.c_int] + [size_t] * 5
    for fn in (lib.oidnCommitDevice, lib.oidnCommitFilter, lib.oidnExecuteFilter, lib.oidnReleaseFilter, lib.oidnReleaseDevice):
        fn.argtypes, fn.restype = [ptr], None
    lib.oidnGetDeviceError.argtypes = [ptr, C.POINTER(C.c_char_p)]
    device = lib.oidnNewDevice(1)  # the CPU
    lib.oidnCommitDevice(device)
    job = lib.oidnNewFilter(device, b"RT")
    for name, data in ((b"color", a), (b"output", out)):
        lib.oidnSetSharedFilterImage(job, name, data.ctypes.data, 3, n, n, 0, 0, 0)
    lib.oidnSetFilterBool.argtypes, lib.oidnSetFilterBool.restype = [ptr, C.c_char_p, C.c_bool], None
    lib.oidnSetFilterBool(job, b"hdr", True)
    lib.oidnCommitFilter(job)
    lib.oidnExecuteFilter(job)
    why = C.c_char_p()
    if lib.oidnGetDeviceError(device, C.byref(why)):
        raise RuntimeError("denoiser: " + str(why.value))
    lib.oidnReleaseFilter(job)
    lib.oidnReleaseDevice(device)
    k = size // n
    return np.clip(out if k == 1 else zoom(out, (k, k, 1), order=1, grid_mode=True, mode="nearest"), 0, None)


def export(room, obs, spots, out):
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
    bpy.ops.export_scene.gltf(filepath=os.path.join(out, room + ".glb"), use_selection=True, export_materials="NONE",
                              export_normals=False, export_attributes=False, export_yup=True)


def main():
    place = sys.argv[1] if len(sys.argv) > 1 else "house"
    size = int(sys.argv[2]) if len(sys.argv) > 2 else 2048
    samples = int(sys.argv[3]) if len(sys.argv) > 3 else 128
    chosen = common.choose(place)
    only = sys.argv[4].split(",") if len(sys.argv) > 4 else chosen["rooms"]
    out = os.environ.get("BAKE_OUT") or os.path.join(HERE, "..", "assets", place)
    os.makedirs(out, exist_ok=True)
    if not os.environ.get("NO_SKY"):
        __import__(chosen["outside"]).backdrop(os.path.join(out, "backdrop.webp"))
    with open(os.path.join(HERE, "..", "data", "levels", chosen["level"] + ".json")) as f:
        spots = {s["id"]: s for s in json.load(f)["spots"]}
    t = time.time()
    build_all(chosen["modules"])
    merged = merge()
    print("merged %.0fs" % (time.time() - t), flush=True)
    split_hidden(merged)
    for room in only:
        obs = [o for k, o in merged.items() if k[0] == room and len(o.data.polygons)]
        tris = sum(len(p.vertices) - 2 for o in obs for p in o.data.polygons)
        unwrap(obs)
        # Light is smooth, so half the resolution is plenty; colour stays sharp.
        color = bake(obs, size, "DIFFUSE", {"COLOR"}, 4)
        light = denoise(bake(obs, size // 2, "DIFFUSE", {"DIRECT", "INDIRECT"}, samples), size)
        shine = denoise(bake(obs, size // 2, "GLOSSY", {"DIRECT", "INDIRECT", "COLOR"}, max(16, samples // 3)), size)
        emit = bake(obs, size, "EMIT", None, 1)
        x = np.clip(np.nan_to_num(color * light + shine + emit) * chosen.get("exposure", 1.25), 0, 50)
        # Gentle shoulder, so lamps glow without hard clipped edges.
        x = np.where(x > 0.7, 0.7 + 0.3 * (1 - np.exp(-(x - 0.7) / 0.3)), x)
        srgb = np.where(x <= 0.0031308, x * 12.92, 1.055 * np.maximum(x, 1e-6) ** (1 / 2.4) - 0.055)
        im = Image.fromarray((np.clip(srgb, 0, 1)[::-1] * 255 + 0.5).astype(np.uint8))
        im.save(os.path.join(out, room + ".webp"), quality=88, method=6)
        export(room, obs, spots, out)
        print("%s: %d triangles, %.0fs" % (room, tris, time.time() - t), flush=True)


if __name__ == "__main__":
    main()
