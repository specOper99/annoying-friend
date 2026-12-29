"""What the menus are made of: a title you could knock on, postcards, a
clipboard, a scrapbook. Modelled and lit like the rooms, kept as pictures:

    python art/menus.py [names,..] [scale] [samples]

One unit is 100 pixels of the 1280 x 720 screen. Writes assets/menus/*.webp.
Baz on the title is photographed first: tools/faces.gd with `-- sleeper`.
"""
import math
import os
import random
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from PIL import Image, ImageFont
from scipy.ndimage import gaussian_filter, shift
import kit
from kit import *
import vista

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "assets", "menus")
FONT = os.path.join(HERE, "..", "fonts", "TitanOne.woff2")
INK = "#3a2030"


def evening(k=1.0):
    """The low sun of the levels from the left, the sky for the rest."""
    vista.sun((0.75, -0.75, -0.95), 2.55 * k, "#ffe2ba", 0.12)
    vista.sun((-0.8, 0.1, -0.5), 0.8 * k, "#ff9f78", 0.3)


def letter(ch, size, at, mat, turn=0.0, depth=0.12, bevel=0.035, grow=0.0):
    curve = bpy.data.curves.new("l", "FONT")
    curve.font = next((f for f in bpy.data.fonts if "Titan" in f.filepath), None) or bpy.data.fonts.load(FONT)
    curve.body, curve.size = ch, size
    curve.extrude, curve.bevel_depth, curve.bevel_resolution, curve.offset = depth, bevel, 4, grow - bevel * 0.5
    curve.resolution_u = 10
    ob = bpy.data.objects.new("l", curve)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.update()
    me = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    wide = ImageFont.truetype(FONT, 1000).getlength(ch) / 1000 * size
    pts = [(v.co.x - wide / 2, v.co.y, v.co.z) for v in me.vertices]
    faces = [tuple(p.vertices) for p in me.polygons]
    ob.to_mesh_clear()
    bpy.data.objects.remove(ob)
    return mesh(pts, faces, mat, at, (0, 0, turn), closed=False)


def word(text, size, x, y, front, back, bow, jig, z=0.0, seed=1):
    """Fat letters on a dark board of the same shape, each a little askew."""
    r = random.Random(seed)
    font = ImageFont.truetype(FONT, 1000)
    total = font.getlength(text) / 1000 * size
    at = x
    for i, ch in enumerate(text):
        wide = font.getlength(ch) / 1000 * size
        mid = at + wide / 2
        k = (mid - x) / total * 2 - 1
        up, turn = bow * (1 - k * k) + r.uniform(-jig, jig), -k * bow * 0.55 + r.uniform(-jig, jig) * 0.9
        letter(ch, size, (mid, y + up, z), front, turn, size * 0.075, size * 0.03)
        letter(ch, size, (mid, y + up, z - size * 0.12), back, turn, size * 0.09, size * 0.02, size * 0.052)
        at += wide * 0.985
    return total


def cutout(path, wide, at, turn=0.0):
    """A photograph with clear parts, standing in the scene."""
    img = Image.open(path).convert("RGBA")
    img = img.crop(img.getbbox())
    w, h = img.size
    a = np.asarray(img, np.float32)[::-1] / 255
    im = bpy.data.images.new("cut", w, h, alpha=True)
    im.pixels.foreach_set(a.ravel())
    im.pack()
    n = Nodes("cut")
    uv = n.new("ShaderNodeUVMap", uv_map="pic")
    t = n.new("ShaderNodeTexImage", image=im, extension="CLIP")
    n.link(uv.outputs[0], t.inputs["Vector"])
    n.link(t.outputs[0], n.bsdf.inputs["Emission Color"])
    n.bsdf.inputs["Emission Strength"].default_value = 1.0
    n.link(t.outputs[1], n.bsdf.inputs["Alpha"])
    n.done((0, 0, 0, 1), 1.0, spec=0.0)
    high = wide * h / w
    panel(wide, high, at, n.mat, (0, 0, turn))
    return high


def slab(w, h, depth, r, at, mat, bevel=0.04):
    """A board with round corners."""
    pts = []
    for cx, cy, a in ((1, -1, -90), (1, 1, 0), (-1, 1, 90), (-1, -1, 180)):
        for i in range(9):
            t = math.radians(a + i * 11.25)
            pts.append((cx * (w / 2 - r) + r * math.cos(t), cy * (h / 2 - r) + r * math.sin(t)))
    return prism(pts, depth, at, mat, bevel)


