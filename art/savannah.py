"""Outside of the lodge: red earth, the jeep track, the bank of a waterhole with
somebody in it, and miles of golden grass behind."""
import math
import random
import numpy as np
from kit import *
import common as C
import kit
from lodge import DARK, POLE, pole, straw

GROUND = -0.27


def earth():
    if "earth" in kit._mats:
        return kit._mats["earth"]
    n = Nodes("earth")
    fine = n.noise(60, 4, shift=False)
    c = n.mix(n.ramp(n.noise(0.55, 5, shift=False), [(0.28, lin("#b5703f")), (0.52, lin("#cf9152")), (0.74, lin("#deb06c"))]), n.ramp(fine, [(0.3, (0.7, 0.66, 0.62, 1)), (0.65, (1, 1, 1, 1))]), 1.0, "MULTIPLY")
    n.bump(fine, 0.45, 0.02)
    kit._mats["earth"] = n.done(c, 0.95, spec=0.15)
    return kit._mats["earth"]


def tuft(x, z, s, r, y=GROUND, n=22, tones=(("#d8b45c", "#a07c38"), ("#c4a44e", "#7f7a3a"), ("#e6c878", "#b08a44"))):
    for i in range(int(n * s)):
        a, h = r.uniform(0, math.tau), r.uniform(0.35, 0.85) * s
        bx, bz = x + r.gauss(0, 0.12 * s), z + r.gauss(0, 0.07 * s)
        pipe([(bx, y - 0.02, bz), (bx + 0.08 * math.cos(a) * s, y + h * 0.62, bz + 0.04 * math.sin(a)), (bx + 0.3 * math.cos(a) * s, y + h, bz + 0.12 * math.sin(a))], [0.012, 0.009, 0.002], leaf(*tones[i % 3]), 4)


def rock(x, z, s, r, y=GROUND):
    pillow((s * 1.5, s, s * 1.1), (x, y + s * 0.16, z), paint(r.choice(["#b98e6c", "#a57b5e", "#caa27c"]), 0.85, 0.4, 0.6), (0, r.uniform(0, 3), r.uniform(-0.15, 0.15)), 0.62, 14, 0.25)


def savanna():
    begin("savanna")
    r = random.Random(7)
    _ends()
    ground = earth()
    dip = lambda z: 0.09 * max(0, z - 3.2)
    ruts = lambda x, z: 0.035 * (math.exp(-((z - 0.0) / 0.13) ** 2) + math.exp(-((z - 1.25) / 0.13) ** 2)) * min(1, max(0, (x - 20.3) / 1.2))
    sheet(lambda u, v: (-14 + 48 * u, GROUND - dip(13 - 23 * v) - ruts(-14 + 48 * u, 13 - 23 * v) + 0.05 * math.sin(u * 40 + 3 * math.sin(v * 9)) * math.sin(v * 21), 13 - 23 * v), 90, 60, ground)
    _waterhole(r)
    _hippo(13.4, 7.0)
    # Two steps down to the track
    for i in range(2):
        box((0.34, 0.1, 2.0), (20.2 + i * 0.36, -0.06 - 0.1 * i, 0.3), wood(*POLE, "z"), 0.012)
    for x, z, s in ((-1.0, -0.9, 0.9), (-2.4, -1.7, 1.2), (-4.4, -0.9, 0.9), (-6.2, -2.0, 1.3), (21.4, -2.2, 0.8), (23.7, -2.6, 1.2), (26.0, -2.0, 1.1), (1.4, 2.5, 0.5), (6.4, 2.6, 0.42), (12.4, 2.7, 0.5), (18.6, 2.5, 0.45), (-3.0, 2.4, 0.7), (22.7, 2.9, 0.6)):
        tuft(x, z, s, r)
        tuft(x + 0.35 * s, z + 0.15, s * 0.7, r)
    for x, z, s in ((-1.7, -0.3, 0.4), (-3.4, 0.6, 0.26), (22.2, -1.4, 0.36), (24.6, -1.2, 0.5), (24.1, -1.0, 0.24), (3.6, 2.9, 0.16), (9.4, 3.0, 0.2), (16.0, 2.9, 0.15), (-5.6, 1.6, 0.55), (27.3, 0.0, 0.5)):
        rock(x, z, s, r)
    # A termite tower, taller than Baz
    for x, z, h, w in ((-3.9, -1.5, 2.1, 0.42), (-4.35, -1.35, 1.35, 0.32), (-3.5, -1.3, 0.95, 0.28)):
        lathe([(w * 1.25, 0), (w, 0.15 * h), (w * 0.82, 0.45 * h), (w * 0.6, 0.7 * h), (w * 0.34, 0.9 * h), (w * 0.08, h)], (x, GROUND - 0.03, z), paint("#c07a48", 0.95, 0.5, 1.0), 26, (0.03, 0, 0.05), flute=0.12, flutes=5)
    # An aloe in flower by the track, and the house rules
    for x, z, s in ((22.0, -0.95, 1.0), (-2.2, -0.75, 0.8)):
        for i in range(20):
            a, h = i * 2.4, (0.62 - i * 0.012) * s
            pipe([(x, GROUND, z), (x + math.cos(a) * h * 0.5, GROUND + h * 0.4, z + math.sin(a) * h * 0.45), (x + math.cos(a) * h * 0.8, GROUND + h * (0.8 + i * 0.015), z + math.sin(a) * h * 0.6)], [0.06 * s, 0.045 * s, 0.004], leaf("#7fae8a", "#4a7d68"), 7)
        for k, lean in ((-0.12, -0.1), (0.05, 0.04), (0.16, 0.14)):
            top = Vector((x + k + lean, GROUND + (1.35 - abs(k)) * s, z))
            base = Vector((x + k * 0.3, GROUND + 0.2, z))
            rod(tuple(base), tuple(top), 0.014 * s, leaf("#8a9a5a", "#6a7a44"), 6)
            for j in range(30):
                a, t = j * 2.4, 0.66 + j * 0.0115
                p = base.lerp(top, t)
                pipe([tuple(p), (p.x + math.cos(a) * 0.075 * s, p.y - 0.045 * s, p.z + math.sin(a) * 0.07 * s)], [0.014 * s, 0.008 * s], gloss("#ee6a34" if j < 20 else "#f6a53e", 0.4), 5)
    from cabin import _word
    for s in (-0.42, 0.42):
        pole((21.05 + s, GROUND, -0.92), (21.05 + s, 1.0, -0.92), 0.035)
    box((1.12, 0.52, 0.04), (21.05, 0.72, -0.88), paint("#efe3c6", 0.5, 0.35), 0.012, (0, 0, -0.02))
    im, d = canvas(520, 236, "#efe3c6")
    d.rectangle((10, 10, 509, 225), outline="#2f7470", width=7)
    for y, t, px, c in ((62, "PLEASE DO NOT", 52, "#2f7470"), (120, "FEED THE", 46, "#2f7470"), (180, "HOUSEGUEST", 62, "#d8603c")):
        d.text((260, y), t, fill=c, font_size=px, anchor="mm")
    panel(1.06, 0.47, (21.05, 0.72, -0.857), flat("rules", im, 0.6), (0, 0, -0.02))
    # The evening on the plain behind
    area((9, 5.5, -4.2), (10, -0.3, -9.5), 1200, (46, 3), "#ffc078")


