"""Sculpts the cast from blended solids, paints them, rigs them and
writes one light model each.

    python art/people.py [baz|player|landlady|driver|cat|beachbaz|lifeguard|gull|campbaz|ranger|raccoon|gymbaz|tiny|pearl|coach] [preview.png]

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


# Where the last figure got its goggles and its gob: the rig hinges them there.
EYES = {}
GOB = []

# How far each figure is pushed from life: length of the legs, size of hands
# and feet. The heads are enlarged by the game (CharacterView.HEADS).
SHAPES = {"baz": (0.6, 1.3, 1.15), "player": (0.74, 1.4, 1.4), "landlady": (0.62, 1.3, 1.2), "driver": (0.92, 1.4, 1.45), "lifeguard": (0.86, 1.4, 1.4)}
SHAPES["beachbaz"] = SHAPES["campbaz"] = SHAPES["gymbaz"] = SHAPES["baz"]
SHAPES["pearl"], SHAPES["coach"], SHAPES["tiny"] = (0.72, 1.35, 1.35), (0.9, 1.35, 1.45), (0.5, 1.25, 1.15)
SHAPES["ranger"] = (0.66, 1.3, 1.3)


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
        objs.append(part("eye", ellipsoid(c, (r, r, r)), lo, hi, r / 8, white, 420))
        objs.append(cap("eye", c, look, r * 1.06, 0.42, ink))
        objs.append(cap("eye", c, look + np.array((0.17, 0.2, 0)), r * 1.09, 0.12, shine))

        # Half a shell, hinged on the middle of the ball
        def lid(p, c=c):
            d = p - c
            q = np.linalg.norm(d, axis=-1)
            return np.maximum(np.maximum(q - r * 1.18, r * 1.02 - q), -d[..., 1])
        objs.append(part("eyelid", lid, lo, hi, r / 10, lid_mat, 420))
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


def _straw():
    im, d = kit.canvas(128, 128, "#d9b872")
    for i in range(8):
        for j in range(8):
            x, y = i * 16, j * 16
            d.rectangle((x + 1, y + 1, x + 14, y + 14), fill=["#e3c684", "#cfa95f"][(i + j) % 2])
            for k in (4, 8, 12):
                d.line((x + k, y, x + k, y + 15) if (i + j) % 2 else (x, y + k, x + 15, y + k), fill="#a9803f")
    return im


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


def _disc(p, c, axis, radius):
    """A flat round badge."""
    d = p - c
    h = d @ axis
    return np.maximum(np.linalg.norm(d - h[..., None] * axis, axis=-1) - radius, np.abs(h) - 0.007)


def baz(beach=False, camp=False, gym=False):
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
    nose = blend(0.015, limb([(0, 1.555, 0.16), (0, 1.525, 0.21)], [0.02, 0.036]), ellipsoid((0, 1.513, 0.235), (0.058, 0.049, 0.05)))
    ears = both(lambda s: carve(ellipsoid((s * 0.15, 1.53, 0.01), (0.028, 0.05, 0.036)), ellipsoid((s * 0.176, 1.532, 0.024), (0.016, 0.03, 0.02)), 0.008))
    head = blend(0.018, blend(0.028, skull, brow, cheeks), nose, ears)

    objs = [part("head", head, (-0.23, 1.2, -0.14), (0.23, 1.74, 0.31), 0.006, sk, 4200)]
    objs += goggles(0.043, 1.582, 0.142, 0.042, lidm)

    # Hair: swept back into a bun, with grooves for strands
    hm = hair_mat("#3a1c0e", "#8a4c24")
    strands = lambda p: 0.0035 * np.sin(p[..., 0] * 135 + 4 * np.sin(p[..., 1] * 18)) + 0.0025 * np.sin(p[..., 0] * 70 + p[..., 2] * 50)
    cap = carve(ellipsoid((0, 1.6, 0.012), (0.146, 0.142, 0.158)), limb([(0, 1.53, 0.2), (0, 1.56, 0.145), (0, 1.38, 0.08)], [0.1, 0.108, 0.15]), 0.02)
    burns = both(lambda s: limb([(s * 0.128, 1.57, 0.05), (s * 0.158, 1.48, 0.062)], [0.022, 0.015]))
    bun = blend(0.02, ellipsoid((0.015, 1.775, -0.04), (0.066, 0.055, 0.062)), limb([(0, 1.7, -0.04), (0.01, 1.75, -0.04)], [0.045, 0.035]))
    loose = blend(0.01, limb([(0.02, 1.8, -0.03), (0.07, 1.85, -0.01), (0.1, 1.83, 0.01)], [0.014, 0.008, 0.003]),
                  limb([(0, 1.8, -0.05), (-0.04, 1.86, -0.05), (-0.085, 1.86, -0.03)], [0.014, 0.008, 0.003]),
                  limb([(-0.09, 1.7, 0.1), (-0.12, 1.66, 0.15), (-0.115, 1.61, 0.17)], [0.014, 0.009, 0.004]))
    objs.append(part("hair", ripple(blend(0.02, cap, burns) if camp else blend(0.02, cap, burns, bun, loose), strands), (-0.2, 1.36, -0.2), (0.2, 1.9, 0.24), 0.0055, hm, 4200))
    if not camp:
        objs.append(part("hair", ripple(limb([(0.0, 1.715, -0.04), (0.012, 1.728, -0.04)], [0.047, 0.047]), lambda p: 0 * p[..., 0]), (-0.08, 1.64, -0.12), (0.1, 1.79, 0.04), 0.006, flatmat("#a8322a"), 200))
    tache = both(lambda s: limb([(s * 0.01, 1.462, 0.215), (s * 0.06, 1.448, 0.208), (s * 0.115, 1.422, 0.172), (s * 0.158, 1.446, 0.142), (s * 0.162, 1.478, 0.138)], [0.024, 0.032, 0.022, 0.012, 0.005]))
    objs.append(part("tache", ripple(tache, lambda p: 0.0025 * np.sin(p[..., 1] * 200 + np.abs(p[..., 0]) * 100)), (-0.2, 1.37, 0.1), (0.2, 1.52, 0.27), 0.0048, hm, 1800))
    objs += gob((0, 1.375, 0.135), (0.082, 0.066, 0.05))
    brows = both(lambda s: limb([(s * 0.014, 1.638, 0.16), (s * 0.055, 1.652, 0.15), (s * 0.1, 1.632, 0.112)], [0.014, 0.018, 0.008]))
    objs.append(part("brow", ripple(brows, lambda p: 0.002 * np.sin(p[..., 0] * 230)), (-0.13, 1.59, 0.07), (0.13, 1.69, 0.2), 0.0042, hm, 900))

    # Vest over a proud belly
    vest = blend(0.07, ellipsoid((0, 1.16, 0.0), (0.185, 0.17, 0.125)), ellipsoid((0, 0.95, 0.09), (0.235, 0.19, 0.215)), ellipsoid((0, 0.8, 0.02), (0.185, 0.09, 0.14)))
    n = kit.Nodes("vest")
    c = n.ramp(n.noise(120, 2), [(0.3, lin("#bdb6a2")), (0.7, lin("#e2dbc8"))])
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
        objs.append(part("vest", ripple(vest, folds(((0.3, 1, 0), 34, 0.004, 0))), (-0.28, 0.68, -0.18), (0.28, 1.35, 0.34), 0.011, n.done(c, 0.95), 900))

    if camp:
        # Scout shorts, socks pulled right up
        shins = both(lambda s: limb([(s * 0.095, 0.8, 0.0), (s * 0.105, 0.46, 0.01), (s * 0.108, 0.24, -0.012), (s * 0.108, 0.07, -0.01)], [0.09, 0.068, 0.066, 0.045]))
        objs.append(part("legs", shins, (-0.24, 0.0, -0.18), (0.24, 0.9, 0.18), 0.01, skin(face, "#b8432f", []), 900))
        sock = both(lambda s: limb([(s * 0.107, 0.35, 0.0), (s * 0.108, 0.24, -0.012), (s * 0.108, 0.07, -0.01)], [0.078, 0.076, 0.056]))
        objs.append(part("legs", lambda p: np.maximum(sock(p), p[..., 1] - 0.385), (-0.24, 0.0, -0.14), (0.24, 0.42, 0.14), 0.009, kit.cloth("#5b6b3a", "#414e28", 120), 900))
        cuffs = both(lambda s: limb([(s * 0.107, 0.385, 0.0), (s * 0.107, 0.36, 0.0)], [0.084, 0.084]))
        objs.append(part("legs", lambda p: np.maximum(cuffs(p), np.abs(p[..., 1] - 0.37) - 0.022), (-0.24, 0.3, -0.14), (0.24, 0.44, 0.14), 0.008, kit.cloth("#c8452f", "#9c3220", 120), 500))
        trunks = both(lambda s: blend(0.05, limb([(s * 0.095, 0.82, 0.0), (s * 0.115, 0.52, 0.01)], [0.12, 0.13]), ellipsoid((s * 0.05, 0.8, 0.0), (0.145, 0.095, 0.145))))
        objs.append(part("legs", ripple(lambda p: np.maximum(trunks(p), 0.52 - p[..., 1]), folds(((0.15, 1, 0.2), 30, 0.006, 1))), (-0.28, 0.44, -0.2), (0.28, 0.95, 0.2), 0.0105, kit.cloth("#56643a", "#3d4a29", 170), 1500))
    elif gym:
        # Very short shorts, and very long socks
        shins = both(lambda s: limb([(s * 0.095, 0.8, 0.0), (s * 0.105, 0.46, 0.01), (s * 0.108, 0.24, -0.012), (s * 0.108, 0.07, -0.01)], [0.098, 0.07, 0.066, 0.045]))
        objs.append(part("legs", shins, (-0.24, 0.0, -0.18), (0.24, 0.9, 0.18), 0.01, skin(face, "#b8432f", []), 1000))
        sock = both(lambda s: limb([(s * 0.107, 0.38, 0.0), (s * 0.108, 0.24, -0.012), (s * 0.108, 0.07, -0.01)], [0.077, 0.076, 0.056]))
        objs.append(part("legs", lambda p: np.maximum(sock(p), p[..., 1] - 0.42), (-0.24, 0.0, -0.14), (0.24, 0.46, 0.14), 0.009, kit.cloth("#efe8d8", "#cfc6b2", 120), 900))
        for h, col in ((0.395, "#d8452f"), (0.35, "#2f8f96")):
            objs.append(part("legs", lambda p, h=h: np.maximum(both(lambda s: limb([(s * 0.107, 0.42, 0.0), (s * 0.107, 0.3, -0.004)], [0.082, 0.082]))(p), np.abs(p[..., 1] - h) - 0.013), (-0.24, 0.3, -0.14), (0.24, 0.44, 0.14), 0.0075, flatmat(col), 420))
        trunks = both(lambda s: blend(0.05, limb([(s * 0.095, 0.82, 0.0), (s * 0.112, 0.58, 0.01)], [0.116, 0.122]), ellipsoid((s * 0.05, 0.8, 0.0), (0.145, 0.095, 0.145))))
        objs.append(part("legs", ripple(lambda p: np.maximum(trunks(p), 0.62 - p[..., 1]), folds(((0.15, 1, 0.2), 30, 0.005, 1))), (-0.28, 0.54, -0.2), (0.28, 0.95, 0.2), 0.0105, kit.gloss("#2f8f96", 0.45, 0.1), 1400))
    elif beach:
        # Swimming trunks, bare shins
        shins = both(lambda s: limb([(s * 0.095, 0.8, 0.0), (s * 0.105, 0.46, 0.01), (s * 0.108, 0.24, -0.012), (s * 0.108, 0.07, -0.01)], [0.09, 0.068, 0.066, 0.045]))
        objs.append(part("legs", shins, (-0.24, 0.0, -0.18), (0.24, 0.9, 0.18), 0.01, skin(face, "#b8432f", []), 1200))
        trunks = both(lambda s: blend(0.05, limb([(s * 0.095, 0.82, 0.0), (s * 0.115, 0.5, 0.01)], [0.12, 0.125]), ellipsoid((s * 0.05, 0.8, 0.0), (0.145, 0.095, 0.145))))
        objs.append(part("legs", ripple(lambda p: np.maximum(trunks(p), 0.47 - p[..., 1]), folds(((0.15, 1, 0.2), 30, 0.006, 1))), (-0.28, 0.4, -0.2), (0.28, 0.95, 0.2), 0.0105, striped("#2f6f7c", "#e8dcc0", 0.05), 1500))
    else:
        # Striped pyjama bottoms
        legs = both(lambda s: blend(0.05, limb([(s * 0.095, 0.82, 0.0), (s * 0.105, 0.46, 0.01), (s * 0.105, 0.1, -0.01)], [0.115, 0.09, 0.083]), ellipsoid((s * 0.05, 0.8, 0.0), (0.14, 0.09, 0.14))))
        objs.append(part("legs", ripple(legs, folds(((0.15, 1, 0.2), 30, 0.006, 1), ((0.4, 1, -0.2), 55, 0.003, 0))), (-0.26, 0.0, -0.18), (0.26, 0.95, 0.18), 0.011, striped("#58708a", "#c9c3b0", 0.034), 2000))

    # Your old tartan bathrobe, hanging open
    robe_mat = kit.printed("holiday_shirt", _holiday_print(), (0.3, 0.3), 0.85) if beach else kit.cloth("#b39f66", "#94824f", 170) if camp else tartan("robe", "#b3812e", "#7a3a22", "#e6cf9a", 0.26)
    hem = 0.73 if beach or camp else 0.4

    def robe(p):
        x, y, z = p[..., 0], p[..., 1], p[..., 2]
        t = np.clip((1.3 - y) / 0.9, 0, 1)  # 0 at the shoulders, 1 at the hem
        rx = 0.21 + 0.075 * np.sin(np.minimum(t * 1.7, 1) * math.pi / 2) + 0.03 * t
        rz = 0.14 + 0.11 * np.exp(-((y - 0.95) / 0.2) ** 2) + 0.03 * t
        cz = 0.03 * np.exp(-((y - 0.95) / 0.22) ** 2)
        a = np.arctan2(x, z - cz)
        wav = 1 + (0.02 + 0.05 * t * t) * np.sin(a * 9 + 2 * np.sin(y * 4)) * np.clip(t * 2, 0, 1)
        k = np.sqrt((x / rx) ** 2 + ((z - cz) / rz) ** 2) / wav
        body = np.abs(k - 1) * np.minimum(rx, rz) - 0.013
        body = np.maximum(body, y - 1.345)
        body = np.maximum(body, hem + 0.012 * np.sin(a * 7) - y)
        # The front gap: a V at the chest, parting again below the belly
        gap = (0.11 if beach else 0.05 if camp else 0.075) + 0.34 * np.maximum(0, y - 1.05) + 0.16 * np.maximum(0, 0.86 - y)
        front = np.where(z > 0, gap - np.abs(x), -1.0)
        return np.maximum(body, front)
    yoke = both(lambda s: limb([(s * 0.075, 1.318, -0.03), (s * 0.17, 1.275, -0.015)], [0.05, 0.066]))
    collar = both(lambda s: limb([(s * 0.05, 1.36, -0.06), (s * 0.1, 1.33, 0.03), (s * 0.12, 1.2, 0.125), (s * 0.105, 1.05, 0.2)], [0.024, 0.026, 0.026, 0.019]))
    arms = both(lambda s: limb([(s * 0.2, 1.26, -0.01), (s * 0.285, 1.02, -0.01), (s * 0.31, 0.82, 0.02)], [0.076, 0.069, 0.078]))
    torso = ripple(blend(0.03, robe, yoke), folds(((0.5, 1, 0), 21, 0.004, 0)))
    if gym:
        flesh = skin(face, "#b8432f", [])
        bare_arms = both(lambda s: limb([(s * 0.185, 1.255, -0.01), (s * 0.27, 1.03, -0.01), (s * 0.305, 0.8, 0.02)], [0.066, 0.052, 0.045]))
        objs.append(part("sleeve", bare_arms, (-0.4, 0.7, -0.13), (0.4, 1.36, 0.13), 0.0085, flesh, 1600))
        objs.append(part("sleeve", lambda p: np.maximum(both(lambda s: limb([(s * 0.293, 0.88, 0.008), (s * 0.309, 0.78, 0.022)], [0.058, 0.056]))(p), np.abs(p[..., 1] - 0.835) - 0.03), (-0.4, 0.76, -0.08), (0.4, 0.92, 0.11), 0.0075, kit.cloth("#f0c63c", "#cfa52a", 120), 500))
        # A headband, for all the sweat to come
        ringy = lambda p: np.maximum(np.maximum(ellipsoid((0, 1.6, 0.014), (0.156, 0.16, 0.17))(p), 0.0 - ellipsoid((0, 1.6, 0.014), (0.13, 0.15, 0.145))(p)), np.abs(p[..., 1] - 1.652 + 0.12 * p[..., 2]) - 0.021)
        objs.append(part("hat", ringy, (-0.18, 1.58, -0.18), (0.18, 1.72, 0.21), 0.0062, kit.cloth("#f0c63c", "#cfa52a", 120), 1300))
    else:
        objs.append(part("robe", torso, (-0.4, 0.36, -0.31), (0.4, 1.42, 0.37), 0.0095, robe_mat, 4200))
        objs.append(part("sleeve", ripple(arms, folds(((0.2, 1, 0.3), 42, 0.007, 0.5))), (-0.42, 0.7, -0.13), (0.42, 1.36, 0.13), 0.0095, robe_mat, 2200))
        objs.append(part("collar", collar, (-0.18, 1.0, -0.12), (0.18, 1.4, 0.25), 0.008, robe_mat if beach or camp else kit.cloth("#6b2d1c", "#54200f", 160), 700))
    cord = kit.cloth("#6b2d1c", "#54200f", 160)

    def belt(p):
        x, y, z = p[..., 0], p[..., 1], p[..., 2]
        k = np.sqrt((x / 0.313) ** 2 + ((z - 0.026) / 0.281) ** 2)
        return np.maximum(np.sqrt(((k - 1) * 0.24) ** 2 + (y - 0.93 + 0.03 * z) ** 2) - 0.017, np.where(z > 0, 0.095 - np.abs(x), -1))
    tails = blend(0.01, limb([(0.1, 0.925, 0.287), (0.135, 0.8, 0.285), (0.13, 0.62, 0.25)], [0.016, 0.013, 0.018]), limb([(-0.1, 0.925, 0.287), (-0.12, 0.84, 0.29), (-0.14, 0.7, 0.26)], [0.016, 0.013, 0.018]))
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
    if not beach and not camp and not gym:
        objs.append(part("belt", lambda p: np.minimum(belt(p), tails(p)), (-0.35, 0.56, -0.3), (0.35, 1.0, 0.34), 0.0085, cord, 700))

    for s in (1, -1):
        objs.append(part("hand", hand(s, (s * 0.315, 0.77, 0.025), sk, 1.22), (s * 0.315 - 0.11, 0.55, -0.09), (s * 0.315 + 0.11, 0.88, 0.16), 0.0055, sk, 620))

    if camp:
        # Walking boots that have never walked, and a beret far too small for him
        boot = both(lambda s: blend(0.025, ellipsoid((s * 0.114, 0.062, 0.045), (0.066, 0.052, 0.135)), limb([(s * 0.108, 0.15, -0.012), (s * 0.108, 0.07, -0.02)], [0.07, 0.068])))
        objs.append(part("feet", boot, (-0.22, -0.01, -0.13), (0.22, 0.24, 0.22), 0.0075, kit.cloth("#7a4a28", "#59331a", 90), 1100))
        sole = both(lambda s: lambda p: np.maximum(ellipsoid((s * 0.114, 0.02, 0.042), (0.074, 0.09, 0.15))(p), np.abs(p[..., 1] - 0.014) - 0.018))
        objs.append(part("feet", sole, (-0.21, -0.02, -0.14), (0.21, 0.06, 0.23), 0.007, kit.gloss("#3a2a1e", 0.7, 0.3), 420))
        lace = both(lambda s: lambda p: np.minimum.reduce([limb([(s * 0.114 - 0.03, 0.105 + i * 0.022, 0.105 - i * 0.022), (s * 0.114 + 0.03, 0.105 + i * 0.022, 0.105 - i * 0.022)], [0.008, 0.008])(p) for i in range(3)]))
        objs.append(part("feet", lace, (-0.18, 0.08, 0.02), (0.18, 0.18, 0.14), 0.005, flatmat("#e8b83a"), 400))
        tilt = lambda p: (p - np.array((-0.025, 1.725, 0.0))) @ np.array([[0.95, 0.31, 0], [-0.31, 0.95, -0.1], [0, 0.1, 0.99]]).T
        beret = lambda p: ellipsoid((-0.02, 0.022, 0), (0.158, 0.048, 0.15))(tilt(p))
        objs.append(part("hat", ripple(beret, lambda p: 0.004 * np.sin(np.arctan2(p[..., 0], p[..., 2]) * 7)), (-0.23, 1.63, -0.19), (0.2, 1.84, 0.19), 0.0068, kit.cloth("#4e6b34", "#374d24", 120), 1500))
        rim = lambda p: np.sqrt((np.hypot(tilt(p)[..., 0], tilt(p)[..., 2]) - 0.118) ** 2 + (tilt(p)[..., 1] + 0.012) ** 2) - 0.013
        objs.append(part("hat", rim, (-0.2, 1.62, -0.17), (0.17, 1.8, 0.17), 0.006, kit.cloth("#33251a"), 700))
        objs.append(part("hat", ellipsoid((0.045, 1.715, 0.133), (0.026, 0.03, 0.012)), (0.0, 1.67, 0.1), (0.09, 1.76, 0.17), 0.0045, kit.gloss("#e0b04a", 0.25, 0.4), 300))
    elif gym:
        # Enormous white trainers, box-fresh
        boot = both(lambda s: blend(0.025, ellipsoid((s * 0.114, 0.066, 0.05), (0.066, 0.054, 0.138)), limb([(s * 0.108, 0.12, -0.012), (s * 0.108, 0.07, -0.02)], [0.066, 0.066])))
        objs.append(part("feet", boot, (-0.22, -0.01, -0.13), (0.22, 0.22, 0.22), 0.0075, kit.gloss("#f0ece0", 0.4, 0.15), 1000))
        sole = both(lambda s: lambda p: np.maximum(ellipsoid((s * 0.114, 0.02, 0.046), (0.076, 0.09, 0.156))(p), np.abs(p[..., 1] - 0.016) - 0.02))
        objs.append(part("feet", sole, (-0.21, -0.02, -0.14), (0.21, 0.06, 0.23), 0.007, kit.gloss("#d8452f", 0.6, 0.2), 420))
        lace = both(lambda s: lambda p: np.minimum.reduce([limb([(s * 0.114 - 0.03, 0.11 + i * 0.02, 0.11 - i * 0.024), (s * 0.114 + 0.03, 0.11 + i * 0.02, 0.11 - i * 0.024)], [0.008, 0.008])(p) for i in range(3)]))
        objs.append(part("feet", lace, (-0.18, 0.08, 0.02), (0.18, 0.18, 0.15), 0.005, flatmat("#2f8f96"), 400))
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
        "brow": ((0, 1.64, 0.14), (0, 1.69, 0.14), "head"), "tache": ((0, 1.47, 0.2), (0, 1.5, 0.2), "head"),
        "arm.L": ((0.2, 1.26, -0.01), (0.285, 1.02, -0.01), "chest"), "fore.L": ((0.285, 1.02, -0.01), (0.33, 0.62, 0.025), "arm.L"),
        "leg.L": ((0.1, 0.8, 0), (0.105, 0.46, 0.01), "hips"), "shin.L": ((0.105, 0.46, 0.01), (0.112, 0.1, 0.0), "leg.L"),
        "foot.L": ((0.112, 0.1, 0.0), (0.115, 0.04, 0.1), "shin.L"),
    }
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
    tufts = both(lambda s: blend(0.01, limb([(s * 0.1, 1.47, 0.06), (s * 0.118, 1.4, 0.055), (s * 0.112, 1.35, 0.06)], [0.018, 0.014, 0.004]), limb([(s * 0.05, 1.49, 0.13), (s * 0.075, 1.475, 0.128), (s * 0.095, 1.45, 0.11)], [0.015, 0.012, 0.004]), ellipsoid((s * 0.05, 1.405, -0.045), (0.066, 0.075, 0.088))))
    grain = lambda p: 0.002 * np.sin(p[..., 0] * 220 + p[..., 1] * 50)
    objs.append(part("brow", ripple(brows, grain), (-0.11, 1.46, 0.08), (0.11, 1.53, 0.19), 0.004, hm, 800))
    objs.append(part("hair", ripple(tufts, grain), (-0.16, 1.29, -0.14), (0.16, 1.54, 0.19), 0.005, hm, 1500))
    objs += gob((0, 1.288, 0.108), (0.056, 0.05, 0.045))

    # Knitted beanie with a bobble
    knit = kit.cloth("#b4532a", "#8a3a1a", 130)
    dome = carve(ellipsoid((0, 1.488, 0.008), (0.133, 0.142, 0.146)), lambda p: p[..., 1] - 1.488 - 0.12 * p[..., 2], 0.01)
    rib = lambda p: 0.003 * np.sin(np.arctan2(p[..., 0], p[..., 2]) * 30)

    def cuff(p):
        y = p[..., 1] - 1.497 - 0.12 * p[..., 2]
        k = np.sqrt((p[..., 0] / 0.133) ** 2 + ((p[..., 2] - 0.008) / 0.147) ** 2)
        return np.sqrt(((k - 1) * 0.14) ** 2 + (y * 0.55) ** 2) - 0.0165
    objs.append(part("hat", lift(0.028, ripple(blend(0.004, dome, cuff), rib)), (-0.18, 1.42, -0.19), (0.18, 1.66, 0.2), 0.0058, knit, 3600))
    pom = lambda p: 0.007 * np.sin(p[..., 0] * 170) * np.sin(p[..., 1] * 150 + 1) * np.sin(p[..., 2] * 160)
    objs.append(part("hat", lift(0.028, ripple(ellipsoid((0, 1.665, 0.0), (0.045, 0.043, 0.045)), pom)), (-0.07, 1.6, -0.07), (0.07, 1.73, 0.07), 0.0055, kit.cloth("#e0d3b0", "#c2b288", 90), 500))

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
    nose = blend(0.012, limb([(0, 1.29, 0.13), (0, 1.262, 0.175), (0, 1.264, 0.2)], [0.014, 0.022, 0.021]))
    ears = both(lambda s: ellipsoid((s * 0.112, 1.28, 0.01), (0.016, 0.032, 0.023)))
    head = blend(0.015, blend(0.03, skull, both(lambda s: ellipsoid((s * 0.076, 1.225, 0.09), (0.052, 0.044, 0.044)))), nose, ears)
    objs = [part("head", head, (-0.16, 0.99, -0.13), (0.16, 1.47, 0.25), 0.0055, sk, 2800)]
    objs += goggles(0.046, 1.308, 0.118, 0.037, lidm)
    if pearl:
        objs.append(part("lips", limb([(-0.04, 1.209, 0.126), (-0.02, 1.193, 0.141), (0, 1.189, 0.146), (0.02, 1.193, 0.141), (0.04, 1.209, 0.126)], [0.005, 0.009, 0.011, 0.009, 0.005]), (-0.05, 1.17, 0.1), (0.05, 1.23, 0.18), 0.004, flatmat("#7a3a30" if ranger else "#d2486a" if pearl else "#a5303a"), 260))
    else:
        objs.append(part("lips", limb([(-0.022, 1.185, 0.13), (0, 1.196, 0.144), (0.022, 1.185, 0.13)], [0.007, 0.012, 0.007]), (-0.05, 1.17, 0.1), (0.05, 1.23, 0.18), 0.004, flatmat("#7a3a30" if ranger else "#a5303a"), 260))
    objs += gob((0, 1.163, 0.108), (0.046, 0.044, 0.043))
    # A set of stiff silver curls
    curls = lambda p: 0.0085 * np.sin(p[..., 0] * 88) * np.sin(p[..., 1] * 92 + 1) * np.sin(p[..., 2] * 84)
    hm = hair_mat("#17100d", "#4a3023") if ranger else hair_mat("#c9c4c6", "#f6f2ee") if pearl else hair_mat("#8b8c98", "#dcdad8")
    cap_ = carve(ellipsoid((0, 1.345, -0.012), (0.134, 0.13, 0.137)), limb([(0, 1.3, 0.17), (0, 1.22, 0.1)], [0.095, 0.115]), 0.02)
    objs.append(part("hair", ripple(blend(0.02, cap_, ellipsoid((0, 1.455, -0.045), (0.075, 0.055, 0.07))), curls), (-0.17, 1.17, -0.18), (0.17, 1.54, 0.16), 0.0058, hm, 3600))
    brows = both(lambda s: limb([(s * 0.02, 1.372, 0.138), (s * 0.05, 1.388, 0.13), (s * 0.085, 1.376, 0.1)], [0.006, 0.007, 0.003]))
    objs.append(part("brow", brows, (-0.1, 1.345, 0.07), (0.1, 1.41, 0.17), 0.0036, hair_mat("#17100d", "#33211a") if ranger else hair_mat("#6b6874", "#8d8a94"), 500))
    # Winged spectacles
    specs = lambda s: blend(0.004, ring((s * 0.051, 1.306, 0.16), 0.045, 0.0052, 0.92), limb([(s * 0.088, 1.33, 0.157), (s * 0.118, 1.356, 0.142)], [0.008, 0.004]), limb([(s * 0.098, 1.32, 0.15), (s * 0.115, 1.3, 0.02)], [0.0045, 0.0035]))
    if not ranger:
        objs.append(part("specs", blend(0.003, both(specs), limb([(-0.01, 1.306, 0.165), (0.01, 1.306, 0.165)], [0.005, 0.005])), (-0.14, 1.23, 0.0), (0.14, 1.38, 0.19), 0.0034, kit.gloss("#2f8f96" if pearl else "#5b1f33", 0.3, 0.6), 1500))
    # Plum cardigan over a cream blouse, heather tweed skirt
    plum = kit.cloth("#4d6640", "#38502f", 150) if ranger else kit.cloth("#c0508a", "#9c3a6e", 150) if pearl else kit.cloth("#6d3350", "#512339", 150)
    body = blend(0.06, ellipsoid((0, 0.95, -0.005), (0.158, 0.13, 0.112)), ellipsoid((0, 0.86, 0.05), (0.158, 0.1, 0.118)), ellipsoid((0, 0.7, 0.005), (0.18, 0.14, 0.142)))
    body = blend(0.012, body, limb([(-0.1, 0.61, 0.0), (0.1, 0.61, 0.0)], [0.088, 0.088]))
    slit = lambda p: np.maximum(np.abs(p[..., 0]) - 0.012 - 0.32 * np.maximum(0, p[..., 1] - 0.88), 0.03 - p[..., 2])
    objs.append(part("hoodie", ripple(carve(body, slit, 0.008), folds(((0.4, 1, 0), 30, 0.004, 0))), (-0.25, 0.5, -0.18), (0.25, 1.1, 0.21), 0.0088, plum, 2400))
    blouse = blend(0.05, ellipsoid((0, 0.95, -0.005), (0.147, 0.123, 0.103)), ellipsoid((0, 0.86, 0.046), (0.146, 0.09, 0.11)), ellipsoid((0, 0.7, 0.005), (0.165, 0.12, 0.13)))
    objs.append(part("vest", blouse, (-0.2, 0.55, -0.16), (0.2, 1.1, 0.2), 0.011, kit.cloth("#e9dcc0", "#cfbf9f", 140), 700))
    collar = both(lambda s: limb([(s * 0.012, 1.012, 0.095), (s * 0.05, 1.05, 0.062), (s * 0.066, 1.075, -0.01)], [0.014, 0.02, 0.018]))
    objs.append(part("collar", collar, (-0.11, 0.97, -0.05), (0.11, 1.12, 0.14), 0.006, kit.cloth("#e9dcc0", "#cfbf9f", 140), 500))
    beads = None
    for i in range(13):
        a = math.radians(-78 + 13 * i)
        b = ellipsoid((math.sin(a) * 0.076, 1.055 - 0.052 * math.cos(a) ** 2, 0.012 + 0.098 * math.cos(a)), (0.0105,) * 3)
        beads = b if beads is None else (lambda p, x=beads, y=b: np.minimum(x(p), y(p)))
    if ranger:
        objs.append(part("collar", limb([(0, 1.03, 0.098), (0, 0.97, 0.125), (0, 0.9, 0.16)], [0.014, 0.017, 0.02], 0.6), (-0.04, 0.86, 0.06), (0.04, 1.06, 0.2), 0.005, kit.cloth("#8a4a24"), 300))
        objs.append(part("hoodie", ellipsoid((0.085, 0.97, 0.098), (0.024, 0.028, 0.012)), (0.04, 0.92, 0.06), (0.13, 1.02, 0.14), 0.0045, kit.gloss("#e0b04a", 0.25, 0.4), 260))
        straw = kit.cloth("#a3794a", "#83603a", 130)
        wide = lambda p: np.maximum(np.hypot(p[..., 0], p[..., 2] + 0.0) - 0.235, np.abs(p[..., 1] - 1.4 - 0.1 * p[..., 2] * 0 - 0.02 * np.cos(2 * np.arctan2(p[..., 0], p[..., 2]))) - 0.008)
        top = blend(0.02, limb([(0, 1.42, -0.005), (0, 1.5, -0.005)], [0.122, 0.1]), ellipsoid((0, 1.56, -0.005), (0.05, 0.06, 0.05)))
        dents = both(lambda s: ellipsoid((s * 0.075, 1.59, 0.06), (0.045, 0.06, 0.045)))
        objs.append(part("hat", lift(0.045, blend(0.015, wide, lambda p: np.maximum(carve(top, dents, 0.02)(p), 1.395 - p[..., 1]))), (-0.25, 1.38, -0.25), (0.25, 1.71, 0.25), 0.007, straw, 2400))
        objs.append(part("hat", lift(0.045, lambda p: np.maximum(limb([(0, 1.42, -0.005), (0, 1.5, -0.005)], [0.129, 0.107])(p), np.abs(p[..., 1] - 1.43) - 0.016)), (-0.15, 1.43, -0.15), (0.15, 1.52, 0.15), 0.0065, kit.cloth("#4a2a18"), 500))
    elif pearl:
        band = lambda p: np.maximum(ellipsoid((0, 1.35, -0.006), (0.15, 0.15, 0.158))(p), np.abs(p[..., 1] - 1.4 - 0.1 * p[..., 2]) - 0.02)
        objs.append(part("hat", band, (-0.18, 1.34, -0.19), (0.18, 1.47, 0.19), 0.006, kit.cloth("#f0c63c", "#cfa52a", 120), 1000))
        # White piping down the jacket
        objs.append(part("hoodie", limb([(0, 1.03, 0.098), (0, 0.9, 0.158), (0, 0.8, 0.165), (0, 0.6, 0.145)], [0.009] * 4), (-0.03, 0.56, 0.06), (0.03, 1.06, 0.2), 0.0048, flatmat("#f0ece0"), 300))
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
        objs.append(part("robe", skirt, (-0.26, 0.26, -0.22), (0.26, 0.72, 0.22), 0.009, tartan("tweed", "#7b6f63", "#5a4a50", "#b39a72", 0.15), 1700))
    stock = kit.cloth("#6f6244", "#544a33", 170) if ranger else kit.cloth("#c0508a", "#9c3a6e", 150) if pearl else kit.cloth("#a9826a", "#8d6a55", 200)
    wide_ = (0.092, 0.075, 0.062) if ranger or pearl else (0.07, 0.053, 0.036)
    legs = both(lambda s: limb([(s * 0.075, 0.56, 0), (s * 0.078, 0.32, 0.004), (s * 0.08, 0.09, -0.01)], wide_))
    objs.append(part("legs", legs, (-0.19, 0.03, -0.12), (0.19, 0.67, 0.12), 0.008, stock, 1100 if ranger or pearl else 900))
    shoe = both(lambda s: blend(0.018, ellipsoid((s * 0.083, 0.045, 0.045), (0.041, 0.034, 0.088)), limb([(s * 0.082, 0.065, -0.02), (s * 0.082, 0.022, -0.04)], [0.036, 0.024])))
    objs.append(part("feet", shoe, (-0.15, -0.005, -0.1), (0.15, 0.13, 0.16), 0.0062, kit.gloss("#f0ece0", 0.4, 0.2) if pearl else kit.gloss("#4a2616", 0.35, 0.5), 900))
    arms = both(lambda s: limb([(s * 0.148, 1.01, -0.01), (s * 0.215, 0.81, -0.012), (s * 0.238, 0.635, 0.015)], [0.06, 0.053, 0.046]))
    objs.append(part("sleeve", ripple(arms, folds(((0.2, 1, 0.3), 50, 0.005, 0))), (-0.31, 0.57, -0.1), (0.31, 1.09, 0.09), 0.0085, plum, 1500))
    for s in (1, -1):
        objs.append(part("hand", hand(s, (s * 0.243, 0.6, 0.02), sk, 0.92), (s * 0.243 - 0.09, 0.43, -0.07), (s * 0.243 + 0.09, 0.68, 0.13), 0.005, sk, 560))
    # The handbag of doom
    bag = blend(0.02, limb([(0.262, 0.47, -0.035), (0.262, 0.47, 0.075)], [0.045, 0.045]), limb([(0.262, 0.41, -0.055), (0.262, 0.41, 0.095)], [0.048, 0.048]))
    strap = lambda p: np.sqrt((np.sqrt((p[..., 2] - 0.02) ** 2 + ((p[..., 1] - 0.52) / 1.5) ** 2) - 0.055) ** 2 + (p[..., 0] - 0.262) ** 2) - 0.0065
    if not pearl: objs.append(part("bag", lambda p: np.minimum(bag(p), strap(p)), (0.18, 0.33, -0.13), (0.34, 0.64, 0.17), 0.0062, kit.gloss("#7a5230" if ranger else "#6e1f22", 0.35, 0.5), 1100))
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
    curls = lambda p: 0.009 * np.sin(p[..., 0] * 100) * np.sin(p[..., 1] * 95) * np.sin(p[..., 2] * 98)
    tufts = lambda p: np.minimum(both(lambda s: limb([(s * 0.108, 1.56, 0.05), (s * 0.118, 1.56, -0.03), (s * 0.1, 1.47, -0.07)], [0.028, 0.034, 0.03]))(p), ellipsoid((0, 1.505, -0.05), (0.116, 0.085, 0.085))(p))
    objs.append(part("hair", ripple(tufts, curls), (-0.17, 1.4, -0.16), (0.17, 1.62, 0.1), 0.0056, hm, 1900))
    brows = both(lambda s: limb([(s * 0.022, 1.582, 0.146), (s * 0.052, 1.592, 0.136), (s * 0.085, 1.578, 0.106)], [0.006, 0.0075, 0.0035]))
    objs.append(part("brow", brows, (-0.1, 1.55, 0.07), (0.1, 1.62, 0.18), 0.004, hm, 600))
    if guard:
        tail = limb([(0, 1.56, -0.12), (0.01, 1.58, -0.19), (0.015, 1.5, -0.235), (0.01, 1.38, -0.225), (0.0, 1.31, -0.2)], [0.03, 0.04, 0.046, 0.034, 0.008])
        objs.append(part("hair", ripple(tail, lambda p: 0.003 * np.sin(p[..., 0] * 190)), (-0.08, 1.27, -0.31), (0.09, 1.65, -0.07), 0.0055, hm, 900))
        zinc = blend(0.006, limb([(0, 1.505, 0.135), (0, 1.485, 0.184)], [0.017, 0.025]), ellipsoid((0, 1.48, 0.196), (0.034, 0.026, 0.028)))
        if not coach: objs.append(part("nose", zinc, (-0.05, 1.43, 0.11), (0.05, 1.56, 0.24), 0.0042, flatmat("#f4f1ea"), 400))
    red = kit.cloth("#2f8f96", "#226d74", 170) if coach else kit.cloth("#d9a22e", "#b98420", 170) if guard else kit.cloth("#b23a26", "#8f2c1c", 170)
    cream = kit.cloth("#f0c63c", "#cfa52a", 150) if coach else kit.cloth("#c23a26", "#9c2c1c", 150) if guard else kit.cloth("#ecdcb8", "#d3c096", 150)
    dome = carve(ellipsoid((0, 1.592, 0.01), (0.128, 0.118, 0.137)), lambda p: p[..., 1] - 1.588, 0.008)
    peak = lambda p: np.maximum(ellipsoid((0, 1.592, 0.135), (0.1, 0.075, 0.115))(p), np.abs(p[..., 1] - 1.603 + 0.22 * np.maximum(0, p[..., 2] - 0.12) + 2.2 * p[..., 0] ** 2) - 0.0065)
    objs.append(part("hat", lift(0.034, blend(0.004, dome, peak)), (-0.15, 1.54, -0.15), (0.15, 1.73, 0.27), 0.0058, red, 2400))
    objs.append(part("hat", lift(0.034, carve(ellipsoid((0, 1.65, 0.117), (0.034, 0.034, 0.022)), ellipsoid((0.016, 1.66, 0.135), (0.024, 0.024, 0.03)), 0.002)), (-0.05, 1.6, 0.08), (0.05, 1.7, 0.16), 0.0036, cream, 500))
    body = blend(0.05, ellipsoid((0, 1.13, -0.005), (0.145, 0.14, 0.095)), ellipsoid((0, 0.95, 0.0), (0.128, 0.16, 0.098)), both(lambda s: limb([(s * 0.05, 1.235, -0.02), (s * 0.135, 1.19, -0.01)], [0.045, 0.054])))
    body = blend(0.012, body, limb([(-0.072, 0.845, 0.0), (0.072, 0.845, 0.0)], [0.092, 0.092]))
    n = kit.Nodes("jacket")
    c = n.ramp(n.noise(170, 2), [(0.3, lin("#226d74" if coach else "#8f2c1c")), (0.7, lin("#2f8f96" if coach else "#c8402a" if guard else "#b23a26"))])
    c = n.mix(c, lin("#f0d68c" if guard else "#ecdcb8"), spot_mask(n, (0.07, 1.12, 0.1), 0.036, 0.9))
    objs.append(part("hoodie", ripple(body, folds(((0.4, 1, 0), 32, 0.0055, 0))), (-0.22, 0.72, -0.15), (0.22, 1.31, 0.15), 0.0088, n.done(c, 0.8), 2000))
    objs.append(part("collar", limb([(-0.062, 1.24, 0.055), (-0.075, 1.27, -0.03), (0, 1.265, -0.08), (0.075, 1.27, -0.03), (0.062, 1.24, 0.055)], [0.019, 0.026, 0.028, 0.026, 0.019]), (-0.12, 1.2, -0.13), (0.12, 1.32, 0.1), 0.007, cream, 600))
    objs.append(part("hoodie", limb([(0, 1.215, 0.092), (0, 1.1, 0.099), (0, 0.95, 0.103), (0, 0.82, 0.083)], [0.006] * 4), (-0.02, 0.78, 0.06), (0.02, 1.25, 0.13), 0.0045, cream, 260))
    arms = both(lambda s: limb([(s * 0.143, 1.18, -0.01), (s * 0.2, 0.94, -0.015), (s * 0.218, 0.73, 0.015)], [0.054, 0.045, 0.043]))
    objs.append(part("sleeve", ripple(arms, folds(((0.2, 1, 0.3), 52, 0.006, 0))), (-0.29, 0.65, -0.1), (0.29, 1.26, 0.09), 0.0085, red, 1700))
    objs.append(part("sleeve", both(lambda s: limb([(s * 0.218, 0.73, 0.014), (s * 0.221, 0.7, 0.018)], [0.045, 0.042])), (-0.29, 0.64, -0.05), (0.29, 0.79, 0.09), 0.0075, cream, 500))
    for s in (1, -1):
        objs.append(part("hand", hand(s, (s * 0.223, 0.675, 0.02), sk, 1.0), (s * 0.223 - 0.09, 0.49, -0.07), (s * 0.223 + 0.09, 0.77, 0.13), 0.005, sk, 560))
    khaki = skin(face, "#7a2f22", []) if guard else kit.cloth("#7a6a48", "#5f5236", 200)
    if guard:
        shorts = both(lambda s: blend(0.04, limb([(s * 0.07, 0.8, 0), (s * 0.082, 0.55, 0.005)], [0.086, 0.087]), ellipsoid((s * 0.038, 0.79, 0), (0.095, 0.055, 0.09))))
        objs.append(part("legs", ripple(lambda p: np.maximum(shorts(p), 0.52 - p[..., 1]), folds(((0.15, 1, 0.3), 42, 0.005, 0))), (-0.2, 0.46, -0.13), (0.2, 0.92, 0.13), 0.009, kit.cloth("#2b3a44", "#1e2a32", 170) if coach else red, 1100))
        lace = both(lambda s: limb([(s * 0.07, 1.25, 0.03), (s * 0.045, 1.14, 0.1), (0, 1.02, 0.107)], [0.004] * 3))
        objs.append(part("hoodie", lace, (-0.1, 0.99, 0.0), (0.1, 1.29, 0.14), 0.0042, flatmat("#f0e6cc"), 420))
        objs.append(part("hoodie", blend(0.006, ellipsoid((0, 1.0, 0.115), (0.022, 0.022, 0.014)), limb([(0.01, 1.012, 0.115), (0.036, 1.014, 0.115)], [0.009, 0.008])), (-0.04, 0.96, 0.08), (0.06, 1.05, 0.15), 0.004, kit.gloss("#e8963a", 0.2), 260))
    legs = both(lambda s: blend(0.04, limb([(s * 0.07, 0.8, 0), (s * 0.078, 0.46, 0.008), (s * 0.08, 0.1, -0.008)], [0.078, 0.057, 0.052]), ellipsoid((s * 0.038, 0.79, 0), (0.09, 0.05, 0.085))))
    objs.append(part("legs", ripple(legs, folds(((0.15, 1, 0.3), 42, 0.005, 0))), (-0.19, 0.02, -0.13), (0.19, 0.92, 0.13), 0.009, khaki, 1800))
    shoe = both(lambda s: blend(0.025, ellipsoid((s * 0.084, 0.055, 0.04), (0.046, 0.042, 0.12)), ellipsoid((s * 0.082, 0.085, -0.02), (0.045, 0.045, 0.055))))
    objs.append(part("feet", shoe, (-0.16, 0.0, -0.11), (0.16, 0.15, 0.19), 0.0068, kit.cloth("#d8d2c4", "#bcb4a2", 180), 900))
    sole = both(lambda s: lambda p: np.maximum(ellipsoid((s * 0.084, 0.03, 0.038), (0.054, 0.09, 0.132))(p), np.abs(p[..., 1] - 0.016) - 0.017))
    objs.append(part("feet", sole, (-0.17, -0.01, -0.12), (0.17, 0.05, 0.2), 0.0068, kit.gloss("#a53522", 0.6, 0.3), 420))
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
    hm = hair_mat("#1c110c", "#47301f")
    beard = carve(blend(0.02, ellipsoid((0, 1.645, 0.085), (0.105, 0.066, 0.085)), both(lambda s: limb([(s * 0.11, 1.76, 0.03), (s * 0.108, 1.68, 0.055)], [0.018, 0.034]))), ellipsoid((0, 1.672, 0.16), (0.05, 0.013, 0.05)), 0.008)
    objs.append(part("hair", ripple(beard, lambda p: 0.003 * np.sin(p[..., 0] * 170 + p[..., 1] * 60)), (-0.16, 1.54, -0.03), (0.16, 1.81, 0.2), 0.0055, hm, 2200))
    crop = carve(ellipsoid((0, 1.815, 0.012), (0.118, 0.115, 0.134)), limb([(0, 1.77, 0.18), (0, 1.66, 0.05)], [0.088, 0.16]), 0.015)
    objs.append(part("hair", blend(0.015, crop, limb([(0, 1.92, 0.07), (0, 1.94, -0.02), (0, 1.88, -0.11)], [0.022, 0.028, 0.022])), (-0.15, 1.7, -0.17), (0.15, 1.99, 0.18), 0.0058, hm, 1700))
    objs.append(part("brow", both(lambda s: limb([(s * 0.014, 1.85, 0.15), (s * 0.048, 1.862, 0.142), (s * 0.085, 1.846, 0.112)], [0.009, 0.011, 0.005])), (-0.11, 1.81, 0.08), (0.11, 1.89, 0.19), 0.004, hm, 600))
    # Chest like a sofa, waist like a teacup
    torso = blend(0.05, both(lambda s: ellipsoid((s * 0.115, 1.33, 0.055), (0.15, 0.115, 0.125))), ellipsoid((0, 1.3, -0.03), (0.28, 0.2, 0.15)), ellipsoid((0, 1.06, 0.0), (0.165, 0.2, 0.118)),
                  both(lambda s: limb([(s * 0.06, 1.52, -0.04), (s * 0.24, 1.42, -0.02)], [0.07, 0.09])))
    objs.append(part("vest", torso, (-0.4, 0.82, -0.24), (0.4, 1.62, 0.24), 0.0105, sk, 1900))

    def stringer(p):
        x, y = np.abs(p[..., 0]), p[..., 1]
        d = torso(p) - 0.011
        strap = np.where(y > 1.24, x - 0.115 - 0.5 * np.maximum(0, 1.3 - y), -1)
        neck = np.where(x < 0.075, y - 1.3 - 0.4 * x, -1)
        return np.maximum(np.maximum(d, strap), neck)
    n = kit.Nodes("stringer")
    c = n.ramp(n.noise(170, 2), [(0.3, lin("#3f5a34")), (0.7, lin("#5a7d48"))])
    objs.append(part("hoodie", ripple(stringer, folds(((0.3, 1, 0), 30, 0.003, 0))), (-0.4, 0.82, -0.25), (0.4, 1.62, 0.25), 0.0095, n.done(c, 0.9), 1700))
    arms = both(lambda s: blend(0.03, ellipsoid((s * 0.325, 1.385, -0.01), (0.115, 0.115, 0.112)), limb([(s * 0.34, 1.36, -0.01), (s * 0.4, 1.14, 0.0), (s * 0.43, 0.93, 0.03)], [0.095, 0.082, 0.06]),
                                ellipsoid((s * 0.375, 1.22, 0.02), (0.096, 0.11, 0.1)), ellipsoid((s * 0.415, 1.06, 0.012), (0.074, 0.1, 0.074))))
    objs.append(part("sleeve", arms, (-0.54, 0.84, -0.16), (0.54, 1.54, 0.16), 0.0095, sk, 2300))
    objs.append(part("sleeve", lambda p: np.maximum(both(lambda s: limb([(s * 0.42, 1.0, 0.02), (s * 0.432, 0.9, 0.032)], [0.078, 0.07]))(p), np.abs(p[..., 1] - 0.945) - 0.028), (-0.54, 0.88, -0.08), (0.54, 1.01, 0.13), 0.008, flatmat("#d8452f"), 420))
    for s in (1, -1):
        objs.append(part("hand", hand(s, (s * 0.437, 0.885, 0.035), sk, 1.3), (s * 0.437 - 0.12, 0.64, -0.09), (s * 0.437 + 0.12, 1.0, 0.18), 0.0058, sk, 640))
    # A belt, tight shorts, and the legs of a much smaller man
    objs.append(part("belt", lambda p: np.maximum(torso(p) - 0.021, np.abs(p[..., 1] - 0.93) - 0.045), (-0.25, 0.86, -0.2), (0.25, 1.0, 0.2), 0.0085, kit.gloss("#7a4a28", 0.45, 0.4), 700))
    shorts = both(lambda s: blend(0.04, limb([(s * 0.08, 0.84, 0), (s * 0.092, 0.6, 0.005)], [0.094, 0.082]), ellipsoid((s * 0.045, 0.83, 0), (0.115, 0.07, 0.1))))
    objs.append(part("legs", ripple(lambda p: np.maximum(shorts(p), 0.57 - p[..., 1]), folds(((0.15, 1, 0.3), 42, 0.004, 0))), (-0.22, 0.5, -0.14), (0.22, 0.96, 0.14), 0.009, kit.cloth("#33373a", "#232628", 170), 1100))
    legs = both(lambda s: limb([(s * 0.088, 0.66, 0), (s * 0.09, 0.46, 0.008), (s * 0.092, 0.28, -0.012), (s * 0.092, 0.09, -0.008)], [0.058, 0.043, 0.046, 0.034]))
    objs.append(part("legs", legs, (-0.18, 0.02, -0.1), (0.18, 0.74, 0.1), 0.008, sk, 900))
    shoe = both(lambda s: blend(0.025, ellipsoid((s * 0.095, 0.058, 0.045), (0.052, 0.046, 0.128)), limb([(s * 0.093, 0.15, -0.012), (s * 0.093, 0.07, -0.02)], [0.05, 0.052])))
    objs.append(part("feet", shoe, (-0.18, 0.0, -0.12), (0.18, 0.22, 0.2), 0.007, kit.gloss("#d8452f", 0.4, 0.2), 900))
    sole = both(lambda s: lambda p: np.maximum(ellipsoid((s * 0.095, 0.03, 0.042), (0.06, 0.09, 0.142))(p), np.abs(p[..., 1] - 0.016) - 0.017))
    objs.append(part("feet", sole, (-0.18, -0.01, -0.13), (0.18, 0.05, 0.21), 0.0068, kit.gloss("#efe8d8", 0.6, 0.2), 420))
    bones = {
        "hips": ((0, 0.84, 0), (0, 1.0, 0), None), "chest": ((0, 1.0, 0), (0, 1.5, 0), "hips"), "head": ((0, 1.58, 0.0), (0, 1.94, 0.0), "chest"),
        "brow": ((0, 1.855, 0.14), (0, 1.895, 0.14), "head"),
        "arm.L": ((0.31, 1.39, -0.01), (0.4, 1.14, 0.0), "chest"), "fore.L": ((0.4, 1.14, 0.0), (0.445, 0.75, 0.04), "arm.L"),
        "leg.L": ((0.082, 0.84, 0), (0.09, 0.46, 0.008), "hips"), "shin.L": ((0.09, 0.46, 0.008), (0.092, 0.1, 0.0), "leg.L"),
        "foot.L": ((0.092, 0.1, 0.0), (0.095, 0.04, 0.1), "shin.L"),
    }
    return objs, bones


def gull():
    """Chips: has eaten better sandwiches than you."""
    white, grey = "#eee9dc", "#8d98a3"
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
    wings = both(lambda s: blend(0.02, ellipsoid((s * 0.103, 0.315, 0.0), (0.026, 0.07, 0.125)), limb([(s * 0.108, 0.32, 0.04), (s * 0.106, 0.28, -0.14), (s * 0.07, 0.24, -0.36)], [0.032, 0.036, 0.008])))
    objs.append(part("wing", ripple(wings, lambda p: 0.0025 * np.sin(p[..., 1] * 170 + p[..., 2] * 60)), (-0.16, 0.19, -0.39), (0.16, 0.41, 0.15), 0.0066, slate, 2400))
    skull = blend(0.025, ellipsoid((0, 0.49, 0.165), (0.07, 0.066, 0.078)), ellipsoid((0, 0.47, 0.205), (0.045, 0.04, 0.05)), limb([(0, 0.42, 0.145), (0, 0.46, 0.155)], [0.055, 0.056]))
    objs.append(part("cathead", ripple(skull, ruff), (-0.1, 0.36, 0.06), (0.1, 0.58, 0.28), 0.0052, down, 1800))
    objs += eyes((0, 0.48, 0.15), 0.042, 0.022, 0.052, 0.021, "#e8c23a", flatmat("#d9d2c2"), 0.3)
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
    fur = n.done(c, 0.95)
    fuzz = lambda p: 0.0022 * np.sin(p[..., 0] * 190 + p[..., 1] * 60) * np.sin(p[..., 2] * 170 + p[..., 1] * 90)
    trunk = blend(0.05, limb([(0, 0.25, -0.17), (0, 0.245, 0.0), (0, 0.258, 0.14)], [0.1, 0.104, 0.086]), ellipsoid((0, 0.2, -0.03), (0.1, 0.085, 0.15)), limb([(0, 0.27, 0.15), (0, 0.35, 0.215)], [0.074, 0.066]))
    fore = both(lambda s: blend(0.015, limb([(s * 0.05, 0.21, 0.13), (s * 0.052, 0.1, 0.135), (s * 0.052, 0.03, 0.14)], [0.046, 0.031, 0.027]), ellipsoid((s * 0.052, 0.025, 0.158), (0.031, 0.025, 0.041))))
    hind = both(lambda s: blend(0.015, limb([(s * 0.057, 0.215, -0.16), (s * 0.066, 0.11, -0.185), (s * 0.06, 0.03, -0.19)], [0.066, 0.036, 0.027]), ellipsoid((s * 0.06, 0.025, -0.168), (0.031, 0.025, 0.043))))
    tail = limb([(0, 0.285, -0.25), (0, 0.4, -0.335), (0, 0.55, -0.35), (0, 0.65, -0.295)], [0.036, 0.052, 0.054, 0.026] if raccoon else [0.031, 0.029, 0.028, 0.021])
    objs = [part("fur", ripple(blend(0.028, trunk, fore, hind, tail), fuzz), (-0.17, -0.01, -0.42), (0.17, 0.7, 0.31), 0.0068, fur, 5200)]
    skull = blend(0.03, ellipsoid((0, 0.378, 0.235), (0.103, 0.088, 0.086)), both(lambda s: ellipsoid((s * 0.036, 0.338, 0.3), (0.042, 0.032, 0.034))), ellipsoid((0, 0.315, 0.29), (0.03, 0.022, 0.028)))
    ears = both(lambda s: carve(limb([(s * 0.058, 0.43, 0.228), (s * 0.084, 0.49 if raccoon else 0.515, 0.22)], [0.042, 0.026 if raccoon else 0.007]), ellipsoid((s * 0.071, 0.462, 0.265), (0.02, 0.036, 0.022)), 0.006))
    sockets = both(lambda s: ellipsoid((s * 0.045, 0.392, 0.312), (0.026, 0.024, 0.018)))
    objs.append(part("cathead", ripple(blend(0.012, carve(skull, sockets, 0.01), ears), fuzz), (-0.14, 0.26, 0.12), (0.14, 0.55, 0.36), 0.0052, fur, 3200))
    objs += eyes((0, 0.37, 0.2), 0.044, 0.022, 0.085, 0.027, "#6b4a22" if raccoon else "#a9b83a", flatmat("#2a2422" if raccoon else "#c47a34"), 0.25)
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
        objs.append(part("band", band, (-0.1, 0.2, 0.08), (0.1, 0.4, 0.29), 0.0052, kit.cloth("#2f6f7a", "#235761", 150), 700))
        objs.append(part("band", ellipsoid((0, 0.238, 0.248), (0.016, 0.016, 0.016)), (-0.03, 0.21, 0.22), (0.03, 0.27, 0.28), 0.004, kit.gloss("#d9a441", 0.25, 0.8), 160))
    bones = {
        "hips": ((0, 0.25, -0.16), (0, 0.25, -0.02), None), "chest": ((0, 0.25, 0.0), (0, 0.26, 0.15), "hips"), "head": ((0, 0.31, 0.18), (0, 0.4, 0.25), "chest"),
        "tail": ((0, 0.285, -0.25), (0, 0.4, -0.335), "hips"), "tip": ((0, 0.42, -0.34), (0, 0.65, -0.3), "tail"),
        "front.L": ((0.05, 0.19, 0.13), (0.052, 0.03, 0.145), "chest"), "back.L": ((0.057, 0.19, -0.165), (0.06, 0.03, -0.185), "hips"),
    }
    return objs, bones


# --- Rig and paint-down ----------------------------------------------------

RIGID = {"eyelid": "head", "lips": "head", "specs": "head", "nose": "head", "cathead": "head", "whiskers": "head", "band": "head", "brow": "brow", "tache": "tache", "mouth": "head", "shut": "head", "eye": "head", "lid": "head", "hair": "head", "head": "head", "hat": "head"}
ALLOWED = {"wing": ("wing",), "shank": ("leg",), "bag": ("fore",), "fur": ("hips", "chest", "tail", "tip", "front", "back"), "sleeve": ("arm", "fore", "chest"), "hand": ("fore",), "feet": ("foot",), "legs": ("leg", "shin", "hips"),
           "vest": ("hips", "chest"), "hoodie": ("hips", "chest"), "hood": ("chest",), "collar": ("chest",), "belt": ("hips",), "robe": ("hips", "chest", "leg")}


def caricature(name, objs, bones):
    """Shortens the legs and enlarges hands and feet, after painting, so the
    sculpting above can stay in lifelike measures."""
    leg, big_hand, big_foot = SHAPES.get(name, (0.75, 1.3, 1.3))
    ankle, hip = 0.13, bones["hips"][0][1]
    drop = (hip - ankle) * (1 - leg)

    def fold(y):
        return np.where(y > hip, y - drop, np.where(y > ankle, ankle + (y - ankle) * leg, y))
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
            else:
                v[:] = wrist + (v - wrist) * 1.3 - np.array((0, 0, 0.05))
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
    for s in EYES:
        EYES[s] = (EYES[s][0], EYES[s][1] - drop, EYES[s][2])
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
                jaw = t * np.clip((lip - v[:, 2]) / 0.035, 0, 1) * np.clip((-v[:, 1] - 0.01) / 0.07, 0, 1) * np.clip((v[:, 2] - chin + 0.07) / 0.05, 0, 1)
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
            groups[names.index(bone)].add(list(range(len(v))), 1.0, "REPLACE")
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
        if ob.name.split(".")[0] in ("shut", "mouth", "eyelid"):
            ob.visible_diffuse = False  # not always there, so they cast no shade
    bake.unwrap(objs, lambda ob: 2.2 if ob.name.split(".")[0] in RIGID else 1.0, 0.004)
    color = bake.bake(objs, size, "DIFFUSE", {"COLOR"}, 8)
    light = bake.denoise(bake.bake(objs, size, "DIFFUSE", {"DIRECT", "INDIRECT"}, 32), size)
    # Smooth over hairline shadows, which look like scars once on a face.
    from scipy.ndimage import grey_closing
    light = grey_closing(light, size=(size // 85, size // 85, 1))
    x = color * (0.25 + 0.75 * np.clip(light, 0, 1.0))
    srgb = np.where(x <= 0.0031308, x * 12.92, 1.055 * np.maximum(x, 1e-6) ** (1 / 2.4) - 0.055)
    os.makedirs(OUT, exist_ok=True)
    kit.Image.fromarray((np.clip(srgb, 0, 1)[::-1] * 255 + 0.5).astype(np.uint8)).save(os.path.join(OUT, name + ".webp"), quality=90, method=6)
    # Skin gets its own surface so pranks can tint it without staining clothes.
    if name not in ("cat", "gull"):
        bones = caricature(name, objs, bones)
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
                   "gymbaz": lambda: baz(gym=True), "pearl": lambda: landlady(pearl=True), "coach": lambda: driver(coach=True), "tiny": tiny}[who]()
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
        for i, (dist, y, fov, ang) in enumerate({"cat": ((2.0, 0.32, 28, 1.0), (1.2, 0.36, 22, 0.45)), "raccoon": ((2.0, 0.32, 28, 1.0), (1.2, 0.36, 22, 0.45)), "gull": ((1.6, 0.27, 26, 1.0), (1.0, 0.42, 22, 0.5))}.get(who, ((4.2, 0.95, 28, 0.55), (1.9, {"baz": 1.52, "beachbaz": 1.6, "campbaz": 1.55, "gymbaz": 1.55, "tiny": 1.72, "pearl": 1.3, "coach": 1.5, "ranger": 1.35, "lifeguard": 1.5, "landlady": 1.28, "driver": 1.5}.get(who, 1.4), 18, 0.45)))):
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
