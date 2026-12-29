"""Sculpts the cast from blended solids, paints them, rigs them and
writes one light model each.

    python art/people.py [baz|player|landlady|driver|cat|beachbaz|lifeguard|gull|campbaz|ranger|raccoon|gymbaz|tiny|pearl|coach|...] [preview.png]

A figure is a list of rounded shapes. Shapes in the same part melt into each
other; each part keeps its own colour. The result is meshed, slimmed down and
bound to a simple skeleton that the game poses in code.
"""
import heapq
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy  # first: it provides the next one
import bmesh
import numpy as np
from mathutils import Vector
from skimage.measure import marching_cubes

import kit
from kit import lin

OUT = os.environ.get("PEOPLE_OUT") or os.path.join(HERE, "..", "assets", "people")

# Axes while sculpting: x to the figure's left, y up, z forwards (metres).


# Where the last figure got its goggles and its gob: the rig hinges them there.
EYES = {}
GOB = []
# Where each hand hangs, and how big it is, for the finger joints.
HANDS = {}
# What swings on the head: where it is hinged, and which points belong to it.
BOB = []

# How far each figure is pushed from life: length of the legs, size of hands
# and feet. The heads are enlarged by the game (CharacterView.HEADS).
SHAPES = {"baz": (0.6, 1.3, 1.15), "player": (0.74, 1.4, 1.4), "landlady": (0.62, 1.3, 1.2), "driver": (0.92, 1.4, 1.45), "lifeguard": (0.86, 1.4, 1.4)}
SHAPES["beachbaz"] = SHAPES["campbaz"] = SHAPES["gymbaz"] = SHAPES["baz"]
SHAPES["pearl"], SHAPES["coach"], SHAPES["tiny"] = (0.72, 1.35, 1.35), (0.9, 1.35, 1.45), (0.5, 1.25, 1.15)
SHAPES["ranger"] = (0.66, 1.3, 1.3)
SHAPES["railbaz"] = SHAPES["baz"]
SHAPES["safaribaz"] = SHAPES["baz"]
SHAPES["manager"], SHAPES["birder"] = (0.92, 1.35, 1.35), (0.72, 1.35, 1.4)
SHAPES["chef"], SHAPES["duchess"], SHAPES["conductor"] = (0.86, 1.4, 1.35), (0.72, 1.25, 1.2), (0.56, 1.3, 1.25)


def ellipsoid(c, r):
    c, r = np.array(c, float), np.array(r, float)

    def f(p):
        q = (p - c) / r
        k = np.linalg.norm(q, axis=-1)
        g = np.linalg.norm(q / r, axis=-1)
        return k * (k - 1) / np.maximum(g, 1e-6)
    return f


def limb(points, radii, flat=1.0):
    """A tapering tube through several points."""
    P = np.array(points, float)

    def f(p):
        best = None
        for i in range(len(P) - 1):
            a, b = P[i], P[i + 1]
            ab = b - a
            h = np.clip(((p - a) @ ab) / (ab @ ab), 0, 1)
            d = p - a - h[..., None] * ab
            if flat != 1.0:
                d = d * np.array([1, 1, 1 / flat])
            v = np.linalg.norm(d, axis=-1) - (radii[i] + (radii[i + 1] - radii[i]) * h)
            best = v if best is None else np.minimum(best, v)
        return best
    return f


def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)


def blend(k, *shapes):
    def f(p):
        d = shapes[0](p)
        for s in shapes[1:]:
            d = smin(d, s(p), k)
        return d
    return f


def carve(base, cut, k=0.01):
    return lambda p: -smin(-base(p), cut(p), k)


def ripple(base, fn):
    """Pushes the surface in and out: folds, strands, stubble."""
    return lambda p: base(p) - fn(p)


def both(fn):
    """Builds a shape for each side; fn gets +1 or -1."""
    l, r = fn(1), fn(-1)
    return lambda p: np.minimum(l(p), r(p))


def lift(up, f):
    return lambda p: f(p - np.array((0, up, 0)))


def solid(f, lo, hi, step):
    axes = [np.arange(a, b + step, step) for a, b in zip(lo, hi)]
    shape = [len(a) for a in axes]
    vol = np.empty(shape, np.float32)
    yy, zz = np.meshgrid(axes[1], axes[2], indexing="ij")
    for i, x in enumerate(axes[0]):
        vol[i] = f(np.stack([np.full(yy.shape, x), yy, zz], -1))
    v, faces, _, _ = marching_cubes(vol, 0, spacing=(step,) * 3)
    return v + np.array(lo), faces[:, ::-1]


def part(name, f, lo, hi, step, mat, tris):
    v, faces = solid(f, lo, hi, step)
    me = bpy.data.meshes.new(name)
    # Blender's up is z and forwards is -y.
    me.from_pydata([(x, -z, y) for x, y, z in v], [], faces.tolist())
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    me.materials.append(mat)
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    if len(me.polygons) > tris:
        m = ob.modifiers.new("d", "DECIMATE")
        m.ratio = tris / len(me.polygons)
        bpy.ops.object.modifier_apply(modifier="d")
    tidy(ob.data)
    ob.data.shade_smooth()
    # Slimming leaves dents. The shape itself knows where the surface is and
    # which way it faces, so ask it.
    co = np.empty(len(ob.data.vertices) * 3, np.float32)
    ob.data.vertices.foreach_get("co", co)
    b = co.reshape(-1, 3).astype(float)
    q = np.stack([b[:, 0], b[:, 2], -b[:, 1]], 1)
    e = step * 0.6
    for _ in range(2):
        g = np.stack([f(q + d) - f(q - d) for d in np.eye(3) * e], 1) / (2 * e)
        size = np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-6)
        q -= np.clip(f(q)[:, None] / size, -step, step) * g / size * 0.8
    b = np.stack([q[:, 0], -q[:, 2], q[:, 1]], 1)
    ob.data.vertices.foreach_set("co", b.astype(np.float32).ravel())
    ob.data.update()
    ob.select_set(False)
    return ob


def tidy(me):
    """Drops slivers: they have no room on the texture and show up as specks."""
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.dissolve_degenerate(bm, dist=0.0008, edges=bm.edges)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()


def smooth_max(a, b, k):
    return -smin(-a, -b, k)


def strip(a, b, ra, rb, thick=0.008, soft=0.004):
    """A flat strip round a limb, from a to b: cuffs, hems, headbands."""
    a, b = np.array(a, float), np.array(b, float)
    ab = b - a
    length = np.linalg.norm(ab)
    u = ab / length

    def f(p):
        h = (p - a) @ u
        out = np.linalg.norm(p - a - h[..., None] * u, axis=-1) - (ra + (rb - ra) * np.clip(h / length, 0, 1))
        d = np.stack([np.abs(out) - thick + soft, np.abs(h - length / 2) - length / 2 + soft])
        return np.linalg.norm(np.maximum(d, 0), axis=0) + np.minimum(d.max(0), 0) - soft
    return f


def cut(f, at, away):
    """Slices off everything on the `away` side of a point."""
    at, away = np.array(at, float), np.array(away, float)
    away /= np.linalg.norm(away)
    return lambda p: smooth_max(f(p), (p - at) @ away, 0.004)


def creases(*spots):
    """Folds where cloth bunches up: (at, along, reach, depth, folds per
    metre, slant). Mirrored to both sides. Round ridges, sharp valleys."""
    def fn(p):
        q = p * np.array((1, 1, 1.0))
        q[..., 0] = np.abs(q[..., 0])
        out = 0
        for at, along, reach, depth, many, slant in spots:
            u = np.array(along, float)
            u /= np.linalg.norm(u)
            d = q - np.array(at, float)
            t = d @ u
            wave = t + slant * (d[..., 2] + 0.6 * d[..., 0]) + 0.012 * np.sin(d[..., 2] * 38 + d[..., 0] * 25)
            out = out + depth * (np.abs(np.sin(wave * math.pi * many)) - 0.62) * np.exp(-(t / reach) ** 2)
        return out
    return fn


# --- Paint -----------------------------------------------------------------

def spot_mask(n, at, radius, soft=0.5):
    d = n.new("ShaderNodeVectorMath", operation="DISTANCE")
    d.inputs[1].default_value = (at[0], -at[2], at[1])
    n.link(n.pos, d.inputs[0])
    return n.ramp(d.outputs["Value"], [(radius * soft, (1, 1, 1, 1)), (radius, (0, 0, 0, 1))])


def skin(tone, flush, spots, shadow=None):
    """Skin with redder nose, cheeks, ears; `shadow` darkens the jaw (stubble)."""
    n = kit.Nodes("skin")
    c = n.ramp(n.noise(16, 5, shift=False), [(0.3, lin(tone)), (0.75, tuple(min(1, v * 1.12) for v in lin(tone)[:3]) + (1,))])
    for at, r, k in spots:
        m = n.new("ShaderNodeMath", operation="MULTIPLY")
        n.link(spot_mask(n, at, r, 0.1), m.inputs[0])
        m.inputs[1].default_value = k
        c = n.mix(c, lin(flush), m.outputs[0])
    if shadow:
        at, r, tint, k = shadow
        m = n.new("ShaderNodeMath", operation="MULTIPLY")
        n.link(spot_mask(n, at, r, 0.7), m.inputs[0])
        n.link(n.ramp(n.noise(260, 2, shift=False), [(0.35, (k * 0.3,) * 3 + (1,)), (0.6, (k,) * 3 + (1,))]), m.inputs[1])
        c = n.mix(c, lin(tint), m.outputs[0])
    n.bsdf.inputs["Subsurface Weight"].default_value = 0.0
    return n.done(c, 0.55)


def striped(a, b, width):
    n = kit.Nodes("striped")
    w = n.new("ShaderNodeTexWave", bands_direction="X")
    w.inputs["Scale"].default_value = 0.314 / width
    w.inputs["Distortion"].default_value = 0.6
    n.link(n.pos, w.inputs["Vector"])
    c = n.ramp(w.outputs["Fac"], [(0.45, lin(a)), (0.55, lin(b))])
    return n.done(n.mix(c, n.ramp(n.noise(150, 2), [(0.3, (0.75,) * 3 + (1,)), (0.7, (1, 1, 1, 1))]), 1.0, "MULTIPLY"), 0.9)


def tartan(name, a, b, c, size):
    return kit.printed(name, kit.plaid(a, b, c), (size, size), 0.95, 0.15)


def hair_mat(dark, light):
    """Fine strands, lighter where the sun has been at them."""
    n = kit.Nodes("hair")
    fine = n.noise(150, 3, (1, 1, 0.13), shift=False)
    c = n.ramp(n.noise(26, 4, (1, 1, 0.3), shift=False), [(0.3, lin(dark)), (0.7, lin(light))])
    c = n.mix(c, n.ramp(fine, [(0.32, (0.62,) * 3 + (1,)), (0.68, (1.0,) * 3 + (1,))]), 1.0, "MULTIPLY")
    n.bump(fine, 0.5, 0.006)
    return n.done(c, 0.6)


def fabric(color, second=None, kind="jersey"):
    """Cloth you could name: jersey, rib, twill (denim), wool or fleece."""
    n = kit.Nodes("fabric")
    c = n.ramp(n.noise(7, 3, shift=False), [(0.35, lin(second or color)), (0.65, lin(color))])
    if kind == "rib":
        w = n.new("ShaderNodeTexWave", bands_direction="X")
        w.inputs["Scale"].default_value = 26.0
        w.inputs["Distortion"].default_value = 0.4
        n.link(n.pos, w.inputs["Vector"])
        weave = w.outputs["Fac"]
        deep = 0.8
    else:
        weave = n.noise({"jersey": 190, "wool": 95, "fleece": 60, "twill": 170, "denim": 170}[kind], 3, (1, 1, 0.6), shift=False)
        deep = {"jersey": 0.25, "wool": 0.7, "fleece": 0.6, "twill": 0.35, "denim": 0.35}[kind]
    low = {"jersey": 0.86, "rib": 0.62, "twill": 0.8, "denim": 0.8, "wool": 0.7, "fleece": 0.82}[kind]
    c = n.mix(c, n.ramp(weave, [(0.3, (low,) * 3 + (1,)), (0.7, (1, 1, 1, 1))]), 1.0, "MULTIPLY")
    if kind == "denim":  # worn pale here and there
        c = n.mix(c, lin("#9fb0c4"), n.ramp(n.noise(11, 4, shift=False), [(0.55, (0, 0, 0, 1)), (0.8, (0.35, 0.35, 0.35, 1))]))
    n.bump(weave, deep, 0.004)
    return n.done(c, {"jersey": 0.85, "rib": 0.88, "twill": 0.75, "denim": 0.75, "wool": 1.0, "fleece": 1.0}[kind], spec=0.15)


def trainers(x, long, wide, upper, sole, lace, toe=None, high=0.0):
    """A pair of proper shoes: sole, upper, toe cap, laces and a collar."""
    def pair(fn):
        return both(lambda s: fn(s * x))
    foot = lambda c: blend(0.03, ellipsoid((c, 0.056, long * 0.5), (wide, 0.044, long * 0.56)), ellipsoid((c, 0.062, -0.02), (wide * 0.94, 0.05, 0.062)),
                           limb([(c, 0.11 + high, -0.018), (c, 0.075, -0.016)], [wide * 0.92, wide * 0.98]))
    body = lambda c: cut(cut(foot(c), (0, 0.02, 0), (0, -1, 0)), (0, 0.112 + high, 0), (0, 1, 0.25))

    def slab(c, grow, low, top):
        def f(p):
            q = np.stack([p[..., 0] - c, np.clip(p[..., 2], -0.03, long * 0.56) - p[..., 2]], -1)
            flat_ = np.linalg.norm(q, axis=-1) - (wide * (1 + 0.1 * np.clip(p[..., 2] / long, 0, 1)) + grow)
            return smooth_max(flat_, np.abs(p[..., 1] - (low + top) / 2) - (top - low) / 2, 0.012)
        return f
    lo, hi = (-x - wide * 1.6, -0.01, -0.12), (x + wide * 1.6, 0.17 + high, long * 1.2 + 0.03)
    objs = [part("feet", pair(body), lo, hi, 0.0062, upper, 1500),
            part("feet", pair(lambda c: slab(c, 0.004, 0.0, 0.031)), lo, (hi[0], 0.05, hi[2]), 0.0062, sole, 700),
            part("feet", pair(lambda c: strip((c, 0.098 + high, -0.02), (c, 0.12 + high, -0.026), wide * 0.88, wide * 0.86, 0.008)), lo, hi, 0.0058, upper, 500)]
    if toe:
        objs.append(part("feet", pair(lambda c: cut(ripple(foot(c), lambda p: 0.0035 + 0 * p[..., 0]), (0, 0.03, long * 0.66), (0, 0.35, -1))), lo, hi, 0.0058, toe, 500))
    rows = lambda c: (lambda p: np.minimum.reduce([limb([(c - wide * 0.5, 0.094 - i * 0.003, long * (0.3 + i * 0.13)), (c, 0.106 - i * 0.004, long * (0.3 + i * 0.13) + 0.004), (c + wide * 0.5, 0.094 - i * 0.003, long * (0.3 + i * 0.13))], [0.0055] * 3)(p) for i in range(3)]))
    objs.append(part("feet", pair(rows), lo, hi, 0.0046, lace, 500))
    return objs


def flatmat(color):
    n = kit.Nodes("flat")
    return n.done(lin(color), 0.4)


# --- Figures ---------------------------------------------------------------

def folds(*waves):
    """Cloth creases: (direction, frequency, depth, phase)."""
    def fn(p):
        out = 0
        for d, fr, depth, ph in waves:
            t = p @ np.array(d, float)
            out = out + depth * (np.abs(np.sin(t * fr + ph + 1.3 * np.sin(p[..., 1] * 5 + p[..., 0] * 4))) - 0.6)
        return out
    return fn


def cap(name, c, toward, radius, angle, mat, seg=20):
    """A round patch lying on a ball, such as an iris."""
    w = np.array(toward, float)
    w /= np.linalg.norm(w)
    u = np.cross((0, 1, 0), w)
    u /= np.linalg.norm(u)
    v = np.cross(w, u)
    pts = [c + w * radius]
    for a in (angle * 0.5, angle):
        for k in range(seg):
            t = k / seg * math.tau
            pts.append(c + radius * (math.cos(a) * w + math.sin(a) * (math.cos(t) * u + math.sin(t) * v)))
    faces = []
    for k in range(seg):
        n = (k + 1) % seg
        faces += [(0, 1 + k, 1 + n), (1 + k, 1 + seg + k, 1 + seg + n), (1 + k, 1 + seg + n, 1 + n)]
    me = bpy.data.meshes.new(name)
    me.from_pydata([(p[0], -p[2], p[1]) for p in pts], [], faces)
    me.shade_smooth()
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def shout(at, r):
    """An open mouth with a tongue and teeth, shown only while yelling."""
    x, y, z = at
    rx, ry, rz = r
    lo, hi = (x - rx * 1.3, y - ry * 1.3, z - rz * 1.6), (x + rx * 1.3, y + ry * 1.3, z + rz * 2)
    return [part("mouth", ellipsoid(at, r), lo, hi, 0.005, flatmat("#3a0f10"), 300),
            part("mouth", ellipsoid((x, y - ry * 0.5, z + rz * 0.35), (rx * 0.6, ry * 0.42, rz * 0.75)), lo, hi, 0.004, flatmat("#c4574f"), 160),
            part("mouth", ellipsoid((x, y + ry * 0.62, z + rz * 0.35), (rx * 0.62, ry * 0.24, rz * 0.62)), lo, hi, 0.004, flatmat("#efe6d2"), 160)]


def eyes(head, spread, up, fwd, r, iris, lid_mat, lid_drop, bag=True):
    """Eyeballs with heavy lids. lid_drop 0 is wide open, 1 is shut."""
    parts = []
    hx, hy, hz = head
    white, col, ink, shine = flatmat("#eee6d8"), flatmat(iris), flatmat("#120d0a"), flatmat("#ffffff")
    for s in (1, -1):
        c = np.array((hx + s * spread, hy + up, hz + fwd))
        lo, hi = c - r * 1.6, c + r * 1.6
        look = np.array((-s * 0.06, -0.05, 1.0))
        look /= np.linalg.norm(look)
        parts.append(ball("eye", c, r, white, 20, 12))
        parts.append(cap("eye", c, look, r * 1.015, 0.56, col))
        parts.append(cap("eye", c, look, r * 1.03, 0.29, ink))
        parts.append(cap("eye", c, look + np.array((0.2, 0.24, 0)), r * 1.045, 0.1, shine))
        parts.append(part("shut", lambda p, c=c: np.linalg.norm(p - c, axis=-1) - r * 1.12, lo, hi, r / 7, lid_mat, 160))
        # Lids: a slightly larger shell, cut by a tilted plane
        def lid(p, c=c, s=s):
            d = p - c
            shell = np.linalg.norm(d, axis=-1) - r * 1.13
            edge_up = r * (0.62 - 1.05 * lid_drop) + 0.12 * s * d[..., 0] - d[..., 1]
            edge_low = d[..., 1] + r * 0.62
            return np.maximum(shell, np.minimum(edge_up, edge_low))
        parts.append(part("lid", lid, lo, hi, r / 9, lid_mat, 260))
    return parts


def rows_mesh(name, rows, mat, closed=True):
    """A mesh from rows of points, each row a ring (or a strip)."""
    rows = np.array(rows, float)
    n, m = rows.shape[:2]
    faces = []
    for i in range(n - 1):
        for k in range(m if closed else m - 1):
            a, b = i * m + k, i * m + (k + 1) % m
            faces += [(a, b, b + m), (a, b + m, a + m)]
    me = bpy.data.meshes.new(name)
    me.from_pydata([(p[0], -p[2], p[1]) for p in rows.reshape(-1, 3)], [], faces)
    me.materials.append(mat)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.dissolve_degenerate(bm, dist=1e-6, edges=bm.edges)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    me.shade_smooth()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def ball(name, c, r, mat, seg=24, rings=14):
    return rows_mesh(name, [[c + r * np.array((math.sin(a) * math.sin(t), math.cos(a), math.sin(a) * math.cos(t)))
                         for t in np.linspace(0, math.tau, seg, endpoint=False)] for a in np.linspace(0, math.pi, rings)], mat)


def lid(c, r, skin_, dark, seg=28):
    around = np.linspace(0, math.tau, seg, endpoint=False)
    at = lambda k, a, t: c + r * k * np.array((math.sin(a) * math.sin(t), math.cos(a), math.sin(a) * math.cos(t)))
    half = math.pi / 2
    # Over the top, round the rim, and a little way up inside
    line = [(1.17, a) for a in np.linspace(0, half, 8)] + [(1.155, half + 0.045), (1.11, half + 0.06), (1.07, half + 0.03), (1.06, half - 0.2)]
    shell = rows_mesh("eyelid", [[at(k, a, t) for t in around] for k, a in line], skin_)
    lash = []
    for t in np.linspace(-1.45, 1.45, 24):
        thick = 0.02 + 0.075 * math.cos(t) ** 0.5
        mid, out = at(1.13, half, t) + np.array((0, r * 0.03, 0)), at(1.0, half, t) - c
        out /= np.linalg.norm(out)
        lash.append([mid + r * thick * (math.cos(b) * out + math.sin(b) * np.array((0, 1.0, 0))) for b in np.linspace(0, math.tau, 7, endpoint=False)])
    return [shell, rows_mesh("eyelid", lash, dark)]


def goggles(spread, y, z, r, lid_mat):
    """Cartoon eyes: two bulging white balls with a plain black pupil and one
    upper lid each. The game turns balls and lids, so they can glance about,
    droop, blink and pop. No iris and no bags: at this size those only stare."""
    objs = []
    white, ink, shine = flatmat("#f6f1e6"), flatmat("#14100e"), flatmat("#ffffff")
    for s in (1, -1):
        c = np.array((s * spread, y, z), float)
        EYES[s] = tuple(c)
        lo, hi = c - r * 1.6, c + r * 1.6
        look = np.array((-s * 0.05, -0.02, 1.0))
        look /= np.linalg.norm(look)
        objs.append(ball("eye", c, r, white))
        objs.append(cap("eye", c, look, r * 1.045, 0.42, ink, 32))
        objs.append(cap("eye", c, look + np.array((0.17, 0.2, 0)), r * 1.075, 0.12, shine))
        # Half a shell, hinged on the middle of the ball, lashes along its edge
        objs += lid(c, r, lid_mat, flatmat("#2a1a16"))
    return objs


def gob(at, r):
    """A mouth wide open, as big as it gets; the game scales it from the top lip."""
    x, y, z = at
    rx, ry, rz = r
    GOB[:] = [(x, y + ry, z), 2 * ry]
    lo, hi = (x - rx * 1.3, y - ry * 1.3, z - rz * 1.6), (x + rx * 1.3, y + ry * 1.3, z + rz * 2)
    inside = ellipsoid(at, r)
    row = lambda p: np.maximum(ellipsoid(at, (rx * 1.0, ry * 1.0, rz * 1.12))(p), np.maximum(y + ry * 0.5 - p[..., 1], np.abs(p[..., 0] - x) - rx * 0.62))
    return [part("mouth", inside, lo, hi, 0.005, flatmat("#4a1214"), 500),
            part("mouth", ellipsoid((x, y - ry * 0.55, z + rz * 0.35), (rx * 0.62, ry * 0.42, rz * 0.78)), lo, hi, 0.004, flatmat("#d9685f"), 260),
            part("mouth", row, lo, hi, 0.004, flatmat("#f7f0df"), 260)]


def hand(s, wrist, mat, size=1.0, sleeve=None):
    """A cartoon hand: palm, four plump fingers, thumb. Arm hangs down."""
    x, y, z = wrist
    k = size
    HANDS[s] = (wrist, size)  # the rig bends the fingers there
    fingers = []
    for i, (dz, ln) in enumerate(((0.036, 0.068), (0.0125, 0.08), (-0.0115, 0.075), (-0.0345, 0.057))):
        a = (x - s * 0.002, y - 0.07 * k, z + dz * 0.96 * k)
        b = (x - s * 0.010 * k, y - (0.075 + ln * 0.52) * k, z + dz * 1.1 * k)
        c = (x - s * 0.030 * k, y - (0.075 + ln) * k, z + dz * 1.1 * k)
        fingers.append(blend(0.004 * k, limb([a, b, c], [0.0125 * k, 0.0122 * k, 0.0112 * k]), ellipsoid(b, (0.0128 * k, 0.012 * k, 0.0122 * k))))
    thumb = limb([(x, y - 0.026 * k, z + 0.028 * k), (x - s * 0.014 * k, y - 0.06 * k, z + 0.066 * k), (x - s * 0.026 * k, y - 0.092 * k, z + 0.077 * k)], [0.019 * k, 0.0165 * k, 0.0135 * k])
    palm = blend(0.02 * k, ellipsoid((x, y - 0.048 * k, z), (0.024 * k, 0.05 * k, 0.046 * k)), ellipsoid((x - s * 0.012 * k, y - 0.035 * k, z + 0.024 * k), (0.02 * k, 0.03 * k, 0.022 * k)))
    fist = fingers[0]
    for f in fingers[1:]:
        fist = blend(0.003 * k, fist, f)
    return blend(0.009 * k, palm, limb([(x, y + 0.06, z), (x, y - 0.01, z)], [0.03 * k, 0.026 * k]), thumb, fist)


def _straw():
    im, d = kit.canvas(128, 128, "#d9b872")
    for i in range(8):
        for j in range(8):
            x, y = i * 16, j * 16
            d.rectangle((x + 1, y + 1, x + 14, y + 14), fill=["#e3c684", "#cfa95f"][(i + j) % 2])
            for k in (4, 8, 12):
                d.line((x + k, y, x + k, y + 15) if (i + j) % 2 else (x, y + k, x + 15, y + k), fill="#a9803f")
    return im


def _quilt():
    """Smoking jacket: padded diamonds in deep teal, stitched with gold."""
    n = kit.Nodes("quilt")
    waves = []
    for turn in (0.86, -0.86):
        m = n.new("ShaderNodeMapping")
        m.inputs["Rotation"].default_value = (0, turn, 0)
        n.link(n.pos, m.inputs["Vector"])
        w = n.new("ShaderNodeTexWave", bands_direction="X", wave_profile="TRI")
        w.inputs["Scale"].default_value = 5.2
        n.link(m.outputs[0], w.inputs["Vector"])
        waves.append(w.outputs["Fac"])
    low = n.new("ShaderNodeMath", operation="MINIMUM")
    n.link(waves[0], low.inputs[0])
    n.link(waves[1], low.inputs[1])
    c = n.ramp(low.outputs[0], [(0.0, lin("#c99a4c")), (0.045, lin("#c99a4c")), (0.075, lin("#1f5f66")), (0.5, lin("#36919a"))])
    n.bump(low.outputs[0], 0.5, 0.012)
    return n.done(c, 0.6)


def _holiday_print():
    """Palm leaves and big flowers, loud enough to hear."""
    im, d = kit.canvas(320, 320, "#c8452f")
    for x, y, rot in ((60, 70, 0.3), (220, 40, 2.0), (150, 190, 4.0), (290, 220, 1.1), (40, 270, 5.2)):
        def frond(a, b, rot=rot):
            for i in range(-4, 5):
                t = rot + i * 0.26
                k = 62 - abs(i) * 6
                d.line((a, b, a + math.cos(t) * k, b + math.sin(t) * k), fill="#3f7a5a" if i % 2 else "#5a9a6c", width=9)
        kit.wrap_draw(im, frond, x, y)
    for x, y, c in ((130, 80, "#f3e2bd"), (250, 130, "#eab04a"), (90, 180, "#eab04a"), (210, 270, "#f3e2bd")):
        def bloom(a, b, c=c):
            for i in range(5):
                t = i * math.tau / 5 + x
                d.ellipse((a + math.cos(t) * 20 - 17, b + math.sin(t) * 20 - 17, a + math.cos(t) * 20 + 17, b + math.sin(t) * 20 + 17), fill=c)
            d.ellipse((a - 9, b - 9, a + 9, b + 9), fill="#a5341f")
        kit.wrap_draw(im, bloom, x, y)
    return im


def _zebra_print():
    """Black on cream, bending and forking the way real ones do."""
    y, x = np.mgrid[0:512, 0:512] / 512 * math.tau
    bend = 1.5 * np.sin(y + 0.6) + 0.55 * np.sin(2 * y + x + 1.1) + 0.35 * np.sin(3 * y - 2 * x)
    v = np.sin(6 * x + bend) + 0.35 * np.sin(2 * y + 0.4) * np.sin(3 * x)
    k = np.clip(v * 5 + 0.6, 0, 1)[..., None]
    px = np.array((246, 235, 208.0)) * k + np.array((44, 34, 36.0)) * (1 - k)
    return kit.Image.fromarray(px.astype(np.uint8))


def _disc(p, c, axis, radius):
    """A flat round badge."""
    d = p - c
    h = d @ axis
    return np.maximum(np.linalg.norm(d - h[..., None] * axis, axis=-1) - radius, np.abs(h) - 0.007)