def _ends():
    """What the lodge stands on, and its left end."""
    pile = wood(*DARK, "y")
    box((20.0, 0.12, 0.1), (10, -0.24, C.FRONT - 0.06), wood(*DARK), 0.012)
    for i in range(12):
        x = 0.3 + i * 1.77
        rod((x, GROUND - 0.1, C.FRONT - 0.1), (x, -0.05, C.FRONT - 0.1), 0.09, pile, 12)
    from lodge import canvas_mat, corrugated
    mid, depth = (C.FRONT + C.BACK) / 2, C.FRONT - C.BACK
    box((0.14, C.H, depth), (-0.075, C.H / 2 - 0.1, mid), corrugated("shed_tin", "#4f9a92"), 0)
    box((0.12, C.H - 0.2, depth), (-0.065, C.H * 1.5 - 0.1, mid), canvas_mat(), 0)
    for z in (C.BACK + 0.05, C.FRONT - 0.03):
        pole((-0.1, GROUND, z), (-0.1, 2 * C.H + 0.05, z), 0.075, DARK)
    for y in (C.H - 0.1, 2 * C.H - 0.06):
        pole((-0.1, y, C.BACK), (-0.1, y, C.FRONT), 0.065, DARK)


def _waterhole(r):
    """It comes up to the front of the picture and holds the evening sky."""
    edge = lambda x: 4.75 + 0.5 * math.sin(x * 0.31 + 2.0) + 0.24 * math.sin(x * 0.83 + 0.4) + 0.07 * math.sin(x * 2.7)
    n = Nodes("wetmud")
    n.bump(n.noise(24, 5, shift=False), 0.5, 0.015)
    wet = n.done(n.ramp(n.noise(1.1, 4, shift=False), [(0.3, lin("#5e3820")), (0.7, lin("#85552f"))]), 0.22, 0.0, 0.7)
    n = Nodes("pool")
    ripple = n.noise(2.6, 5, (0.4, 1, 1.6), shift=False)
    n.bump(ripple, 0.3, 0.03)
    pool = n.done(n.ramp(ripple, [(0.3, lin("#1f4f55")), (0.7, lin("#3f7f7c"))]), 0.07, 0.0, 0.9)
    span = lambda u: -14 + 48 * u
    sheet(lambda u, v: (span(u), -0.262 - 0.09 * max(0, edge(span(u)) - 0.8 + 1.6 * (1 - v) - 3.2) + 0.045, edge(span(u)) - 0.8 + 1.6 * (1 - v)), 160, 6, wet)
    level = lambda x: -0.262 - 0.09 * (edge(x) - 3.2) + 0.035
    sheet(lambda u, v: (span(u), level(span(u)) + 0.018 * math.sin(v * 40), 13 - (13 - edge(span(u))) * v), 160, 40, pool)
    # Footprints of somebody large along the bank
    for i in range(22):
        x = -6 + i * 1.35
        z = edge(x) - 0.55 + (0.17 if i % 2 else -0.12)
        lathe([(0.17, 0), (0.15, -0.004)], (x, -0.262 - 0.09 * max(0, z - 3.2) + 0.058, z), gloss("#6b4526", 0.35, 0.3), 18, squash=0.85)
    # Papyrus in clumps
    for x, s in ((-4.5, 1.2), (1.2, 0.9), (6.6, 0.8), (17.8, 0.95), (20.6, 1.1), (26.5, 1.2)):
        z = edge(x) + 0.3
        for i in range(int(13 * s)):
            a, h = r.uniform(0, math.tau), r.uniform(0.55, 1.0) * s
            bx, bz = x + r.gauss(0, 0.22 * s), z + r.gauss(0, 0.13)
            tip = (bx + 0.2 * h * math.cos(a), -0.4 + h, bz + 0.1 * math.sin(a))
            pipe([(bx, -0.5, bz), tip], [0.014, 0.009], leaf("#7f9e48", "#55783a"), 5)
            for j in range(13):
                b = j * math.tau / 13
                pipe([tip, (tip[0] + 0.1 * math.cos(b), tip[1] + 0.09 + 0.02 * math.sin(j), tip[2] + 0.08 * math.sin(b)), (tip[0] + 0.19 * math.cos(b), tip[1] + 0.03, tip[2] + 0.15 * math.sin(b))], [0.006, 0.005, 0.001], leaf("#a9b858", "#7a9444"), 4)
    for x, z, s in ((4.2, 6.3, 0.24), (4.75, 6.6, 0.18), (3.9, 6.8, 0.2), (16.4, 6.2, 0.22), (16.9, 6.6, 0.26), (9.3, 6.0, 0.18), (23.2, 6.3, 0.24)):
        pts = [(0, 0, 0)] + [(s * math.cos(a), 0, s * math.sin(a)) for a in [0.3 + x + 5.7 * j / 16 for j in range(17)]]
        mesh([(x + p[0], level(x) + 0.03, z + p[2]) for p in pts], [(0, j + 2, j + 1) for j in range(16)], leaf("#7fb35c", "#4c8544"), closed=False)
    for x, z in ((4.75, 6.6), (16.9, 6.6)):
        for ring, (k, tilt, ln) in enumerate(((9, 0.45, 0.15), (7, 0.95, 0.13))):
            for j in range(k):
                a = j * math.tau / k + ring * 0.4
                q = Vector((math.cos(a) * math.cos(tilt), math.sin(tilt), math.sin(a) * math.cos(tilt))) * ln
                w = Vector((-math.sin(a), 0, math.cos(a))) * ln * 0.3
                p = Vector((x, level(x) + 0.04, z))
                mesh([tuple(p), tuple(p + q * 0.55 + w), tuple(p + q), tuple(p + q * 0.55 - w)], [(0, 1, 2, 3)], gloss("#f59ab8" if ring == 0 else "#ffe9e6", 0.4), closed=False)


