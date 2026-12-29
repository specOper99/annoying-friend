"""The safari lodge: jeep shed, cookhouse and veranda below; your tent, the bath
deck and the sunset deck above; and a thatched lookout on top of it all.
Most of it has no back wall, so what stands behind it is really there."""
import math
import numpy as np
from kit import *
import common as C
import kit
from cabin import _word

POLE = ("#a5774a", "#6a4626")
DARK = ("#7d4f2e", "#472a16")
TEAL, CREAM, CORAL, GOLD, SEA = "#2f7470", "#efe3c6", "#d8603c", "#e2a43a", "#68b3ae"
STAIRS = (18.2, 15.2)


# --- Materials and pieces ---------------------------------------------------

def brass(rough=0.26):
    return metal("#c0923f", rough)


def rope():
    return cloth("#d2b883", "#a58a55", 40)


def straw(axis="slope"):
    """Bundled reed: fine streaks that run down the roof."""
    key = "straw_" + axis
    if key not in kit._mats:
        n = Nodes(key)
        st = {"slope": (1, 0.07, 0.07), "y": (1, 1, 0.05), "x": (0.05, 1, 1)}[axis]
        fine, broad = n.noise(46, 5, st, 0.7), n.noise(5, 4, st, 0.6)
        c = n.ramp(broad, [(0.28, lin("#8f6a38")), (0.5, lin("#cfa25a")), (0.72, lin("#e6c47e"))])
        c = n.mix(c, n.ramp(fine, [(0.32, (0.36, 0.3, 0.24, 1)), (0.62, (1, 1, 1, 1))]), 0.85, "MULTIPLY")
        n.bump(fine, 0.8, 0.02)
        kit._mats[key] = n.done(c, 0.95, spec=0.1)
    return kit._mats[key]


def canvas_mat(name="tent", a=CREAM, b="#8fc0b4", wide=0.5, line=GOLD):
    if name in kit._mats:
        return kit._mats[name]
    im, d = canvas(512, 64, a)
    d.rectangle((0, 0, 255, 64), fill=b)
    if line:
        for x in (4, 246):
            d.rectangle((x, 0, x + 6, 64), fill=line)
    return printed(name, im, (wide * 2, wide * 0.25), 0.95, 0.12, 0.05)