def baz(beach=False, camp=False, gym=False, rail=False, safari=False):
    """35 going on 14: pear-shaped, sleepy, magnificent moustache, your robe."""
    face = "#dc9f7a"
    sk = skin(face, "#b8432f", [((0, 1.505, 0.22), 0.085, 0.75), ((0.095, 1.48, 0.12), 0.085, 0.4), ((-0.095, 1.48, 0.12), 0.085, 0.4),
                                ((0.15, 1.52, 0.03), 0.06, 0.5), ((-0.15, 1.52, 0.03), 0.06, 0.5)], ((0, 1.41, 0.09), 0.13, "#5d4636", 0.45))
    lidm = skin("#c78668", "#a04a3a", [])
    skull = blend(0.045,
                  ellipsoid((0, 1.585, 0.025), (0.12, 0.13, 0.135)),
                  ellipsoid((0, 1.455, 0.05), (0.168, 0.1, 0.13)),  # heavy jowls
                  ellipsoid((0, 1.385, 0.09), (0.095, 0.042, 0.07)),  # chins
                  limb([(0, 1.44, 0.0), (0, 1.26, -0.02)], [0.085, 0.1]))
    brow = limb([(-0.07, 1.6, 0.12), (0, 1.6, 0.14), (0.07, 1.6, 0.12)], [0.015, 0.015, 0.015])
    cheeks = both(lambda s: ellipsoid((s * 0.1, 1.475, 0.12), (0.062, 0.05, 0.055)))
    nose = blend(0.015, limb([(0, 1.555, 0.16), (0, 1.525, 0.21)], [0.02, 0.036]), ellipsoid((0, 1.513, 0.235), (0.058, 0.049, 0.05)), both(lambda s: ellipsoid((s * 0.045, 1.5, 0.215), (0.026, 0.024, 0.028))))
    nose = carve(nose, both(lambda s: ellipsoid((s * 0.022, 1.466, 0.243), (0.011, 0.011, 0.013))), 0.006)
    ears = both(lambda s: carve(ellipsoid((s * 0.15, 1.53, 0.01), (0.028, 0.05, 0.036)), ellipsoid((s * 0.176, 1.532, 0.024), (0.016, 0.03, 0.02)), 0.008))
    head = blend(0.018, blend(0.028, skull, brow, cheeks), nose, ears)

    objs = [part("head", head, (-0.23, 1.2, -0.14), (0.23, 1.74, 0.31), 0.006, sk, 4200)]
    objs += goggles(0.043, 1.582, 0.142, 0.042, lidm)

    # Hair: swept back into a bun, with grooves for strands
    hm = hair_mat("#3a1c0e", "#8a4c24")
    def strands(p):  # locks combed from the brow back to the bun
        a = np.arctan2(p[..., 0], 1.79 - p[..., 1])
        lock = np.abs(np.sin(a * 13 + 1.2 * np.sin(p[..., 2] * 16 + p[..., 1] * 9)))
        return 0.0085 * (lock ** 0.7 - 0.7) * np.clip((1.86 - p[..., 1]) / 0.1, 0.25, 1)
    cap = carve(ellipsoid((0, 1.6, 0.012), (0.146, 0.142, 0.158)), limb([(0, 1.53, 0.2), (0, 1.56, 0.145), (0, 1.38, 0.08)], [0.1, 0.108, 0.15]), 0.02)
    cap = blend(0.03, cap, ellipsoid((0, 1.475, -0.075), (0.108, 0.07, 0.056)))  # down the neck
    burns = both(lambda s: limb([(s * 0.128, 1.57, 0.05), (s * 0.158, 1.48, 0.062)], [0.022, 0.015]))
    bun = blend(0.02, ellipsoid((0.015, 1.775, -0.04), (0.066, 0.055, 0.062)), limb([(0, 1.7, -0.04), (0.01, 1.75, -0.04)], [0.045, 0.035]))
    loose = blend(0.01, limb([(0.02, 1.8, -0.04), (0.042, 1.848, -0.05), (0.075, 1.862, -0.062)], [0.024, 0.016, 0.004]),
                  limb([(0.01, 1.8, -0.04), (0.012, 1.856, -0.045), (0.024, 1.892, -0.06)], [0.024, 0.016, 0.004]),
                  limb([(0, 1.8, -0.04), (-0.022, 1.848, -0.045), (-0.055, 1.872, -0.05)], [0.024, 0.016, 0.004]),
                  limb([(-0.09, 1.7, 0.1), (-0.12, 1.66, 0.15), (-0.115, 1.61, 0.17)], [0.014, 0.009, 0.004]))
    objs.append(part("hair", ripple(blend(0.02, cap, burns) if camp or rail or safari else blend(0.02, cap, burns, bun, loose), strands), (-0.2, 1.36, -0.2), (0.2, 1.9, 0.24), 0.0052, hm, 5200))
    if not camp and not rail and not safari:
        objs.append(part("hair", strip((0.004, 1.728, -0.04), (0.009, 1.752, -0.04), 0.05, 0.05, 0.009), (-0.08, 1.7, -0.12), (0.1, 1.79, 0.04), 0.0052, fabric("#c23a30", "#9c2a22", "wool"), 420))
        BOB[:] = [(0.0, 1.72, -0.04), lambda p: (p[..., 1] - 1.725) / 0.05]
    tache = both(lambda s: limb([(s * 0.01, 1.462, 0.215), (s * 0.06, 1.448, 0.208), (s * 0.115, 1.422, 0.172), (s * 0.158, 1.446, 0.142), (s * 0.162, 1.478, 0.138)], [0.024, 0.032, 0.022, 0.012, 0.005]))
    objs.append(part("tache", ripple(tache, lambda p: 0.0045 * (np.abs(np.sin(p[..., 1] * 105 + np.abs(p[..., 0]) * 62)) - 0.6)), (-0.2, 1.37, 0.1), (0.2, 1.52, 0.27), 0.0046, hm, 2000))
    objs += gob((0, 1.375, 0.135), (0.082, 0.066, 0.05))
    brows = both(lambda s: limb([(s * 0.014, 1.638, 0.16), (s * 0.055, 1.652, 0.15), (s * 0.1, 1.632, 0.112)], [0.014, 0.018, 0.008]))
    objs.append(part("brow", ripple(brows, lambda p: 0.002 * np.sin(p[..., 0] * 230)), (-0.13, 1.59, 0.07), (0.13, 1.69, 0.2), 0.0042, hm, 900))

    # Vest over a proud belly
    vest = blend(0.07, ellipsoid((0, 1.16, 0.0), (0.185, 0.17, 0.125)), ellipsoid((0, 0.95, 0.09), (0.235, 0.19, 0.215)), ellipsoid((0, 0.8, 0.02), (0.185, 0.09, 0.14)))
    n = kit.Nodes("vest")
    knit = n.noise(150, 2, (1, 1, 0.5), shift=False)
    c = n.ramp(knit, [(0.3, lin("#cfc7b2")), (0.7, lin("#e6dfcd"))])
    n.bump(knit, 0.25, 0.004)
    for at, r in (((0.05, 1.05, 0.26), 0.045), ((-0.06, 0.98, 0.295), 0.03), ((0.02, 1.13, 0.17), 0.025)):
        c = n.mix(c, lin("#a4532a"), spot_mask(n, at, r, 0.55))
    if gym:
        # A tank top two sizes too small, riding up over the belly
        bare = blend(0.05, vest, both(lambda s: limb([(s * 0.07, 1.305, -0.02), (s * 0.165, 1.262, -0.012)], [0.055, 0.06])))
        objs.append(part("vest", bare, (-0.28, 0.68, -0.18), (0.28, 1.42, 0.34), 0.0095, skin(face, "#b8432f", [((0, 0.93, 0.26), 0.05, 0.3)]), 1500))
        objs.append(part("vest", ellipsoid((0, 0.905, 0.257), (0.011, 0.013, 0.008)), (-0.03, 0.87, 0.23), (0.03, 0.94, 0.28), 0.004, flatmat("#8a4a34"), 90))
        big = lambda p: bare(p) - 0.013

        def tank(p):
            x, y, z = p[..., 0], p[..., 1], p[..., 2]
            hem = 0.955 + 0.02 * np.cos(x * 14) * (z > 0)
            scoop = 1.2 + 2.0 * np.maximum(0, np.abs(x) - 0.045)  # low neck
            holes = np.maximum(np.abs(x) - 0.135, -1) - 0.25 * np.maximum(0, 1.2 - y)
            d = np.maximum(big(p), hem - y)
            d = np.maximum(d, np.where(np.abs(x) < 0.1, y - scoop, -1))
            return np.maximum(d, np.where(y > 1.1, holes, -1))
        objs.append(part("hoodie", ripple(tank, folds(((0.3, 1, 0), 34, 0.003, 0))), (-0.3, 0.88, -0.2), (0.3, 1.42, 0.36), 0.0085, striped("#d8452f", "#f0c63c", 0.075), 2000))
    else:
        # A vest that has given up: stretched over the belly, sagging at the neck
        chest = lambda p: vest(p) + 0.008
        neck = lambda p: p[..., 1] - 1.215 - 1.1 * np.maximum(0, np.abs(p[..., 0]) - 0.03) + 0.4 * np.minimum(0, p[..., 2])
        objs.append(part("vest", chest, (-0.2, 1.1, -0.1), (0.2, 1.36, 0.2), 0.009, skin(face, "#b8432f", [((0, 1.2, 0.11), 0.09, 0.35)]), 500))
        shirt = lambda p: np.maximum(vest(p) + 0.001, neck(p))
        objs.append(part("vest", ripple(shirt, creases(((0.0, 1.1, 0.1), (0.25, 1, 0), 0.07, 0.006, 24, 0.3), ((0.12, 0.8, 0.1), (0.5, 1, 0), 0.06, 0.006, 26, 0.2))), (-0.29, 0.66, -0.19), (0.29, 1.35, 0.35), 0.0088, n.done(c, 0.9), 1700))
        objs.append(part("vest", lambda p: np.maximum(np.maximum(np.abs(vest(p)) - 0.0095, np.abs(neck(p) + 0.006) - 0.011), 0.0 - p[..., 2]), (-0.2, 1.14, -0.02), (0.2, 1.36, 0.2), 0.0055, fabric("#d8cfba", "#c4baa2", "rib"), 500))

    if camp or safari:
        # Scout shorts, socks pulled right up
        shins = both(lambda s: limb([(s * 0.095, 0.8, 0.0), (s * 0.105, 0.46, 0.01), (s * 0.108, 0.24, -0.012), (s * 0.108, 0.07, -0.01)], [0.09, 0.068, 0.066, 0.045]))
        objs.append(part("legs", shins, (-0.24, 0.0, -0.18), (0.24, 0.9, 0.18), 0.01, skin(face, "#b8432f", []), 900))
        sock = both(lambda s: limb([(s * 0.107, 0.35, 0.0), (s * 0.108, 0.24, -0.012), (s * 0.108, 0.07, -0.01)], [0.078, 0.076, 0.056]))
        objs.append(part("legs", lambda p: np.maximum(sock(p), p[..., 1] - 0.385), (-0.24, 0.0, -0.14), (0.24, 0.42, 0.14), 0.009, fabric(*(("#f0e4c8", "#d8c8a0") if safari else ("#5b6b3a", "#4a5930")), "rib"), 900))
        cuffs = both(lambda s: limb([(s * 0.107, 0.385, 0.0), (s * 0.107, 0.36, 0.0)], [0.084, 0.084]))
        objs.append(part("legs", lambda p: np.maximum(cuffs(p), np.abs(p[..., 1] - 0.37) - 0.022), (-0.24, 0.3, -0.14), (0.24, 0.44, 0.14), 0.008, fabric(*(("#2f7f7a", "#236460") if safari else ("#c8452f", "#9c3220")), "rib"), 500))
        trunks = both(lambda s: blend(0.05, limb([(s * 0.095, 0.82, 0.0), (s * 0.115, 0.52, 0.01)], [0.12, 0.13]), ellipsoid((s * 0.05, 0.8, 0.0), (0.145, 0.095, 0.145))))
        objs.append(part("legs", ripple(cut(trunks, (0, 0.52, 0), (0, -1, 0)), creases(((0.1, 0.74, 0.1), (0.6, 1, 0), 0.05, 0.008, 22, 0.3), ((0.12, 0.6, 0.0), (0.2, 1, 0), 0.05, 0.005, 24, 0.4))), (-0.28, 0.44, -0.2), (0.28, 0.95, 0.2), 0.0088, fabric(*(("#c9683c", "#a8512c") if safari else ("#66753f", "#4d5a30")), "twill"), 2200))
        objs.append(part("legs", both(lambda s: strip((s * 0.1165, 0.53, 0.01), (s * 0.115, 0.565, 0.009), 0.127, 0.127, 0.0075)), (-0.28, 0.48, -0.2), (0.28, 0.6, 0.2), 0.0072, fabric(*(("#b85a32", "#984826") if safari else ("#58662f", "#46522a")), "twill"), 900))
    elif gym:
        # Very short shorts, and very long socks
        shins = both(lambda s: limb([(s * 0.095, 0.8, 0.0), (s * 0.105, 0.46, 0.01), (s * 0.108, 0.24, -0.012), (s * 0.108, 0.07, -0.01)], [0.098, 0.07, 0.066, 0.045]))
        objs.append(part("legs", shins, (-0.24, 0.0, -0.18), (0.24, 0.9, 0.18), 0.01, skin(face, "#b8432f", []), 1000))
        sock = both(lambda s: limb([(s * 0.107, 0.38, 0.0), (s * 0.108, 0.24, -0.012), (s * 0.108, 0.07, -0.01)], [0.077, 0.076, 0.056]))
        objs.append(part("legs", lambda p: np.maximum(sock(p), p[..., 1] - 0.42), (-0.24, 0.0, -0.14), (0.24, 0.46, 0.14), 0.009, fabric("#efe8d8", "#dcd3bf", "rib"), 900))
        for h, col in ((0.395, "#d8452f"), (0.35, "#2f8f96")):
            objs.append(part("legs", lambda p, h=h: np.maximum(both(lambda s: limb([(s * 0.107, 0.42, 0.0), (s * 0.107, 0.3, -0.004)], [0.082, 0.082]))(p), np.abs(p[..., 1] - h) - 0.013), (-0.24, 0.3, -0.14), (0.24, 0.44, 0.14), 0.0075, flatmat(col), 420))
        trunks = both(lambda s: blend(0.05, limb([(s * 0.095, 0.82, 0.0), (s * 0.112, 0.58, 0.01)], [0.116, 0.122]), ellipsoid((s * 0.05, 0.8, 0.0), (0.145, 0.095, 0.145))))
        objs.append(part("legs", ripple(cut(trunks, (0, 0.62, 0), (0, -1, 0)), creases(((0.1, 0.75, 0.1), (0.6, 1, 0), 0.05, 0.007, 22, 0.3))), (-0.28, 0.54, -0.2), (0.28, 0.95, 0.2), 0.0088, kit.gloss("#2f8f96", 0.4, 0.1), 1800))
        objs.append(part("legs", both(lambda s: strip((s * 0.1125, 0.622, 0.01), (s * 0.1115, 0.645, 0.009), 0.121, 0.121, 0.006)), (-0.28, 0.58, -0.2), (0.28, 0.68, 0.2), 0.0066, flatmat("#f0ece0"), 800))
    elif beach:
        # Swimming trunks, bare shins
        shins = both(lambda s: limb([(s * 0.095, 0.8, 0.0), (s * 0.105, 0.46, 0.01), (s * 0.108, 0.24, -0.012), (s * 0.108, 0.07, -0.01)], [0.09, 0.068, 0.066, 0.045]))
        objs.append(part("legs", shins, (-0.24, 0.0, -0.18), (0.24, 0.9, 0.18), 0.01, skin(face, "#b8432f", []), 1200))
        trunks = both(lambda s: blend(0.05, limb([(s * 0.095, 0.82, 0.0), (s * 0.115, 0.5, 0.01)], [0.12, 0.125]), ellipsoid((s * 0.05, 0.8, 0.0), (0.145, 0.095, 0.145))))
        objs.append(part("legs", ripple(cut(trunks, (0, 0.47, 0), (0, -1, 0)), creases(((0.1, 0.72, 0.1), (0.6, 1, 0), 0.05, 0.008, 22, 0.3), ((0.12, 0.56, 0.0), (0.2, 1, 0), 0.05, 0.005, 24, 0.4))), (-0.28, 0.4, -0.2), (0.28, 0.95, 0.2), 0.0088, striped("#2f6f7c", "#e8dcc0", 0.05), 2200))
    else:
        # Striped pyjama bottoms
        legs = both(lambda s: blend(0.05, limb([(s * 0.095, 0.82, 0.0), (s * 0.105, 0.46, 0.01), (s * 0.105, 0.1, -0.01)], [0.115, 0.09, 0.083]), ellipsoid((s * 0.05, 0.8, 0.0), (0.14, 0.09, 0.14))))
        baggy = ripple(cut(legs, (0, 0.085, 0), (0, -1, 0)), creases(((0.105, 0.17, 0.0), (0, 1, 0), 0.075, 0.011, 20, 0.35), ((0.105, 0.46, 0.05), (0.2, 1, 0), 0.05, 0.008, 22, 0.5), ((0.08, 0.72, 0.1), (0.6, 1, 0), 0.05, 0.007, 22, 0.3)))
        objs.append(part("legs", baggy, (-0.27, 0.0, -0.19), (0.27, 0.95, 0.19), 0.009, striped("#a83a3f" if rail else "#5b7896", "#f0e4ca" if rail else "#d8d1bd", 0.036), 3000))

    # Your old tartan bathrobe, hanging open
    robe_mat = kit.printed("holiday_shirt", _holiday_print(), (0.3, 0.3), 0.85) if beach else kit.printed("zebra_shirt", _zebra_print(), (0.42, 0.42), 0.8, 0.05) if safari else fabric("#bfa96c", "#a59058", "twill") if camp else _quilt() if rail else tartan("robe", "#b3812e", "#7a3a22", "#e6cf9a", 0.26)
    hem = 0.73 if beach or camp or safari else 0.56 if rail else 0.4
    lining = ("#f0dfb8", "#dcc692") if rail else ("#7a3420", "#5c2413")

    def robe(p, skin_only=False):
        x, y, z = p[..., 0], p[..., 1], p[..., 2]
        t = np.clip((1.3 - y) / 0.9, 0, 1)  # 0 at the shoulders, 1 at the hem
        rx = 0.21 + 0.075 * np.sin(np.minimum(t * 1.7, 1) * math.pi / 2) + 0.03 * t
        rz = 0.14 + 0.15 * np.exp(-((y - 0.95) / 0.2) ** 2) + 0.03 * t
        cz = 0.03 * np.exp(-((y - 0.95) / 0.22) ** 2)
        a = np.arctan2(x, z - cz)
        wav = 1 + (0.02 + 0.05 * t * t) * np.sin(a * 9 + 2 * np.sin(y * 4)) * np.clip(t * 2, 0, 1)
        k = np.sqrt((x / rx) ** 2 + ((z - cz) / rz) ** 2) / wav
        if skin_only:
            return (k - 1) * np.minimum(rx, rz)
        body = np.abs(k - 1) * np.minimum(rx, rz) - 0.013
        body = np.maximum(body, y - 1.345 + 0.4 * np.maximum(0, np.abs(x) - 0.07))  # sloping shoulders
        body = np.maximum(body, hem + 0.012 * np.sin(a * 7) - y)
        # The front gap: a V at the chest, parting again below the belly
        gap = (0.11 if beach or safari else 0.05 if camp else 0.075) + 0.34 * np.maximum(0, y - 1.05) + 0.16 * np.maximum(0, 0.86 - y)
        front = np.where(z > 0, gap - np.abs(x), -1.0)
        return np.maximum(body, front)
    yoke = both(lambda s: limb([(s * 0.075, 1.318, -0.03), (s * 0.17, 1.275, -0.015)], [0.05, 0.066]))
    collar = both(lambda s: limb([(0, 1.372, -0.115), (s * 0.085, 1.37, -0.075), (s * 0.115, 1.33, 0.03), (s * 0.128, 1.2, 0.145), (s * 0.115, 1.05, 0.25)], [0.026, 0.028, 0.03, 0.032, 0.022], 0.8))
    wrist = np.array((0.312, 0.8, 0.022))
    reach = np.array((0.025, -0.2, 0.03))
    arms = both(lambda s: limb([(s * 0.2, 1.26, -0.01), (s * 0.285, 1.02, -0.01), (s * 0.316, 0.76, 0.026)], [0.078, 0.069, 0.076]))
    arms = cut(arms, wrist, (0, -1, 0.1))
    arms = carve(arms, both(lambda s: limb([(s * 0.307, 0.84, 0.017), (s * 0.316, 0.7, 0.028)], [0.05, 0.062])), 0.005)  # hollow at the end
    wrinkles = creases(((0.285, 1.02, 0.03), (0.25, 1, 0), 0.075, 0.011, 19, 0.5), ((0.308, 0.86, 0.0), (0.1, 1, 0), 0.05, 0.007, 22, 0.4), ((0.21, 1.22, 0.0), (1, 0.7, 0), 0.05, 0.007, 20, 0.3))
    torso = ripple(blend(0.03, robe, yoke), creases(((0.2, 1.17, 0.05), (0.7, 1, 0), 0.06, 0.007, 18, 0.4), ((0.2, 0.86, 0.1), (0.15, 1, 0), 0.05, 0.006, 20, 0.5)))
    if gym:
        flesh = skin(face, "#b8432f", [])
        bare_arms = both(lambda s: limb([(s * 0.185, 1.255, -0.01), (s * 0.27, 1.03, -0.01), (s * 0.305, 0.8, 0.02)], [0.066, 0.052, 0.045]))
        objs.append(part("sleeve", bare_arms, (-0.4, 0.7, -0.13), (0.4, 1.36, 0.13), 0.0085, flesh, 1600))
        objs.append(part("sleeve", lambda p: np.maximum(both(lambda s: limb([(s * 0.293, 0.88, 0.008), (s * 0.309, 0.78, 0.022)], [0.058, 0.056]))(p), np.abs(p[..., 1] - 0.835) - 0.03), (-0.4, 0.76, -0.08), (0.4, 0.92, 0.11), 0.0075, fabric("#f0c63c", "#dcb02e", "fleece"), 500))
        # A headband, for all the sweat to come
        ringy = lambda p: np.maximum(np.maximum(ellipsoid((0, 1.6, 0.014), (0.156, 0.16, 0.17))(p), 0.0 - ellipsoid((0, 1.6, 0.014), (0.13, 0.15, 0.145))(p)), np.abs(p[..., 1] - 1.652 + 0.12 * p[..., 2]) - 0.021)
        objs.append(part("hat", ringy, (-0.18, 1.58, -0.18), (0.18, 1.72, 0.21), 0.0062, fabric("#f0c63c", "#dcb02e", "fleece"), 1300))
    else:
        objs.append(part("robe", torso, (-0.4, 0.36, -0.31), (0.4, 1.42, 0.37), 0.0088, robe_mat, 5200))
        objs.append(part("sleeve", ripple(arms, wrinkles), (-0.42, 0.7, -0.14), (0.42, 1.36, 0.14), 0.0085, robe_mat, 3000))
        objs.append(part("collar", collar, (-0.18, 1.0, -0.12), (0.18, 1.4, 0.25), 0.008, robe_mat if beach or camp or safari else fabric(*lining, "fleece"), 1100))
        if not beach and not camp and not safari:  # turned-back cuffs in the lining's colour
            cuffs = both(lambda s: strip((s * 0.309, 0.862, 0.016), (s * 0.314, 0.792, 0.023), 0.075, 0.079, 0.0095))
            objs.append(part("sleeve", cuffs, (-0.42, 0.74, -0.1), (0.42, 0.92, 0.14), 0.0075, fabric(*lining, "fleece"), 1200))
        else:
            cuffs = both(lambda s: strip((s * 0.311, 0.83, 0.019), (s * 0.314, 0.795, 0.023), 0.075, 0.077, 0.0065))
            objs.append(part("sleeve", cuffs, (-0.42, 0.74, -0.1), (0.42, 0.92, 0.14), 0.0068, robe_mat, 900))
        # Patch pockets, one with a biscuit in it
        side = lambda p, s: np.array((0, 0, 0))
        low = 0.84 if beach or camp or safari else 0.71

        def pocket(p):
            x, y = np.abs(p[..., 0]) - 0.195, p[..., 1] - low
            flat_ = np.maximum(np.abs(x) - 0.052, np.abs(y) - 0.055)
            return smooth_max(np.maximum(flat_, robe(p, True) - 0.026), 0.02 - p[..., 2], 0.005)
        if camp or not beach:
            objs.append(part("robe", pocket, (-0.3, low - 0.09, 0.0), (0.3, low + 0.09, 0.36), 0.0075, robe_mat, 900))
        if not beach and not camp and not safari:
            flap = lambda p: np.maximum(np.maximum(np.abs(np.abs(p[..., 0]) - 0.195) - 0.056, np.abs(p[..., 1] - low - 0.05) - 0.011), np.maximum(robe(p, True) - 0.031, 0.02 - p[..., 2]))
            objs.append(part("robe", flap, (-0.3, low, 0.0), (0.3, low + 0.09, 0.36), 0.006, fabric(*lining, "fleece"), 500))
    cord = fabric(*lining, "fleece")

    def belt(p):  # sits on the cloth, and stops where the robe falls open
        x, y, z = p[..., 0], p[..., 1], p[..., 2]
        flat_ = np.stack([np.abs(robe(p, True) - 0.017) - 0.004, np.abs(y - 0.93 + 0.03 * z) - 0.019])
        d = np.linalg.norm(np.maximum(flat_, 0), axis=0) + np.minimum(flat_.max(0), 0) - 0.006
        return np.maximum(d, np.where(z > 0, 0.09 - np.abs(x), -1))
    tails = lambda p: np.minimum(limb([(0.1, 0.925, 0.325), (0.128, 0.82, 0.325), (0.122, 0.66, 0.3), (0.124, 0.63, 0.295)], [0.017, 0.014, 0.017, 0.022])(p), limb([(-0.1, 0.925, 0.325), (-0.118, 0.86, 0.33), (-0.128, 0.75, 0.31), (-0.128, 0.72, 0.305)], [0.017, 0.014, 0.017, 0.022])(p))
    if camp:
        # Badges he awarded himself, sewn on wherever there was room
        for x, y, r, col in ((0.115, 1.16, 0.026, "#b8402c"), (0.165, 1.13, 0.023, "#2f7f8c"), (0.125, 1.095, 0.025, "#e0ab30"), (0.18, 1.06, 0.022, "#5b8d3a"), (0.14, 1.025, 0.026, "#8a5296"), (-0.14, 1.12, 0.032, "#e06a35"), (0.17, 0.985, 0.022, "#b8402c")):
            t = (1.3 - y) / 0.9
            rx, rz = 0.21 + 0.075 * math.sin(min(t * 1.7, 1) * math.pi / 2) + 0.03 * t, 0.14 + 0.11 * math.exp(-((y - 0.95) / 0.2) ** 2) + 0.03 * t
            z = 0.03 * math.exp(-((y - 0.95) / 0.22) ** 2) + rz * math.sqrt(1 - (x / rx) ** 2) + 0.012
            out = np.array((x / rx ** 2, 0, z / rz ** 2)); out /= np.linalg.norm(out)
            disc = lambda rad, off: (lambda p: _disc(p, np.array((x, y, z)) + out * off, out, rad))
            for rad, off, c in ((r, 0, "#f0e6cc"), (r * 0.76, 0.006, col)):
                objs.append(part("hoodie", disc(rad, off), (x - 0.05, y - 0.05, z - 0.05), (x + 0.05, y + 0.05, z + 0.05), 0.0045, kit.cloth(c), 130))
        # Neckerchief with a wooden toggle
        scarf = blend(0.012, limb([(-0.115, 1.335, -0.02), (-0.09, 1.315, 0.09), (0.0, 1.235, 0.155), (0.09, 1.315, 0.09), (0.115, 1.335, -0.02), (0.0, 1.35, -0.11), (-0.115, 1.335, -0.02)], [0.03] * 7),
                      limb([(0, 1.22, 0.16), (-0.03, 1.13, 0.2), (-0.055, 1.06, 0.235)], [0.02, 0.03, 0.012]), limb([(0, 1.22, 0.16), (0.03, 1.14, 0.2), (0.05, 1.08, 0.23)], [0.02, 0.03, 0.012]))
        objs.append(part("collar", scarf, (-0.17, 1.02, -0.16), (0.17, 1.4, 0.28), 0.0075, striped("#c8452f", "#e8b83a", 0.03), 1100))
        objs.append(part("collar", limb([(0, 1.232, 0.165), (0, 1.195, 0.18)], [0.027, 0.027]), (-0.05, 1.14, 0.1), (0.05, 1.29, 0.24), 0.006, kit.wood("#a87a4a", "#6a4526"), 200))
    if not beach and not camp and not gym and not safari:
        objs.append(part("belt", lambda p: np.minimum(belt(p), tails(p)), (-0.36, 0.56, -0.32), (0.36, 1.0, 0.36), 0.0078, cord, 1500))

    for s in (1, -1):
        objs.append(part("hand", hand(s, (s * 0.315, 0.77, 0.025), sk, 1.22), (s * 0.315 - 0.11, 0.55, -0.09), (s * 0.315 + 0.11, 0.88, 0.16), 0.005, sk, 1100))

    if camp or safari:
        # Walking boots that have never walked
        boot = both(lambda s: blend(0.025, ellipsoid((s * 0.114, 0.062, 0.045), (0.066, 0.052, 0.135)), limb([(s * 0.108, 0.15, -0.012), (s * 0.108, 0.07, -0.02)], [0.07, 0.068])))
        objs.append(part("feet", boot, (-0.22, -0.01, -0.13), (0.22, 0.24, 0.22), 0.0075, kit.cloth("#7a4a28", "#59331a", 90), 1100))
        sole = both(lambda s: lambda p: np.maximum(ellipsoid((s * 0.114, 0.02, 0.042), (0.074, 0.09, 0.15))(p), np.abs(p[..., 1] - 0.014) - 0.018))
        objs.append(part("feet", sole, (-0.21, -0.02, -0.14), (0.21, 0.06, 0.23), 0.007, kit.gloss("#3a2a1e", 0.7, 0.3), 420))
        lace = both(lambda s: lambda p: np.minimum.reduce([limb([(s * 0.114 - 0.03, 0.105 + i * 0.022, 0.105 - i * 0.022), (s * 0.114 + 0.03, 0.105 + i * 0.022, 0.105 - i * 0.022)], [0.008, 0.008])(p) for i in range(3)]))
        objs.append(part("feet", lace, (-0.18, 0.08, 0.02), (0.18, 0.18, 0.14), 0.005, flatmat("#e8b83a"), 400))
    if safari:
        # A bush hat pinned up on one side, and binoculars he holds the wrong way round
        felt = fabric("#c79a5c", "#a87c42", "wool")
        tip = lambda p: p[..., 1] - 0.07 * p[..., 2]

        def brim(p):
            q = np.hypot(p[..., 0], p[..., 2] + 0.01)
            side = np.clip((p[..., 0] - 0.1) / 0.16, 0, 1) * np.clip(1.2 - np.abs(p[..., 2]) / 0.17, 0, 1)
            rise = 1.683 + 0.03 * np.sin(np.arctan2(p[..., 0], p[..., 2]) * 2 + 1.2) * np.clip(q / 0.2 - 0.7, 0, 1) - 0.12 * np.maximum(0, q - 0.17) + 0.9 * side * np.maximum(0, q - 0.155)
            return np.maximum(q - 0.292 + 0.03 * side, np.abs(tip(p) - rise) - 0.0085 - 0.006 * side)
        crown = lambda p: np.maximum(ellipsoid((0, 1.69, -0.012), (0.163, 0.182, 0.172))(p) + 0.028 * np.exp(-(p[..., 0] / 0.035) ** 2) * np.clip((p[..., 1] - 1.8) / 0.05, 0, 1), 1.68 - tip(p))
        objs.append(part("hat", blend(0.02, brim, crown), (-0.32, 1.58, -0.33), (0.32, 1.92, 0.32), 0.0076, felt, 3200))
        band = lambda p: np.maximum(ellipsoid((0, 1.69, -0.012), (0.17, 0.19, 0.179))(p), np.abs(tip(p) - 1.722) - 0.02)
        objs.append(part("hat", band, (-0.2, 1.66, -0.22), (0.2, 1.8, 0.2), 0.0072, kit.cloth("#2f7f7a", "#236460", 150), 900))
        for x, c, long_ in ((0.0, "#e0573a", 0.0), (-0.02, "#eab54a", 0.03)):
            objs.append(part("hat", lambda p, x=x, k=long_: np.maximum(limb([(-0.168, 1.72, 0.01 + x), (-0.215, 1.83 + k * 0.5, -0.03 + x), (-0.225, 1.93 + k, -0.09 + x)], [0.01, 0.024, 0.004])(p), np.abs(p[..., 0] + 0.17 + 0.42 * (p[..., 1] - 1.72) - 0.9 * np.maximum(0, p[..., 1] - 1.85) ** 1.5) - 0.007), (-0.27, 1.7, -0.15), (-0.14, 1.99, 0.06), 0.005, kit.gloss(c, 0.55, 0.05), 420))
        z = 0.31
        tubes = both(lambda s: limb([(s * 0.036, 1.155, z - 0.055), (s * 0.038, 1.1, z - 0.02), (s * 0.042, 1.045, z + 0.018)], [0.022, 0.026, 0.036]))
        objs.append(part("collar", blend(0.008, tubes, limb([(-0.03, 1.105, z - 0.022), (0.03, 1.105, z - 0.022)], [0.015, 0.015])), (-0.1, 0.98, z - 0.12), (0.1, 1.2, z + 0.08), 0.0056, kit.gloss("#3a3432", 0.3, 0.15), 1300))
        objs.append(part("collar", both(lambda s: lambda p: np.maximum(np.abs(limb([(s * 0.041, 1.052, z + 0.013), (s * 0.0425, 1.036, z + 0.025)], [0.037, 0.038])(p)) - 0.004, 1.03 - p[..., 1] + 0.0 * p[..., 0])), (-0.1, 0.98, z - 0.05), (0.1, 1.1, z + 0.08), 0.005, kit.gloss("#e0b04a", 0.2, 0.1), 500))
        strap_ = both(lambda s: limb([(s * 0.04, 1.16, z - 0.055), (s * 0.095, 1.27, 0.135), (s * 0.115, 1.345, 0.02), (s * 0.075, 1.375, -0.09)], [0.0075] * 4))
        objs.append(part("collar", strap_, (-0.15, 1.12, -0.12), (0.15, 1.41, 0.29), 0.005, kit.cloth("#7a4528"), 700))
    elif camp:
        # A beret far too small for him
        tilt = lambda p: (p - np.array((-0.025, 1.725, 0.0))) @ np.array([[0.95, 0.31, 0], [-0.31, 0.95, -0.1], [0, 0.1, 0.99]]).T
        beret = lambda p: ellipsoid((-0.02, 0.022, 0), (0.158, 0.048, 0.15))(tilt(p))
        objs.append(part("hat", ripple(beret, lambda p: 0.004 * np.sin(np.arctan2(p[..., 0], p[..., 2]) * 7)), (-0.23, 1.63, -0.19), (0.2, 1.84, 0.19), 0.0068, kit.cloth("#4e6b34", "#374d24", 120), 1500))
        rim = lambda p: np.sqrt((np.hypot(tilt(p)[..., 0], tilt(p)[..., 2]) - 0.118) ** 2 + (tilt(p)[..., 1] + 0.012) ** 2) - 0.013
        objs.append(part("hat", rim, (-0.2, 1.62, -0.17), (0.17, 1.8, 0.17), 0.006, kit.cloth("#33251a"), 700))
        objs.append(part("hat", ellipsoid((0.045, 1.715, 0.133), (0.026, 0.03, 0.012)), (0.0, 1.67, 0.1), (0.09, 1.76, 0.17), 0.0045, kit.gloss("#e0b04a", 0.25, 0.4), 300))
    elif gym:
        # Enormous white trainers, box-fresh
        objs += trainers(0.112, 0.15, 0.06, kit.gloss("#f0ece0", 0.4, 0.1), kit.gloss("#d8452f", 0.6, 0.15), flatmat("#2f8f96"), kit.gloss("#fbf8f0", 0.35, 0.05), 0.02)
    elif beach:
        # Flip-flops, and a straw hat that has seen better days
        foot = both(lambda s: blend(0.03, ellipsoid((s * 0.112, 0.055, 0.05), (0.05, 0.035, 0.12)), ellipsoid((s * 0.108, 0.075, -0.02), (0.046, 0.05, 0.055))))
        objs.append(part("feet", foot, (-0.2, 0.0, -0.12), (0.2, 0.16, 0.2), 0.007, skin(face, "#b8432f", []), 800))
        sole = both(lambda s: lambda p: np.maximum(ellipsoid((s * 0.114, 0.02, 0.045), (0.066, 0.09, 0.15))(p), np.abs(p[..., 1] - 0.014) - 0.014))
        objs.append(part("feet", sole, (-0.21, -0.01, -0.13), (0.21, 0.05, 0.22), 0.007, kit.gloss("#d9693f", 0.6, 0.3), 420))
        strap = both(lambda s: blend(0.004, *[limb([(s * 0.112, 0.085, 0.115), (s * 0.112 + d, 0.09, 0.05), (s * 0.112 + d * 1.35, 0.03, 0.0)], [0.009] * 3) for d in (-0.042, 0.042)]))
        objs.append(part("feet", strap, (-0.2, 0.0, -0.03), (0.2, 0.12, 0.15), 0.005, kit.gloss("#2f6f7c", 0.5), 500))
        straw = kit.printed("straw", _straw(), (0.07, 0.07), 0.95, 0.35, 0.3)
        tip = lambda p: p[..., 1] - 0.09 * p[..., 2]  # pushed back a little

        def brim(p):
            q = np.hypot(p[..., 0], p[..., 2] + 0.01)
            wave = 0.012 * np.sin(np.arctan2(p[..., 0], p[..., 2]) * 5) * np.clip(q / 0.2 - 0.6, 0, 1)
            return np.maximum(q - 0.285, np.abs(tip(p) - 1.695 + 0.35 * np.maximum(0, q - 0.16) ** 1.4 - wave) - 0.008)
        crown = lambda p: np.maximum(ellipsoid((0, 1.7, -0.015), (0.168, 0.17, 0.176))(p), 1.69 - tip(p))
        objs.append(part("hat", blend(0.02, brim, crown), (-0.31, 1.58, -0.33), (0.31, 1.92, 0.31), 0.0078, straw, 3000))
        band = lambda p: np.maximum(ellipsoid((0, 1.7, -0.015), (0.176, 0.18, 0.184))(p), np.abs(tip(p) - 1.735) - 0.022)
        objs.append(part("hat", band, (-0.2, 1.66, -0.22), (0.2, 1.8, 0.2), 0.0075, kit.cloth("#c8452f", "#9c3220", 150), 900))
    else:
        if rail:  # a nightcap that has a mind of its own
            sag = blend(0.035, limb([(0, 1.66, 0.0), (-0.015, 1.74, -0.01)], [0.148, 0.128]), limb([(-0.02, 1.76, -0.01), (-0.085, 1.875, -0.03), (-0.18, 1.9, -0.04), (-0.245, 1.8, -0.02)], [0.115, 0.078, 0.05, 0.03]))
            slope = lambda p: 1.672 + 0.28 * np.clip(p[..., 2], -0.12, 0.2) - p[..., 1]
            wrinkled = ripple(sag, lambda p: 0.0055 * np.sin(p[..., 0] * 46 - p[..., 1] * 62))
            objs.append(part("hat", lambda p: np.maximum(wrinkled(p), slope(p)), (-0.32, 1.6, -0.2), (0.2, 2.0, 0.2), 0.0066, striped("#f0e4ca", "#a83a3f", 0.042), 2600))
            hoop = lambda p: smooth_max(sag(p) - 0.013, np.abs(slope(p)) - 0.023, 0.014)
            objs.append(part("hat", hoop, (-0.2, 1.58, -0.21), (0.2, 1.78, 0.2), 0.0062, fabric("#f0dfb8", "#dcc692", "fleece"), 1300))
            tuft = lambda p: 0.006 * np.sin(p[..., 0] * 170) * np.sin(p[..., 1] * 160) * np.sin(p[..., 2] * 180)
            objs.append(part("hat", ripple(ellipsoid((-0.256, 1.765, -0.015), (0.048,) * 3), tuft), (-0.32, 1.7, -0.08), (-0.19, 1.83, 0.05), 0.0058, fabric("#f7ecd0", "#e6d3a4", "fleece"), 520))
            BOB[:] = [(-0.06, 1.84, -0.03), lambda p: (-0.05 - p[..., 0]) / 0.09 * (p[..., 1] > 1.69)]
        # Pink bunny slippers, obviously
        fluff = lambda p: 0.004 * np.sin(p[..., 0] * 210) * np.sin(p[..., 1] * 190) * np.sin(p[..., 2] * 170)
        pink = fabric("#f4ead8", "#e0cfb2", "fleece") if rail else fabric("#dd8c9a", "#c4707f", "fleece")
        slip = both(lambda s: blend(0.03, ellipsoid((s * 0.115, 0.055, 0.045), (0.068, 0.052, 0.14)), ellipsoid((s * 0.117, 0.085, 0.14), (0.064, 0.058, 0.068))))
        ear = both(lambda s: blend(0.008, *[limb([(s * 0.117 + d, 0.125, 0.12), (s * 0.117 + d * 1.7, 0.19, 0.085), (s * 0.117 + d * 2.4, 0.2, 0.035)], [0.014, 0.018, 0.009]) for d in (-0.024, 0.024)]))
        tail = both(lambda s: ellipsoid((s * 0.114, 0.075, -0.105), (0.026, 0.026, 0.024)))
        objs.append(part("feet", ripple(blend(0.012, slip, ear), fluff), (-0.23, -0.01, -0.13), (0.23, 0.24, 0.24), 0.0066, pink, 2400))
        inner = both(lambda s: blend(0.004, *[limb([(s * 0.117 + d * 1.15, 0.145, 0.125), (s * 0.117 + d * 1.75, 0.188, 0.101)], [0.0075, 0.0085]) for d in (-0.024, 0.024)]))
        objs.append(part("feet", ripple(tail, fluff), (-0.17, 0.03, -0.15), (0.17, 0.12, -0.06), 0.0062, fabric("#f6e6e2", "#ead2cf", "fleece"), 400))
        objs.append(part("feet", inner, (-0.2, 0.12, 0.07), (0.2, 0.21, 0.15), 0.0046, flatmat("#f0b9bd"), 260))
        dots = both(lambda s: lambda p: np.minimum(ellipsoid((s * 0.117 - 0.025, 0.11, 0.198), (0.009,) * 3)(p), np.minimum(ellipsoid((s * 0.117 + 0.025, 0.11, 0.198), (0.009,) * 3)(p), ellipsoid((s * 0.117, 0.088, 0.212), (0.011, 0.008, 0.009))(p))))
        objs.append(part("feet", dots, (-0.17, 0.07, 0.17), (0.17, 0.13, 0.23), 0.004, flatmat("#2a1714"), 200))
    bones = {
        "hips": ((0, 0.8, 0), (0, 0.98, 0), None), "chest": ((0, 0.98, 0), (0, 1.32, 0), "hips"), "head": ((0, 1.36, 0.0), (0, 1.75, 0.0), "chest"),
        "brow": ((0, 1.64, 0.14), (0, 1.69, 0.14), "head"), "tache": ((0, 1.47, 0.2), (0, 1.5, 0.2), "head"),
        "arm.L": ((0.2, 1.26, -0.01), (0.285, 1.02, -0.01), "chest"), "fore.L": ((0.285, 1.02, -0.01), (0.33, 0.62, 0.025), "arm.L"),
        "leg.L": ((0.1, 0.8, 0), (0.105, 0.46, 0.01), "hips"), "shin.L": ((0.105, 0.46, 0.01), (0.112, 0.1, 0.0), "leg.L"),
        "foot.L": ((0.112, 0.1, 0.0), (0.115, 0.04, 0.1), "shin.L"),
        "belly": ((0, 0.94, 0.2), (0, 0.98, 0.2), "chest"),
    }
    if not gym:
        bones["hem"] = ((0, 0.86, 0), (0, 0.9, 0), "hips")
    return objs, bones