def logo(px, n):
    red, cream, dark = gloss("#ee5530", 0.22, 0.06), gloss("#ffdf98", 0.25, 0.06), gloss(INK, 0.4, 0.05)
    word("Annoying", 1.12, 0.75, 1.93, red, dark, 0.1, 0.035, 0.12, 4)
    word("Friend", 1.72, 0.4, 0.5, cream, dark, 0.1, 0.045, 0.0, 9)
    cutout(os.path.join(HERE, "sleeper.png"), 3.25, (3.55, 3.2, 0.32), 0.03)
    evening(1.25)
    return drop(vista.shoot(0, 6.7, 0, 4.0, px, n, ("#a9a4e0", 0.75)), px, 0.05, 0.08, 0.55)


def drop(a, px, down, soft, dark, aside=0.02):
    """Lays the thing's shadow on whatever is behind it."""
    k = a[..., 3]
    sh = shift(gaussian_filter(k, soft * px, mode="constant"), (down * px, aside * px), order=1) * dark
    over = k + sh * (1 - k)
    rgb = np.where(over[..., None] > 0, (a[..., :3] * k[..., None] + np.array((0.06, 0.025, 0.06)) * (sh * (1 - k))[..., None]) / np.maximum(over, 1e-4)[..., None], 0)
    return np.dstack([rgb, over])


@kit._cached
def paper(color, fibres=0.05, stains=0.07):
    n = Nodes("paper")
    c = n.grime(lin(color), stains, 0.9)
    c = n.mix(c, n.ramp(n.noise(70, 5, (1, 1, 1), 0.7), [(0.35, (1 - fibres,) * 3 + (1,)), (0.65, (1, 1, 1, 1))]), 1.0, "MULTIPLY")
    n.bump(n.noise(24, 5), 0.12, 0.012)
    return n.done(c, 0.92, spec=0.12)


def leafs(w, h, at, mat, turn=0.0, curl=0.05, corner=0.0, seed=0, torn=0.0):
    """One sheet of paper: hardly ever flat, edges never quite straight."""
    r = random.Random(seed)
    a, b = r.uniform(0, 6), r.uniform(0, 6)
    c, s = math.cos(turn), math.sin(turn)
    def fn(u, v):
        x, y = (u - 0.5) * w, (v - 0.5) * h
        if torn:
            edge = max(0, 1 - v * 40)
            y += edge * torn * (0.5 + 0.3 * math.sin(u * 47 + a) + 0.35 * math.sin(u * 113 + b) + 0.3 * math.sin(u * 211))
        x += 0.006 * math.sin(v * 9 + a) * (1 if abs(u - 0.5) > 0.49 else 0)
        z = curl * ((2 * u - 1) ** 2 * 0.6 + (2 * v - 1) ** 2 * 0.4) + 0.008 * math.sin(u * 5 + v * 4 + a)
        far = max(0.0, u + (1 - v) - 1.86) / 0.14
        z += corner * far * far
        x, y = x - corner * far * 0.25, y + corner * far * 0.25
        return (at[0] + x * c - y * s, at[1] + x * s + y * c, at[2] + z)
    return sheet(fn, 60, 60, mat, thick=0.006)


def tape(at, wide=0.95, turn=0.0, color="#f3d68c"):
    c, s = math.cos(turn), math.sin(turn)
    def fn(u, v):
        x, y = (u - 0.5) * wide + (0.012 * (1 if int(v * 12) % 2 else -1) if u in (0, 1) else 0), (v - 0.5) * 0.3
        return (at[0] + x * c - y * s, at[1] + x * s + y * c, at[2] + 0.006 * math.sin(u * 14) + 0.004 * math.sin(v * 9))
    n = Nodes("tape")
    n.bsdf.inputs["Alpha"].default_value = 0.78
    sheet(fn, 30, 12, n.done(n.grime(lin(color), 0.14, 4), 0.35, spec=0.5))


def pin(at, color="#e2452c"):
    lathe([(0.001, 0), (0.02, 0.0), (0.02, 0.08), (0.1, 0.1), (0.11, 0.13), (0.075, 0.17), (0.065, 0.3), (0.1, 0.34), (0.105, 0.38), (0.08, 0.41), (0.001, 0.42)], at, gloss(color, 0.12, 0.03), rot=(math.pi / 2 - 0.25, 0.25, 0))


def note(px, n):
    """The index card on the title screen: about 4.6 x 2.2."""
    leafs(4.5, 2.12, (2.5, 1.27, 0), paper("#fbe08c"), -0.012, 0.03, 0.12, 3)
    pin((4.42, 2.12, 0.05))
    evening()
    return drop(vista.shoot(0, 5, 0, 2.6, px, n, ("#c9c4f0", 0.8)), px, 0.05, 0.05, 0.5, 0.03)


