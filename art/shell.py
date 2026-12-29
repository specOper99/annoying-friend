"""Outside of the house: end walls, roof, fire ladder and garden."""
import math
from kit import *
import common as C


def brick_image():
    im, d = canvas(512, 512, "#b9a68c")
    r = random.Random(5)
    for j in range(16):
        for i in range(-1, 9):
            x, y = i * 64 + (32 if j % 2 else 0), j * 32
            k = r.randint(-16, 16)
            c = (142 + k, 74 + k // 2, 52 + k // 3)
            wrap_draw(im, lambda a, b: d.rounded_rectangle((a + 2, b + 2, a + 60, b + 28), 3, fill=c), x, y) if 0 <= i < 8 else None
    return im.filter(ImageFilter.GaussianBlur(0.6))


def tile_roof():
    im, d = canvas(384, 384, "#3c2520")
    r = random.Random(9)
    for j in range(8):
        for i in range(8):
            x, y = i * 48 + (24 if j % 2 else 0), j * 48
            k = r.randint(-14, 14)
            wrap_draw(im, lambda a, b: d.rounded_rectangle((a + 2, b - 12, a + 46, b + 44), 14, fill=(126 + k, 66 + k // 2, 48 + k // 3)), x, y)
    return im


def _dormer(x, y, slope, roof, trim, lit):
    """A little gabled window in the roof."""
    foot, z = slope(0.2)
    w, h, back = 1.3, 1.12, slope(0.86)[1]
    side = paint("#a9bcb4", 0.6, 0.35)
    box((w, h, z - back), (x, foot + h / 2, (z + back) / 2), side, 0)
    prism([(-w / 2, 0), (w / 2, 0), (0, 0.62)], z - back, (x, foot + h, (z + back) / 2), side, 0)
    for s in (-1, 1):
        a = math.atan2(0.62, w / 2)
        box((math.hypot(0.62, w / 2) + 0.26, 0.08, z - back + 0.24), (x + s * (w / 4 + 0.03), foot + h + 0.33, (z + back) / 2 + 0.1), roof, 0.015, (0, 0, -s * a))
        box((math.hypot(0.62, w / 2) + 0.24, 0.11, 0.05), (x + s * (w / 4 + 0.03), foot + h + 0.3, z + 0.2), trim, 0.012, (0, 0, -s * a))
    begin("shell", "sign", (x, foot + 0.6, z))
    im, d = canvas(220, 240, "#ffc978" if lit else "#7f8fb4")
    if lit:
        d.rectangle((0, 0, 52, 240), fill="#c8843c")
        d.rectangle((168, 0, 220, 240), fill="#c8843c")
        d.ellipse((92, 150, 128, 186), fill="#8a4e24")
        d.polygon([(98, 156), (100, 138), (110, 152)], fill="#8a4e24")  # somebody's cat
        d.polygon([(122, 156), (120, 138), (110, 152)], fill="#8a4e24")
        d.ellipse((82, 176, 138, 250), fill="#8a4e24")
    else:
        for j in range(240):
            k = j / 240
            d.line((0, j, 220, j), fill=(int(120 + 130 * k), int(132 + 60 * k), int(170 - 40 * k)))
    panel(0.82, 0.86, (0, 0, 0.012), flat("dormer%d" % lit, im, 0.1, 1.15 if lit else 0.55))
    for dx, sx, sy, dy in ((-0.43, 0.08, 0.98, 0), (0.43, 0.08, 0.98, 0), (0, 0.04, 0.86, 0), (0, 0.86, 0.04, 0.12), (0, 0.94, 0.08, 0.46)):
        box((sx, sy, 0.06), (dx, dy, 0.03), trim, 0.01)
    box((1.05, 0.06, 0.2), (0, -0.48, 0.08), trim, 0.012)
    box((0.84, 0.15, 0.17), (0, -0.37, 0.15), wood("#8a5430", "#4c2a15"), 0.012)
    r = random.Random(int(x))
    for i in range(16):
        pillow((0.1, 0.1, 0.1), (-0.37 + i * 0.05, -0.27 + r.uniform(-0.02, 0.06), 0.15 + r.uniform(-0.05, 0.05)), leaf("#7a9a48", "#47682f") if i % 3 else paint(["#e0604a", "#f0b8c0"][i % 2], 0.6), square=1, n=7, lump=0.3)
    begin("shell")


def build():
    top = 2 * C.H - C.SLAB
    begin("shell")
    brick = printed("brick", brick_image(), (0.9, 0.9), 0.85, 0.3, 0.5)
    trim = paint("#e2d3b4", 0.45, 0.25)
    for x, s in ((-0.17, 1), (20.17, -1)):
        box((0.3, 2 * C.H + 0.2, C.FRONT - C.BACK + 0.1), (x, C.H - 0.1, (C.FRONT + C.BACK) / 2 - 0.05), brick, 0)
    # Papered inner faces of the end walls
    for x, level, paper, dado, h in (
            (0.0, 0, "wp_kitchen", "kitchen_tiles", 1.35), (0.0, 1, None, "bath_tiles", 1.5),
            (20.0, 0, "wp_hall", None, 0.95), (20.0, 1, "wp_landing", None, 0.95)):
        import kit
        s = 1 if x == 0 else -1
        y0, high = level * C.H, C.H - C.SLAB
        pm = kit._mats[paper] if paper else paint("#c9c39b", 0.8, 0.35)
        dm = kit._mats[dado] if dado else paint(*C.DADO["hall" if level == 0 else "landing"])
        depth, mid = C.FRONT - C.BACK, (C.FRONT + C.BACK) / 2
        if (x, level) == (20.0, 0):  # leave the doorway clear of panelling
            for a, b in ((C.BACK, -0.72), (0.52, C.FRONT)):
                box((0.03, h, b - a), (x + s * 0.015, y0 + h / 2, (a + b) / 2), dm, 0.004)
                box((0.06, 0.05, b - a), (x + s * 0.03, y0 + h, (a + b) / 2), dm, 0.01)
        else:
            box((0.03, h, depth), (x + s * 0.015, y0 + h / 2, mid), dm, 0.004)
            box((0.06, 0.05, depth), (x + s * 0.03, y0 + h, mid), trim if dado else dm, 0.01)
        box((0.02, high, depth), (x + s * 0.004, y0 + high / 2, mid), pm, 0)
        box((0.08, 0.07, depth), (x + s * 0.04, y0 + high - 0.045, mid), trim, 0.02)

    # Eaves and roof
    y = 2 * C.H - 0.02
    # The roof stops short of the attic hideout, which stays open to view
    cut = 6.2
    box((20.5 - cut, 0.3, 0.12), ((20.5 + cut) / 2, y - 0.02, C.FRONT + 0.06), trim, 0.02)
    box((20.6 - cut, 0.09, 0.22), ((20.6 + cut) / 2, y + 0.16, C.FRONT + 0.12), trim, 0.02)
    pipe([(cut, y + 0.26, C.FRONT + 0.24), (20.6, y + 0.26, C.FRONT + 0.24)], 0.07, metal("#6b5a48", 0.5), 12)
    roof = printed("roof", tile_roof(), (1.5, 1.5), 0.8, 0.35, 0.8)
    mesh([(cut, y + 0.2, C.FRONT + 0.25), (20.6, y + 0.2, C.FRONT + 0.25), (19.6, y + 2.3, -0.8), (cut, y + 2.3, -0.8)], [(0, 1, 2, 3)], roof, closed=False)
    rise = math.atan2(2.1, C.FRONT + 1.05)
    slope = lambda t: (y + 0.2 + 2.1 * t, C.FRONT + 0.25 + (-0.8 - C.FRONT - 0.25) * t)
    for i in range(15):  # each course lies on the one below
        yy, z = slope((i + 0.5) / 15)
        a, b = cut, 20.6 - (i + 0.5) / 15
        box((b - a, 0.05, 0.27), ((a + b) / 2, yy + 0.035, z), roof, 0.012, (rise + 0.13, 0, 0))
    moss = leaf("#8a9a48", "#5a6e34")
    q = random.Random(31)
    for _ in range(46):
        t, x = q.uniform(0.0, 0.95), q.choice((q.uniform(6.6, 9.5), q.uniform(13.2, 15.6), q.uniform(18.0, 20.0)))
        yy, z = slope(t)
        k = q.uniform(0.08, 0.22)
        pillow((k * 2.2, 0.05, k), (x, yy + 0.085, z), moss, (rise, 0, 0), 0.9, 8, 0.4)
    for x, lit in ((9.4, True), (17.0, False)):
        _dormer(x, y, slope, roof, trim, lit)
    # A slanting pane over the bathroom side, and a crooked aerial
    yy, z = slope(0.5)
    box((0.95, 0.09, 1.15), (12.1, yy + 0.07, z), wood("#6e4727", "#3d2513"), 0.02, (rise, 0, 0))
    box((0.8, 0.1, 1.0), (12.1, yy + 0.075, z), gloss("#8fa6c8", 0.04, 0.02), 0.005, (rise, 0, 0))
    iron_ = metal("#8d8a86", 0.4)
    rod((15.1, y + 2.6, -0.5), (15.25, y + 4.9, -0.5), 0.025, iron_, 8)
    for i in range(6):
        w = 0.62 - i * 0.07
        rod((15.17 - w, y + 3.9 + i * 0.16 - 0.06 * w, -0.5), (15.23 + w, y + 3.9 + i * 0.16 + 0.06 * w, -0.5), 0.012, iron_, 6)
    box((0.09, 0.12, math.hypot(2.1, C.FRONT + 1.05)), (cut, y + 1.22, (C.FRONT + 0.25 - 0.8) / 2), trim, 0.012, (rise, 0, 0))
    # Brick gable at the attic end, with its trim
    gable = [(C.FRONT, 0), (C.FRONT, 0.2), (-0.8, 2.36), (C.BACK - 0.1, 0.85), (C.BACK - 0.1, 0)]
    k = len(gable)
    mesh([(x, y + 0.02 + h, z) for x in (-0.32, -0.02) for z, h in gable], [tuple(range(k)), tuple(range(k, 2 * k))] + [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)], brick)
    low, high = gable[1], gable[2]
    box((0.4, 0.08, math.hypot(high[0] - low[0], high[1] - low[1]) + 0.1), (-0.17, y + 0.06 + (low[1] + high[1]) / 2, (low[0] + high[0]) / 2), trim, 0.012, (math.atan2(high[1] - low[1], low[0] - high[0]), 0, 0))
    pipe([(-0.35, y + 2.32, -0.8), (19.65, y + 2.32, -0.8)], 0.11, paint("#6b3a2a"), 12)
    box((0.9, 1.7, 0.7), (14.4, y + 2.1, -0.4), brick, 0)
    box((1.05, 0.12, 0.85), (14.4, y + 2.95, -0.4), trim, 0.02)
    for dx in (-0.22, 0.22):
        lathe([(0.13, 0), (0.11, 0.35), (0.13, 0.4)], (14.4 + dx, y + 3.0, -0.4), paint("#a2512f"), 18)

    # Fire ladder joining kitchen, bathroom and hideout
    red = paint("#8a2f22", 0.4, 0.5)
    for z in (-1.55, -1.05):
        rod((0.32, 0, z), (0.32, 2 * C.H + 0.85, z), 0.026, red, 12)
    for i in range(24):
        rod((0.32, 0.2 + i * 0.29, -1.55), (0.32, 0.2 + i * 0.29, -1.05), 0.018, red, 8)

    # Garden
    begin("shell", "ground")
    n = Nodes("grass")  # still wet
    fine = n.noise(40, 4, shift=False)
    c = n.mix(n.ramp(n.noise(0.9, 4, shift=False), [(0.3, lin("#4a6e36")), (0.7, lin("#7a9a48"))]), n.ramp(fine, [(0.3, (0.5, 0.5, 0.45, 1)), (0.7, (1, 1, 1, 1))]), 1.0, "MULTIPLY")
    n.bump(fine, 0.6, 0.02)
    grass = n.done(c, 0.62)
    sheet(lambda u, v: (-14 + 48 * u, -0.24 + 0.05 * math.sin(u * 60) * math.sin(v * 17), 3.8 - 14 * v), 60, 24, grass)
    slab = gloss("#8b8378", 0.16, 0.35)
    r = random.Random(8)
    for i in range(17):
        box((1.55 + r.uniform(-0.1, 0.1), 0.08, 1.0), (-6.4 + i * 1.95, -0.2, 2.9 + r.uniform(-0.05, 0.05)), slab, 0.03, (0, r.uniform(-0.03, 0.03), 0))
    begin("shell")
    fence = paint("#c9bc9c", 0.7, 0.45)
    for start, count in ((-13, 60), (20.7, 60)):
        for i in range(count):
            h = 0.95 + r.uniform(-0.03, 0.03)
            x = start + i * 0.21
            prism([(-0.07, 0), (0.07, 0), (0.07, h), (0, h + 0.09), (-0.07, h)], 0.025, (x, -0.2, -2.0), fence, 0, (0, 0, r.uniform(-0.02, 0.02)))
        for y in (0.15, 0.6):
            box((count * 0.21, 0.08, 0.03), (start + count * 0.105, y, -2.03), fence, 0)
    # Street lamps: one lights the path, one stands further down the road
    iron = gloss("#1f2b30", 0.35, 0.3)
    for x, z in ((22.0, 2.4), (-3.6, 0.9)):
        lathe([(0.13, 0), (0.13, 0.12), (0.06, 0.32), (0.045, 3.1)], (x, -0.22, z), iron, 16)
        lathe([(0.05, 0), (0.17, 0.06), (0.21, 0.42), (0.23, 0.44), (0.05, 0.62), (0.02, 0.72)], (x, 2.86, z), iron, 6)
        lathe([(0.1, 0.02), (0.19, 0.36)], (x, 2.92, z + 0.004), glow("#ffc877", 5.0), 6)
        lamp((x, 2.75, z + 0.32), 230, "#ffb45e", 0.12)
    # A lamp over the front door, and wet cobbles that catch it all
    lamp((20.7, 2.5, 0.2), 60, "#ffb868", 0.08)
    lathe([(0.05, 0), (0.11, 0.03), (0.09, 0.2), (0.03, 0.25)], (20.5, 2.45, 0.0), glow("#ffd08a", 4.0), 12)
    begin("shell", "ground")
    im, d = canvas(512, 512, "#15181d")
    r = random.Random(21)
    for j in range(10):
        for i in range(8):
            q, k = i * 64 + (32 if j % 2 else 0), r.randint(-12, 12)
            wrap_draw(im, lambda a, b: d.rounded_rectangle((a + 3, b + 3, a + 61, b + 48), 13, fill=(104 + k, 98 + k, 100 + k)), q, j * 51.2)
    cobbles = printed("cobbles", im, (2.2, 2.2), 0.17, 0.25, 0.5)
    sheet(lambda u, v: (-14 + 48 * u, -0.27, 14 - 10.1 * v), 40, 12, cobbles)
    box((48, 0.16, 0.24), (10, -0.24, 3.86), gloss("#8b8a88", 0.2, 0.3), 0.03)
    begin("shell")
    # Letterbox
    rod((21.3, -0.2, 1.9), (21.3, 0.85, 1.9), 0.035, wood("#8a5430", "#4c2a15", "y"))
    prism([(-0.13, 0), (0.13, 0), (0.13, 0.16), (0.09, 0.25), (0, 0.29), (-0.09, 0.25), (-0.13, 0.16)], 0.42, (21.3, 0.85, 1.9), paint("#7e2a20", 0.4, 0.3), 0.01, (0, 0.5, 0))


# --- Leaf by leaf and tile by tile (see vista.py) ---------------------------

EYE = (10, 4.2, 19.5)


def _gold(k=1.0, cool=1.0):
    import vista
    vista.sun((-1.0, -0.34, -0.3), 13.0 * k, "#ffb866", 0.03)
    vista.sun((0.3, -0.6, -1.0), 2.4 * cool, "#9ab0ee", 0.7)


def _tiles():
    return printed("cottage_tiles", tile_roof(), (2.4, 2.4), 0.6, 0.3, 0.6)


def _cottage(x, z, w, wall, r, high=4.6):
    """A neighbour's house: rendered walls, steep roof, somebody at home."""
    import vista
    trim, skin, deep = paint("#e8dcc4", 0.6, 0.2), paint(wall, 0.8, 0.3), 5.0
    box((w, high, deep), (x, high / 2 - 0.4, z - deep / 2), skin, 0)
    y, top = high - 0.4, 2.7
    prism([(-deep / 2, 0), (deep / 2, 0), (0, top)], w - 0.1, (x, y, z - deep / 2), skin, 0, (0, math.pi / 2, 0))
    a, ln = math.atan2(top, deep / 2), math.hypot(top, deep / 2) + 0.35
    n = 13
    for i in range(n):
        t = (i + 0.5) / n
        box((w + 0.6, 0.07, ln / n + 0.09), (x, y - 0.12 + (top + 0.2) * t + 0.03, z + 0.25 - (deep / 2 + 0.25) * t), _tiles(), 0.01, (a + 0.1, 0, 0))
    box((w + 0.66, 0.16, 0.16), (x, y + top + 0.08, z - deep / 2), paint("#8a4a34"), 0.05)
    for s in (-1, 1):
        q = x + s * w * 0.36
        box((0.62, 1.7, 0.62), (q, y + top + 0.2, z - deep / 2 - 0.2), printed("brick", brick_image(), (0.9, 0.9), 0.85, 0.3, 0.5), 0)
        for dx in (-0.14, 0.14):
            lathe([(0.1, 0), (0.08, 0.34)], (q + dx, y + top + 1.05, z - deep / 2 - 0.2), paint("#b0603c"), 12)
    for yy, hh in ((0.95, 1.15), (3.05, 1.05)):
        k = max(2, int(w / 1.9))
        for i in range(k):
            q = x + (i - (k - 1) / 2) * (w / k)
            if yy < 2 and i == k // 2:  # the door, with a little roof
                box((0.95, 2.0, 0.08), (q, 0.6, z + 0.02), paint(r.choice(["#2f6a68", "#8e3a2c", "#c08a34"]), 0.4), 0.01)
                box((1.4, 0.1, 0.7), (q, 1.85, z + 0.3), _tiles(), 0.01, (0.35, 0, 0))
                continue
            on = r.random() < 0.6
            box((0.95, hh + 0.16, 0.08), (q, yy + 0.1, z + 0.02), trim, 0.01)
            box((0.8, hh, 0.09), (q, yy + 0.1, z + 0.025), glow(r.choice(["#ffc069", "#ffb050", "#ffd08c"]), 1.5) if on else gloss("#7a8ab4", 0.05, 0.02), 0)
            box((0.05, hh, 0.11), (q, yy + 0.1, z + 0.03), trim, 0)
            box((0.8, 0.05, 0.11), (q, yy + 0.25, z + 0.03), trim, 0)
            box((1.1, 0.08, 0.2), (q, yy + 0.02 - hh / 2, z + 0.1), trim, 0.01)


def _broadleaf(x, z, h, w, seed, colors, y=-0.3):
    import vista
    r = random.Random(seed)
    tips = vista.limb([(x, y, z), (x + 0.1, y + h * 0.22, z), (x - 0.05, y + h * 0.45, z), (x + 0.1, y + h * 0.75, z)], [0.055 * h * k for k in (0.55, 0.42, 0.32, 0.12)], seed, 4, 2)
    blobs = [(a, b, c, w * 0.17, w * 0.12, w * 0.16) for a, b, c in tips]
    for _ in range(95):
        a, k = r.uniform(0, math.tau), r.random() ** 0.5
        q = w * r.uniform(0.1, 0.22)
        yy = math.sin(a) * k
        blobs.append((x + math.cos(a) * k * w * 0.46 * (1.1 - 0.3 * max(0, yy)), y + h * 0.66 + yy * h * 0.33, z + r.uniform(-0.8, 0.8), q * 1.15, q * 0.78, q))
    vista.place(vista.leaves("tree%d" % seed, blobs, 1900, 0.075, colors, seed))


def _hedge(x0, x1, z, h, seed, colors, y=-0.3):
    import vista
    r = random.Random(seed)
    blobs = []
    for i in range(int((x1 - x0) * 5)):
        q = r.uniform(0.28, 0.5) * h ** 0.5
        blobs.append((r.uniform(x0, x1), y + r.uniform(0.2, 1.0) * h, z + r.uniform(-0.2, 0.2), q * 1.2, q * 0.85, q))
    vista.place(vista.leaves("hedge%d" % seed, blobs, 2600, 0.05, colors, seed))


GREEN = ("#5f8a3c", "#86a848", "#4a7034", "#a3a84e")
RUST = ("#a8783a", "#c2903e", "#7f8a3e", "#b8603a")


def _side(x0, x1, houses, trees, hedges, scale, samples):
    import vista
    r = random.Random(int(x0) + 40)
    for one in houses:
        _cottage(*one[:4], r, *one[4:])
    for i, (x, z, h, w, colors) in enumerate(trees):
        _broadleaf(x, z, h, w, 60 + i + int(abs(x)), colors)
    for i, (a, b, z, h, colors) in enumerate(hedges):
        _hedge(a, b, z, h, 80 + i + int(abs(a)), colors)
    _gold()
    a = vista.shoot(x0, x1, -0.6, 9.4, 84 * scale, samples, ("#8a96cc", 1.1), (EYE[0], EYE[1], EYE[2] + 3.4), -3.4)
    return vista.haze(a, "#c8a08c", np.linspace(0.12, 0.02, len(a)))


def west(scale, samples):
    """Next door on the left: a cottage, a birch, the hedge between."""
    return _side(-16.0, 0.6, [(-12.6, -9, 7.4, "#cfa98a"), (-26, -11, 8, "#b8c0a4", 5.2)],
                 [(-3.6, -4.6, 6.6, 4.4, GREEN), (-8.2, -5.4, 4.2, 3.2, RUST), (-15.0, -5, 7.6, 5.0, GREEN)],
                 [(-16, 0.4, -3.3, 1.35, GREEN), (-6.0, -1.0, -2.7, 0.8, ("#6f9a44", "#d98aa0", "#8aa84c"))], scale, samples)


def east(scale, samples):
    """And on the right, where the light comes from."""
    return _side(19.6, 36.2, [(32.6, -9, 7.8, "#d8c49a"), (46, -11, 8, "#c09a86", 5.0)],
                 [(23.6, -4.8, 5.4, 3.8, RUST), (28.4, -5.2, 4.4, 3.2, GREEN), (35.4, -5, 7.4, 5.0, GREEN)],
                 [(20.2, 36, -3.3, 1.3, GREEN), (21.6, 26.0, -2.7, 0.85, ("#6f9a44", "#f0d890", "#8aa84c"))], scale, samples)


def border(scale, samples):
    """Lavender, roses and long wet grass along the front of the house."""
    import vista
    r = random.Random(5)
    vista.blades([(r.uniform(-13, 33), -0.3, r.uniform(-0.2, 0.2), 60, 0.13, r.uniform(0.6, 1.25)) for _ in range(420)], 4, ("#5f8a3c", "#86a848", "#4a7034", "#b0a850"), (0.12, 0.34), 0.0065)
    heads, spikes = [], []
    for i in range(44):
        x, kind = -12.5 + i * 1.04 + r.uniform(-0.3, 0.3), r.random()
        if kind < 0.4:
            spikes += [(x + r.gauss(0, 0.22), r.uniform(-0.12, 0.12)) for _ in range(24)]
        elif kind < 0.8:
            heads += [(x + r.gauss(0, 0.2), r.uniform(-0.15, 0.1), 0.25) for _ in range(9)]
    vista.flowers(heads, 3, ("#f0c8c8", "#e0604a", "#f6ead0", "#f0c050"), 0.05)
    vista.flowers([(x + r.gauss(0, 0.008), y + k * 0.022, 0.28) for x, y in spikes for k in range(5)], 9, ("#8a78c8", "#a890d8", "#7060b0"), 0.017)
    _gold(1.0, 1.4)
    return vista.shoot(-13, 33, -0.35, 0.35, 88 * scale, samples, ("#8a96cc", 1.2))


def ivy(scale, samples):
    """What climbs up the corner of the house."""
    import vista
    r = random.Random(3)
    blobs = []
    for i in range(120):
        t = r.random() ** 1.25
        q = r.uniform(0.08, 0.17) * (1.2 - 0.6 * t)
        blobs.append((-0.12 * (1 - t) + r.gauss(0, 0.13) * (1.15 - t) + 0.1 * math.sin(t * 9), -0.2 + t * 5.6, r.uniform(-0.05, 0.1), q * 1.1, q * 1.3, q * 0.6))
    vista.place(vista.leaves("ivy", blobs, 5200, 0.043, ("#4f7a36", "#6f9440", "#3f6030", "#a86a3c"), 2, 0.75))
    _gold(1.0, 1.3)
    return vista.shoot(-0.75, 0.65, -0.3, 5.9, 110 * scale, samples, ("#8a96cc", 1.3))


VISTAS = {"west": west, "east": east, "border": border, "ivy": ivy}


def backdrop(path):
    """The storm breaks: slate cloud above, gold pouring in underneath, and a
    rainbow over the hills on the other side."""
    import skies as S
    at = (2880, 838)
    X, Y = S.grid()
    g = np.random.default_rng(21)
    img = S.blend([(0, (66, 80, 120)), (420, (110, 122, 156)), (700, (196, 168, 160)), (860, (255, 206, 138)), (1000, (255, 224, 160)), (1536, (240, 200, 150))])
    img = S.mix(img, (92, 112, 158), np.clip((1500 - X) / 1900, 0, 0.72))
    img = S.orb(img, at, 0, (255, 255, 255), (255, 226, 158), 480, 0.85)
    # High broken cloud, then the heavy shelf of the storm
    img, _ = S.clouds(img, g, at, (255, 222, 168), (150, 146, 170), -0.35, (420, 990), 3, 18, 0.8, 9, 40, 6)
    img = S.shelf(img, g, at, 600, ((42, 50, 82), (66, 76, 112), (104, 106, 138), (170, 140, 146), (238, 172, 122), (255, 214, 148)), 130, -0.17)
    # Curtains of rain on the left, with the bow standing in them
    veil = np.clip(S.noise(g, 70, 2, 3) * 0.12 + 0.2, 0, 0.5) * np.clip((2300 - X) / 1500, 0, 1) * np.clip((Y - 380) / 300, 0, 1)
    img = S.mix(img, (70, 84, 128), np.clip(veil * 1.25, 0, 0.7))
    d = np.hypot(X - 1010, Y - 1230)
    for i, c in enumerate(((238, 104, 92), (250, 160, 90), (250, 226, 120), (140, 214, 140), (110, 170, 232), (150, 124, 210))):
        for r_, k in ((540 - i * 8, 0.42), (690 + i * 9, 0.13)):
            img = S.mix(img, c, np.exp(-((d - r_) / 6.2) ** 2) * k * np.clip((Y - 500) / 300, 0.4, 1))
    img = S.orb(img, at, 56, (255, 250, 224), (255, 232, 172), 230, 0.75)
    img = S.rays(img, (at[0], at[1] - 40), (255, 226, 164), 6, 0.24, 1900, (0.1, 3.05))
    # Peach rather than yellow away from the sun: darkened yellow looks muddy
    warm = np.clip((img[..., 0] - img[..., 2]) / 90, 0, 1) * np.clip(np.hypot(X - at[0], Y - at[1]) / 700, 0.35, 1)
    img = img - np.stack([warm * 0, warm * 30, warm * -6], -1)
    # Hills with fields, woods and the lights of the town
    for seed, base, high, sun_, shade, air, k in ((3, 1100, 170, (196, 170, 128), (104, 116, 134), (236, 194, 150), 0.6), (8, 1180, 150, (168, 158, 84), (70, 88, 78), (214, 176, 130), 0.34), (14, 1290, 150, (124, 134, 62), (44, 66, 50), (150, 140, 96), 0.2)):
        q = np.random.default_rng(seed)
        xs = np.arange(S.W)
        line = base - high * (0.5 + 0.5 * sum(np.sin(xs * f + q.uniform(0, 6.3)) * a for f, a in ((0.0011, 0.55), (0.0027, 0.28), (0.0061, 0.12), (0.017, 0.03))))
        light = np.clip(0.5 - np.gradient(line) * 2.2, 0, 1)
        patch = S.noise(q, 26, 60, 3)
        field = 1.0 + 0.11 * np.tanh(patch * 2.2) + 0.03 * S.noise(q, 160, 200, 2)
        c = (np.asarray(shade, float) + (np.asarray(sun_, float) - shade) * light[None, :, None]) * field[..., None]
        near = np.exp(-np.abs(X - at[0]) / 900)[..., None]
        air_ = np.asarray(air, float) * (1 - near) + np.array((255, 208, 156)) * near
        kk = np.clip(k * (1.25 - (Y - line[None]) / 260), 0.05, 0.9)[..., None] + near * 0.12
        c = c * (1 - kk) + air_ * kk
        cover = np.clip(Y - line[None], 0, 1)[..., None]
        img = img * (1 - cover) + c * cover
        # Hedgerow trees along the crest and across the slope
        im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
        dr, r = ImageDraw.Draw(im), random.Random(seed)
        size = 7 + (base - 1100) * 0.09
        for _ in range(420 if seed < 14 else 0):
            x = r.randrange(S.W)
            row = r.choice((0, 0, 28, 62, 96))
            yy = line[x] + row * (1 + size / 14) + 5 * math.sin(x * 0.02 + row)
            if math.sin(x * 0.011 + row * 3 + seed) < -0.1:
                continue
            for _ in range(5):
                s, ox, oy = size * r.uniform(0.35, 0.75), r.gauss(0, size * 0.45), r.gauss(0, size * 0.3)
                t = min(1, max(0, 0.5 + ox / size * 0.6 - oy / size * 0.5))
                base_c = [a + (b - a) * t for a, b in zip([v * 0.62 for v in shade], [v * 0.86 for v in sun_])]
                a_ = k * 0.55
                dr.ellipse((x + ox - s, yy - s * 1.2 + oy, x + ox + s, yy + s * 0.5 + oy), fill=tuple(int(v * (1 - a_) + w * a_) for v, w in zip(base_c, air)))
        img = np.asarray(im.filter(ImageFilter.GaussianBlur(1.0)), float)
    S.save(img, path)
