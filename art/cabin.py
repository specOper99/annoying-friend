"""The inside of the seaside cabin: galley and den below, washroom and bunk
room above. x 0 to 13; the open decks are in seaside.py."""
import math
from kit import *
import common as C

W = ("#b98a58", "#7b5530")
STAIRS = (12.2, 9.0)  # foot and top; they climb to the left


def planks(base, vary=9, n=8, seed=1):
    """Painted upright boards."""
    im, d = canvas(512, 256, base)
    r = random.Random(seed)
    c = [int(base[i:i + 2], 16) for i in (1, 3, 5)]
    w = 512 // n
    for i in range(n):
        k = r.randint(-vary, vary)
        d.rectangle((i * w, 0, i * w + w - 1, 256), fill=tuple(q + k for q in c))
        for _ in range(9):
            x = i * w + r.randint(6, w - 6)
            d.line((x, 0, x, 256), fill=tuple(q + k - 6 for q in c), width=1)
        d.line((i * w, 0, i * w, 256), fill=tuple(int(q * 0.55) for q in c), width=5)
        d.line((i * w + 5, 0, i * w + 5, 256), fill=tuple(min(255, int(q * 1.08)) for q in c), width=2)
    return im


def boards(name, base, seed=1):
    return printed("boards_" + name, planks(base, seed=seed), (1.2, 0.6), 0.6, 0.22)


def room(name, x0, x1, level, wall, low, light_x=None):
    C.shell(name, x0, x1, level, wallpaper=boards(name, wall), dado=boards(name + "_low", low, 4), dado_print=boards(name + "_low", low, 4),
            floor_mat=("#b88a5c", "#7c5733"), dado_h=1.0, light_x=light_x)


def bunting(x0, x1, y, z, seed=0):
    colors = ["#d9a637", "#3f7a84", "#e8dcc0", "#c8553a", "#6f9a8c"]
    n = max(4, round((x1 - x0) / 0.3))
    at = lambda t: (x0 + (x1 - x0) * t, y - 0.16 * math.sin(math.pi * t), z)
    pipe([at(i / 24) for i in range(25)], 0.006, paint("#d8ccb0"), 6)
    for i in range(n):
        x, yy, _ = at((i + 0.5) / n)
        prism([(x - 0.08, yy), (x, yy - 0.17), (x + 0.08, yy)], 0.006, (0, 0, z), paint(colors[(i + seed) % 5]), 0)


def life_ring(x, y, z, r=0.27):
    for i in range(8):
        a, b = i * math.tau / 8, (i + 1) * math.tau / 8
        pts = [(x + math.cos(a + (b - a) * k / 5) * r, y + math.sin(a + (b - a) * k / 5) * r, z) for k in range(6)]
        pipe(pts, 0.062, gloss("#c8452f" if i % 2 else "#ece2cb", 0.35, 0.2), 12)


