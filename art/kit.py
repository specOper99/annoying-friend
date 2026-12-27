"""Modelling and material helpers for building the game's art in Blender.

Everything is written in the game's axes: x right, y up, z towards the viewer.
Meshes carry world positions, so materials can use position as their mapping.
"""
import math
import random

import bpy  # first: it provides the next one
import bmesh
import numpy as np
from mathutils import Euler, Vector
from PIL import Image, ImageDraw, ImageFilter

rng = random.Random(7)
_mats = {}
origin = [0.0, 0.0, 0.0]
group = "static"
room = "shell"


def begin(new_room, new_group="static", at=(0, 0, 0)):
    """Parts made after this belong to a room and group, placed around `at`."""
    global room, group
    room, group = new_room, new_group
    origin[:] = at


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _mats.clear()


# --- Geometry --------------------------------------------------------------

def _rot(points, rot, pivot=(0, 0, 0)):
    if not any(rot):
        return points
    e = Euler(rot, "XYZ").to_matrix()
    c = Vector(pivot)
    return [tuple(e @ (Vector(p) - c) + c) for p in points]


def mesh(points, faces, mat, at=(0, 0, 0), rot=(0, 0, 0), smooth=True, bevel=0.0, segs=2, closed=True):
    pts = _rot(points, rot)
    pts = [(p[0] + at[0] + origin[0], p[1] + at[1] + origin[1], p[2] + at[2] + origin[2]) for p in pts]
    me = bpy.data.meshes.new("part")
    me.from_pydata([(x, -z, y) for x, y, z in pts], [], faces)
    if closed:
        # Solid shapes always face outwards, however their points were listed.
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(me)
        bm.free()
    me.update()
    ob = bpy.data.objects.new("part", me)
    bpy.context.scene.collection.objects.link(ob)
    me.materials.append(mat)
    ob["room"], ob["group"] = room, group
    if bevel > 0:
        m = ob.modifiers.new("b", "BEVEL")
        m.width, m.segments, m.limit_method, m.harden_normals = bevel, segs, "ANGLE", True
    if smooth:
        me.shade_smooth()
        if bevel == 0:
            me.set_sharp_from_angle(angle=math.radians(50))
    ob["rnd"] = rng.random()
    return ob


def box(size, at, mat, bevel=0.012, rot=(0, 0, 0), segs=2):
    x, y, z = (s / 2 for s in size)
    v = [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (0, 4, 7, 3)]
    # Swapping y and z above keeps handedness, so faces stay outward.
    return mesh(v, f, mat, at, rot, bevel=min(bevel, 0.45 * min(size)), segs=segs)


def lathe(profile, at, mat, seg=24, rot=(0, 0, 0), squash=1.0, flute=0.0, flutes=12):
    """Spins (radius, height) points, listed from the bottom up."""
    v, f = [], []
    for r, y in profile:
        for i in range(seg):
            a = math.tau * i / seg
            k = r * (1 + flute * math.cos(a * flutes))
            v.append((k * math.cos(a), y, k * math.sin(a) * squash))
    n = len(profile)
    for j in range(n - 1):
        for i in range(seg):
            a, b = j * seg + i, j * seg + (i + 1) % seg
            f.append((a, a + seg, b + seg, b))
    f.append(tuple(range(seg)))
    f.append(tuple(reversed(range((n - 1) * seg, n * seg))))
    return mesh(v, f, mat, at, rot)


def rod(a, b, r, mat, seg=10):
    return pipe([a, b], r, mat, seg)


def pipe(points, r, mat, seg=10):
    """A round bar through a list of points. r may be a list, one per point."""
    pts = [Vector(p) for p in points]
    rs = r if isinstance(r, (list, tuple)) else [r] * len(pts)
    v, f = [], []
    up = None
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        if up is None:
            up = d.orthogonal().normalized()
        side = d.cross(up).normalized()
        up = side.cross(d).normalized()
        for k in range(seg):
            a = math.tau * k / seg
            v.append(tuple(p + (up * math.cos(a) + side * math.sin(a)) * rs[i]))
    for j in range(len(pts) - 1):
        for i in range(seg):
            a, b = j * seg + i, j * seg + (i + 1) % seg
            f.append((a, b, b + seg, a + seg))
    f.append(tuple(reversed(range(seg))))
    f.append(tuple(range((len(pts) - 1) * seg, len(pts) * seg)))
    return mesh(v, f, mat)


