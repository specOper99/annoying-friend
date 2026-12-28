"""Out of doors at the camp site: the clearing, the jetty and the decks above
them (x 6 to 20), the outside of the van and treehouse, the forest and the
night sky."""
import math
from kit import *
import common as C
from camper import CREAM, ORANGE, lantern
from cabin import _word, boards, bunting
from seaside import decking

LOG = ("#7d5c3c", "#46301d")


def branch(points, r, mat=None, seg=9):
    pipe(points, r, mat or C.bark(), seg)


def foliage(c, size, n, seed, light="#5f7f3c", dark="#2c4526", big=0.2):
    """A cloud of leaves round a dark heart."""
    r = random.Random(seed)
    pillow(tuple(s * 1.62 for s in size), c, leaf("#2c3f22", "#18261a"), square=0.9, n=12, lump=0.22)
    v, f = [], []
    for i in range(n):
        y = 1 - 2 * (i + 0.5) / n
        a = i * 2.39996 + r.uniform(-0.3, 0.3)
        k = math.sqrt(max(0, 1 - y * y))
        d = Vector((math.cos(a) * k, y, math.sin(a) * k))
        if d.z < -0.35:
            continue  # nobody sees the back
        lift = r.uniform(0.82, 1.12)
        p = Vector((c[0] + d.x * size[0] * lift, c[1] + d.y * size[1] * lift, c[2] + d.z * size[2] * lift))
        s = big * r.uniform(0.7, 1.3)
        out = (d + Vector((r.uniform(-0.7, 0.7), r.uniform(-0.3, 0.8), r.uniform(-0.1, 0.8)))).normalized()
        along = out.cross(Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1)))).normalized()
        side = out.cross(along)
        b = len(v)
        for q in (p - along * s, p - side * s * 0.5 + out * s * 0.1, p + along * s, p + side * s * 0.5 + out * s * 0.1):
            v.append(tuple(q))
        f.append((b, b + 1, b + 2, b + 3))
    mesh(v, f, leaf(light, dark), smooth=False, closed=False)


def pine(x, z, h, seed, y=-0.1):
    """A conifer: drooping, ragged skirts of needles."""
    r = random.Random(seed)
    rod((x, y, z), (x, y + h * 0.9, z), 0.035 * h ** 0.8, C.bark(), 8)
    tiers, seg = 9, 26
    m = leaf("#4a6f4e", "#1f3a2e")
    for i in range(tiers):
        t = i / tiers
        top = y + h * (0.24 + 0.76 * (t + 1.25 / tiers))
        low = y + h * (0.13 + 0.76 * t)
        wide = h * 0.21 * (1 - t) ** 0.85 + 0.05
        v, f = [(x, min(top, y + h * 1.03), z)], []
        for ring, (k, drop) in enumerate(((0.42, 0.45), (1.0, 1.0))):
            for j in range(seg):
                a = j * math.tau / seg + i * 0.7
                q = wide * k * ((1.12 if j % 2 else 0.74) if ring else 1.0) * r.uniform(0.9, 1.1)
                yy = top + (low - top) * drop - (0.05 * h * 0.12 if ring and j % 2 else 0)
                v.append((x + q * math.cos(a), yy, z + q * math.sin(a)))
        for j in range(seg):
            n = (j + 1) % seg
            f += [(0, 1 + n, 1 + j), (1 + j, 1 + n, 1 + seg + n, 1 + seg + j)]
        mesh(v, f, m, smooth=False, closed=False)


def tuft(x, z, s, r, m, y=-0.03, n=16):
    for _ in range(int(n * s)):
        a, h = r.uniform(0, math.tau), r.uniform(0.16, 0.36) * s
        bx, bz = x + r.gauss(0, 0.07 * s), z + r.gauss(0, 0.05 * s)
        pipe([(bx, y, bz), (bx + 0.05 * math.cos(a) * s, y + h * 0.65, bz + 0.03 * math.sin(a)), (bx + 0.17 * math.cos(a) * s, y + h, bz + 0.08 * math.sin(a))], [0.011, 0.009, 0.002], m, 4)


def fern(x, z, s, r, y=-0.03):
    m = leaf("#5d7f3f", "#31502c")
    for i in range(9):
        a = i * math.tau / 9 + r.uniform(-0.2, 0.2)
        ln = s * r.uniform(0.5, 0.75)
        v, f = [], []
        for k in range(8):
            t = k / 7
            px, py = ln * t, s * 0.5 * math.sin(t * 2.3)
            w = 0.09 * s * math.sin(math.pi * min(1, 0.15 + t * 0.9)) * (1.0 if k % 2 else 0.55)
            for q in (-w, w):
                v.append((x + math.cos(a) * px - math.sin(a) * q, y + py, z + math.sin(a) * px * 0.7 + math.cos(a) * q))
        for k in range(7):
            f.append((2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2))
        mesh(v, f, m, smooth=False, closed=False)


def rail(level, x0, x1):
    """Crooked branches and rope along the back."""
    y, r = level * C.H, random.Random(x0)
    rope = cloth("#b79c68", "#86704a", 40)
    n = max(1, round((x1 - x0) / 1.3))
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        branch([(x, y, C.BACK + 0.1), (x + r.uniform(-0.05, 0.05), y + 0.55, C.BACK + 0.1), (x + r.uniform(-0.04, 0.04), y + 1.08, C.BACK + 0.1)], [0.055, 0.045, 0.038])
        if i < n:
            w = (x1 - x0) / n
            for h in (0.45, 0.92):
                pipe([(x + w * t / 10, y + h - 0.08 * math.sin(math.pi * t / 10), C.BACK + 0.1) for t in range(11)], 0.02, rope, 8)


def fairy_lights(x0, x1, y, z, sag=0.3, n=9):
    at = lambda t: (x0 + (x1 - x0) * t, y - sag * math.sin(math.pi * t), z)
    pipe([at(i / 24) for i in range(25)], 0.007, paint("#2a241c"), 6)
    for i in range(n):
        x, yy, _ = at((i + 0.5) / n)
        pillow((0.055, 0.08, 0.055), (x, yy - 0.055, z), glow(["#ffcf73", "#ff9a5a", "#ffe3a0"][i % 3], 4.0), square=1, n=8)


# --- Ground floor ----------------------------------------------------------