def terracotta():
    if "terracotta" in kit._mats:
        return kit._mats["terracotta"]
    im, d = canvas(512, 512, "#a88a68")
    r = random.Random(5)
    for j in range(4):
        for i in range(4):
            k = r.randint(-15, 15)
            x, y = i * 128, j * 128
            d.rounded_rectangle((x + 4, y + 4, x + 123, y + 123), 9, fill=(200 + k, 110 + k, 74 + k // 2))
            d.rounded_rectangle((x + 10, y + 9, x + 118, y + 60), 9, fill=(207 + k, 118 + k, 80 + k // 2))
    return printed("terracotta", im.filter(ImageFilter.GaussianBlur(1.6)), (1.7, 1.7), 0.42, 0.25, 0.25)


def corrugated(name, color):
    if name in kit._mats:
        return kit._mats[name]
    base = np.array([int(color[i:i + 2], 16) for i in (1, 3, 5)], float)
    x = np.arange(512)
    wave = 0.86 + 0.2 * np.sin(x / 512 * math.tau * 8)
    px = np.clip(np.repeat((base[None] * wave[:, None])[None], 256, 0), 0, 255)
    im = Image.fromarray(px.astype(np.uint8))
    d = ImageDraw.Draw(im)
    for i in range(8):
        d.ellipse((i * 64 + 12, 120, i * 64 + 20, 128), fill="#d8cfb8")
    return printed(name, im, (0.9, 1.5), 0.45, 0.4, 0.3)


def lime(name, color):
    """Hand-trowelled plaster."""
    if name not in kit._mats:
        n = Nodes(name)
        broad = n.noise(1.6, 6, shift=False)
        c = n.mix(lin(color), n.ramp(broad, [(0.3, (0.8, 0.76, 0.72, 1)), (0.68, (1.05, 1.02, 1.0, 1))]), 1.0, "MULTIPLY")
        n.bump(n.noise(7, 6, shift=False), 0.35, 0.03)
        kit._mats[name] = n.done(c, 0.9, spec=0.15)
    return kit._mats[name]


def pole(a, b, r, tone=POLE):
    """A peeled trunk: straight enough to build with, and no straighter."""
    a, b = Vector(a), Vector(b)
    w = random.Random(a.x * 7 + b.y * 3 + a.z)
    side = (b - a).orthogonal().normalized() * (b - a).length * 0.006
    pts = [tuple(a.lerp(b, t) + side * w.uniform(-1, 1)) for t in (0, 0.25, 0.5, 0.75, 1)]
    axis = "y" if abs(b.y - a.y) > max(abs(b.x - a.x), abs(b.z - a.z)) else "z" if abs(b.z - a.z) > abs(b.x - a.x) else "x"
    return pipe(pts, [r * w.uniform(0.94, 1.08) for _ in pts], wood(*tone, axis), 14)


def lashing(x, y, z, r=0.085, axis="y"):
    m = rope()
    for k in (-0.045, -0.015, 0.015, 0.045):
        ring = [(r * math.cos(t), k, r * math.sin(t)) for t in [math.tau * i / 14 for i in range(15)]]
        pipe([(x + a, y + b, z + c) if axis == "y" else (x + b, y + a, z + c) for a, b, c in ring], 0.013, m, 6)


def lantern(x, y, z, power=24, hang=0.0):
    m = metal("#8d6a34", 0.35)
    if hang:
        rod((x, y + 0.28, z), (x, y + 0.28 + hang, z), 0.006, paint("#3a3024"), 6)
    lathe([(0.07, 0), (0.08, 0.02), (0.06, 0.045)], (x, y, z), m, 16)
    lathe([(0.052, 0.045), (0.07, 0.11), (0.05, 0.19)], (x, y, z), glow("#ffcb80", 3.6), 16)
    lathe([(0.075, 0.19), (0.045, 0.24), (0.02, 0.27)], (x, y, z), m, 16)
    for a in range(4):
        t = a * math.pi / 2 + 0.6
        rod((x + 0.07 * math.cos(t), y + 0.03, z + 0.07 * math.sin(t)), (x + 0.07 * math.cos(t), y + 0.2, z + 0.07 * math.sin(t)), 0.005, m, 6)
    lamp((x, y + 0.1, z + 0.3), power, "#ffbe78", 0.12)


def decking(name, level, x0, x1, tone=("#bd8f5e", "#80592f")):
    y = level * C.H
    r = random.Random(20 + level + int(x0))
    n = round((x1 - x0) / 0.18)
    w = (x1 - x0) / n
    m = wood(*tone, "z")
    for i in range(n):
        x = x0 + w * (i + 0.5)
        hole = any(lv == level and a < x < b for lv, a, b in C.HOLES)
        lo = C.LANE if hole else C.BACK
        box((w - 0.007, 0.055, C.FRONT - lo), (x, y - 0.03 + r.uniform(-0.003, 0.003), (C.FRONT + lo) / 2), m, 0.005)
    under = paint("#3a2919", 0.9)
    for a, b in C.back_spans(level, x0, x1):
        box((b - a, 0.03, C.LANE - C.BACK), ((a + b) / 2, y - 0.075, (C.LANE + C.BACK) / 2), under, 0)
    box((x1 - x0, 0.03, C.FRONT - C.LANE), ((x0 + x1) / 2, y - 0.075, (C.FRONT + C.LANE) / 2), under, 0)
    pole((x0, y - 0.125, C.FRONT - 0.02), (x1, y - 0.125, C.FRONT - 0.02), 0.085, DARK)
    pole((x0, y - 0.125, C.BACK + 0.02), (x1, y - 0.125, C.BACK + 0.02), 0.085, DARK)


def railing(level, x0, x1, gap=()):
    """Rough poles, crossed. `gap` leaves room where a trunk comes over."""
    y, z = level * C.H, C.BACK + 0.05
    n = max(1, round((x1 - x0) / 1.25))
    at = [x0 + (x1 - x0) * i / n for i in range(n + 1)]
    for x in at:
        pole((x, y, z), (x, y + 1.02, z), 0.05)
    pole((x0 - 0.06, y + 0.96, z), (x1 + 0.06, y + 0.96, z), 0.042)
    pole((x0 - 0.06, y + 0.2, z), (x1 + 0.06, y + 0.2, z), 0.032)
    for a, b in zip(at, at[1:]):
        pole((a, y + 0.2, z - 0.02), (b, y + 0.94, z - 0.02), 0.022, DARK)
        pole((a, y + 0.94, z + 0.02), (b, y + 0.2, z + 0.02), 0.022, DARK)
        lashing((a + b) / 2, y + 0.57, z, 0.045, "x")


def wall(x0, x1, level, mat, openings=(), low=None, low_h=1.0, high=None, z=None, thick=0.12):
    """The back of a room, with real openings (x from, to, y from, to) in it."""
    y, top = level * C.H, high or C.H - C.SLAB
    z = C.BACK - thick / 2 if z is None else z
    spans, x = [], x0
    for a, b, lo, hi in sorted(openings):
        spans += [(x, a, 0, top), (a, b, 0, lo), (a, b, hi, top)]
        x = b
    spans.append((x, x1, 0, top))
    for a, b, lo, hi in spans:
        if b - a < 0.01 or hi - lo < 0.01:
            continue
        if low and lo < low_h:
            box((b - a, min(hi, low_h) - lo, thick), ((a + b) / 2, y + (min(hi, low_h) + lo) / 2, z), low, 0)
            lo = low_h
        if hi - lo > 0.01:
            box((b - a, hi - lo, thick), ((a + b) / 2, y + (hi + lo) / 2, z), mat, 0)


def frame(a, b, lo, hi, level, mat, w=0.09, sill=True):
    y, z = level * C.H, C.BACK
    for x in (a, b):
        box((w, hi - lo + w, 0.2), (x, y + (lo + hi) / 2, z - 0.02), mat, 0.014)
    box((b - a + w, w, 0.2), ((a + b) / 2, y + hi, z - 0.02), mat, 0.014)
    if sill:
        box((b - a + 0.22, 0.055, 0.34), ((a + b) / 2, y + lo, z + 0.05), mat, 0.014)


def divider(x, level, mat, low, low_h=1.0, trim=None):
    was = tuple(kit.origin)
    kit.origin[:] = (0, level * C.H, 0)
    C.side_wall(x, mat, low, low_h, trim or paint(CREAM, 0.45, 0.25))
    kit.origin[:] = was


def ceiling(x0, x1, level, mat):
    y = level * C.H + C.H - C.SLAB
    for a, b in C.back_spans(level + 1, x0, x1):
        box((b - a, 0.02, C.LANE - C.BACK), ((a + b) / 2, y - 0.01, (C.LANE + C.BACK) / 2), mat, 0)
    box((x1 - x0, 0.02, C.FRONT - C.LANE), ((x0 + x1) / 2, y - 0.01, (C.FRONT + C.LANE) / 2), mat, 0)


def slab(x0, x1, level, mat):
    y = level * C.H
    for a, b in C.back_spans(level, x0, x1):
        box((b - a, C.SLAB, C.LANE - C.BACK), ((a + b) / 2, y - C.SLAB / 2, (C.LANE + C.BACK) / 2), mat, 0)
    box((x1 - x0, C.SLAB, C.FRONT - C.LANE), ((x0 + x1) / 2, y - C.SLAB / 2, (C.FRONT + C.LANE) / 2), mat, 0)
    box((x1 - x0, C.SLAB + 0.02, 0.05), ((x0 + x1) / 2, y - C.SLAB / 2 - 0.005, C.FRONT + 0.02), wood(*DARK), 0.008)


def ladder(x, level):
    y = level * C.H
    for s in (-0.21, 0.21):
        pole((x + s, y, -1.62), (x + s, y + C.H + 0.8, -1.62), 0.034)
    for i in range(12):
        rod((x - 0.24, y + 0.24 + i * 0.29, -1.6), (x + 0.24, y + 0.24 + i * 0.29, -1.6), 0.021, wood(*DARK), 10)


def bucket(room_, spot, x, y, color, band):
    """Mabel's: enamel, with her footprint on it, hung where she can reach."""
    begin(room_, spot, (x, y, -2.3))
    body = gloss(color, 0.18, 0.12)
    hook = 0.98
    lathe([(0.12, 0), (0.128, 0.012), (0.17, 0.3), (0.186, 0.31), (0.186, 0.33), (0.158, 0.33), (0.145, 0.22)], (0, hook, 0), body, 30)
    lathe([(0.15, 0.13), (0.16, 0.2)], (0, hook, 0), gloss(band, 0.2, 0.1), 30)
    lathe([(0.15, 0.25), (0.15, 0.262)], (0, hook, 0), gloss("#5d9aa0", 0.04, 0.02), 26)
    pipe([(0.176 * math.cos(a), hook + 0.31 + 0.2 * math.sin(a), 0) for a in [math.pi * i / 14 for i in range(15)]], 0.01, metal("#cfc9ba", 0.3), 8)
    for dx, dy, r in ((0, -0.012, 0.032), (-0.034, 0.028, 0.013), (0, 0.04, 0.014), (0.034, 0.028, 0.013)):
        lathe([(r, 0), (r, 0.004)], (dx, hook + 0.155 + dy, 0.158 + (0.006 if dy > 0 else 0)), gloss(CREAM, 0.3), 14, (math.pi / 2, 0, 0))


def plant(x, y, z, kind="palm", size=1.0, seed=1, pot=CORAL):
    r = random.Random(seed)
    k = size
    lathe([(0.13 * k, 0), (0.15 * k, 0.02), (0.2 * k, 0.28 * k), (0.225 * k, 0.29 * k), (0.225 * k, 0.34 * k), (0.19 * k, 0.34 * k), (0.18 * k, 0.29 * k)], (x, y, z), paint(pot, 0.7, 0.35), 26)
    lathe([(0.186 * k, 0.3 * k), (0.02, 0.32 * k)], (x, y, z), paint("#4a3220", 0.95), 20)
    top = y + 0.3 * k
    if kind == "palm":
        for i in range(15):
            a, ln, up = i * 2.4 + r.uniform(-0.2, 0.2), r.uniform(0.75, 1.05) * k, r.uniform(0.75, 1.45) * k
            stem = [(x + math.cos(a) * ln * t * 0.9, top + up * (t * 1.55 - 0.85 * t * t), z + math.sin(a) * ln * t * 0.55) for t in [j / 8 for j in range(9)]]
            tone = leaf(["#5f9a4c", "#478248", "#7fae52"][i % 3], "#2f6038")
            pipe(stem, [0.013 * k, 0.012 * k, 0.011 * k, 0.01 * k, 0.009 * k, 0.008 * k, 0.006 * k, 0.005 * k, 0.003 * k], tone, 5)
            for j in range(3, 9):
                p, q = Vector(stem[j - 1]), Vector(stem[j])
                along = (q - p).normalized()
                for s in (-1, 1):
                    out = (Vector((-math.sin(a) * 0.9, -0.35, math.cos(a) * 0.6)) * s + along * 0.75).normalized()
                    w = 0.36 * k * (1 - abs(j - 5) * 0.12)
                    tip = p + out * w + Vector((0, -0.09 * k, 0))
                    side = along * 0.028 * k
                    mesh([tuple(p - side), tuple(p + side), tuple(p.lerp(tip, 0.55) + side * 1.3), tuple(tip), tuple(p.lerp(tip, 0.55) - side * 0.6)], [(0, 1, 2, 3, 4)], tone, closed=False)
    elif kind == "aloe":
        for i in range(18):
            a, h = i * 2.4, (0.5 - i * 0.012) * k
            pipe([(x, top, z), (x + math.cos(a) * h * 0.45, top + h * 0.45, z + math.sin(a) * h * 0.4), (x + math.cos(a) * h * 0.72, top + h * (0.85 + i * 0.015), z + math.sin(a) * h * 0.6)], [0.045 * k, 0.034 * k, 0.003], leaf("#7fae8a", "#4a7d68"), 7)
        for s in (-0.06, 0.07):
            rod((x + s * 0.4, top, z), (x + s * k, top + 0.95 * k, z), 0.012 * k, leaf("#8a9a5a", "#6a7a44"), 6)
            for j in range(22):
                a = j * 2.4
                pipe([(x + s * k * (0.75 + j * 0.012), top + (0.66 + j * 0.0145) * k, z), (x + s * k + math.cos(a) * 0.055 * k, top + (0.63 + j * 0.0145) * k, z + math.sin(a) * 0.055 * k)], [0.012 * k, 0.007 * k], gloss("#f0703a" if j < 14 else "#f6a53e", 0.4), 5)
    else:  # tall grass in a pot
        for i in range(34):
            a, h = r.uniform(0, math.tau), r.uniform(0.5, 0.95) * k
            pipe([(x, top, z), (x + math.cos(a) * 0.1 * k, top + h * 0.6, z + math.sin(a) * 0.1 * k), (x + math.cos(a) * 0.32 * k, top + h, z + math.sin(a) * 0.26 * k)], [0.011, 0.009, 0.002], leaf("#a9b45a", "#6f8a42"), 5)


def bougainvillea(path, seed, thick=1.0):
    """A creeper in full flower along a beam."""
    r = random.Random(seed)
    pipe(path, 0.016, wood(*DARK), 7)
    pts = [Vector(p) for p in path]
    for i in range(int(95 * thick * len(path) / 6)):
        k = r.uniform(0, len(pts) - 1.001)
        p = pts[int(k)].lerp(pts[int(k) + 1], k % 1) + Vector((r.gauss(0, 0.1), r.gauss(-0.05, 0.11), r.gauss(0.04, 0.09)))
        s = r.uniform(0.045, 0.085)
        flower = r.random() < 0.62
        tone = gloss(r.choice(["#e0457a", "#f0688f", "#d83a5e"]), 0.6) if flower else leaf("#6f9e48", "#3f6d38")
        for j in range(3 if flower else 1):
            a = r.uniform(0, math.tau)
            d, w = Vector((math.cos(a), math.sin(a), 0.5)) * s, Vector((-math.sin(a), math.cos(a), 0.2)) * s * 0.55
            mesh([tuple(p), tuple(p + d * 0.55 + w), tuple(p + d), tuple(p + d * 0.55 - w)], [(0, 1, 2, 3)], tone, closed=False)


def rug(name, x, y, z, w, d, seed=0, colors=("#c9573a", TEAL, GOLD, CREAM, "#6a3048")):
    """Flat-woven, in stripes and diamonds."""
    im, dr = canvas(int(w * 190), int(d * 190), colors[0])
    W_, H_ = im.size
    r = random.Random(seed)
    x_, i = 0, 0
    while x_ < W_:
        step = r.choice((18, 26, 62))
        dr.rectangle((x_, 0, x_ + step, H_), fill=colors[(i * 2 + seed) % 5])
        if step == 62:
            ink = colors[(i * 2 + 3 + seed) % 5]
            for j in range(-1, H_ // 44 + 2):
                cy = j * 44 + 22
                dr.polygon([(x_ + 31, cy - 20), (x_ + 54, cy), (x_ + 31, cy + 20), (x_ + 8, cy)], fill=ink)
                dr.polygon([(x_ + 31, cy - 9), (x_ + 42, cy), (x_ + 31, cy + 9), (x_ + 20, cy)], fill=colors[(i * 2 + seed) % 5])
        x_ += step
        i += 1
    dr.rectangle((0, 0, 9, H_), fill=CREAM)
    dr.rectangle((W_ - 10, 0, W_, H_), fill=CREAM)
    panel(w, d, (x, y + 0.012, z), flat(name, im, 0.95), (-math.pi / 2, 0, 0))
    fringe = cloth("#eadfc0")
    for s in (-1, 1):
        for j in range(int(d / 0.045)):
            rod((x + s * w / 2, y + 0.012, z - d / 2 + 0.045 * j + 0.02), (x + s * (w / 2 + 0.07), y + 0.006, z - d / 2 + 0.045 * j + 0.02 + 0.008 * math.sin(j * 3)), 0.006, fringe, 4)


def hoist(name, y0):
    """A water lift: big enough for two cans, or one guest who bends his knees."""
    begin(name, at=(11.8, y0, C.BACK))
    pine, teal = wood(*POLE), paint(TEAL, 0.45, 0.35)
    box((0.7, 1.5, 0.5), (0, 0.8, 0.25), teal, 0.02)
    for s in (-1, 1):
        box((0.3, 1.24, 0.03), (s * 0.157, 0.82, 0.51), paint("#3f918a", 0.4, 0.3), 0.01)
        for y in (0.5, 1.12):
            box((0.24, 0.46, 0.012), (s * 0.157, y, 0.53), teal, 0.006)
        lathe([(0.0, 0.0), (0.024, 0.0), (0.02, 0.03)], (s * 0.04, 0.86, 0.53), brass(), 12, (math.pi / 2, 0, 0))
    box((0.8, 0.07, 0.6), (0, 1.58, 0.27), pine, 0.015)
    for s in (-1, 1):
        rod((s * 0.29, 1.6, 0.2), (s * 0.29, C.H - 0.1, 0.2), 0.012, rope(), 8)
    lathe([(0.0, -0.03), (0.13, -0.03), (0.13, -0.02), (0.1, 0.0), (0.13, 0.02), (0.13, 0.03), (0.0, 0.03)], (0, 2.45, 0.24), wood(*DARK), 22, (math.pi / 2, 0, 0))
    pipe([(0.1, 1.6, 0.24), (0.1, 2.45, 0.24)], 0.011, rope(), 7)
    pipe([(-0.1, 1.95, 0.24), (-0.1, 2.45, 0.24)], 0.011, rope(), 7)
    lathe([(0.1, 0), (0.11, 0.02), (0.1, 0.2), (0.05, 0.27), (0.05, 0.31)], (-0.16, 1.62, 0.27), metal("#c0673a", 0.25), 20)
    panel(0.5, 0.12, (0.0, 1.35, 0.548), flat("hoist%.0f" % y0, _word("BATHWATER", CREAM, CORAL, (360, 86), 52), 0.5))


# --- Below ------------------------------------------------------------------

def shed():
    tin, low = corrugated("shed_tin", "#4f9a92"), corrugated("shed_low", "#33706c")
    begin("shed")
    slab(0, 6.6, 0, lime("shed_floor", "#c58f63"))
    wall(0, 6.6, 0, tin, [(4.45, 5.95, 0.0, 2.35)], low, 0.9)
    ceiling(0, 6.6, 0, wood("#a8794c", "#6f4a28"))
    cream = paint(CREAM, 0.45, 0.3)
    for x in (4.45, 5.95):
        box((0.12, 2.42, 0.2), (x, 1.2, C.BACK), cream, 0.014)
    box((1.74, 0.13, 0.22), (5.2, 2.4, C.BACK), cream, 0.014)
    box((4.4, 0.06, 0.05), (2.2, 0.92, C.BACK + 0.03), cream, 0.01)
    for x in (1.1, 3.0, 4.9):
        box((0.12, 0.16, 3.9), (x, 2.93, -0.5), wood(*DARK, "z"), 0.012)
    C.pendant(3.3, C.H - C.SLAB, name="shed")
    ladder(0.6, 0)
    # Number plates, a tyre on the wall, coils of hose
    r = random.Random(4)
    for i, (x, y, t, c) in enumerate(((2.95, 1.98, "BAZ 1", GOLD), (3.55, 2.2, "LODGE", CORAL), (3.62, 1.76, "4x2", "#3f7f9a"), (2.2, 2.32, "TOOT", CREAM))):
        panel(0.44, 0.15, (x, y, C.BACK + 0.022), flat("plate%d" % i, _word(t, "#2b2a2e", c, (300, 102), 66), 0.35), (0, 0, r.uniform(-0.09, 0.09)))
    rubber = paint("#2c2a2c", 0.8, 0.3)
    pipe([(4.05 + 0.25 * math.cos(a), 1.62 + 0.25 * math.sin(a), C.BACK + 0.09) for a in [math.tau * i / 30 for i in range(31)]], 0.075, rubber, 14)
    lathe([(0.17, 0), (0.17, 0.02), (0.05, 0.05)], (4.05, 1.62, C.BACK + 0.05), gloss(CREAM, 0.3, 0.3), 24, (math.pi / 2, 0, 0))
    # Oil stains and a chequered start line, for a car that never starts
    for x, z, s in ((2.7, -0.3, 0.5), (3.7, 0.4, 0.35), (1.6, 0.6, 0.22)):
        pillow((s, 0.006, s * 0.7), (x, 0.002, z), gloss("#5b3f30", 0.2), square=1, n=12, lump=0.3)

    begin("shed", "toolbench", (1.5, 0, -2.1))
    pine = wood("#c99b63", "#8d6538")
    box((1.0, 0.07, 0.62), (0, 0.86, 0), pine, 0.012)
    for x in (-0.42, 0.42):
        for z in (-0.24, 0.24):
            box((0.09, 0.84, 0.09), (x, 0.42, z), wood(*DARK, "y"), 0.01)
    box((0.86, 0.04, 0.5), (0, 0.3, 0), pine, 0.01)
    red = gloss("#d04a30", 0.25, 0.25)
    box((0.42, 0.2, 0.24), (-0.18, 1.0, 0.02), red, 0.02)
    box((0.44, 0.05, 0.26), (-0.18, 1.12, 0.02), red, 0.018)
    pipe([(-0.3, 1.14, 0.02), (-0.3, 1.21, 0.02), (-0.06, 1.21, 0.02), (-0.06, 1.14, 0.02)], 0.012, brass(), 8)
    lathe([(0.05, 0), (0.05, 0.03), (0.03, 0.05), (0.03, 0.1), (0.06, 0.12)], (0.34, 0.9, 0.1), metal("#8d99a0", 0.35), 16)
    for i in range(6):
        pipe([(0.17 + 0.045 * math.cos(t), 0.91 + 0.022 * t / math.tau, 0.12 + 0.045 * math.sin(t)) for t in [math.tau * (i + j / 10) for j in range(11)]], 0.009, metal("#a8b2b8", 0.25), 6)
    for i, c in enumerate((GOLD, TEAL, "#8a4a78")):
        lathe([(0.075, 0), (0.08, 0.01), (0.08, 0.16), (0.07, 0.17)], (-0.28 + i * 0.27, 0.32, 0.05), gloss(c, 0.25, 0.3), 18)
    # Tools on their nails
    steel = metal("#b4bcc0", 0.3)
    for i, x in enumerate((-0.4, -0.24, -0.08, 0.1)):
        rod((x, 1.36, -0.36), (x, 1.6 + 0.04 * (i % 2), -0.36), 0.016, steel if i % 2 else wood(*POLE, "y"), 8)
        box((0.13 if i % 2 == 0 else 0.07, 0.055, 0.04), (x, 1.62 + 0.04 * (i % 2), -0.36), steel, 0.012)

    begin("shed", "radio", (2.15, 0, -2.2))
    box((0.6, 0.04, 0.3), (0, 1.42, -0.12), pine, 0.01)
    for x in (-0.22, 0.22):
        rod((x, 1.4, 0.0), (x, 1.22, -0.26), 0.014, wood(*DARK), 7)
    case = gloss("#7fbdb4", 0.2, 0.2)
    box((0.42, 0.27, 0.2), (-0.03, 1.58, -0.1), case, 0.035, segs=3)
    lathe([(0.085, 0), (0.085, 0.012)], (-0.13, 1.59, 0.0), paint("#3a3128", 0.9), 24, (math.pi / 2, 0, 0))
    for r_ in (0.03, 0.055, 0.075):
        pipe([(-0.13 + r_ * math.cos(a), 1.59 + r_ * math.sin(a), 0.016) for a in [math.tau * i / 20 for i in range(21)]], 0.005, metal("#d8cfae", 0.3), 5)
    box((0.14, 0.05, 0.01), (0.08, 1.64, 0.004), glow("#ffcf7a", 2.2), 0.004)
    for x in (0.03, 0.12):
        lathe([(0.024, 0), (0.02, 0.025)], (x, 1.54, 0.0), gloss(CREAM, 0.3), 14, (math.pi / 2, 0, 0))
    rod((0.13, 1.7, -0.12), (0.24, 2.1, -0.16), 0.006, steel, 6)
    pipe([(0.17, 1.52, -0.02), (0.24, 1.4, 0.06), (0.2, 1.28, 0.04), (0.24, 1.2, 0.02), (0.27, 1.3, 0.03)], 0.009, paint("#2c2a2c"), 6)
    pillow((0.09, 0.13, 0.06), (0.27, 1.35, 0.03), gloss("#2f2d30", 0.35), square=0.5, n=10)

    _jeep()
    begin("shed", "haybale", (5.15, 0, -1.5))
    hay = straw("x")
    for (x, y, z), turn in (((-0.14, 0.23, 0.05), 0.05), ((0.2, 0.23, -0.46), -0.08), ((0.0, 0.62, -0.32), 0.12)):
        pillow((1.05, 0.46, 0.56), (x, y, z), hay, (0, turn, 0), 0.2, 20, 0.12)
        for s in (-0.26, 0.26):
            pipe([(x + s, y + 0.235 * math.sin(a), z + 0.287 * math.cos(a)) for a in [math.tau * i / 20 for i in range(21)]], 0.011, cloth(CORAL), 6)
    w = random.Random(9)
    for _ in range(120):
        x, z = w.gauss(0, 0.42), w.gauss(0.1, 0.32)
        a = w.uniform(0, math.tau)
        y = 0.012 if z > 0.36 or abs(x) > 0.66 else w.choice((0.02, 0.47, 0.86))
        rod((x, y, z), (x + 0.12 * math.cos(a), y + w.uniform(0.0, 0.05), z + 0.12 * math.sin(a)), 0.005, hay, 4)

    begin("shed", "drums", (6.05, 0, -2.0))
    for x, z, h, c in ((-0.2, 0.05, 0, TEAL), (0.24, -0.12, 0, CORAL), (0.0, -0.02, 0.86, GOLD)):
        m = gloss(c, 0.35, 0.4)
        lathe([(0.26, 0), (0.275, 0.015), (0.27, 0.04), (0.265, 0.27), (0.28, 0.29), (0.265, 0.31), (0.265, 0.55), (0.28, 0.57), (0.265, 0.59), (0.27, 0.8), (0.275, 0.83), (0.255, 0.83), (0.25, 0.81)], (x, h, z), m, 32)
        lathe([(0.03, 0), (0.03, 0.02)], (x + 0.12, h + 0.81, z + 0.08), metal("#8d8a80"), 12)


def _wheel(x, y, z, r=0.33):
    rubber = paint("#2b292b", 0.85, 0.3)
    prof = [(r * 0.62, -0.1), (r * 0.94, -0.1), (r, -0.06), (r, 0.06), (r * 0.94, 0.1), (r * 0.62, 0.1)]
    lathe(prof, (x, y, z), rubber, 36, (math.pi / 2, 0, 0), flute=0.012, flutes=30)
    lathe([(0.0, 0.06), (r * 0.62, 0.05), (r * 0.62, 0.108), (r * 0.5, 0.075), (0.09, 0.085), (0.08, 0.12), (0, 0.125)], (x, y, z), gloss(CREAM, 0.25, 0.3), 28, (math.pi / 2, 0, 0))


def _jeep():
    """Marigold, dented, and parked for ever. It looks to the left."""
    begin("shed", "jeep", (3.2, 0, -1.35))
    body, trim = gloss("#e6a22e", 0.2, 0.22), gloss(CREAM, 0.25, 0.2)
    dark, steel = paint("#2f2b2c", 0.7), metal("#c4c0b4", 0.25)
    for x in (-0.82, 0.78):
        for z in (-0.5, 0.5):
            _wheel(x, 0.33, z)
    box((2.2, 0.1, 0.8), (0, 0.42, 0), dark, 0.02)
    # Tub, with the side cut down where people climb in
    side = [(-0.32, 0.45), (1.15, 0.45), (1.17, 0.98), (0.42, 0.98), (0.3, 0.72), (-0.16, 0.72), (-0.25, 1.02), (-0.36, 1.02)]
    for z in (-0.47, 0.47):
        prism(side, 0.05, (0, 0, z), body, 0.018)
    box((0.05, 0.52, 0.96), (1.15, 0.71, 0), body, 0.018)
    box((1.46, 0.05, 0.92), (0.42, 0.48, 0), dark, 0.01)
    # Bonnet, grille and lamps
    prism([(-1.2, 0.48), (-0.3, 0.48), (-0.3, 1.0), (-0.42, 1.02), (-1.14, 0.93), (-1.2, 0.88)], 0.76, (0, 0, 0), body, 0.045)
    for i in range(6):
        box((0.02, 0.28, 0.045), (-1.205, 0.69, -0.2 + i * 0.08), dark, 0.004)
    for z in (-0.29, 0.29):
        lathe([(0.0, 0.0), (0.085, 0.0), (0.1, 0.05), (0.07, 0.06)], (-1.19, 0.75, z), steel, 22, (0, 0, math.pi / 2))
        lathe([(0.075, 0.0), (0.05, 0.03), (0.0, 0.035)], (-1.245, 0.75, z), glow("#fff0c8", 1.5), 20, (0, 0, math.pi / 2))
    for z in (-0.5, 0.5):
        arch = lambda cx: [(cx + 0.47 * math.cos(a), 0.36 + 0.42 * math.sin(a)) for a in [math.pi * i / 12 for i in range(13)]] + [(cx - 0.4 * math.cos(a), 0.36 + 0.35 * math.sin(a)) for a in [math.pi * i / 12 for i in range(13)]]
        prism(arch(-0.82), 0.26, (0, 0, z), body, 0.012)
        prism(arch(0.78), 0.2, (0, 0, z), body, 0.012)
    box((0.09, 0.1, 1.14), (-1.3, 0.45, 0), steel, 0.025)
    box((0.08, 0.1, 1.1), (1.25, 0.47, 0), steel, 0.025)
    # Windscreen, folded back a little, with a crack in it
    for z in (-0.42, 0.42):
        rod((-0.36, 0.98, z), (-0.24, 1.42, z), 0.022, trim, 10)
    rod((-0.24, 1.42, -0.42), (-0.24, 1.42, 0.42), 0.022, trim, 10)
    rod((-0.36, 1.0, -0.42), (-0.36, 1.0, 0.42), 0.02, trim, 10)
    # Seats in striped canvas, and the wheel he steers with
    seat = canvas_mat("jeep_seat", CREAM, CORAL, 0.09, None)
    for z in (-0.21, 0.21):
        pillow((0.44, 0.15, 0.36), (0.22, 0.66, z), seat, square=0.4, n=14)
        pillow((0.14, 0.5, 0.36), (0.47, 0.88, z), seat, (0, 0, -0.16), 0.4, 14)
    ring = [(-0.13 + 0.05 * math.cos(a), 0.98 + 0.16 * math.cos(a), 0.2 + 0.17 * math.sin(a)) for a in [math.tau * i / 26 for i in range(27)]]
    pipe(ring, 0.016, dark, 9)
    rod((-0.13, 0.98, 0.2), (-0.32, 0.84, 0.2), 0.016, steel, 8)
    for a in (0.5, 2.6, 4.7):
        rod((-0.13, 0.98, 0.2), (-0.13 + 0.05 * math.cos(a), 0.98 + 0.16 * math.cos(a), 0.2 + 0.17 * math.sin(a)), 0.01, steel, 6)
    # Zebra on the door, because somebody had paint left over
    for i in range(6):
        x = 0.52 + i * 0.1
        prism([(x, 0.52), (x + 0.045, 0.52), (x + 0.075 + 0.015 * (i % 2), 0.92), (x + 0.03, 0.92)], 0.008, (0, 0, 0.5), gloss(CREAM, 0.25, 0.2), 0.003)
    # Canvas roll, jerrycan and a roof rack nobody fixed
    pipe([(1.0, 1.05, -0.4), (1.0, 1.05, 0.4)], 0.1, cloth("#c9b98a", "#a8966a"), 16)
    for z in (-0.22, 0.22):
        pipe([(1.0 + 0.103 * math.cos(a), 1.05 + 0.103 * math.sin(a), z) for a in [math.tau * i / 16 for i in range(17)]], 0.012, paint("#6b3f22"), 6)
    box((0.14, 0.4, 0.3), (1.29, 0.75, 0.15), gloss(TEAL, 0.35, 0.3), 0.035)


def cookhouse():
    plaster, tile = lime("cook_wall", "#f0bd78"), printed("cook_tiles", tiles("#4fa39c", "#e8dcc0", 4, 14, None), (0.6, 0.6), 0.2, 0.15)
    begin("cookhouse")
    slab(6.6, 12.2, 0, terracotta())
    hatch = (8.82, 10.62, 1.02, 2.25)
    wall(6.6, 12.2, 0, plaster, [hatch], tile, 1.35)
    ceiling(6.6, 12.2, 0, wood("#b98a58", "#7d5530"))
    divider(6.6, 0, plaster, tile, 1.35)
    white = paint(CREAM, 0.45, 0.25)
    for a, b in ((6.6, hatch[0]), (hatch[1], 12.2)):
        box((b - a, 0.05, 0.05), ((a + b) / 2, 1.37, C.BACK + 0.03), white, 0.012)
    frame(*hatch[:2], hatch[2], hatch[3], 0, paint(TEAL, 0.45, 0.3))
    for x in (7.9, 9.7, 11.5):
        pole((x, 2.92, C.BACK), (x, 2.92, C.FRONT), 0.07, DARK)
    C.pendant(9.75, C.H - C.SLAB, name="cookhouse")
    # An awning on the far side of the hatch, propped open
    awn = canvas_mat("awning", CREAM, CORAL, 0.15, None)
    sheet(lambda u, v: (hatch[0] - 0.05 + (hatch[1] - hatch[0] + 0.1) * u, 2.3 - 0.33 * (1 - v), C.BACK - 0.12 - 0.6 * (1 - v)), 20, 6, awn, thick=0.012)
    for i in range(12):
        x = hatch[0] - 0.05 + (hatch[1] - hatch[0] + 0.1) * (i + 0.5) / 12
        prism([(x - 0.077, 1.98), (x - 0.05, 1.88), (x, 1.85), (x + 0.05, 1.88), (x + 0.077, 1.98)], 0.01, (0, 0, C.BACK - 0.72), cloth(CORAL if i % 2 else CREAM), 0)
    # The counter below the hatch
    top, front = wood("#cda06a", "#94693c"), paint("#e9c77c", 0.45, 0.3)
    box((1.86, 0.06, 0.6), (9.74, 0.93, -2.2), top, 0.014)
    box((0.86, 0.88, 0.5), (9.28, 0.46, -2.24), front, 0.012)
    for x in (9.07, 9.49):
        box((0.38, 0.74, 0.025), (x, 0.48, -1.98), front, 0.012)
        lathe([(0, 0), (0.02, 0), (0.016, 0.025)], (x + (0.13 if x < 9.2 else -0.13), 0.7, -1.965), brass(), 12, (math.pi / 2, 0, 0))
    # Copper on a rail, spices on a shelf, a string of chillies and onions
    steel, copper = metal("#c4bfb2", 0.3), metal("#cf7440", 0.22)
    rod((7.66, 2.42, C.BACK + 0.12), (8.76, 2.42, C.BACK + 0.12), 0.014, brass(), 8)
    for i, (x, r, m) in enumerate(((7.78, 0.13, copper), (8.06, 0.1, steel), (8.33, 0.15, copper), (8.62, 0.09, copper))):
        rod((x, 2.42, C.BACK + 0.12), (x, 2.2, C.BACK + 0.1), 0.011, m, 7)
        lathe([(r, 0), (r, 0.045), (r * 0.94, 0.05), (r * 0.9, 0.012), (0, 0.01)], (x, 2.2 - r, C.BACK + 0.06), m, 26, (math.pi / 2, 0, 0))
    for k, (x, c) in enumerate(((10.72, "#d8321e"), (12.1, "#e7b980"))):
        for i in range(11):
            a = i * 2.2
            if k == 0:
                pipe([(x + 0.015 * math.cos(a), 2.6 - i * 0.055, C.BACK + 0.08), (x + 0.06 * math.cos(a), 2.54 - i * 0.055, C.BACK + 0.09 + 0.02 * math.sin(a)), (x + 0.08 * math.cos(a), 2.47 - i * 0.055, C.BACK + 0.09)], [0.014, 0.013, 0.002], gloss(c, 0.15), 7)
            else:
                pillow((0.085, 0.08, 0.085), (x - 0.03 + 0.045 * math.cos(a), 2.6 - i * 0.06, C.BACK + 0.09 + 0.03 * math.sin(a)), gloss(c, 0.35), square=1, n=8)
    hoist("cookhouse", 0)

    begin("cookhouse", "pantryshelf", (7.2, 0, -2.1))
    pine = paint("#e9c77c", 0.45, 0.35)
    box((0.86, 0.09, 0.56), (0, 0.05, 0), pine, 0.01)
    for x in (-0.41, 0.41):
        box((0.045, 1.95, 0.56), (x, 0.98, 0), pine, 0.01)
    box((0.92, 0.06, 0.62), (0, 1.97, 0), pine, 0.014)
    box((0.8, 1.9, 0.03), (0, 0.98, -0.26), paint("#c99a52", 0.6), 0)
    r = random.Random(6)
    for y in (0.1, 0.56, 1.0, 1.44):
        box((0.8, 0.035, 0.5), (0, y, 0), wood(*POLE), 0.006)
    for y, row in ((1.46, "jjtj"), (1.02, "tjjt"), (0.58, "bb")):
        for i, kind in enumerate(row):
            x = -0.29 + i * (0.19 if len(row) > 2 else 0.5) + (0.02 if len(row) > 2 else 0.04)
            c = r.choice([CORAL, GOLD, "#b8443a", "#8fb06a", SEA])
            if kind == "j":
                lathe([(0.06, 0), (0.068, 0.02), (0.068, 0.17), (0.05, 0.2)], (x, y, 0.06), gloss(c, 0.06, 0.03), 20)
                lathe([(0.055, 0.19), (0.062, 0.2), (0.062, 0.235)], (x, y, 0.06), brass(), 20)
            elif kind == "t":
                lathe([(0.065, 0), (0.07, 0.01), (0.07, 0.2), (0.064, 0.21)], (x, y, 0.06), gloss(c, 0.25, 0.2), 20)
                lathe([(0.071, 0.05), (0.071, 0.15)], (x, y, 0.06), paint(CREAM), 20)
            else:
                pillow((0.36, 0.34, 0.36), (x, y + 0.16, 0.03), cloth("#e6d2a2", "#cbb27c"), square=0.5, n=12, lump=0.12)
    # Mangoes in a basket below
    lathe([(0.26, 0.12), (0.33, 0.3), (0.34, 0.31), (0.31, 0.31)], (0, 0, 0.02), straw("x"), 28, squash=0.72)
    for i in range(9):
        a = i * 2.4
        pillow((0.15, 0.13, 0.12), (0.075 * math.sqrt(i) * math.cos(a), 0.36 - 0.008 * i, 0.02 + 0.055 * math.sqrt(i) * math.sin(a)), gloss(["#f2a33a", "#ea7a34", "#d9a23a"][i % 3], 0.25), (0, a, 0.2), 0.95, 10)

    begin("cookhouse", "stewpot", (8.35, 0, -2.05))
    iron = gloss("#33302f", 0.35, 0.3)
    box((0.9, 0.84, 0.6), (-0.13, 0.44, -0.08), iron, 0.025)
    box((0.96, 0.05, 0.66), (-0.13, 0.88, -0.07), iron, 0.015)
    box((0.42, 0.4, 0.03), (-0.28, 0.46, 0.225), gloss("#403b39", 0.3, 0.3), 0.02)
    rod((-0.45, 0.6, 0.27), (-0.11, 0.6, 0.27), 0.013, brass(), 8)
    box((0.26, 0.1, 0.012), (-0.28, 0.4, 0.243), glow("#ff8a3c", 1.8), 0.004)
    rod((-0.6, 0.78, 0.29), (0.34, 0.78, 0.29), 0.016, brass(), 10)
    lamp((-0.28, 0.42, 0.55), 5, "#ff8a40", 0.1)
    pipe([(-0.42, 0.9, -0.28), (-0.42, 2.98, -0.28)], 0.075, iron, 16)
    pot = gloss("#d9573a", 0.15, 0.12)
    lathe([(0.17, 0), (0.24, 0.03), (0.27, 0.12), (0.26, 0.24), (0.245, 0.27), (0.27, 0.285), (0.27, 0.3), (0.235, 0.3), (0.225, 0.22)], (0.06, 0.905, 0), pot, 34)
    lathe([(0.23, 0.24), (0.02, 0.25)], (0.06, 0.905, 0), gloss("#a65424", 0.2), 28)
    for i, c in enumerate(("#e88a30", "#7a9a3e", "#c0702e", "#e8a53c", "#8a3a20")):
        pillow((0.07, 0.04, 0.06), (0.06 + 0.11 * math.cos(i * 1.3), 1.158, 0.1 * math.sin(i * 1.3)), gloss(c, 0.3), square=0.7, n=8)
    for s in (-1, 1):
        pipe([(0.06 + s * 0.25, 1.1, -0.05), (0.06 + s * 0.33, 1.12, 0), (0.06 + s * 0.25, 1.1, 0.05)], 0.018, pot, 8)
    pipe([(0.12, 1.12, 0.02), (0.25, 1.4, 0.05)], 0.014, wood(*POLE, "y"), 8)

    bucket("cookhouse", "bucket_hatch", 9.25, 0.0, SEA, CREAM)

    begin("cookhouse", "breadbin", (10.15, 0, -2.1))
    C.drawers(0.84, 0.9, 0.5, (0, 0, -0.14), front, 3, brass(), 2, 0.05)
    # Flour sack and bread on the counter
    pillow((0.24, 0.3, 0.2), (0.24, 1.09, -0.08), cloth("#f3e9d2", "#dccba8"), square=0.5, n=14, lump=0.1)
    lathe([(0.02, 0.0), (0.05, 0.03), (0.09, 0.05)], (0.24, 1.23, -0.08), cloth("#f3e9d2"), 14, flute=0.2, flutes=7)
    for i in range(2):
        pillow((0.3, 0.12, 0.13), (-0.1, 1.02 + i * 0.09, -0.05 - i * 0.05), paint("#c98542", 0.6, 0.35), (0, 0.4 - i * 0.7, 0), 0.8, 14, 0.05)

    begin("cookhouse", "broomery", (11.05, 0, -2.05))
    m = paint("#d8643f", 0.45, 0.3)
    box((0.68, 2.05, 0.6), (0, 1.04, -0.08), m, 0.012)
    box((0.74, 0.07, 0.66), (0, 2.1, -0.07), paint(CREAM, 0.45, 0.25), 0.015)
    for s in (-1, 1):
        box((0.31, 1.9, 0.025), (s * 0.16, 1.04, 0.235), m, 0.01)
        for i in range(9):
            box((0.23, 0.035, 0.03), (s * 0.16, 1.16 + i * 0.085, 0.25), m, 0.004, (0.5, 0, 0))
        box((0.23, 0.7, 0.02), (s * 0.16, 0.6, 0.25), paint("#c4532f", 0.5, 0.3), 0.01)
        lathe([(0, 0), (0.022, 0), (0.016, 0.03)], (s * 0.045, 1.02, 0.25), brass(), 12, (math.pi / 2, 0, 0))
    # One broom that did not fit
    rod((0.42, 0.3, 0.1), (0.36, 1.75, 0.02), 0.014, wood(*POLE, "y"), 8)
    lathe([(0.1, 0.02), (0.08, 0.2), (0.03, 0.33)], (0.425, 0, 0.1), straw("y"), 18, squash=0.5)


def veranda():
    begin("veranda")
    decking("veranda", 0, 12.2, 20.0)
    divider(12.2, 0, lime("cook_wall", "#f0bd78"), lime("ver_low", "#d8794c"), 1.0)
    railing(0, 13.75, 14.65)
    railing(0, 18.55, 19.3)
    for x in (12.42, 15.0, 18.4, 19.85):
        pole((x, 0, C.BACK + 0.06), (x, 3.05, C.BACK + 0.06), 0.085, DARK)
        lashing(x, 2.86, C.BACK + 0.06, 0.1)
    for a, b in ((12.42, 1), (15.0, -1), (18.4, 1), (19.85, -1)):
        pole((a, 2.35, C.BACK + 0.06), (a + b * 0.55, 3.0, C.BACK + 0.06), 0.045, DARK)
    ceiling(12.2, 20.0, 0, straw("x"))
    for x in (13.2, 14.4, 19.0):
        pole((x, 2.93, C.BACK), (x, 2.93, C.FRONT), 0.06, DARK)
    lantern(13.75, 2.18, -1.5, 34, 0.5)
    lantern(18.9, 2.18, -1.2, 32, 0.5)
    lantern(15.02, 1.75, C.BACK + 0.22, 20)
    bougainvillea([(12.4, 2.9, C.BACK + 0.12), (12.9, 2.78, C.BACK + 0.14), (13.5, 2.88, C.BACK + 0.12), (14.2, 2.76, C.BACK + 0.14), (15.0, 2.86, C.BACK + 0.14)], 3, 1.5)
    rug("veranda_rug", 14.15, 0, 0.25, 2.3, 1.05, 1)

    begin("veranda", "lilypond", (12.95, 0, -1.45))
    r = random.Random(2)
    for i in range(18):
        a = i * math.tau / 18
        pillow((0.25, 0.42, 0.24), (0.58 * math.cos(a), 0.17, 0.58 * 0.82 * math.sin(a)), paint(r.choice(["#c9a27a", "#b98a66", "#d8b48c", "#a87f62"]), 0.8, 0.3), (0, -a + math.pi / 2, 0), 0.55, 12, 0.12)
    lathe([(0.54, 0.0), (0.54, 0.29)], (0, 0, 0), gloss("#3f9aa0", 0.04, 0.02), 40, squash=0.82)
    for i, (x, z, s) in enumerate(((-0.25, 0.1, 0.13), (0.05, -0.2, 0.11), (0.28, 0.14, 0.14), (0.02, 0.24, 0.09))):
        pts = [(0, 0, 0)] + [(s * math.cos(a), 0, s * math.sin(a)) for a in [0.3 + 5.7 * j / 16 for j in range(17)]]
        mesh([(x + p[0], 0.302 + i * 0.001, z + p[2]) for p in pts], [(0, j + 2, j + 1) for j in range(16)], leaf("#6fae58", "#44803f"), closed=False)
    for x, z in ((-0.12, 0.04), (0.2, -0.08)):
        for ring, (n, tilt, ln) in enumerate(((8, 0.5, 0.1), (6, 1.0, 0.085))):
            for j in range(n):
                a = j * math.tau / n + ring * 0.4
                d = Vector((math.cos(a) * math.cos(tilt), math.sin(tilt), math.sin(a) * math.cos(tilt))) * ln
                w = Vector((-math.sin(a), 0, math.cos(a))) * ln * 0.3
                p = Vector((x, 0.31, z))
                mesh([tuple(p), tuple(p + d * 0.55 + w), tuple(p + d), tuple(p + d * 0.55 - w)], [(0, 1, 2, 3)], gloss("#f7b8cc" if ring == 0 else "#fff0ea", 0.4), closed=False)
        pillow((0.03, 0.03, 0.03), (x, 0.335, z), gloss(GOLD), square=1, n=8)
    # A stone frog that spouts
    pillow((0.24, 0.2, 0.22), (-0.05, 0.47, -0.44), paint("#8fae7c", 0.6, 0.35), square=0.9, n=14)
    for s in (-1, 1):
        pillow((0.08, 0.08, 0.08), (-0.05 + s * 0.06, 0.58, -0.39), paint("#8fae7c", 0.6, 0.35), square=1, n=10)
        pillow((0.035, 0.04, 0.03), (-0.05 + s * 0.062, 0.59, -0.352), gloss("#2a2422", 0.1), square=1, n=8)
    pipe([(-0.05, 0.47, -0.34), (-0.05, 0.5, -0.24), (-0.05, 0.42, -0.14), (-0.05, 0.3, -0.1)], [0.014, 0.012, 0.012, 0.016], gloss("#d6f0f0", 0.05), 8)

    begin("veranda", "buffet", (14.1, 0, -1.7))
    linen = cloth("#f7efdc", "#e6d8b8", 120)
    def drape(u, v):
        a = u * math.tau
        k = 0.03 * math.sin(a * 13) * (1 - v)
        e = lambda t, p: math.copysign(abs(t) ** p, t)
        return ((0.5 + k) * e(math.cos(a), 0.45), 0.16 + 0.68 * v, -(0.32 + k) * e(math.sin(a), 0.45))
    sheet(drape, 120, 6, linen, thick=0.006)
    box((1.0, 0.03, 0.64), (0, 0.845, 0), linen, 0.012)
    box((0.3, 0.012, 0.66), (0, 0.865, 0), canvas_mat("runner", CORAL, GOLD, 0.05, None), 0.004)
    silver = metal("#d5d0c4", 0.18)
    lathe([(0.17, 0), (0.18, 0.012), (0.16, 0.02), (0.155, 0.08), (0.11, 0.16), (0.03, 0.2)], (-0.32, 0.86, -0.06), silver, 30)
    lathe([(0.018, 0), (0.022, 0.02), (0, 0.035)], (-0.32, 1.055, -0.06), brass(), 12)
    # Fruit on a stand: pineapple, bananas, melon
    lathe([(0.09, 0), (0.02, 0.03), (0.02, 0.13), (0.19, 0.16), (0.2, 0.175), (0.02, 0.17)], (0.05, 0.86, -0.1), gloss(CREAM, 0.12), 28)
    lathe([(0.03, 0), (0.07, 0.03), (0.085, 0.1), (0.075, 0.18), (0.03, 0.21)], (0.05, 1.03, -0.14), paint("#d9942e", 0.6, 0.45, 0.8), 22, flute=0.06, flutes=9)
    for i in range(11):
        a = i * 2.4
        pipe([(0.05, 1.22, -0.14), (0.05 + 0.04 * math.cos(a), 1.3, -0.14 + 0.04 * math.sin(a)), (0.05 + 0.09 * math.cos(a), 1.34 + 0.006 * i, -0.14 + 0.09 * math.sin(a))], [0.014, 0.012, 0.002], leaf("#6f9a48", "#44733a"), 5)
    for i in range(4):
        pipe([(-0.06 + i * 0.012, 1.05, -0.0 + i * 0.022), (-0.03 + i * 0.012, 1.05, 0.05 + i * 0.012), (0.06 + i * 0.01, 1.055, 0.07 + i * 0.006), (0.13, 1.09, 0.04)], [0.012, 0.022, 0.022, 0.008], gloss("#f2cb3c", 0.35), 9)
    for i in range(3):
        pillow((0.085, 0.085, 0.085), (0.14 - 0.05 * i, 1.07, -0.12 - 0.06 * (i % 2)), gloss(["#d8472e", "#ea8a34", "#b8c24a"][i], 0.25), square=1, n=10)
    # Sandwiches: thirty-nine gone, one left
    lathe([(0.15, 0), (0.17, 0.012), (0.02, 0.01)], (0.34, 0.862, 0.04), gloss(SEA, 0.15), 28)
    prism([(-0.05, 0), (0.05, 0), (0.0, 0.08)], 0.05, (0.34, 0.875, 0.04), paint("#f1dfb4", 0.8), 0.006)
    for i in range(5):
        pillow((0.02, 0.01, 0.02), (0.34 + 0.09 * math.cos(i * 1.4), 0.878, 0.04 + 0.08 * math.sin(i * 1.4)), paint("#e2c68c"), square=0.8, n=6)

    bucket("veranda", "bucket_veranda", 14.95, 0.0, CORAL, GOLD)
    begin("veranda", at=(14.95, 0, -2.3))
    pole((0.0, 0, -0.05), (0.0, 0.97, -0.05), 0.075, DARK)
    lathe([(0.17, 0), (0.17, 0.03)], (0, 0.95, 0), wood(*POLE), 20)

    _stairs()
    begin("veranda", "stairnook", (15.9, 0, -0.79))
    C.door(0.62, 1.7, (0, 0.02, 0.01), paint(CORAL, 0.45, 0.3), brass(), 1, 2)
    for i in range(3):
        lathe([(0.03, 0), (0.03, 0.006)], (0, 1.52 - i * 0.075, 0.035), paint("#3a2018", 0.9), 14, (math.pi / 2, 0, 0))

    begin("veranda", "bootscraper", (18.75, 0, -2.0))
    pine = wood(*POLE)
    box((0.72, 0.05, 0.34), (0, 0.42, 0), pine, 0.012)
    for x in (-0.3, 0.3):
        box((0.06, 0.4, 0.3), (x, 0.2, 0), wood(*DARK, "y"), 0.012)
    mud = paint("#6d4227", 0.6, 0.4)
    for x, c, t in ((-0.2, TEAL, 0.1), (-0.05, TEAL, -0.12), (0.17, GOLD, 0.2), (0.3, GOLD, -0.05)):
        m = gloss(c, 0.3, 0.3)
        y = 0.445
        lathe([(0.052, 0.05), (0.056, 0.12), (0.066, 0.3), (0.07, 0.31), (0.06, 0.31)], (x, y, -0.03), m, 18)
        pillow((0.105, 0.09, 0.24), (x + t * 0.1, y + 0.045, 0.035), m, (0, t, 0), 0.7, 12)
        pillow((0.115, 0.045, 0.25), (x + t * 0.1, y + 0.018, 0.035), mud, (0, t, 0), 0.8, 12, 0.2)
        pillow((0.09, 0.07, 0.09), (x + t * 0.15, y + 0.05, 0.12), mud, square=0.9, n=10, lump=0.3)
    lathe([(0.15, 0.0), (0.18, 0.2), (0.19, 0.21), (0.16, 0.21)], (0.0, 0.0, 0.05), metal("#a8aca4", 0.4), 24)
    lathe([(0.165, 0.17), (0.02, 0.19)], (0.0, 0.0, 0.05), gloss("#6d4227", 0.25), 20)

    begin("veranda", "track", (19.5, 0, -1.2))
    pole((0.12, 0, -0.55), (0.12, 2.1, -0.55), 0.055)
    for y, t, c, a in ((1.86, "WAY OUT", TEAL, 0.05), (1.56, "LIONS", CORAL, -0.05), (1.26, "ALSO LIONS", GOLD, 0.03)):
        prism([(-0.42, -0.12), (0.32, -0.12), (0.45, 0), (0.32, 0.12), (-0.42, 0.12)], 0.04, (0.1, y, -0.47), paint(c, 0.6, 0.35), 0.01, (0, 0, a))
        panel(0.62, 0.16, (0.05, y, -0.447), flat("way_" + t, _word(t, "#fbf0d6" if c != GOLD else "#3a2a1c", c, (330, 84), 50 if len(t) > 8 else 60), 0.6), (0, 0, a))


def _stairs():
    begin("veranda", "stairs")
    x0, x1 = STAIRS
    z0, z1, n = -1.8, -0.8, 14
    run, rise = (x1 - x0) / n, C.H / n
    tread, riser = wood(*POLE, "z"), paint(CREAM, 0.5, 0.3)
    for i in range(n):
        x, y = x0 + run * i, rise * (i + 1)
        box((0.02, rise, z1 - z0), (x - 0.01, y - rise / 2, (z0 + z1) / 2), riser, 0)
        box((-run + 0.045, 0.04, z1 - z0 + 0.05), (x + run / 2 + 0.02, y - 0.02, (z0 + z1) / 2 + 0.02), tread, 0.008)
    side = [(x1, C.H - 0.04), (x1, 0), (x0, 0)]
    for i in range(n):
        side += [(x0 + run * i, rise * (i + 1) - 0.04), (x0 + run * (i + 1), rise * (i + 1) - 0.04)]
    from cabin import planks
    prism(side[:-1], 0.05, (0, 0, z1 - 0.03), printed("stair_side", planks("#3f8a84", seed=8), (1.2, 0.6), 0.6, 0.25), 0)
    for i in range(0, n - 3, 2):
        pole((x0 + run * (i + 0.5), rise * (i + 1), z1 - 0.04), (x0 + run * (i + 0.5), rise * (i + 1) + 0.8, z1 - 0.04), 0.022)
    rail = cloth("#d2b883", "#a58a55", 40)
    rod((x0 + run * 0.1, rise * 0.6 + 0.82, z1 - 0.04), (x0 + run * (n - 3.2), rise * (n - 2.7) + 0.82, z1 - 0.04), 0.036, rail, 12)
    pole((x0 + 0.03, 0, z1 - 0.04), (x0 + 0.03, 1.2, z1 - 0.04), 0.065)
    lathe([(0.02, 0), (0.075, 0.05), (0.075, 0.09), (0, 0.15)], (x0 + 0.03, 1.18, z1 - 0.04), gloss(CORAL, 0.3), 18)


# --- Above ------------------------------------------------------------------

def tent():
    y = C.H
    begin("tent", at=(0, 0, 0))
    stripe, plain = canvas_mat(), cloth("#e9dcbb", "#d8c89f", 120)
    decking("tent", 1, 0, 6.6, ("#c79a66", "#8a6236"))
    opening = (2.35, 4.4, 0.95, 2.3)
    wall(0, 6.6, 1, stripe, [opening], None)
    divider(6.6, 1, stripe, stripe, 0.95)
    begin("tent", at=(0, y, 0))
    ceiling_y = C.H - C.SLAB
    # The roof billows between its poles
    for i in range(4):
        a, b = 6.6 * i / 4, 6.6 * (i + 1) / 4
        if i == 0:
            a = 1.12  # the ladder comes up beside it
        sheet(lambda u, v, a=a, b=b: (a + (b - a) * u, ceiling_y - 0.03 - 0.2 * math.sin(math.pi * u), C.BACK + 0.0 + 3.95 * v), 14, 4, plain, thick=0.01)
        n = 7
        for k in range(n):
            p, q = a + (b - a) * k / n, a + (b - a) * (k + 1) / n
            t = lambda x: ceiling_y - 0.03 - 0.2 * math.sin(math.pi * (x - a) / (b - a))
            m = (p + q) / 2
            prism([(p, t(p) + 0.01), (p + 0.02, t(p) - 0.13), (m, t(m) - 0.19), (q - 0.02, t(q) - 0.13), (q, t(q) + 0.01)], 0.012, (0, 0, C.FRONT - 0.03), cloth([CORAL, CREAM][k % 2]), 0)
    for x in (0.12, 6.45):
        pole((x, 0, C.BACK + 0.1), (x, 3.0, C.BACK + 0.1), 0.05)
    # Rolled-up flap with ties, and what it lets in
    box((opening[1] - opening[0] + 0.12, 0.05, 0.05), ((opening[0] + opening[1]) / 2, opening[2] - 0.02, C.BACK + 0.02), paint(GOLD, 0.6), 0.01)
    pipe([(opening[0] - 0.06, opening[3] + 0.08, C.BACK + 0.09), ((opening[0] + opening[1]) / 2, opening[3] + 0.06, C.BACK + 0.09), (opening[1] + 0.06, opening[3] + 0.08, C.BACK + 0.09)], 0.085, stripe, 16)
    for x in (opening[0] + 0.25, (opening[0] + opening[1]) / 2, opening[1] - 0.25):
        pipe([(x + 0.09 * math.cos(a) * 0.2, opening[3] + 0.07 + 0.093 * math.sin(a), C.BACK + 0.09 + 0.093 * math.cos(a)) for a in [math.tau * i / 14 for i in range(15)]], 0.012, cloth(CORAL), 6)
        rod((x, opening[3], C.BACK + 0.17), (x + 0.03, opening[3] - 0.2, C.BACK + 0.18), 0.01, cloth(CORAL), 6)
    net = cloth("#e8f2ea", None, 60)
    for x in [opening[0] + 0.02 + i * (opening[1] - opening[0] - 0.04) / 3 for i in range(4)]:
        rod((x, opening[2], C.BACK - 0.03), (x, opening[3], C.BACK - 0.03), 0.012, paint(CREAM), 6)
    ladder_top = wood(*POLE, "y")
    for s in (-0.21, 0.21):
        rod((0.6 + s, 0, -1.62), (0.6 + s, 0.8, -1.62), 0.034, ladder_top, 12)
    lantern(2.05, 1.95, -1.7, 30, 0.7)
    lantern(5.15, 2.25, -0.95, 26, 0.45)
    lamp((3.6, 2.35, -0.4), 34, "#ffc685", 0.3)
    rug("tent_rug", 3.45, 0, 0.12, 3.1, 1.15, 2, (TEAL, "#e8b04a", CORAL, CREAM, "#8a3a4a"))
    # Souvenirs: a watercolour of a rhino's better side, pinned to the canvas
    C.picture((5.95, 1.98, 0), 0.5, 0.4, 131, image=_sketch())

    begin("tent", "travelchest", (1.5, y, -2.0))
    hide = paint("#b8683a", 0.55, 0.4)
    box((0.9, 0.46, 0.52), (0, 0.26, 0), hide, 0.03)
    sheet(lambda u, v: ((u - 0.5) * 0.92, 0.49 + 0.13 * math.sin(math.pi * v), 0.27 - 0.54 * v), 4, 14, hide, thick=0.02)
    for x in (-0.3, 0.3):
        box((0.07, 0.5, 0.54), (x, 0.26, 0), paint("#6b3a20", 0.5), 0.008)
        sheet(lambda u, v, x=x: (x + (u - 0.5) * 0.07, 0.497 + 0.135 * math.sin(math.pi * v), 0.275 - 0.55 * v), 2, 14, paint("#6b3a20", 0.5), thick=0.02)
        box((0.08, 0.07, 0.02), (x, 0.47, 0.275), brass(), 0.006)
    for cx, cy, t, c in ((-0.05, 0.2, "NILE", SEA), (0.12, 0.31, "POLE", GOLD)):
        panel(0.19, 0.12, (cx, cy, 0.272), flat("label_" + t, _word(t, "#33261c", c, (170, 106), 58), 0.7), (0, 0, 0.12 if t == "NILE" else -0.15))
    # Ostrich feathers in a vase on top
    lathe([(0.05, 0), (0.08, 0.06), (0.06, 0.17), (0.035, 0.21), (0.045, 0.24)], (0.26, 0.61, -0.03), gloss(SEA, 0.15), 20)
    for i in range(5):
        a = -0.5 + i * 0.25
        c = cloth(["#fbf4e4", "#f0b7a0", "#fbf4e4", "#f3d9b0", "#fbf4e4"][i], None, 60)
        spine = [(0.26 + 0.42 * math.sin(a) * t * t, 0.84 + 0.55 * math.cos(a) * t, -0.03 + 0.05 * math.sin(i * 2) * t) for t in [j / 9 for j in range(10)]]
        pipe(spine, 0.005, paint("#e6d8b8"), 5)
        for j in range(3, 10):
            p = Vector(spine[j])
            for s in (-1, 1):
                w = 0.1 * math.sin(math.pi * (j - 2) / 8)
                tip = p + Vector((s * w * math.cos(a), 0.05 - s * w * math.sin(a), 0.03))
                pipe([tuple(p), tuple(p.lerp(tip, 0.6) + Vector((0, 0.015, 0))), tuple(tip)], [0.02, 0.022, 0.004], c, 6)

    begin("tent", "netbed", (3.35, y, -1.7))
    bed, white = wood(*DARK), cloth("#f7f0e0", "#e4d9c0", 130)
    for x in (-0.98, 0.98):
        for z in (-0.6, 0.6):
            pole((x, 0, z), (x, 2.32 if z < 0 else 2.32, z), 0.036, DARK)
    box((1.96, 0.16, 1.22), (0, 0.3, 0), bed, 0.02)
    pillow((1.94, 0.26, 1.2), (0, 0.45, 0), white, square=0.18, n=20)
    blanket = printed("bed_blanket", _weave(), (0.42, 0.42), 0.95, 0.12, 0.2)
    pillow((1.3, 0.16, 1.26), (0.32, 0.55, 0.01), blanket, square=0.2, n=24, lump=0.08)
    sheet(lambda u, v: (-0.33 + 1.28 * u, 0.12 + 0.42 * v + 0.01 * math.sin(u * 19), 0.63 + 0.015 * math.sin(u * 23)), 30, 5, blanket, thick=0.012)
    for i, c in enumerate((white, cloth(CORAL))):
        pillow((0.42, 0.2, 0.62 - i * 0.2), (-0.68 + i * 0.2, 0.66 + i * 0.08, -0.04), c, (0, 0, -0.35), 0.5, 14, 0.05, 0.25)
    # The net is gathered to the posts by day, so all of him can be seen
    for x in (-0.98, 0.98):
        for z in (-0.6, 0.6):
            rod((x * 0.99, 2.3, -0.6), (x * 0.99, 2.3, 0.6), 0.02, bed, 8)
    for z in (-0.6, 0.6):
        rod((-1.0, 2.3, z), (1.0, 2.3, z), 0.02, bed, 8)
        s = 1 if z > 0 else -1
        sheet(lambda u, v, z=z: (-0.99 + 1.98 * u, 2.31 - 0.13 * (1 - v) - 0.16 * math.sin(math.pi * (u * 3 % 1)) * (1 - v), z + 0.02 * math.sin(u * 60)), 60, 5, net, thick=0.004)
    for x in (-1, 1):
        for z in (0.6, -0.6):
            prof = [(0.05, 0.35), (0.12, 0.7), (0.035, 1.12), (0.1, 1.5), (0.14, 2.0), (0.16, 2.3)]
            lathe(prof, (x * 0.94, 0, z), net, 22, flute=0.18, flutes=8, squash=0.75)
            lathe([(0.045, 1.09), (0.05, 1.12), (0.045, 1.15)], (x * 0.94, 0, z), cloth(CORAL), 14)

    begin("tent", "canvasrail", (5.1, y, -2.0))
    for x in (-0.36, 0.36):
        pole((x, 0, 0.2), (x, 1.86, 0.2), 0.024)
        pole((x, 0, -0.24), (x, 1.86, -0.24), 0.024)
    m = canvas_mat("wardrobe_canvas", "#e8a33c", CREAM, 0.12, None)
    sheet(lambda u, v: (-0.37 + 0.74 * u, 0.12 + 1.72 * v, 0.225 + 0.03 * math.sin(u * math.tau * 3) * (1 - 0.5 * v)), 40, 8, m, thick=0.012)
    for s in (-1, 1):
        sheet(lambda u, v, s=s: (s * 0.37, 0.12 + 1.72 * v, 0.22 - 0.46 * u), 4, 4, m, thick=0.012)
    box((0.8, 0.05, 0.52), (0, 1.87, -0.02), wood(*POLE), 0.012)
    box((0.03, 1.66, 0.012), (0.03, 0.96, 0.265), brass(), 0.004)
    # On top: a hat box and a rolled mattress
    lathe([(0.17, 0), (0.17, 0.17), (0.18, 0.175), (0.18, 0.23), (0.165, 0.235)], (-0.16, 1.9, -0.02), paint(CORAL, 0.6), 26)
    pipe([(0.2, 1.99, -0.2), (0.2, 1.99, 0.18)], 0.09, canvas_mat("mattress", CREAM, TEAL, 0.04, None), 16)

    begin("tent", "washstand", (5.95, y, -2.15))
    box((0.6, 0.04, 0.42), (0, 0.8, 0), bed, 0.01)
    for x in (-0.26, 0.26):
        for z in (-0.17, 0.17):
            pole((x, 0, z), (x, 0.8, z), 0.024, DARK)
    box((0.54, 0.03, 0.36), (0, 0.26, 0), bed, 0.008)
    for i, (x, c, h) in enumerate(((-0.2, "#cfe6d8", 0.24), (0.0, "#f2dca8", 0.29), (0.19, "#cfe0ea", 0.2))):
        lathe([(0.075, 0), (0.08, 0.01), (0.08, h), (0.06, h + 0.03)], (x, 0.82, 0.02), gloss(c, 0.04, 0.02), 24)
        lathe([(0.055, h + 0.02), (0.062, h + 0.03), (0.06, h + 0.075), (0.03, h + 0.09)], (x, 0.82, 0.02), wood("#c99b62", "#8d6536"), 18)
        dark = gloss(["#7a3b22", "#2f5a4a", "#6a2f5a"][i], 0.2)
        for j in range(7):
            a = j * 2.1
            pillow((0.035, 0.018, 0.02), (x + 0.045 * math.cos(a), 0.85 + 0.022 * j, 0.1), dark, (0, 0, a), 0.9, 8)
        box((0.07, 0.045, 0.004), (x, 0.875, 0.102), paint(CREAM), 0.002)


def _weave():
    im, d = canvas(256, 256, "#2f7f7c")
    for y, c, t in ((0, CORAL, 34), (52, CREAM, 10), (74, GOLD, 22), (110, "#8a3a4a", 12), (136, CREAM, 10), (170, CORAL, 40), (226, GOLD, 12)):
        d.rectangle((0, y, 256, y + t), fill=c)
    for i in range(8):
        x = i * 32
        d.polygon([(x, 187), (x + 16, 174), (x + 32, 187), (x + 16, 203)], fill=CREAM)
    return im


def _sketch():
    im, d = canvas(260, 200, "#f3e6c8")
    d.rectangle((0, 130, 260, 200), fill="#e0bd78")
    d.ellipse((60, 62, 190, 150), fill="#9a93a0")
    d.rectangle((78, 120, 100, 172), fill="#8a8390")
    d.rectangle((150, 120, 172, 172), fill="#8a8390")
    d.line((66, 90, 48, 118, 54, 134), fill="#7a7380", width=5)
    d.ellipse((180, 28, 214, 62), fill="#f0a050")
    return im.filter(ImageFilter.GaussianBlur(1.2))


def bathdeck():
    y = C.H
    begin("bathdeck")
    decking("bathdeck", 1, 6.6, 12.4)
    railing(1, 6.75, 11.35)
    begin("bathdeck", at=(0, y, 0))
    for x in (9.5, 12.3):
        pole((x, 0, C.BACK + 0.06), (x, 3.05, C.BACK + 0.06), 0.075, DARK)
    # Open beams over the bath, with a creeper
    for z in (C.BACK + 0.08, -0.9, 0.7):
        pole((9.6, 3.02, z), (12.45, 3.02, z), 0.06, DARK)
    for x in (10.0, 10.8, 11.6):
        pole((x, 3.12, C.BACK), (x, 3.12, C.FRONT), 0.045)
    bougainvillea([(9.7, 2.98, C.BACK + 0.16), (10.3, 2.86, C.BACK + 0.2), (11.0, 3.0, C.BACK + 0.18), (11.7, 2.86, C.BACK + 0.2), (12.35, 2.98, C.BACK + 0.16)], 8, 1.7)
    bougainvillea([(12.33, 2.9, C.BACK + 0.14), (12.3, 2.3, C.BACK + 0.16), (12.36, 1.7, C.BACK + 0.14)], 9, 1.2)
    lantern(8.95, 2.2, -1.5, 30, 0.55)
    lantern(11.05, 2.3, -1.0, 32, 0.6)
    begin("bathdeck")
    ladder(7.3, 1)
    hoist("bathdeck", y)
    begin("bathdeck", at=(0, y, 0))
    plant(6.95, 0, -2.05, "aloe", 1.0, 3, TEAL)
    mat = canvas_mat("bathmat", CREAM, CORAL, 0.06, None)
    box((1.1, 0.02, 0.55), (9.8, 0.012, -0.35), mat, 0.008)
    # Stool with soap, a brush and somebody else's towel
    lathe([(0.17, 0.4), (0.18, 0.41), (0.18, 0.45), (0.16, 0.46)], (8.78, 0, -1.0), wood(*POLE), 24)
    for a in (0.4, 2.5, 4.6):
        rod((8.78 + 0.1 * math.cos(a), 0.42, -1.0 + 0.1 * math.sin(a)), (8.78 + 0.17 * math.cos(a), 0, -1.0 + 0.17 * math.sin(a)), 0.016, wood(*DARK, "y"), 8)
    pillow((0.13, 0.05, 0.09), (8.72, 0.485, -0.97), gloss("#f2b7a8", 0.3), square=0.5, n=10)
    for i, c in enumerate((SEA, CREAM)):
        box((0.2, 0.05, 0.17), (8.83, 0.49 + i * 0.05, -1.04), cloth(c), 0.02)

    begin("bathdeck", "reedscreen", (8.35, y, -1.9))
    reed = straw("y")
    for i, (x, a) in enumerate(((-0.42, 0.35), (0.0, -0.3), (0.42, 0.35))):
        for s in (-0.2, 0.2):
            c, k = math.cos(a), math.sin(a)
            pole((x + s * c, 0, -s * k), (x + s * c, 1.86, -s * k), 0.022)
        n = 16
        for j in range(n):
            t = -0.18 + 0.36 * j / (n - 1)
            rod((x + t * math.cos(a), 0.12, -t * math.sin(a)), (x + t * math.cos(a), 1.78, -t * math.sin(a)), 0.014, reed, 6)
        for h, col in ((0.3, CORAL), (0.95, TEAL), (1.62, CORAL)):
            box((0.4, 0.045, 0.045), (x, h, 0), cloth(col), 0.01, (0, a, 0))
    C.towel(-0.4, 1.86, 0.06, 0.32, 0.6, canvas_mat("screen_towel", CREAM, SEA, 0.05, None))

    begin("bathdeck", "coppertub", (9.75, y, -1.5))
    copper, inside = metal("#d17a45", 0.2), metal("#e9d2b0", 0.3)
    def hull(u, v):
        a = u * math.tau
        long, wide = 0.56 + 0.15 * v ** 1.5, 0.3 + 0.12 * v
        rise = 0.62 + 0.13 * abs(math.cos(a)) ** 3
        return long * math.cos(a), 0.1 + (rise - 0.1) * v, -wide * math.sin(a)
    sheet(hull, 56, 12, copper, thick=0.02)
    pipe([(lambda p: (p[0], p[1], p[2]))(hull(i / 56, 1.0)) for i in range(57)], 0.026, copper, 10)
    lathe([(0.02, 0.08), (0.56, 0.1), (0.57, 0.12)], (0, 0, 0), copper, 40, squash=0.55)
    lathe([(0.02, 0.5), (0.6, 0.5)], (0, 0, 0), gloss("#7fc4c0", 0.05, 0.02), 40, squash=0.6)
    r = random.Random(12)
    for i in range(46):
        a, k = r.uniform(0, math.tau), r.uniform(0.25, 1.0)
        s = r.uniform(0.05, 0.12)
        pillow((s, s * 0.7, s), (0.54 * k * math.cos(a), 0.52 + r.uniform(0, 0.03), 0.31 * k * math.sin(a)), gloss("#f6fbf6", 0.15, 0), square=1, n=8)
    for x in (-0.4, 0.4):
        for z in (-0.17, 0.17):
            pipe([(x, 0.13, z), (x * 1.12, 0.07, z * 1.25), (x * 1.18, 0.02, z * 1.3)], [0.035, 0.03, 0.045], brass(), 10)
    pipe([(0.66, 0, -0.42), (0.66, 0.95, -0.42), (0.6, 1.02, -0.36), (0.5, 1.0, -0.26), (0.48, 0.92, -0.24)], 0.022, copper, 10)
    lathe([(0.0, 0), (0.05, 0), (0.05, 0.02)], (0.66, 0.8, -0.38), gloss(CORAL, 0.3), 12, (math.pi / 2, 0, 0))

    bucket("bathdeck", "bucket_bath", 10.75, y, GOLD, TEAL)


def lounge():
    y = C.H
    begin("lounge")
    decking("lounge", 1, 12.4, 20.0)
    railing(1, 12.6, 19.8)
    begin("lounge", at=(0, y, 0))
    canvas_ = canvas_mat()
    # Post and beam where the bath deck ends
    for z in (C.LANE + 0.03,):
        box((0.2, 2.25, 0.1), (12.4, 1.125, z), wood(*DARK, "y"), 0.015)
        box((0.2, 0.12, C.FRONT - C.LANE), (12.4, 2.28, (C.FRONT + C.LANE) / 2), wood(*DARK, "z"), 0.015)
    sheet(lambda u, v: (12.4, 0.02 + 2.24 * v, C.LANE - 0.02 - (C.LANE - C.BACK) * u + 0.0), 10, 6, canvas_, thick=0.03)
    # A sail for shade, and lights along it
    sheet(lambda u, v: (12.5 + 5.6 * u * (1 - 0.12 * v), 2.95 + 0.25 * u - 0.3 * math.sin(math.pi * u) * math.sin(math.pi * v) + 0.2 * v, C.BACK - 0.1 + 2.3 * (1 - v) * (1 - 0.35 * u)), 30, 12, cloth("#e98a52", "#dc7442", 120), thick=0.012)
    pole((18.35, 0, C.BACK + 0.07), (18.35, 3.35, C.BACK + 0.07), 0.055, DARK)
    pole((19.88, 0, C.BACK + 0.07), (19.88, 2.5, C.BACK + 0.07), 0.05, DARK)
    line = lambda t: (12.45 + 7.4 * t, 2.62 - 0.26 * abs(math.sin(t * math.pi * 3)), C.BACK + 0.2)
    pipe([line(i / 60) for i in range(61)], 0.007, paint("#3a3024"), 6)
    for i in range(1, 17):
        px, py, pz = line(i / 17)
        lathe([(0.014, 0.0), (0.03, -0.03), (0.036, -0.06), (0.02, -0.09)], (px, py, pz), glow(["#ffcb7a", "#ffb35c", "#ffdf9e"][i % 3], 2.6), 12)
    for x in (13.6, 15.8, 18.0):
        lamp((x, 2.2, C.BACK + 0.8), 30, "#ffc07c", 0.25)
    # Round the stairwell
    for x in (15.12, 16.6, 18.28):
        pole((x, 0, -1.86), (x, 0.9, -1.86), 0.04)
    pole((15.06, 0.86, -1.86), (18.34, 0.86, -1.86), 0.034)
    pole((15.06, 0.45, -1.86), (18.34, 0.45, -1.86), 0.024, DARK)
    rug("deck_rug", 13.55, 0, 0.15, 1.7, 1.05, 4, (GOLD, CREAM, TEAL, CORAL, "#8a3a4a"))
    # Sundowners on a tray
    lathe([(0.03, 0.42), (0.27, 0.44), (0.28, 0.46), (0.27, 0.455)], (14.18, 0, -0.98), metal("#d8a24a", 0.25), 30)
    for a in (0.3, 2.4, 4.5):
        rod((14.18 + 0.16 * math.cos(a), 0.44, -0.98 + 0.16 * math.sin(a)), (14.18 + 0.2 * math.cos(a + 1.1), 0, -0.98 + 0.2 * math.sin(a + 1.1)), 0.014, wood(*DARK, "y"), 8)
    for x, c in ((14.08, "#f08a3c"), (14.27, "#e8536a")):
        lathe([(0.035, 0), (0.036, 0.01), (0.042, 0.14), (0.036, 0.14)], (x, 0.462, -0.96), gloss(c, 0.04, 0.02), 18)
        rod((x, 0.5, -0.96), (x + 0.05, 0.7, -0.95), 0.004, paint(CREAM), 6)
        lathe([(0.0, 0.0), (0.035, 0.0), (0.035, 0.008)], (x - 0.03, 0.6, -0.94), gloss("#f6d24a", 0.3), 14, (math.pi / 2, 0, 0.3))

    begin("lounge", "fanchair", (13.35, y, -1.6))
    cane, dark = wood("#d9ac6a", "#a4773f", "y"), wood(*DARK)
    # The back spreads like a peacock's tail
    n = 19
    tip = lambda a: (0.62 * math.sin(a) * (1 + 0.0), 0.62 + 0.86 * math.cos(a), -0.36 - 0.1 * math.cos(a))
    for i in range(n):
        a = -1.62 + 3.24 * i / (n - 1)
        pipe([(0.22 * math.sin(a), 0.5, -0.26), (0.42 * math.sin(a), 0.58 + 0.36 * max(-0.2, math.cos(a)), -0.31), tip(a)], 0.011, cane, 7)
    for k, w in ((1.0, 0.024), (0.8, 0.012), (0.62, 0.012), (0.45, 0.012)):
        pipe([(0.62 * k * math.sin(a), 0.62 + 0.86 * k * math.cos(a), -0.29 - 0.17 * k + 0.03 * math.cos(a) * (1 - k)) for a in [-1.62 + 3.24 * i / 40 for i in range(41)]], w, cane, 9)
    for i in range(n - 1):
        a = -1.53 + 3.06 * i / (n - 2)
        p = tip(a)
        lathe([(0.0, -0.004), (0.045, -0.004), (0.045, 0.004), (0.0, 0.004)], (p[0] * 0.9, 0.62 + (p[1] - 0.62) * 0.9, p[2] + 0.02), paint([TEAL, GOLD][i % 2], 0.6), 14, (math.pi / 2, 0, 0))
    lathe([(0.34, 0.42), (0.38, 0.44), (0.38, 0.49), (0.34, 0.5)], (0, 0, 0), cane, 34, squash=0.82)
    lathe([(0.26, 0), (0.17, 0.2), (0.3, 0.43)], (0, 0, 0), cane, 34, squash=0.82, flute=0.05, flutes=17)
    pillow((0.66, 0.15, 0.56), (0, 0.55, 0.01), cloth(CORAL, "#b84a2c", 100), square=0.6, n=20, lump=0.04)
    pillow((0.36, 0.34, 0.13), (0.1, 0.78, -0.2), printed("chair_cushion", _weave(), (0.3, 0.3), 0.95, 0.1, 0.2), (-0.25, 0, 0.12), 0.55, 14, 0.06, 0.3)
    for s in (-1, 1):
        pipe([(s * 0.36, 0.46, 0.18), (s * 0.44, 0.72, 0.16), (s * 0.47, 0.76, 0.0), (s * 0.5, 0.74, -0.24)], 0.026, cane, 10)

    begin("lounge", "potpalm", (14.55, y, -1.9))
    lathe([(0.24, 0), (0.28, 0.03), (0.35, 0.36), (0.37, 0.4), (0.37, 0.47), (0.33, 0.47), (0.32, 0.42)], (0, 0, 0), gloss(SEA, 0.2, 0.2), 32)
    begin("lounge", "potpalm", (14.55, y + 0.12, -1.9))
    plant(0, 0, 0, "palm", 1.45, 7, "#5a3a24")

    begin("lounge", "terrarium", (18.6, y, -2.05))
    for x in (-0.36, 0.36):
        for z in (-0.17, 0.17):
            pole((x, 0, z), (x, 0.62, z), 0.026, DARK)
    box((0.84, 0.05, 0.46), (0, 0.63, 0), wood(*POLE), 0.012)
    sand = paint("#dcb97e", 0.95, 0.3)
    box((0.74, 0.09, 0.36), (0, 0.71, 0), sand, 0.01)
    for x in (-0.38, 0.38):
        for z in (-0.19, 0.19):
            rod((x, 0.65, z), (x, 1.12, z), 0.011, brass(), 7)
    for h in (0.665, 1.12):
        pipe([(-0.38, h, -0.19), (0.38, h, -0.19), (0.38, h, 0.19), (-0.38, h, 0.19), (-0.38, h, -0.19)], 0.011, brass(), 7)
    lathe([(0.1, 0), (0.1, 0.012)], (0.18, 0.755, 0.03), gloss("#5fb0b0", 0.05), 20, squash=0.8)
    for i in range(7):
        a = i * 0.9
        pipe([(-0.27, 0.75, -0.08), (-0.27 + 0.09 * math.cos(a), 0.9, -0.08 + 0.06 * math.sin(a)), (-0.27 + 0.14 * math.cos(a), 0.98, -0.08 + 0.09 * math.sin(a))], [0.016, 0.013, 0.002], leaf("#7fae52", "#4b7f3e"), 6)
    # Its lodger, who has not been introduced to Baz yet
    pillow((0.2, 0.12, 0.16), (0.0, 0.81, 0.08), paint("#6f8f4c", 0.45, 0.5, 0.5), square=0.95, n=14)
    pillow((0.07, 0.06, 0.06), (0.12, 0.8, 0.1), paint("#9aa860", 0.6), square=1, n=10)
    pillow((0.014, 0.014, 0.01), (0.143, 0.813, 0.127), gloss("#1c1a18", 0.1), square=1, n=6)

    begin("lounge", "tripod", (19.35, y, -1.45))
    for a in (0.5, 2.6, 4.7):
        pole((0, 1.12, 0), (0.33 * math.cos(a), 0, 0.33 * math.sin(a)), 0.02)
    lathe([(0.055, 1.08), (0.055, 1.16)], (0, 0, 0), brass(), 14)
    # An old plate camera; its lens looks back at whoever stands before it
    box((0.2, 0.27, 0.27), (0.1, 1.31, 0), wood("#a9683a", "#6b3a1c"), 0.012)
    for i in range(6):
        k = 0.235 - i * 0.014
        box((0.018, k, k), (-0.01 - i * 0.026, 1.31, 0), paint("#a83a2e", 0.7), 0.004)
    box((0.03, 0.2, 0.2), (-0.17, 1.31, 0), wood("#a9683a", "#6b3a1c"), 0.01)
    lathe([(0.0, 0.0), (0.05, 0.0), (0.055, 0.05), (0.045, 0.06), (0.04, 0.03), (0.0, 0.03)], (-0.18, 1.31, 0), brass(0.18), 24, (0, 0, math.pi / 2))
    pillow((0.12, 0.3, 0.34), (0.22, 1.33, 0.0), cloth("#33303a"), square=0.6, n=14, lump=0.1)
    pipe([(-0.1, 1.2, 0.12), (-0.05, 1.0, 0.2), (-0.12, 0.92, 0.2)], 0.006, paint("#33261c"), 6)
    pillow((0.05, 0.07, 0.05), (-0.13, 0.89, 0.2), gloss(CORAL, 0.3), square=1, n=10)


def lookout():
    y = 2 * C.H
    begin("lookout")
    decking("lookout", 2, 1.0, 9.6)
    begin("lookout", at=(0, y, 0))
    for x in (1.15, 5.3, 9.45):
        pole((x, 0, C.BACK + 0.1), (x, 2.35, C.BACK + 0.1), 0.075, DARK)
        lashing(x, 2.2, C.BACK + 0.1, 0.09)
    begin("lookout")
    railing(2, 1.15, 9.45)
    begin("lookout", at=(0, y, 0))
    for s in (-0.21, 0.21):
        rod((7.3 + s, 0, -1.62), (7.3 + s, 0.8, -1.62), 0.034, wood(*POLE, "y"), 12)
    # Thatch in four courses, its front cut away for us
    reed = straw()
    ridge, eave = 4.5, 2.2
    x0, x1 = 0.35, 10.25
    for k in range(4):
        lo, hi = k / 4 - 0.02, (k + 1) / 4 + 0.05
        def course(u, v, lo=lo, hi=hi, k=k):
            t = max(0.0, lo + (hi - lo) * v)
            inset = 1.5 * t ** 1.3
            x = x0 + inset + (x1 - x0 - 2 * inset) * u
            return x, eave + (ridge - eave) * t + 0.05 * (1 - v) + 0.018 * math.sin(x * 31 + k), C.BACK - 0.55 + 2.1 * t + 0.0
        sheet(course, 90, 6, reed, thick=0.13)
    pipe([(1.7 + 7.2 * i / 24, ridge + 0.05 + 0.02 * math.sin(i * 1.3), -0.42) for i in range(25)], 0.13, reed, 14)
    for i in range(9):
        lashing(2.0 + i * 0.83, ridge + 0.05, -0.42, 0.14, "x")
    # Rafters and the eave towards us
    for i in range(9):
        t = i / 8
        pole((1.0 + 8.6 * t, eave + 0.02, C.BACK + 0.0), (2.1 + 6.4 * t, ridge - 0.1, -0.45), 0.035, DARK)
    w = random.Random(3)
    for i in range(260):
        x = w.uniform(x0 + 0.05, x1 - 0.05)
        rod((x, eave + 0.04, C.BACK - 0.58), (x + w.uniform(-0.02, 0.02), eave - w.uniform(0.06, 0.2), C.BACK - 0.6), 0.01, reed, 4)
    lantern(5.3, 1.6, C.BACK + 0.3, 24)
    lamp((5.2, 1.9, 0.2), 40, "#ffc27c", 0.3)
    rug("lookout_rug", 5.2, 0, 0.1, 2.0, 0.95, 5)
    # A telescope nobody has borrowed yet, a crate and a rolled map
    box((0.6, 0.36, 0.42), (4.3, 0.18, -1.9), wood(*POLE), 0.012)
    pipe([(4.1, 0.41, -1.85), (4.5, 0.41, -1.95)], 0.045, paint("#f0e2bd"), 14)
    lathe([(0.03, 0), (0.035, 0.1), (0.022, 0.12), (0.022, 0.15)], (4.45, 0.36, -1.75), gloss(TEAL, 0.1), 14)

    begin("lookout", "beehive", (2.7, y, -0.95))
    # A straw skep on its own little table
    lathe([(0.27, 0.5), (0.28, 0.51), (0.28, 0.55), (0.26, 0.56)], (0, 0, 0), wood(*POLE), 26)
    for a in (0.5, 2.6, 4.7):
        pole((0.16 * math.cos(a), 0.5, 0.16 * math.sin(a)), (0.24 * math.cos(a), 0, 0.24 * math.sin(a)), 0.026, DARK)
    for i in range(9):
        t = i / 8
        r = 0.23 * math.sqrt(max(0.05, 1 - (t * 0.96) ** 2.4)) * (1 - 0.06 * t)
        pipe([(r * math.cos(a), 0.59 + i * 0.048, r * math.sin(a)) for a in [math.tau * j / 30 for j in range(31)]], 0.03, straw("x"), 10)
    pillow((0.12, 0.09, 0.12), (0, 1.0, 0), straw("x"), square=1, n=12)
    lathe([(0.0, 0.0), (0.035, 0.0), (0.035, 0.03), (0.0, 0.03)], (0, 0.64, 0.225), paint("#2c1a10", 0.9), 16, (math.pi / 2, 0, 0))
    pipe([(0.02, 0.6, 0.25), (0.025, 0.52, 0.29), (0.02, 0.47, 0.285)], [0.02, 0.014, 0.018], gloss("#e59a1c", 0.08), 9)
    r = random.Random(8)
    for i in range(7):
        a, h = r.uniform(-0.6, 2.4), r.uniform(0.6, 1.15)
        p = (0.36 * math.cos(a), h, 0.3 * math.sin(a))
        pillow((0.034, 0.024, 0.024), p, gloss("#f0b429", 0.4), square=1, n=8)
        pillow((0.013, 0.026, 0.026), p, gloss("#2a1c12", 0.4), square=1, n=6)
        for s in (-1, 1):
            pillow((0.014, 0.003, 0.026), (p[0], p[1] + 0.014, p[2] + s * 0.014), gloss("#fdf7ea", 0.1), square=1, n=6)

    begin("lookout", "duckcall", (8.75, y, -0.95))
    pole((0, 0, 0), (0, 0.85, 0), 0.045, DARK)
    # A wooden caller with a brass bell, mounted like a cannon
    lathe([(0.1, 0.84), (0.1, 0.87), (0.03, 0.89)], (0, 0, 0), brass(), 18)
    prof = [(0.018, -0.2), (0.024, -0.19), (0.022, -0.1), (0.045, -0.08), (0.05, 0.02), (0.04, 0.06), (0.05, 0.12), (0.12, 0.26), (0.128, 0.265), (0.115, 0.26), (0.04, 0.12)]
    lathe(prof[:6], (0, 0.98, 0), wood("#b86a34", "#71391a"), 26, (0, 0, -math.pi / 2 + 0.25))
    lathe(prof[5:], (0, 0.98, 0), brass(0.18), 30, (0, 0, -math.pi / 2 + 0.25))
    # The duck on top shows which way it blows
    white, green = gloss("#e8dcc4", 0.35, 0.2), gloss("#2f7a5a", 0.25, 0.1)
    pillow((0.17, 0.09, 0.1), (-0.02, 1.12, 0), white, (0, 0, 0.1), 0.95, 14)
    pillow((0.075, 0.075, 0.07), (0.07, 1.18, 0), green, square=1, n=12)
    pillow((0.05, 0.018, 0.04), (0.12, 1.172, 0), gloss(GOLD, 0.3), square=0.8, n=8)
    pillow((0.05, 0.03, 0.04), (-0.11, 1.15, 0), white, (0, 0, -0.5), 0.9, 8)


def build():
    shed()
    cookhouse()
    veranda()
    tent()
    bathdeck()
    lounge()
    lookout()
