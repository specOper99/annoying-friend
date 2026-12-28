"""Outside of the cabin: the deck and the terrace above it (x 13 to 20), end
walls, roof, sand, and the sea behind."""
import math
from kit import *
import common as C
import kit
from cabin import W, boards, bunting, life_ring, planks, _word

X0, X1 = 13.0, 20.0


def decking(level, x0=X0, x1=X1):
    """Boards running towards the viewer, open where the rope ladder goes."""
    y = level * C.H
    r = random.Random(20 + level)
    n = round((x1 - x0) / 0.175)
    w = (x1 - x0) / n
    m = wood("#b08a60", "#77573a", "z")
    for i in range(n):
        x = x0 + w * (i + 0.5)
        hole = any(lv == level and a < x < b for lv, a, b in C.HOLES)
        lo = C.LANE if hole else C.BACK
        box((w - 0.007, 0.055, C.FRONT - lo), (x, y - 0.03 + r.uniform(-0.003, 0.003), (C.FRONT + lo) / 2), m, 0.005)
    under = paint("#33251a", 0.9)
    for a, b in C.back_spans(level, x0, x1):
        box((b - a, 0.03, C.LANE - C.BACK), ((a + b) / 2, y - 0.075, (C.LANE + C.BACK) / 2), under, 0)
    box((x1 - x0, 0.03, C.FRONT - C.LANE), ((x0 + x1) / 2, y - 0.075, (C.FRONT + C.LANE) / 2), under, 0)
    beam = wood("#8a6238", "#573a1f")
    box((x1 - x0, 0.2, 0.07), ((x0 + x1) / 2, y - 0.11, C.FRONT + 0.03), beam, 0.012)
    box((x1 - x0, 0.2, 0.1), ((x0 + x1) / 2, y - 0.11, C.BACK), beam, 0.012)


def railing(level, x0, x1):
    y = level * C.H
    white, rope = paint("#e4d8bb", 0.5, 0.35), cloth("#cbb27c", "#9c8450", 40)
    n = round((x1 - x0) / 1.4)
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        box((0.09, 1.0, 0.09), (x, y + 0.5, C.BACK + 0.07), white, 0.012)
        lathe([(0.06, 0), (0.07, 0.03), (0, 0.09)], (x, y + 1.0, C.BACK + 0.07), white, 12)
        if i < n:
            for h in (0.42, 0.86):
                pts = [(x + (x1 - x0) / n * t / 10, y + h - 0.07 * math.sin(math.pi * t / 10), C.BACK + 0.07) for t in range(11)]
                pipe(pts, 0.02, rope, 8)


def lantern(x, y, z, power=26):
    brass = metal("#a97c35")
    lathe([(0.07, 0), (0.075, 0.03), (0.06, 0.04)], (x, y, z), brass, 14)
    lathe([(0.055, 0.04), (0.07, 0.12), (0.055, 0.2)], (x, y, z), glow("#ffc878", 4.0), 14)
    lathe([(0.075, 0.2), (0.05, 0.25), (0.015, 0.29)], (x, y, z), brass, 14)
    lamp((x, y + 0.1, z + 0.28), power, "#ffbe78", 0.12)


def rope_ladder():
    rope = cloth("#cbb27c", "#9c8450", 40)
    for z in (-1.6, -1.1):
        rod((13.6, 0, z), (13.6, C.H + 0.9, z), 0.024, rope, 10)
    for i in range(13):
        rod((13.6, 0.22 + i * 0.29, -1.62), (13.6, 0.22 + i * 0.29, -1.08), 0.024, wood(*W, "z"), 10)
    box((0.1, 1.0, 0.09), (13.6, C.H + 0.5, -1.72), paint("#e4d8bb", 0.5, 0.35), 0.012)