def _hippo(x, z):
    """Only as much of him as he cares to show."""
    begin("savanna", at=(x, -0.42, z))
    hide = paint("#8f6f78", 0.35, 0.3, 0.3)
    pink = paint("#c98f8c", 0.4, 0.3)
    pillow((1.3, 0.42, 0.85), (0.75, -0.06, -0.1), hide, square=0.9, n=22)
    pillow((0.72, 0.42, 0.56), (-0.1, 0.0, 0.12), hide, square=0.75, n=20)
    pillow((0.5, 0.34, 0.6), (-0.5, -0.02, 0.22), pink, square=0.7, n=20)
    for s in (-1, 1):
        pillow((0.15, 0.15, 0.15), (-0.02, 0.2, 0.12 + s * 0.2), hide, square=1, n=12)
        pillow((0.07, 0.075, 0.07), (-0.065, 0.225, 0.14 + s * 0.2), gloss("#241a18", 0.05), square=1, n=10)
        pillow((0.024, 0.024, 0.02), (-0.09, 0.25, 0.165 + s * 0.2), glow("#fff2d8", 1.2), square=1, n=6)
        pillow((0.11, 0.09, 0.1), (-0.56, 0.14, 0.22 + s * 0.15), pink, square=1, n=10)
        lathe([(0.022, 0), (0.018, 0.004)], (-0.585, 0.185, 0.23 + s * 0.15), gloss("#3a2526"), 12, (0.5, 0, 0.5))
        pillow((0.05, 0.15, 0.12), (0.2, 0.26, 0.1 + s * 0.2), pink, (s * 0.4, 0, -0.2), 0.9, 10)
    for k, rr in ((0, 0.62), (1, 0.85)):
        pipe([(-0.15 + rr * 1.25 * math.cos(a), 0.012, 0.1 + rr * 0.72 * math.sin(a)) for a in [math.tau * i / 40 for i in range(41)]], 0.007, gloss("#cfe3da", 0.1), 5)
    # And the bird that keeps him company
    white = paint("#fbf4e6", 0.6, 0.1)
    pillow((0.17, 0.12, 0.1), (0.75, 0.3, 0.05), white, (0, 0, 0.35), 0.95, 12)
    pipe([(0.69, 0.33, 0.05), (0.63, 0.42, 0.05), (0.65, 0.5, 0.05)], [0.028, 0.018, 0.024], white, 9)
    pipe([(0.64, 0.505, 0.05), (0.56, 0.49, 0.05)], [0.013, 0.003], gloss("#f0a23a", 0.3), 6)
    for s in (-0.02, 0.02):
        rod((0.76, 0.25, 0.05 + s), (0.76, 0.13, 0.05 + s), 0.006, paint("#4a3a30"), 5)
    begin("savanna")