def galley():
    room("galley", 0, 6.5, 0, "#e3d3a8", "#5f9490")
    begin("galley", at=(3.3, 0, C.BACK))
    C.window(0, 1.95, 1.15, 0.85, True)
    begin("galley")
    brass, steel = metal("#c0923f"), metal("#b9bab4", 0.35)
    top, cream = wood("#b57f48", "#7a4f28"), paint("#ded0a9", 0.45, 0.25)
    # Worktop units
    box((2.3, 0.86, 0.6), (3.15, 0.43, -2.17), paint("#467a7c", 0.5, 0.3), 0.012)
    box((2.4, 0.05, 0.68), (3.15, 0.885, -2.15), top, 0.015)
    for i in range(4):
        x = 2.28 + i * 0.58
        box((0.52, 0.68, 0.025), (x, 0.46, -1.86), paint("#528a8b", 0.5, 0.3), 0.012)
        pillow((0.045,) * 3, (x + (0.19 if i % 2 == 0 else -0.19), 0.68, -1.835), brass, square=1, n=8)
    # Shelf with mugs and jars either side of the window
    for x, n in ((2.05, 5), (4.75, 6)):
        box((0.16 * n + 0.1, 0.035, 0.22), (x, 1.75, C.BACK + 0.13), top, 0.008)
        for i in range(n):
            c = ["#c8553a", "#e8dcc0", "#3f7a84", "#d9a637", "#6f9a8c", "#8d5a72"][i % 6]
            h = 0.1 if i % 2 else 0.19
            lathe([(0.045, 0), (0.052, 0.02), (0.05, h), (0.044, h)], (x - 0.08 * (n - 1) + 0.16 * i, 1.768, C.BACK + 0.13), gloss(c, 0.25), 16)
    life_ring(5.1, 2.35, C.BACK + 0.08, 0.2)
    im, d = canvas(230, 280, "#e6d9b6")
    d.rectangle((10, 10, 219, 269), outline="#2f6470", width=6)
    d.text((115, 60), "HOLIDAY", fill="#2f6470", font_size=40, anchor="mm")
    for i, t in enumerate(("1. sun", "2. sea", "3. NO BAZ")):
        d.text((32, 100 + i * 46), t, fill="#b23f2a" if i == 2 else "#4a3a28", font_size=32)
    panel(0.42, 0.52, (1.35, 2.0, C.BACK + 0.012), flat("holiday_list", im, 0.8), (0, 0, 0.04))
    # Laundry chute coming down into a canvas bin
    tin = metal("#9aa09a", 0.4)
    pipe([(0.8, C.H - 0.2, -2.05), (0.8, 1.55, -2.05), (0.8, 1.3, -1.95), (0.8, 1.12, -1.75)], 0.33, tin, 26)
    for y in (2.85, 2.2, 1.6):
        lathe([(0.35, 0), (0.35, 0.05)], (0.8, y, -2.05), brass, 26)
    lathe([(0.36, 0), (0.42, 0.02), (0.44, 0.62), (0.46, 0.65), (0.42, 0.65)], (0.8, 0, -1.6), cloth("#cdbb91", "#ab9668", 60), 28)
    for dx, dz, c in ((-0.15, 0.1, "#c8553a"), (0.16, 0.05, "#e8dcc0"), (0, -0.12, "#4f7f92")):
        pillow((0.42, 0.24, 0.38), (0.8 + dx, 0.64, -1.6 + dz), cloth(c), (0, dx * 8, 0), 0.7, 16, 0.4)
    # Striped mat
    m, d = canvas(400, 150, "#e2d4ae")
    for i in range(0, 400, 50):
        d.rectangle((i, 0, i + 24, 150), fill="#3f7a84")
    panel(2.0, 0.75, (3.2, 0.012, -0.05), flat("galley_mat", m, 0.95), (-math.pi / 2, 0, 0))
    C.shoe((6.05, 0, -2.05), gloss("#d9a637", 0.3), 0.3, 1.1)
    C.shoe((6.25, 0, -2.0), gloss("#d9a637", 0.3), -0.1, 1.1)

    begin("galley", "kettle", (1.62, 0, -2.12))
    box((0.62, 0.84, 0.6), (0, 0.44, 0), cream, 0.03)
    box((0.66, 0.05, 0.64), (0, 0.885, 0), steel, 0.012)
    box((0.46, 0.4, 0.03), (0, 0.42, 0.305), paint("#40332a", 0.3), 0.015)
    rod((-0.2, 0.68, 0.345), (0.2, 0.68, 0.345), 0.014, steel)
    for i in range(3):
        rod((-0.18 + i * 0.18, 0.78, 0.3), (-0.18 + i * 0.18, 0.78, 0.335), 0.028, paint("#3a2f27"), 14)
    red = gloss("#b8402c", 0.12, 0.1)
    lathe([(0.12, 0), (0.15, 0.03), (0.15, 0.1), (0.1, 0.19), (0.04, 0.215), (0.025, 0.24), (0.0, 0.25)], (0.02, 0.92, 0), red, 28)
    pipe([(0.13, 1.0, 0), (0.22, 1.07, 0), (0.25, 1.13, 0)], [0.035, 0.026, 0.02], red, 12)
    pipe([(0.02 + 0.13 * math.cos(a), 1.09 + 0.17 * math.sin(a), 0) for a in [math.pi * i / 10 for i in range(11)]], 0.013, paint("#33271f"), 10)

    begin("galley", "cupboard", (2.75, 0, -2.0))
    for x, c, h in ((-0.2, "#b8402c", 0.17), (-0.06, "#5a2f1c", 0.21), (0.09, "#d9a637", 0.15)):
        lathe([(0.052, 0), (0.056, h * 0.75), (0.035, h * 0.88), (0.035, h)], (x, 0.91, 0), gloss(c, 0.15), 16)
        lathe([(0.038, h), (0.038, h + 0.03)], (x, 0.91, 0), brass, 16)
    begin("galley", "tin", (3.7, 0, -2.0))
    tin2 = gloss("#2f6f7c", 0.25, 0.35)
    lathe([(0.17, 0), (0.175, 0.01), (0.175, 0.17), (0.18, 0.175), (0.18, 0.2), (0.16, 0.215), (0, 0.22)], (0, 0.91, 0), tin2, 30)
    for i in range(8):
        a = i * math.tau / 8
        pillow((0.07, 0.07, 0.02), (0.176 * math.sin(a), 1.0, 0.176 * math.cos(a)), paint("#e6cf9a"), (0, a, 0), 1, 8)
    for i in range(3):
        lathe([(0.05, 0), (0.052, 0.012), (0.045, 0.02)], (0.27 + 0.03 * i, 0.91 + 0.014 * i, 0.12), paint("#b97f3e", 0.9), 16)

    begin("galley", "freezer", (4.78, 0, -2.08))
    white = gloss("#e4dfcf", 0.25, 0.25)
    box((0.78, 0.76, 0.66), (0, 0.42, 0), white, 0.05)
    box((0.82, 0.12, 0.7), (0, 0.86, 0), white, 0.045)
    box((0.24, 0.035, 0.05), (0, 0.8, 0.355), steel, 0.012)
    panel(0.3, 0.13, (-0.1, 0.58, 0.333), flat("ice", _word("BRRR", "#3f7a84", "#e4dfcf"), 0.4))
    begin("galley", "closet", (5.72, 0, -2.12))
    pine = wood("#a8733f", "#6c4522", "y")
    box((0.86, 2.12, 0.62), (0, 1.08, 0), pine, 0.012)
    box((0.94, 0.08, 0.7), (0, 2.16, 0), pine, 0.02)
    for s in (-1, 1):
        C.door(0.4, 1.9, (s * 0.207, 0.1, 0.315), pine, brass, -s, 3)