def player():
    """The long-suffering host: lanky, big hoodie, beanie, permanent frown."""
    face = "#b87a55"
    sk = skin(face, "#9a3f2c", [((0, 1.375, 0.23), 0.06, 0.6), ((0.075, 1.375, 0.11), 0.065, 0.3), ((-0.075, 1.375, 0.11), 0.065, 0.3), ((0.12, 1.41, 0.02), 0.05, 0.4), ((-0.12, 1.41, 0.02), 0.05, 0.4)])
    lidm = skin("#a3674a", "#8a3f30", [])
    skull = blend(0.04, ellipsoid((0, 1.455, 0.025), (0.112, 0.118, 0.126)), ellipsoid((0, 1.36, 0.05), (0.09, 0.085, 0.095)), ellipsoid((0, 1.298, 0.085), (0.042, 0.032, 0.042)), limb([(0, 1.33, 0), (0, 1.16, -0.02)], [0.064, 0.074]))
    nose = limb([(0, 1.42, 0.13), (0, 1.402, 0.178), (0, 1.374, 0.212)], [0.019, 0.029, 0.039])
    ears = both(lambda s: carve(ellipsoid((s * 0.122, 1.4, 0.005), (0.026, 0.046, 0.032)), ellipsoid((s * 0.146, 1.402, 0.016), (0.014, 0.027, 0.017)), 0.007))
    head = blend(0.015, blend(0.03, skull, both(lambda s: ellipsoid((s * 0.066, 1.36, 0.1), (0.042, 0.034, 0.034)))), nose, ears)
    objs = [part("head", head, (-0.18, 1.12, -0.13), (0.18, 1.6, 0.31), 0.0055, sk, 3400)]
    objs += goggles(0.041, 1.447, 0.122, 0.041, lidm)
    objs.append(part("lips", limb([(-0.036, 1.318, 0.123), (-0.005, 1.311, 0.14), (0.03, 1.32, 0.132), (0.05, 1.338, 0.118)], [0.003, 0.0055, 0.005, 0.003]), (-0.06, 1.29, 0.09), (0.07, 1.36, 0.17), 0.0032, flatmat("#6e3526"), 360))
    hm = hair_mat("#1b110c", "#4b3020")
    brows = both(lambda s: limb([(s * 0.018, 1.497, 0.152), (s * 0.05, 1.507, 0.142), (s * 0.085, 1.494, 0.112)], [0.0075, 0.0095, 0.004]))
    tufts = both(lambda s: blend(0.01, limb([(s * 0.098, 1.49, 0.045), (s * 0.106, 1.42, 0.05), (s * 0.104, 1.365, 0.06)], [0.022, 0.017, 0.005]), limb([(s * 0.05, 1.49, 0.13), (s * 0.075, 1.475, 0.128), (s * 0.095, 1.45, 0.11)], [0.015, 0.012, 0.004]), limb([(s * 0.095, 1.45, -0.01), (s * 0.108, 1.39, -0.03), (s * 0.1, 1.33, -0.035)], [0.03, 0.026, 0.006])))
    back = blend(0.012, ellipsoid((0, 1.43, -0.045), (0.121, 0.095, 0.092)), *[limb([(x, 1.38, z), (x * 1.08, 1.335, z - 0.012), (x * 1.16, 1.3 + abs(x) * 0.12, z - 0.004)], [0.032, 0.024, 0.004]) for x, z in ((-0.085, -0.07), (-0.045, -0.095), (0.0, -0.102), (0.045, -0.095), (0.085, -0.07))])
    face_out = blend(0.02, ellipsoid((0, 1.42, 0.09), (0.13, 0.12, 0.09)), limb([(0, 1.3, 0.04), (0, 1.2, 0.02)], [0.075, 0.08]))
    tufts = blend(0.012, tufts, carve(back, face_out, 0.012))
    grain = lambda p: 0.004 * (np.abs(np.sin(np.arctan2(p[..., 0], -p[..., 2] - 0.0) * 11 + p[..., 1] * 14)) - 0.6)
    objs.append(part("brow", ripple(brows, grain), (-0.11, 1.46, 0.08), (0.11, 1.53, 0.19), 0.004, hm, 800))
    objs.append(part("hair", ripple(tufts, grain), (-0.17, 1.26, -0.16), (0.17, 1.55, 0.19), 0.005, hm, 2600))
    objs += gob((0, 1.288, 0.108), (0.056, 0.05, 0.045))

    # Knitted beanie with a bobble
    knit = fabric("#c4583a", "#a34428", "wool")
    dome = carve(ellipsoid((0, 1.488, 0.008), (0.133, 0.142, 0.146)), lambda p: p[..., 1] - 1.488 - 0.12 * p[..., 2], 0.01)
    rib = lambda p: 0.0055 * (np.abs(np.sin(np.arctan2(p[..., 0], p[..., 2]) * 15)) - 0.6) * np.clip((1.66 - p[..., 1]) / 0.05, 0.1, 1)

    def cuff(p):
        y = p[..., 1] - 1.497 - 0.12 * p[..., 2]
        k = np.sqrt((p[..., 0] / 0.133) ** 2 + ((p[..., 2] - 0.008) / 0.147) ** 2)
        return np.sqrt(((k - 1) * 0.14) ** 2 + (y * 0.55) ** 2) - 0.0165
    objs.append(part("hat", lift(0.02, ripple(blend(0.004, dome, cuff), rib)), (-0.18, 1.42, -0.19), (0.18, 1.67, 0.2), 0.0052, knit, 5200))
    pom = lambda p: 0.007 * np.sin(p[..., 0] * 170) * np.sin(p[..., 1] * 150 + 1) * np.sin(p[..., 2] * 160)
    objs.append(part("hat", lift(0.02, ripple(ellipsoid((0, 1.67, 0.0), (0.05, 0.047, 0.05)), pom)), (-0.075, 1.6, -0.075), (0.075, 1.75, 0.075), 0.005, fabric("#efe4c6", "#d8caa4", "fleece"), 900))
    BOB[:] = [(0, 1.655, 0), lambda p: (p[..., 1] - 1.648) / 0.012]

    # A hoodie worn soft: ribbed hem and cuffs, a real hood, a pouch
    green, dark = fabric("#2f7a72", "#256159", "jersey"), fabric("#27665f", "#1d4f4a", "rib")
    trunk = blend(0.06, ellipsoid((0, 1.05, -0.005), (0.165, 0.15, 0.108)), ellipsoid((0, 0.84, 0.008), (0.168, 0.15, 0.13)), both(lambda s: limb([(s * 0.05, 1.17, -0.02), (s * 0.145, 1.115, -0.01)], [0.05, 0.062])))
    body = cut(trunk, (0, 0.73, 0), (0, -1, 0))
    slouch = creases(((0.1, 0.79, 0.05), (0.2, 1, 0), 0.05, 0.009, 19, 0.4), ((0.12, 1.02, 0.05), (0.8, 1, 0), 0.05, 0.007, 20, 0.4))
    objs.append(part("hoodie", ripple(body, slouch), (-0.25, 0.68, -0.18), (0.25, 1.24, 0.18), 0.0082, green, 3000))
    waist = lambda p: smooth_max(np.sqrt((p[..., 0] / 0.178) ** 2 + ((p[..., 2] - 0.006) / 0.138) ** 2) * 0.15 - 0.15, np.abs(p[..., 1] - 0.722) - 0.036, 0.012)
    ribs = lambda p: 0.0028 * np.sin(np.arctan2(p[..., 0], p[..., 2]) * 32)
    objs.append(part("hoodie", ripple(waist, ribs), (-0.22, 0.66, -0.17), (0.22, 0.79, 0.18), 0.0062, dark, 1300))
    hood = blend(0.03, limb([(-0.07, 1.165, 0.075), (-0.105, 1.2, 0.0), (-0.09, 1.225, -0.07), (0, 1.215, -0.125), (0.09, 1.225, -0.07), (0.105, 1.2, 0.0), (0.07, 1.165, 0.075)], [0.022, 0.034, 0.045, 0.055, 0.045, 0.034, 0.022]), ellipsoid((0, 1.145, -0.13), (0.1, 0.09, 0.05)))
    hood = carve(hood, ellipsoid((0, 1.235, -0.105), (0.07, 0.03, 0.03)), 0.015)
    objs.append(part("hood", ripple(hood, creases(((0.05, 1.15, -0.15), (0.6, 1, 0), 0.06, 0.007, 20, 0.2))), (-0.17, 1.02, -0.2), (0.17, 1.3, 0.12), 0.0076, green, 1600))
    pouch = lambda p: smooth_max(trunk(p) - 0.013, np.maximum(np.abs(p[..., 1] - 0.81) - 0.05, np.maximum(np.abs(p[..., 0]) - 0.1 + 0.55 * np.maximum(0, p[..., 1] - 0.805), 0.03 - p[..., 2])), 0.006)
    objs.append(part("hoodie", pouch, (-0.13, 0.73, 0.04), (0.13, 0.9, 0.18), 0.0066, fabric("#2b7068", "#235a53", "jersey"), 700))
    strings = both(lambda s: limb([(s * 0.035, 1.15, 0.088), (s * 0.045, 1.09, 0.116), (s * 0.041, 1.0, 0.12)], [0.0055, 0.0055, 0.0055]))
    objs.append(part("hood", strings, (-0.07, 0.97, 0.05), (0.07, 1.19, 0.15), 0.0042, fabric("#efe4c6", "#d8caa4", "wool"), 420))
    objs.append(part("hood", both(lambda s: limb([(s * 0.041, 1.005, 0.12), (s * 0.04, 0.985, 0.121)], [0.0085, 0.0085])), (-0.07, 0.96, 0.08), (0.07, 1.03, 0.15), 0.0042, kit.gloss("#c9c4bb", 0.3, 0.1), 200))
    arms = cut(both(lambda s: limb([(s * 0.155, 1.105, -0.01), (s * 0.215, 0.89, -0.015), (s * 0.237, 0.67, 0.017)], [0.062, 0.053, 0.043])), (0.235, 0.7, 0.014), (0, -1, 0.1))
    arms = ripple(arms, creases(((0.215, 0.89, 0.02), (0.25, 1, 0), 0.07, 0.0095, 21, 0.5), ((0.23, 0.765, 0.0), (0.1, 1, 0), 0.035, 0.008, 22, 0.35), ((0.16, 1.08, 0.0), (1, 0.7, 0), 0.045, 0.006, 21, 0.3)))
    objs.append(part("sleeve", arms, (-0.32, 0.66, -0.1), (0.32, 1.19, 0.1), 0.0078, green, 2600))
    cuffs = both(lambda s: ripple(strip((s * 0.2345, 0.712, 0.013), (s * 0.238, 0.657, 0.018), 0.042, 0.037, 0.0115, 0.006), lambda p: 0.002 * np.sin(np.arctan2(p[..., 0] - s * 0.236, p[..., 2] - 0.015) * 16)))
    objs.append(part("sleeve", cuffs, (-0.31, 0.63, -0.06), (0.31, 0.74, 0.09), 0.0056, dark, 1300))
    for s in (1, -1):
        objs.append(part("hand", hand(s, (s * 0.241, 0.64, 0.02), sk, 1.0), (s * 0.241 - 0.09, 0.46, -0.07), (s * 0.241 + 0.09, 0.73, 0.13), 0.0046, sk, 1000))

    # Jeans with turn-ups, canvas trainers
    denim = fabric("#486389", "#35496a", "denim")
    legs = both(lambda s: blend(0.04, limb([(s * 0.078, 0.72, 0), (s * 0.085, 0.4, 0.008), (s * 0.087, 0.1, -0.008)], [0.088, 0.064, 0.06]), ellipsoid((s * 0.04, 0.72, 0), (0.115, 0.07, 0.11))))
    legs = ripple(cut(legs, (0, 0.13, 0), (0, -1, 0)), creases(((0.086, 0.26, 0.0), (0, 1, 0), 0.06, 0.009, 22, 0.35), ((0.085, 0.4, 0.04), (0.2, 1, 0), 0.05, 0.008, 24, 0.5), ((0.06, 0.64, 0.08), (0.7, 1, 0), 0.05, 0.006, 24, 0.3)))
    objs.append(part("legs", legs, (-0.21, 0.02, -0.15), (0.21, 0.82, 0.15), 0.0082, denim, 2800))
    turn = both(lambda s: strip((s * 0.087, 0.215, -0.006), (s * 0.087, 0.15, -0.007), 0.063, 0.068, 0.0085))
    objs.append(part("legs", turn, (-0.19, 0.12, -0.1), (0.19, 0.25, 0.09), 0.007, fabric("#93a7c0", "#7f93ad", "twill"), 1100))
    objs += trainers(0.089, 0.125, 0.043, fabric("#b8402f", "#9c3224", "twill"), kit.gloss("#efe7d3", 0.6, 0.12), fabric("#f0e8d6", None, "wool"), kit.gloss("#efe7d3", 0.5, 0.08))
    bones = {
        "hips": ((0, 0.7, 0), (0, 0.86, 0), None), "chest": ((0, 0.86, 0), (0, 1.16, 0), "hips"), "head": ((0, 1.21, 0.0), (0, 1.6, 0.0), "chest"),
        "brow": ((0, 1.5, 0.13), (0, 1.54, 0.13), "head"),
        "arm.L": ((0.155, 1.105, -0.01), (0.215, 0.89, -0.015), "chest"), "fore.L": ((0.215, 0.89, -0.015), (0.245, 0.5, 0.02), "arm.L"),
        "leg.L": ((0.08, 0.7, 0), (0.085, 0.4, 0.008), "hips"), "shin.L": ((0.085, 0.4, 0.008), (0.088, 0.1, 0.0), "leg.L"),
        "foot.L": ((0.088, 0.1, 0.0), (0.09, 0.04, 0.1), "shin.L"),
    }
    return objs, bones


def ring(c, radius, tube, squash=1.0):
    """A hoop facing forwards, for spectacles."""
    c = np.array(c, float)

    def f(p):
        d = p - c
        k = np.sqrt(d[..., 0] ** 2 + (d[..., 1] / squash) ** 2) - radius
        return np.sqrt(k ** 2 + d[..., 2] ** 2) - tube
    return f


def landlady(ranger=False, pearl=False):
    """Mrs. Crumb: small, stout, immaculate, and never impressed. Or Ranger
    Fern, who keeps the woods the same way."""
    face = "#96603f" if ranger else "#ecc0a0" if pearl else "#e0ab8a"
    sk = skin(face, "#b8503f", [((0, 1.258, 0.19), 0.05, 0.4), ((0.075, 1.24, 0.11), 0.055, 0.5), ((-0.075, 1.24, 0.11), 0.055, 0.5)])
    lidm = skin("#7d4d33", "#6a3a28", []) if ranger else skin("#d9a78e", "#b87a6c", []) if pearl else skin("#8f86a6", "#8a6f90", [])
    skull = blend(0.04, ellipsoid((0, 1.325, 0.025), (0.108, 0.112, 0.122)), ellipsoid((0, 1.232, 0.045), (0.103, 0.08, 0.096)),
                  ellipsoid((0, 1.17, 0.08), (0.045, 0.032, 0.044)), limb([(0, 1.2, 0), (0, 1.03, -0.02)], [0.07, 0.076]))
    nose = blend(0.012, limb([(0, 1.29, 0.13), (0, 1.262, 0.175), (0, 1.264, 0.2)], [0.014, 0.022, 0.021]), both(lambda s: ellipsoid((s * 0.018, 1.256, 0.178), (0.014, 0.012, 0.016))))
    ears = both(lambda s: carve(ellipsoid((s * 0.114, 1.28, 0.01), (0.018, 0.034, 0.025)), ellipsoid((s * 0.13, 1.282, 0.018), (0.01, 0.02, 0.013)), 0.005))
    head = blend(0.015, blend(0.03, skull, both(lambda s: ellipsoid((s * 0.076, 1.225, 0.09), (0.052, 0.044, 0.044)))), nose, ears)
    objs = [part("head", head, (-0.16, 0.99, -0.13), (0.16, 1.47, 0.25), 0.0055, sk, 2800)]
    objs += goggles(0.046, 1.308, 0.118, 0.037, lidm)
    if pearl:
        objs.append(part("lips", limb([(-0.04, 1.209, 0.126), (-0.02, 1.193, 0.141), (0, 1.189, 0.146), (0.02, 1.193, 0.141), (0.04, 1.209, 0.126)], [0.005, 0.009, 0.011, 0.009, 0.005]), (-0.05, 1.17, 0.1), (0.05, 1.23, 0.18), 0.004, flatmat("#7a3a30" if ranger else "#d2486a" if pearl else "#a5303a"), 260))
    else:
        objs.append(part("lips", limb([(-0.022, 1.185, 0.13), (0, 1.196, 0.144), (0.022, 1.185, 0.13)], [0.007, 0.012, 0.007]), (-0.05, 1.17, 0.1), (0.05, 1.23, 0.18), 0.004, flatmat("#7a3a30" if ranger else "#a5303a"), 260))
    objs += gob((0, 1.163, 0.108), (0.046, 0.044, 0.043))
    # A set of stiff silver curls
    def curls(p):  # rows of rollers, brushed out
        a = np.arctan2(p[..., 0], p[..., 2] + 0.01)
        h = p[..., 1] * 26 + 0.5 * np.sin(a * 3)
        return 0.011 * (np.abs(np.sin(h * math.pi / 2)) ** 0.6 * np.abs(np.sin(a * 5.5 + np.floor(h / 2) * 1.6)) ** 0.5 - 0.6)
    hm = hair_mat("#1d1410", "#50352a") if ranger else hair_mat("#d3cdcf", "#faf6f2") if pearl else hair_mat("#a3a3b0", "#e6e3e2")
    cap_ = carve(ellipsoid((0, 1.345, -0.012), (0.134, 0.13, 0.137)), limb([(0, 1.3, 0.17), (0, 1.22, 0.1)], [0.095, 0.115]), 0.02)
    objs.append(part("hair", ripple(blend(0.02, cap_, ellipsoid((0, 1.455, -0.045), (0.075, 0.055, 0.07))), curls), (-0.17, 1.17, -0.18), (0.17, 1.55, 0.17), 0.005, hm, 5000))
    brows = both(lambda s: limb([(s * 0.02, 1.372, 0.138), (s * 0.05, 1.388, 0.13), (s * 0.085, 1.376, 0.1)], [0.006, 0.007, 0.003]))
    objs.append(part("brow", brows, (-0.1, 1.345, 0.07), (0.1, 1.41, 0.17), 0.0036, hair_mat("#17100d", "#33211a") if ranger else hair_mat("#6b6874", "#8d8a94"), 500))
    # Winged spectacles
    specs = lambda s: blend(0.004, ring((s * 0.051, 1.306, 0.16), 0.045, 0.0052, 0.92), limb([(s * 0.088, 1.33, 0.157), (s * 0.118, 1.356, 0.142)], [0.008, 0.004]), limb([(s * 0.098, 1.32, 0.15), (s * 0.115, 1.3, 0.02)], [0.0045, 0.0035]))
    if not ranger:
        objs.append(part("specs", blend(0.003, both(specs), limb([(-0.01, 1.306, 0.165), (0.01, 1.306, 0.165)], [0.005, 0.005])), (-0.14, 1.23, 0.0), (0.14, 1.38, 0.19), 0.0034, kit.gloss("#2f8f96" if pearl else "#5b1f33", 0.3, 0.6), 1500))
    # Plum cardigan over a cream blouse, heather tweed skirt
    plum = fabric("#57704a", "#465c3a", "twill") if ranger else fabric("#cc5a96", "#b04580", "fleece") if pearl else fabric("#7d3c5c", "#642d49", "wool")
    trim = fabric("#4a6040", "#3c5033", "twill") if ranger else flatmat("#f3eee2") if pearl else fabric("#6a2f4c", "#54233c", "rib")
    body = blend(0.06, ellipsoid((0, 0.95, -0.005), (0.158, 0.13, 0.112)), ellipsoid((0, 0.86, 0.05), (0.158, 0.1, 0.118)), ellipsoid((0, 0.7, 0.005), (0.18, 0.14, 0.142)))
    body = cut(blend(0.03, body, both(lambda s: limb([(s * 0.05, 1.045, -0.02), (s * 0.138, 1.005, -0.01)], [0.045, 0.058]))), (0, 0.6, 0), (0, -1, 0))
    gap = lambda p: np.abs(p[..., 0]) - 0.004 - 0.36 * np.maximum(0, p[..., 1] - 0.88)
    slit = lambda p: np.maximum(gap(p), 0.03 - p[..., 2])
    tucks = creases(((0.13, 0.93, 0.05), (0.7, 1, 0), 0.05, 0.007, 22, 0.4), ((0.12, 0.7, 0.05), (0.2, 1, 0), 0.05, 0.007, 21, 0.4))
    objs.append(part("hoodie", ripple(carve(body, slit, 0.006), tucks), (-0.25, 0.5, -0.18), (0.25, 1.12, 0.21), 0.0078, plum, 3400))
    # The front edge, turned over and buttoned
    edge = lambda p: smooth_max(np.maximum(np.abs(body(p)) - 0.0075, np.abs(gap(p) - 0.009) - 0.012), 0.03 - p[..., 2], 0.003)
    objs.append(part("hoodie", edge, (-0.14, 0.58, 0.02), (0.14, 1.1, 0.22), 0.0058, trim, 1300))
    if not pearl:
        for h in (0.86, 0.775, 0.69):
            z = max((z for z in np.linspace(0.05, 0.24, 80) if body(np.array([0.012, h, z])) < 0), default=0.15)
            objs.append(part("hoodie", ellipsoid((0.013, h, z + 0.008), (0.0125, 0.0125, 0.007)), (-0.01, h - 0.02, z - 0.02), (0.035, h + 0.02, z + 0.03), 0.004, kit.gloss("#c99a4a" if ranger else "#f0e2c4", 0.25, 0.1), 160))
        objs.append(part("hoodie", lambda p: smooth_max(np.maximum(body(p) - 0.009, slit(p) * -1), np.abs(p[..., 1] - 0.622) - 0.02, 0.006), (-0.25, 0.58, -0.18), (0.25, 0.67, 0.21), 0.0066, trim, 1100))
    blouse = blend(0.05, ellipsoid((0, 0.95, -0.005), (0.147, 0.123, 0.103)), ellipsoid((0, 0.86, 0.046), (0.146, 0.09, 0.11)), ellipsoid((0, 0.7, 0.005), (0.165, 0.12, 0.13)))
    cream = fabric("#efe4ca", "#ddd0b2", "jersey")
    objs.append(part("vest", blouse, (-0.2, 0.55, -0.16), (0.2, 1.1, 0.2), 0.0095, cream, 900))
    # A round collar, lying flat, pressed this morning
    lap = lambda p: np.maximum(np.maximum(np.abs(body(p) - 0.006) - 0.0065, both(lambda s: ellipsoid((s * 0.047, 1.045, 0.03), (0.062, 0.085, 0.1)))(p)), 0.006 - np.abs(p[..., 0]))
    neck_ = both(lambda s: limb([(s * 0.035, 1.055, 0.062), (s * 0.098, 1.062, 0.0), (s * 0.084, 1.062, -0.082), (0, 1.056, -0.114)], [0.009, 0.02, 0.031, 0.034]))
    flap = lambda p: smin(lap(p), neck_(p), 0.008)
    objs.append(part("collar", flap, (-0.14, 0.94, -0.16), (0.14, 1.14, 0.16), 0.0052, cream if not pearl else plum, 1100))
    beads = None
    for i in range(13):
        a = math.radians(-78 + 13 * i)
        b = ellipsoid((math.sin(a) * 0.076, 1.05 - 0.062 * math.cos(a) ** 2, 0.024 + 0.1 * math.cos(a)), (0.0112,) * 3)
        beads = b if beads is None else (lambda p, x=beads, y=b: np.minimum(x(p), y(p)))
    if ranger:
        objs.append(part("collar", limb([(0, 1.03, 0.098), (0, 0.97, 0.125), (0, 0.9, 0.16)], [0.014, 0.017, 0.02], 0.6), (-0.04, 0.86, 0.06), (0.04, 1.06, 0.2), 0.005, fabric("#a05a2c", "#874a24", "jersey"), 400))
        objs.append(part("hoodie", ellipsoid((0.085, 0.97, 0.098), (0.024, 0.028, 0.012)), (0.04, 0.92, 0.06), (0.13, 1.02, 0.14), 0.0045, kit.gloss("#e0b04a", 0.25, 0.4), 260))
        straw = fabric("#b98d59", "#a27a49", "wool")
        wide = lambda p: np.maximum(np.hypot(p[..., 0], p[..., 2] + 0.0) - 0.235, np.abs(p[..., 1] - 1.4 - 0.1 * p[..., 2] * 0 - 0.02 * np.cos(2 * np.arctan2(p[..., 0], p[..., 2]))) - 0.008)
        top = blend(0.02, limb([(0, 1.42, -0.005), (0, 1.5, -0.005)], [0.122, 0.1]), ellipsoid((0, 1.56, -0.005), (0.05, 0.06, 0.05)))
        dents = both(lambda s: ellipsoid((s * 0.075, 1.59, 0.06), (0.045, 0.06, 0.045)))
        objs.append(part("hat", lift(0.045, blend(0.015, wide, lambda p: np.maximum(carve(top, dents, 0.02)(p), 1.395 - p[..., 1]))), (-0.25, 1.38, -0.25), (0.25, 1.71, 0.25), 0.0064, straw, 3200))
        objs.append(part("hat", lift(0.045, lambda p: np.maximum(limb([(0, 1.42, -0.005), (0, 1.5, -0.005)], [0.129, 0.107])(p), np.abs(p[..., 1] - 1.43) - 0.016)), (-0.15, 1.43, -0.15), (0.15, 1.52, 0.15), 0.0065, fabric("#5a3420", "#46271a", "jersey"), 700))
    elif pearl:
        band = lambda p: smooth_max(ellipsoid((0, 1.35, -0.008), (0.143, 0.16, 0.149))(p), np.abs(p[..., 1] - 1.4 - 0.1 * p[..., 2]) - 0.02, 0.01)
        objs.append(part("hat", ripple(band, lambda p: 0.0016 * np.sin(p[..., 1] * 520)), (-0.18, 1.34, -0.19), (0.18, 1.47, 0.19), 0.0052, fabric("#f0c63c", "#dcb02e", "fleece"), 1600))
        objs.append(part("collar", beads, (-0.1, 0.98, -0.02), (0.1, 1.08, 0.14), 0.0042, kit.gloss("#f3ead8", 0.2, 0.7), 900))
    else:
        objs.append(part("collar", beads, (-0.1, 0.98, -0.02), (0.1, 1.08, 0.14), 0.0042, kit.gloss("#f3ead8", 0.2, 0.7), 900))

    def skirt(p):
        x, y, z = p[..., 0], p[..., 1], p[..., 2]
        t = np.clip((0.66 - y) / 0.36, 0, 1)
        a = np.arctan2(x, z)
        k = np.sqrt((x / (0.175 + 0.05 * t)) ** 2 + (z / (0.14 + 0.045 * t)) ** 2) / (1 + 0.035 * t * np.sin(a * 12))
        return np.maximum(np.maximum((k - 1) * 0.16, y - 0.68), 0.3 - y)
    if not ranger and not pearl:
        objs.append(part("robe", skirt, (-0.26, 0.26, -0.22), (0.26, 0.72, 0.22), 0.009, tartan("tweed", "#8d7f70", "#665460", "#cdb184", 0.15), 2400))
    stock = fabric("#7d7050", "#665b3f", "twill") if ranger else fabric("#cc5a96", "#b04580", "fleece") if pearl else fabric("#b58d74", "#a27c65", "jersey")
    wide_ = (0.092, 0.075, 0.062) if ranger or pearl else (0.07, 0.053, 0.036)
    legs = both(lambda s: limb([(s * 0.075, 0.56, 0), (s * 0.078, 0.32, 0.004), (s * 0.08, 0.09, -0.01)], wide_))
    if ranger or pearl:
        legs = ripple(cut(legs, (0, 0.135, 0), (0, -1, 0)), creases(((0.08, 0.22, 0.0), (0, 1, 0), 0.05, 0.008, 22, 0.35), ((0.078, 0.34, 0.04), (0.2, 1, 0), 0.04, 0.007, 24, 0.5)))
    objs.append(part("legs", legs, (-0.19, 0.03, -0.13), (0.19, 0.67, 0.13), 0.0078, stock, 2000 if ranger or pearl else 900))
    if pearl:
        objs += trainers(0.083, 0.1, 0.038, kit.gloss("#f3eee2", 0.4, 0.05), kit.gloss("#cc5a96", 0.6, 0.1), flatmat("#2f8f96"), kit.gloss("#fbf8f0", 0.35, 0.05))
    else:
        # Sensible lace-ups with a little heel, polished every Sunday
        leather = kit.gloss("#5c3020", 0.3, 0.25)
        shoe = both(lambda s: blend(0.018, ellipsoid((s * 0.083, 0.05, 0.045), (0.043, 0.034, 0.088)), limb([(s * 0.082, 0.085, -0.018), (s * 0.082, 0.045, -0.024)], [0.038, 0.037])))
        shoe = cut(cut(shoe, (0, 0.022, 0), (0, -1, 0)), (0, 0.1, 0), (0, 1, 0.2))
        objs.append(part("feet", shoe, (-0.15, -0.005, -0.1), (0.15, 0.15, 0.16), 0.0056, leather, 1300))
        sole = both(lambda s: lambda p: smooth_max(np.hypot(p[..., 0] - s * 0.083, np.clip(p[..., 2], -0.02, 0.085) - p[..., 2]) - 0.047, np.maximum(np.abs(p[..., 1] - 0.014) - 0.014, 0.012 - p[..., 1] - 0.0 - 0.03 * (np.abs(p[..., 2] - 0.005) > 0.022)), 0.004))
        objs.append(part("feet", sole, (-0.16, -0.01, -0.1), (0.16, 0.05, 0.16), 0.0056, kit.gloss("#2e1a12", 0.6, 0.1), 700))
    arms = cut(both(lambda s: limb([(s * 0.148, 1.01, -0.01), (s * 0.215, 0.81, -0.012), (s * 0.24, 0.615, 0.018)], [0.062, 0.054, 0.046])), (0.236, 0.645, 0.014), (0, -1, 0.1))
    arms = ripple(arms, creases(((0.213, 0.81, 0.02), (0.25, 1, 0), 0.06, 0.009, 22, 0.5), ((0.232, 0.7, 0.0), (0.1, 1, 0), 0.035, 0.007, 23, 0.35), ((0.155, 0.99, 0.0), (1, 0.7, 0), 0.04, 0.006, 21, 0.3)))
    objs.append(part("sleeve", arms, (-0.32, 0.6, -0.1), (0.32, 1.1, 0.1), 0.0076, plum, 2400))
    objs.append(part("sleeve", both(lambda s: strip((s * 0.234, 0.668, 0.011), (s * 0.239, 0.612, 0.018), 0.044, 0.04, 0.011, 0.005)), (-0.32, 0.58, -0.06), (0.32, 0.7, 0.1), 0.0062, trim, 1100))
    for s in (1, -1):
        objs.append(part("hand", hand(s, (s * 0.243, 0.6, 0.02), sk, 0.92), (s * 0.243 - 0.09, 0.43, -0.07), (s * 0.243 + 0.09, 0.68, 0.13), 0.0046, sk, 1000))
    # The handbag of doom
    bag = blend(0.02, limb([(0.262, 0.47, -0.035), (0.262, 0.47, 0.075)], [0.045, 0.045]), limb([(0.262, 0.41, -0.055), (0.262, 0.41, 0.095)], [0.048, 0.048]))
    strap = lambda p: np.sqrt((np.sqrt((p[..., 2] - 0.02) ** 2 + ((p[..., 1] - 0.52) / 1.5) ** 2) - 0.055) ** 2 + (p[..., 0] - 0.262) ** 2) - 0.0065
    if not pearl: objs.append(part("bag", lambda p: np.minimum(bag(p), strap(p)), (0.18, 0.33, -0.13), (0.34, 0.64, 0.17), 0.0062, kit.gloss("#8a5e38" if ranger else "#8a262a", 0.3, 0.2), 1500))
    if not pearl:
        clasp = lambda p: np.minimum(limb([(0.262, 0.5, -0.066), (0.262, 0.519, -0.03), (0.262, 0.519, 0.07), (0.262, 0.5, 0.106)], [0.0075] * 4)(p), limb([(0.262, 0.53, 0.008), (0.262, 0.53, 0.032)], [0.011, 0.011])(p))
        objs.append(part("bag", clasp, (0.24, 0.48, -0.09), (0.285, 0.55, 0.13), 0.0046, kit.gloss("#e0b04a", 0.2, 0.1), 700))
    bones = {
        "hips": ((0, 0.58, 0), (0, 0.74, 0), None), "chest": ((0, 0.74, 0), (0, 1.02, 0), "hips"), "head": ((0, 1.08, 0.0), (0, 1.45, 0.0), "chest"),
        "brow": ((0, 1.38, 0.12), (0, 1.42, 0.12), "head"),
        "arm.L": ((0.148, 1.01, -0.01), (0.215, 0.81, -0.012), "chest"), "fore.L": ((0.215, 0.81, -0.012), (0.246, 0.46, 0.02), "arm.L"),
        "leg.L": ((0.075, 0.56, 0), (0.078, 0.32, 0.004), "hips"), "shin.L": ((0.078, 0.32, 0.004), (0.081, 0.09, 0.0), "leg.L"),
        "foot.L": ((0.081, 0.09, 0.0), (0.083, 0.035, 0.09), "shin.L"),
    }
    return objs, bones