# --- The sky ------------------------------------------------------------------

def backdrop(path):
    """Half an hour before sunset: a high turquoise sky that turns to gold over
    a mountain with a flat top."""
    import skies as S
    shore, at = 1065, (2760, 900)
    g = np.random.default_rng(21)
    img = S.blend([(0, (38, 92, 128)), (380, (52, 122, 150)), (660, (98, 166, 172)), (800, (172, 196, 170)), (900, (244, 208, 146)), (985, (255, 206, 118)), (shore, (255, 224, 156))])
    img, veil = S.clouds(img, g, at, (255, 218, 160), (206, 124, 112), -0.3, (420, 960), 3, 18, 0.85, 3, 55)
    img = S.orb(img, at, 58, (255, 250, 222), (255, 226, 140), 360, 0.8)
    img = S.rays(img, at, (255, 236, 176), 4, 0.1, 1300, (-3.0, -0.14))
    # The table mountain, and lower ones further off
    from scipy.ndimage import gaussian_filter, gaussian_filter1d
    X, Y = np.arange(S.W), np.arange(S.H)[:, None]
    def drift(wide, by):
        a = gaussian_filter1d(g.normal(size=S.W), wide, mode="wrap")
        return a / a.std() * by
    for middle, wide, high, slope, cliff, tone, lit, haze in ((3480, 300, 92, 300, 0.45, (190, 140, 140), (240, 184, 140), 0.42), (420, 210, 84, 260, 0.4, (182, 134, 142), (232, 172, 138), 0.42), (1500, 440, 226, 430, 0.5, (142, 92, 116), (240, 156, 112), 0.0)):
        away = np.abs(X - middle) - wide + drift(26, 13) + drift(110, 34)
        # Level on top, but worn; then a cliff; then rubble that runs out gently
        top = 1 - 0.05 * np.clip(drift(70, 1), -1.2, 1.2) + 0.012 * drift(8, 1)
        edge = 1 / (1 + np.exp(np.clip(away / 9.0, -40, 40)))
        rubble = (1 - cliff) * np.clip(1 - np.maximum(away, 0) / slope, 0, 1) ** 1.9
        rise = edge * top + (1 - edge) * rubble
        line = 1072 - high * gaussian_filter1d(rise, 1.6)
        k = np.clip((Y - line[None]) / 1.6, 0, 1) * (rise > 0.004)[None]
        # Gullies run down it, wider at the foot; ledges run round it
        deep = np.clip((Y - line[None]) / high, 0, 1)
        box = (slice(max(0, 1072 - high * 2), 1080), slice(None))
        n = np.zeros((S.H, S.W))
        rows = n[box].shape[0]
        for down, across, by in ((90, 5, 0.75), (60, 14, 0.7), (30, 40, 0.45)):
            a = gaussian_filter(g.normal(size=(rows, S.W)), (down, across), mode="wrap")
            n[box] += a / a.std() * by
        ledge = 0.16 * np.sin(deep * 34 + n * 0.6) * (deep < cliff + 0.05)
        face = np.clip(0.4 + (X - middle)[None] / (wide + slope) * 0.55 + 0.13 * n + ledge * 0.5, 0, 1)[..., None]
        color = np.asarray(tone, float) * (1 - face) + np.asarray(lit, float) * face
        rim = np.clip(1 - (Y - line[None]) / 5.0, 0, 1)[..., None] * 0.45
        color = color * (1 - rim) + np.asarray((255, 214, 160), float) * rim
        low = np.clip(haze + np.clip((Y - (1072 - high * 0.75)) / (high * 0.8), 0, 1) * (0.62 - haze * 0.3), 0, 0.9)[..., None]
        color = color * (1 - low) + np.asarray((255, 212, 146), float) * low
        img = img * (1 - k[..., None]) + color * k[..., None]
    img = S.lay(img, S.range_(44, 1062, 44, (214, 150, 112), (168, 116, 110), None, 0.42, (255, 214, 156), 7))
    img = S.mist(img, 1040, (255, 226, 164), 0.5, 26, 8)
    img[shore:] = np.asarray((226, 178, 104), float)
    S.save(img, path)