def clearing():
    begin("clearing")
    r = random.Random(3)
    # Trodden earth where everyone walks
    n = Nodes("earth")
    fine = n.noise(38, 6, shift=False)
    c = n.mix(n.ramp(n.noise(1.1, 5, shift=False), [(0.32, lin("#5b4630")), (0.7, lin("#87694a"))]), n.ramp(fine, [(0.3, (0.6, 0.58, 0.55, 1)), (0.68, (1, 1, 1, 1))]), 1.0, "MULTIPLY")
    n.bump(fine, 0.6, 0.03)
    earth = n.done(c, 0.97, spec=0.1)
    sheet(lambda u, v: (6.05 + 8.1 * u, 0.0 + 0.006 * math.sin(u * 23 + v * 6), 1.9 - 4.9 * v), 40, 26, earth)
    grass = leaf("#6f8a45", "#3e5a2f")
    for _ in range(34):
        x = r.uniform(6.3, 13.7)
        tuft(x, r.choice((r.uniform(-2.95, -2.45), r.uniform(1.25, 1.8))), r.uniform(0.6, 1.1), r, grass, 0.0, 12)
    for _ in range(22):
        s = r.uniform(0.04, 0.11)
        pillow((s * 1.5, s * 0.8, s), (r.uniform(6.3, 13.8), 0.01, r.choice((r.uniform(-2.7, -2.0), r.uniform(0.9, 1.7)))), paint(r.choice(["#7b766c", "#5f5b55", "#8f8676"]), 0.85), (0, r.uniform(0, 3), 0), 0.7, 9, 0.2)
    fairy_lights(6.15, 10.2, 2.78, -2.1, 0.32, 12)
    # Posts that hold up the deck
    for x in (9.75, 13.85):
        branch([(x, 0, C.BACK + 0.15), (x + 0.04, 1.5, C.BACK + 0.15), (x, C.H - 0.2, C.BACK + 0.15)], [0.13, 0.105, 0.1], seg=14)
        for s in (-1, 1):
            branch([(x + 0.03, 2.1, C.BACK + 0.15), (x + s * 0.55, C.H - 0.24, C.BACK + 0.15)], 0.05)
    # Stairs of split logs
    begin("clearing", "stairs")
    x0, x1, z0, z1, k = 13.3, 10.4, -1.8, -0.8, 13
    run, rise = (x1 - x0) / k, C.H / k
    tread, side = wood(*LOG, "z"), wood("#6b4a2d", "#3a2616")
    for i in range(k):
        x, y = x0 + run * i, rise * (i + 1)
        box((-run + 0.07, 0.075, z1 - z0 + 0.06), (x + run / 2 + 0.02, y - 0.038, (z0 + z1) / 2), tread, 0.022)
    for z in (z0 + 0.12, z1 - 0.1):
        a = math.atan2(C.H, x1 - x0)
        box((math.hypot(C.H, x1 - x0) - 0.1, 0.2, 0.08), ((x0 + x1) / 2 + 0.05, C.H / 2 - 0.2, z), side, 0.02, (0, 0, a))
    for i in (0, 4, 8, 12):
        x, y = x0 + run * (i + 0.5), rise * (i + 1)
        branch([(x, y - 0.1, z1), (x + 0.02, y + 0.85, z1)], [0.04, 0.032])
    pipe([(x0 + run * (0.5 + 12 * t / 24), rise * (1 + 12 * t / 24) + 0.82 - 0.07 * abs(math.sin(t / 8 * math.pi)), z1) for t in range(25)], 0.024, cloth("#b79c68", "#86704a", 40), 8)

    begin("clearing", "log", (6.8, 0, -1.9))
    branch([(-0.5, 0.2, 0.05), (0.0, 0.215, 0), (0.55, 0.2, -0.04)], [0.21, 0.225, 0.2], seg=20)
    lathe([(0.19, 0), (0.15, 0.003), (0.14, -0.06)], (0.56, 0.2, -0.04), paint("#2a1a10", 0.9), 20, (0, 0, -math.pi / 2))
    branch([(-0.2, 0.36, 0.05), (-0.3, 0.6, 0.1)], [0.05, 0.03])
    pillow((0.5, 0.1, 0.3), (0.12, 0.41, 0), leaf("#7d9444", "#4d662f"), square=0.8, n=14, lump=0.3)
    for x, y, z, s in ((-0.36, 0.33, 0.17, 1.0), (-0.27, 0.27, 0.22, 0.75), (0.35, 0.38, 0.1, 0.9)):
        lathe([(0.018 * s, 0), (0.015 * s, 0.07 * s)], (x, y, z), paint("#e6d8b8"), 10)
        lathe([(0.055 * s, 0.06 * s), (0.045 * s, 0.09 * s), (0.0, 0.112 * s)], (x, y, z), gloss("#b8402c", 0.4, 0.2), 14)
    for i in range(16):  # ants, off to work
        pillow((0.022, 0.012, 0.012), (-0.45 + i * 0.062, 0.012 + 0.0 * i, 0.33 + 0.04 * math.sin(i * 0.9)), paint("#1c100a", 0.4), (0, 0.3 * math.cos(i), 0), 1, 6)

    begin("clearing", "firepit", (7.95, 0, -1.35))
    stone = [paint(q, 0.9, 0.35) for q in ("#7b766c", "#625d56", "#8f8676")]
    for i in range(11):
        a = i * math.tau / 11
        pillow((0.21, 0.16, 0.17), (0.43 * math.cos(a), 0.06, 0.33 * math.sin(a)), stone[i % 3], (0, -a, 0), 0.65, 10, 0.18)
    pillow((0.62, 0.05, 0.46), (0, 0.02, 0), glow("#d4431a", 1.6), square=1, n=12)
    char = paint("#2b1d14", 0.9, 0.4)
    for i in range(5):
        a = i * math.tau / 5 + 0.3
        rod((0.29 * math.cos(a), 0.05, 0.22 * math.sin(a)), (-0.05 * math.cos(a), 0.36, -0.04 * math.sin(a)), 0.042, char, 9)
    for x, z, h, w, c, p in ((0.0, 0.0, 0.62, 0.15, "#ff6a10", 1.5), (-0.12, 0.05, 0.42, 0.11, "#f0440c", 1.3), (0.13, 0.04, 0.46, 0.1, "#ff560e", 1.3), (0.02, 0.08, 0.38, 0.08, "#ffc23a", 1.7)):
        lathe([(w * 0.5, 0.08), (w, 0.08 + h * 0.22), (w * 0.62, 0.08 + h * 0.55), (w * 0.2, 0.08 + h * 0.85), (0.0, 0.08 + h)], (x, 0, z), glow(c, p), 14, flute=0.12, flutes=5)
    lamp((0, 0.85, 0.45), 95, "#ff9440", 0.3)
    # Marshmallows on sticks, and a plate of s'mores on a stump
    for s, a in ((1, 0.2), (1, 0.75)):
        tip = (0.12 + 0.1 * a, 0.62 + 0.1 * a, 0.2)
        rod((0.62, 0.1, 0.34 - 0.2 * a), tip, 0.009, wood(*LOG), 6)
        pillow((0.085, 0.07, 0.07), tip, paint("#f3e2c0" if a > 0.5 else "#c98f4e", 0.7), (0, 0, 0.7), 0.5, 10)
    lathe([(0.17, 0), (0.15, 0.06), (0.15, 0.36)], (0.42, 0, -0.38), C.bark(), 20, flute=0.04, flutes=9)
    lathe([(0.0, 0.362), (0.12, 0.364), (0.15, 0.385)], (0.42, 0, -0.38), gloss("#e8dcc0", 0.2), 22)
    for i in range(3):
        for h, c in ((0.0, "#b87a3c"), (0.018, "#4a2616"), (0.034, "#f6ecd8"), (0.054, "#b87a3c")):
            box((0.085, 0.017, 0.085), (0.36 + i * 0.06, 0.385 + h + 0.0 * i, -0.4 + 0.05 * (i % 2)), paint(c, 0.8), 0.005, (0, 0.5 * i, 0.1 * (i - 1)))

    begin("clearing", "campchair", (9.05, 0, -1.45))
    steel, canvas_ = metal("#8f938e", 0.35), cloth("#a8452f", "#7f3222", 80)
    for s in (-1, 1):
        rod((s * 0.4, 0.02, 0.32), (s * 0.4, 0.98, -0.3), 0.02, steel, 10)
        rod((s * 0.4, 0.02, -0.3), (s * 0.4, 0.62, 0.32), 0.02, steel, 10)
        pillow((0.1, 0.05, 0.62), (s * 0.41, 0.65, 0.04), wood(*LOG, "z"), square=0.4, n=10)
    sheet(lambda u, v: ((u - 0.5) * 0.8, 0.45 - 0.07 * math.sin(math.pi * u) * math.sin(math.pi * (1 - v)) + 0.02 * v, 0.3 - 0.55 * v), 18, 12, canvas_, thick=0.03)
    sheet(lambda u, v: ((u - 0.5) * 0.8, 0.52 + 0.55 * v, -0.2 - 0.12 * v - 0.07 * math.sin(math.pi * u)), 18, 12, canvas_, thick=0.03)
    panel(0.4, 0.13, (0, 0.88, -0.21), flat("chairbaz", _word("BAZ", "#f0e2bd", "#93402c", (240, 80), 64), 0.9), (-0.2, 0, 0))
    lathe([(0.045, 0), (0.05, 0.12), (0.042, 0.12)], (0.47, 0.68, 0.18), gloss("#3f7a84", 0.25), 16)

    begin("clearing", "tent", (10.3, 0, -2.0))
    m = cloth("#c9902f", "#9a6a20", 90)
    w, h, d = 0.88, 1.62, 0.62
    for z, s in ((d, 1), (-d + 0.2, -1)):
        pass
    for s in (-1, 1):
        sheet(lambda u, v, s=s: (s * (w * (1 - v) + 0.06 * math.sin(math.pi * v)) , h * v + 0.02, (d - (2 * d) * u) * s - 0.0), 14, 14, m, thick=0.02)
    # Door flaps, one tied back
    prism([(-w + 0.03, 0.02), (-0.08, 0.02), (0.0, h - 0.04)], 0.02, (0, 0, d - 0.02), m, 0)
    prism([(0.3, 0.02), (w - 0.03, 0.02), (0.0, h - 0.04)], 0.02, (0, 0, d - 0.02), m, 0)
    prism([(-0.1, 0.02), (0.32, 0.02), (0.0, h - 0.1)], 0.01, (0, 0, d - 0.12), paint("#22150c", 0.95), 0)
    rod((0, 0, d + 0.02), (0, h + 0.14, d + 0.02), 0.024, wood(*LOG, "y"), 9)
    for s in (-1, 1):
        rod((0, h + 0.06, d), (s * 1.12, 0.02, d + 0.24), 0.007, cloth("#e0d2a8"), 5)
        rod((s * 1.1, -0.02, d + 0.24), (s * 1.16, 0.12, d + 0.26), 0.014, wood(*LOG, "y"), 6)
    pillow((0.4, 0.16, 0.24), (0.18, 0.1, d - 0.04), cloth("#3f6f7a"), square=0.6, n=12, lump=0.1)

    begin("clearing", "cooler", (13.72, 0, -1.75))
    box((0.56, 0.36, 0.42), (0, 0.2, 0), gloss("#b8402c", 0.3, 0.2), 0.035)
    box((0.6, 0.1, 0.46), (0, 0.43, 0), gloss("#ece2cb", 0.3, 0.2), 0.035)
    pipe([(-0.24, 0.44, 0.24), (-0.22, 0.34, 0.27), (0.22, 0.34, 0.27), (0.24, 0.44, 0.24)], 0.013, metal("#b9bab4"), 8)
    lathe([(0.06, 0), (0.065, 0.02), (0.065, 0.14), (0.025, 0.2), (0.022, 0.25)], (-0.12, 0.48, 0), gloss("#7a3512", 0.1), 18)
    lathe([(0.03, 0.245), (0.03, 0.275)], (-0.12, 0.48, 0), gloss("#c8452f", 0.3), 14)