def pillow(size, at, mat, rot=(0, 0, 0), square=0.35, n=18, lump=0.0, pinch=0.0):
    """A soft stuffed shape: 1.0 is an ellipsoid, towards 0 is boxier."""
    v, f = [], []
    pw = lambda t, e: math.copysign(abs(t) ** e, t)
    seed = rng.random() * 10
    for j in range(n + 1):
        p = -math.pi / 2 + math.pi * j / n
        for i in range(2 * n):
            t = math.tau * i / (2 * n)
            x, y, z = pw(math.cos(p), square) * pw(math.cos(t), square), pw(math.sin(p), min(1, square * 1.6)), pw(math.cos(p), square) * pw(math.sin(t), square)
            k = 1 + lump * math.sin(3.1 * x + seed) * math.cos(2.7 * z + seed * 2) + lump * 0.5 * math.sin(7 * x + 5 * z + seed)
            y *= 1 - pinch * (abs(x) ** 4 + abs(z) ** 4) / 2
            v.append((x * size[0] / 2 * (1 + 0.3 * (k - 1)), y * size[1] / 2 * k, z * size[2] / 2))
    w = 2 * n
    for j in range(n):
        for i in range(w):
            a, b = j * w + i, j * w + (i + 1) % w
            f.append((a, a + w, b + w, b))
    return mesh(v, f, mat, at, rot)


def sheet(fn, nu, nv, mat, at=(0, 0, 0), rot=(0, 0, 0), thick=0.0):
    """Cloth: fn(u, v) in 0..1 gives a point. Its front faces the viewer when u
    runs right and v runs up."""
    v = [fn(i / nu, j / nv) for j in range(nv + 1) for i in range(nu + 1)]
    w = nu + 1
    f = [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(nv) for i in range(nu)]
    ob = mesh(v, f, mat, at, rot, closed=False)
    if thick:
        m = ob.modifiers.new("s", "SOLIDIFY")
        m.thickness = thick
    return ob