def _word(text, ink, base, size=(230, 100), px=64):
    im, d = canvas(*size, base)
    d.text((size[0] / 2, size[1] / 2), text, fill=ink, font_size=px, anchor="mm")
    return im


def _chart():
    im, d = canvas(460, 320, "#d8c794")
    d.rectangle((12, 12, 447, 307), outline="#6b4a2a", width=5)
    d.rectangle((22, 22, 437, 297), fill="#7fa8a6")
    d.polygon([(22, 180), (90, 150), (150, 170), (210, 120), (260, 160), (230, 230), (150, 260), (22, 297)], fill="#d9c48a")
    d.ellipse((310, 70, 400, 130), fill="#d9c48a")
    for i in range(9):
        t = i / 9
        x, y = 200 + 140 * t, 180 - 80 * t + 24 * math.sin(t * 6)
        d.ellipse((x - 4, y - 4, x + 4, y + 4), fill="#a5341f")
    d.line((342, 88, 366, 112), fill="#a5341f", width=6)
    d.line((366, 88, 342, 112), fill="#a5341f", width=6)
    d.text((300, 240), "far away\nfrom Baz", fill="#4a3a28", font_size=26)
    return im


def den():
    room("den", 6.5, 13, 0, "#c9785a", "#7a4a30", 7.9)
    begin("den", at=(7.55, 0, C.BACK))
    C.window(0, 1.95, 0.9, 0.95, True)
    begin("den")
    brass = metal("#c0923f")
    C.picture((8.75, 2.35, 0), 0.62, 0.46, 81, image=_chart())
    # Ship's wheel over the armchair side
    wheel = wood("#8a5430", "#4c2a15")
    for r in (0.24, 0.07):
        pipe([(12.45 + r * math.cos(a), 1.95 + r * math.sin(a), C.BACK + 0.09) for a in [math.tau * i / 28 for i in range(29)]], 0.026 if r > 0.1 else 0.035, wheel, 10)
    for i in range(8):
        a = i * math.tau / 8
        rod((12.45, 1.95, C.BACK + 0.09), (12.45 + 0.36 * math.cos(a), 1.95 + 0.36 * math.sin(a), C.BACK + 0.09), 0.016, wheel, 8)
    # Floor lamp made from an oar
    rod((8.85, 0.03, -2.2), (8.85, 1.5, -2.2), 0.022, wood(*W, "y"))
    lathe([(0.15, 0), (0.15, 0.03), (0.03, 0.05)], (8.85, 0, -2.2), brass, 22)
    lathe([(0.2, 1.38), (0.11, 1.64)], (8.85, 0, -2.2), glow("#ffcf8d", 1.8), 26)
    lamp((8.85, 1.25, -2.0), 16, "#ffb870", 0.08)
    lamp((8.85, 1.8, -2.1), 9, "#ffb870", 0.08)
    rug = flat("den_rug", rug_image(700, 230, "#355c6b", "#8a3a26", "#d2a04a", "#e6d6b0"), 0.95)
    panel(3.3, 1.05, (9.2, 0.01, 0.1), rug, (-math.pi / 2, 0, 0))
    # Model yacht on the sill
    prism([(-0.16, 0.05), (-0.12, 0), (0.1, 0), (0.17, 0.05)], 0.07, (7.5, 1.49, C.BACK + 0.12), gloss("#b8402c", 0.3), 0.01)
    prism([(-0.01, 0.06), (0.12, 0.08), (0.0, 0.34)], 0.006, (7.5, 1.49, C.BACK + 0.12), cloth("#ece2cb"), 0)
    prism([(-0.11, 0.08), (-0.02, 0.08), (-0.02, 0.27)], 0.006, (7.5, 1.49, C.BACK + 0.12), cloth("#ece2cb"), 0)

    begin("den", "tackle", (7.0, 0, -2.05))
    C.drawers(0.72, 0.5, 0.42, (0, 0, 0), wood("#8a5430", "#4c2a15"), 1, brass, 2, 0.08)
    green = gloss("#4d6b4a", 0.35, 0.4)
    box((0.44, 0.17, 0.24), (-0.05, 0.59, 0), green, 0.02)
    box((0.46, 0.05, 0.26), (-0.05, 0.69, 0), green, 0.018)
    pipe([(-0.17, 0.72, 0), (-0.15, 0.78, 0), (0.05, 0.78, 0), (0.07, 0.72, 0)], 0.012, brass, 8)
    box((0.06, 0.06, 0.02), (-0.05, 0.66, 0.13), brass, 0.005)
    pipe([(0.24, 0.52 + 0.004 * i, 0.02) if i < 1 else (0.25 + 0.075 * math.cos(i * 0.7), 0.52 + 0.0022 * i, 0.05 + 0.075 * math.sin(i * 0.7)) for i in range(40)], 0.013, gloss("#d9842f", 0.5), 7)

    begin("den", "armchair", (8.05, 0, -1.62))
    velvet, dark = cloth("#3f7078", "#2c545c", 90), wood("#6b4022", "#3a2010", "y")
    pillow((0.98, 0.34, 0.86), (0, 0.3, 0), velvet, square=0.18, n=20)
    pillow((0.94, 0.95, 0.3), (0, 0.72, -0.36), velvet, (-0.14, 0, 0), 0.32, 22, 0.03)
    pillow((0.62, 0.2, 0.66), (0, 0.5, 0.08), velvet, square=0.35, n=20, lump=0.05)
    for s in (-1, 1):
        pillow((0.24, 0.42, 0.86), (s * 0.44, 0.44, 0), velvet, square=0.28, n=16)
        pillow((0.29, 0.22, 0.9), (s * 0.45, 0.66, 0), velvet, square=0.6, n=16)
        for z in (-0.32, 0.34):
            lathe([(0.022, 0), (0.04, 0.05), (0.036, 0.13)], (s * 0.4, 0, z), dark, 12)
    pillow((0.36, 0.36, 0.14), (0.22, 0.76, -0.12), printed("anchor_cushion", plaid("#c8553a", "#8e3524", "#ead9b2"), (0.24, 0.24), 0.9), (-0.3, 0, 0.35), 0.55, 14, 0.08, 0.3)

    begin("den", "stairs")
    x0, x1 = STAIRS
    z0, z1, n = -1.8, -0.8, 14
    run, rise = (x1 - x0) / n, C.H / n
    tread, white = wood(*W, "z"), paint("#ded0b0", 0.45, 0.3)
    for i in range(n):
        x, y = x0 + run * i, rise * (i + 1)
        box((0.02, rise, z1 - z0), (x - 0.01, y - rise / 2, (z0 + z1) / 2), white, 0)
        box((-run + 0.045, 0.035, z1 - z0 + 0.04), (x + run / 2 + 0.02, y - 0.018, (z0 + z1) / 2 + 0.02), tread, 0.008)
    side = [(x1, C.H - 0.04), (x1, 0), (x0, 0)]
    for i in range(n):
        side += [(x0 + run * i, rise * (i + 1) - 0.04), (x0 + run * (i + 1), rise * (i + 1) - 0.04)]
    prism(side[:-1], 0.05, (0, 0, z1 - 0.03), boards("stair", "#a86a48", 6), 0)
    post = wood("#8a5430", "#4c2a15", "y")
    for i in range(0, n - 3):
        rod((x0 + run * (i + 0.5), rise * (i + 1), z1 - 0.04), (x0 + run * (i + 0.5), rise * (i + 1) + 0.78, z1 - 0.04), 0.016, white, 8)
    rope = cloth("#cbb27c", "#9c8450", 40)
    rod((x0 + run * 0.1, rise * 0.6 + 0.82, z1 - 0.04), (x0 + run * (n - 3.2), rise * (n - 2.7) + 0.82, z1 - 0.04), 0.036, rope, 12)
    lathe([(0.06, 0), (0.06, 1.1), (0.075, 1.12), (0.075, 1.17), (0, 1.22)], (x0 + 0.02, 0, z1 - 0.04), post, 16)
    begin("den", "understairs", (9.62, 0, -0.79))
    C.door(0.66, 1.72, (0, 0.02, 0.01), wood("#c08a55", "#83552c", "y"), brass, 1, 2)
    lathe([(0.12, 0), (0.12, 0.02), (0.1, 0.03)], (0, 1.3, 0.04), brass, 24, (math.pi / 2, 0, 0))
    lathe([(0.095, 0), (0.095, 0.035)], (0, 1.3, 0.04), gloss("#2f4f5a", 0.05), 24, (math.pi / 2, 0, 0))

    begin("den", "crate", (12.62, 0, -1.2))
    # A box of nets at the foot of the stairs
    pine = wood("#c49a66", "#8a6236")
    for i in range(3):
        for z in (-0.27, 0.27):
            box((0.72, 0.1, 0.022), (0, 0.07 + i * 0.125, z), pine, 0.004)
        for x in (-0.35, 0.35):
            box((0.022, 0.1, 0.54), (x, 0.07 + i * 0.125, 0), pine, 0.004)
    net = cloth("#4d8076", "#33594f", 50)
    pillow((0.68, 0.3, 0.5), (0, 0.32, 0), net, square=0.6, n=18, lump=0.3)
    for i in range(7):
        a = i * 0.9
        pipe([(0.3 * math.cos(a + k * 0.5), 0.4 + 0.05 * math.sin(k * 1.7 + i), 0.2 * math.sin(a + k * 0.5)) for k in range(7)], 0.012, net, 6)
    for x, z in ((-0.2, 0.1), (0.15, 0.15), (0.05, -0.1)):
        pillow((0.09,) * 3, (x, 0.48, z), gloss("#d9842f", 0.5), square=1, n=10)