def jetty():
    begin("jetty")
    m = wood("#8c7050", "#54402b", "z")
    r = random.Random(9)
    n = 32
    w = (20.0 - 14.0) / n
    for i in range(n):
        x = 14.0 + w * (i + 0.5)
        lo = C.BACK if x < 17.95 else -0.95
        box((w - 0.012, 0.06, 1.55 - lo + r.uniform(-0.04, 0.05)), (x, -0.03 + r.uniform(-0.006, 0.006), (1.5 + lo) / 2), m, 0.008)
    beam = wood("#6b5238", "#3a2a1a")
    box((6.0, 0.18, 0.09), (17.0, -0.15, 1.44), beam, 0.015)
    box((3.95, 0.18, 0.09), (15.97, -0.15, C.BACK), beam, 0.015)
    box((2.0, 0.18, 0.09), (18.95, -0.15, -0.95), beam, 0.015)
    rope = cloth("#b79c68", "#86704a", 40)
    for x, z, h in ((14.15, 1.52, 0.3), (16.1, 1.52, 0.22), (18.05, 1.52, 0.34), (19.9, 1.52, 0.25), (17.95, -2.5, 0.75), (19.95, -1.0, 0.8), (16.0, -2.55, 0.65)):
        branch([(x, -1.0, z), (x, h, z)], [0.1, 0.085], seg=12)
        for i in range(3):
            pipe([(x + 0.1 * math.cos(a), h - 0.14 + i * 0.035, z + 0.1 * math.sin(a)) for a in [math.tau * k / 12 for k in range(13)]], 0.016, rope, 6)
    # The lookout above rests on these
    for x in (15.3 + 0.35, 17.85):
        branch([(x, -0.2, C.BACK + 0.12), (x + 0.05, 1.6, C.BACK + 0.12), (x, C.H - 0.2, C.BACK + 0.12)], [0.12, 0.1, 0.1], seg=12)
        branch([(x + 0.03, 2.2, C.BACK + 0.12), (x - 0.5, C.H - 0.24, C.BACK + 0.12)], 0.045)
    # The pole you slide down
    rod((14.5, 0, -1.3), (14.5, C.H + 1.1, -1.3), 0.035, metal("#b98d45", 0.25), 14)
    lathe([(0.13, 0), (0.12, 0.03), (0.04, 0.05)], (14.5, 0, -1.3), metal("#b98d45", 0.25), 18)
    # Reeds in the shallows
    reed = leaf("#7f8f4c", "#46602f")
    for i in range(34):
        x, z, h = r.uniform(18.2, 19.8), r.uniform(-3.4, -2.6), r.uniform(0.8, 1.5)
        lean = r.uniform(-0.15, 0.15)
        pipe([(x, -0.5, z), (x + lean * 0.4, -0.4 + h * 0.6, z), (x + lean, -0.4 + h, z)], [0.012, 0.01, 0.004], reed, 5)
        if i % 4 == 0:
            pillow((0.05, 0.2, 0.05), (x + lean * 0.8, -0.42 + h * 0.86, z), cloth("#6b4022", "#4a2a15"), square=0.6, n=8)

    begin("jetty", "canoe", (15.0, 0, -1.7))
    # Upside down on two trestles
    red = gloss("#a83a26", 0.3, 0.35)

    def hull(u, v):
        t = 2 * u - 1
        k = max(0.0, 1 - abs(t) ** 2.6)
        a = math.pi * v
        return (t * 0.98, 0.52 + 0.1 * abs(t) ** 3 * -1 + 0.42 * k ** 0.6 * math.sin(a), 0.36 * k * math.cos(a))
    sheet(hull, 34, 14, red, thick=0.025)
    pipe([(t / 12 * 0.98, 0.53 - 0.1 * abs(t / 12) ** 3, 0.37 * max(0, 1 - abs(t / 12) ** 2.6)) for t in range(-12, 13)], 0.022, wood("#b98a58", "#7b5530"), 8)
    for x in (-0.6, 0.6):
        for s in (-1, 1):
            rod((x, 0.55, 0), (x + 0.02, 0, s * 0.3), 0.028, wood(*LOG, "y"), 8)
    panel(0.6, 0.13, (0, 0.68, 0.355), flat("canoe", _word("HMS BAZ", "#efe2c4", "#983422", (330, 72), 56), 0.5), (-0.5, 0, 0))
    rod((-0.75, 0.05, 0.42), (0.7, 0.1, 0.42), 0.02, wood("#b98a58", "#7b5530"), 8)
    prism([(0, -0.07), (0.34, -0.09), (0.4, 0), (0.34, 0.09), (0, 0.07)], 0.018, (0.62, 0.1, 0.42), wood("#b98a58", "#7b5530"), 0.006)

    begin("jetty", "baitbox", (15.9 + 0.12, 0, -1.7))
    box((0.4, 0.2, 0.26), (0, 0.11, 0), gloss("#4d6b4a", 0.35, 0.4), 0.02)
    box((0.42, 0.05, 0.28), (0, 0.33, -0.13), gloss("#4d6b4a", 0.35, 0.4), 0.018, (-1.1, 0, 0))
    box((0.36, 0.03, 0.22), (0, 0.21, 0), wood("#c49a66", "#8a6236"), 0.004)
    lathe([(0.06, 0), (0.06, 0.05), (0.03, 0.05), (0.03, 0.02)], (-0.08, 0.225, 0.02), gloss("#7fd1c7", 0.3), 18)
    for x, c in ((0.06, "#d9693f"), (0.12, "#ecc13a")):
        pillow((0.05,) * 3, (x, 0.25, 0.04), gloss(c, 0.3), square=1, n=8)

    begin("jetty", "rod", (17.2, 0, -1.2))
    # A stool, a bucket and a rod on a forked stick
    lathe([(0.27, 0.42), (0.28, 0.46), (0.26, 0.49), (0.0, 0.5)], (0, 0, 0), cloth("#5b6b3a", "#414e28"), 26)
    for a in (0.6, 2.7, 4.8):
        rod((0.18 * math.cos(a), 0.45, 0.18 * math.sin(a)), (0.27 * math.cos(a), 0, 0.27 * math.sin(a)), 0.02, wood(*LOG, "y"), 8)
    lathe([(0.12, 0), (0.15, 0.25), (0.16, 0.26), (0.13, 0.26), (0.12, 0.2), (0, 0.2)], (-0.42, 0, -0.35), metal("#8fa39c", 0.4), 22)
    for s, a in ((1, 0.3), (1, -0.4)):
        pillow((0.05, 0.24, 0.1), (-0.42 + a * 0.15, 0.32, -0.35), gloss("#8fa9b0", 0.2, 0.3), (0, 0.4, a), 0.8, 10)
    branch([(0.42, 0, -0.55), (0.45, 0.5, -0.55), (0.52, 0.64, -0.55)], [0.02, 0.018, 0.012])
    pipe([(0.1, 0.32, -0.55), (0.6, 0.72, -0.56), (1.15, 1.28, -0.58), (1.42, 1.62, -0.6)], [0.018, 0.013, 0.008, 0.004], wood("#b98a58", "#7b5530"), 8)
    rod((1.42, 1.62, -0.6), (1.5, -0.38, -0.7), 0.003, cloth("#e8e2d0"), 4)
    pillow((0.06, 0.08, 0.06), (1.5, -0.36, -0.7), gloss("#c8452f", 0.3), square=1, n=10)

    begin("jetty", "jettylamp", (17.95, 0, -1.1))
    branch([(0, 0, 0), (0.02, 0.9, 0), (0, 1.62, 0)], [0.05, 0.042, 0.035])
    pipe([(0, 1.56, 0), (0.12, 1.68, 0.03), (0.2, 1.6, 0.05)], 0.013, metal("#5a5148"), 8)
    lantern((0.2, 1.09, 0.05), 48, 0.03)

    begin("jetty", "trail", (19.5, 0, -1.0))
    branch([(0, 0, 0), (0.03, 0.9, 0), (0, 1.75, 0)], [0.06, 0.05, 0.045])
    for y, t, s in ((1.5, "TRAIL", 0.05), (1.18, "NO BEARS", -0.05)):
        prism([(-0.44, -0.12), (0.32, -0.12), (0.46, 0), (0.32, 0.12), (-0.44, 0.12)], 0.045, (0.0, y, 0.07), wood("#a57a4a", "#6a4526"), 0.012, (0, 0, s))
        panel(0.64, 0.16, (-0.05, y, 0.096), flat("sign_" + t, _word(t, "#f3e8cc", "#7d5836", (320, 80), 56), 0.8), (0, 0, s))