def prism(outline, depth, at, mat, bevel=0.008, rot=(0, 0, 0)):
    """Extrudes an (x, y) outline, listed anticlockwise, along z."""
    n = len(outline)
    v = [(x, y, depth / 2) for x, y in outline] + [(x, y, -depth / 2) for x, y in outline]
    f = [tuple(range(n)), tuple(reversed(range(n, 2 * n)))]
    f += [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
    return mesh(v, f, mat, at, rot, bevel=bevel)


# --- Materials -------------------------------------------------------------

def lin(c):
    if isinstance(c, str):
        c = c.lstrip("#")
        c = [int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c) + (1.0,)


class Nodes:
    def __init__(self, name):
        self.mat = bpy.data.materials.new(name)
        self.mat.use_nodes = True
        self.tree = self.mat.node_tree
        self.bsdf = self.tree.nodes["Principled BSDF"]
        geo = self.new("ShaderNodeNewGeometry")
        self.pos = geo.outputs["Position"]
        attr = self.new("ShaderNodeAttribute", attribute_name="rnd")
        self.rnd = attr.outputs["Fac"]

    def new(self, kind, **kw):
        n = self.tree.nodes.new(kind)
        for k, v in kw.items():
            setattr(n, k, v)
        return n

    def link(self, a, b):
        self.tree.links.new(a, b)

    def noise(self, scale, detail=4, stretch=(1, 1, 1), rough=0.55, shift=True):
        m = self.new("ShaderNodeMapping")
        m.inputs["Scale"].default_value = stretch
        self.link(self.pos, m.inputs["Vector"])
        if shift:
            mul = self.new("ShaderNodeVectorMath", operation="SCALE")
            mul.inputs[0].default_value = (13.7, 7.3, 19.1)
            self.link(self.rnd, mul.inputs["Scale"])
            self.link(mul.outputs[0], m.inputs["Location"])
        n = self.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = scale
        n.inputs["Detail"].default_value = detail
        n.inputs["Roughness"].default_value = rough
        self.link(m.outputs[0], n.inputs["Vector"])
        return n.outputs["Fac"]

    def ramp(self, fac, stops):
        r = self.new("ShaderNodeValToRGB")
        while len(r.color_ramp.elements) < len(stops):
            r.color_ramp.elements.new(0.5)
        for e, (p, c) in zip(r.color_ramp.elements, stops):
            e.position, e.color = p, c if len(c) == 4 else lin(c)
        self.link(fac, r.inputs[0])
        return r.outputs[0]

    def mix(self, a, b, fac, mode="MIX"):
        m = self.new("ShaderNodeMix", data_type="RGBA", blend_type=mode)
        for sock, val in ((m.inputs[0], fac), (m.inputs[6], a), (m.inputs[7], b)):
            if isinstance(val, bpy.types.NodeSocket):
                self.link(val, sock)
            else:
                sock.default_value = val
        return m.outputs[2]

    def bump(self, height, strength=0.3, distance=0.01):
        b = self.new("ShaderNodeBump")
        b.inputs["Strength"].default_value = strength
        b.inputs["Distance"].default_value = distance
        self.link(height, b.inputs["Height"])
        self.link(b.outputs[0], self.bsdf.inputs["Normal"])

    def grime(self, color, amount=0.25, scale=1.3):
        dark = self.ramp(self.noise(scale, 6, shift=False), [(0.3, (1 - amount,) * 3 + (1,)), (0.65, (1, 1, 1, 1))])
        return self.mix(color, dark, 1.0, "MULTIPLY")

    def done(self, color, rough=0.6, metal=0.0, spec=0.4):
        s = self.bsdf.inputs
        if isinstance(color, bpy.types.NodeSocket):
            self.link(color, s["Base Color"])
        else:
            s["Base Color"].default_value = color
        s["Roughness"].default_value = rough
        s["Metallic"].default_value = metal
        s["Specular IOR Level"].default_value = spec
        return self.mat


def _cached(fn):
    def wrap(*a, **k):
        key = fn.__name__ + repr(a) + repr(sorted(k.items()))
        if key not in _mats:
            _mats[key] = fn(*a, **k)
        return _mats[key]
    return wrap


@_cached
def paint(color, rough=0.55, wear=0.18, bump=0.08):
    n = Nodes("paint")
    c = n.grime(lin(color), wear, 2.2)
    n.bump(n.noise(60, 3), bump, 0.004)
    return n.done(c, rough)


@_cached
def wood(light, dark, axis="x", rough=0.45, scale=1.0):
    n = Nodes("wood")
    st = {"x": (0.09, 1, 1), "y": (1, 1, 0.09), "z": (1, 0.09, 1)}[axis]
    fine = n.noise(42 * scale, 5, st, 0.65)
    broad = n.noise(7 * scale, 3, st, 0.5)
    c = n.ramp(broad, [(0.3, lin(dark)), (0.5, lin(light)), (0.62, lin(light)), (0.75, lin(dark))])
    c = n.mix(c, n.ramp(fine, [(0.35, (0.45, 0.4, 0.36, 1)), (0.6, (1, 1, 1, 1))]), 0.75, "MULTIPLY")
    tone = n.ramp(n.rnd, [(0, (0.78, 0.76, 0.74, 1)), (1, (1.0, 1.0, 1.0, 1))])
    n.bump(fine, 0.18, 0.003)
    return n.done(n.mix(c, tone, 1.0, "MULTIPLY"), rough)


@_cached
def cloth(color, second=None, weave=220, rough=0.95, fuzz=0.35):
    n = Nodes("cloth")
    c = n.ramp(n.noise(9, 5), [(0.3, lin(second or color)), (0.7, lin(color))])
    fine = n.noise(weave, 2)
    c = n.mix(c, n.ramp(fine, [(0.3, (1 - fuzz,) * 3 + (1,)), (0.7, (1, 1, 1, 1))]), 1.0, "MULTIPLY")
    n.bump(fine, 0.35, 0.004)
    n.bsdf.inputs["Sheen Weight"].default_value = 0.25
    return n.done(c, rough, spec=0.15)


@_cached
def metal(color="#c9c4bb", rough=0.28):
    n = Nodes("metal")
    return n.done(n.grime(lin(color), 0.3, 5), rough, 0.85, 0.5)


@_cached
def gloss(color, rough=0.15, wear=0.08):
    """Enamel, ceramic, plastic."""
    n = Nodes("gloss")
    return n.done(n.grime(lin(color), wear, 3), rough, 0.0, 0.5)


@_cached
def glow(color, power=3.0):
    n = Nodes("glow")
    n.bsdf.inputs["Emission Color"].default_value = lin(color)
    n.bsdf.inputs["Emission Strength"].default_value = power
    return n.done(lin(color), 0.6)


@_cached
def leaf(color, second):
    n = Nodes("leaf")
    return n.done(n.ramp(n.noise(5, 4), [(0.35, lin(second)), (0.65, lin(color))]), 0.45)


def printed(name, image, size, rough=0.7, wear=0.18, bump=0.0, shift=(0, 0)):
    """A repeating picture projected along the axes. `size` is metres per repeat."""
    if name in _mats:
        return _mats[name]
    n = Nodes(name)
    w, h = image.size
    data = np.ones((h, w, 4), np.float32)
    data[..., :3] = np.asarray(image.convert("RGB"), np.float32)[::-1] / 255
    im = bpy.data.images.new(name, w, h)
    im.pixels.foreach_set(data.ravel())
    im.pack()
    m = n.new("ShaderNodeMapping")
    m.inputs["Scale"].default_value = (1 / size[0], 1 / size[0], 1 / size[1])
    m.inputs["Location"].default_value = (shift[0], shift[0], shift[1])
    n.link(n.pos, m.inputs["Vector"])
    t = n.new("ShaderNodeTexImage", image=im, projection="BOX", projection_blend=0.0)
    n.link(m.outputs[0], t.inputs["Vector"])
    if bump:
        n.bump(t.outputs[0], bump, 0.006)
    _mats[name] = n.done(n.grime(t.outputs[0], wear, 1.1), rough)
    return _mats[name]


def flat(name, image, rough=0.5, power=0.0):
    """A picture filling one front-facing panel; use with panel()."""
    n = Nodes(name)
    w, h = image.size
    data = np.ones((h, w, 4), np.float32)
    data[..., :3] = np.asarray(image.convert("RGB"), np.float32)[::-1] / 255
    im = bpy.data.images.new(name, w, h)
    im.pixels.foreach_set(data.ravel())
    im.pack()
    uv = n.new("ShaderNodeUVMap", uv_map="pic")
    t = n.new("ShaderNodeTexImage", image=im, extension="EXTEND")
    n.link(uv.outputs[0], t.inputs["Vector"])
    if power:
        n.link(t.outputs[0], n.bsdf.inputs["Emission Color"])
        n.bsdf.inputs["Emission Strength"].default_value = power
    return n.done(t.outputs[0], rough)


def panel(w, h, at, mat, rot=(0, 0, 0)):
    ob = mesh([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [(0, 1, 2, 3)], mat, at, rot, closed=False)
    uv = ob.data.uv_layers.new(name="pic")
    for loop, co in zip(uv.data, [(0, 0), (1, 0), (1, 1), (0, 1)]):
        loop.uv = co
    return ob


# --- Pattern drawing -------------------------------------------------------

def canvas(w, h, color):
    im = Image.new("RGB", (w, h), color)
    return im, ImageDraw.Draw(im)


def wrap_draw(im, fn, x, y):
    """Calls fn(x, y) at every wrapped copy, so shapes tile seamlessly."""
    for dx in (-im.width, 0, im.width):
        for dy in (-im.height, 0, im.height):
            fn(x + dx, y + dy)


def damask(base, ink, stripe=None):
    im, d = canvas(256, 384, base)
    if stripe:
        d.rectangle((0, 0, 127, 384), fill=stripe)

    def motif(cx, cy):
        for s in (-1, 1):
            for k, (a, r) in enumerate(((0, 40), (24, 34), (52, 25))):
                x = cx + s * (14 + k * 9)
                y = cy + 28 - a
                d.arc((x - r / 2, y - r / 2, x + r / 2, y + r / 2), 20 if s > 0 else -200, 200 if s > 0 else -20, fill=ink, width=4)
                d.ellipse((x + s * r / 2 - 4, y - 5, x + s * r / 2 + 4, y + 5), fill=ink)
        d.polygon([(cx, cy - 62), (cx + 13, cy - 28), (cx, cy + 6), (cx - 13, cy - 28)], fill=ink)
        d.ellipse((cx - 7, cy + 12, cx + 7, cy + 30), fill=ink)
        d.line((cx, cy + 30, cx, cy + 62), fill=ink, width=4)
    wrap_draw(im, motif, 64, 96)
    wrap_draw(im, motif, 192, 288)
    return im.filter(ImageFilter.GaussianBlur(0.7))


def floral(base, petal, core, stem):
    im, d = canvas(320, 320, base)

    def flower(cx, cy, r=17):
        for i in range(5):
            a = i * math.tau / 5 + cx
            x, y = cx + math.cos(a) * r * 0.75, cy + math.sin(a) * r * 0.75
            d.ellipse((x - r * 0.6, y - r * 0.6, x + r * 0.6, y + r * 0.6), fill=petal)
        d.ellipse((cx - r * 0.4, cy - r * 0.4, cx + r * 0.4, cy + r * 0.4), fill=core)

    def sprig(cx, cy):
        d.arc((cx - 50, cy - 10, cx + 26, cy + 70), 250, 20, fill=stem, width=4)
        for t in range(3):
            x, y = cx + 10 + t * 5, cy + 6 + t * 18
            d.ellipse((x - 4, y - 5, x + 16, y + 5), fill=stem)
        flower(cx, cy)
        flower(cx - 34, cy + 22, 10)
    for x, y in ((70, 60), (230, 130), (90, 220), (250, 285)):
        wrap_draw(im, sprig, x, y)
    return im.filter(ImageFilter.GaussianBlur(0.6))


def tiles(base, grout, n=4, vary=10, accent=None):
    im, d = canvas(512, 512, grout)
    s = 512 // n
    r = random.Random(3)
    c = tuple(int(base[i:i + 2], 16) for i in (1, 3, 5))
    for i in range(n):
        for j in range(n):
            k = r.randint(-vary, vary)
            fill = tuple(max(0, min(255, q + k)) for q in c)
            if accent and (i + j) % 2:
                a = tuple(int(accent[q:q + 2], 16) for q in (1, 3, 5))
                fill = tuple(max(0, min(255, q + k)) for q in a)
            d.rounded_rectangle((i * s + 2, j * s + 2, (i + 1) * s - 3, (j + 1) * s - 3), 5, fill=fill)
    return im


def plaid(a, b, c):
    im = Image.new("RGB", (256, 256), a)
    for color, spans in ((b, ((20, 80), (150, 175))), (c, ((100, 108), (200, 206), (120, 124)))):
        for lo, hi in spans:
            for box_ in ((lo, 0, hi, 256), (0, lo, 256, hi)):
                over = Image.new("RGB", im.size, color)
                mask = Image.new("L", im.size, 0)
                ImageDraw.Draw(mask).rectangle(box_, fill=130)
                im = Image.composite(over, im, mask)
    return im


def rug_image(w, h, field, border, ink, pale):
    im, d = canvas(w, h, border)
    d.rectangle((14, 14, w - 15, h - 15), outline=pale, width=5)
    d.rectangle((56, 56, w - 57, h - 57), fill=field, outline=pale, width=6)
    for x in range(36, w - 20, 36):
        for y in (37, h - 38):
            d.polygon([(x, y - 11), (x + 11, y), (x, y + 11), (x - 11, y)], fill=ink)
            d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=pale)
    for y in range(72, h - 50, 36):
        for x in (37, w - 38):
            d.polygon([(x, y - 11), (x + 11, y), (x, y + 11), (x - 11, y)], fill=ink)
    cx, cy = w / 2, h / 2
    for k, c in ((1.0, border), (0.82, pale), (0.74, ink), (0.5, field), (0.36, pale), (0.26, border)):
        a, b = w * 0.24 * k, h * 0.33 * k
        d.polygon([(cx + math.copysign(abs(math.cos(t)) ** 1.3, math.cos(t)) * a * (1 + 0.1 * math.cos(8 * t)),
                    cy + math.copysign(abs(math.sin(t)) ** 1.3, math.sin(t)) * b * (1 + 0.1 * math.cos(8 * t)))
                   for t in np.linspace(0, math.tau, 90)], fill=c)
    for sx in (-1, 1):
        for i in range(3):
            x = cx + sx * w * (0.29 + i * 0.045)
            for y in (cy - h * 0.18, cy, cy + h * 0.18):
                d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=ink)
                d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=pale)
    grain = np.random.default_rng(2).normal(0, 9, (h, w, 1))
    return Image.fromarray(np.clip(np.asarray(im) + grain, 0, 255).astype(np.uint8))