def washroom():
    room("washroom", 0, 5.5, 1, "#d9e0d0", "#6fa39c")
    y0 = C.H
    begin("washroom", at=(3.55, y0, C.BACK))
    C.window(0, 2.15, 0.6, 0.62, True)
    begin("washroom", at=(0, y0, 0))
    brass, china = metal("#c0923f"), gloss("#ece6d6", 0.12, 0.12)
    # Chute hatch in the wall
    box((0.86, 0.86, 0.1), (0.8, 0.95, C.BACK + 0.06), wood("#8a5430", "#4c2a15"), 0.015)
    box((0.68, 0.68, 0.03), (0.8, 0.95, C.BACK + 0.115), paint("#231a14", 0.8), 0)
    box((0.7, 0.7, 0.04), (0.8, 1.5, C.BACK + 0.36), metal("#9aa09a", 0.4), 0.012, (1.0, 0, 0))
    panel(0.62, 0.17, (0.8, 1.78, C.BACK + 0.012), flat("laundry_sign", _word("LAUNDRY", "#f0e6cc", "#a83d2a", (300, 84), 58), 0.6))
    # Towels, duckboard, seashell shelf
    for x, c in ((4.13, "#c8553a"), (2.95, "#d9a637")):
        rod((x - 0.2, 1.45, C.BACK + 0.09), (x + 0.2, 1.45, C.BACK + 0.09), 0.012, brass)
        C.towel(x, 1.46, C.BACK + 0.11, 0.34, 0.62, cloth(c, None, 90))
    for i in range(7):
        box((0.1, 0.03, 0.6), (3.95 + i * 0.13, 0.03, -0.75), wood(*W, "z"), 0.006)
    life_ring(1.6, 2.3, C.BACK + 0.08, 0.17)
    lathe([(0.12, 0), (0.15, 0.34), (0.16, 0.36), (0.13, 0.36)], (1.45, 0, -2.15), metal("#8fa39c", 0.4), 20)

    begin("washroom", "suncream", (2.2, y0, -2.18))
    lathe([(0.1, 0), (0.07, 0.1), (0.06, 0.6), (0.1, 0.72)], (0, 0, 0), china, 22)
    lathe([(0.1, 0.7), (0.26, 0.78), (0.3, 0.88), (0.31, 0.9), (0.27, 0.9), (0.2, 0.82), (0.0, 0.8)], (0, 0, 0), china, 32, squash=0.8)
    pipe([(0, 0.88, -0.2), (0, 1.03, -0.2), (0, 1.05, -0.1), (0, 1.0, -0.06)], 0.018, brass, 10)
    for y in (1.62,):
        box((0.66, 0.86, 0.04), (0, y, -0.29), wood(*W), 0.02)
        box((0.54, 0.74, 0.05), (0, y, -0.285), gloss("#a9b8b2", 0.05), 0.01)
    # The fat bottle of sun cream
    lathe([(0.055, 0), (0.06, 0.02), (0.06, 0.15), (0.03, 0.19), (0.022, 0.2), (0.022, 0.23)], (0.19, 0.9, 0.04), gloss("#e8963a", 0.2), 18)
    lathe([(0.061, 0.05), (0.061, 0.12)], (0.19, 0.9, 0.04), paint("#f3e6c4"), 18)

    begin("washroom", "washshelf", (3.6, y0, -2.22))
    C.drawers(0.7, 0.8, 0.42, (0, 0, 0), paint("#e2d4ae", 0.5, 0.3), 3, brass, 1, 0.1)
    for x, c, h in ((-0.22, "#d98fa0", 0.2), (-0.08, "#6fa3b0", 0.15), (0.08, "#ece2cb", 0.12)):
        lathe([(0.045, 0), (0.05, h * 0.7), (0.02, h * 0.85), (0.025, h)], (x, 0.8, 0.02), gloss(c, 0.12), 16)
    pillow((0.14, 0.09, 0.11), (0.22, 0.85, 0.05), paint("#d9b45a", 0.95, 0.4), square=0.6, n=10, lump=0.2)

    begin("washroom", "showercurtain", (4.75, y0, -1.75))
    pipe([(-0.5, 2.15, -0.6), (-0.5, 2.15, 0.2), (-0.42, 2.15, 0.3), (0.42, 2.15, 0.3), (0.5, 2.15, 0.2), (0.5, 2.15, -0.6)], 0.016, brass, 10)
    stripe, d = canvas(256, 64, "#ece2cb")
    for i in range(4):
        d.rectangle((i * 64, 0, i * 64 + 30, 64), fill="#3f7a84")
    m = printed("curtain_stripe", stripe, (0.56, 0.14), 0.85)
    sheet(lambda u, v: ((u - 0.5) * 0.96, 0.12 + 2.0 * v, 0.3 + 0.045 * math.sin(u * math.tau * 6) * (1.15 - 0.4 * v)), 70, 12, m, thick=0.012)
    for i in range(9):
        lathe([(0.02, 0), (0.026, 0.01), (0.02, 0.02)], (-0.44 + i * 0.11, 2.14, 0.3), brass, 10, (0, 0, math.pi / 2))
    box((1.02, 0.12, 0.94), (0, 0.06, -0.12), china, 0.03)
    pipe([(0.2, 1.2, -0.7), (0.2, 2.3, -0.7), (0.2, 2.4, -0.55), (0.2, 2.34, -0.35)], 0.016, brass, 10)