# --- Upstairs ---------------------------------------------------------------

def canopy():
    begin("canopy", at=(0, 0, 0))
    decking(1, 6.0, 14.0)
    rail(1, 8.4, 13.9)
    y = C.H
    begin("canopy", at=(0, y, 0))
    fairy_lights(8.0, 13.9, 2.5, C.BACK + 0.14, 0.4, 14)
    lamp((12.0, 1.9, C.BACK + 0.9), 26, "#ffbf74", 0.25)
    # Log bench with a blanket
    branch([(11.0, 0.24, -2.2), (12.7, 0.24, -2.2)], 0.14, seg=16)
    C.towel(11.5, 0.42, -2.03, 0.5, 0.36, cloth("#c9702f", "#96501f", 90))

    begin("canopy", "hollow", (7.2, y, -1.75))
    # The old tree the whole place hangs from, open at the front
    n, seg = 15, 34
    v, f = [], []
    r = random.Random(4)
    wob = [r.uniform(-0.05, 0.05) for _ in range(seg)]

    def radius(t, a):
        return 0.66 - 0.1 * min(1, t * 2.2) + 0.12 * max(0, 0.12 - t) * 8 * 0.6 - 0.14 * max(0, t - 0.8) * 5 + 0.045 * math.sin(a * 7 + t * 3) + wob[int(a / math.tau * seg) % seg] * 0.5
    for j in range(n):
        t = j / (n - 1)
        for i in range(seg):
            a = i * math.tau / seg
            v.append((radius(t, a) * math.cos(a), t * 3.4, radius(t, a) * 0.86 * math.sin(a)))
    for j in range(n - 1):
        for i in range(seg):
            a = (i + 0.5) * math.tau / seg
            h = (j + 0.5) / (n - 1) * 3.4
            if ((a - math.pi / 2) / 0.62) ** 2 + ((h - 0.92) / 0.95) ** 2 < 1:
                continue
            q = (i + 1) % seg
            f.append((j * seg + i, (j + 1) * seg + i, (j + 1) * seg + q, j * seg + q))
    mesh(v, f, C.bark(), closed=False)
    prism([(0.5 * math.cos(q) , 0.95 + 1.0 * math.sin(q)) for q in [math.tau * i / 24 for i in range(24)]], 0.04, (0, 0.02, 0.18), paint("#1a100a", 0.95), 0)
    pipe([(0.35 * math.cos(q), 0.92 + 0.98 * math.sin(q), 0.52 - 0.05 * abs(math.cos(q))) for q in [math.tau * i / 26 for i in range(27)]], 0.06, C.bark(), 9)
    for x, yy, z in ((-0.12, 1.25, 0.24), (0.02, 1.25, 0.24)):
        pillow((0.05, 0.05, 0.02), (x, yy, z), glow("#ffd76a", 1.5), square=1, n=8)

    begin("canopy", "decklamp", (9.4, y, -2.1))
    branch([(0, 0, 0), (-0.02, 1.0, 0), (0, 1.9, 0)], [0.055, 0.045, 0.04])
    pipe([(0, 1.84, 0), (0.12, 1.96, 0.05), (0.2, 1.88, 0.08)], 0.013, metal("#5a5148"), 8)
    lantern((0.2, 1.37, 0.08), 52, 0.03)

    begin("canopy", "forage", (13.75, y, -1.75))
    wicker = printed("wicker", _wicker(), (0.12, 0.12), 0.95, 0.3, 0.6)
    lathe([(0.17, 0), (0.23, 0.2), (0.24, 0.23), (0.21, 0.23), (0.2, 0.19)], (0, 0, 0), wicker, 26, squash=0.85)
    pipe([(0.22 * math.cos(a), 0.22 + 0.26 * math.sin(a), 0) for a in [math.pi * i / 14 for i in range(15)]], 0.018, wicker, 8)
    r = random.Random(6)
    for i in range(24):
        a, k = r.uniform(0, math.tau), r.uniform(0, 0.17)
        pillow((0.045,) * 3, (k * math.cos(a) - 0.03, 0.225 + r.uniform(0, 0.03), k * 0.8 * math.sin(a)), gloss("#3f4a9c", 0.35, 0.3), square=1, n=7)
    for x, z in ((0.1, 0.05), (0.02, 0.12), (0.12, -0.06)):
        cone((x, 0.26, z), 0.055)


