"""Sculpts Baz and the player from blended solids, paints them, rigs them and
writes one light model each.

    python art/people.py [baz|player] [preview.png]

A figure is a list of rounded shapes. Shapes in the same part melt into each
other; each part keeps its own colour. The result is meshed, slimmed down and
bound to a simple skeleton that the game poses in code.
"""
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
    me.shade_smooth()
    ob.select_set(False)
    return ob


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
    n = kit.Nodes("hair")
    return n.done(n.ramp(n.noise(45, 5, (1, 1, 0.25), shift=False), [(0.32, lin(dark)), (0.68, lin(light))]), 0.5)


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
        parts.append(part("eye", ellipsoid(c, (r, r, r)), lo, hi, r / 7, white, 260))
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


def hand(s, wrist, mat, size=1.0, sleeve=None):
    """A mitten-free cartoon hand: palm, four fingers, thumb. Arm hangs down."""
    x, y, z = wrist
    k = size
    fingers = []
    for i, (dz, ln) in enumerate(((0.034, 0.066), (0.012, 0.078), (-0.011, 0.074), (-0.033, 0.058))):
        a = (x - s * 0.004, y - 0.075 * k, z + dz * k)
        b = (x - s * 0.012 * k, y - (0.075 + ln * 0.55) * k, z + dz * 1.15 * k)
        c = (x - s * 0.034 * k, y - (0.075 + ln) * k, z + dz * 1.15 * k)
        fingers.append(limb([a, b, c], [0.0135 * k, 0.0128 * k, 0.0105 * k]))
    thumb = limb([(x, y - 0.03 * k, z + 0.028 * k), (x - s * 0.018 * k, y - 0.065 * k, z + 0.062 * k), (x - s * 0.03 * k, y - 0.095 * k, z + 0.066 * k)], [0.018 * k, 0.0155 * k, 0.012 * k])
    palm = ellipsoid((x, y - 0.05 * k, z), (0.024 * k, 0.052 * k, 0.045 * k))
    return blend(0.012 * k, palm, limb([(x, y + 0.06, z), (x, y - 0.01, z)], [0.032 * k, 0.026 * k]), thumb, *fingers)