def bunkroom():
    room("bunkroom", 5.5, 13, 1, "#d8c08a", "#4f7f92")
    # Close the gap behind the stairwell
    begin("bunkroom")
    box((3.24, 0.24, 0.08), (10.6, C.H - 0.1, C.BACK - 0.02), boards("den", "#c9785a"), 0)
    y0 = C.H
    begin("bunkroom", at=(10.6, y0, C.BACK))
    C.window(0, 1.95, 1.25, 0.95, True)
    begin("bunkroom", at=(0, y0, 0))
    brass = metal("#c0923f")
    life_ring(9.4, 2.05, C.BACK + 0.08)
    C.picture((11.62, 2.05, 0), 0.5, 0.4, 84)
    bunting(5.75, 8.9, 2.75, C.BACK + 0.1)
    # Low rail behind the stairwell
    white = paint("#ded0b0", 0.45, 0.3)
    for i in range(16):
        rod((9.1 + i * 0.205, 0, -2.36), (9.1 + i * 0.205, 0.72, -2.36), 0.014, white, 8)
    box((3.2, 0.05, 0.07), (10.62, 0.74, -2.36), wood(*W), 0.015)
    for i, c in enumerate(("#8e3f2e", "#d9c49a", "#3f7a84", "#d9c49a", "#8e3f2e")):
        lathe([(0.82 - i * 0.16, 0), (0.83 - i * 0.16, 0.014 + i * 0.001), (0.8 - i * 0.16, 0.016 + i * 0.001)], (7.4, 0.002, 0.05), cloth(c, None, 60), 44, squash=0.55)
    C.shoe((8.05, 0.0, -0.75), cloth("#d9842f"), 0.4)
    C.shoe((8.3, 0.0, -0.68), cloth("#d9842f"), 0.9)

    begin("bunkroom", "suitcase", (6.0, y0, -2.02))
    tan = paint("#a5713e", 0.5, 0.45)
    box((0.62, 0.42, 0.24), (0, 0.23, 0), tan, 0.035)
    for x in (-0.2, 0.2):
        box((0.05, 0.43, 0.25), (x, 0.23, 0), paint("#5a3520", 0.6, 0.3), 0.01)
    pipe([(-0.08, 0.44, 0), (-0.06, 0.5, 0), (0.06, 0.5, 0), (0.08, 0.44, 0)], 0.014, paint("#5a3520"), 8)
    panel(0.16, 0.12, (0.02, 0.26, 0.122), flat("baz_label", _word("BAZ", "#3a2418", "#ead9a8", (160, 120), 66), 0.7), (0, 0, 0.1))
    pillow((0.62, 0.22, 0.42), (0, 0.62, 0), cloth("#ece4d0", "#cfc3a4"), (0, 0.15, 0.05), 0.5, 18, 0.06, 0.25)
    for i in range(6):
        pillow((0.09, 0.012, 0.03), (-0.3 + i * 0.12, 0.02 + 0.7 * (i % 2 == 0) * 0, 0.24 + 0.04 * (i % 3)), cloth("#f4efe0"), (0, i * 1.3, 0.1), 1, 8)

    begin("bunkroom", "bunk", (7.65, y0, -1.68))
    pine, up = wood("#b98a58", "#7b5530"), wood("#b98a58", "#7b5530", "y")
    for x in (-1.12, 1.12):
        for z in (-0.55, 0.55):
            box((0.09, 2.2, 0.09), (x, 1.1, z), up, 0.015)
        for y in (0.5, 0.75, 1.55, 1.85, 2.1):
            box((0.04, 0.1, 1.1), (x, y, 0), wood("#b98a58", "#7b5530", "z"), 0.01)
    for y in (0.36, 1.42):
        for z in (-0.55, 0.55):
            box((2.24, 0.15, 0.05), (0, y, z), pine, 0.012)
        pillow((2.16, 0.24, 1.04), (0, y + 0.13, 0), cloth("#e4d8ba", "#cbbd98"), square=0.14, n=18)
        pillow((0.42, 0.18, 0.7), (-0.82, y + 0.3, 0), cloth("#ece4d0", "#cfc3a4"), (0, 0, 0.15), 0.5, 16, 0.06, 0.25)
    box((1.4, 0.1, 0.03), (0.2, 1.75, 0.55), pine, 0.012)
    for y0b, c in ((0.36, plaid("#3f7a84", "#2c5862", "#ead9b2")), (1.42, plaid("#c8553a", "#8e3524", "#ead9b2"))):
        def spread(u, v, b=y0b):
            t = (v - 0.5) * 1.7
            z = max(-0.54, min(0.54, -t))
            over = max(0.0, abs(t) - 0.54)
            return (-0.5 + 1.56 * u, b + 0.275 + 0.02 * math.sin(u * 11 + v * 9) - over * 0.95, z + math.copysign(0.05 + over * 0.05, -t) if over else z)
        sheet(spread, 26, 26, printed("bunk%.1f" % y0b, c, (0.42, 0.42), 0.95), thick=0.025)
    for x in (0.62, 0.92):
        box((0.05, 1.5, 0.04), (x, 0.78, 0.6), up, 0.01)
    for i in range(4):
        rod((0.62, 0.32 + i * 0.33, 0.61), (0.92, 0.32 + i * 0.33, 0.61), 0.018, pine, 10)

    begin("bunkroom", "wetsuits", (12.3, y0, -2.0))
    for x in (-0.36, 0.36):
        rod((x, 0, 0), (x, 1.85, 0), 0.022, up, 10)
        box((0.05, 0.05, 0.5), (x, 0.03, 0), pine, 0.01)
    rod((-0.4, 1.83, 0), (0.4, 1.83, 0), 0.02, pine, 10)
    for x, c, c2 in ((-0.24, "#26343c", "#c8553a"), (0.02, "#2f5a66", "#d9a637"), (0.27, "#3a2f3a", "#6fa39c")):
        suit, trim = gloss(c, 0.55, 0.2), gloss(c2, 0.5)
        pillow((0.3, 0.72, 0.17), (x, 1.36, 0.02), suit, square=0.6, n=16)
        for s in (-1, 1):
            pipe([(x + s * 0.12, 1.62, 0.02), (x + s * 0.17, 1.3, 0.05), (x + s * 0.15, 1.02, 0.07)], [0.055, 0.045, 0.035], suit, 12)
            pipe([(x + s * 0.06, 1.1, 0.02), (x + s * 0.07, 0.7, 0.03), (x + s * 0.06, 0.32, 0.02)], [0.075, 0.06, 0.04], suit, 12)
        box((0.045, 0.5, 0.02), (x, 1.4, 0.105), trim, 0.006)


def build():
    galley()
    den()
    washroom()
    bunkroom()