def cone(at, s):
    """A pine cone."""
    m = paint("#7d5232", 0.85, 0.4)
    lathe([(0.0, -s), (s * 0.8, -s * 0.5), (s * 0.9, 0), (s * 0.5, s * 0.8), (0, s * 1.3)], at, m, 14, (0.3, 0, 0.8), flute=0.18, flutes=7)


def _wicker():
    im, d = canvas(128, 128, "#8a6236")
    for i in range(4):
        for j in range(4):
            x, y = i * 32, j * 32
            if (i + j) % 2:
                d.rounded_rectangle((x + 1, y + 4, x + 31, y + 27), 8, fill="#c49a5c")
            else:
                d.rounded_rectangle((x + 4, y + 1, x + 27, y + 31), 8, fill="#a97d44")
    return im


def lookout():
    begin("lookout", at=(0, 0, 0))
    decking(1, 14.0, 18.0)
    rail(1, 14.1, 17.9)
    y = C.H
    begin("lookout", at=(0, y, 0))
    # Roofed corner: two poles and a scrap of tarpaulin
    for x in (14.75, 16.1):
        branch([(x, 0, -2.3), (x + 0.03, 1.3, -2.3), (x, 2.3, -2.3)], [0.05, 0.045, 0.04])
    fairy_lights(16.1, 17.9, 2.25, C.BACK + 0.14, 0.22, 6)
    lathe([(0.11, 0), (0.12, 0.02), (0.12, 0.3), (0.1, 0.33)], (17.75, 0, -2.2), gloss("#5b6b3a", 0.4, 0.3), 18)  # thermos
    lathe([(0.09, 0.33), (0.09, 0.42)], (17.75, 0, -2.2), gloss("#d8ccb0", 0.3), 18)
    lamp((16.4, 1.8, C.BACK + 0.9), 34, "#ffbf74", 0.25)

    begin("lookout", "blind", (15.4, y, -1.95))
    # Owl hide: canvas on sticks, with a slot to look through
    m = cloth("#66753f", "#44522b", 70)
    for s in (-1, 1):
        branch([(s * 0.52, 0, 0), (s * 0.52, 1.8, -0.02)], 0.032)
    sheet(lambda u, v: ((u - 0.5) * 1.04, 0.03 + 1.12 * v, 0.05 + 0.03 * math.sin(u * 14)), 26, 12, m, thick=0.018)
    sheet(lambda u, v: ((u - 0.5) * 1.04, 1.36 + 0.4 * v, 0.05 + 0.03 * math.sin(u * 14)), 26, 6, m, thick=0.018)
    box((1.02, 0.24, 0.02), (0, 1.25, -0.06), paint("#1c1610", 0.95), 0)
    r = random.Random(15)
    for i in range(30):
        x, yy = r.uniform(-0.5, 0.5), r.choice((r.uniform(0.2, 1.1), r.uniform(1.4, 1.75)))
        s = r.uniform(0.05, 0.1)
        pillow((s * 1.6, s, 0.014), (x, yy, 0.09), leaf("#7d9444", "#4d662f") if i % 3 else leaf("#8a6a3a", "#5a4426"), (0, 0, r.uniform(0, 3)), 0.9, 7)

    begin("lookout", "bitebell", (16.75, y, -2.1))
    branch([(0, 0, 0), (0.02, 0.8, 0), (0, 1.5, 0)], [0.045, 0.04, 0.034])
    pipe([(0, 1.45, 0), (0.12, 1.52, 0.03), (0.2, 1.45, 0.05)], 0.014, metal("#5a5148"), 8)
    lathe([(0.1, 0), (0.095, 0.02), (0.065, 0.08), (0.05, 0.14), (0.0, 0.17)], (0.2, 1.27, 0.05), metal("#d2a13f", 0.2), 24)
    rod((0.2, 1.3, 0.05), (0.22, 0.0, 0.08), 0.005, cloth("#e0d2a8"), 5)
    panel(0.34, 0.14, (0.0, 1.0, 0.05), flat("bite", _word("BITE!", "#a83d2a", "#e6d6b0", (240, 100), 66), 0.8), (0, 0, 0.06))

    begin("lookout", "binoculars", (17.35, y, -1.6))
    for a in (0.5, 2.6, 4.7):
        rod((0, 1.05, 0), (0.3 * math.cos(a), 0, 0.3 * math.sin(a)), 0.02, wood(*LOG, "y"), 8)
    lathe([(0.05, 1.02), (0.05, 1.12)], (0, 0, 0), metal("#b98d45"), 14)
    black = gloss("#35423a", 0.35, 0.35)
    for z in (-0.07, 0.07):
        pipe([(-0.2, 1.17, z), (-0.05, 1.19, z), (0.02, 1.2, z), (0.22, 1.23, z)], [0.036, 0.045, 0.062, 0.07], black, 18)
        rod((0.2, 1.227, z), (0.225, 1.231, z), 0.075, metal("#b98d45"), 18)
        rod((0.226, 1.2315, z), (0.23, 1.232, z), 0.06, gloss("#6f8fb0", 0.05), 18)
    rod((-0.02, 1.19, -0.07), (-0.02, 1.19, 0.07), 0.03, black, 12)