def baz():
    """35 going on 14: pear-shaped, sleepy, magnificent moustache, your robe."""
    H = (0, 1.53, 0.05)  # middle of the head
    face = "#dc9f7a"
    sk = skin(face, "#b8432f", [((0, 1.505, 0.22), 0.085, 0.75), ((0.095, 1.48, 0.12), 0.085, 0.4), ((-0.095, 1.48, 0.12), 0.085, 0.4),
                                ((0.15, 1.52, 0.03), 0.06, 0.5), ((-0.15, 1.52, 0.03), 0.06, 0.5)], ((0, 1.41, 0.09), 0.13, "#5d4636", 0.45))
    lidm = skin("#c78668", "#a04a3a", [])
    skull = blend(0.045,
                  ellipsoid((0, 1.585, 0.035), (0.128, 0.13, 0.142)),
                  ellipsoid((0, 1.47, 0.06), (0.135, 0.105, 0.125)),  # heavy jowls
                  ellipsoid((0, 1.405, 0.095), (0.07, 0.045, 0.06)),  # chin
                  limb([(0, 1.44, 0.0), (0, 1.26, -0.02)], [0.075, 0.085]))
    brow = limb([(-0.085, 1.592, 0.135), (0, 1.585, 0.168), (0.085, 1.592, 0.135)], [0.02, 0.022, 0.02])
    cheeks = both(lambda s: ellipsoid((s * 0.082, 1.488, 0.125), (0.05, 0.042, 0.045)))
    nose = blend(0.02, limb([(0, 1.572, 0.165), (0, 1.52, 0.215)], [0.018, 0.028]), ellipsoid((0, 1.505, 0.228), (0.04, 0.036, 0.038)),
                 both(lambda s: ellipsoid((s * 0.03, 1.497, 0.2), (0.021, 0.019, 0.024))))
    ears = both(lambda s: carve(ellipsoid((s * 0.142, 1.525, 0.02), (0.022, 0.044, 0.032)), ellipsoid((s * 0.163, 1.527, 0.03), (0.014, 0.027, 0.017)), 0.008))
    sockets = both(lambda s: ellipsoid((s * 0.053, 1.555, 0.168), (0.036, 0.028, 0.03)))
    head = blend(0.02, carve(blend(0.028, skull, brow, cheeks), sockets, 0.02), nose, ears)
    lip = limb([(-0.045, 1.437, 0.155), (0, 1.43, 0.172), (0.045, 1.437, 0.155)], [0.009, 0.015, 0.009])
    head = blend(0.012, head, lip)

    objs = [part("head", head, (-0.2, 1.2, -0.13), (0.2, 1.74, 0.29), 0.006, sk, 3400)]
    objs += eyes(H, 0.052, 0.026, 0.098, 0.031, "#5e7a4a", lidm, 0.5)

    # Hair: swept back into a bun, with grooves for strands
    hm = hair_mat("#3a1c0e", "#8a4c24")
    strands = lambda p: 0.0035 * np.sin(p[..., 0] * 135 + 4 * np.sin(p[..., 1] * 18)) + 0.0025 * np.sin(p[..., 0] * 70 + p[..., 2] * 50)
    cap = carve(ellipsoid((0, 1.6, 0.012), (0.146, 0.142, 0.158)), limb([(0, 1.53, 0.2), (0, 1.56, 0.145), (0, 1.38, 0.08)], [0.1, 0.108, 0.15]), 0.02)
    burns = both(lambda s: limb([(s * 0.128, 1.57, 0.05), (s * 0.133, 1.48, 0.062)], [0.022, 0.013]))
    bun = blend(0.02, ellipsoid((0.015, 1.775, -0.04), (0.066, 0.055, 0.062)), limb([(0, 1.7, -0.04), (0.01, 1.75, -0.04)], [0.045, 0.035]))
    loose = blend(0.01, limb([(0.02, 1.8, -0.03), (0.07, 1.85, -0.01), (0.1, 1.83, 0.01)], [0.014, 0.008, 0.003]),
                  limb([(0, 1.8, -0.05), (-0.04, 1.86, -0.05), (-0.085, 1.86, -0.03)], [0.014, 0.008, 0.003]),
                  limb([(-0.09, 1.7, 0.1), (-0.12, 1.66, 0.15), (-0.115, 1.61, 0.17)], [0.014, 0.009, 0.004]))
    objs.append(part("hair", ripple(blend(0.02, cap, burns, bun, loose), strands), (-0.2, 1.36, -0.2), (0.2, 1.9, 0.24), 0.0055, hm, 4200))
    objs.append(part("hair", ripple(limb([(0.0, 1.715, -0.04), (0.012, 1.728, -0.04)], [0.047, 0.047]), lambda p: 0 * p[..., 0]), (-0.08, 1.64, -0.12), (0.1, 1.79, 0.04), 0.006, flatmat("#a8322a"), 200))
    tache = both(lambda s: limb([(s * 0.008, 1.472, 0.218), (s * 0.05, 1.458, 0.205), (s * 0.095, 1.435, 0.165), (s * 0.125, 1.452, 0.142), (s * 0.13, 1.472, 0.138)], [0.02, 0.026, 0.017, 0.009, 0.004]))
    objs.append(part("tache", ripple(tache, lambda p: 0.0025 * np.sin(p[..., 1] * 200 + np.abs(p[..., 0]) * 100)), (-0.17, 1.38, 0.1), (0.17, 1.52, 0.27), 0.0045, hm, 1800))
    objs += shout((0, 1.418, 0.14), (0.05, 0.04, 0.036))
    brows = both(lambda s: limb([(s * 0.018, 1.598, 0.182), (s * 0.055, 1.612, 0.172), (s * 0.095, 1.596, 0.138)], [0.011, 0.014, 0.006]))
    objs.append(part("brow", ripple(brows, lambda p: 0.002 * np.sin(p[..., 0] * 230)), (-0.13, 1.56, 0.1), (0.13, 1.65, 0.22), 0.0042, hm, 900))

    # Vest over a proud belly
    vest = blend(0.07, ellipsoid((0, 1.16, 0.0), (0.185, 0.17, 0.125)), ellipsoid((0, 0.95, 0.075), (0.205, 0.185, 0.185)), ellipsoid((0, 0.8, 0.02), (0.185, 0.09, 0.14)))
    n = kit.Nodes("vest")
    c = n.ramp(n.noise(120, 2), [(0.3, lin("#bdb6a2")), (0.7, lin("#e2dbc8"))])
    for at, r in (((0.05, 1.05, 0.23), 0.045), ((-0.06, 0.98, 0.25), 0.03), ((0.02, 1.13, 0.16), 0.025)):
        c = n.mix(c, lin("#a4532a"), spot_mask(n, at, r, 0.55))
    objs.append(part("vest", ripple(vest, folds(((0.3, 1, 0), 34, 0.004, 0))), (-0.25, 0.68, -0.18), (0.25, 1.35, 0.29), 0.011, n.done(c, 0.95), 900))

    # Striped pyjama bottoms
    legs = both(lambda s: blend(0.05, limb([(s * 0.095, 0.82, 0.0), (s * 0.105, 0.46, 0.01), (s * 0.105, 0.1, -0.01)], [0.115, 0.09, 0.083]), ellipsoid((s * 0.05, 0.8, 0.0), (0.14, 0.09, 0.14))))
    objs.append(part("legs", ripple(legs, folds(((0.15, 1, 0.2), 30, 0.006, 1), ((0.4, 1, -0.2), 55, 0.003, 0))), (-0.26, 0.0, -0.18), (0.26, 0.95, 0.18), 0.011, striped("#58708a", "#c9c3b0", 0.034), 2000))

    # Your old tartan bathrobe, hanging open
    robe_mat = tartan("robe", "#b3812e", "#7a3a22", "#e6cf9a", 0.26)

    def robe(p):
        x, y, z = p[..., 0], p[..., 1], p[..., 2]
        t = np.clip((1.3 - y) / 0.9, 0, 1)  # 0 at the shoulders, 1 at the hem
        rx = 0.2 + 0.055 * np.sin(np.minimum(t * 1.7, 1) * math.pi / 2) + 0.03 * t
        rz = 0.14 + 0.085 * np.exp(-((y - 0.95) / 0.2) ** 2) + 0.03 * t
        cz = 0.03 * np.exp(-((y - 0.95) / 0.22) ** 2)
        a = np.arctan2(x, z - cz)
        wav = 1 + (0.02 + 0.05 * t * t) * np.sin(a * 9 + 2 * np.sin(y * 4)) * np.clip(t * 2, 0, 1)
        k = np.sqrt((x / rx) ** 2 + ((z - cz) / rz) ** 2) / wav
        body = np.abs(k - 1) * np.minimum(rx, rz) - 0.013
        body = np.maximum(body, y - 1.345)
        body = np.maximum(body, 0.4 + 0.012 * np.sin(a * 7) - y)
        # The front gap: a V at the chest, parting again below the belly
        gap = 0.075 + 0.34 * np.maximum(0, y - 1.05) + 0.16 * np.maximum(0, 0.86 - y)
        front = np.where(z > 0, gap - np.abs(x), -1.0)
        return np.maximum(body, front)
    yoke = both(lambda s: limb([(s * 0.075, 1.318, -0.03), (s * 0.17, 1.275, -0.015)], [0.05, 0.066]))
    collar = both(lambda s: limb([(s * 0.05, 1.36, -0.06), (s * 0.1, 1.33, 0.03), (s * 0.12, 1.2, 0.125), (s * 0.105, 1.05, 0.2)], [0.024, 0.026, 0.026, 0.019]))
    arms = both(lambda s: limb([(s * 0.2, 1.26, -0.01), (s * 0.285, 1.02, -0.01), (s * 0.31, 0.82, 0.02)], [0.076, 0.069, 0.078]))
    torso = ripple(blend(0.03, robe, yoke), folds(((0.5, 1, 0), 21, 0.004, 0)))
    objs.append(part("robe", torso, (-0.36, 0.36, -0.27), (0.36, 1.42, 0.33), 0.0095, robe_mat, 4200))
    objs.append(part("sleeve", ripple(arms, folds(((0.2, 1, 0.3), 42, 0.007, 0.5))), (-0.42, 0.7, -0.13), (0.42, 1.36, 0.13), 0.0095, robe_mat, 2200))
    objs.append(part("collar", collar, (-0.18, 1.0, -0.12), (0.18, 1.4, 0.25), 0.008, kit.cloth("#6b2d1c", "#54200f", 160), 700))
    cord = kit.cloth("#6b2d1c", "#54200f", 160)

    def belt(p):
        x, y, z = p[..., 0], p[..., 1], p[..., 2]
        k = np.sqrt((x / 0.283) ** 2 + ((z - 0.026) / 0.256) ** 2)
        return np.maximum(np.sqrt(((k - 1) * 0.24) ** 2 + (y - 0.93 + 0.03 * z) ** 2) - 0.017, np.where(z > 0, 0.095 - np.abs(x), -1))
    tails = blend(0.01, limb([(0.1, 0.925, 0.262), (0.135, 0.8, 0.262), (0.13, 0.62, 0.24)], [0.016, 0.013, 0.018]), limb([(-0.1, 0.925, 0.262), (-0.12, 0.84, 0.266), (-0.14, 0.7, 0.245)], [0.016, 0.013, 0.018]))
    objs.append(part("belt", lambda p: np.minimum(belt(p), tails(p)), (-0.32, 0.56, -0.27), (0.32, 1.0, 0.31), 0.0085, cord, 700))

    for s in (1, -1):
        objs.append(part("hand", hand(s, (s * 0.315, 0.77, 0.025), sk, 1.22), (s * 0.315 - 0.11, 0.55, -0.09), (s * 0.315 + 0.11, 0.88, 0.16), 0.0055, sk, 620))

    # Pink bunny slippers, obviously
    fluff = lambda p: 0.004 * np.sin(p[..., 0] * 210) * np.sin(p[..., 1] * 190) * np.sin(p[..., 2] * 170)
    pink = kit.cloth("#c9808c", "#a65c6b", 120)
    slip = both(lambda s: blend(0.03, ellipsoid((s * 0.115, 0.055, 0.045), (0.068, 0.052, 0.14)), ellipsoid((s * 0.117, 0.085, 0.14), (0.064, 0.058, 0.068))))
    ear = both(lambda s: blend(0.008, *[limb([(s * 0.117 + d, 0.125, 0.12), (s * 0.117 + d * 1.7, 0.19, 0.085), (s * 0.117 + d * 2.4, 0.2, 0.035)], [0.014, 0.018, 0.009]) for d in (-0.024, 0.024)]))
    objs.append(part("feet", ripple(blend(0.012, slip, ear), fluff), (-0.23, -0.01, -0.13), (0.23, 0.24, 0.24), 0.0075, pink, 1500))
    dots = both(lambda s: lambda p: np.minimum(ellipsoid((s * 0.117 - 0.025, 0.11, 0.198), (0.009,) * 3)(p), np.minimum(ellipsoid((s * 0.117 + 0.025, 0.11, 0.198), (0.009,) * 3)(p), ellipsoid((s * 0.117, 0.088, 0.212), (0.011, 0.008, 0.009))(p))))
    objs.append(part("feet", dots, (-0.17, 0.07, 0.17), (0.17, 0.13, 0.23), 0.004, flatmat("#2a1714"), 200))
    bones = {
        "hips": ((0, 0.8, 0), (0, 0.98, 0), None), "chest": ((0, 0.98, 0), (0, 1.32, 0), "hips"), "head": ((0, 1.36, 0.0), (0, 1.75, 0.0), "chest"),
        "brow": ((0, 1.6, 0.15), (0, 1.65, 0.15), "head"), "tache": ((0, 1.47, 0.2), (0, 1.5, 0.2), "head"),
        "arm.L": ((0.2, 1.26, -0.01), (0.285, 1.02, -0.01), "chest"), "fore.L": ((0.285, 1.02, -0.01), (0.33, 0.62, 0.025), "arm.L"),
        "leg.L": ((0.1, 0.8, 0), (0.105, 0.46, 0.01), "hips"), "shin.L": ((0.105, 0.46, 0.01), (0.112, 0.1, 0.0), "leg.L"),
        "foot.L": ((0.112, 0.1, 0.0), (0.115, 0.04, 0.1), "shin.L"),
    }
    return objs, bones