def driver(guard=False, coach=False):
    """Pip from Moon Pizza: all elbows, unstoppable cheer. The same build also
    makes Kai the lifeguard, who takes the beach very seriously."""
    guard = guard or coach  # the same build and ponytail
    face = "#6f4327" if coach else "#c48a62" if guard else "#80502f"
    sk = skin(face, "#7a2f22", [((0, 1.475, 0.19), 0.05, 0.35), ((0.07, 1.46, 0.11), 0.05, 0.3), ((-0.07, 1.46, 0.11), 0.05, 0.3)])
    lidm = skin("#5a351f" if coach else "#a9714d" if guard else "#6b4027", "#5d2a20", [])
    skull = blend(0.04, ellipsoid((0, 1.545, 0.025), (0.106, 0.118, 0.122)), ellipsoid((0, 1.445, 0.05), (0.082, 0.095, 0.09)), ellipsoid((0, 1.372, 0.082), (0.036, 0.034, 0.04)), limb([(0, 1.41, 0), (0, 1.22, -0.02)], [0.045, 0.05]))
    nose = blend(0.015, limb([(0, 1.505, 0.13), (0, 1.483, 0.18)], [0.016, 0.022]), ellipsoid((0, 1.476, 0.192), (0.036, 0.029, 0.03)))
    ears = both(lambda s: carve(ellipsoid((s * 0.136, 1.495, -0.005), (0.036, 0.062, 0.03)), ellipsoid((s * 0.15, 1.497, 0.018), (0.022, 0.04, 0.02)), 0.007))
    apple = ellipsoid((0, 1.3, 0.036), (0.014, 0.018, 0.016))
    head = blend(0.015, blend(0.03, skull, both(lambda s: ellipsoid((s * 0.064, 1.45, 0.1), (0.04, 0.032, 0.034)))), nose, ears, apple)
    objs = [part("head", head, (-0.2, 1.18, -0.13), (0.2, 1.68, 0.25), 0.0055, sk, 3400)]
    # A grin with rather a lot of teeth in it
    curve = lambda z, k: limb([(-0.06, 1.438, 0.108 + z), (-0.032, 1.414, 0.13 + z), (0, 1.406, 0.137 + z), (0.032, 1.414, 0.13 + z), (0.06, 1.438, 0.108 + z)], [0.004 * k, 0.0125 * k, 0.0145 * k, 0.0125 * k, 0.004 * k])
    objs.append(part("lips", curve(0, 1), (-0.08, 1.37, 0.07), (0.08, 1.46, 0.18), 0.0036, flatmat("#5a2620"), 500))
    objs.append(part("lips", curve(0.0065, 0.76), (-0.08, 1.37, 0.07), (0.08, 1.46, 0.18), 0.0032, flatmat("#f7f0df"), 500))
    objs += goggles(0.042, 1.534, 0.118, 0.041, lidm)
    objs += gob((0, 1.375, 0.106), (0.056, 0.05, 0.045))
    hm = hair_mat("#120c0a", "#3a261c") if coach else hair_mat("#8a5a26", "#d9a85c") if guard else hair_mat("#120c0a", "#33231b")
    curls = lambda p: 0.0095 * np.sin(p[..., 0] * 100 + 2 * np.sin(p[..., 1] * 40)) * np.sin(p[..., 1] * 95) * np.sin(p[..., 2] * 98)
    tufts = lambda p: np.minimum(both(lambda s: limb([(s * 0.108, 1.56, 0.05), (s * 0.118, 1.56, -0.03), (s * 0.1, 1.47, -0.07)], [0.028, 0.034, 0.03]))(p), ellipsoid((0, 1.52, -0.045), (0.121, 0.1, 0.092))(p))
    objs.append(part("hair", ripple(tufts, curls), (-0.17, 1.4, -0.16), (0.17, 1.63, 0.1), 0.005, hm, 2800))
    brows = both(lambda s: limb([(s * 0.022, 1.582, 0.146), (s * 0.052, 1.592, 0.136), (s * 0.085, 1.578, 0.106)], [0.006, 0.0075, 0.0035]))
    objs.append(part("brow", brows, (-0.1, 1.55, 0.07), (0.1, 1.62, 0.18), 0.004, hm, 600))
    if guard:
        tail = limb([(0, 1.56, -0.12), (0.01, 1.58, -0.19), (0.015, 1.5, -0.235), (0.01, 1.38, -0.225), (0.0, 1.31, -0.2)], [0.03, 0.04, 0.046, 0.034, 0.008])
        objs.append(part("hair", ripple(tail, lambda p: 0.006 * (np.abs(np.sin(p[..., 0] * 75 + p[..., 1] * 18)) - 0.6)), (-0.09, 1.27, -0.31), (0.1, 1.65, -0.07), 0.0052, hm, 1500))
        objs.append(part("hat", strip((0, 1.565, -0.125), (0.004, 1.572, -0.147), 0.033, 0.036, 0.009), (-0.06, 1.51, -0.17), (0.06, 1.63, -0.1), 0.0052, fabric("#f0c63c" if coach else "#c23a26", None, "wool"), 400))
        BOB[:] = [(0, 1.565, -0.12), lambda p: (-0.14 - p[..., 2]) / 0.03]
        zinc = blend(0.006, limb([(0, 1.505, 0.135), (0, 1.485, 0.184)], [0.017, 0.025]), ellipsoid((0, 1.48, 0.196), (0.034, 0.026, 0.028)))
        if not coach: objs.append(part("nose", zinc, (-0.05, 1.43, 0.11), (0.05, 1.56, 0.24), 0.0042, flatmat("#f4f1ea"), 400))
    red = fabric("#33a0a6", "#26868d", "jersey") if coach else fabric("#e3ac36", "#cc9526", "jersey") if guard else fabric("#c8432d", "#ab3522", "jersey")
    cream = fabric("#f0c63c", "#dcb02e", "rib") if coach else fabric("#c8402a", "#ab3522", "rib") if guard else fabric("#f3e6c6", "#e0d0aa", "rib")
    dome = carve(ellipsoid((0, 1.592, 0.01), (0.128, 0.118, 0.137)), lambda p: p[..., 1] - 1.588, 0.008)
    peak = lambda p: np.maximum(ellipsoid((0, 1.592, 0.135), (0.1, 0.075, 0.115))(p), np.abs(p[..., 1] - 1.603 + 0.22 * np.maximum(0, p[..., 2] - 0.12) + 2.2 * p[..., 0] ** 2) - 0.0065)
    seams = lambda p: -0.004 * np.exp(-(np.abs(np.sin(np.arctan2(p[..., 0], p[..., 2] - 0.01) * 3)) / 0.09) ** 2) * (p[..., 1] > 1.6) * (p[..., 2] < 0.13)
    objs.append(part("hat", lift(0.022, ripple(blend(0.004, dome, peak), seams)), (-0.15, 1.54, -0.15), (0.15, 1.74, 0.28), 0.0052, red, 3600))
    objs.append(part("hat", lift(0.022, ellipsoid((0, 1.712, 0.01), (0.014, 0.008, 0.014))), (-0.03, 1.7, -0.02), (0.03, 1.76, 0.04), 0.0046, red, 160))
    crown = ellipsoid((0, 1.592, 0.01), (0.128, 0.118, 0.137))

    def moon(p):  # the crescent of Moon Pizza
        x, y = p[..., 0], p[..., 1] - 1.655
        flat_ = np.maximum(np.hypot(x, y) - 0.03, 0.025 - np.hypot(x - 0.014, y - 0.008))
        if coach:  # a gold star, or a lifebelt
            a = np.arctan2(x, y)
            flat_ = (np.hypot(x, y) - 0.024 - 0.009 * np.cos(5 * a)) * 0.7
        elif guard:
            flat_ = np.abs(np.hypot(x, y) - 0.022) - 0.0085
        return np.maximum(np.maximum(np.abs(crown(p)) - 0.0055, flat_), 0.03 - p[..., 2])
    objs.append(part("hat", lift(0.022, moon), (-0.05, 1.6, 0.04), (0.05, 1.72, 0.16), 0.0034, cream, 600))
    body = blend(0.05, ellipsoid((0, 1.13, -0.005), (0.145, 0.14, 0.095)), ellipsoid((0, 0.95, 0.0), (0.128, 0.16, 0.098)), both(lambda s: limb([(s * 0.05, 1.235, -0.02), (s * 0.135, 1.19, -0.01)], [0.045, 0.054])))
    body = blend(0.012, body, limb([(-0.072, 0.845, 0.0), (0.072, 0.845, 0.0)], [0.092, 0.092]))
    n = kit.Nodes("jacket")
    c = n.ramp(n.noise(170, 2, shift=False), [(0.3, lin("#26868d" if coach else "#ab3522")), (0.7, lin("#33a0a6" if coach else "#d1462e" if guard else "#c8432d"))])
    jacket = cut(body, (0, 0.79, 0), (0, -1, 0))
    patch = lambda p: np.maximum(np.maximum(np.abs(body(p) - 0.003) - 0.005, np.hypot(p[..., 0] - 0.074, p[..., 1] - 1.12) - 0.024), 0.02 - p[..., 2])
    objs.append(part("hoodie", patch, (0.04, 1.08, 0.02), (0.11, 1.16, 0.13), 0.0036, cream, 300))
    slack = creases(((0.09, 0.86, 0.05), (0.2, 1, 0), 0.05, 0.009, 20, 0.4), ((0.11, 1.1, 0.05), (0.8, 1, 0), 0.05, 0.007, 21, 0.4))
    objs.append(part("hoodie", ripple(jacket, slack), (-0.22, 0.72, -0.15), (0.22, 1.31, 0.15), 0.0078, n.done(c, 0.8), 3000))
    hem = lambda p: smooth_max(np.sqrt((p[..., 0] / (0.171 if guard else 0.156)) ** 2 + (p[..., 2] / (0.127 if guard else 0.114)) ** 2) * 0.13 - 0.13, np.abs(p[..., 1] - 0.785) - 0.024, 0.012)
    objs.append(part("hoodie", ripple(hem, lambda p: 0.0026 * np.sin(np.arctan2(p[..., 0], p[..., 2]) * 30)), (-0.2, 0.74, -0.16), (0.2, 0.83, 0.16), 0.006, cream, 1300))
    objs.append(part("collar", limb([(-0.062, 1.24, 0.055), (-0.075, 1.27, -0.03), (0, 1.265, -0.08), (0.075, 1.27, -0.03), (0.062, 1.24, 0.055)], [0.019, 0.026, 0.028, 0.026, 0.019]), (-0.12, 1.2, -0.13), (0.12, 1.32, 0.1), 0.006, cream, 900))
    zip_ = lambda p: np.maximum(np.maximum(np.abs(body(p)) - 0.007, np.abs(p[..., 0]) - 0.0075), np.maximum(0.03 - p[..., 2], 0.8 - p[..., 1]))
    objs.append(part("hoodie", zip_, (-0.02, 0.79, 0.04), (0.02, 1.26, 0.13), 0.0046, flatmat("#f3e6c6") if not coach else flatmat("#f0c63c"), 500))
    objs.append(part("hoodie", limb([(0, 1.165, 0.106), (0, 1.135, 0.109)], [0.0085, 0.007]), (-0.02, 1.11, 0.09), (0.02, 1.19, 0.13), 0.0042, kit.gloss("#c9c4bb", 0.25, 0.1), 160))
    arms = cut(both(lambda s: limb([(s * 0.143, 1.18, -0.01), (s * 0.2, 0.94, -0.015), (s * 0.22, 0.7, 0.018)], [0.056, 0.047, 0.037])), (0.217, 0.735, 0.014), (0, -1, 0.1))
    arms = ripple(arms, creases(((0.2, 0.94, 0.02), (0.25, 1, 0), 0.065, 0.009, 21, 0.5), ((0.212, 0.8, 0.0), (0.1, 1, 0), 0.04, 0.008, 22, 0.35), ((0.15, 1.15, 0.0), (1, 0.7, 0), 0.04, 0.006, 21, 0.3)))
    objs.append(part("sleeve", arms, (-0.3, 0.68, -0.1), (0.3, 1.26, 0.09), 0.0076, red, 2600))
    objs.append(part("sleeve", both(lambda s: ripple(strip((s * 0.2165, 0.747, 0.012), (s * 0.221, 0.69, 0.019), 0.042, 0.04, 0.0115, 0.006), lambda p: 0.002 * np.sin(np.arctan2(p[..., 0] - s * 0.219, p[..., 2] - 0.015) * 11))), (-0.29, 0.66, -0.05), (0.29, 0.78, 0.09), 0.0056, cream, 1200))
    for s in (1, -1):
        objs.append(part("hand", hand(s, (s * 0.223, 0.675, 0.02), sk, 1.0), (s * 0.223 - 0.09, 0.49, -0.07), (s * 0.223 + 0.09, 0.77, 0.13), 0.0046, sk, 1000))
    khaki = skin(face, "#7a2f22", []) if guard else fabric("#8a7a56", "#726443", "twill")
    if guard:
        shorts = both(lambda s: blend(0.04, limb([(s * 0.07, 0.8, 0), (s * 0.082, 0.55, 0.005)], [0.086, 0.087]), ellipsoid((s * 0.038, 0.79, 0), (0.095, 0.055, 0.09))))
        objs.append(part("legs", ripple(cut(shorts, (0, 0.52, 0), (0, -1, 0)), creases(((0.08, 0.72, 0.08), (0.6, 1, 0), 0.05, 0.007, 22, 0.3), ((0.09, 0.59, 0), (0.2, 1, 0), 0.04, 0.005, 24, 0.4))), (-0.2, 0.46, -0.13), (0.2, 0.92, 0.13), 0.0078, fabric("#34454f", "#283640", "jersey") if coach else red, 1700))
        lace = both(lambda s: limb([(s * 0.07, 1.25, 0.03), (s * 0.045, 1.14, 0.1), (0, 1.02, 0.107)], [0.004] * 3))
        objs.append(part("hoodie", lace, (-0.1, 0.99, 0.0), (0.1, 1.29, 0.14), 0.0042, flatmat("#f0e6cc"), 420))
        objs.append(part("hoodie", blend(0.006, ellipsoid((0, 1.0, 0.115), (0.022, 0.022, 0.014)), limb([(0.01, 1.012, 0.115), (0.036, 1.014, 0.115)], [0.009, 0.008])), (-0.04, 0.96, 0.08), (0.06, 1.05, 0.15), 0.004, kit.gloss("#e8963a", 0.2), 260))
    legs = both(lambda s: blend(0.04, limb([(s * 0.07, 0.8, 0), (s * 0.078, 0.46, 0.008), (s * 0.08, 0.1, -0.008)], [0.078, 0.057, 0.052]), ellipsoid((s * 0.038, 0.79, 0), (0.09, 0.05, 0.085))))
    if not guard:
        legs = ripple(cut(legs, (0, 0.14, 0), (0, -1, 0)), creases(((0.08, 0.22, 0.0), (0, 1, 0), 0.05, 0.009, 22, 0.35), ((0.078, 0.46, 0.04), (0.2, 1, 0), 0.05, 0.007, 24, 0.5), ((0.06, 0.7, 0.08), (0.7, 1, 0), 0.05, 0.006, 24, 0.3)))
    objs.append(part("legs", legs, (-0.19, 0.02, -0.13), (0.19, 0.92, 0.13), 0.0082, khaki, 2400))
    if guard:  # socks, slipping down
        objs.append(part("legs", both(lambda s: ripple(strip((s * 0.081, 0.225, 0.0), (s * 0.081, 0.12, -0.007), 0.051, 0.05, 0.0085), creases(((0.081, 0.17, 0), (0, 1, 0), 0.05, 0.005, 26, 0.3)))), (-0.17, 0.09, -0.09), (0.17, 0.25, 0.09), 0.0062, fabric("#f3eee2", "#e0d9c8", "rib"), 1100))
    objs += trainers(0.083, 0.13, 0.042, fabric("#ece6d8", "#d8d1c0", "twill"), kit.gloss("#d09a62" if not coach else "#f0c63c", 0.6, 0.1), flatmat("#c8432d" if not coach else "#33a0a6"), kit.gloss("#fbf8f0", 0.4, 0.05))
    bones = {
        "hips": ((0, 0.8, 0), (0, 0.95, 0), None), "chest": ((0, 0.95, 0), (0, 1.24, 0), "hips"), "head": ((0, 1.285, 0.0), (0, 1.68, 0.0), "chest"),
        "brow": ((0, 1.586, 0.13), (0, 1.62, 0.13), "head"),
        "arm.L": ((0.143, 1.18, -0.01), (0.2, 0.94, -0.015), "chest"), "fore.L": ((0.2, 0.94, -0.015), (0.226, 0.54, 0.02), "arm.L"),
        "leg.L": ((0.073, 0.8, 0), (0.078, 0.46, 0.008), "hips"), "shin.L": ((0.078, 0.46, 0.008), (0.082, 0.1, 0.0), "leg.L"),
        "foot.L": ((0.082, 0.1, 0.0), (0.084, 0.04, 0.1), "shin.L"),
    }
    return objs, bones


def tiny():
    """Tiny: a wardrobe with a kind face. Has never once trained his legs."""
    face = "#b87852"
    sk = skin(face, "#9a3f2c", [((0, 1.735, 0.2), 0.05, 0.4), ((0.075, 1.72, 0.12), 0.05, 0.4), ((-0.075, 1.72, 0.12), 0.05, 0.4)], ((0, 1.66, 0.1), 0.1, "#4a3426", 0.4))
    skull = blend(0.04, ellipsoid((0, 1.8, 0.03), (0.105, 0.108, 0.12)), ellipsoid((0, 1.7, 0.055), (0.112, 0.09, 0.1)), ellipsoid((0, 1.645, 0.09), (0.062, 0.036, 0.045)),
                  limb([(0, 1.68, -0.01), (0, 1.5, -0.03)], [0.1, 0.13]))
    nose = blend(0.015, limb([(0, 1.785, 0.142), (0, 1.742, 0.18)], [0.014, 0.02]), ellipsoid((0, 1.732, 0.188), (0.032, 0.024, 0.026)))
    ears = both(lambda s: ellipsoid((s * 0.118, 1.75, 0.01), (0.02, 0.036, 0.026)))
    brow = limb([(-0.07, 1.806, 0.13), (0, 1.8, 0.15), (0.07, 1.806, 0.13)], [0.017, 0.019, 0.017])
    head = blend(0.015, blend(0.028, skull, brow), nose, ears)
    objs = [part("head", head, (-0.18, 1.42, -0.17), (0.18, 1.94, 0.24), 0.006, sk, 2800)]
    objs += goggles(0.042, 1.79, 0.13, 0.035, skin("#9c6242", "#6a3a28", []))
    objs += gob((0, 1.65, 0.125), (0.056, 0.05, 0.045))
    hm = hair_mat("#24160f", "#573b27")
    beard = carve(blend(0.02, ellipsoid((0, 1.645, 0.085), (0.105, 0.066, 0.085)), both(lambda s: limb([(s * 0.11, 1.76, 0.03), (s * 0.108, 1.68, 0.055)], [0.018, 0.034]))), ellipsoid((0, 1.672, 0.16), (0.05, 0.013, 0.05)), 0.008)
    objs.append(part("hair", ripple(beard, lambda p: 0.006 * (np.abs(np.sin(np.arctan2(p[..., 0], 1.78 - p[..., 1]) * 15 + p[..., 2] * 20)) - 0.6)), (-0.16, 1.54, -0.03), (0.16, 1.81, 0.2), 0.005, hm, 3200))
    crop = carve(ellipsoid((0, 1.815, 0.012), (0.118, 0.115, 0.134)), limb([(0, 1.77, 0.18), (0, 1.66, 0.05)], [0.088, 0.16]), 0.015)
    objs.append(part("hair", ripple(blend(0.015, crop, limb([(0, 1.92, 0.07), (0, 1.94, -0.02), (0, 1.88, -0.11)], [0.022, 0.028, 0.022])), lambda p: 0.005 * (np.abs(np.sin(p[..., 0] * 95)) - 0.6)), (-0.15, 1.7, -0.17), (0.15, 1.99, 0.18), 0.0052, hm, 2400))
    objs.append(part("brow", both(lambda s: limb([(s * 0.014, 1.85, 0.15), (s * 0.048, 1.862, 0.142), (s * 0.085, 1.846, 0.112)], [0.009, 0.011, 0.005])), (-0.11, 1.81, 0.08), (0.11, 1.89, 0.19), 0.004, hm, 600))
    # Chest like a sofa, waist like a teacup
    torso = blend(0.05, both(lambda s: ellipsoid((s * 0.115, 1.33, 0.055), (0.15, 0.115, 0.125))), ellipsoid((0, 1.3, -0.03), (0.28, 0.2, 0.15)), ellipsoid((0, 1.06, 0.0), (0.165, 0.2, 0.118)),
                  both(lambda s: limb([(s * 0.06, 1.52, -0.04), (s * 0.24, 1.42, -0.02)], [0.07, 0.09])))
    pecs = lambda p: -0.006 * np.exp(-(p[..., 0] / 0.012) ** 2) * (p[..., 2] > 0.05) * np.clip((p[..., 1] - 1.2) / 0.05, 0, 1)
    objs.append(part("vest", ripple(torso, pecs), (-0.4, 0.82, -0.24), (0.4, 1.62, 0.24), 0.0095, sk, 2600))

    def stringer(p):
        x, y = np.abs(p[..., 0]), p[..., 1]
        d = torso(p) - 0.011
        strap = x - 0.115 - 1.3 * np.maximum(0, 1.3 - y) ** 1.35  # arm holes, cut deep
        neck = np.where(x < 0.075, y - 1.3 - 0.4 * x, -1)
        return np.maximum(np.maximum(d, strap), neck)
    n = kit.Nodes("stringer")
    c = n.ramp(n.noise(170, 2, shift=False), [(0.3, lin("#4c6d3f")), (0.7, lin("#648a50"))])
    objs.append(part("hoodie", ripple(stringer, creases(((0.13, 1.13, 0.05), (0.6, 1, 0), 0.06, 0.008, 20, 0.4), ((0.1, 0.99, 0.05), (0.1, 1, 0), 0.04, 0.007, 22, 0.4))), (-0.4, 0.82, -0.25), (0.4, 1.62, 0.25), 0.0082, n.done(c, 0.9), 2800))
    arms = both(lambda s: blend(0.03, ellipsoid((s * 0.325, 1.385, -0.01), (0.115, 0.115, 0.112)), limb([(s * 0.34, 1.36, -0.01), (s * 0.4, 1.14, 0.0), (s * 0.43, 0.93, 0.03)], [0.095, 0.082, 0.06]),
                                ellipsoid((s * 0.375, 1.22, 0.02), (0.096, 0.11, 0.1)), ellipsoid((s * 0.415, 1.06, 0.012), (0.074, 0.1, 0.074))))
    objs.append(part("sleeve", arms, (-0.54, 0.84, -0.16), (0.54, 1.54, 0.16), 0.0088, sk, 2800))
    objs.append(part("sleeve", both(lambda s: strip((s * 0.424, 0.976, 0.023), (s * 0.43, 0.915, 0.031), 0.066, 0.061, 0.012, 0.006)), (-0.54, 0.88, -0.09), (0.54, 1.01, 0.14), 0.0068, fabric("#d8452f", "#b83823", "fleece"), 900))
    for s in (1, -1):
        objs.append(part("hand", hand(s, (s * 0.437, 0.885, 0.035), sk, 1.3), (s * 0.437 - 0.12, 0.64, -0.09), (s * 0.437 + 0.12, 1.0, 0.18), 0.0056, sk, 1100))
    # A belt, tight shorts, and the legs of a much smaller man
    objs.append(part("belt", lambda p: np.maximum(torso(p) - 0.021, np.abs(p[..., 1] - 0.93) - 0.045), (-0.25, 0.86, -0.2), (0.25, 1.0, 0.2), 0.0085, kit.gloss("#8a5630", 0.4, 0.2), 1000))
    objs.append(part("belt", lambda p: np.maximum(np.maximum(torso(p) - 0.03, 0.02 - p[..., 2]), np.maximum(np.abs(p[..., 0]) - 0.036, np.abs(p[..., 1] - 0.93) - 0.03)), (-0.06, 0.89, 0.0), (0.06, 0.97, 0.2), 0.006, kit.gloss("#d9c08a", 0.2, 0.1), 300))
    shorts = both(lambda s: blend(0.04, limb([(s * 0.08, 0.84, 0), (s * 0.092, 0.6, 0.005)], [0.094, 0.082]), ellipsoid((s * 0.045, 0.83, 0), (0.115, 0.07, 0.1))))
    objs.append(part("legs", ripple(cut(shorts, (0, 0.57, 0), (0, -1, 0)), creases(((0.09, 0.74, 0.08), (0.6, 1, 0), 0.05, 0.007, 22, 0.3))), (-0.22, 0.5, -0.14), (0.22, 0.96, 0.14), 0.0078, fabric("#41474b", "#32373a", "jersey"), 1700))
    legs = both(lambda s: limb([(s * 0.088, 0.66, 0), (s * 0.09, 0.46, 0.008), (s * 0.092, 0.28, -0.012), (s * 0.092, 0.09, -0.008)], [0.058, 0.043, 0.046, 0.034]))
    objs.append(part("legs", legs, (-0.18, 0.02, -0.1), (0.18, 0.74, 0.1), 0.008, sk, 900))
    objs.append(part("legs", both(lambda s: strip((s * 0.092, 0.25, -0.01), (s * 0.092, 0.13, -0.008), 0.048, 0.042, 0.009)), (-0.17, 0.1, -0.09), (0.17, 0.28, 0.08), 0.0066, fabric("#f3eee2", "#e0d9c8", "rib"), 900))
    objs += trainers(0.095, 0.13, 0.047, kit.gloss("#d8452f", 0.4, 0.1), kit.gloss("#f3eee2", 0.6, 0.08), flatmat("#f3eee2"), None, 0.015)
    bones = {
        "hips": ((0, 0.84, 0), (0, 1.0, 0), None), "chest": ((0, 1.0, 0), (0, 1.5, 0), "hips"), "head": ((0, 1.58, 0.0), (0, 1.94, 0.0), "chest"),
        "brow": ((0, 1.855, 0.14), (0, 1.895, 0.14), "head"),
        "arm.L": ((0.31, 1.39, -0.01), (0.4, 1.14, 0.0), "chest"), "fore.L": ((0.4, 1.14, 0.0), (0.445, 0.75, 0.04), "arm.L"),
        "leg.L": ((0.082, 0.84, 0), (0.09, 0.46, 0.008), "hips"), "shin.L": ((0.09, 0.46, 0.008), (0.092, 0.1, 0.0), "leg.L"),
        "foot.L": ((0.092, 0.1, 0.0), (0.095, 0.04, 0.1), "shin.L"),
    }
    return objs, bones