# --- Painted once, leaf by leaf (see vista.py) ------------------------------

LOW_SUN = (-0.8, -0.42, -0.42)


def _evening(warm=5.0, cool=1.4):
    import vista
    vista.sun(LOW_SUN, warm, "#ffc98a", 0.06)
    vista.sun((0.6, -0.4, -0.5), cool, "#b9c4d8", 0.5)


def acacia(seed, h=6.0, wide=4.2, colors=("#6f8a3c", "#8ea048", "#566f34", "#b3a850"), layers=3):
    """A flat umbrella on a forked trunk; at the origin, to be placed."""
    import vista
    r = random.Random(seed)
    before = set(bpy.data.objects)
    tips = []
    lean = r.uniform(-0.5, 0.5)
    fork = (lean * 0.5, h * 0.38, 0)
    over = h * 0.97
    kit.pipe([(0, -0.3, 0), (lean * 0.2, h * 0.18, 0), fork], [h * 0.042, h * 0.034, h * 0.03], vista.bark_mat(), 12)
    for i in range(5):
        a = -1.15 + 2.3 * i / 4 + r.uniform(-0.15, 0.15)
        d = r.uniform(-0.6, 0.6)
        ends = (fork[0] + math.sin(a) * wide * 0.42, h * r.uniform(0.82, 0.9), d * wide * 0.4)
        mid = (fork[0] + math.sin(a) * wide * 0.2, h * 0.62, d * wide * 0.18)
        have = set(bpy.data.objects)
        tips += vista.limb([fork, mid, ends], [h * 0.022, h * 0.014, h * 0.006], seed * 5 + i, 3, 2)
        for ob in set(bpy.data.objects) - have:  # no twigs out of the crown
            v = [ob.matrix_world @ p.co for p in ob.data.vertices]
            if max(p.z for p in v) > over or max(abs(p.x) for p in v) > wide * 0.52:
                bpy.data.objects.remove(ob)
    blobs = [(x, min(max(y, h * 0.8), h * 0.93) + 0.03, z, wide * 0.1, h * 0.022, wide * 0.1) for x, y, z in tips if abs(x) < wide * 0.6]
    for k in range(layers):
        # Each tier is a shallow dome, ragged at the rim and open here and there
        cx, w = fork[0] + r.uniform(-0.1, 0.1) * wide * (k + 0.5), wide * (0.54 - 0.13 * k)
        for _ in range(46):
            a, q = r.uniform(0, math.tau), math.sqrt(r.random())
            y = h * (0.85 + 0.052 * k) + 0.075 * h * (1 - q ** 2.2) + r.gauss(0, 0.009) * h
            blobs.append((cx + math.cos(a) * w * q, y, math.sin(a) * w * q * 0.8, wide * r.uniform(0.04, 0.09), h * r.uniform(0.016, 0.034), wide * 0.07))
    vista.place(vista.leaves("acacia%d" % seed, blobs, 3400, 0.05 * h / 6, colors, seed, 0.5, 0.45))
    return [ob for ob in bpy.data.objects if ob not in before]


def copy_to(parts, at, turn=0.0, size=1.0):
    from mathutils import Euler, Matrix
    m = Matrix.Translation((at[0], -at[2], at[1])) @ Euler((0, 0, turn)).to_matrix().to_4x4() @ Matrix.Scale(size, 4)
    for ob in parts:
        new = ob.copy()
        new.matrix_world = m @ ob.matrix_world
        bpy.context.scene.collection.objects.link(new)


def _coat(name, base, spot, kind):
    if name in kit._mats:
        return kit._mats[name]
    im, d = canvas(256, 256, base)
    r = random.Random(3)
    if kind == "patches":
        for j in range(6):
            for i in range(6):
                cx, cy = i * 43 + 21 + (21 if j % 2 else 0), j * 43 + 21
                pts = [(cx + (17 + r.uniform(-3, 2)) * math.cos(a), cy + (17 + r.uniform(-3, 2)) * math.sin(a)) for a in [math.tau * k / 6 + r.uniform(-0.2, 0.2) for k in range(6)]]
                wrap_draw(im, lambda x, y: d.polygon([(p[0] + x, p[1] + y) for p in pts], fill=spot), 0, 0)
    else:
        for i in range(8):
            x = i * 32
            d.polygon([(x, 0), (x + 15, 0), (x + 21, 128), (x + 15, 256), (x, 256), (x + 6, 128)], fill=spot)
    return printed(name, im, (2.0, 2.0) if kind == "patches" else (1.15, 1.15), 0.8, 0.05)