def player():
    """The long-suffering host: lanky, big hoodie, beanie, permanent frown."""
    face = "#b87a55"
    sk = skin(face, "#9a3f2c", [((0, 1.39, 0.19), 0.06, 0.45), ((0.075, 1.375, 0.11), 0.065, 0.3), ((-0.075, 1.375, 0.11), 0.065, 0.3), ((0.12, 1.41, 0.02), 0.05, 0.4), ((-0.12, 1.41, 0.02), 0.05, 0.4)])
    lidm = skin("#a3674a", "#8a3f30", [])
    skull = blend(0.04, ellipsoid((0, 1.455, 0.025), (0.112, 0.118, 0.126)), ellipsoid((0, 1.36, 0.05), (0.09, 0.085, 0.095)), ellipsoid((0, 1.298, 0.085), (0.042, 0.032, 0.042)), limb([(0, 1.33, 0), (0, 1.16, -0.02)], [0.05, 0.055]))
    nose = blend(0.015, limb([(0, 1.445, 0.142), (0, 1.395, 0.185)], [0.013, 0.02]), ellipsoid((0, 1.386, 0.19), (0.025, 0.022, 0.025)), both(lambda s: ellipsoid((s * 0.019, 1.38, 0.172), (0.013, 0.012, 0.015))))
    ears = both(lambda s: carve(ellipsoid((s * 0.118, 1.41, 0.01), (0.02, 0.04, 0.028)), ellipsoid((s * 0.136, 1.412, 0.018), (0.012, 0.024, 0.014)), 0.007))
    sockets = both(lambda s: ellipsoid((s * 0.045, 1.428, 0.15), (0.034, 0.028, 0.025)))
    head = blend(0.015, carve(blend(0.03, skull, both(lambda s: ellipsoid((s * 0.066, 1.375, 0.11), (0.036, 0.03, 0.03)))), sockets, 0.018), nose, ears)
    head = blend(0.008, head, limb([(-0.034, 1.327, 0.134), (0, 1.333, 0.15), (0.034, 1.327, 0.134)], [0.006, 0.0095, 0.006]))
    objs = [part("head", head, (-0.17, 1.12, -0.13), (0.17, 1.6, 0.24), 0.0055, sk, 3000)]
    objs += eyes((0, 1.4, 0.05), 0.045, 0.028, 0.08, 0.029, "#4a3322", lidm, 0.22)
    hm = hair_mat("#1b110c", "#4b3020")
    brows = both(lambda s: limb([(s * 0.016, 1.457, 0.158), (s * 0.048, 1.474, 0.15), (s * 0.08, 1.466, 0.12)], [0.0085, 0.009, 0.004]))
    tufts = both(lambda s: blend(0.01, limb([(s * 0.1, 1.47, 0.06), (s * 0.118, 1.4, 0.055), (s * 0.112, 1.35, 0.06)], [0.018, 0.014, 0.004]), limb([(s * 0.05, 1.49, 0.13), (s * 0.075, 1.475, 0.128), (s * 0.095, 1.45, 0.11)], [0.015, 0.012, 0.004]), limb([(s * 0.09, 1.42, -0.07), (s * 0.08, 1.33, -0.085)], [0.035, 0.015])))
    grain = lambda p: 0.002 * np.sin(p[..., 0] * 220 + p[..., 1] * 50)
    objs.append(part("brow", ripple(brows, grain), (-0.11, 1.42, 0.08), (0.11, 1.51, 0.19), 0.004, hm, 800))
    objs.append(part("hair", ripple(tufts, grain), (-0.16, 1.29, -0.14), (0.16, 1.54, 0.19), 0.005, hm, 1500))
    objs += shout((0, 1.324, 0.118), (0.034, 0.03, 0.036))

    # Knitted beanie with a bobble
    knit = kit.cloth("#b4532a", "#8a3a1a", 130)
    dome = carve(ellipsoid((0, 1.488, 0.008), (0.133, 0.142, 0.146)), lambda p: p[..., 1] - 1.488 - 0.12 * p[..., 2], 0.01)
    rib = lambda p: 0.003 * np.sin(np.arctan2(p[..., 0], p[..., 2]) * 30)

    def cuff(p):
        y = p[..., 1] - 1.497 - 0.12 * p[..., 2]
        k = np.sqrt((p[..., 0] / 0.133) ** 2 + ((p[..., 2] - 0.008) / 0.147) ** 2)
        return np.sqrt(((k - 1) * 0.14) ** 2 + (y * 0.55) ** 2) - 0.0165
    objs.append(part("hat", ripple(blend(0.004, dome, cuff), rib), (-0.18, 1.42, -0.19), (0.18, 1.66, 0.2), 0.0058, knit, 3600))
    pom = lambda p: 0.007 * np.sin(p[..., 0] * 170) * np.sin(p[..., 1] * 150 + 1) * np.sin(p[..., 2] * 160)
    objs.append(part("hat", ripple(ellipsoid((0, 1.665, 0.0), (0.045, 0.043, 0.045)), pom), (-0.07, 1.6, -0.07), (0.07, 1.73, 0.07), 0.0055, kit.cloth("#e0d3b0", "#c2b288", 90), 500))

    # Hoodie
    green = kit.cloth("#2f6f6a", "#1f4f4e", 170)
    body = blend(0.06, ellipsoid((0, 1.05, -0.005), (0.165, 0.15, 0.108)), ellipsoid((0, 0.84, 0.005), (0.158, 0.17, 0.12)), both(lambda s: limb([(s * 0.05, 1.17, -0.02), (s * 0.145, 1.115, -0.01)], [0.05, 0.062])))
    body = blend(0.012, body, limb([(-0.095, 0.715, 0.02), (0.095, 0.715, 0.02)], [0.06, 0.06]))
    hood = blend(0.03, limb([(-0.085, 1.185, 0.045), (-0.1, 1.215, -0.04), (0, 1.2, -0.115), (0.1, 1.215, -0.04), (0.085, 1.185, 0.045)], [0.026, 0.04, 0.052, 0.04, 0.026]), ellipsoid((0, 1.15, -0.12), (0.095, 0.085, 0.045)))
    objs.append(part("hoodie", ripple(body, folds(((0.4, 1, 0), 30, 0.0065, 0), ((-0.5, 1, 0.2), 47, 0.003, 1))), (-0.24, 0.6, -0.17), (0.24, 1.24, 0.17), 0.0092, green, 2000))
    objs.append(part("hood", hood, (-0.16, 1.03, -0.19), (0.16, 1.28, 0.1), 0.0085, green, 800))
    pocket = blend(0.03, limb([(-0.07, 0.785, 0.1), (0.07, 0.785, 0.1)], [0.034, 0.034], 0.9), limb([(-0.045, 0.835, 0.1), (0.045, 0.835, 0.1)], [0.036, 0.036], 0.9), ellipsoid((0, 0.81, 0.1), (0.09, 0.05, 0.036)))
    objs.append(part("hoodie", pocket, (-0.13, 0.73, 0.06), (0.13, 0.9, 0.17), 0.008, kit.cloth("#29625e", "#1a4544", 170), 420))
    strings = both(lambda s: limb([(s * 0.035, 1.165, 0.085), (s * 0.042, 1.1, 0.112), (s * 0.04, 1.02, 0.113)], [0.0055, 0.005, 0.007]))
    objs.append(part("hood", strings, (-0.07, 0.99, 0.05), (0.07, 1.19, 0.14), 0.0045, kit.cloth("#e0d3b0"), 220))
    arms = both(lambda s: limb([(s * 0.155, 1.105, -0.01), (s * 0.215, 0.89, -0.015), (s * 0.235, 0.69, 0.015)], [0.06, 0.051, 0.048]))
    cuffs = both(lambda s: limb([(s * 0.236, 0.695, 0.014), (s * 0.239, 0.665, 0.018)], [0.044, 0.04]))
    objs.append(part("sleeve", ripple(blend(0.01, arms, cuffs), folds(((0.2, 1, 0.3), 52, 0.0065, 0))), (-0.31, 0.6, -0.1), (0.31, 1.19, 0.09), 0.0085, green, 1700))
    for s in (1, -1):
        objs.append(part("hand", hand(s, (s * 0.241, 0.64, 0.02), sk, 1.0), (s * 0.241 - 0.09, 0.46, -0.07), (s * 0.241 + 0.09, 0.73, 0.13), 0.005, sk, 560))

    # Jeans with turn-ups, canvas trainers
    denim = kit.cloth("#3d5270", "#2a3a54", 210)
    legs = both(lambda s: blend(0.04, limb([(s * 0.078, 0.72, 0), (s * 0.085, 0.4, 0.008), (s * 0.087, 0.1, -0.008)], [0.088, 0.062, 0.055]), ellipsoid((s * 0.04, 0.72, 0), (0.115, 0.07, 0.11))))
    objs.append(part("legs", ripple(legs, folds(((0.15, 1, 0.3), 44, 0.005, 0), ((0.5, 1, 0), 23, 0.003, 2))), (-0.2, 0.02, -0.14), (0.2, 0.82, 0.14), 0.009, denim, 1800))
    turn = both(lambda s: limb([(s * 0.087, 0.125, -0.008), (s * 0.087, 0.1, -0.008)], [0.064, 0.064]))
    objs.append(part("legs", turn, (-0.17, 0.02, -0.09), (0.17, 0.2, 0.08), 0.008, kit.cloth("#8296ad", "#6b7f98", 210), 500))
    shoe = both(lambda s: blend(0.025, ellipsoid((s * 0.09, 0.055, 0.035), (0.046, 0.042, 0.115)), ellipsoid((s * 0.088, 0.085, -0.02), (0.045, 0.045, 0.055))))
    objs.append(part("feet", shoe, (-0.17, 0.0, -0.11), (0.17, 0.15, 0.18), 0.0068, kit.cloth("#9c3326", "#7a2418", 180), 900))
    sole = both(lambda s: lambda p: np.maximum(ellipsoid((s * 0.09, 0.03, 0.033), (0.054, 0.09, 0.127))(p), np.abs(p[..., 1] - 0.016) - 0.017))
    objs.append(part("feet", sole, (-0.17, -0.01, -0.12), (0.17, 0.05, 0.19), 0.0068, kit.gloss("#e3dac4", 0.6, 0.3), 420))
    bones = {
        "hips": ((0, 0.7, 0), (0, 0.86, 0), None), "chest": ((0, 0.86, 0), (0, 1.16, 0), "hips"), "head": ((0, 1.21, 0.0), (0, 1.6, 0.0), "chest"),
        "brow": ((0, 1.46, 0.14), (0, 1.5, 0.14), "head"),
        "arm.L": ((0.155, 1.105, -0.01), (0.215, 0.89, -0.015), "chest"), "fore.L": ((0.215, 0.89, -0.015), (0.245, 0.5, 0.02), "arm.L"),
        "leg.L": ((0.08, 0.7, 0), (0.085, 0.4, 0.008), "hips"), "shin.L": ((0.085, 0.4, 0.008), (0.088, 0.1, 0.0), "leg.L"),
        "foot.L": ((0.088, 0.1, 0.0), (0.09, 0.04, 0.1), "shin.L"),
    }
    return objs, bones