def deck():
    begin("deck")
    decking(0)
    railing(0, 13.3, 19.7)
    white = paint("#e4d8bb", 0.5, 0.35)
    for x in (16.6, 19.86):
        box((0.15, C.H - 0.2, 0.15), (x, C.H / 2 - 0.1, C.BACK + 0.1), white, 0.015)
        for s in ((-1, 1) if x < 19 else (-1,)):
            rod((x + s * 0.06, C.H - 0.75, C.BACK + 0.1), (x + s * 0.5, C.H - 0.26, C.BACK + 0.1), 0.04, white, 8)
    lantern(13.32, 1.95, -0.95, 30)
    lantern(16.6, 1.9, C.BACK + 0.26, 34)
    lantern(19.75, 1.9, C.BACK + 0.26, 26)
    bunting(13.3, 16.5, 2.72, C.BACK + 0.16, 2)
    bunting(16.7, 19.8, 2.72, C.BACK + 0.16, 1)
    life_ring(14.55, 1.62, C.BACK + 0.14, 0.2)
    rope_ladder()
    # Potted grasses and a stray beach ball
    lathe([(0.15, 0), (0.2, 0.3), (0.22, 0.32), (0.18, 0.32)], (19.45, 0, -2.0), paint("#b5633c", 0.8, 0.4), 22)
    r = random.Random(3)
    for i in range(26):
        a, h = r.uniform(0, math.tau), r.uniform(0.45, 0.85)
        pipe([(19.45, 0.28, -2.0), (19.45 + math.cos(a) * 0.12, 0.28 + h * 0.6, -2.0 + math.sin(a) * 0.12), (19.45 + math.cos(a) * 0.3, 0.28 + h, -2.0 + math.sin(a) * 0.25)], [0.012, 0.01, 0.003], leaf("#7f9450", "#4e6636"), 5)

    begin("deck", "grill", (14.6, 0, -1.85))
    black, steel = gloss("#33363a", 0.3, 0.3), metal("#b9bab4", 0.35)
    lathe([(0.02, 0.52), (0.2, 0.56), (0.32, 0.68), (0.35, 0.82), (0.36, 0.84), (0.33, 0.84), (0.3, 0.76)], (0, 0, 0), black, 32)
    for a in (0.6, 2.7, 4.7):
        rod((0.18 * math.cos(a), 0.6, 0.18 * math.sin(a)), (0.32 * math.cos(a), 0, 0.3 * math.sin(a)), 0.017, steel, 8)
    lathe([(0.31, 0.79), (0.31, 0.8)], (0, 0, 0), glow("#e2571f", 1.4), 28)
    for i in range(9):
        k = -0.28 + i * 0.07
        half = math.sqrt(0.33 ** 2 - k * k)
        rod((k, 0.85, -half), (k, 0.85, half), 0.007, steel, 6)
    for x, z in ((-0.14, 0.05), (0.0, -0.08), (0.13, 0.08), (-0.02, 0.17)):
        pipe([(x - 0.08, 0.875, z), (x, 0.885, z + 0.015), (x + 0.08, 0.875, z)], 0.026, paint("#a34a24", 0.4), 10)
    lamp((0, 1.05, 0.2), 5, "#ff8a40", 0.1)
    # Lid propped behind
    lathe([(0.35, 0), (0.33, 0.1), (0.2, 0.22), (0.0, 0.26)], (0.05, 0.82, -0.32), gloss("#b8402c", 0.2, 0.2), 32, (-1.35, 0, 0))

    begin("deck", "hammock", (16.2, 0, -1.5))
    pole = wood("#8a6238", "#573a1f", "y")
    for s in (-1, 1):
        rod((s * 1.22, 0, 0), (s * 1.3, 1.6, 0), 0.05, pole, 14)
        lathe([(0.2, 0), (0.18, 0.06), (0.06, 0.09)], (s * 1.22, 0, 0), pole, 18)
        for z in (-0.4, -0.2, 0, 0.2, 0.4):
            rod((s * 1.29, 1.45, 0), (s * 0.95, 0.93, z), 0.008, cloth("#e0d2a8"), 6)
        rod((s * 0.95, 0.93, -0.44), (s * 0.95, 0.93, 0.44), 0.02, wood(*W, "z"), 10)
    stripe, d = canvas(256, 256, "#e8dcc0")
    for i, c in enumerate(("#c8553a", "#3f7a84", "#d9a637", "#c8553a")):
        d.rectangle((0, i * 64, 256, i * 64 + 34), fill=c)
    m = printed("hammock_stripe", stripe, (0.46, 0.46), 0.95, 0.15, 0.2)
    sheet(lambda u, v: ((u - 0.5) * 1.9, 0.93 - 0.42 * math.sin(math.pi * u) ** 0.8 + 0.16 * (2 * v - 1) ** 2 * math.sin(math.pi * u), 0.44 - 0.88 * v), 34, 14, m, thick=0.02)
    pillow((0.36, 0.14, 0.5), (-0.68, 0.84, 0), cloth("#ece4d0", "#cfc3a4"), (0, 0, -0.45), 0.5, 14, 0.06, 0.25)

    begin("deck", "surfboards", (17.95, 0, -2.18))
    for x, h, c, c2, tilt in ((-0.25, 2.05, "#e0b04a", "#c8553a", 0.05), (0.06, 2.25, "#5f9aa0", "#ece2cb", -0.02), (0.34, 1.95, "#ece2cb", "#3f7a84", -0.07)):
        pts = []
        for i in range(28):
            a = i * math.tau / 28
            k = math.sin(a)
            pts.append((0.22 * math.cos(a) * (1 - 0.35 * max(0, k) ** 2), h / 2 + h / 2 * k))
        prism(pts, 0.06, (x, 0, 0), gloss(c, 0.15, 0.15), 0.02, (-0.06, 0, tilt))
        box((0.05, h * 0.86, 0.008), (x - h / 2 * math.sin(tilt) * 1.0, h / 2, 0.036), gloss(c2, 0.2), 0, (-0.06, 0, tilt))

    begin("deck", "pool", (18.62, 0, -1.3))
    for y, c, k in ((0.09, "#3f8a96", 0.66), (0.25, "#e8dcc0", 0.655), (0.4, "#d9693f", 0.65)):
        pipe([(k * math.cos(a), y, k * 0.72 * math.sin(a)) for a in [math.tau * i / 40 for i in range(41)]], 0.093, gloss(c, 0.18, 0.05), 14)
    lathe([(0.62, 0), (0.62, 0.34)], (0, 0, 0), gloss("#6fb8bd", 0.04, 0.02), 40, squash=0.72)
    pillow((0.14, 0.11, 0.17), (0.24, 0.39, 0.1), gloss("#ecc13a", 0.3), (0, 0.9, 0), 0.9, 14)
    pillow((0.1,) * 3, (0.29, 0.48, 0.15), gloss("#ecc13a", 0.3), square=1, n=12)
    pillow((0.05, 0.02, 0.05), (0.33, 0.475, 0.195), gloss("#d9693f", 0.3), square=1, n=8)

    begin("deck", "boardwalk", (19.62, 0, -1.55))
    up = wood("#9a7146", "#614124", "y")
    box((0.1, 1.75, 0.1), (0, 0.87, 0), up, 0.012)
    for y, t, c, s in ((1.55, "BEACH", "#2f6f7c", 1), (1.25, "HOME", "#a83d2a", 1)):
        prism([(-0.42, -0.12), (0.34, -0.12), (0.47, 0), (0.34, 0.12), (-0.42, 0.12)], 0.035, (0.0, y, 0.07), paint(c, 0.6, 0.35), 0.01, (0, 0, 0.05 if y > 1.4 else -0.04))
        panel(0.62, 0.16, (-0.04, y, 0.092), flat("sign_" + t, _word(t, "#f3e8cc", c, (300, 78), 62), 0.6), (0, 0, 0.05 if y > 1.4 else -0.04))