def landscape(w, h, seed, sky=("#e8c58f", "#b9c7bd"), hills=("#7d8f63", "#5c7350", "#3f5540")):
    """A little painted picture for the walls."""
    r = random.Random(seed)
    im, d = canvas(w, h, sky[0])
    a, b = (np.array(Image.new("RGB", (1, 1), c))[0, 0].astype(float) for c in sky)
    for y in range(h):
        t = y / h
        d.line((0, y, w, y), fill=tuple(int(v) for v in b * (1 - t) + a * t))
    d.ellipse((w * 0.62, h * 0.18, w * 0.74, h * 0.18 + w * 0.12), fill="#f6e7bd")
    for i, c in enumerate(hills):
        base = h * (0.5 + 0.15 * i)
        p = r.random() * 6
        d.polygon([(0, h)] + [(x, base + math.sin(x / w * 5 + p) * h * 0.08 + math.sin(x / w * 13 + p) * h * 0.02) for x in range(0, w + 8, 8)] + [(w, h)], fill=c)
    noise = np.random.default_rng(seed).normal(0, 7, (h, w, 3))
    return Image.fromarray(np.clip(np.asarray(im.filter(ImageFilter.MedianFilter(5))) + noise, 0, 255).astype(np.uint8))


# --- Lights ----------------------------------------------------------------

def lamp(at, power, color="#ffc88a", size=0.12):
    data = bpy.data.lights.new("lamp", "POINT")
    data.energy, data.color, data.shadow_soft_size = power, lin(color)[:3], size
    ob = bpy.data.objects.new("lamp", data)
    ob.location = (at[0] + origin[0], -(at[2] + origin[2]), at[1] + origin[1])
    bpy.context.scene.collection.objects.link(ob)
    return ob


def area(at, target, power, size, color="#ffffff"):
    data = bpy.data.lights.new("area", "AREA")
    data.energy, data.color, data.shape = power, lin(color)[:3], "RECTANGLE"
    data.size, data.size_y = size
    ob = bpy.data.objects.new("area", data)
    a = Vector((at[0], -at[2], at[1]))
    b = Vector((target[0], -target[2], target[1]))
    ob.location = a
    ob.rotation_euler = (b - a).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(ob)
    return ob