def chef():
    """Chef Babette: a stick of celery with a temper, and the tallest hat on
    the line."""
    face = "#dfa384"
    sk = skin(face, "#c0503f", [((0, 1.48, 0.2), 0.05, 0.5), ((0.066, 1.455, 0.11), 0.05, 0.55), ((-0.066, 1.455, 0.11), 0.05, 0.55)])
    skull = blend(0.04, ellipsoid((0, 1.545, 0.025), (0.1, 0.115, 0.118)), ellipsoid((0, 1.448, 0.05), (0.078, 0.09, 0.088)), ellipsoid((0, 1.372, 0.09), (0.03, 0.03, 0.034)), limb([(0, 1.41, 0), (0, 1.22, -0.02)], [0.042, 0.046]))
    nose = blend(0.014, limb([(0, 1.52, 0.128), (0, 1.492, 0.185), (0, 1.468, 0.226)], [0.014, 0.02, 0.021]), both(lambda s: ellipsoid((s * 0.018, 1.47, 0.182), (0.014, 0.013, 0.018))))
    ears = both(lambda s: carve(ellipsoid((s * 0.107, 1.5, 0.0), (0.02, 0.036, 0.025)), ellipsoid((s * 0.121, 1.502, 0.012), (0.012, 0.022, 0.014)), 0.006))
    head = blend(0.015, blend(0.03, skull, both(lambda s: ellipsoid((s * 0.06, 1.458, 0.095), (0.038, 0.034, 0.036)))), nose, ears)
    objs = [part("head", head, (-0.2, 1.18, -0.13), (0.2, 1.68, 0.26), 0.0055, sk, 3200)]
    objs += goggles(0.041, 1.545, 0.115, 0.038, skin("#b98aa0", "#a8607c", []))
    objs.append(part("lips", limb([(-0.034, 1.417, 0.122), (-0.012, 1.411, 0.138), (0, 1.407, 0.14), (0.012, 1.411, 0.138), (0.034, 1.417, 0.122)], [0.004, 0.0095, 0.0085, 0.0095, 0.004]), (-0.06, 1.38, 0.09), (0.06, 1.44, 0.17), 0.0036, flatmat("#c22f3a"), 320))
    objs += gob((0, 1.376, 0.108), (0.05, 0.048, 0.043))
    hm = hair_mat("#17100f", "#4a2c26")
    strands = lambda p: 0.0055 * (np.abs(np.sin(np.arctan2(p[..., 0], 1.62 - p[..., 1]) * 14 + p[..., 2] * 24)) - 0.6)
    shell = carve(ellipsoid((0, 1.555, 0.004), (0.122, 0.128, 0.134)), limb([(0, 1.52, 0.17), (0, 1.42, 0.09)], [0.09, 0.115]), 0.018)
    knot = blend(0.02, ellipsoid((0, 1.475, -0.135), (0.066, 0.06, 0.055)), ellipsoid((0, 1.5, -0.09), (0.07, 0.06, 0.05)))
    kiss = both(lambda s: limb([(s * 0.108, 1.56, 0.06), (s * 0.114, 1.49, 0.085), (s * 0.1, 1.455, 0.1), (s * 0.09, 1.47, 0.11)], [0.015, 0.012, 0.009, 0.004]))
    objs.append(part("hair", ripple(blend(0.012, shell, knot, kiss), strands), (-0.17, 1.38, -0.22), (0.17, 1.72, 0.16), 0.005, hm, 3600))
    objs.append(part("brow", both(lambda s: limb([(s * 0.018, 1.6, 0.143), (s * 0.05, 1.622, 0.133), (s * 0.084, 1.606, 0.1)], [0.0055, 0.007, 0.0025])), (-0.1, 1.57, 0.07), (0.1, 1.65, 0.17), 0.0036, hm, 500))
    # The hat: a starched band, and a great deal of pleated cloud
    white, shade_ = fabric("#fbf6ea", "#eee5d2", "twill"), fabric("#f8f1e2", "#e6dac2", "jersey")
    lean = lambda y: -0.02 - 0.12 * np.maximum(0, y - 1.62)
    band = lambda p: smooth_max(np.hypot(p[..., 0] / 0.121, (p[..., 2] - lean(p[..., 1])) / 0.131) * 0.125 - 0.125, np.abs(p[..., 1] - 1.678) - 0.05, 0.01)
    objs.append(part("hat", band, (-0.16, 1.6, -0.19), (0.16, 1.76, 0.15), 0.0056, white, 1300))
    puff = blend(0.05, limb([(0, 1.73, -0.03), (0.0, 1.9, -0.05)], [0.118, 0.14]), ellipsoid((0.075, 1.965, -0.03), (0.125, 0.09, 0.12)), ellipsoid((-0.085, 1.975, -0.05), (0.12, 0.085, 0.12)), ellipsoid((0.0, 2.0, -0.09), (0.13, 0.085, 0.11)), ellipsoid((0.0, 1.965, 0.035), (0.12, 0.085, 0.09)))
    pleats = lambda p: 0.0085 * (np.abs(np.sin(np.arctan2(p[..., 0], p[..., 2] + 0.05) * 10)) - 0.7) * np.clip((1.97 - p[..., 1]) / 0.12, 0, 1)
    objs.append(part("hat", ripple(lambda p: np.maximum(puff(p), 1.715 - p[..., 1]), pleats), (-0.25, 1.68, -0.24), (0.24, 2.12, 0.17), 0.0074, shade_, 3400))
    BOB[:] = [(0, 1.73, -0.03), lambda p: (p[..., 1] - 1.74) / 0.16]
    # Double-breasted jacket, sleeves turned up, a scarf in tomato red
    body = blend(0.05, ellipsoid((0, 1.13, -0.005), (0.135, 0.14, 0.092)), ellipsoid((0, 0.95, 0.0), (0.118, 0.16, 0.093)), both(lambda s: limb([(s * 0.05, 1.235, -0.02), (s * 0.13, 1.19, -0.01)], [0.045, 0.052])), ellipsoid((0, 0.82, 0.0), (0.142, 0.1, 0.108)))
    jacket = cut(body, (0, 0.76, 0), (0, -1, 0))
    slack = creases(((0.09, 0.9, 0.05), (0.2, 1, 0), 0.05, 0.007, 20, 0.4), ((0.11, 1.1, 0.05), (0.8, 1, 0), 0.05, 0.006, 21, 0.4))
    objs.append(part("hoodie", ripple(jacket, slack), (-0.2, 0.71, -0.15), (0.2, 1.31, 0.15), 0.0078, white, 3000))
    lap = lambda p: np.maximum(np.maximum(np.abs(body(p) - 0.004) - 0.0055, np.abs(p[..., 0]) - 0.066 - 0.1 * np.maximum(0, p[..., 1] - 1.0)), np.maximum(np.maximum(0.02 - p[..., 2], 0.98 - p[..., 1]), p[..., 1] - 1.215))
    objs.append(part("hoodie", lap, (-0.12, 0.95, 0.0), (0.12, 1.25, 0.14), 0.0052, white, 800))
    for h in (1.18, 1.115, 1.05):
        for sx in (-1, 1):
            x = sx * (0.045 + 0.1 * max(0, h - 1.0))
            z = max((z for z in np.linspace(0.03, 0.2, 100) if body(np.array([x, h, z])) < 0.008), default=0.1)
            objs.append(part("hoodie", ellipsoid((x, h, z + 0.003), (0.0115, 0.0115, 0.007)), (x - 0.02, h - 0.02, z - 0.02), (x + 0.02, h + 0.02, z + 0.02), 0.0038, kit.gloss("#a3303c", 0.25, 0.1), 130))
    scarf = blend(0.01, limb([(-0.062, 1.243, 0.05), (-0.075, 1.262, -0.03), (0, 1.262, -0.076), (0.075, 1.262, -0.03), (0.062, 1.243, 0.05), (0, 1.222, 0.088), (-0.062, 1.243, 0.05)], [0.026] * 7),
                  ellipsoid((0, 1.212, 0.112), (0.02, 0.018, 0.016)), limb([(0, 1.212, 0.112), (0.036, 1.165, 0.122), (0.05, 1.125, 0.118)], [0.011, 0.02, 0.008]), limb([(0, 1.212, 0.112), (-0.026, 1.16, 0.124), (-0.034, 1.135, 0.12)], [0.011, 0.018, 0.008]))
    objs.append(part("collar", scarf, (-0.13, 1.1, -0.13), (0.13, 1.32, 0.16), 0.0056, fabric("#d23b3a", "#a92a30", "jersey"), 1300))

    # A long apron tied round the middle, never clean after noon
    def skirt(p, grow=0.0):
        x, y, z = p[..., 0], p[..., 1], p[..., 2]
        t = np.clip((0.93 - y) / 0.5, 0, 1)
        a = np.arctan2(x, z)
        k = np.sqrt((x / (0.142 + 0.045 * t)) ** 2 + (z / (0.118 + 0.05 * t)) ** 2) / (1 + 0.03 * t * np.sin(a * 11))
        return (k - 1) * 0.13 - grow

    def apron(p):
        d = np.maximum(np.maximum(skirt(p, 0.012), -skirt(p, -0.002)), np.maximum(p[..., 1] - 0.925, 0.43 + 0.05 * np.abs(p[..., 0]) - p[..., 1]))
        return np.maximum(d, -0.045 - p[..., 2])
    n = kit.Nodes("apron")
    w = n.new("ShaderNodeTexWave", bands_direction="X")
    w.inputs["Scale"].default_value = 7.0
    n.link(n.pos, w.inputs["Vector"])
    c = n.ramp(w.outputs["Fac"], [(0.0, lin("#a3303c")), (0.88, lin("#8a2733")), (0.92, lin("#f3e6cc")), (1.0, lin("#f3e6cc"))])
    c = n.mix(c, lin("#e0a040"), spot_mask(n, (0.06, 0.68, 0.17), 0.03, 0.4))
    c = n.mix(c, lin("#f6ecd8"), spot_mask(n, (-0.07, 0.78, 0.14), 0.035, 0.5))
    objs.append(part("robe", apron, (-0.24, 0.38, -0.1), (0.24, 0.96, 0.22), 0.008, n.done(c, 0.9), 2400))
    objs.append(part("belt", lambda p: smooth_max(skirt(p, 0.02), np.abs(p[..., 1] - 0.915) - 0.017, 0.008), (-0.2, 0.87, -0.17), (0.2, 0.96, 0.18), 0.0066, fabric("#f3e6cc", "#e2d2ae", "twill"), 900))
    objs.append(part("belt", blend(0.006, ellipsoid((0.05, 0.912, 0.145), (0.018, 0.015, 0.014)), limb([(0.05, 0.912, 0.147), (0.09, 0.945, 0.145), (0.105, 0.915, 0.14), (0.05, 0.91, 0.147)], [0.008] * 4), limb([(0.05, 0.912, 0.147), (0.012, 0.942, 0.152), (0.0, 0.91, 0.152), (0.05, 0.91, 0.147)], [0.008] * 4), limb([(0.05, 0.905, 0.15), (0.07, 0.83, 0.165)], [0.008, 0.01]), limb([(0.05, 0.905, 0.15), (0.03, 0.82, 0.168)], [0.008, 0.01])), (-0.03, 0.79, 0.1), (0.13, 0.97, 0.2), 0.0052, fabric("#f3e6cc", "#e2d2ae", "twill"), 700))
    arms = both(lambda s: limb([(s * 0.138, 1.18, -0.01), (s * 0.195, 0.94, -0.015), (s * 0.21, 0.8, 0.0)], [0.054, 0.046, 0.044]))
    arms = ripple(cut(arms, (0.208, 0.835, -0.002), (0, -1, 0.1)), creases(((0.195, 0.94, 0.02), (0.25, 1, 0), 0.06, 0.008, 21, 0.5), ((0.15, 1.15, 0.0), (1, 0.7, 0), 0.04, 0.006, 21, 0.3)))
    objs.append(part("sleeve", arms, (-0.3, 0.78, -0.1), (0.3, 1.26, 0.09), 0.0076, white, 2200))
    objs.append(part("sleeve", both(lambda s: strip((s * 0.2, 0.868, -0.007), (s * 0.208, 0.812, 0.0), 0.05, 0.051, 0.0095, 0.006)), (-0.29, 0.78, -0.08), (0.29, 0.9, 0.08), 0.0058, fabric("#a3303c", "#8a2733", "twill"), 900))
    objs.append(part("sleeve", both(lambda s: limb([(s * 0.2, 0.88, -0.005), (s * 0.22, 0.66, 0.02)], [0.031, 0.027])), (-0.28, 0.62, -0.06), (0.28, 0.92, 0.08), 0.007, sk, 600))
    for s in (1, -1):
        objs.append(part("hand", hand(s, (s * 0.223, 0.675, 0.02), sk, 1.0), (s * 0.223 - 0.09, 0.49, -0.07), (s * 0.223 + 0.09, 0.77, 0.13), 0.0046, sk, 1000))
    legs = both(lambda s: blend(0.04, limb([(s * 0.066, 0.8, 0), (s * 0.075, 0.46, 0.008), (s * 0.078, 0.1, -0.008)], [0.074, 0.058, 0.056]), ellipsoid((s * 0.036, 0.79, 0), (0.086, 0.05, 0.082))))
    legs = ripple(cut(legs, (0, 0.115, 0), (0, -1, 0)), creases(((0.08, 0.2, 0.0), (0, 1, 0), 0.05, 0.008, 22, 0.35), ((0.078, 0.46, 0.04), (0.2, 1, 0), 0.05, 0.006, 24, 0.5)))
    objs.append(part("legs", legs, (-0.19, 0.02, -0.13), (0.19, 0.92, 0.13), 0.0082, tartan("cheftrousers", "#e9e2d2", "#5a5f6b", "#8f929a", 0.09), 2200))
    clog = both(lambda s: blend(0.02, ellipsoid((s * 0.082, 0.056, 0.05), (0.05, 0.042, 0.1)), ellipsoid((s * 0.08, 0.06, -0.02), (0.044, 0.038, 0.05))))
    objs.append(part("feet", cut(clog, (0, 0.02, 0), (0, -1, 0)), (-0.16, -0.01, -0.12), (0.16, 0.14, 0.18), 0.006, kit.gloss("#a3303c", 0.35, 0.15), 1100))
    objs.append(part("feet", both(lambda s: lambda p: np.maximum(ellipsoid((s * 0.082, 0.02, 0.035), (0.056, 0.09, 0.118))(p), np.abs(p[..., 1] - 0.014) - 0.014)), (-0.16, -0.01, -0.11), (0.16, 0.05, 0.18), 0.0058, kit.wood("#c99a62", "#8a5f38"), 500))
    bones = {
        "hips": ((0, 0.8, 0), (0, 0.95, 0), None), "chest": ((0, 0.95, 0), (0, 1.24, 0), "hips"), "head": ((0, 1.285, 0.0), (0, 1.68, 0.0), "chest"),
        "brow": ((0, 1.606, 0.13), (0, 1.64, 0.13), "head"),
        "arm.L": ((0.138, 1.18, -0.01), (0.195, 0.94, -0.015), "chest"), "fore.L": ((0.195, 0.94, -0.015), (0.226, 0.54, 0.02), "arm.L"),
        "leg.L": ((0.07, 0.8, 0), (0.075, 0.46, 0.008), "hips"), "shin.L": ((0.075, 0.46, 0.008), (0.08, 0.1, 0.0), "leg.L"),
        "foot.L": ((0.08, 0.1, 0.0), (0.082, 0.04, 0.1), "shin.L"),
    }
    return objs, bones


def duchess():
    """The Duchess: owns three castles, two of them with roofs."""
    face = "#f0c9b0"
    sk = skin(face, "#d2606a", [((0, 1.262, 0.19), 0.045, 0.3), ((0.075, 1.235, 0.11), 0.045, 0.75), ((-0.075, 1.235, 0.11), 0.045, 0.75)])
    skull = blend(0.04, ellipsoid((0, 1.325, 0.025), (0.108, 0.112, 0.12)), ellipsoid((0, 1.225, 0.045), (0.112, 0.082, 0.096)),
                  ellipsoid((0, 1.158, 0.08), (0.06, 0.034, 0.05)), ellipsoid((0, 1.125, 0.04), (0.085, 0.04, 0.07)), limb([(0, 1.2, 0), (0, 1.03, -0.02)], [0.076, 0.082]))
    nose = blend(0.012, limb([(0, 1.3, 0.13), (0, 1.282, 0.172), (0, 1.283, 0.192)], [0.013, 0.018, 0.018]), both(lambda s: ellipsoid((s * 0.015, 1.274, 0.174), (0.013, 0.011, 0.014))))
    ears = both(lambda s: ellipsoid((s * 0.116, 1.28, 0.01), (0.018, 0.034, 0.025)))
    head = blend(0.015, blend(0.03, skull, both(lambda s: ellipsoid((s * 0.074, 1.222, 0.088), (0.052, 0.044, 0.044)))), nose, ears)
    objs = [part("head", head, (-0.17, 0.99, -0.13), (0.17, 1.47, 0.25), 0.0055, sk, 2900)]
    objs += goggles(0.045, 1.316, 0.116, 0.036, skin("#7fa6b4", "#5f8ba0", []))
    objs.append(part("lips", limb([(-0.03, 1.192, 0.124), (-0.011, 1.204, 0.143), (0, 1.199, 0.146), (0.011, 1.204, 0.143), (0.03, 1.192, 0.124)], [0.004, 0.0105, 0.0095, 0.0105, 0.004]), (-0.05, 1.17, 0.09), (0.05, 1.23, 0.18), 0.0038, flatmat("#c22f4a"), 320))
    objs.append(part("nose", ellipsoid((0.063, 1.205, 0.134), (0.0055,) * 3), (0.05, 1.19, 0.11), (0.08, 1.22, 0.15), 0.0026, flatmat("#4a2a28"), 60))
    objs += gob((0, 1.166, 0.108), (0.046, 0.044, 0.043))
    # Hair like a wedding cake, and a tiara on top in case anybody forgets
    hm = hair_mat("#b9aecb", "#f4eef6")
    base = carve(ellipsoid((0, 1.35, -0.01), (0.132, 0.125, 0.136)), limb([(0, 1.3, 0.17), (0, 1.22, 0.1)], [0.092, 0.112]), 0.02)
    tower = blend(0.03, base, limb([(0, 1.42, -0.035), (0, 1.56, -0.055)], [0.125, 0.108]), ellipsoid((0, 1.64, -0.06), (0.1, 0.075, 0.095)))
    rolls = None
    for y, r, n_, k in ((1.44, 0.128, 9, 0.034), (1.525, 0.114, 8, 0.032), (1.605, 0.092, 7, 0.03), (1.675, 0.05, 4, 0.03)):
        for i in range(n_):
            a = math.tau * (i + 0.5 * (n_ % 2)) / n_
            x, z = r * math.sin(a), r * math.cos(a) - 0.045
            b = limb([(x - 0.02 * math.cos(a), y, z + 0.02 * math.sin(a)), (x + 0.02 * math.cos(a), y, z - 0.02 * math.sin(a))], [k, k])
            rolls = b if rolls is None else (lambda p, x=rolls, y=b: np.minimum(x(p), y(p)))
    ringlets = both(lambda s: blend(0.006, *[ellipsoid((s * (0.125 + 0.004 * (i % 2)), 1.3 - i * 0.036, 0.04 + 0.004 * (i % 2)), (0.021 - i * 0.002, 0.021, 0.021 - i * 0.002)) for i in range(5)]))
    comb = lambda p: 0.003 * np.sin(p[..., 1] * 210 + 5 * np.sin(p[..., 0] * 30))
    objs.append(part("hair", ripple(blend(0.007, tower, rolls, ringlets), comb), (-0.19, 1.1, -0.22), (0.19, 1.76, 0.17), 0.0056, hm, 6200))
    BOB[:] = [(0, 1.44, -0.04), lambda p: (p[..., 1] - 1.46) / 0.2]
    objs.append(part("brow", both(lambda s: limb([(s * 0.02, 1.366, 0.14), (s * 0.05, 1.388, 0.13), (s * 0.085, 1.378, 0.1)], [0.0045, 0.0055, 0.0025])), (-0.1, 1.355, 0.07), (0.1, 1.44, 0.17), 0.0034, hair_mat("#7d7090", "#a598b5"), 500))
    gold = kit.gloss("#e8b44a", 0.2, 0.15)
    jewel = kit.gloss("#2f9f8a", 0.08, 0.05)

    def tiara(p):
        a = np.arctan2(p[..., 0], p[..., 2] + 0.045)
        crest = 0.022 + 0.045 * np.cos(np.clip(a, -1.4, 1.4) * 1.1) * (0.55 + 0.45 * np.abs(np.cos(a * 4)))
        d = np.abs(np.hypot(p[..., 0], p[..., 2] + 0.045) - 0.176 - 0.12 * (p[..., 1] - 1.42)) - 0.0065
        return np.maximum(d, np.maximum(np.maximum(1.424 - p[..., 1], p[..., 1] - 1.428 - crest), np.abs(a) - 1.45))
    objs.append(part("hat", tiara, (-0.2, 1.39, -0.06), (0.2, 1.53, 0.16), 0.0042, gold, 1500))
    for a in (-0.78, 0, 0.78):
        x, z = 0.186 * math.sin(a), 0.186 * math.cos(a) - 0.045
        objs.append(part("hat", ellipsoid((x, 1.454, z), (0.012, 0.015, 0.012)), (x - 0.025, 1.43, z - 0.025), (x + 0.025, 1.48, z + 0.025), 0.004, jewel, 160))
    objs.append(part("specs", both(lambda s: ellipsoid((s * 0.135, 1.235, 0.012), (0.012, 0.02, 0.012))), (-0.16, 1.2, -0.01), (0.16, 1.27, 0.04), 0.0045, jewel, 260))
    # Violet velvet down to the floor
    velvet = fabric("#8b4a9c", "#6a3480", "fleece")
    body = blend(0.05, ellipsoid((0, 0.965, 0.005), (0.156, 0.115, 0.118)), ellipsoid((0, 0.93, 0.075), (0.135, 0.075, 0.078)), ellipsoid((0, 0.8, 0.0), (0.138, 0.13, 0.112)), ellipsoid((0, 0.68, 0.0), (0.18, 0.1, 0.145)))
    chest = blend(0.03, body, both(lambda s: limb([(s * 0.05, 1.045, -0.02), (s * 0.142, 1.005, -0.01)], [0.045, 0.056])))
    objs.append(part("vest", chest, (-0.22, 0.86, -0.16), (0.22, 1.12, 0.2), 0.0085, sk, 1100))
    dress = lambda p: np.maximum(chest(p) - 0.009, p[..., 1] - 0.99 - 0.35 * np.abs(p[..., 0]) - 0.05 * (p[..., 2] < 0))
    objs.append(part("hoodie", ripple(dress, creases(((0.11, 0.8, 0.05), (0.4, 1, 0), 0.06, 0.007, 21, 0.4))), (-0.24, 0.6, -0.18), (0.24, 1.1, 0.21), 0.0078, velvet, 2800))
    frill = lambda p: np.maximum(np.abs(chest(p) - 0.012) - 0.0075, np.abs(p[..., 1] - 0.985 - 0.35 * np.abs(p[..., 0]) - 0.05 * (p[..., 2] < 0) - 0.005 * np.sin(p[..., 0] * 150)) - 0.013)
    objs.append(part("hoodie", frill, (-0.24, 0.94, -0.18), (0.24, 1.12, 0.22), 0.0055, fabric("#f2dc9c", "#dcbf6c", "jersey"), 1000))
    sash = lambda p: np.maximum(np.maximum(np.abs(chest(p) - 0.013) - 0.0075, np.abs(p[..., 1] - 0.85 - 0.95 * p[..., 0]) - 0.034), -p[..., 2])
    objs.append(part("hoodie", sash, (-0.24, 0.6, 0.0), (0.24, 1.1, 0.23), 0.0058, fabric("#3d9c9a", "#2c7d80", "jersey"), 900))
    star = lambda p: np.maximum((np.hypot(p[..., 0] - 0.07, p[..., 1] - 0.92) - 0.022 - 0.008 * np.cos(8 * np.arctan2(p[..., 0] - 0.07, p[..., 1] - 0.92))) * 0.7, np.maximum(np.abs(chest(p) - 0.024) - 0.009, -p[..., 2]))
    objs.append(part("hoodie", star, (0.03, 0.88, 0.05), (0.11, 0.96, 0.23), 0.0036, gold, 420))
    strands_ = None
    for row, (rx, dy, k) in enumerate(((0.082, 0.05, 0.0112), (0.092, 0.095, 0.0118))):
        for i in range(15):
            a = math.radians(-84 + 12 * i)
            y = 1.058 - dy * math.cos(a) ** 1.5 if math.cos(a) > 0 else 1.058
            z = max((z for z in np.linspace(0.0, 0.24, 90) if chest(np.array([math.sin(a) * rx, y, z])) < 0.004), default=0.02)
            b = ellipsoid((math.sin(a) * rx, y, z + 0.004), (k,) * 3)
            strands_ = b if strands_ is None else (lambda p, x=strands_, y=b: np.minimum(x(p), y(p)))
    objs.append(part("collar", strands_, (-0.12, 0.93, -0.03), (0.12, 1.09, 0.22), 0.0044, kit.gloss("#f7efe0", 0.15, 0.3), 1700))
    # A fur that slipped off one shoulder in 1962
    fur = both(lambda s: limb([(0, 1.02, -0.125), (s * 0.13, 1.03, -0.075), (s * 0.196, 0.985, 0.01), (s * 0.165, 0.86, 0.105), (s * 0.142, 0.72, 0.15)], [0.034, 0.042, 0.043, 0.04, 0.034]))
    tuft = lambda p: 0.007 * np.sin(p[..., 0] * 120 + 2 * np.sin(p[..., 1] * 60)) * np.sin(p[..., 1] * 105) * np.sin(p[..., 2] * 115)
    objs.append(part("hoodie", ripple(fur, tuft), (-0.28, 0.65, -0.2), (0.28, 1.12, 0.22), 0.0072, fabric("#f6ead2", "#d9c3a0", "fleece"), 3200))

    def skirt(p):
        x, y, z = p[..., 0], p[..., 1], p[..., 2]
        t = np.clip((0.7 - y) / 0.6, 0, 1)
        a = np.arctan2(x, z)
        k = np.sqrt((x / (0.182 + 0.095 * t ** 0.8)) ** 2 + ((z + 0.02 * t) / (0.15 + 0.095 * t ** 0.8)) ** 2) / (1 + 0.045 * t * np.sin(a * 13))
        return np.maximum((k - 1) * 0.18, y - 0.7)
    objs.append(part("robe", lambda p: np.maximum(skirt(p), 0.085 - p[..., 1]), (-0.33, 0.05, -0.32), (0.33, 0.73, 0.3), 0.0095, velvet, 3400))
    objs.append(part("robe", lambda p: np.maximum(np.abs(skirt(p) - 0.004) - 0.009, np.abs(p[..., 1] - 0.105) - 0.02), (-0.34, 0.06, -0.33), (0.34, 0.15, 0.31), 0.008, fabric("#f2dc9c", "#dcbf6c", "jersey"), 1400))
    objs.append(part("legs", both(lambda s: limb([(s * 0.075, 0.5, 0), (s * 0.08, 0.09, -0.01)], [0.06, 0.036])), (-0.16, 0.03, -0.1), (0.16, 0.58, 0.1), 0.0085, fabric("#f0dcc8", None, "jersey"), 500))
    objs.append(part("feet", cut(both(lambda s: blend(0.018, ellipsoid((s * 0.083, 0.05, 0.055), (0.04, 0.034, 0.098)), limb([(s * 0.082, 0.085, -0.018), (s * 0.082, 0.045, -0.024)], [0.036, 0.034]))), (0, 0.004, 0), (0, -1, 0)), (-0.15, -0.005, -0.1), (0.15, 0.13, 0.18), 0.006, gold, 900))
    # Opera gloves, for handling teacups
    glove = fabric("#f7efe0", "#e6dac4", "jersey")
    arms = both(lambda s: limb([(s * 0.148, 1.0, -0.01), (s * 0.215, 0.81, -0.012), (s * 0.24, 0.6, 0.018)], [0.054, 0.05, 0.038]))
    objs.append(part("sleeve", cut(arms, (0.21, 0.81, -0.01), (0.1, -1, 0)), (-0.3, 0.78, -0.1), (0.3, 1.08, 0.08), 0.0078, sk, 900))
    objs.append(part("sleeve", ripple(cut(arms, (0.208, 0.835, -0.01), (0, 1, 0)), creases(((0.216, 0.81, 0.0), (0.25, 1, 0), 0.06, 0.005, 24, 0.4), ((0.236, 0.65, 0.0), (0, 1, 0), 0.05, 0.004, 26, 0.3))), (-0.32, 0.55, -0.1), (0.32, 0.86, 0.1), 0.007, glove, 1500))
    objs.append(part("sleeve", both(lambda s: strip((s * 0.207, 0.845, -0.011), (s * 0.213, 0.82, -0.011), 0.053, 0.053, 0.007)), (-0.3, 0.79, -0.09), (0.3, 0.88, 0.07), 0.0058, gold, 600))
    for s in (1, -1):
        objs.append(part("hand", hand(s, (s * 0.243, 0.6, 0.02), glove, 0.92), (s * 0.243 - 0.09, 0.43, -0.07), (s * 0.243 + 0.09, 0.68, 0.13), 0.0046, glove, 1000))
    bones = {
        "hips": ((0, 0.58, 0), (0, 0.74, 0), None), "chest": ((0, 0.74, 0), (0, 1.02, 0), "hips"), "head": ((0, 1.08, 0.0), (0, 1.45, 0.0), "chest"),
        "brow": ((0, 1.4, 0.12), (0, 1.44, 0.12), "head"),
        "arm.L": ((0.148, 1.01, -0.01), (0.215, 0.81, -0.012), "chest"), "fore.L": ((0.215, 0.81, -0.012), (0.246, 0.46, 0.02), "arm.L"),
        "leg.L": ((0.075, 0.56, 0), (0.078, 0.32, 0.004), "hips"), "shin.L": ((0.078, 0.32, 0.004), (0.081, 0.09, 0.0), "leg.L"),
        "foot.L": ((0.081, 0.09, 0.0), (0.083, 0.035, 0.09), "shin.L"), "hem": ((0, 0.6, 0), (0, 0.64, 0), "hips"),
    }
    return objs, bones