def _limbs(x, z, legs, mat, r, feet="#4a3a30"):
    for dx, dz, top, sway in legs:
        kit.pipe([(x + dx, top, z + dz), (x + dx + sway * 0.4, top * 0.5, z + dz), (x + dx + sway, 0.06, z + dz)], [r * 1.7, r, r * 0.8], mat, 10)
        kit.pipe([(x + dx + sway, 0.09, z + dz), (x + dx + sway, 0.0, z + dz)], [r * 0.95, r * 1.1], kit.paint(feet), 9)


def giraffe(turn=1, graze=False):
    """About five metres of it, looking along x; made at the origin."""
    before = set(bpy.data.objects)
    coat, plain = _coat("giraffe", "#f3dca8", "#b5672c", "patches"), kit.paint("#ecd3a0")
    t = turn
    kit.pillow((1.7, 1.15, 0.72), (0, 2.25, 0), coat, (0, 0, 0.22 * t), 0.85, 18)
    _limbs(0, 0, [(0.6 * t, 0.2, 2.1, 0.0), (0.66 * t, -0.2, 2.1, 0.18 * t), (-0.6 * t, 0.2, 2.0, -0.1 * t), (-0.52 * t, -0.2, 2.0, 0.08 * t)], plain, 0.085)
    head = (1.5 * t, 4.75, 0) if not graze else (2.2 * t, 3.6, 0)
    kit.pipe([(0.55 * t, 2.4, 0), (0.95 * t, 3.3, 0), (head[0] - 0.12 * t, head[1], 0)], [0.42, 0.24, 0.15], coat, 14)
    kit.pillow((0.62, 0.27, 0.25), (head[0] + 0.16 * t, head[1] + 0.02, 0), plain, (0, 0, -0.35 * t), 0.9, 12)
    for s in (-1, 1):
        kit.rod((head[0], head[1] + 0.08, s * 0.05), (head[0] - 0.04 * t, head[1] + 0.33, s * 0.07), 0.024, kit.paint("#6b3f22"), 7)
        kit.pillow((0.2, 0.07, 0.1), (head[0] - 0.14 * t, head[1] + 0.12, s * 0.17), plain, (s * 0.5, 0, 0.3 * t), 0.9, 8)
    kit.pipe([(-0.82 * t, 2.35, 0), (-0.95 * t, 1.7, 0), (-0.95 * t, 1.2, 0)], [0.05, 0.025, 0.06], kit.paint("#5a3a24"), 7)
    return [ob for ob in bpy.data.objects if ob not in before]


def zebra(turn=1, drink=False):
    before = set(bpy.data.objects)
    coat = _coat("zebra", "#fbf3e4", "#2e2a30", "stripes")
    t = turn
    kit.pillow((1.35, 0.72, 0.55), (0, 1.0, 0), coat, square=0.85, n=16)
    _limbs(0, 0, [(0.45 * t, 0.14, 0.9, 0.02), (0.5 * t, -0.14, 0.9, 0.1 * t), (-0.45 * t, 0.14, 0.9, -0.06), (-0.4 * t, -0.14, 0.9, 0.08)], coat, 0.055)
    head = (1.02 * t, 1.72, 0) if not drink else (1.12 * t, 0.32, 0)
    kit.pipe([(0.45 * t, 1.12, 0), (0.75 * t, 1.42 if not drink else 0.95, 0), (head[0] - 0.08 * t, head[1], 0)], [0.27, 0.19, 0.13], coat, 12)
    kit.pillow((0.5, 0.21, 0.19), (head[0] + 0.12 * t, head[1] - 0.05, 0), coat, (0, 0, -0.55 * t), 0.9, 12)
    kit.pillow((0.15, 0.13, 0.15), (head[0] + 0.3 * t, head[1] - 0.17, 0), kit.paint("#3a3236"), square=1, n=8)
    kit.pipe([(0.42 * t, 1.42, 0), (0.7 * t, 1.62 if not drink else 1.12, 0), (head[0] - 0.12 * t, head[1] + 0.12, 0)], 0.05, kit.paint("#2e2a30"), 7)
    kit.pipe([(-0.66 * t, 1.15, 0), (-0.78 * t, 0.8, 0), (-0.76 * t, 0.5, 0)], [0.04, 0.02, 0.05], kit.paint("#2e2a30"), 6)
    return [ob for ob in bpy.data.objects if ob not in before]