# --- Rig and paint-down ----------------------------------------------------

RIGID = {"brow": "brow", "tache": "tache", "mouth": "head", "shut": "head", "eye": "head", "lid": "head", "hair": "head", "head": "head", "hat": "head"}
ALLOWED = {"sleeve": ("arm", "fore", "chest"), "hand": ("fore",), "feet": ("foot",), "legs": ("leg", "shin", "hips"),
           "vest": ("hips", "chest"), "hoodie": ("hips", "chest"), "hood": ("chest",), "collar": ("chest",), "belt": ("hips",), "robe": ("hips", "chest", "leg")}


def rig(objs, bones):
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
            for i, k in enumerate(t):
                groups[names.index("head")].add([i], float(k), "REPLACE")
                groups[names.index("chest")].add([i], float(1 - k), "REPLACE")
            continue
        if kind in RIGID:
            groups[names.index(RIGID[kind])].add(list(range(len(v))), 1.0, "REPLACE")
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
        for j in range(len(names)):
            for i in np.nonzero(w[:, j])[0]:
                groups[j].add([int(i)], float(w[i, j]), "REPLACE")
    return arm


def finish(name, objs, bones, size=1024):
    import bake
    import preview
    preview.tag_random()
    preview.setup(32)
    # Even studio light: soft shading and creases only. The game adds the rest.
    bpy.context.scene.world.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1)
    bpy.context.scene.world.node_tree.nodes["Background"].inputs[1].default_value = 1.0
    preview.camera(0, 1.0, 6)
    for ob in objs:
        if ob.name.split(".")[0] in ("shut", "mouth"):
            ob.visible_diffuse = False  # usually not there, so they cast no shade
    bake.unwrap(objs, lambda ob: 2.2 if ob.name.split(".")[0] in RIGID else 1.0)
    color = bake.bake(objs, size, "DIFFUSE", {"COLOR"}, 8)
    light = bake.denoise(bake.bake(objs, size // 2, "DIFFUSE", {"DIRECT", "INDIRECT"}, 48), size)
    x = color * (0.25 + 0.75 * np.clip(light, 0, 1.0))
    srgb = np.where(x <= 0.0031308, x * 12.92, 1.055 * np.maximum(x, 1e-6) ** (1 / 2.4) - 0.055)
    os.makedirs(OUT, exist_ok=True)
    kit.Image.fromarray((np.clip(srgb, 0, 1)[::-1] * 255 + 0.5).astype(np.uint8)).save(os.path.join(OUT, name + ".webp"), quality=90, method=6)
    # Skin gets its own surface so pranks can tint it without staining clothes.
    arm = rig(objs, bones)
    groups = {"skin": [], "lids": [], "shut": [], "mouth": [], "hair": [], "cloth": [], "eyes": []}
    for ob in objs:
        kind = ob.name.split(".")[0]
        groups[{"head": "skin", "hand": "skin", "lid": "lids", "shut": "shut", "mouth": "mouth", "eye": "eyes", "hair": "hair", "brow": "hair", "tache": "hair"}.get(kind, "cloth")].append(ob)
    done = []
    for key, obs in groups.items():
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
    objs, bones = {"baz": baz, "player": player}[who]()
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
        for i, (dist, y, fov, ang) in enumerate(((4.2, 0.95, 28, 0.55), (1.9, 1.52 if who == "baz" else 1.4, 18, 0.45))):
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