def conductor():
    """Inspector Punch: a barrel of a chest, buttoned to the chin, and a
    moustache that arrives a moment before the rest."""
    face = "#dd9f80"
    sk = skin(face, "#b8432f", [((0, 1.735, 0.2), 0.055, 0.7), ((0.075, 1.72, 0.12), 0.05, 0.6), ((-0.075, 1.72, 0.12), 0.05, 0.6)])
    skull = blend(0.04, ellipsoid((0, 1.8, 0.03), (0.107, 0.108, 0.12)), ellipsoid((0, 1.7, 0.055), (0.118, 0.09, 0.1)), ellipsoid((0, 1.645, 0.085), (0.075, 0.04, 0.05)), ellipsoid((0, 1.605, 0.05), (0.1, 0.04, 0.075)),
                  limb([(0, 1.68, -0.01), (0, 1.5, -0.03)], [0.1, 0.12]))
    nose = blend(0.015, limb([(0, 1.785, 0.142), (0, 1.75, 0.185)], [0.016, 0.026]), ellipsoid((0, 1.74, 0.2), (0.042, 0.034, 0.036)))
    ears = both(lambda s: carve(ellipsoid((s * 0.124, 1.755, 0.01), (0.022, 0.04, 0.028)), ellipsoid((s * 0.142, 1.757, 0.02), (0.012, 0.024, 0.015)), 0.006))
    head = blend(0.015, blend(0.028, skull, both(lambda s: ellipsoid((s * 0.076, 1.712, 0.1), (0.05, 0.04, 0.042)))), nose, ears)
    objs = [part("head", head, (-0.18, 1.42, -0.17), (0.18, 1.94, 0.25), 0.006, sk, 2900)]
    objs += goggles(0.043, 1.794, 0.128, 0.036, skin("#c98a72", "#a85a4a", []))
    objs += gob((0, 1.648, 0.13), (0.056, 0.05, 0.045))
    hm = hair_mat("#8f8a8c", "#ece6e0")
    comb = lambda p: 0.0055 * (np.abs(np.sin(p[..., 1] * 95 + np.abs(p[..., 0]) * 70)) - 0.6)
    tache = blend(0.012, both(lambda s: limb([(s * 0.012, 1.7, 0.186), (s * 0.055, 1.682, 0.18), (s * 0.108, 1.664, 0.146), (s * 0.16, 1.69, 0.118), (s * 0.176, 1.735, 0.11), (s * 0.16, 1.752, 0.112)], [0.024, 0.035, 0.028, 0.018, 0.011, 0.004])))
    objs.append(part("hair", ripple(tache, comb), (-0.22, 1.6, 0.06), (0.22, 1.78, 0.24), 0.0048, hm, 2200))
    fringe = carve(ellipsoid((0, 1.775, 0.0), (0.122, 0.1, 0.128)), limb([(0, 1.77, 0.18), (0, 1.66, 0.05)], [0.088, 0.128]), 0.015)
    burns = both(lambda s: limb([(s * 0.116, 1.79, 0.035), (s * 0.123, 1.7, 0.055), (s * 0.112, 1.655, 0.075)], [0.018, 0.026, 0.014]))
    objs.append(part("hair", ripple(blend(0.012, fringe, burns), comb), (-0.17, 1.6, -0.16), (0.17, 1.9, 0.14), 0.0054, hm, 1900))
    objs.append(part("brow", ripple(both(lambda s: limb([(s * 0.014, 1.842, 0.152), (s * 0.05, 1.853, 0.145), (s * 0.095, 1.836, 0.112)], [0.009, 0.012, 0.005])), lambda p: 0.002 * np.sin(p[..., 0] * 230)), (-0.12, 1.81, 0.07), (0.12, 1.9, 0.19), 0.0042, hm, 800))
    # Peaked cap with a gold band and a very large badge
    navy, dark = fabric("#31508a", "#26406f", "wool"), fabric("#26365c", "#1c2947", "twill")
    gold = kit.gloss("#eab54a", 0.2, 0.15)
    tilt = lambda p: p[..., 1] - 0.03 - 0.16 * p[..., 2]  # pushed back a little
    around = lambda p, r, k=1.12: np.hypot(p[..., 0], p[..., 2] / k) - r
    crown = lambda p: smooth_max(around(p, 0.13 + 0.03 * np.clip((tilt(p) - 1.87) / 0.09, 0, 1)), np.abs(tilt(p) - 1.915) - 0.053, 0.022)
    objs.append(part("hat", crown, (-0.2, 1.83, -0.22), (0.2, 2.08, 0.22), 0.0062, navy, 2200))
    objs.append(part("hat", lambda p: smooth_max(around(p, 0.135), np.abs(tilt(p) - 1.868) - 0.021, 0.006), (-0.18, 1.82, -0.19), (0.18, 1.98, 0.19), 0.0056, gold, 1100))
    visor = lambda p: np.maximum(np.maximum(np.hypot(p[..., 0], (p[..., 2] - 0.07) / 1.1) - 0.13, np.abs(p[..., 1] - 1.912 + 0.3 * (p[..., 2] - 0.13) + 1.6 * p[..., 0] ** 2) - 0.007), 0.08 - p[..., 2])
    objs.append(part("hat", visor, (-0.16, 1.82, 0.06), (0.16, 1.97, 0.24), 0.0052, kit.gloss("#1d1a22", 0.12, 0.1), 900))
    objs.append(part("hat", ellipsoid((0, 1.985, 0.174), (0.03, 0.034, 0.014)), (-0.05, 1.93, 0.14), (0.05, 2.04, 0.2), 0.0046, gold, 420))
    objs.append(part("hat", ellipsoid((0, 1.985, 0.183), (0.017, 0.02, 0.011)), (-0.03, 1.95, 0.16), (0.03, 2.02, 0.21), 0.0042, kit.gloss("#a3303c", 0.2, 0.1), 200))
    # The tunic: two rows of buttons under great strain
    torso = blend(0.06, ellipsoid((0, 1.3, 0.02), (0.262, 0.2, 0.17)), ellipsoid((0, 1.1, 0.045), (0.242, 0.2, 0.19)), ellipsoid((0, 0.93, 0.01), (0.215, 0.12, 0.155)),
                  both(lambda s: limb([(s * 0.06, 1.5, -0.04), (s * 0.22, 1.42, -0.02)], [0.065, 0.085])))

    def tails(p):
        x, y, z = p[..., 0], p[..., 1], p[..., 2]
        t = np.clip((0.93 - y) / 0.25, 0, 1)
        k = np.sqrt((x / (0.225 + 0.03 * t)) ** 2 + ((z - 0.005) / (0.165 + 0.03 * t)) ** 2) / (1 + 0.02 * t * np.sin(np.arctan2(x, z) * 9))
        return np.maximum(np.maximum((k - 1) * 0.19, y - 0.94), 0.69 - y)
    coat = blend(0.03, torso, tails)
    slit = lambda p: np.maximum(np.maximum(np.abs(p[..., 0]) - 0.004 - 0.12 * np.maximum(0, 0.9 - p[..., 1]), p[..., 1] - 0.9), -p[..., 2])
    tucks = creases(((0.17, 1.12, 0.08), (0.7, 1, 0), 0.06, 0.007, 21, 0.4), ((0.12, 0.98, 0.1), (0.3, 1, 0), 0.05, 0.006, 21, 0.4))
    objs.append(part("hoodie", ripple(carve(coat, slit, 0.006), tucks), (-0.36, 0.65, -0.24), (0.36, 1.6, 0.28), 0.0092, navy, 4200))
    at = lambda x, y: max((z for z in np.linspace(0.05, 0.3, 120) if coat(np.array([x, y, z])) < 0), default=0.15)
    knobs = None
    for i, y in enumerate((1.36, 1.26, 1.16, 1.06)):
        for s in (-1, 1):
            x = s * (0.1 - i * 0.012)
            b = ellipsoid((x, y, at(x, y) + 0.005), (0.0175, 0.0175, 0.011))
            knobs = b if knobs is None else (lambda p, x=knobs, y=b: np.minimum(x(p), y(p)))
    objs.append(part("hoodie", knobs, (-0.13, 1.02, 0.08), (0.13, 1.39, 0.27), 0.0052, gold, 1500))
    piping = lambda p: np.maximum(np.maximum(np.abs(coat(p)) - 0.007, np.abs(p[..., 0]) - 0.006), np.maximum(-p[..., 2], np.abs(p[..., 1] - 1.23) - 0.27))
    objs.append(part("hoodie", piping, (-0.02, 0.95, 0.04), (0.02, 1.51, 0.27), 0.0048, gold, 600))
    objs.append(part("belt", lambda p: smooth_max(coat(p) - 0.009, np.abs(p[..., 1] - 0.95) - 0.026, 0.006), (-0.3, 0.9, -0.22), (0.3, 1.0, 0.28), 0.0078, kit.gloss("#6a3a22", 0.35, 0.2), 1300))
    objs.append(part("belt", lambda p: np.maximum(np.maximum(np.maximum(np.abs(p[..., 0]) - 0.042, np.abs(p[..., 1] - 0.95) - 0.034), -np.maximum(np.abs(p[..., 0]) - 0.024, np.abs(p[..., 1] - 0.95) - 0.017)), np.abs(p[..., 2] - at(0, 0.95) - 0.012) - 0.008), (-0.06, 0.9, 0.1), (0.06, 1.0, 0.3), 0.005, gold, 500))
    stand = lambda p: smooth_max(np.abs(np.hypot(p[..., 0] / 1.1, p[..., 2] + 0.012) - 0.118) - 0.012, np.abs(p[..., 1] - 1.535 + 0.25 * p[..., 2]) - 0.038, 0.008)
    objs.append(part("collar", stand, (-0.17, 1.44, -0.17), (0.17, 1.62, 0.15), 0.0062, navy, 1100))
    objs.append(part("collar", lambda p: smooth_max(np.abs(np.hypot(p[..., 0] / 1.1, p[..., 2] + 0.012) - 0.12) - 0.014, np.abs(p[..., 1] - 1.57 + 0.25 * p[..., 2]) - 0.007, 0.004), (-0.17, 1.5, -0.17), (0.17, 1.62, 0.15), 0.0054, gold, 800))
    # Shoulder boards with a fringe
    board = both(lambda s: lambda p: smooth_max(ellipsoid((s * 0.275, 1.478, -0.02), (0.085, 0.05, 0.07))(p), 1.476 - p[..., 1] - 0.45 * (np.abs(p[..., 0]) - 0.27), 0.008))
    objs.append(part("hoodie", ripple(board, lambda p: 0.004 * np.sin(p[..., 2] * 230) * (np.abs(p[..., 0]) > 0.3)), (-0.38, 1.4, -0.11), (0.38, 1.55, 0.07), 0.0058, gold, 1400))
    # The strap of a ticket bag, and the bag
    strap_ = lambda p: np.maximum(np.maximum(np.abs(coat(p) - 0.009) - 0.007, np.abs(p[..., 0] + 0.05 - 0.62 * (p[..., 1] - 1.25)) * 0.85 - 0.02), np.maximum(-0.02 - p[..., 2], 0.93 - p[..., 1]))
    objs.append(part("hoodie", strap_, (-0.3, 0.9, -0.03), (0.3, 1.56, 0.3), 0.0062, kit.gloss("#8a5230", 0.35, 0.2), 1100))
    pouch = lambda p: smooth_max(smooth_max(np.abs(p[..., 0] + 0.225) - 0.075, np.abs(p[..., 1] - 0.83) - 0.075, 0.02), np.abs(p[..., 2] - 0.135) - 0.042, 0.02)
    objs.append(part("belt", pouch, (-0.33, 0.72, 0.06), (-0.12, 0.94, 0.21), 0.0068, kit.gloss("#8a5230", 0.35, 0.25), 900))
    objs.append(part("belt", ellipsoid((-0.225, 0.82, 0.18), (0.016, 0.016, 0.01)), (-0.25, 0.79, 0.15), (-0.2, 0.85, 0.2), 0.0045, gold, 120))
    arms = both(lambda s: limb([(s * 0.262, 1.4, -0.015), (s * 0.355, 1.16, -0.005), (s * 0.405, 0.92, 0.03)], [0.092, 0.08, 0.068]))
    arms = ripple(cut(arms, (0.4, 0.94, 0.027), (0.15, -1, 0.1)), creases(((0.355, 1.16, 0.03), (0.25, 1, 0), 0.075, 0.01, 19, 0.5), ((0.39, 1.0, 0.0), (0.1, 1, 0), 0.045, 0.007, 22, 0.35), ((0.27, 1.35, 0.0), (1, 0.7, 0), 0.05, 0.007, 20, 0.3)))
    objs.append(part("sleeve", arms, (-0.52, 0.86, -0.14), (0.52, 1.52, 0.14), 0.0086, navy, 2700))
    for a, b, m in (((0.386, 1.01, 0.013), (0.403, 0.93, 0.028), dark), ((0.384, 1.022, 0.012), (0.387, 1.007, 0.014), gold)):
        objs.append(part("sleeve", both(lambda s, a=a, b=b: strip((s * a[0], *a[1:]), (s * b[0], *b[1:]), 0.078, 0.076, 0.009, 0.004)), (-0.5, 0.88, -0.1), (0.5, 1.06, 0.13), 0.0064, m, 900))
    glove = fabric("#f7f0e0", "#e6dcc6", "jersey")
    for s in (1, -1):
        objs.append(part("hand", hand(s, (s * 0.415, 0.905, 0.033), glove, 1.22), (s * 0.415 - 0.12, 0.67, -0.09), (s * 0.415 + 0.12, 1.02, 0.18), 0.0054, glove, 1100))
    legs = both(lambda s: blend(0.04, limb([(s * 0.085, 0.84, 0), (s * 0.095, 0.46, 0.008), (s * 0.097, 0.1, -0.008)], [0.105, 0.077, 0.068]), ellipsoid((s * 0.045, 0.83, 0), (0.125, 0.07, 0.115))))
    legs = ripple(cut(legs, (0, 0.105, 0), (0, -1, 0)), creases(((0.097, 0.2, 0.0), (0, 1, 0), 0.055, 0.009, 21, 0.35), ((0.095, 0.46, 0.04), (0.2, 1, 0), 0.05, 0.007, 23, 0.5)))
    objs.append(part("legs", legs, (-0.24, 0.02, -0.15), (0.24, 0.93, 0.15), 0.0088, dark, 2300))
    objs.append(part("legs", both(lambda s: lambda p: np.maximum(np.maximum(legs(p) - 0.004, np.abs(p[..., 2]) - 0.011), 0.08 - s * p[..., 0])), (-0.22, 0.08, -0.03), (0.22, 0.72, 0.03), 0.0066, flatmat("#eab54a"), 700))
    boot = both(lambda s: blend(0.022, ellipsoid((s * 0.1, 0.058, 0.05), (0.058, 0.046, 0.118)), limb([(s * 0.098, 0.13, -0.012), (s * 0.098, 0.06, -0.02)], [0.056, 0.056])))
    objs.append(part("feet", cut(boot, (0, 0.02, 0), (0, -1, 0)), (-0.18, -0.01, -0.12), (0.18, 0.2, 0.2), 0.0068, kit.gloss("#241f26", 0.12, 0.08), 1200))
    objs.append(part("feet", both(lambda s: lambda p: np.maximum(ellipsoid((s * 0.1, 0.02, 0.04), (0.064, 0.09, 0.136))(p), np.abs(p[..., 1] - 0.013) - 0.014)), (-0.18, -0.01, -0.12), (0.18, 0.05, 0.2), 0.0064, kit.gloss("#5a3a28", 0.6, 0.1), 420))
    bones = {
        "hips": ((0, 0.84, 0), (0, 1.0, 0), None), "chest": ((0, 1.0, 0), (0, 1.5, 0), "hips"), "head": ((0, 1.58, 0.0), (0, 1.94, 0.0), "chest"),
        "brow": ((0, 1.855, 0.14), (0, 1.895, 0.14), "head"),
        "arm.L": ((0.262, 1.4, -0.01), (0.355, 1.16, 0.0), "chest"), "fore.L": ((0.355, 1.16, 0.0), (0.425, 0.77, 0.04), "arm.L"),
        "leg.L": ((0.085, 0.84, 0), (0.095, 0.46, 0.008), "hips"), "shin.L": ((0.095, 0.46, 0.008), (0.097, 0.1, 0.0), "leg.L"),
        "foot.L": ((0.097, 0.1, 0.0), (0.1, 0.04, 0.1), "shin.L"),
    }
    return objs, bones


def _guest_bones(y=0.0):
    """The bones that the later guests share; `y` sets the shoulders lower."""
    return {
        "hips": ((0, 0.84, 0), (0, 1.0, 0), None), "chest": ((0, 1.0, 0), (0, 1.5 - y, 0), "hips"), "head": ((0, 1.58 - y, 0.0), (0, 1.94 - y, 0.0), "chest"),
        "brow": ((0, 1.855 - y, 0.14), (0, 1.895 - y, 0.14), "head"),
        "arm.L": ((0.2, 1.4 - y, -0.01), (0.275, 1.16 - y, 0.0), "chest"), "fore.L": ((0.275, 1.16 - y, 0.0), (0.33, 0.77 - y, 0.04), "arm.L"),
        "leg.L": ((0.078, 0.84, 0), (0.086, 0.46, 0.008), "hips"), "shin.L": ((0.086, 0.46, 0.008), (0.088, 0.1, 0.0), "leg.L"),
        "foot.L": ((0.088, 0.1, 0.0), (0.09, 0.04, 0.1), "shin.L"),
    }


def _on(solid_, x, y, lo=0.02, hi=0.32):
    """How far forward a shape reaches at that height."""
    return max((z for z in np.linspace(lo, hi, 140) if solid_(np.array([x, y, z])) < 0), default=0.1)


def _buttons(solid_, spots, r, mat):
    out = None
    for x, y in spots:
        b = ellipsoid((x, y, _on(solid_, x, y) + 0.004), (r, r, r * 0.6))
        out = b if out is None else (lambda p, a=out, b=b: np.minimum(a(p), b(p)))
    xs, ys = [s[0] for s in spots], [s[1] for s in spots]
    return part("hoodie", out, (min(xs) - 0.03, min(ys) - 0.03, 0.02), (max(xs) + 0.03, max(ys) + 0.03, 0.34), 0.0046, mat, 130 * len(spots))


def manager():
    """Mr. Marula: thirty years at the desk, never once raised an eyebrow. He
    has been keeping that for Baz."""
    face = "#8a5638"
    sk = skin(face, "#7a3524", [((0, 1.735, 0.2), 0.05, 0.35), ((0.07, 1.72, 0.12), 0.05, 0.3), ((-0.07, 1.72, 0.12), 0.05, 0.3)])
    skull = blend(0.04, ellipsoid((0, 1.81, 0.025), (0.106, 0.118, 0.124)), ellipsoid((0, 1.7, 0.055), (0.092, 0.092, 0.092)), ellipsoid((0, 1.64, 0.088), (0.05, 0.036, 0.042)),
                  limb([(0, 1.68, -0.01), (0, 1.5, -0.03)], [0.07, 0.074]))
    nose = blend(0.015, limb([(0, 1.792, 0.138), (0, 1.75, 0.178)], [0.014, 0.022]), ellipsoid((0, 1.737, 0.187), (0.04, 0.026, 0.028)))
    ears = both(lambda s: carve(ellipsoid((s * 0.112, 1.755, 0.005), (0.022, 0.042, 0.028)), ellipsoid((s * 0.13, 1.757, 0.016), (0.012, 0.025, 0.015)), 0.006))
    brow = limb([(-0.065, 1.826, 0.128), (0, 1.822, 0.142), (0.065, 1.826, 0.128)], [0.014, 0.015, 0.014])
    cheeks = both(lambda s: ellipsoid((s * 0.064, 1.725, 0.104), (0.036, 0.03, 0.032)))
    objs = [part("head", blend(0.015, blend(0.028, skull, brow, cheeks), nose, ears), (-0.17, 1.42, -0.15), (0.17, 1.95, 0.25), 0.0058, sk, 3000)]
    objs += goggles(0.041, 1.795, 0.128, 0.036, skin("#744429", "#5a2a1c", []))
    objs += gob((0, 1.65, 0.122), (0.052, 0.046, 0.042))
    hm = hair_mat("#8f8a86", "#e9e4da")
    curl = lambda p: 0.0034 * np.sin(p[..., 0] * 170 + 1.5 * np.sin(p[..., 2] * 60)) * np.sin(p[..., 1] * 165) * np.sin(p[..., 2] * 160)
    crop = carve(ellipsoid((0, 1.826, 0.0), (0.123, 0.13, 0.136)), limb([(0, 1.835, 0.205), (0, 1.76, 0.16), (0, 1.66, 0.04)], [0.108, 0.102, 0.15]), 0.012)
    objs.append(part("hair", ripple(crop, curl), (-0.15, 1.68, -0.17), (0.15, 1.97, 0.16), 0.0052, hm, 2400))
    beard = carve(blend(0.018, ellipsoid((0, 1.642, 0.088), (0.082, 0.056, 0.074)), both(lambda s: limb([(s * 0.102, 1.765, 0.03), (s * 0.092, 1.675, 0.06)], [0.013, 0.026])), limb([(-0.04, 1.698, 0.15), (0, 1.703, 0.163), (0.04, 1.698, 0.15)], [0.012, 0.014, 0.012])), ellipsoid((0, 1.673, 0.155), (0.036, 0.011, 0.045)), 0.007)
    objs.append(part("hair", ripple(beard, curl), (-0.14, 1.56, -0.02), (0.14, 1.8, 0.2), 0.0048, hm, 2600))
    objs.append(part("brow", ripple(both(lambda s: limb([(s * 0.016, 1.85, 0.147), (s * 0.05, 1.861, 0.139), (s * 0.088, 1.845, 0.108)], [0.007, 0.009, 0.004])), lambda p: 0.0016 * np.sin(p[..., 0] * 230)), (-0.11, 1.82, 0.07), (0.11, 1.89, 0.18), 0.004, hm, 700))
    # Cream shirt, teal waistcoat, coral bow tie: straight as a tent pole
    body = blend(0.05, ellipsoid((0, 1.31, 0.0), (0.186, 0.18, 0.122)), ellipsoid((0, 1.1, 0.012), (0.16, 0.2, 0.12)), ellipsoid((0, 0.92, 0.0), (0.168, 0.1, 0.118)),
                 both(lambda s: limb([(s * 0.05, 1.5, -0.035), (s * 0.175, 1.425, -0.02)], [0.052, 0.064])))
    linen = fabric("#f6ecd6", "#e6d8b8", "jersey")
    objs.append(part("hoodie", ripple(body, creases(((0.14, 1.36, 0.06), (0.8, 1, 0), 0.05, 0.005, 24, 0.4))), (-0.26, 0.82, -0.17), (0.26, 1.56, 0.17), 0.0086, linen, 2000))

    def waistcoat(p):
        x, y, z = np.abs(p[..., 0]), p[..., 1], p[..., 2]
        vee = np.where(z > 0, y - 1.2 - 3.4 * x, -1)  # deep in front
        holes = x - 0.142 - 0.55 * np.maximum(0, 1.3 - y)
        hem = np.where(z > 0, 0.905 - 0.55 * np.maximum(0, 0.075 - np.abs(x - 0.06)) - y, 0.94 - y)
        part_ = np.where((z > 0) & (y < 0.94), 0.05 * (0.94 - y) / 0.05 - x, -1)
        return np.maximum.reduce([np.abs(body(p) - 0.009) - 0.006, vee, holes, hem, part_])
    objs.append(part("hoodie", waistcoat, (-0.27, 0.83, -0.18), (0.27, 1.56, 0.18), 0.0068, kit.printed("brocade", _brocade(), (0.09, 0.09), 0.55, 0.05), 3000))
    gold = kit.gloss("#e2b04a", 0.2, 0.1)
    objs.append(_buttons(lambda p: body(p) - 0.014, [(0, 1.17), (0, 1.1), (0, 1.03), (0, 0.965)], 0.0115, gold))
    # A pocket square and the chain of a watch that is always right
    objs.append(part("hoodie", ripple(lambda p: np.maximum(limb([(0.085, 1.3, _on(body, 0.085, 1.3)), (0.1, 1.345, _on(body, 0.1, 1.345) + 0.012)], [0.018, 0.026])(p), np.abs(p[..., 0] - 0.093) - 0.028), lambda p: 0.003 * np.sin(p[..., 0] * 260)), (0.04, 1.26, 0.04), (0.14, 1.39, 0.17), 0.0046, kit.cloth("#eab54a"), 360))
    chain = [(x, 1.075 - 0.032 * (1 - ((x - 0.055) / 0.055) ** 2), 0) for x in np.linspace(0.0, 0.11, 7)]
    objs.append(part("hoodie", limb([(x, y, _on(body, x, y) + 0.02) for x, y, _ in chain], [0.0055] * 7), (-0.02, 1.02, 0.06), (0.13, 1.1, 0.18), 0.0036, gold, 420))
    collar = both(lambda s: limb([(s * 0.075, 1.548, -0.03), (s * 0.078, 1.532, 0.035), (s * 0.045, 1.49, 0.098), (s * 0.075, 1.455, 0.105)], [0.018, 0.018, 0.016, 0.006], 0.8))
    objs.append(part("collar", blend(0.01, collar, limb([(-0.07, 1.552, -0.04), (0, 1.56, -0.085), (0.07, 1.552, -0.04)], [0.018] * 3)), (-0.13, 1.42, -0.13), (0.13, 1.6, 0.14), 0.0058, linen, 1000))
    tie = blend(0.006, both(lambda s: limb([(s * 0.008, 1.492, 0.122), (s * 0.05, 1.497, 0.118), (s * 0.066, 1.495, 0.112)], [0.01, 0.026, 0.022], 0.8)), ellipsoid((0, 1.492, 0.127), (0.015, 0.016, 0.012)))
    objs.append(part("collar", tie, (-0.1, 1.45, 0.08), (0.1, 1.54, 0.16), 0.0046, fabric("#e0573a", "#c04428", "twill"), 900))
    arms = both(lambda s: limb([(s * 0.195, 1.405, -0.015), (s * 0.275, 1.16, -0.005), (s * 0.315, 0.92, 0.028)], [0.066, 0.056, 0.047]))
    arms = ripple(cut(arms, (0.31, 0.93, 0.027), (0.15, -1, 0.1)), creases(((0.275, 1.16, 0.03), (0.25, 1, 0), 0.06, 0.009, 21, 0.5), ((0.3, 1.0, 0.0), (0.1, 1, 0), 0.045, 0.006, 24, 0.35)))
    objs.append(part("sleeve", arms, (-0.42, 0.86, -0.12), (0.42, 1.49, 0.12), 0.008, linen, 2200))
    objs.append(part("sleeve", both(lambda s: strip((s * 0.3, 1.0, 0.012), (s * 0.314, 0.925, 0.027), 0.054, 0.052, 0.008, 0.004)), (-0.42, 0.88, -0.08), (0.42, 1.04, 0.12), 0.006, linen, 800))
    objs.append(part("sleeve", both(lambda s: strip((s * 0.249, 1.245, -0.01), (s * 0.254, 1.222, -0.009), 0.0625, 0.0625, 0.006, 0.003)), (-0.36, 1.17, -0.1), (0.36, 1.29, 0.09), 0.0056, fabric("#e0573a", None, "rib"), 800))
    objs.append(part("sleeve", both(lambda s: ellipsoid((s * 0.314, 0.95, 0.077), (0.01, 0.01, 0.008))), (-0.34, 0.93, 0.05), (0.34, 0.97, 0.1), 0.004, gold, 160))
    for s in (1, -1):
        objs.append(part("hand", hand(s, (s * 0.322, 0.9, 0.031), sk, 1.12), (s * 0.322 - 0.11, 0.67, -0.09), (s * 0.322 + 0.11, 1.0, 0.17), 0.005, sk, 1100))
    legs = both(lambda s: blend(0.04, limb([(s * 0.078, 0.84, 0), (s * 0.086, 0.46, 0.008), (s * 0.088, 0.1, -0.008)], [0.086, 0.064, 0.058]), ellipsoid((s * 0.045, 0.85, 0), (0.115, 0.075, 0.105))))
    legs = ripple(cut(legs, (0, 0.1, 0), (0, -1, 0)), creases(((0.088, 0.19, 0.0), (0, 1, 0), 0.05, 0.008, 22, 0.35), ((0.086, 0.46, 0.04), (0.2, 1, 0), 0.045, 0.006, 24, 0.5)))
    objs.append(part("legs", legs, (-0.22, 0.02, -0.14), (0.22, 0.95, 0.14), 0.0084, fabric("#4a3b35", "#382c28", "wool"), 2200))
    shoe = both(lambda s: blend(0.02, ellipsoid((s * 0.09, 0.05, 0.055), (0.048, 0.04, 0.118)), limb([(s * 0.088, 0.1, -0.015), (s * 0.088, 0.055, -0.02)], [0.046, 0.05])))
    objs.append(part("feet", cut(shoe, (0, 0.018, 0), (0, -1, 0)), (-0.17, -0.01, -0.12), (0.17, 0.17, 0.2), 0.0062, kit.gloss("#7a2f24", 0.1, 0.05), 1200))
    objs.append(part("feet", both(lambda s: lambda p: np.maximum(ellipsoid((s * 0.09, 0.02, 0.045), (0.054, 0.09, 0.134))(p), np.abs(p[..., 1] - 0.012) - 0.013)), (-0.17, -0.01, -0.12), (0.17, 0.05, 0.2), 0.006, kit.gloss("#2a1a16", 0.5, 0.1), 420))
    return objs, _guest_bones()


def _brocade():
    im, d = kit.canvas(128, 128, "#2a6f6c")
    for i in range(2):
        for j in range(2):
            x, y = 32 + i * 64, 32 + j * 64 + (i % 2) * 0
            d.polygon([(x, y - 20), (x + 14, y), (x, y + 20), (x - 14, y)], fill="#3f8f88")
            d.ellipse((x - 5, y - 5, x + 5, y + 5), fill="#e0b455")
    return im