def _park(parts):
    """Out of the picture: only its copies are seen."""
    for ob in parts:
        ob.location.y -= 400 * 0
        ob.hide_render = True
    return parts


def _show(parts, at, turn=0.0, size=1.0):
    n = len(bpy.context.scene.collection.objects)
    copy_to(parts, at, turn, size)
    for ob in list(bpy.context.scene.collection.objects)[n:]:
        ob.hide_render = False


def plain(scale, samples):
    """The plain and who is on it, drawn as the player sees it at that depth."""
    import vista
    x0, x1, y0, y1, px, depth = -25.0, 45.0, -1.6, 7.4, 52 * scale, -11.5
    r = random.Random(5)
    n = Nodes("grassland")
    broad = n.noise(0.05, 6, (1, 1, 1), shift=False)
    fine = n.noise(1.6, 5, shift=False)
    c = n.mix(n.ramp(broad, [(0.3, lin("#a98a3e")), (0.5, lin("#d3a552")), (0.7, lin("#e8c474"))]), n.ramp(fine, [(0.3, (0.72, 0.68, 0.6, 1)), (0.7, (1.05, 1.05, 1.0, 1))]), 1.0, "MULTIPLY")
    land = n.done(c, 1.0, spec=0.05)
    kit.mesh([(-400, 0, -11), (400, 0, -11), (400, 0, -420), (-400, 0, -420)], [(0, 1, 2, 3)], land, closed=False)
    # A second waterhole, bright with sky
    pool = kit.glow("#ffe2a6", 0.75)
    pts = [(26 + 15 * math.cos(a) * (1 + 0.15 * math.sin(3 * a)), 0.03, -62 + 13 * math.sin(a) * (1 + 0.1 * math.cos(2 * a))) for a in [math.tau * i / 60 for i in range(60)]]
    kit.mesh([(p[0], p[1], p[2]) for p in pts], [tuple(range(60))], pool, closed=False)
    wet = kit.paint("#8f6236", 0.6)
    kit.mesh([(26 + (p[0] - 26) * 1.12, 0.015, -62 + (p[2] + 62) * 1.16) for p in pts], [tuple(range(60))], wet, closed=False)
    trees = [_park(acacia(k, 7.0, 7.4, layers=2)) for k in (1, 2, 3)]
    spots = [(-52, -84, 1.1), (-34, -70, 1.0), (-19, -96, 1.0), (4, -88, 1.15), (45, -92, 1.0), (60, -78, 1.2), (-66, -120, 1.2), (-6, -150, 1.2), (20, -160, 1.1), (33, -140, 1.2), (80, -130, 1.3), (-40, -180, 1.3), (52, -190, 1.3), (12, -210, 1.2), (-82, -190, 1.3), (95, -200, 1.3)]
    for i, (x, z, k) in enumerate(spots):
        _show(trees[i % 3], (x, 0, z), r.uniform(0, 6), k)
    tall = [_park(giraffe(1)), _park(giraffe(-1, True)), _park(giraffe(-1))]
    for i, x, z, k in ((0, 0.5, -40, 1.15), (2, 9.5, -45, 1.05), (0, 5.0, -46, 0.72), (1, -27.0, -40, 1.1), (2, 33.5, -44, 1.1)):
        _show(tall[i], (x, 0, z), r.uniform(-0.25, 0.25), k)
    herd = [_park(zebra(1)), _park(zebra(-1)), _park(zebra(1, True)), _park(zebra(-1, True))]
    for i, x, z in ((2, 14.0, -47), (0, 12.0, -36), (1, -3.6, -33), (0, -7.0, -34), (1, 15.4, -37), (3, 38.0, -47), (1, 28.5, -34), (0, 25.6, -35), (0, 22.0, -30), (1, -18.5, -32)):
        _show(herd[i], (x, 0, z), r.uniform(-0.3, 0.3), 1.3)
    # Elephants far off: aunts and cousins of the one at the hatch
    hide = kit.paint("#8d7c80", 0.9)
    for x, z, k, t in ((-13.0, -50, 1.0, 1), (-18.0, -52, 0.85, 1), (-21.5, -50, 0.5, 1)):
        q = lambda dx, y: (x + dx * k * t, y * k, z)
        kit.pillow((3.6 * k, 2.3 * k, 2.0 * k), q(0, 2.1), hide, square=0.85, n=16)
        kit.pillow((1.5 * k, 1.5 * k, 1.2 * k), q(1.9, 2.7), hide, square=0.9, n=14)
        kit.pillow((0.9 * k, 1.35 * k, 0.2 * k), (x + 1.5 * k * t, 2.6 * k, z + 0.7 * k), hide, (0, 0.3, 0.1), 0.8, 12)
        kit.pipe([q(2.5, 2.5), q(2.85, 1.6), q(2.8, 0.7), q(3.0, 0.35)], [0.3 * k, 0.22 * k, 0.14 * k, 0.1 * k], hide, 10)
        for dx, dz in ((1.1, 0.5), (1.25, -0.5), (-1.1, 0.5), (-1.25, -0.5)):
            kit.pipe([(x + dx * k, 1.6 * k, z + dz * k), (x + dx * k, 0, z + dz * k)], [0.42 * k, 0.34 * k], hide, 10)
        kit.pipe([(x + 2.4 * k, 2.2 * k, z + 0.4 * k), (x + 2.9 * k, 1.85 * k, z + 0.5 * k), (x + 3.2 * k, 1.95 * k, z + 0.5 * k)], [0.08 * k, 0.07 * k, 0.02 * k], kit.paint("#fbf2dc"), 7)
    # Clumps of longer grass, thinner with distance
    spots = []
    for _ in range(1500):
        z = -13 - 60 * r.random() ** 2
        w = 34 + (-z) * 1.2
        spots.append((10 + r.uniform(-w, w), 0.0, z, 26, 0.35, r.uniform(1.0, 2.3)))
    vista.blades(spots, 3, ("#d9b45a", "#b98f42", "#ecd088", "#8f8a42"), (0.2, 0.45), 0.02, 0.4)
    _evening(4.6, 1.2)
    a = vista.shoot(x0, x1, y0, y1, px, samples, ("#9ab8c4", 0.85), (10, 3.4, 19.5 - depth), depth)
    # Warm air, thicker towards the horizon
    rows = np.linspace(y1, y0, len(a))
    return vista.haze(a, "#ffd894", np.clip(0.34 - np.abs(rows - 3.5) * 0.2, 0.02, 0.34))


