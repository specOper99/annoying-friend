"""Kitchen, x 0 to 6 on the ground floor."""
import math
from kit import *
import common as C

W = ("#a56a38", "#5f3719")


def build():
    C.shell("kitchen", 0, 6, 0,
            wallpaper=printed("wp_kitchen", damask("#c9a861", "#b8934a", "#cfb06c"), (0.34, 0.5), 0.8),
            dado=None, floor_mat=None, dado_h=1.35,
            dado_print=printed("kitchen_tiles", tiles("#dfd5b8", "#a89878", 4, 9), (0.6, 0.6), 0.3, 0.2, 0.25),
            floor_print=printed("lino", tiles("#c4b492", "#6a5a44", 2, 6, "#6e3b2c"), (0.9, 0.9), 0.35, 0.3, 0.1))
    begin("kitchen")
    white, brass, steel = gloss("#e4dcc8", 0.25, 0.2), metal("#b98d45"), metal()

    # Cooker with last night's pots
    x, z = 2.92, -2.12
    box((0.62, 0.84, 0.62), (x, 0.46, z), white, 0.02)
    box((0.56, 0.06, 0.56), (x, 0.05, z), paint("#2c2521"), 0.005)
    box((0.64, 0.035, 0.64), (x, 0.895, z), gloss("#2d2927", 0.2), 0.012)
    box((0.64, 0.24, 0.04), (x, 1.02, z - 0.3), white, 0.015)
    box((0.46, 0.34, 0.02), (x, 0.42, z + 0.315), gloss("#231d1a", 0.12), 0.02)
    rod((x - 0.24, 0.66, z + 0.35), (x + 0.24, 0.66, z + 0.35), 0.012, steel)
    for i in range(4):
        lathe([(0.026, 0), (0.022, 0.03)], (x - 0.21 + i * 0.14, 0.78, z + 0.31), gloss("#2d2927"), 14, (math.pi / 2, 0, 0))
    C.towel(x - 0.1, 0.67, z + 0.37, 0.2, 0.36, printed("dishcloth", plaid("#e8dfc8", "#b5402f", "#e8dfc8"), (0.12, 0.12), 0.9))
    for px, pz, r, h, c in ((x - 0.15, z + 0.12, 0.13, 0.15, "#a33b2a"), (x + 0.15, z - 0.1, 0.1, 0.2, "#7a8a86")):
        m = gloss(c, 0.25, 0.3)
        lathe([(r * 0.92, 0), (r, 0.02), (r, h), (r * 1.05, h + 0.008), (r * 0.6, h + 0.035), (0.012, h + 0.045), (0.02, h + 0.07), (0.01, h + 0.08)], (px, 0.915, pz), m, 26)
    rod((x - 0.27, 1.03, z + 0.16), (x - 0.44, 1.05, z + 0.26), 0.014, paint("#2c2521"))
    # Pan rail
    rod((2.5, 1.98, C.BACK + 0.1), (3.4, 1.98, C.BACK + 0.1), 0.012, brass)
    for i, (r, c) in enumerate(((0.13, "#8f5a35"), (0.105, "#8f5a35"), (0.085, "#3b3632"))):
        px = 2.66 + i * 0.29
        rod((px, 1.96, C.BACK + 0.11), (px, 1.7, C.BACK + 0.1), 0.009, paint("#2c2521"))
        lathe([(r * 0.85, 0), (r, 0.04), (r * 1.03, 0.045)], (px, 1.7 - r, C.BACK + 0.06), metal(c, 0.3), 26, (math.pi / 2, 0, 0))

    # Calendar with the two nights Baz was meant to stay
    im, d = canvas(180, 250, "#efe6cf")
    im.paste(landscape(164, 96, 21), (8, 8))
    for i in range(35):
        cx, cy = 20 + (i % 7) * 24, 124 + (i // 7) * 24
        d.rectangle((cx - 9, cy - 9, cx + 9, cy + 9), outline="#8a7a60")
        if i in (8, 9):
            d.ellipse((cx - 12, cy - 12, cx + 12, cy + 12), outline="#b5301f", width=3)
        if i > 9:
            d.line((cx - 6, cy - 6, cx + 6, cy + 6), fill="#b5301f", width=2)
    panel(0.32, 0.44, (1.22, 1.85, C.BACK + 0.04), flat("calendar", im, 0.8), (0, 0, 0.03))
    begin("kitchen")
    # Spilled cereal trail on the floor
    for i in range(16):
        pillow((0.028, 0.012, 0.028), (2.35 + 0.045 * i + rng.uniform(-0.05, 0.05), 0.008, -0.95 + rng.uniform(-0.16, 0.16)), paint("#c98a3a"), square=1, n=6)

    begin("kitchen", "fridge", (1.88, 0, -2.08))
    cream = gloss("#d9cfa9", 0.2, 0.25)
    pillow((0.92, 1.86, 0.8), (0, 0.97, 0), cream, square=0.13, n=28)
    box((0.84, 0.016, 0.03), (0, 1.33, 0.385), paint("#8f8464"), 0.004)
    for y, h in ((1.52, 0.24), (1.05, 0.34)):
        rod((0.33, y - h / 2, 0.44), (0.33, y + h / 2, 0.44), 0.016, steel)
        for s in (-1, 1):
            rod((0.33, y + s * h * 0.42, 0.37), (0.33, y + s * h * 0.42, 0.44), 0.01, steel)
    box((0.2, 0.045, 0.012), (-0.2, 1.68, 0.4), metal("#c9b071", 0.25), 0.005)
    note, d = canvas(120, 150, "#f0e08c")
    for i, line in enumerate(("Baz -", "NOT", "yours!!")):
        d.text((14, 14 + i * 40), line, fill="#33302b", font_size=32)
    panel(0.17, 0.21, (-0.14, 1.12, 0.411), flat("note", note, 0.8), (0, 0, -0.07))
    pic, d = canvas(120, 90, "#e9e2d2")
    d.ellipse((30, 18, 88, 78), fill="#7fa3b5")
    d.arc((44, 34, 74, 66), 20, 160, fill="#33302b", width=4)
    panel(0.16, 0.12, (-0.2, 0.83, 0.411), flat("doodle", pic, 0.8), (0, 0, 0.1))
    for mx, my, c in ((-0.13, 1.21, "#b5402f"), (-0.2, 0.88, "#3f7a5a"), (0.08, 1.2, "#d19a34"), (0.12, 0.98, "#3a5f86")):
        pillow((0.035, 0.035, 0.02), (mx, my, 0.415), gloss(c), square=1, n=8)
    box((0.2, 0.3, 0.07), (-0.2, 2.06, 0), paint("#b5402f", 0.6), 0.004, (0, 0.2, 0))
    lathe([(0.05, 0), (0.1, 0.03), (0.17, 0.1), (0.175, 0.105)], (0.17, 1.9, 0.05), gloss("#5a7c8a"), 24)
    for i, c in enumerate(("#a8352a", "#7f9a3f", "#d8a033")):
        pillow((0.1, 0.095, 0.1), (0.17 + 0.07 * math.cos(i * 2.1), 2.0, 0.05 + 0.06 * math.sin(i * 2.1)), gloss(c, 0.3), square=1, n=10)

    begin("kitchen", "cupboard", (4.05, 0, -2.13))
    oak = wood(*W, "y")
    box((1.5, 0.76, 0.6), (0, 0.48, 0), oak, 0.01)
    box((1.42, 0.1, 0.5), (0, 0.05, -0.02), paint("#2c1c10"), 0)
    box((1.58, 0.05, 0.68), (0, 0.885, 0.02), wood("#c08a50", "#8a5a2e"), 0.012)
    for i in range(3):
        cx = -0.49 + i * 0.49
        box((0.44, 0.15, 0.025), (cx, 0.76, 0.31), oak, 0.01)
        pillow((0.04,) * 3, (cx, 0.76, 0.34), brass, square=1, n=8)
        C.door(0.44, 0.5, (cx, 0.13, 0.3), oak, brass, 1 if i < 1 else -1, 1)
    # Wall cabinet
    box((1.45, 0.66, 0.34), (0, 2.13, -0.18), oak, 0.01)
    box((1.55, 0.05, 0.4), (0, 2.48, -0.16), oak, 0.014)
    for i in range(3):
        C.door(0.45, 0.6, (-0.48 + i * 0.48, 1.83, 0.0), oak, brass, 1 if i < 1 else -1, 1)
    # Tower of dirty dishes
    r = random.Random(4)
    y = 0.912
    for i in range(9):
        rr = r.uniform(0.09, 0.14)
        lathe([(rr * 0.6, 0), (rr, 0.016), (rr, 0.02)], (-0.45 + r.uniform(-0.02, 0.02), y, 0.05), gloss(["#e8e0cc", "#a9bcbc", "#dcc9a0"][i % 3], 0.2, 0.35), 24, (r.uniform(-0.05, 0.05), 0, r.uniform(-0.05, 0.05)))
        y += 0.021
    lathe([(0.035, 0), (0.045, 0.01), (0.045, 0.1), (0.043, 0.1)], (-0.45, y, 0.05), gloss("#b5402f"), 20)
    lathe([(0.04, 0), (0.042, 0.13), (0.018, 0.18), (0.018, 0.22), (0.024, 0.225), (0.022, 0.26)], (0.12, 0.91, 0.12), gloss("#b3261a", 0.12), 18)
    lathe([(0.043, 0.03), (0.043, 0.1)], (0.12, 0.91, 0.12), paint("#ecd9a0"), 18)
    pillow((0.32, 0.15, 0.16), (0.48, 0.98, 0.02), paint("#b9773a", 0.8, 0.4), square=0.6, n=14, lump=0.1)
    box((0.42, 0.02, 0.26), (0.48, 0.92, 0.02), wood("#c08a50", "#8a5a2e"), 0.006)
    for i, h in enumerate((0.2, 0.17, 0.14)):
        lathe([(h * 0.32, 0), (h * 0.36, 0.01), (h * 0.36, h), (h * 0.38, h + 0.005), (h * 0.3, h + 0.02), (0.012, h + 0.03), (0.016, h + 0.05)], (-0.18 + i * 0.13 - 0.05, 0.91, -0.18), gloss("#cfc09a", 0.3), 22)

    begin("kitchen", "pantry", (5.35, 0, -2.12))
    dark = wood("#8f5a30", "#4f2d15", "y")
    box((0.92, 2.08, 0.6), (0, 1.07, 0), dark, 0.012)
    box((1.02, 0.08, 0.68), (0, 2.13, 0), dark, 0.02)
    box((0.98, 0.1, 0.64), (0, 0.05, 0), dark, 0.012)
    for s in (-1, 1):
        cx = s * 0.225
        for dx in (-0.18, 0.18):
            box((0.06, 1.88, 0.035), (cx + dx, 1.07, 0.31), dark, 0.008)
        for y in (0.17, 1.07, 1.98):
            box((0.32, 0.08, 0.033), (cx, y, 0.31), dark, 0.008)
        for i in range(28):
            y = 0.245 + i * 0.058
            if abs(y - 1.07) > 0.05:
                box((0.31, 0.05, 0.012), (cx, y, 0.305), dark, 0.003, (-0.6, 0, 0), 1)
        pillow((0.045,) * 3, (s * 0.05, 1.07, 0.35), brass, square=1, n=8)
    lathe([(0.14, 0), (0.19, 0.03), (0.2, 0.17), (0.19, 0.18)], (0.12, 2.17, 0.05), printed("wicker", _wicker(), (0.12, 0.12), 0.9, 0.3, 0.4), 24)


def _wicker():
    im, d = canvas(128, 128, "#7a5228")
    for i in range(4):
        for j in range(8):
            x, y = i * 32 + (16 if j % 2 else 0), j * 16
            wrap_draw(im, lambda a, b: d.rounded_rectangle((a + 1, b + 2, a + 29, b + 14), 6, fill="#c49556"), x, y)
    return im