def birder():
    """Professor Plover: four thousand species seen, all of them twice, and
    built a little like the last one."""
    y0 = 0.16  # stands lower than the others
    up = lambda p: (p[0], p[1] - y0, p[2])
    face = "#e2ab88"
    sk = skin(face, "#c0452f", [((0, 1.735 - y0, 0.24), 0.07, 0.8), ((0.07, 1.71 - y0, 0.12), 0.05, 0.6), ((-0.07, 1.71 - y0, 0.12), 0.05, 0.6)])
    skull = blend(0.04, ellipsoid(up((0, 1.8, 0.025)), (0.102, 0.108, 0.118)), ellipsoid(up((0, 1.7, 0.05)), (0.086, 0.08, 0.088)), ellipsoid(up((0, 1.645, 0.09)), (0.04, 0.03, 0.036)),
                  limb([up((0, 1.68, -0.01)), up((0, 1.48, -0.02))], [0.055, 0.056]))
    # A nose for finding things, pointed and long
    nose = blend(0.012, limb([up((0, 1.79, 0.13)), up((0, 1.76, 0.2)), up((0, 1.722, 0.27))], [0.014, 0.024, 0.013]), ellipsoid(up((0, 1.748, 0.205)), (0.028, 0.022, 0.03)))
    ears = both(lambda s: ellipsoid(up((s * 0.105, 1.745, 0.0)), (0.018, 0.038, 0.026)))
    objs = [part("head", blend(0.014, blend(0.028, skull, both(lambda s: ellipsoid(up((s * 0.06, 1.71, 0.1)), (0.034, 0.028, 0.03)))), nose, ears), up((-0.16, 1.4, -0.14)), up((0.16, 1.94, 0.3)), 0.0056, sk, 3000)]
    objs += goggles(0.044, 1.792 - y0, 0.122, 0.037, skin("#c98c6c", "#a85a4a", []))
    objs += gob(up((0, 1.65, 0.115)), (0.05, 0.044, 0.04))
    hm = hair_mat("#c9beb0", "#fbf5ea")
    lock = lambda p: 0.0055 * (np.abs(np.sin(np.arctan2(p[..., 0], p[..., 2] + 0.02) * 13 + p[..., 1] * 18)) - 0.6)
    bob = carve(blend(0.03, ellipsoid(up((0, 1.79, -0.01)), (0.125, 0.115, 0.13)), both(lambda s: limb([up((s * 0.108, 1.76, 0.0)), up((s * 0.128, 1.67, 0.01)), up((s * 0.142, 1.6, 0.03))], [0.04, 0.042, 0.016])), limb([up((-0.09, 1.66, -0.07)), up((0, 1.65, -0.1)), up((0.09, 1.66, -0.07))], [0.05, 0.055, 0.05])),
                limb([up((0, 1.79, 0.2)), up((0, 1.62, 0.09))], [0.1, 0.098]), 0.015)
    objs.append(part("hair", ripple(bob, lock), up((-0.19, 1.55, -0.18)), up((0.19, 1.93, 0.14)), 0.0054, hm, 2800))
    objs.append(part("brow", ripple(both(lambda s: limb([up((s * 0.02, 1.853, 0.146)), up((s * 0.052, 1.866, 0.136)), up((s * 0.09, 1.848, 0.1))], [0.007, 0.0095, 0.004])), lambda p: 0.002 * np.sin(p[..., 0] * 230)), up((-0.12, 1.82, 0.06)), up((0.12, 1.9, 0.18)), 0.004, hm, 700))
    # Glasses as round as the eyes of an owl

    def specs(s):
        c = np.array(up((s * 0.05, 1.792, 0.178)))

        def f(p):
            q = p - c
            z = q[..., 2] + 0.35 * np.abs(q[..., 0]) * (s * q[..., 0] > 0)
            return np.sqrt((np.hypot(q[..., 0], q[..., 1]) - 0.045) ** 2 + z ** 2) - 0.0058
        arm_ = limb([up((s * 0.093, 1.797, 0.16)), up((s * 0.108, 1.79, 0.06)), up((s * 0.112, 1.775, -0.01))], [0.0045] * 3)
        return lambda p: np.minimum(f(p), arm_(p))
    objs.append(part("specs", blend(0.003, both(specs), limb([up((-0.01, 1.8, 0.182)), up((0.01, 1.8, 0.182))], [0.005, 0.005])), up((-0.14, 1.72, -0.03)), up((0.14, 1.86, 0.21)), 0.0036, kit.gloss("#c8452f", 0.25, 0.1), 1700))
    # A floppy hat with a brim for all weathers, and somebody's feather
    felt = fabric("#e9dcb8", "#d2bf92", "twill")
    tip = lambda p: p[..., 1] - (1.893 - y0) - 0.24 * p[..., 2]  # pushed back to see

    def brim(p):
        q = np.hypot(p[..., 0], p[..., 2])
        wave = 0.014 * np.sin(np.arctan2(p[..., 0], p[..., 2]) * 4 + 0.6) * np.clip(q / 0.17 - 0.75, 0, 1)
        return np.maximum(q - 0.235, np.abs(tip(p) + 0.5 * np.maximum(0, q - 0.12) - wave) - 0.0075)
    crown = lambda p: smooth_max(np.hypot(p[..., 0], p[..., 2] / 1.08) - 0.131 + 0.16 * np.maximum(0, tip(p)), np.abs(tip(p) - 0.045) - 0.052, 0.022)
    objs.append(part("hat", blend(0.014, brim, crown), up((-0.26, 1.72, -0.27)), up((0.26, 2.05, 0.27)), 0.0066, felt, 3000))
    objs.append(part("hat", lambda p: smooth_max(np.hypot(p[..., 0], p[..., 2] / 1.08) - 0.137, np.abs(tip(p) - 0.022) - 0.014, 0.004), up((-0.17, 1.82, -0.18)), up((0.17, 2.0, 0.18)), 0.0056, fabric("#2f7f7a", None, "twill"), 900))
    objs.append(part("hat", lambda p: np.maximum(limb([up((0.132, 1.905, 0.02)), up((0.165, 1.99, -0.03)), up((0.16, 2.08, -0.1))], [0.01, 0.026, 0.004])(p), np.abs(p[..., 0] - 0.13 - 0.35 * (p[..., 1] - 1.89 + y0) + 0.9 * np.maximum(0, p[..., 1] - 1.99 + y0)) - 0.006), up((0.09, 1.86, -0.14)), up((0.21, 2.11, 0.06)), 0.0046, kit.gloss("#3f8fb8", 0.5, 0.1), 500))
    # Checked shirt under a waistcoat that is mostly pockets
    body = blend(0.05, ellipsoid(up((0, 1.32, -0.01)), (0.15, 0.17, 0.108)), ellipsoid((0, 1.0, 0.03), (0.165, 0.16, 0.14)), ellipsoid((0, 0.88, 0.0), (0.16, 0.09, 0.125)),
                 both(lambda s: limb([up((s * 0.04, 1.49, -0.03)), up((s * 0.148, 1.425, -0.02))], [0.046, 0.058])))
    check = tartan("birder", "#c94f3c", "#f0dfb8", "#2f6f7a", 0.12)
    objs.append(part("hoodie", body, (-0.24, 0.78, -0.18), (0.24, 1.42, 0.2), 0.0084, check, 1700))
    khaki = fabric("#a7a05c", "#8a8446", "twill")

    def vest(p):
        x, y, z = np.abs(p[..., 0]), p[..., 1], p[..., 2]
        front = np.where(z > 0, 0.03 + 0.3 * np.maximum(0, y - 1.12) - x, -1)
        holes = x - 0.122 - 0.7 * np.maximum(0, 1.2 - y)
        return np.maximum.reduce([np.abs(body(p) - 0.012) - 0.0075, front, holes, 0.845 - y])
    objs.append(part("hoodie", vest, (-0.26, 0.8, -0.19), (0.26, 1.42, 0.22), 0.007, khaki, 2800))
    pockets = None
    for x, y, w, h in ((0.095, 1.12, 0.036, 0.034), (-0.095, 1.12, 0.036, 0.034), (0.105, 0.94, 0.045, 0.045), (-0.105, 0.94, 0.045, 0.045)):
        q = lambda p, x=x, y=y, w=w, h=h: smooth_max(np.maximum(np.abs(p[..., 0] - x) - w, np.abs(p[..., 1] - y) - h), np.maximum(body(p) - 0.036, -p[..., 2]), 0.012)
        flap = lambda p, x=x, y=y, w=w, h=h: smooth_max(np.maximum(np.abs(p[..., 0] - x) - w - 0.004, np.abs(p[..., 1] - y - h * 0.75) - h * 0.32), np.maximum(body(p) - 0.041, -p[..., 2]), 0.005)
        f = lambda p, q=q, flap=flap: np.minimum(q(p), flap(p))
        pockets = f if pockets is None else (lambda p, a=pockets, b=f: np.minimum(a(p), b(p)))
    objs.append(part("hoodie", pockets, (-0.17, 0.86, 0.0), (0.17, 1.18, 0.24), 0.006, khaki, 2000))
    objs.append(part("hoodie", limb([(-0.09, 1.13, 0.165), (-0.088, 1.2, 0.16)], [0.008, 0.007]), (-0.12, 1.1, 0.12), (-0.06, 1.23, 0.19), 0.004, kit.gloss("#eab54a", 0.3), 200))
    objs.append(part("collar", blend(0.008, both(lambda s: limb([up((s * 0.06, 1.52, -0.035)), up((s * 0.064, 1.505, 0.02)), up((s * 0.03, 1.47, 0.078)), up((s * 0.075, 1.43, 0.09))], [0.016, 0.016, 0.014, 0.006], 0.8)), limb([up((-0.058, 1.522, -0.04)), up((0, 1.53, -0.07)), up((0.058, 1.522, -0.04))], [0.016] * 3)), up((-0.11, 1.4, -0.11)), up((0.11, 1.56, 0.12)), 0.0054, check, 900))
    # Binoculars, worn smooth
    z = _on(body, 0.0, 1.13) + 0.05
    tubes = both(lambda s: blend(0.008, limb([(s * 0.032, 1.165, z - 0.012), (s * 0.034, 1.12, z), (s * 0.038, 1.07, z + 0.014)], [0.02, 0.023, 0.032])))
    objs.append(part("collar", blend(0.008, tubes, limb([(-0.03, 1.13, z), (0.03, 1.13, z)], [0.013, 0.013])), (-0.09, 1.01, z - 0.06), (0.09, 1.2, z + 0.07), 0.0052, kit.gloss("#33302f", 0.35, 0.15), 1300))
    strap_ = both(lambda s: limb([(s * 0.034, 1.17, z - 0.01), (s * 0.075, 1.29, _on(body, 0.075, 1.27) + 0.022), (s * 0.075, 1.345, 0.02), (s * 0.05, 1.37, -0.06)], [0.006] * 4))
    objs.append(part("collar", strap_, (-0.11, 1.13, -0.1), (0.11, 1.4, 0.24), 0.0044, kit.cloth("#7a4a28"), 700))
    arms = both(lambda s: limb([up((s * 0.165, 1.405, -0.015)), up((s * 0.245, 1.16, -0.005)), up((s * 0.285, 0.93, 0.028))], [0.056, 0.047, 0.042]))
    arms = ripple(cut(arms, up((0.283, 0.94, 0.027)), (0.15, -1, 0.1)), creases((up((0.245, 1.16, 0.03)), (0.25, 1, 0), 0.055, 0.008, 23, 0.5)))
    objs.append(part("sleeve", arms, up((-0.38, 0.86, -0.12)), up((0.38, 1.48, 0.12)), 0.0076, check, 1900))
    objs.append(part("sleeve", both(lambda s: strip(up((s * 0.274, 0.99, 0.014)), up((s * 0.283, 0.94, 0.027)), 0.05, 0.049, 0.008, 0.004)), up((-0.38, 0.88, -0.08)), up((0.38, 1.03, 0.12)), 0.006, check, 700))
    for s in (1, -1):
        w = up((s * 0.29, 0.91, 0.031))
        objs.append(part("hand", hand(s, w, sk, 1.05), (w[0] - 0.11, w[1] - 0.22, -0.09), (w[0] + 0.11, w[1] + 0.1, 0.17), 0.0048, sk, 1000))
    # Shorts like two flags, legs like two poles
    shorts = both(lambda s: blend(0.05, limb([(s * 0.075, 0.84, 0), (s * 0.098, 0.54, 0.008)], [0.096, 0.112]), ellipsoid((s * 0.045, 0.84, 0), (0.115, 0.075, 0.108))))
    objs.append(part("legs", ripple(cut(shorts, (0, 0.53, 0), (0, -1, 0)), creases(((0.09, 0.74, 0.08), (0.6, 1, 0), 0.05, 0.007, 22, 0.3), ((0.1, 0.6, 0.0), (0.2, 1, 0), 0.05, 0.005, 24, 0.4))), (-0.24, 0.45, -0.15), (0.24, 0.94, 0.15), 0.008, fabric("#c9b98a", "#b0a070", "twill"), 1900))
    shins = both(lambda s: limb([(s * 0.082, 0.62, 0), (s * 0.086, 0.46, 0.008), (s * 0.088, 0.28, -0.01), (s * 0.088, 0.09, -0.008)], [0.045, 0.036, 0.04, 0.03]))
    objs.append(part("legs", shins, (-0.16, 0.02, -0.08), (0.16, 0.68, 0.08), 0.0072, sk, 900))
    sock = lambda p: np.maximum(shins(p) - 0.009, p[..., 1] - 0.385)
    objs.append(part("legs", sock, (-0.16, 0.05, -0.08), (0.16, 0.42, 0.08), 0.0068, fabric("#e2a43a", "#c88a28", "rib"), 1100))
    objs.append(part("legs", lambda p: np.maximum(shins(p) - 0.016, np.abs(p[..., 1] - 0.37) - 0.02), (-0.16, 0.33, -0.08), (0.16, 0.41, 0.08), 0.0062, fabric("#2f7f7a", None, "rib"), 600))
    objs += trainers(0.09, 0.125, 0.045, kit.cloth("#8a5a34", "#6f4526", 90), kit.gloss("#4a3222", 0.6, 0.15), flatmat("#e8d29a"), None, 0.03)
    return objs, _guest_bones(y0)


def meerkat():
    """Corporal Twitch: on duty, standing up, at all times."""
    n = kit.Nodes("meerfur")
    speck = n.noise(150, 4, (1, 0.4, 1), shift=False)
    c = n.ramp(speck, [(0.32, lin("#a8743f")), (0.55, lin("#d8a564")), (0.75, lin("#efc98c"))])
    axes = n.new("ShaderNodeSeparateXYZ")
    n.link(n.pos, axes.inputs[0])
    # Bars across the back, a pale front, and a black mask to keep the sun out
    bars = []
    for k in range(6):
        bars += [(0.16 + k * 0.045, (0, 0, 0, 1)), (0.172 + k * 0.045, (0.6,) * 3 + (1,)), (0.184 + k * 0.045, (0.6,) * 3 + (1,)), (0.196 + k * 0.045, (0, 0, 0, 1))]
    m = n.new("ShaderNodeMath", operation="MULTIPLY")
    n.link(n.ramp(axes.outputs["Z"], bars[:24]), m.inputs[0])
    n.link(n.ramp(axes.outputs["Y"], [(0.035, (0, 0, 0, 1)), (0.06, (1, 1, 1, 1))]), m.inputs[1])
    c = n.mix(c, lin("#6b4322"), m.outputs[0])
    for at, r, col, soft in (((0, 0.3, 0.1), 0.085, "#f6e4c0", 0.4), ((0, 0.2, 0.1), 0.085, "#f6e4c0", 0.4), ((0, 0.535, 0.13), 0.05, "#f3ddb6", 0.5),
                             ((0.044, 0.58, 0.09), 0.034, "#2c1c14", 0.72), ((-0.044, 0.58, 0.09), 0.034, "#2c1c14", 0.72), ((0.088, 0.6, 0.0), 0.03, "#2c1c14", 0.6), ((-0.088, 0.6, 0.0), 0.03, "#2c1c14", 0.6),
                             ((0, 0.05, -0.34), 0.06, "#2c1c14", 0.5)):
        c = n.mix(c, lin(col), spot_mask(n, at, r, soft))
    hairs = n.noise(140, 3, (1, 1, 0.25), shift=False)
    c = n.mix(c, n.ramp(hairs, [(0.32, (0.76,) * 3 + (1,)), (0.68, (1, 1, 1, 1))]), 1.0, "MULTIPLY")
    n.bump(hairs, 0.5, 0.004)
    fur = n.done(c, 0.95)
    fuzz = lambda p: 0.0032 * (np.abs(np.sin(p[..., 0] * 110 + 1.4 * np.sin(p[..., 1] * 60)) * np.cos(p[..., 1] * 60 + p[..., 2] * 50)) ** 0.6 - 0.5)
    trunk = blend(0.045, ellipsoid((0, 0.18, 0.0), (0.082, 0.1, 0.078)), ellipsoid((0, 0.29, -0.003), (0.064, 0.1, 0.058)), ellipsoid((0, 0.4, 0.0), (0.058, 0.07, 0.05)), limb([(0, 0.42, 0.0), (0, 0.53, 0.006)], [0.044, 0.042]))
    front = both(lambda s: blend(0.01, limb([(s * 0.054, 0.41, 0.012), (s * 0.074, 0.33, 0.03), (s * 0.052, 0.265, 0.068)], [0.024, 0.018, 0.013]), ellipsoid((s * 0.049, 0.258, 0.075), (0.014, 0.019, 0.013))))
    back = both(lambda s: blend(0.016, limb([(s * 0.05, 0.16, 0.01), (s * 0.06, 0.09, 0.03), (s * 0.055, 0.03, -0.012)], [0.05, 0.036, 0.022]), ellipsoid((s * 0.056, 0.018, 0.035), (0.022, 0.018, 0.058))))
    tail = limb([(0, 0.13, -0.05), (0, 0.055, -0.13), (0, 0.03, -0.24), (0, 0.045, -0.35)], [0.028, 0.02, 0.016, 0.009])
    objs = [part("fur", ripple(blend(0.02, trunk, front, back, tail), fuzz), (-0.13, -0.01, -0.39), (0.13, 0.57, 0.13), 0.0056, fur, 6000)]
    skull = blend(0.022, ellipsoid((0, 0.575, 0.02), (0.075, 0.066, 0.074)), limb([(0, 0.56, 0.06), (0, 0.542, 0.125)], [0.043, 0.02]))
    ears = both(lambda s: ellipsoid((s * 0.077, 0.6, -0.008), (0.016, 0.022, 0.012)))
    objs.append(part("cathead", ripple(blend(0.01, carve(skull, both(lambda s: ellipsoid((s * 0.04, 0.587, 0.085), (0.024, 0.024, 0.016))), 0.008), ears), lambda p: 0.6 * fuzz(p)), (-0.12, 0.47, -0.09), (0.12, 0.67, 0.17), 0.0046, fur, 3600))
    objs += eyes((0, 0.567, 0.005), 0.039, 0.021, 0.068, 0.0235, "#7a4a1e", flatmat("#2c1c14"), 0.1)
    objs.append(part("nose", ellipsoid((0, 0.548, 0.147), (0.0125, 0.0105, 0.0095)), (-0.02, 0.53, 0.13), (0.02, 0.565, 0.165), 0.003, flatmat("#1c1210"), 160))
    objs += shout((0, 0.523, 0.112), (0.016, 0.017, 0.02))
    # A corporal's stripes, on a neckerchief
    scarf = blend(0.006, lambda p: np.sqrt((np.hypot(p[..., 0], p[..., 2] - 0.004) - 0.05) ** 2 + (0.6 * (p[..., 1] - 0.475 + 0.3 * p[..., 2])) ** 2) - 0.0115, lambda p: np.maximum(np.maximum(np.abs(p[..., 2] - 0.06 - 0.1 * (0.46 - p[..., 1])) - 0.007, np.abs(p[..., 0]) - 0.9 * (p[..., 1] - 0.395)), p[..., 1] - 0.465))
    objs.append(part("band", scarf, (-0.09, 0.38, -0.08), (0.09, 0.52, 0.11), 0.0044, fabric("#d8553a", "#b83f26", "twill"), 1200))
    for k in range(2):
        objs.append(part("band", both(lambda s, k=k: limb([(0, 0.414 + k * 0.016, 0.0735 - k * 0.0016), (s * 0.018, 0.428 + k * 0.016, 0.0715 - k * 0.0016)], [0.0032, 0.0032])), (-0.03, 0.4, 0.05), (0.03, 0.46, 0.09), 0.0022, flatmat("#f6e3b0"), 200))
    bones = {
        "hips": ((0, 0.12, 0.0), (0, 0.24, 0.0), None), "chest": ((0, 0.28, 0.0), (0, 0.46, 0.0), "hips"), "head": ((0, 0.5, 0.005), (0, 0.6, 0.02), "chest"),
        "tail": ((0, 0.12, -0.06), (0, 0.05, -0.15), "hips"), "tip": ((0, 0.04, -0.18), (0, 0.045, -0.35), "tail"),
        "front.L": ((0.054, 0.41, 0.012), (0.05, 0.26, 0.072), "chest"), "back.L": ((0.052, 0.14, 0.01), (0.056, 0.02, 0.02), "hips"),
    }
    return objs, bones


def elephant():
    """Mabel, a sixth of her real size (the game sees to the rest). Comes for
    the mud, stays for the peanuts."""
    n = kit.Nodes("hide")
    broad, fine = n.noise(9, 5, shift=False), n.noise(70, 4, (0.45, 0.45, 1.3), shift=False)
    c = n.ramp(broad, [(0.3, lin("#7d6b6c")), (0.55, lin("#998585")), (0.75, lin("#ab9691"))])
    c = n.mix(c, n.ramp(fine, [(0.34, (0.62, 0.57, 0.56, 1)), (0.6, (1, 1, 1, 1))]), 0.75, "MULTIPLY")
    axes = n.new("ShaderNodeSeparateXYZ")
    n.link(n.pos, axes.inputs[0])
    # Red earth up to the knees, pink freckles on the ears and the trunk
    c = n.mix(c, lin("#b06f45"), n.ramp(axes.outputs["Z"], [(0.02, (0.75,) * 3 + (1,)), (0.15, (0, 0, 0, 1))]))
    for at, r, k in (((0, 0.33, 0.42), 0.06, 0.4), ((0.17, 0.4, 0.19), 0.06, 0.4), ((-0.17, 0.4, 0.19), 0.06, 0.4), ((0, 0.12, 0.45), 0.08, 0.35)):
        m = n.new("ShaderNodeMath", operation="MULTIPLY")
        n.link(spot_mask(n, at, r, 0.1), m.inputs[0])
        m.inputs[1].default_value = k
        c = n.mix(c, lin("#d9a596"), m.outputs[0])
    n.bump(fine, 0.8, 0.006)
    hide = n.done(c, 0.85)
    folds_ = lambda p: 0.0022 * (np.abs(np.sin(p[..., 1] * 120 + 2.2 * np.sin(p[..., 2] * 26) + 1.7 * np.sin(p[..., 0] * 30))) ** 0.5 - 0.6)
    body = blend(0.06, ellipsoid((0, 0.355, -0.05), (0.128, 0.13, 0.2)), ellipsoid((0, 0.32, -0.03), (0.135, 0.12, 0.17)), ellipsoid((0, 0.375, 0.1), (0.1, 0.105, 0.1)), ellipsoid((0, 0.36, -0.18), (0.108, 0.115, 0.09)))
    front = both(lambda s: limb([(s * 0.075, 0.3, 0.1), (s * 0.08, 0.16, 0.11), (s * 0.08, 0.02, 0.105)], [0.062, 0.045, 0.05]))
    back = both(lambda s: limb([(s * 0.075, 0.28, -0.17), (s * 0.08, 0.15, -0.16), (s * 0.08, 0.02, -0.18)], [0.07, 0.046, 0.05]))
    whole = blend(0.035, body, front, back)
    objs = [part("fur", ripple(cut(whole, (0, 0.0, 0), (0, -1, 0)), folds_), (-0.17, -0.01, -0.3), (0.17, 0.52, 0.23), 0.0066, hide, 7000)]
    tail = limb([(0, 0.4, -0.262), (0, 0.32, -0.292), (0, 0.22, -0.288)], [0.013, 0.008, 0.006])
    objs.append(part("fur", tail, (-0.03, 0.18, -0.32), (0.03, 0.43, -0.23), 0.0046, hide, 500))
    objs.append(part("fur", ripple(ellipsoid((0, 0.195, -0.287), (0.013, 0.035, 0.013)), lambda p: 0.003 * np.sin(np.arctan2(p[..., 0], p[..., 2] + 0.287) * 7)), (-0.03, 0.15, -0.31), (0.03, 0.24, -0.26), 0.0036, flatmat("#3a2d2a"), 300))
    # Somebody has been at her toenails
    nails = both(lambda s: lambda p: np.minimum.reduce([ellipsoid((s * 0.08 + 0.044 * math.sin(a), 0.018, z + 0.048 * math.cos(a)), (0.0125, 0.013, 0.0125))(p) for z in (0.105, -0.18) for a in (-0.75, 0.0, 0.75)]))
    objs.append(part("fur", nails, (-0.15, -0.002, -0.15), (0.15, 0.04, 0.17), 0.0042, kit.gloss("#e2553f", 0.12, 0.02), 900))
    # Head: two domes, wise little eyes
    skull = blend(0.035, both(lambda s: ellipsoid((s * 0.03, 0.475, 0.2), (0.062, 0.07, 0.07))), ellipsoid((0, 0.42, 0.215), (0.08, 0.075, 0.08)), ellipsoid((0, 0.36, 0.225), (0.05, 0.05, 0.055)), limb([(0, 0.4, 0.1), (0, 0.42, 0.18)], [0.09, 0.085]),
                  limb([(0, 0.44, 0.255), (0, 0.4, 0.292)], [0.05, 0.043]), both(lambda s: limb([(s * 0.04, 0.4, 0.26), (s * 0.05, 0.362, 0.283)], [0.026, 0.021])))
    sockets = both(lambda s: ellipsoid((s * 0.076, 0.442, 0.266), (0.02, 0.02, 0.018)))
    objs.append(part("cathead", ripple(carve(skull, sockets, 0.008), lambda p: 0.7 * folds_(p)), (-0.12, 0.28, 0.04), (0.12, 0.57, 0.36), 0.0056, hide, 3600))
    objs += eyes((0, 0.44, 0.245), 0.069, 0.002, 0.017, 0.0175, "#8a5a24", hide, 0.3)
    objs += shout((0, 0.325, 0.262), (0.022, 0.026, 0.026))
    tusk = both(lambda s: limb([(s * 0.05, 0.37, 0.278), (s * 0.058, 0.344, 0.302), (s * 0.062, 0.326, 0.33), (s * 0.062, 0.319, 0.358), (s * 0.058, 0.323, 0.383), (s * 0.053, 0.334, 0.402)], [0.016, 0.0155, 0.014, 0.012, 0.009, 0.004]))
    objs.append(part("nose", tusk, (-0.1, 0.29, 0.25), (0.1, 0.4, 0.42), 0.0044, kit.gloss("#f3e6c6", 0.25, 0.05), 900))

    def ear(s):
        def f(p):
            q = p - np.array((s * 0.158, 0.415, 0.148))
            a, b = s * q[..., 0], q[..., 1]
            shape = np.sqrt((a / 0.092) ** 2 + ((b + 0.02 - 0.35 * a) / np.where(b > -0.02, 0.105, 0.15)) ** 2) - 1
            bend = q[..., 2] + 0.028 * np.cos(a * 34) + 0.35 * a - 0.02
            return np.maximum(shape * 0.09, np.abs(bend) - 0.0085)
        return f
    objs.append(part("ear", both(ear), (-0.29, 0.23, 0.05), (0.29, 0.55, 0.23), 0.0058, hide, 3000))
    # The trunk, ringed all the way down
    path = [(0, 0.405, 0.29), (0, 0.33, 0.335), (0, 0.24, 0.35), (0, 0.15, 0.345), (0, 0.075, 0.35), (0, 0.035, 0.385)]
    trunk = limb(path, [0.047, 0.04, 0.032, 0.026, 0.021, 0.019])
    trunk = carve(trunk, ellipsoid((0, 0.03, 0.403), (0.011, 0.011, 0.012)), 0.003)
    objs.append(part("trunk", ripple(trunk, lambda p: 0.0022 * (np.abs(np.sin(p[..., 1] * 150)) ** 0.5 - 0.6)), (-0.06, 0.0, 0.23), (0.06, 0.47, 0.42), 0.0046, hide, 3000))
    # A flower behind one ear, because it was there
    petals = lambda p: np.minimum.reduce([ellipsoid((0.105 + 0.02 * math.cos(a), 0.515 + 0.02 * math.sin(a), 0.206), (0.0145, 0.0145, 0.007))(p) for a in [math.tau * i / 5 for i in range(5)]])
    objs.append(part("band", petals, (0.06, 0.47, 0.18), (0.15, 0.56, 0.23), 0.0036, kit.gloss("#e8487a", 0.4), 700))
    objs.append(part("band", ellipsoid((0.105, 0.515, 0.213), (0.009, 0.009, 0.007)), (0.09, 0.5, 0.2), (0.12, 0.53, 0.23), 0.003, kit.gloss("#f3c13e", 0.4), 160))
    bones = {
        "hips": ((0, 0.34, -0.16), (0, 0.34, 0.02), None), "chest": ((0, 0.34, 0.04), (0, 0.37, 0.14), "hips"), "head": ((0, 0.41, 0.15), (0, 0.45, 0.22), "chest"),
        "tail": ((0, 0.4, -0.255), (0, 0.2, -0.29), "hips"),
        "front.L": ((0.075, 0.27, 0.1), (0.08, 0.15, 0.11), "chest"), "knee.L": ((0.08, 0.15, 0.11), (0.08, 0.02, 0.105), "front.L"),
        "back.L": ((0.075, 0.26, -0.17), (0.08, 0.14, -0.16), "hips"), "hock.L": ((0.08, 0.14, -0.16), (0.08, 0.02, -0.18), "back.L"),
        "ear.L": ((0.1, 0.42, 0.165), (0.2, 0.4, 0.12), "head"),
    }
    for i in range(5):
        bones["trunk%d" % i] = (path[i], path[i + 1], "trunk%d" % (i - 1) if i else "head")
    return objs, bones


def gull():
    """Chips: has eaten better sandwiches than you."""
    white, grey = "#e4decf", "#8d98a3"
    n = kit.Nodes("feathers")
    soft = n.ramp(n.noise(130, 4, shift=False), [(0.3, (0.8,) * 3 + (1,)), (0.7, (1, 1, 1, 1))])
    down = n.done(n.mix(lin(white), soft, 1.0, "MULTIPLY"), 0.95)
    n = kit.Nodes("wingfeathers")
    w = n.new("ShaderNodeTexWave", bands_direction="Z")
    w.inputs["Scale"].default_value = 9.0
    w.inputs["Distortion"].default_value = 1.5
    n.link(n.pos, w.inputs["Vector"])
    c = n.ramp(w.outputs["Fac"], [(0.2, lin("#6f7a86")), (0.6, lin(grey))])
    c = n.mix(c, lin("#23262b"), spot_mask(n, (0.1, 0.23, -0.3), 0.1, 0.8))
    c = n.mix(c, lin("#23262b"), spot_mask(n, (-0.1, 0.23, -0.3), 0.1, 0.8))
    slate = n.done(c, 0.9)
    yellow, orange = kit.gloss("#e0a32e", 0.35, 0.15), kit.gloss("#d9803a", 0.5, 0.2)
    ruff = lambda p: 0.002 * np.sin(p[..., 1] * 150 + p[..., 0] * 60) * np.sin(p[..., 2] * 130)
    body = blend(0.05, ellipsoid((0, 0.28, 0.02), (0.105, 0.1, 0.16)), limb([(0, 0.27, -0.08), (0, 0.25, -0.24)], [0.075, 0.026]), limb([(0, 0.32, 0.1), (0, 0.43, 0.15)], [0.075, 0.056]))
    objs = [part("fur", ripple(body, ruff), (-0.14, 0.13, -0.31), (0.14, 0.5, 0.25), 0.0068, down, 2600)]
    fan = lambda p: np.maximum(ellipsoid((0, 0.245, -0.29), (0.075, 0.03, 0.1))(p), np.abs(p[..., 1] - 0.245 - 0.1 * (p[..., 2] + 0.29)) - 0.009)
    objs.append(part("fur", fan, (-0.1, 0.2, -0.41), (0.1, 0.3, -0.17), 0.0055, down, 500))

    def plume(s, a, b, c, wide):  # one long feather, thin and flat
        f = limb([a, b, c], [wide, wide * 1.05, wide * 0.35])
        return lambda p: np.maximum(f(p), np.abs(p[..., 0] - np.interp(p[..., 2], (c[2], b[2], a[2]), (c[0], b[0], a[0]))) - 0.009)

    def wing(s):
        rows = [ellipsoid((s * 0.103, 0.325, 0.02), (0.027, 0.06, 0.095))]
        for i in range(4):  # short ones over the long ones
            rows.append(plume(s, (s * 0.112, 0.345 - i * 0.024, 0.05), (s * 0.119, 0.33 - i * 0.024, -0.05), (s * 0.108, 0.305 - i * 0.02, -0.155), 0.021))
        for i in range(5):
            rows.append(plume(s, (s * 0.106, 0.335 - i * 0.02, 0.0), (s * 0.111, 0.302 - i * 0.018, -0.15), (s * (0.07 + i * 0.004), 0.268 - i * 0.012, -0.38 + i * 0.03), 0.019))
        return lambda p: np.minimum.reduce([f(p) for f in rows])
    objs.append(part("wing", both(wing), (-0.16, 0.19, -0.41), (0.16, 0.41, 0.15), 0.0052, slate, 4400))
    skull = blend(0.025, ellipsoid((0, 0.49, 0.165), (0.07, 0.066, 0.078)), ellipsoid((0, 0.47, 0.205), (0.045, 0.04, 0.05)), limb([(0, 0.42, 0.145), (0, 0.46, 0.155)], [0.055, 0.056]))
    objs.append(part("cathead", ripple(skull, ruff), (-0.1, 0.36, 0.06), (0.1, 0.58, 0.28), 0.0052, down, 1800))
    objs += eyes((0, 0.482, 0.15), 0.042, 0.024, 0.052, 0.027, "#e8c23a", flatmat("#d9d2c2"), 0.3)
    beak = blend(0.006, limb([(0, 0.475, 0.235), (0, 0.472, 0.3), (0, 0.455, 0.335), (0, 0.438, 0.34)], [0.024, 0.02, 0.013, 0.004]), limb([(0, 0.455, 0.235), (0, 0.448, 0.3)], [0.018, 0.009]))
    objs.append(part("nose", beak, (-0.04, 0.42, 0.2), (0.04, 0.51, 0.36), 0.004, yellow, 700))
    objs.append(part("nose", ellipsoid((0, 0.441, 0.297), (0.0125, 0.006, 0.012)), (-0.03, 0.42, 0.27), (0.03, 0.46, 0.32), 0.003, flatmat("#b8402c"), 120))
    objs.append(part("mouth", limb([(0, 0.45, 0.235), (0, 0.415, 0.28), (0, 0.392, 0.3)], [0.021, 0.015, 0.005]), (-0.04, 0.37, 0.2), (0.04, 0.48, 0.32), 0.004, orange, 360))
    shank = both(lambda s: blend(0.006, limb([(s * 0.05, 0.2, 0.0), (s * 0.052, 0.1, 0.012), (s * 0.052, 0.015, 0.0)], [0.017, 0.0095, 0.009]),
                                 *[limb([(s * 0.052, 0.014, 0.0), (s * 0.052 + d, 0.009, 0.075 - abs(d) * 0.4)], [0.009, 0.006]) for d in (-0.036, 0.0, 0.036)]))
    web = both(lambda s: lambda p: np.maximum(ellipsoid((s * 0.052, 0.006, 0.035), (0.036, 0.03, 0.036))(p), np.abs(p[..., 1] - 0.007) - 0.004))
    objs.append(part("shank", lambda p: np.minimum(shank(p), web(p)), (-0.11, -0.002, -0.03), (0.11, 0.23, 0.1), 0.0042, orange, 1300))
    bones = {
        "hips": ((0, 0.24, -0.02), (0, 0.24, 0.05), None), "chest": ((0, 0.27, 0.05), (0, 0.4, 0.13), "hips"), "head": ((0, 0.43, 0.15), (0, 0.52, 0.17), "chest"),
        "tail": ((0, 0.25, -0.18), (0, 0.245, -0.36), "hips"),
        "wing.L": ((0.095, 0.35, 0.03), (0.08, 0.25, -0.33), "hips"), "leg.L": ((0.05, 0.19, 0.0), (0.052, 0.02, 0.0), "hips"),
    }
    return objs, bones