def board(px, n):
    """A clipboard with a clean sheet: 9.4 x 6.2."""
    box((9.0, 5.75, 0.14), (4.8, 3.0, -0.12), wood("#b8783f", "#7c4722", "x", 0.4, 0.55), 0.05, segs=4)
    leafs(8.5, 5.2, (4.83, 2.86, 0.02), paper("#dcc594"), 0.012, 0.012, 0, 8)
    leafs(8.5, 5.2, (4.8, 2.86, 0.05), paper("#f3ebc6"), -0.004, 0.012, 0.16, 5)
    steel = metal("#ffe6b8", 0.24)
    box((2.3, 0.34, 0.09), (4.8, 5.62, 0.12), steel, 0.04, segs=4)
    pillow((2.1, 0.3, 0.26), (4.8, 5.76, 0.16), steel, square=0.35)
    lathe([(0.13, -0.05), (0.16, 0), (0.13, 0.05)], (4.8, 5.86, 0.3), metal("#c98b3e", 0.3), rot=(math.pi / 2, 0, 0))
    for s in (-1, 1):
        lathe([(0.001, 0.05), (0.05, 0.045), (0.07, 0.0)], (4.8 + s * 0.85, 5.6, 0.18), metal("#a89c88", 0.3), rot=(math.pi / 2, 0, 0))
    evening()
    return drop(vista.shoot(-0.2, 9.8, -0.3, 6.2, px, n, ("#c9c4f0", 0.85)), px, 0.08, 0.1, 0.6, 0.04)


def book(px, n):
    """The scrapbook, open: 11.8 x 6.5."""
    cover = cloth("#8c3328", "#6f2420", 120, 0.8, 0.25)
    for s in (-1, 1):
        box((5.7, 6.2, 0.12), (5.9 + s * 2.87, 3.25, -0.3), cover, 0.05, segs=4)
        for y in (0.38, 6.12):
            box((0.62, 0.55, 0.15), (5.9 + s * 5.47, y + (0.02 if y < 3 else -0.02), -0.3), metal("#d9a753", 0.3), 0.04, segs=3)
    box((0.4, 6.2, 0.1), (5.9, 3.25, -0.34), cover, 0.04)
    kraft, r = ["#b98f58", "#c79d66", "#d9b683"], random.Random(4)
    for s in (-1, 1):
        for i in range(7):
            grow = (6 - i) * 0.022
            tone = kraft[i % 2] if i < 6 else kraft[2]
            def fn(u, v, s=s, i=i, grow=grow, j=r.uniform(-0.01, 0.01)):
                q = u if s > 0 else 1 - u  # away from the spine
                z = -0.2 + i * 0.03 + 0.2 * math.sin(min(1.0, q * 3.2) * math.pi) * (1 - q) * 0.8 - 0.14 * max(0, 1 - q * 9) + 0.02 * q
                return (5.9 + s * (0.03 + q * (5.38 + grow)), 0.4 + v * 5.7 + j, z + 0.006 * math.sin(v * 5 + i))
            sheet(fn, 70, 12, paper(tone), thick=0.008)
    for i in range(9):  # rings
        y = 0.75 + i * 0.63
        pipe([(5.9 - 0.2 * math.cos(a), y, 0.0 + 0.2 * math.sin(a)) for a in [k * math.pi / 14 for k in range(15)]], 0.03, metal("#d9b36a", 0.22), 12)
    evening()
    return drop(vista.shoot(-0.2, 12.0, -0.3, 6.6, px, n, ("#c9c4f0", 0.8)), px, 0.08, 0.1, 0.6, 0.04)


def plate(color, rim):
    def make(px, n):
        """A button: enamel on a dark base. Stretched in the middle by the game."""
        slab(2.3, 0.7, 0.16, 0.24, (1.3, 0.51, -0.1), gloss(rim, 0.35, 0.05), 0.05)
        slab(2.2, 0.58, 0.24, 0.2, (1.3, 0.57, 0.04), gloss(color, 0.22, 0.03), 0.085)
        evening(1.1)
        return drop(vista.shoot(0, 2.6, 0, 1.0, px, n, ("#d2ccf2", 0.8)), px, 0.04, 0.035, 0.45, 0.0)
    return make


def cap(px, n):
    """A key from a keyboard."""
    slab(0.5, 0.46, 0.12, 0.12, (0.3, 0.31, -0.05), gloss("#8a6a50", 0.5), 0.03)
    slab(0.46, 0.38, 0.2, 0.1, (0.3, 0.345, 0.03), gloss("#fbeed0", 0.35, 0.03), 0.045)
    evening(0.9)
    return drop(vista.shoot(0, 0.6, 0, 0.6, px, n, ("#d2ccf2", 0.8)), px, 0.015, 0.015, 0.4, 0.0)