# --- Everything around ------------------------------------------------------

def woods():
    begin("woods")
    r = random.Random(1)
    trim = paint("#e2d3b4", 0.5, 0.3)
    import kit
    mid, depth = (C.FRONT + C.BACK) / 2, C.FRONT - C.BACK
    # --- The van seen from outside: end wall, nose, stripe, wheels
    body, cream, chrome = gloss(ORANGE, 0.25, 0.25), gloss(CREAM, 0.25, 0.2), metal("#c4c0b4", 0.3)
    high = C.H - C.SLAB
    box((0.02, high, depth), (0.006, high / 2, mid), kit._mats["boards_van"], 0)
    box((0.03, 0.9, depth), (0.016, 0.45, mid), kit._mats["boards_van_low"], 0.004)
    box((2.4, 1.3, depth + 0.12), (-1.2, 0.62, mid), body, 0.3, segs=8)
    box((1.0, 1.28, depth + 0.07), (-0.5, 0.62, mid), body, 0.02)
    box((1.95, 2.0, depth + 0.06), (-0.97, 1.96, mid), cream, 0.4, segs=8)
    box((0.9, 1.98, depth + 0.02), (-0.45, 1.96, mid), cream, 0.02)
    box((1.4, 0.78, depth + 0.1), (-1.25, 2.08, mid), gloss("#2c3d4a", 0.12, 0.05), 0.12, segs=5)
    box((0.12, 1.05, depth + 0.14), (-1.05, 2.02, mid), cream, 0.03)
    box((2.0, 0.07, 0.05), (-1.0, 1.1, C.FRONT + 0.075), chrome, 0.02)
    pillow((0.14, 0.4, 0.4), (-2.4, 0.8, 1.0), glow("#ffe6a8", 3.0), square=0.9, n=14)
    lamp((-2.85, 0.8, 1.3), 18, "#ffe0a0", 0.15)
    box((0.2, 0.17, depth + 0.3), (-2.42, 0.28, mid), chrome, 0.06)
    for x in (-1.35, 4.9):
        lathe([(0.36, 0), (0.4, 0.03), (0.4, 0.2), (0.36, 0.23)], (x, 0.02, C.FRONT - 0.08), paint("#241f1c", 0.8, 0.3), 32, (math.pi / 2, 0, 0))
        lathe([(0.24, 0.225), (0.2, 0.25), (0.08, 0.27), (0.0, 0.28)], (x, 0.02, C.FRONT - 0.08), chrome, 26, (math.pi / 2, 0, 0))
    # Sill and gutter: the van's own colours along the cut edge
    box((6.0, 0.24, 0.06), (3.05, -0.13, C.FRONT + 0.05), body, 0.02)
    box((6.2, 0.05, 0.05), (3.05, 0.0, C.FRONT + 0.085), chrome, 0.015)
    box((6.3, 0.24, 0.16), (2.95, C.H - 0.12, C.FRONT + 0.08), cream, 0.05)
    box((6.3, 0.055, 0.03), (2.95, C.H - 0.18, C.FRONT + 0.165), body, 0.012)
    # --- Treehouse end wall
    y = C.H
    planks_, low = kit._mats["boards_tree"], kit._mats["boards_tree_low"]
    box((0.3, C.H, depth + 0.1), (-0.17, y + C.H / 2, mid - 0.05), planks_, 0)
    box((0.02, high, depth), (0.004, y + high / 2, mid), planks_, 0)
    box((0.03, 0.62, depth), (0.015, y + 0.31, mid), low, 0.004)
    # --- Walls between the rooms and the open air
    for level, a in ((0, kit._mats["boards_van"]), (1, planks_)):
        yy, out = level * C.H, body if level == 0 else planks_
        for x, m in ((5.965, a), (6.05, out)):
            box((0.09, high, C.LANE - C.BACK), (x, yy + high / 2, (C.LANE + C.BACK) / 2), m, 0.004)
            box((0.09, high - 2.25, C.FRONT - C.LANE), (x, yy + (high + 2.25) / 2, mid + (C.LANE - C.BACK) / 2), m, 0.004)
        box((0.24, 2.25, 0.09), (6.0, yy + 1.125, C.LANE + 0.03), trim, 0.015)
        box((0.24, 0.1, C.FRONT - C.LANE + 0.03), (6.0, yy + 2.27, (C.FRONT + C.LANE) / 2 + 0.015), trim, 0.015)
    # --- Treehouse roof: split shingles with moss
    y, end = 2 * C.H - 0.02, 6.45
    box((end + 0.5, 0.26, 0.12), ((end - 0.5) / 2, y - 0.02, C.FRONT + 0.06), wood("#6e4727", "#3d2513"), 0.03)
    im, d = canvas(384, 384, "#2c2118")
    for j in range(8):
        for i in range(9):
            k = r.randint(-16, 16)
            wrap_draw(im, lambda a, b: d.rectangle((a + 2, b - 6, a + 44, b + 44), fill=(112 + k, 86 + k, 58 + k) if (i * 3 + j) % 5 else (92 + k, 104 + k, 58)), i * 48 + (24 if j % 2 else 0), j * 48)
    roof = printed("tree_shingles", im, (1.5, 1.5), 0.9, 0.4, 0.8)
    mesh([(-0.6, y + 0.12, C.FRONT + 0.25), (end + 0.1, y + 0.12, C.FRONT + 0.25), (end - 0.2, y + 1.9, -0.8), (-0.2, y + 1.9, -0.8)], [(0, 1, 2, 3)], roof, closed=False)
    branch([(-0.35, y + 1.9, -0.8), (3.0, y + 1.98, -0.8), (end, y + 1.9, -0.8)], 0.11, seg=12)
    gable = [(C.FRONT + 0.1, 0.1), (-0.8, 1.85), (C.BACK - 0.1, 0.6), (C.BACK - 0.1, 0.0), (C.FRONT + 0.1, 0.0)]
    k = len(gable)
    mesh([(x, y + h, z) for x in (5.98, 6.1) for z, h in gable], [tuple(range(k)), tuple(range(k, 2 * k))] + [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)], planks_)

    # --- The old tree: roots, trunk under the deck, crown above
    tx, tz = 7.2, -2.75
    branch([(tx, -0.2, tz), (tx + 0.03, 1.2, tz), (tx, C.H - 0.1, tz)], [0.72, 0.52, 0.55], seg=22)
    for a in (0.2, 1.1, 2.1, 3.0):
        branch([(tx + 0.3 * math.cos(a), 0.3, tz + 0.3 * math.sin(a)), (tx + 0.85 * math.cos(a), 0.05, tz + 0.5 * math.sin(a)), (tx + 1.3 * math.cos(a), -0.12, tz + 0.7 * math.sin(a))], [0.24, 0.14, 0.05], seg=12)
    top = 2 * C.H + 0.1
    branch([(tx, top - 0.42, -1.75), (tx + 0.02, top + 0.1, -1.77), (tx + 0.1, top + 1.0, -1.9), (tx + 0.4, top + 2.6, -2.2)], [0.66, 0.61, 0.46, 0.28], seg=20)
    for pts, w in (([(7.3, top + 0.5, -1.9), (8.7, top + 0.9, -2.1), (10.6, top + 1.0, -2.4), (12.4, top + 1.5, -2.7)], [0.26, 0.2, 0.13, 0.06]),
                   ([(7.3, top + 1.0, -1.9), (6.2, top + 1.9, -2.2), (4.6, top + 2.4, -2.4)], [0.22, 0.15, 0.07]),
                   ([(7.4, top + 1.5, -2.0), (8.6, top + 2.2, -2.2), (9.6, top + 3.0, -2.5)], [0.2, 0.13, 0.06])):
        branch(pts, w, seg=12)
    for i, (x, yy, z, s) in enumerate(((8.9, 1.55, -2.5, 1.0), (10.6, 1.5, -2.7, 1.05), (12.4, 1.75, -2.9, 1.0), (7.4, 2.6, -2.5, 1.2), (5.4, 2.75, -2.8, 1.0), (9.6, 2.9, -2.9, 1.15), (3.8, 2.75, -3.1, 0.85), (11.6, 2.75, -3.2, 1.0))):
        foliage((x, top + yy, z), (1.25 * s, 0.72 * s, 0.85 * s), int(330 * s), 30 + i)
    # A second tree at the end of the lookout
    branch([(17.95, -0.8, -3.2), (18.0, 3.0, -3.1), (18.2, 6.0, -3.2), (18.7, 8.4, -3.4)], [0.36, 0.27, 0.22, 0.1], seg=16)
    branch([(18.15, 5.6, -3.2), (17.0, 6.5, -3.1), (15.8, 6.9, -3.0)], [0.14, 0.1, 0.05])
    branch([(18.2, 6.0, -3.2), (19.5, 6.9, -3.3), (20.6, 7.2, -3.4)], [0.14, 0.09, 0.05])
    for i, (x, yy, z, s) in enumerate(((15.7, 7.15, -3.2, 0.95), (17.2, 7.45, -3.3, 1.0), (19.0, 7.9, -3.5, 1.1), (20.6, 7.4, -3.5, 0.95))):
        foliage((x, yy, z), (1.2 * s, 0.68 * s, 0.8 * s), int(300 * s), 50 + i)

    # --- Forest floor, shore and lake
    n = Nodes("meadow")
    fine = n.noise(26, 6, shift=False)
    c = n.mix(n.ramp(n.noise(0.8, 5, shift=False), [(0.3, lin("#33472a")), (0.55, lin("#4f6636")), (0.75, lin("#6b6a40"))]), n.ramp(fine, [(0.3, (0.5, 0.52, 0.5, 1)), (0.68, (1, 1, 1, 1))]), 1.0, "MULTIPLY")
    n.bump(fine, 0.8, 0.05)
    meadow = n.done(c, 0.97, spec=0.1)

    def ground(u, v):
        x, z = -16 + 30.6 * u, 13 - 24 * v
        shore = 13.9 + 0.35 * math.sin(z * 1.3) + 0.2 * math.sin(z * 2.9)
        return (min(x, shore + 0.9), -0.05 + 0.05 * math.sin(x * 1.7 + z) * math.sin(z * 1.1) - 0.75 * max(0, min(1, (x - shore + 0.5) / 1.2)), z)
    sheet(ground, 120, 60, meadow)
    n = Nodes("lakewater")
    ripple = n.noise(5, 3, (0.35, 1.6, 1), shift=False)
    n.bump(ripple, 0.35, 0.05)
    water = n.done(n.ramp(ripple, [(0.3, lin("#122a3a")), (0.7, lin("#25475a"))]), 0.12, 0.0, 0.8)
    sheet(lambda u, v: (13.2 + 26 * u, -0.42, 13 - 16.4 * v), 30, 24, water)
    for x, z, s in ((16.2, 4.2, 1.0), (16.9, 3.5, 0.7), (21.6, 1.4, 1.0), (22.5, 2.3, 0.8), (21.0, -3.4, 0.9), (19.2, -4.4, 1.0)):
        pad = [(0.24 * s * math.cos(a), 0.24 * s * math.sin(a)) for a in [0.25 + (math.tau - 0.5) * i / 20 for i in range(21)]] + [(0, 0)]
        prism(pad, 0.012, (x, -0.41, z), leaf("#5f8a4a", "#3a6236"), 0, (-math.pi / 2, 0, r.uniform(0, 3)))
    for x, z in ((16.25, 4.15), (21.6, 1.35)):
        for i in range(8):
            a = i * math.tau / 8
            pillow((0.05, 0.03, 0.15), (x + 0.07 * math.cos(a), -0.35, z + 0.07 * math.sin(a)), paint("#f0dfe4", 0.6), (0.5, -a + math.pi / 2, 0), 1, 8)
        pillow((0.06, 0.05, 0.06), (x, -0.34, z), paint("#e8b83a"), square=1, n=8)
    grass = leaf("#64803f", "#364f2b")
    for _ in range(80):
        x, z = r.choice(((r.uniform(-6, 13.2), r.uniform(1.9, 4.2)), (r.uniform(6.2, 13.4), r.uniform(-4.2, -2.8)), (r.uniform(-6, -2.8), r.uniform(-3, 2))))
        tuft(x, z, r.uniform(0.8, 1.5), r, grass, -0.05, 10)
    for x, z, s in ((6.6, -3.6, 1.0), (8.9, -3.3, 1.2), (11.9, -3.2, 1.1), (13.2, -3.5, 1.2), (-3.4, 0.4, 1.3), (-4.4, 1.9, 1.1), (3.0, 2.7, 0.7), (12.9, 2.6, 0.8), (-3.2, -1.8, 1.3)):
        fern(x, z, s, r)
    for x, z, s in ((-4.2, 3.0, 0.5), (13.4, 3.3, 0.45), (13.9, 2.4, 0.3), (9.3, 3.4, 0.25), (13.6, -3.6, 0.5)):
        pillow((s * 1.5, s * 0.9, s * 1.1), (x, 0.0, z), paint("#6f6d68", 0.9, 0.45), (0, r.uniform(0, 3), 0), 0.75, 14, 0.18)
    # Pines behind the camp, thinning out towards the lake
    for x, z, h in ((-5.5, -3.5, 8.5), (-3.4, -5.2, 10.0), (-7.5, -6, 11), (6.5, -5.4, 8.6), (8.3, -4.6, 6.6), (9.9, -6.2, 9.4), (11.4, -4.9, 7.2), (13.0, -6.5, 8.8), (14.2, -8.0, 7.0), (-1.2, -6.5, 11.5), (2.2, -6.8, 11.5), (4.6, -6.2, 10.6)):
        pine(x, z, h, int(x * 10) + 200)
    # Moonlight on the trees behind
    area((14, 9, 2), (9, 2.5, -6), 900, (16, 5), "#9fb8f5")
    # The trail home: stepping boards on to the right
    m = wood("#8c7050", "#54402b", "z")
    for i in range(30):
        box((0.185, 0.06, 1.9), (20.1 + i * 0.19, -0.03 + r.uniform(-0.008, 0.008), 0.3), m, 0.006, (0, r.uniform(-0.02, 0.02), 0))
    for x in (20.6, 22.6, 24.6):
        for z in (-0.75, 1.3):
            branch([(x, -1.0, z), (x, 0.35 if z > 0 else 0.7, z)], [0.08, 0.065], seg=10)