def cat(raccoon=False):
    """Biscuit: a well-fed ginger tabby who was here first. Or Bandit, a
    raccoon with the same views on ownership."""
    n = kit.Nodes("fur")
    w = n.new("ShaderNodeTexWave", bands_direction="Y")
    w.inputs["Scale"].default_value = 6.5
    w.inputs["Distortion"].default_value = 3.5
    w.inputs["Detail"].default_value = 3.0
    n.link(n.pos, w.inputs["Vector"])
    c = n.ramp(w.outputs["Fac"], [(0.3, lin("#9a4a17")), (0.55, lin("#d98a3c"))])
    c = n.mix(c, n.ramp(n.noise(140, 4, shift=False), [(0.3, (0.72,) * 3 + (1,)), (0.7, (1, 1, 1, 1))]), 1.0, "MULTIPLY")
    for at, r in (((0, 0.21, 0.2), 0.1), ((0, 0.325, 0.325), 0.062), ((0.052, 0.02, 0.15), 0.06), ((-0.052, 0.02, 0.15), 0.06), ((0.06, 0.02, -0.17), 0.06), ((-0.06, 0.02, -0.17), 0.06), ((0, 0.65, -0.3), 0.06)):
        c = n.mix(c, lin("#f0e3cc"), spot_mask(n, at, r, 0.7))
    if raccoon:
        speck = n.noise(150, 4, (1, 0.35, 1), shift=False)
        c = n.ramp(speck, [(0.32, lin("#4b4744")), (0.55, lin("#8a837b")), (0.72, lin("#b9b0a4"))])
        light, dark = "#ddd4c4", "#171312"
        # Rings up the tail
        axes = n.new("ShaderNodeSeparateXYZ")
        n.link(n.pos, axes.inputs[0])
        stops = []
        for k in range(5):
            stops += [(0.345 + k * 0.066, lin(dark)), (0.372 + k * 0.066, lin(dark)), (0.38 + k * 0.066, lin(light)), (0.403 + k * 0.066, lin(light))]
        behind = n.ramp(axes.outputs["Y"], [(0.262, (0, 0, 0, 1)), (0.285, (1, 1, 1, 1))])
        c = n.mix(c, n.ramp(axes.outputs["Z"], stops), behind)
        # Black mask, then a pale brow and muzzle
        for at, r, col, soft in (((0, 0.2, 0.2), 0.09, "#c9bfae", 0.3), ((0.07, 0.38, 0.285), 0.078, dark, 0.75), ((-0.07, 0.38, 0.285), 0.078, dark, 0.75), ((0, 0.4, 0.33), 0.03, dark, 0.5),
                                 ((0, 0.33, 0.35), 0.062, light, 0.75), ((0.06, 0.462, 0.29), 0.052, light, 0.6), ((-0.06, 0.462, 0.29), 0.052, light, 0.6), ((0.125, 0.4, 0.2), 0.05, light, 0.5), ((-0.125, 0.4, 0.2), 0.05, light, 0.5)):
            c = n.mix(c, lin(col), spot_mask(n, at, r, soft))
        for s in (1, -1):
            for z in (0.15, -0.18):
                c = n.mix(c, lin("#221d1b"), spot_mask(n, (s * 0.055, 0.02, z), 0.075, 0.4))
    hairs = n.noise(130, 3, (1, 0.5, 0.2), shift=False)
    c = n.mix(c, n.ramp(hairs, [(0.32, (0.74,) * 3 + (1,)), (0.68, (1, 1, 1, 1))]), 1.0, "MULTIPLY")
    n.bump(hairs, 0.6, 0.005)
    fur = n.done(c, 0.95)

    def fuzz(p):  # coat in soft clumps, lying backwards
        a = p[..., 0] * 95 + 1.4 * np.sin(p[..., 1] * 60)
        return 0.0052 * (np.abs(np.sin(a) * np.cos(p[..., 2] * 52 + p[..., 1] * 66 + 1.2 * np.sin(p[..., 0] * 50))) ** 0.6 - 0.5) * np.clip((p[..., 1] - 0.05) / 0.1, 0, 1)
    trunk = blend(0.05, limb([(0, 0.25, -0.17), (0, 0.245, 0.0), (0, 0.258, 0.14)], [0.1, 0.104, 0.086]), ellipsoid((0, 0.2, -0.03), (0.1, 0.085, 0.15)), limb([(0, 0.27, 0.15), (0, 0.35, 0.215)], [0.074, 0.066]))
    fore = both(lambda s: blend(0.015, limb([(s * 0.05, 0.21, 0.13), (s * 0.052, 0.1, 0.135), (s * 0.052, 0.03, 0.14)], [0.046, 0.031, 0.027]), ellipsoid((s * 0.052, 0.025, 0.158), (0.031, 0.025, 0.041))))
    hind = both(lambda s: blend(0.015, limb([(s * 0.057, 0.215, -0.16), (s * 0.066, 0.11, -0.185), (s * 0.06, 0.03, -0.19)], [0.066, 0.036, 0.027]), ellipsoid((s * 0.06, 0.025, -0.168), (0.031, 0.025, 0.043))))
    tail = limb([(0, 0.285, -0.25), (0, 0.4, -0.335), (0, 0.55, -0.35), (0, 0.65, -0.295)], [0.036, 0.052, 0.054, 0.026] if raccoon else [0.031, 0.029, 0.028, 0.021])
    objs = [part("fur", ripple(blend(0.028, trunk, fore, hind, tail), fuzz), (-0.17, -0.01, -0.43), (0.17, 0.71, 0.31), 0.0062, fur, 6500)]
    skull = blend(0.03, ellipsoid((0, 0.378, 0.235), (0.103, 0.088, 0.086)), both(lambda s: ellipsoid((s * 0.036, 0.338, 0.3), (0.042, 0.032, 0.034))), ellipsoid((0, 0.315, 0.29), (0.03, 0.022, 0.028)))
    ears = both(lambda s: carve(limb([(s * 0.058, 0.43, 0.228), (s * 0.084, 0.49 if raccoon else 0.515, 0.22)], [0.042, 0.026 if raccoon else 0.007]), ellipsoid((s * 0.071, 0.462, 0.265), (0.02, 0.036, 0.022)), 0.006))
    sockets = both(lambda s: ellipsoid((s * 0.045, 0.396, 0.312), (0.032, 0.03, 0.018)))
    cheeks = both(lambda s: blend(0.006, *[limb([(s * 0.082, 0.365 - i * 0.022, 0.24), (s * 0.118, 0.352 - i * 0.03, 0.225), (s * 0.142, 0.334 - i * 0.036, 0.205)], [0.022, 0.014, 0.003]) for i in range(3)]))
    ears = blend(0.02, ears, cheeks)
    objs.append(part("cathead", ripple(blend(0.012, carve(skull, sockets, 0.01), ears), lambda p: 0.6 * fuzz(p)), (-0.16, 0.24, 0.12), (0.16, 0.55, 0.36), 0.005, fur, 4200))
    objs += eyes((0, 0.374, 0.2), 0.044, 0.024, 0.085, 0.034, "#6b4a22" if raccoon else "#a9b83a", flatmat("#2a2422" if raccoon else "#c47a34"), 0.25)
    objs.append(part("nose", blend(0.004, ellipsoid((0, 0.352, 0.334), (0.012, 0.008, 0.008)), limb([(0, 0.345, 0.335), (0, 0.334, 0.334)], [0.004, 0.003])), (-0.02, 0.325, 0.315), (0.02, 0.37, 0.35), 0.003, flatmat("#1a1514" if raccoon else "#b4505a"), 160))
    objs += shout((0, 0.318, 0.312), (0.02, 0.02, 0.022))
    whisk = None
    for s in (1, -1):
        for d in (-0.018, 0.0, 0.018):
            b = limb([(s * 0.045, 0.335 + d * 0.5, 0.322), (s * 0.095, 0.338 + d * 1.4, 0.33), (s * 0.14, 0.33 + d * 2.4, 0.315)], [0.0026, 0.0022, 0.0016])
            whisk = b if whisk is None else (lambda p, x=whisk, y=b: np.minimum(x(p), y(p)))
    objs.append(part("whiskers", whisk, (-0.15, 0.28, 0.3), (0.15, 0.39, 0.34), 0.0024, flatmat("#f7f0e2"), 700))

    def band(p):
        q = p - np.array((0, 0.3, 0.178))
        ax = np.array((0, 0.75, 0.66))
        h = q @ ax
        rad = np.linalg.norm(q - h[..., None] * ax, axis=-1)
        return np.sqrt((rad - 0.077) ** 2 + (h * 0.5) ** 2) - 0.0085
    if not raccoon:
        objs.append(part("band", band, (-0.1, 0.2, 0.08), (0.1, 0.4, 0.29), 0.0046, fabric("#33808d", "#286874", "rib"), 900))
        objs.append(part("band", ellipsoid((0, 0.238, 0.248), (0.016, 0.016, 0.016)), (-0.03, 0.21, 0.22), (0.03, 0.27, 0.28), 0.004, kit.gloss("#d9a441", 0.25, 0.8), 160))
    bones = {
        "hips": ((0, 0.25, -0.16), (0, 0.25, -0.02), None), "chest": ((0, 0.25, 0.0), (0, 0.26, 0.15), "hips"), "head": ((0, 0.31, 0.18), (0, 0.4, 0.25), "chest"),
        "tail": ((0, 0.285, -0.25), (0, 0.4, -0.335), "hips"), "tip": ((0, 0.42, -0.34), (0, 0.65, -0.3), "tail"),
        "front.L": ((0.05, 0.19, 0.13), (0.052, 0.03, 0.145), "chest"), "back.L": ((0.057, 0.19, -0.165), (0.06, 0.03, -0.185), "hips"),
    }
    return objs, bones


# --- Rig and paint-down ----------------------------------------------------

RIGID = {"eyelid": "head", "lips": "head", "specs": "head", "nose": "head", "cathead": "head", "whiskers": "head", "band": "head", "brow": "brow", "tache": "tache", "mouth": "head", "shut": "head", "eye": "head", "lid": "head", "hair": "head", "head": "head", "hat": "head"}
ALLOWED = {"wing": ("wing",), "shank": ("leg",), "bag": ("fore",), "fur": ("hips", "chest", "tail", "tip", "front", "back", "knee", "hock"), "ear": ("ear",), "trunk": ("trunk0", "trunk1", "trunk2", "trunk3", "trunk4"), "sleeve": ("arm", "fore", "chest"), "hand": ("fore",), "feet": ("foot",), "legs": ("leg", "shin", "hips"),
           "vest": ("hips", "chest"), "hoodie": ("hips", "chest"), "hood": ("chest",), "collar": ("chest",), "belt": ("hips",), "robe": ("hips", "chest", "leg")}


def caricature(name, objs, bones):
    """Shortens the legs and enlarges hands and feet, after painting, so the
    sculpting above can stay in lifelike measures."""
    leg, big_hand, big_foot = SHAPES.get(name, (0.75, 1.3, 1.3))
    ankle, hip = 0.13, bones["hips"][0][1]
    drop = (hip - ankle) * (1 - leg)

    def fold(y):
        return np.where(y > hip, y - drop, np.where(y > ankle, ankle + (y - ankle) * leg, y))
    held = None
    for ob in objs:
        kind = ob.name.split(".")[0]
        co = np.empty(len(ob.data.vertices) * 3, np.float32)
        ob.data.vertices.foreach_get("co", co)
        v = co.reshape(-1, 3)  # Blender's axes: z is up
        if kind == "feet":
            pivot = np.stack([np.sign(v[:, 0]) * bones["foot.L"][0][0], 0 * v[:, 0], 0 * v[:, 0]], 1)
            v[:] = pivot + (v - pivot) * big_foot
        elif kind in ("hand", "bag"):
            wrist = v[v[:, 2] > v[:, 2].max() - 0.02].mean(0)
            if kind == "hand":
                v[:] = wrist + (v - wrist) * big_hand
                side = 1 if wrist[0] > 0 else -1
                (x, y, z), k = HANDS[side]
                joint = lambda down: wrist + (np.array((x, -z, y - down * k)) - wrist) * big_hand - np.array((0, 0, drop))
                HANDS[side] = (joint(0.072), joint(0.112), joint(0.0) - np.array((0, 0.0535 * k * big_hand, 0)))
            else:
                held = wrist if held is None else held  # all of the bag as one
                v[:] = held + (v - held) * 1.3 - np.array((0, 0, 0.05))
            v[:, 2] -= drop
        elif kind in ("legs", "robe", "belt", "vest", "hoodie"):
            v[:, 2] = fold(v[:, 2])
        else:
            v[:, 2] -= drop
        ob.data.vertices.foreach_set("co", co)
        ob.data.update()
    out = {}
    for bone, (a, b, parent) in bones.items():
        move = (lambda p: (p[0], float(fold(np.array(p[1]))), p[2])) if bone in ("leg.L", "shin.L", "foot.L") else (lambda p: (p[0], p[1] - drop, p[2]))
        out[bone] = (move(a), move(b), parent)
    if HANDS:
        flip = lambda v: (float(v[0]), float(v[2]), float(-v[1]))
        a, b, _ = HANDS[1]
        out["grip.L"], out["tips.L"] = (flip(a), flip(b), "fore.L"), (flip(b), flip(b - np.array((0, 0, 0.05))), "grip.L")
    for s in EYES:
        EYES[s] = (EYES[s][0], EYES[s][1] - drop, EYES[s][2])
    if BOB:
        x, y, z = BOB[0]
        BOB[:] = [(x, y - drop, z), lambda p, inside=BOB[1]: inside(p + np.array((0, drop, 0)))]
        out["bob"] = (BOB[0], (x, y - drop + 0.05, z), "head")
    if GOB:
        GOB[0] = (GOB[0][0], GOB[0][1] - drop, GOB[0][2])
    return out


def face_bones(bones):
    """A brow, a ball and a lid on each side, and a mouth and jaw that drop."""
    if not EYES:
        return bones
    bones = dict(bones)
    y, z = bones.pop("brow")[0][1:]
    bones["brow.L"] = ((0.05, y, z), (0.05, y + 0.04, z), "head")
    for name in ("eye.L", "lid.L"):
        bones[name] = (EYES[1], (EYES[1][0], EYES[1][1] + 0.04, EYES[1][2]), "head")
    for name in ("gape", "jaw"):  # not "mouth": the mesh has that name
        bones[name] = (GOB[0], (GOB[0][0], GOB[0][1] - 0.05, GOB[0][2]), "head")
    return bones


def rig(objs, bones):
    bones = face_bones(bones)
    full = {}
    for name, (a, b, parent) in bones.items():
        full[name] = (a, b, parent)
        if name.endswith(".L"):
            m = lambda p: (-p[0], p[1], p[2])
            full[name[:-2] + ".R"] = (m(a), m(b), parent[:-2] + ".R" if parent.endswith(".L") else parent)
    arm = bpy.data.objects.new("rig", bpy.data.armatures.new("rig"))
    bpy.context.scene.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    to = lambda p: Vector((p[0], -p[2], p[1]))
    for name, (a, b, parent) in full.items():
        e = arm.data.edit_bones.new(name)
        # Every bone stands upright, so the game can turn them all the same way.
        e.head, e.tail = to(a), to(a) + Vector((0, 0, 0.1))
        e.roll = 0
        if parent:
            e.parent = arm.data.edit_bones[parent]
    bpy.ops.object.mode_set(mode="OBJECT")
    names = list(full)
    A = np.array([to(full[n][0]) for n in names])
    B = np.array([to(full[n][1]) for n in names])
    for ob in objs:
        kind = ob.name.split(".")[0]
        v = np.array([x.co for x in ob.data.vertices])
        groups = [ob.vertex_groups.new(name=n) for n in names]
        if kind == "head":
            t = np.clip((v[:, 2] - A[names.index("head")][2] + 0.03) / 0.07, 0, 1)
            jaw = 0 * t
            if GOB:
                # Everything in front of the ears and below the top lip
                lip, chin = GOB[0][1], GOB[0][1] - GOB[1]
                jaw = t * np.clip((lip - v[:, 2]) / 0.035, 0, 1) * np.clip((-v[:, 1] - 0.01) / 0.07, 0, 1) * np.clip((v[:, 2] - chin + 0.13) / 0.12, 0, 1)
            for i, k in enumerate(t):
                groups[names.index("head")].add([i], float(k - jaw[i]), "REPLACE")
                if jaw[i] > 0:
                    groups[names.index("jaw")].add([i], float(jaw[i]), "REPLACE")
                groups[names.index("chest")].add([i], float(1 - k), "REPLACE")
            continue
        if kind in RIGID:
            bone = RIGID[kind]
            if EYES and kind in ("eye", "eyelid", "brow"):
                left = v[:, 0] > 0  # the brows are one mesh
                for side, which in ((".L", left), (".R", ~left)):
                    groups[names.index({"eye": "eye", "eyelid": "lid", "brow": "brow"}[kind] + side)].add(np.nonzero(which)[0].tolist(), 1.0, "REPLACE")
                continue
            if GOB and kind == "mouth":
                bone = "gape"
            if BOB and kind in ("hair", "hat"):
                loose = np.clip(BOB[1](np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1)), 0, 1)
                for i in np.nonzero(loose > 0)[0]:
                    groups[names.index("bob")].add([int(i)], float(loose[i]), "REPLACE")
                    groups[names.index(bone)].add([int(i)], float(1 - loose[i]), "REPLACE")
                groups[names.index(bone)].add(np.nonzero(loose <= 0)[0].tolist(), 1.0, "REPLACE")
                continue
            groups[names.index(bone)].add(list(range(len(v))), 1.0, "REPLACE")
            continue
        if kind == "hand" and HANDS:
            side = 1 if v[:, 0].mean() > 0 else -1
            knuckle, middle, front = HANDS[side]
            k = (knuckle[2] - middle[2]) / 0.04
            finger = np.clip((front[1] - v[:, 1]) / (-0.002 * k), 0, 1)  # not the thumb
            a = finger * np.clip((knuckle[2] - v[:, 2]) / (0.016 * k) + 0.5, 0, 1)
            b = a * np.clip((middle[2] - v[:, 2]) / (0.016 * k) + 0.5, 0, 1)
            for joint, w in (("fore", 1 - a), ("grip", a - b), ("tips", b)):
                for i in np.nonzero(w > 0.001)[0]:
                    groups[names.index(joint + (".L" if side > 0 else ".R"))].add([int(i)], float(w[i]), "REPLACE")
            continue
        d = np.empty((len(v), len(names)))
        for j in range(len(names)):
            ab = B[j] - A[j]
            h = np.clip(((v - A[j]) @ ab) / (ab @ ab), 0, 1)
            d[:, j] = np.linalg.norm(v - A[j] - h[:, None] * ab, axis=1)
            base, _, side = names[j].partition(".")
            if base not in ALLOWED[kind]:
                d[:, j] = 9
            if side:
                d[(v[:, 0] < -0.0) if side == "L" else (v[:, 0] > 0.0), j] += 0.12 if kind in ("legs", "robe") else 9
        if kind == "robe":  # the skirt only half follows the legs
            for j, nm in enumerate(names):
                if nm.startswith("leg"):
                    d[:, j] += 0.05 + np.clip(v[:, 2] - 0.7, 0, 1)
        w = np.exp(-(d - d.min(1, keepdims=True)) / 0.022)
        w[w < 0.04] = 0
        w /= w.sum(1, keepdims=True)
        # Soft bits take over part of the weight, wherever they are
        for soft, share in (("belly", lambda q: 0.85 * np.exp(-(np.linalg.norm((v - q) * (1, 0.8, 1), axis=1) / 0.17) ** 2) * (v[:, 1] < 0)),
                            ("hem", lambda q: 0.75 * np.clip((q[2] - v[:, 2]) / 0.24, 0, 1) if kind == "robe" else 0 * v[:, 0])):
            if soft in names and kind in ("vest", "robe", "hoodie", "belt"):
                j = names.index(soft)
                part_ = share(A[j])
                w *= (1 - part_)[:, None]
                w[:, j] += part_
        for j in range(len(names)):
            for i in np.nonzero(w[:, j])[0]:
                groups[j].add([int(i)], float(w[i, j]), "REPLACE")
    return arm


def charts(ob, limit=0.3):
    """Cuts a mesh into a few roundish pieces and marks the seams between."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.faces.ensure_lookup_table()
    n = np.array([f.normal for f in bm.faces])
    area = np.array([f.calc_area() for f in bm.faces]) + 1e-9
    near = [[(o.index, e.calc_length()) for e in f.edges for o in e.link_faces if o is not f] for f in bm.faces]
    chart = np.full(len(n), -1)
    count = 0
    for seed in np.argsort(-area):
        if chart[seed] >= 0:
            continue
        mean = n[seed] * area[seed]
        heap = [(0.0, int(seed))]
        while heap:
            _, k = heapq.heappop(heap)
            axis = mean / np.linalg.norm(mean)
            if chart[k] >= 0 or n[k] @ axis < limit:
                continue
            chart[k] = count
            mean = mean + n[k] * area[k]
            for o, _ in near[k]:
                if chart[o] < 0:
                    heapq.heappush(heap, (1 - n[o] @ axis, o))
        count += 1
    # Crumbs join whichever neighbour they touch most
    for _ in range(6):
        size = np.bincount(chart, weights=area, minlength=count)
        small = [c for c in range(count) if 0 < size[c] < 0.012 * area.sum()]
        if not small:
            break
        touch = {}
        for k in np.nonzero(np.isin(chart, small))[0]:
            for o, long in near[k]:
                if chart[o] != chart[k]:
                    row = touch.setdefault(chart[k], {})
                    row[chart[o]] = row.get(chart[o], 0) + long
        for c in sorted(touch, key=lambda c: size[c]):
            chart[chart == c] = max(touch[c], key=touch[c].get)
    for e in bm.edges:
        e.seam = bool(len(e.link_faces) != 2 or chart[e.link_faces[0].index] != chart[e.link_faces[1].index])
        e.smooth = True
    bm.to_mesh(ob.data)
    bm.free()


def unwrap(objs):
    fine = {"head": 1.5, "hand": 1.3, "hair": 1.15, "tache": 1.3, "hat": 1.15, "specs": 1.0, "legs": 0.85, "robe": 0.95, "vest": 0.8, "mouth": 0.6, "shut": 0.3}
    bpy.ops.object.select_all(action="DESELECT")
    for ob in objs:
        charts(ob)
        ob.data.uv_layers.active = ob.data.uv_layers.new(name="bake")
        ob.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.unwrap(method="ANGLE_BASED", fill_holes=True, margin=0.0)
    bpy.ops.uv.average_islands_scale()
    bpy.ops.object.mode_set(mode="OBJECT")
    for ob in objs:
        data = ob.data.uv_layers["bake"].data
        co = np.empty(len(data) * 2, np.float32)
        data.foreach_get("uv", co)
        data.foreach_set("uv", co * fine.get(ob.name.split(".")[0], 1.0))
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.pack_islands(rotate=True, margin_method="ADD", margin=0.004, shape_method="CONVEX")
    bpy.ops.object.mode_set(mode="OBJECT")


def swell_head(objs, bones, k):
    """The game enlarges the head, so it has to be large while it is shaded."""
    base = Vector((0, -bones["head"][0][2], bones["head"][0][1]))
    for ob in objs:
        if ob.name.split(".")[0] in RIGID:
            for v in ob.data.vertices:
                v.co = base + (v.co - base) * k
            ob.data.update()


def finish(name, objs, bones, size=1024):
    import bake
    import preview
    from scipy.ndimage import distance_transform_edt, gaussian_filter, grey_closing
    preview.tag_random()
    preview.setup(32)
    # Even studio light: soft shading and creases only. The game adds the rest.
    world = bpy.context.scene.world.node_tree.nodes["Background"]
    world.inputs[0].default_value = (1, 1, 1, 1)
    world.inputs[1].default_value = 1.0
    preview.camera(0, 1.0, 6)
    for ob in objs:
        if ob.name.split(".")[0] in ("shut", "mouth", "eyelid"):
            ob.visible_diffuse = False  # not always there, so they cast no shade
    unwrap(objs)
    color = bake.bake(objs, size, "DIFFUSE", {"COLOR"}, 8)
    relief = bake.bake(objs, size, "NORMAL", None, 4)
    rough = bake.bake(objs, size, "ROUGHNESS", None, 1)
    # The paint follows the sculpting; the shade has to fit the final figure.
    person = name not in ("cat", "gull", "raccoon", "meerkat", "elephant")
    if person:
        bones = caricature(name, objs, bones)
        swell_head(objs, bones, 1.45)
    light = bake.denoise(bake.bake(objs, size, "DIFFUSE", {"DIRECT", "INDIRECT"}, 32), size)
    if person:
        swell_head(objs, bones, 1 / 1.45)
    # Smooth over hairline shadows, which look like scars once on a face. What
    # is buried under other parts may still show when he moves, so it takes the
    # shade from around it.
    ao = np.clip(light.mean(-1), 0, 1)
    ao = grey_closing(ao, footprint=np.hypot(*np.mgrid[-5:6, -5:6]) < 5.5)
    near = distance_transform_edt(ao < 0.16, return_distances=False, return_indices=True)
    buried = gaussian_filter((ao < 0.16).astype(float), 2.5)
    ao = np.maximum(ao, 0.9 * ao[near[0], near[1]])
    ao = gaussian_filter(ao, 1.6) * (1 - buried) + gaussian_filter(ao, 9) * buried
    ao = ao[..., None]
    # Light bounces between coloured walls: creases go rich, not grey.
    ao = np.clip(ao ** (1.0 / (1.0 + 1.1 * np.clip(color, 0, 1))), 0, 1)
    x = color * (0.2 + 0.8 * ao)
    srgb = np.where(x <= 0.0031308, x * 12.92, 1.055 * np.maximum(x, 1e-6) ** (1 / 2.4) - 0.055)
    os.makedirs(OUT, exist_ok=True)

    def save(a, end, quality):
        kit.Image.fromarray((np.clip(a, 0, 1)[::-1] * 255 + 0.5).astype(np.uint8)).save(os.path.join(OUT, name + end), quality=quality, method=6)
    save(srgb, ".webp", 90)
    # Which way the threads lean in red and green, how dull they are in blue
    save(np.concatenate([relief[..., :2], rough[..., :1]], -1), "_relief.webp", 90)
    # Skin gets its own surface so pranks can tint it without staining clothes.
    arm = rig(objs, bones)
    groups = {"skin": [], "lids": [], "lips": [], "shut": [], "mouth": [], "hair": [], "cloth": [], "eyes": []}
    for ob in objs:
        kind = ob.name.split(".")[0]
        groups[{"head": "skin", "hand": "skin", "lid": "lids", "eyelid": "lids", "lips": "lips", "shut": "shut", "mouth": "mouth", "eye": "eyes", "hair": "hair", "brow": "hair", "tache": "hair"}.get(kind, "cloth")].append(ob)
    done = []
    for key, obs in groups.items():
        if not obs:
            continue
        bpy.ops.object.select_all(action="DESELECT")
        for ob in obs:
            ob.data.materials.clear()
            ob.select_set(True)
        bpy.context.view_layer.objects.active = obs[0]
        bpy.ops.object.join()
        ob = obs[0]
        ob.name = key
        for layer in [u for u in ob.data.uv_layers if u.name != "bake"]:
            ob.data.uv_layers.remove(layer)
        ob.parent = arm
        ob.modifiers.new("rig", "ARMATURE").object = arm
        done.append(ob)
    bpy.ops.object.select_all(action="DESELECT")
    for ob in done + [arm]:
        ob.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, name + ".glb"), use_selection=True, export_materials="NONE", export_attributes=False, export_animations=False)
    print(name, sum(len(o.data.polygons) for o in done), "triangles")


if __name__ == "__main__":
    who = sys.argv[1]
    kit.reset()
    objs, bones = {"baz": baz, "player": player, "landlady": landlady, "driver": driver, "cat": cat, "beachbaz": lambda: baz(True), "lifeguard": lambda: driver(True), "gull": gull,
                   "campbaz": lambda: baz(camp=True), "ranger": lambda: landlady(True), "raccoon": lambda: cat(True),
                   "gymbaz": lambda: baz(gym=True), "pearl": lambda: landlady(pearl=True), "coach": lambda: driver(coach=True), "tiny": tiny,
                   "railbaz": lambda: baz(rail=True), "chef": chef, "duchess": duchess, "conductor": conductor,
                   "safaribaz": lambda: baz(safari=True), "manager": manager, "birder": birder, "meerkat": meerkat, "elephant": elephant}[who]()
    if len(sys.argv) > 2:
        import preview
        preview.tag_random()
        preview.setup(40)
        kit.origin[:] = (0, 0, 0)
        kit.area((1.8, 2.6, 2.6), (0, 1.1, 0), 130, (1.2, 1.2), "#ffe2bd")
        kit.area((-2.4, 1.6, 1.8), (0, 1.0, 0), 45, (1.5, 1.5), "#c9d6ff")
        for ob in objs:
            if ob.name.split(".")[0] in ("shut", "mouth"):
                ob.hide_render = True
        # Three-quarter view next to a close-up of the face
        r = bpy.context.scene.render
        r.resolution_x, r.resolution_y = 560, 760
        shots = []
        for i, (dist, y, fov, ang) in enumerate({"cat": ((2.0, 0.32, 28, 1.0), (1.2, 0.36, 22, 0.45)), "raccoon": ((2.0, 0.32, 28, 1.0), (1.2, 0.36, 22, 0.45)), "gull": ((1.6, 0.27, 26, 1.0), (1.0, 0.42, 22, 0.5)), "meerkat": ((1.7, 0.33, 28, 0.9), (0.9, 0.55, 22, 0.45)), "elephant": ((1.9, 0.28, 28, 0.9), (1.5, 0.35, 28, 0.2))}.get(who, ((4.2, 0.95, 28, 0.55), (1.9, {"baz": 1.52, "beachbaz": 1.6, "campbaz": 1.55, "gymbaz": 1.55, "tiny": 1.72, "pearl": 1.3, "coach": 1.5, "ranger": 1.35, "lifeguard": 1.5, "landlady": 1.28, "driver": 1.5, "railbaz": 1.58, "chef": 1.62, "duchess": 1.36, "conductor": 1.76, "safaribaz": 1.58, "manager": 1.74, "birder": 1.6}.get(who, 1.4), 18, 0.45)))):
            preview.camera(0)
            cam = bpy.context.scene.camera
            cam.location = (math.sin(ang) * dist, -math.cos(ang) * dist, y)
            cam.rotation_euler = (math.pi / 2, 0, ang)
            cam.data.angle = math.radians(fov)
            r.filepath = os.path.abspath(sys.argv[2]) + ".%d.png" % i
            bpy.ops.render.render(write_still=True)
            shots.append(kit.Image.open(r.filepath).convert("RGB"))
        im = kit.Image.new("RGB", (1120, 760))
        for i, s in enumerate(shots):
            im.paste(s, (560 * i, 0))
            os.remove(os.path.abspath(sys.argv[2]) + ".%d.png" % i)
        im.save(sys.argv[2])
    else:
        finish(who, objs, bones)
