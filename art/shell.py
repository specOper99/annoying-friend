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


def bush(x, z, s, r):
    m = leaf("#5d7a3c", "#2c4424")
    for i in range(7):
        a = i * 2.4
        k = s * r.uniform(0.6, 1.0)
        pillow((k, k * 0.9, k), (x + math.cos(a) * s * 0.35, 0.35 * s + r.uniform(0, 0.35) * s - 0.2, z + math.sin(a) * s * 0.25), m, square=0.95, n=14, lump=0.35)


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
        dm = kit._mats[dado] if dado else wood("#7a4526", "#45260f", "y")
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
    n = Nodes("grass")
    fine = n.noise(40, 4, shift=False)
    c = n.mix(n.ramp(n.noise(0.9, 4, shift=False), [(0.3, lin("#4c6331")), (0.7, lin("#6f8240"))]), n.ramp(fine, [(0.3, (0.5, 0.5, 0.45, 1)), (0.7, (1, 1, 1, 1))]), 1.0, "MULTIPLY")
    n.bump(fine, 0.6, 0.02)
    grass = n.done(c, 0.95)
    sheet(lambda u, v: (-14 + 48 * u, -0.24 + 0.05 * math.sin(u * 60) * math.sin(v * 17), 13 - 23 * v), 60, 30, grass)
    slab = paint("#a8997f", 0.9, 0.4)
    r = random.Random(8)
    for i in range(17):
        box((1.55 + r.uniform(-0.1, 0.1), 0.08, 1.0), (-6.4 + i * 1.95, -0.2, 2.9 + r.uniform(-0.05, 0.05)), slab, 0.03, (0, r.uniform(-0.03, 0.03), 0))
    fence = paint("#c9bc9c", 0.7, 0.45)
    for start, count in ((-13, 60), (20.7, 60)):
        for i in range(count):
            h = 0.95 + r.uniform(-0.03, 0.03)
            x = start + i * 0.21
            prism([(-0.07, 0), (0.07, 0), (0.07, h), (0, h + 0.09), (-0.07, h)], 0.025, (x, -0.2, -2.0), fence, 0, (0, 0, r.uniform(-0.02, 0.02)))
        for y in (0.15, 0.6):
            box((count * 0.21, 0.08, 0.03), (start + count * 0.105, y, -2.03), fence, 0)
    for x, z, s in ((-1.1, -0.7, 1.1), (-2.6, -1.3, 1.3), (-4.4, -1.1, 1.0), (21.2, -0.8, 1.2), (22.8, -1.3, 1.4), (24.8, -1.1, 1.1)):
        bush(x, z, s, r)
    # Letterbox
    rod((21.3, -0.2, 1.9), (21.3, 0.85, 1.9), 0.035, wood("#8a5430", "#4c2a15", "y"))
    prism([(-0.13, 0), (0.13, 0), (0.13, 0.16), (0.09, 0.25), (0, 0.29), (-0.09, 0.25), (-0.13, 0.16)], 0.42, (21.3, 0.85, 1.9), paint("#7e2a20", 0.4, 0.3), 0.01, (0, 0.5, 0))


def backdrop(path):
    """Dusk sky with the neighbouring street, painted straight to a file."""
    w, h = 4096, 1536
    img = np.zeros((h, w, 3))
    stops = [(0, (58, 80, 122)), (0.35, (112, 124, 152)), (0.6, (222, 164, 128)), (0.75, (246, 200, 142)), (1, (246, 208, 150))]
    ys = np.linspace(0, 1, h)
    for c in range(3):
        img[..., c] = np.interp(ys, [s[0] for s in stops], [s[1][c] for s in stops])[:, None]
    from scipy.ndimage import gaussian_filter, zoom
    g = np.random.default_rng(4)
    cloud = sum(zoom(g.normal(size=(6 * 2 ** k, 8 * 2 ** k)), (h / (6 * 2 ** k), w / (8 * 2 ** k)), order=3) / 1.7 ** k for k in range(5))
    a = np.clip((gaussian_filter(cloud, 5) - 0.35) * 0.55, 0, 0.55)[..., None] * np.clip(1.3 - ys * 1.5, 0, 1)[:, None, None]
    img = img * (1 - a) + np.array((250, 206, 170)) * a
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    r = random.Random(6)
    for depth, col, base, size in ((0, "#8a8794", 1120, 1.0), (1, "#5f6671", 1220, 1.35)):
        x = -40
        while x < w:
            ww, hh = int(r.uniform(90, 150) * size), int(r.uniform(70, 110) * size)
            d.rectangle((x, base - hh, x + ww, h), fill=col)
            d.polygon([(x - 10, base - hh), (x + ww / 2, base - hh - 50 * size), (x + ww + 10, base - hh)], fill=col)
            for k in range(3):
                if r.random() < 0.55:
                    wx, wy = x + 14 + k * ww / 3.4, base - hh + 18 + 30 * r.randint(0, 1)
                    d.rectangle((wx, wy, wx + 12 * size, wy + 16 * size), fill="#ffd58c")
            x += ww + int(r.uniform(20, 130))
        for _ in range(26):
            tx, tr = r.uniform(0, w), r.uniform(34, 62) * size
            for _ in range(9):
                ox, oy, q = r.gauss(0, tr * 0.5), r.gauss(0, tr * 0.4), tr * r.uniform(0.4, 0.7)
                d.ellipse((tx + ox - q, base - tr * 0.6 + oy - q, tx + ox + q, base - tr * 0.6 + oy + q), fill="#6b7672" if depth == 0 else "#435246")
        im = im.filter(ImageFilter.GaussianBlur(1.6 - depth))
        d = ImageDraw.Draw(im)
    d.rectangle((0, 1290, w, h), fill="#4d6136")
    im.save(path, quality=90)