def backdrop(path):
    """Moonrise over the lake: stars, mountains, a line of firs."""
    from scipy.ndimage import gaussian_filter, zoom
    w, h, shore = 4096, 1536, 1050
    ys = np.arange(h)
    g = np.random.default_rng(5)
    noise = lambda n, octaves, fall: sum(zoom(g.normal(size=(n * 2 ** k, n * 2 ** k)), (h / (n * 2 ** k), w / (n * 2 ** k)), order=3) / fall ** k for k in range(octaves))
    img = np.zeros((h, w, 3))
    stops = [(0, (13, 20, 52)), (380, (24, 40, 88)), (720, (46, 78, 124)), (930, (92, 128, 156)), (shore, (150, 172, 178))]
    for c in range(3):
        img[..., c] = np.interp(ys, [s[0] for s in stops], [s[1][c] for s in stops])[:, None]
    X, Y = np.meshgrid(np.arange(w), ys)
    # The milky way, then stars
    lane = np.exp(-((Y - 330 - (X - 1500) * 0.16) / 130.0) ** 2)
    cloud = np.clip(gaussian_filter(noise(6, 6, 1.6), 3) * 0.35 + 0.55, 0, 1.3)
    img += (lane * cloud)[..., None] * np.array((40, 44, 66))
    stars = np.zeros((h, w))
    n = 3400
    sx, sy = g.integers(2, w - 2, n), (g.beta(1, 1.7, n) * 960).astype(int) + 2
    stars[sy, sx] = g.pareto(2.2, n).clip(0.12, 5)
    spark = np.clip(gaussian_filter(stars, 0.8) * 5.0 + gaussian_filter(np.where(stars > 1.6, stars, 0), 3.0) * 14, 0, 1.0)
    fade = np.clip((960 - ys) / 500, 0, 1)[:, None]
    img += (spark * fade)[..., None] * np.array((226, 232, 255))
    # Moon
    mx, my = 2925, 790
    dist = np.hypot(X - mx, Y - my)
    img += (np.exp(-dist / 190) * 0.5 + np.exp(-dist / 620) * 0.22)[..., None] * np.array((176, 190, 206))
    face = np.clip((58 - dist) / 2.5, 0, 1)[..., None]
    seas = np.clip(gaussian_filter(noise(24, 3, 1.5), 4) * 0.22, 0, 0.28)[..., None]
    img = img * (1 - face) + np.array((250, 244, 222)) * (1 - seas) * face
    # Thin cloud lit from behind
    veil = np.clip(gaussian_filter(noise(5, 5, 1.8), (3, 14)) * 0.34 - 0.12, 0, 0.42) * np.exp(-((Y - 640) / 190.0) ** 2)
    img = img * (1 - veil[..., None]) + np.array((168, 186, 204)) * veil[..., None]
    # Three ridges, each darker, the last one bristling with firs
    xs = np.arange(w)
    def ridge(base, high, seed, detail):
        q = np.random.default_rng(seed)
        out = sum(high / (k + 1) ** 1.25 * np.sin((xs - 445) * (k + 1) * 0.0021 + q.uniform(0, 6.3)) for k in range(detail))
        return base - np.abs(out) * 0.75
    for base, high, col, seed, detail in ((930, 210, (96, 126, 152), 2, 14), (985, 130, (62, 92, 116), 6, 12)):
        line = ridge(base, high, seed, detail)[None, :]
        a = np.clip((Y - line) / 2.0, 0, 1) * (Y < shore)
        haze = np.clip((Y - line) / 190, 0, 1)[..., None]
        img = img * (1 - a[..., None]) + (np.array(col) * (1 - haze * 0.45) + np.array((150, 172, 182)) * haze * 0.45) * a[..., None]
    q = np.random.default_rng(9)
    firs = np.full(w, 1000.0)
    for _ in range(620):
        c, tall = q.uniform(0, w), q.uniform(40, 118) * (0.62 + 0.38 * abs(math.sin(_ * 1.7)))
        half = tall * q.uniform(0.2, 0.28)
        i0, i1 = max(0, int(c - half)), min(w, int(c + half))
        t = np.abs(np.arange(i0, i1) - c) / half
        jag = 0.12 * ((t * 7) % 1.0)
        firs[i0:i1] = np.minimum(firs[i0:i1], 1046 - tall * np.clip(1 - t + jag, 0, 1) - 14 * np.sin(c * 0.002) ** 2)
    a = np.clip((Y - firs[None, :]) / 1.6, 0, 1) * (Y < shore)
    img = img * (1 - a[..., None]) + np.array((26, 46, 60)) * a[..., None]
    # The lake holds the whole picture upside down, with a path of moonlight
    depth = ys[ys >= shore] - shore
    src = np.clip(shore - 1 - (depth * 1.25).astype(int), 0, h - 1)
    ripple = zoom(g.normal(size=(h // 5, w // 30)), (5.1, w / (w // 30)), order=1)[:h, :w]
    low = img[src].copy()
    shift = (ripple[shore:shore + len(depth)] * (2 + depth[:, None] * 0.05)).astype(int)
    low = np.take_along_axis(low, np.clip(X[shore:] + shift, 0, w - 1)[..., None].repeat(3, 2), 1)
    low = low * 0.72 + np.array((20, 40, 62)) * 0.28
    near = np.exp(-((X[shore:] - mx) / (40 + depth[:, None] * 0.35)) ** 2) * np.exp(-depth[:, None] / 420)
    glint = np.clip(ripple[shore:shore + len(depth)] * 0.8 + near * 1.1 - 0.45, 0, 1) * near
    low = low + glint[..., None] * np.array((104, 108, 100))
    mist = np.exp(-np.abs(Y - shore) / 26.0)[..., None] * 0.35
    img[shore:] = low
    img = img * (1 - mist) + np.array((158, 180, 190)) * mist
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7))
    im.save(path, quality=90)


def build():
    clearing()
    canopy()
    jetty()
    lookout()
    woods()