def terrace():
    begin("terrace", at=(0, 0, 0))
    decking(1)
    railing(1, 14.3, 19.7)
    y = C.H
    begin("terrace", at=(0, y, 0))
    white = paint("#e4d8bb", 0.5, 0.35)
    # Poles carrying lanterns on a line
    for x in (15.0, 19.86):
        box((0.09, 2.35, 0.09), (x, 1.17, C.BACK + 0.07), white, 0.012)
    at = lambda t: (13.1 + 6.76 * t, 2.3 - 0.22 * abs(math.sin(t * math.pi * 3)), C.BACK + 0.12)
    pipe([at(i / 60) for i in range(61)], 0.008, paint("#3a3024"), 6)
    colors = ["#ffb648", "#ff8a58", "#ffd98a", "#f29a9a"]
    for i in range(1, 15):
        px, py, pz = at(i / 15)
        lathe([(0.03, -0.2), (0.085, -0.15), (0.1, -0.09), (0.085, -0.03), (0.03, 0.0)], (px, py, pz), glow(colors[i % 4], 1.5), 14, flute=0.05, flutes=8)
    for x in (14.4, 16.6, 18.8):
        lamp((x, 1.9, C.BACK + 0.8), 34, "#ffc07c", 0.25)
    # Parasol by the wall and a folded towel
    lathe([(0.24, 0), (0.24, 0.07), (0.05, 0.11)], (14.55, 0, -2.0), paint("#a79a80", 0.9), 22)
    rod((14.55, 0, -2.0), (14.55, 2.2, -2.0), 0.024, wood(*W, "y"), 10)
    seg = 24
    canopy = [(0.0, 2.42, 0.0)] + [(1.02 * math.cos(i * math.tau / seg), 1.98 + (0.04 if i % 3 else -0.02), 0.72 * math.sin(i * math.tau / seg)) for i in range(seg)]
    for part, c in ((0, "#c8553a"), (1, "#ece2cb")):
        mesh(canopy, [(0, 1 + i, 1 + (i + 1) % seg) for i in range(seg) if (i // 3) % 2 == part], cloth(c), (14.55, 0, -1.95), (0.1, 0, 0.06), closed=False)
    for i, c in enumerate(("#3f7a84", "#ece2cb", "#d9a637")):
        box((0.46, 0.06, 0.34), (15.05, 0.36 + i * 0.062, -2.1), cloth(c), 0.025)
    box((0.5, 0.33, 0.38), (15.05, 0.165, -2.1), wood(*W), 0.012)

    begin("terrace", "bucket", (15.05, y, -1.55))
    red = gloss("#d0492f", 0.25, 0.15)
    lathe([(0.13, 0), (0.135, 0.01), (0.18, 0.28), (0.195, 0.29), (0.195, 0.31), (0.165, 0.31), (0.15, 0.2)], (0, 0, 0), red, 26)
    pipe([(0.18 * math.cos(a), 0.3 + 0.2 * math.sin(a), 0) for a in [math.pi * i / 12 for i in range(13)]], 0.01, gloss("#ece2cb"), 8)
    for i in range(7):
        a = i * 0.9
        pipe([(0.1 * math.cos(a), 0.27, 0.1 * math.sin(a)), (0.17 * math.cos(a), 0.36, 0.17 * math.sin(a)), (0.23 * math.cos(a), 0.2, 0.22 * math.sin(a))], [0.024, 0.02, 0.01], gloss("#4f6b2f", 0.2), 7)

    begin("terrace", "tub", (16.55, y, -1.5))
    # Barrel hot tub with brass hoops
    n = 34
    stave = wood("#a86f40", "#6c4122", "y")
    for i in range(n):
        a = i * math.tau / n
        box((math.tau * 0.86 / n - 0.006, 0.86, 0.06), (0.86 * math.sin(a), 0.43, 0.86 * 0.92 * math.cos(a)), stave, 0.012, (0, a, 0))
    brass = metal("#b98d45")
    for h in (0.16, 0.66):
        pipe([(0.9 * math.cos(a), h, 0.9 * 0.92 * math.sin(a)) for a in [math.tau * i / 44 for i in range(45)]], 0.02, brass, 8)
    pipe([(0.86 * math.cos(a), 0.88, 0.86 * 0.92 * math.sin(a)) for a in [math.tau * i / 44 for i in range(45)]], 0.055, wood("#b98a58", "#7b5530"), 10)
    lathe([(0.82, 0.6), (0.82, 0.7)], (0, 0, 0), gloss("#63aab0", 0.05, 0.03), 44, squash=0.92)
    r = random.Random(12)
    for i in range(34):
        a, k = r.uniform(0, math.tau), r.uniform(0.35, 0.76)
        s = r.uniform(0.03, 0.09)
        pillow((s, s * 0.6, s), (k * math.cos(a), 0.71, k * 0.9 * math.sin(a)), gloss("#d9ecec", 0.1, 0), square=1, n=7)
    box((0.62, 0.2, 0.3), (-0.55, 0.1, 0.98), wood(*W), 0.015, (0, -0.5, 0))

    begin("terrace", "screen", (17.95, y, -1.95))
    for i, (x, a, c) in enumerate(((-0.42, 0.35, "#3f7a84"), (0.0, -0.3, "#c8553a"), (0.42, 0.35, "#3f7a84"))):
        box((0.44, 1.72, 0.035), (x, 0.92, 0), wood(*W, "y"), 0.012, (0, a, 0))
        box((0.35, 1.5, 0.045), (x, 0.92, 0), cloth(c, None, 70), 0.008, (0, a, 0))
    C.towel(0.42, 1.8, 0.1, 0.3, 0.55, cloth("#d9a637", None, 90))

    begin("terrace", "icebell", (18.72, y, -2.0))
    box((0.08, 1.5, 0.08), (0, 0.75, 0), wood(*W, "y"), 0.012)
    pipe([(0, 1.45, 0), (0.12, 1.5, 0.03), (0.22, 1.42, 0.05)], 0.016, brass, 8)
    lathe([(0.1, 0), (0.095, 0.02), (0.065, 0.08), (0.05, 0.14), (0.0, 0.17)], (0.22, 1.23, 0.05), metal("#d2a13f", 0.2), 24)
    im, d = canvas(180, 230, "#f0e4c6")
    d.polygon([(60, 120), (120, 120), (90, 205)], fill="#c98f4e")
    for x, yy, c in ((68, 98, "#d98fa0"), (112, 98, "#f7eedb"), (90, 66, "#8a5a3a")):
        d.ellipse((x - 30, yy - 28, x + 30, yy + 28), fill=c)
    panel(0.36, 0.46, (0, 0.92, 0.05), flat("ice_sign", im, 0.6), (0, 0, -0.03))

    begin("terrace", "scope", (19.35, y, -1.55))
    for a in (0.5, 2.6, 4.7):
        rod((0, 1.05, 0), (0.33 * math.cos(a), 0, 0.33 * math.sin(a)), 0.02, wood("#8a5430", "#4c2a15", "y"), 8)
    lathe([(0.05, 1.02), (0.05, 1.1)], (0, 0, 0), brass, 14)
    pipe([(0.36, 1.32, 0.12), (-0.02, 1.16, 0.0), (-0.04, 1.15, 0.0), (-0.32, 1.04, -0.09)], [0.07, 0.062, 0.045, 0.04], gloss("#2f5a66", 0.25, 0.3), 18)
    for t, q in ((0.0, 0.078), (0.55, 0.066)):
        a = (0.36 - 0.38 * t, 1.32 - 0.16 * t, 0.12 - 0.12 * t)
        rod(a, (a[0] - 0.04, a[1] - 0.017, a[2] - 0.012), q, brass, 18)


def beach():
    begin("beach")
    top = 2 * C.H - C.SLAB
    trim = paint("#e8dcc0", 0.45, 0.25)
    clap = _weatherboard()
    # Left end wall, papered inside
    import kit
    mid, depth = (C.FRONT + C.BACK) / 2, C.FRONT - C.BACK
    box((0.3, 2 * C.H + 0.2, depth + 0.1), (-0.17, C.H - 0.1, mid - 0.05), clap, 0)
    for level, name in ((0, "galley"), (1, "washroom")):
        yy = level * C.H
        box((0.02, C.H - C.SLAB, depth), (0.004, yy + (C.H - C.SLAB) / 2, mid), kit._mats["boards_" + name], 0)
        box((0.03, 1.0, depth), (0.015, yy + 0.5, mid), kit._mats["boards_%s_low" % name], 0.004)
        box((0.06, 0.05, depth), (0.03, yy + 1.0, mid), trim, 0.01)
        box((0.08, 0.07, depth), (0.04, yy + C.H - C.SLAB - 0.045, mid), trim, 0.02)
    # The outer wall between the rooms and the decks
    for level in (0, 1):
        yy, high = level * C.H, C.H - C.SLAB
        a = kit._mats["boards_den" if level == 0 else "boards_bunkroom"]
        for x, m in ((12.965, a), (13.05, clap)):
            box((0.09, high, C.LANE - C.BACK), (x, yy + high / 2, (C.LANE + C.BACK) / 2), m, 0.004)
            box((0.09, high - 2.25, C.FRONT - C.LANE), (x, yy + (high + 2.25) / 2, mid + (C.LANE - C.BACK) / 2), m, 0.004)
        box((0.24, 2.25, 0.09), (13.0, yy + 1.125, C.LANE + 0.03), trim, 0.015)
        box((0.24, 0.1, C.FRONT - C.LANE + 0.03), (13.0, yy + 2.27, (C.FRONT + C.LANE) / 2 + 0.015), trim, 0.015)
    # Roof of faded shingles over the rooms only
    y, end = 2 * C.H - 0.02, 13.35
    box((end + 0.5, 0.3, 0.12), ((end - 0.5) / 2, y - 0.02, C.FRONT + 0.06), trim, 0.02)
    box((end + 0.6, 0.09, 0.22), ((end - 0.6) / 2, y + 0.16, C.FRONT + 0.12), trim, 0.02)
    im, d = canvas(384, 384, "#2b474d")
    r = random.Random(4)
    for j in range(8):
        for i in range(9):
            k = r.randint(-15, 15)
            wrap_draw(im, lambda a, b: d.rectangle((a + 2, b - 6, a + 44, b + 44), fill=(74 + k, 120 + k, 122 + k)), i * 48 + (24 if j % 2 else 0), j * 48)
    roof = printed("shingles", im, (1.3, 1.3), 0.85, 0.4, 0.7)
    mesh([(-0.6, y + 0.2, C.FRONT + 0.25), (end + 0.1, y + 0.2, C.FRONT + 0.25), (end - 0.15, y + 2.2, -0.8), (-0.2, y + 2.2, -0.8)], [(0, 1, 2, 3)], roof, closed=False)
    pipe([(-0.25, y + 2.2, -0.8), (end - 0.1, y + 2.2, -0.8)], 0.1, trim, 12)
    gable = [(C.FRONT + 0.1, 0.1), (-0.8, 2.12), (C.BACK - 0.1, 0.6), (C.BACK - 0.1, 0.0), (C.FRONT + 0.1, 0.0)]
    k = len(gable)
    mesh([(x, y + h, z) for x in (13.0, 13.12) for z, h in gable], [tuple(range(k)), tuple(range(k, 2 * k))] + [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)], clap)
    # Weather vane and stove pipe
    pipe([(3.0, y + 1.5, -0.2), (3.0, y + 2.7, -0.2)], 0.11, metal("#8b8f8a", 0.45), 16)
    lathe([(0.19, 0), (0.17, 0.05), (0.02, 0.18)], (3.0, y + 2.74, -0.2), metal("#8b8f8a", 0.45), 18)
    rod((9.0, y + 2.25, -0.8), (9.0, y + 3.0, -0.8), 0.018, metal("#5a4a3a"), 8)
    prism([(-0.36, 0), (-0.2, 0.1), (0.05, 0.13), (0.24, 0.05), (0.38, 0.13), (0.38, -0.1), (0.24, -0.03), (0.05, -0.1), (-0.2, -0.08)], 0.02, (9.0, y + 3.02, -0.8), metal("#c0923f", 0.35), 0.004)

    # Boardwalk to the beach, continuing the deck
    m = wood("#a98760", "#73563a", "z")
    box((6.5, 0.03, 1.96), (23.3, -0.09, 0.3), paint("#33251a", 0.9), 0)
    for i in range(34):
        box((0.182, 0.06, 2.0), (20.1 + i * 0.19, -0.03 + r.uniform(-0.006, 0.006), 0.3), m, 0.006, (0, r.uniform(-0.01, 0.01), 0))
    for x in (20.5, 22.4, 24.3, 26.2):
        rod((x, -0.3, -0.75), (x, 0.7, -0.75), 0.05, wood("#8a6238", "#573a1f", "y"), 12)
    rope = cloth("#cbb27c", "#9c8450", 40)
    for i in range(3):
        a = 20.5 + 1.9 * i
        pipe([(a + 1.9 * t / 12, 0.6 - 0.2 * math.sin(math.pi * t / 12), -0.75) for t in range(13)], 0.02, rope, 8)
    # The last of the sun on the beach behind
    area((8, 5.5, -4.2), (9, -0.3, -9.5), 1300, (44, 3), "#ffb888")
    # Sand with ripples, dune grass, stones and shells
    n = Nodes("sand")
    fine = n.noise(70, 4, shift=False)
    c = n.mix(n.ramp(n.noise(0.7, 5, shift=False), [(0.3, lin("#c39d68")), (0.7, lin("#ddbd88"))]), n.ramp(fine, [(0.3, (0.72, 0.7, 0.66, 1)), (0.65, (1, 1, 1, 1))]), 1.0, "MULTIPLY")
    n.bump(fine, 0.4, 0.015)
    sand = n.done(c, 0.95)
    dip = lambda z: 0.09 * max(0, z - 3.2)
    sheet(lambda u, v: (-14 + 48 * u, -0.27 - dip(13 - 23 * v) + 0.05 * math.sin(u * 40 + 3 * math.sin(v * 9)) * math.sin(v * 21), 13 - 23 * v), 80, 50, sand)
    _tide(r)
    _dinghy()
    tuft = leaf("#a3a05c", "#6d7a42")
    for x, z, s in ((-1.2, -0.9, 1.1), (-2.5, -1.6, 1.4), (-4.3, -0.8, 1.0), (-6.0, -2.0, 1.5), (21.3, -1.9, 1.0), (23.4, -2.4, 1.3), (25.6, -1.7, 1.1), (1.5, 2.6, 0.5), (12.2, 2.8, 0.55)):
        pillow((1.5 * s, 0.5 * s, 1.0 * s), (x, -0.24, z), sand, square=1, n=14, lump=0.2)
        for i in range(int(26 * s)):
            a, h = r.uniform(0, math.tau), r.uniform(0.4, 0.85) * s
            bx, bz = x + r.gauss(0, 0.2 * s), z + r.gauss(0, 0.13 * s)
            pipe([(bx, -0.1, bz), (bx + 0.1 * math.cos(a) * s, -0.1 + h * 0.65, bz + 0.05 * math.sin(a)), (bx + 0.34 * math.cos(a) * s, -0.1 + h, bz + 0.12 * math.sin(a))], [0.013, 0.01, 0.002], tuft, 4)
    for i in range(26):
        x, s = r.uniform(-7, 27), r.uniform(0.06, 0.2)
        pillow((s * 1.4, s * 0.7, s), (x, -0.24, r.uniform(2.1, 4.2)), paint(r.choice(["#b8a88e", "#94877a", "#d8c8ae", "#c98f78"]), 0.8), (0, r.uniform(0, 3), 0), 0.8, 9, 0.2)
    # Sandcastle
    for x, z, k in ((22.6, 2.6, 1.0), (23.1, 2.75, 0.8), (22.85, 2.35, 1.25)):
        lathe([(0.2 * k, 0), (0.16 * k, 0.34 * k), (0.19 * k, 0.35 * k), (0.19 * k, 0.42 * k), (0.12 * k, 0.42 * k)], (x, -0.26, z), sand, 14)
    rod((22.85, 0.25, 2.35), (22.85, 0.62, 2.35), 0.01, wood(*W, "y"), 6)
    prism([(0, 0), (0.2, 0.06), (0, 0.13)], 0.008, (22.86, 0.47, 2.35), paint("#c8452f"), 0)


def _tide(r):
    """The sea comes up to the front of the picture and holds the evening sky."""
    edge = lambda x: 4.7 + 0.42 * math.sin(x * 0.37 + 0.6) + 0.2 * math.sin(x * 0.93) + 0.07 * math.sin(x * 2.7)
    n = Nodes("wetsand")
    n.bump(n.noise(60, 3, shift=False), 0.15, 0.004)
    wet = n.done(n.ramp(n.noise(1.1, 4, shift=False), [(0.3, lin("#5f4636")), (0.7, lin("#7d5e46"))]), 0.16, 0.0, 0.7)
    n = Nodes("tide")
    ripple = n.noise(3.2, 5, (0.45, 1, 1.5), shift=False)
    n.bump(ripple, 0.35, 0.03)
    sea = n.done(n.ramp(ripple, [(0.3, lin("#27405c")), (0.7, lin("#4a6480"))]), 0.07, 0.0, 0.9)
    foam = paint("#fff1e4", 0.85, 0.1)
    span = lambda u: -14 + 48 * u
    sheet(lambda u, v: (span(u), -0.262 - 0.09 * max(0, edge(span(u)) - 0.75 + 1.5 * (1 - v) - 3.2) + 0.04, edge(span(u)) - 0.75 + 1.5 * (1 - v)), 160, 6, wet)
    level = lambda x: -0.262 - 0.09 * (edge(x) - 3.2) + 0.03
    sheet(lambda u, v: (span(u), level(span(u)) + 0.02 * math.sin(v * 40), 13 - (13 - edge(span(u))) * v), 160, 40, sea)
    # Lace along the edge, and two older lines further out
    for back, wide, gap in ((0.0, 0.13, 0.0), (0.75, 0.06, 0.45), (1.7, 0.05, 0.55)):
        lace = lambda x, k: edge(x) + back + 0.12 * math.sin(x * 1.9 + back * 5) + wide * (0.7 + 0.5 * math.sin(x * 5.3 + back)) * k
        for i in range(150):
            a, b = -14 + 48 * i / 150, -14 + 48 * (i + 1) / 150
            if r.random() < gap:
                continue
            sheet(lambda u, v: (a + (b - a) * u, level(a + (b - a) * u) + 0.035, lace(a + (b - a) * u, 1 - v)), 5, 2, foam)
    for x, z, c in ((8.4, 3.6, "#e0673f"), (17.6, 3.9, "#d98a4a"), (25.4, 3.3, "#e0673f")):
        pts = []
        for i in range(10):
            a, k = i * math.tau / 10 + x, 0.19 if i % 2 == 0 else 0.075
            pts.append((k * math.cos(a), k * math.sin(a)))
        prism(pts, 0.05, (x, -0.22 - 0.09 * max(0, z - 3.2), z), paint(c, 0.8), 0.015, (-math.pi / 2, 0, 0))


def _dinghy():
    """A little rowing boat pulled up out of the water."""
    begin("beach", at=(3.2, -0.28, 4.1))
    long, half = 1.45, 0.5
    def side(u, v):
        x = (u - 0.5) * 2
        w = half * (1 - abs(x) ** 2.6) ** 0.7 * (0.45 + 0.55 * v)
        return x * long * (0.88 + 0.12 * v), 0.06 + 0.42 * v + 0.16 * x * x * v, w
    hull, inside = gloss("#e9dcc2", 0.35, 0.35), wood("#a8794a", "#6d4728")
    sheet(side, 30, 8, hull, thick=0.035, rot=(0.12, 0.28, 0.04))
    sheet(lambda u, v: (lambda p: (p[0], p[1], -p[2]))(side(1 - u, v)), 30, 8, hull, thick=0.035, rot=(0.12, 0.28, 0.04))
    for s in (-1, 1):
        rim = [(lambda p: (p[0], p[1], s * p[2]))(side(i / 24, 1.0)) for i in range(25)]
        pipe([tuple(p) for p in kit._rot(rim, (0.12, 0.28, 0.04))], 0.032, gloss("#3f7a84", 0.3), 8)
    for x, wide in ((-0.6, 0.56), (0.15, 0.68), (0.8, 0.46)):
        box((0.2, 0.03, wide), (x, 0.36, 0), inside, 0.008, (0.12, 0.28, 0.04))
    for z in (0.12, -0.16):
        rod((-0.9, 0.5, z), (1.15, 0.56, z * 0.4 + 0.1), 0.022, wood(*W), 8)
    begin("beach")


def _weatherboard():
    im, d = canvas(256, 512, "#5f9092")
    r = random.Random(2)
    for j in range(8):
        k = r.randint(-8, 8)
        d.rectangle((0, j * 64, 256, j * 64 + 63), fill=(104 + k, 152 + k, 150 + k))
        d.rectangle((0, j * 64 + 56, 256, j * 64 + 63), fill=(52, 84, 86))
        d.line((0, j * 64 + 1, 256, j * 64 + 1), fill=(140, 184, 180), width=2)
    return printed("weatherboard", im, (0.8, 1.3), 0.7, 0.35)


def backdrop(path):
    """The sun going down over the bay."""
    from scipy.ndimage import gaussian_filter, zoom
    w, h, sea = 4096, 1536, 1065
    ys = np.arange(h)
    img = np.zeros((h, w, 3))
    stops = [(0, (40, 46, 104)), (400, (98, 78, 140)), (700, (206, 110, 118)), (930, (255, 164, 96)), (sea, (255, 204, 130))]
    water = [(sea, (232, 142, 108)), (sea + 40, (134, 98, 132)), (1190, (52, 74, 116)), (1245, (84, 96, 128)), (1262, (240, 196, 176)), (1275, (150, 98, 88)), (1536, (132, 88, 78))]
    for c in range(3):
        up = np.interp(ys, [s[0] for s in stops], [s[1][c] for s in stops])
        low = np.interp(ys, [s[0] for s in water], [s[1][c] for s in water])
        img[..., c] = np.where(ys < sea, up, low)[:, None]
    g = np.random.default_rng(11)
    cloud = sum(zoom(g.normal(size=(6 * 2 ** k, 6 * 2 ** k)), (h / (6 * 2 ** k), w / (6 * 2 ** k)), order=3) / 1.7 ** k for k in range(5))
    a = np.clip((gaussian_filter(cloud, 5) - 0.3) * 0.6, 0, 0.6)[..., None] * (np.clip((sea - 60 - ys) / 260, 0, 1) * np.clip(ys / 300 + 0.4, 0, 1))[:, None, None]
    img = img * (1 - a) + np.array((255, 150, 120)) * a
    # Sun, its glow and the glitter below it
    sx, sy = 2520, 960
    X, Y = np.meshgrid(np.arange(w), ys)
    dist = np.hypot(X - sx, Y - sy)
    halo = (np.exp(-dist / 230) * 0.75)[..., None] * (Y < sea)[..., None]
    img = img * (1 - halo) + np.array((255, 232, 176)) * halo
    disc = np.clip((64 - dist) / 3, 0, 1)[..., None] * (Y < sea)[..., None]
    img = img * (1 - disc) + np.array((255, 246, 214)) * disc
    ripple = zoom(g.normal(size=(h // 4, w // 40)), (4, w / (w // 40)), order=1)[:h, :w]
    band = (Y > sea) & (Y < 1250)
    near = np.exp(-((X - sx) / (60 + (Y - sea) * 1.6)) ** 2)
    glint = np.where(band, np.clip(ripple - 0.5 + near * 0.9, 0, 1) * (0.12 + 0.75 * near), 0)[..., None]
    img = img * (1 - glint) + np.array((255, 232, 184)) * glint
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    # Headland with a lighthouse, small sails, gulls
    r = random.Random(8)
    for base, col, x0, x1, high in ((sea + 4, "#6a5678", 2900, 4096, 95), (sea + 10, "#4a4468", 0, 1240, 150)):
        pts = [(x0, base)]
        for x in range(x0, x1 + 1, 16):
            t = (x - x0) / (x1 - x0)
            t = t if x0 else 1 - t
            pts.append((x, base - high * t ** 0.6 * (0.85 + 0.15 * math.sin(x * 0.012)) - 5 * math.sin(x * 0.05)))
        d.polygon(pts + [(x1, base)], fill=col)
    lx, ly = 800, sea - 92
    d.polygon([(lx - 20, ly), (lx + 20, ly), (lx + 13, ly - 150), (lx - 13, ly - 150)], fill="#c9b0b4")
    for k in (30, 90):
        d.polygon([(lx - 18, ly - k), (lx + 18, ly - k), (lx + 16, ly - k - 28), (lx - 16, ly - k - 28)], fill="#b5533e")
    d.rectangle((lx - 11, ly - 174, lx + 11, ly - 150), fill="#ffe2a0")
    d.polygon([(lx - 16, ly - 174), (lx + 16, ly - 174), (lx, ly - 194)], fill="#7a3a2e")
    for x, s in ((1660, 1.0), (2060, 0.6), (3150, 1.3), (3380, 0.7)):
        b = sea + 16 * s
        d.polygon([(x - 26 * s, b), (x + 28 * s, b), (x + 18 * s, b + 11 * s), (x - 18 * s, b + 11 * s)], fill="#5a4a48")
        d.polygon([(x, b - 4), (x, b - 86 * s), (x + 40 * s, b - 8)], fill="#f6e6cc")
        d.polygon([(x - 4, b - 4), (x - 4, b - 68 * s), (x - 28 * s, b - 8)], fill="#d9775a")
    for x, y, s in ((1900, 520, 26), (2010, 570, 18), (3300, 460, 24), (900, 600, 18)):
        d.arc((x - 2 * s, y, x, y + s * 1.4), 200, 340, fill="#6a5f66", width=4)
        d.arc((x, y, x + 2 * s, y + s * 1.4), 200, 340, fill="#6a5f66", width=4)
    im = im.filter(ImageFilter.GaussianBlur(1.1)).point(lambda v: int(v * 0.93))
    im.save(path, quality=90)


def build():
    deck()
    terrace()
    beach()