def card(px, n):
    """The white frame of a photograph, the photograph itself left out."""
    leafs(2.2, 1.66, (1.2, 0.95, 0), paper("#fbf3e0", 0.03, 0.04), 0, 0.015, 0.05, 6)
    evening()
    return drop(vista.shoot(0, 2.4, 0, 1.9, px, n, ("#d8d2f4", 0.85)), px, 0.04, 0.06, 0.5, 0.02)


def snap(px, n):
    leafs(1.9, 2.2, (1.1, 1.25, 0), paper("#fbf3e0", 0.03, 0.04), 0, 0.02, 0.06, 7)
    evening()
    return drop(vista.shoot(0, 2.2, 0, 2.5, px, n, ("#d8d2f4", 0.85)), px, 0.05, 0.07, 0.5, 0.02)


def peg(px, n):
    """A clothes peg, seen from the front."""
    pine = wood("#e3b878", "#b98448", "y", 0.5, 1.6)
    slab(0.17, 0.64, 0.1, 0.05, (0.2, 0.4, 0.0), pine, 0.025)
    slab(0.14, 0.62, 0.08, 0.05, (0.2, 0.41, 0.09), pine, 0.025)
    for y in (0.4, 0.43, 0.46):
        rod((0.11, y, 0.1), (0.29, y, 0.1), 0.014, metal("#d8d2c6", 0.2), 8)
    evening()
    return drop(vista.shoot(0, 0.4, 0, 0.8, px, n, ("#c9c4f0", 0.85)), px, 0.02, 0.03, 0.45)


def strip(px, n):
    tape((0.6, 0.25, 0), 1.0, 0.0)
    evening()
    return drop(vista.shoot(0, 1.2, 0, 0.5, px, n, ("#d8d2f4", 0.9)), px, 0.01, 0.02, 0.25)


def medal(color, dark, shine):
    def make(px, n):
        """Struck metal on a red ribbon."""
        silk = cloth("#c93a2a", "#a82a22", 90, 0.6, 0.12)
        for s in (-1, 1):
            sheet(lambda u, v, s=s: (0.8 + s * (0.12 + 0.34 * (1 - v)) + (u - 0.5) * 0.36, 0.12 + v * 0.95 + (0.1 * abs(u - 0.5) * 2 if v == 0 else 0), -0.12 + 0.03 * math.sin(u * 3 + v * 4)), 12, 20, silk, thick=0.012)
        gold = metal(color, shine)
        body = [(0.001, -0.05), (0.6, -0.05), (0.66, -0.02), (0.68, 0.03), (0.66, 0.08), (0.6, 0.1), (0.55, 0.06), (0.52, 0.035), (0.001, 0.05)]
        lathe(body, (0.8, 1.28, 0), gold, 72, (math.pi / 2, 0, 0))
        for i in range(28):
            a = i * math.tau / 28
            pillow((0.11, 0.11, 0.09), (0.8 + 0.69 * math.cos(a), 1.28 + 0.69 * math.sin(a), 0.02), gold, square=1.0, n=10)
        star = [(math.cos(math.pi / 2 + i * math.pi / 5) * (0.4 if i % 2 == 0 else 0.185), math.sin(math.pi / 2 + i * math.pi / 5) * (0.4 if i % 2 == 0 else 0.185)) for i in range(10)]
        prism(star, 0.12, (0.8, 1.27, 0.09), metal(dark, shine), 0.035)
        evening(1.0)
        return drop(vista.shoot(0, 1.6, -0.05, 2.1, px, n, ("#f0dcc0", 1.1)), px, 0.05, 0.05, 0.5, 0.02)
    return make


ALL = {
    "logo": (logo, 150), "note": (note, 150), "board": (board, 140), "book": (book, 140), "card": (card, 150), "snap": (snap, 150),
    "gold_plate": (plate("#f6b53c", "#7a3a22"), 150), "red_plate": (plate("#e4502e", "#5e2030"), 150), "cream_plate": (plate("#f4dfb2", "#8a5a3a"), 150),
    "cap": (cap, 150), "peg": (peg, 150), "tape": (strip, 150),
    "gold": (medal("#ffc24a", "#ffd77e", 0.2), 150), "silver": (medal("#d5dbe6", "#f2f5fb", 0.2), 150), "bronze": (medal("#d4824a", "#eda873", 0.24), 150),
}


def main():
    only = sys.argv[1].split(",") if len(sys.argv) > 1 and sys.argv[1] != "all" else list(ALL)
    scale = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0
    samples = int(sys.argv[3]) if len(sys.argv) > 3 else 64
    out = os.environ.get("BAKE_OUT") or OUT
    os.makedirs(out, exist_ok=True)
    for name in only:
        kit.reset()
        kit.begin("menus")
        make, px = ALL[name]
        vista.keep(make(int(px * scale), samples), os.path.join(out, name + ".webp"), 88)
        print("made", name, flush=True)


if __name__ == "__main__":
    main()