def trees(scale, samples):
    """An old acacia on either side, and bushes, close behind the lodge."""
    import vista
    x0, x1, y0, y1, px = -15.0, 36.0, -0.8, 13.4, 58 * scale
    big = _park(acacia(11, 9.0, 11.5, layers=3))
    other = _park(acacia(14, 7.0, 8.5, layers=3))
    _show(big, (22.6, -0.3, -7), 0.2, 1.22)
    _show(other, (-5.2, -0.3, -7.5), 1.0, 1.05)
    _show(other, (-13.0, -0.3, -10), 2.4, 0.8)
    _show(other, (33.0, -0.3, -10), 4.0, 0.85)
    r = random.Random(4)
    blobs = []
    for x, s in ((-9.5, 1.2), (-1.6, 0.7), (27.8, 1.3), (30.5, 0.9), (12.0, 0.45), (1.9, 0.5)):
        for _ in range(16):
            blobs.append((x + max(-1.3, min(1.3, r.gauss(0, 0.75))) * s, -0.3 + min(1.0, abs(r.gauss(0.4, 0.3))) * s, -7 + r.uniform(-0.6, 0.6), 0.5 * s, 0.36 * s, 0.5 * s))
    vista.place(vista.leaves("bush", blobs, 1500, 0.07, ("#8a9a48", "#a8a552", "#66803a", "#c4a94e"), 5))
    vista.blades([(r.uniform(-15, 36), -0.55, -6.0 + r.uniform(-0.8, 0.8), 46, 0.2, r.uniform(0.9, 2.1)) for _ in range(330)], 9, ("#d9b45a", "#b98f42", "#ecd088", "#8f8a42"), (0.2, 0.45), 0.011, 0.4)
    _evening(5.6, 1.5)
    return vista.shoot(x0, x1, y0, y1, px, samples, ("#9ab8c4", 1.1))


def grass(scale, samples):
    """Long dry grass with flowers, along the front and behind the lodge."""
    import vista
    r = random.Random(12)
    spots = []
    for _ in range(330):
        x = r.uniform(-14, 13.9)
        thick = max(0.0, math.sin(x * 0.8) * math.sin(x * 0.33 + 1)) ** 0.7
        if thick > 0.12:
            spots.append((x, -0.32, r.uniform(-0.25, 0.25), int(20 + 70 * thick), 0.1 + 0.09 * thick, 0.5 + 0.9 * thick))
    vista.blades(spots, 6, ("#e2bd62", "#c79a48", "#f0d692", "#9a9446"), (0.16, 0.46), 0.007)
    heads = []
    for _ in range(12):
        x = r.choice(spots)[0]
        heads += [(x + r.gauss(0, 0.16), r.uniform(-0.1, 0.13), 0.3) for _ in range(r.randint(3, 9))]
    vista.flowers(heads, 7, ("#f0703a", "#f6b23e", "#fdf1dc", "#e8557a"), 0.036)
    _evening(5.0, 1.9)
    return vista.shoot(-14, 14, -0.36, 0.46, 100 * scale, samples, ("#9ab8c4", 1.0))


VISTAS = {"plain": plain, "trees": trees, "grass": grass}


def build():
    savanna()
