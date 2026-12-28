"""Indoors at the camp site: the camper van and the treehouse above it, x 0 to
6. Everything out of doors is in woods.py."""
import math
from kit import *
import common as C
from cabin import _word, boards, bunting, planks

ORANGE, CREAM = "#c9602b", "#e6d6ae"
PINE = ("#a87a4a", "#6a4526")


def lantern(at, power=34, hang=0.0, group_scale=1.25):
    """A storm lantern; `hang` is the length of its hook above it."""
    x, y, z = at
    k = group_scale
    tin = gloss("#8e3a26", 0.3, 0.35)
    lathe([(0.075 * k, 0), (0.08 * k, 0.05 * k), (0.05 * k, 0.07 * k)], (x, y, z), tin, 18)
    lathe([(0.045 * k, 0.07 * k), (0.066 * k, 0.14 * k), (0.045 * k, 0.215 * k)], (x, y, z), glow("#ffc46a", 5.0), 18)
    lathe([(0.055 * k, 0.215 * k), (0.06 * k, 0.24 * k), (0.03 * k, 0.29 * k), (0.012 * k, 0.31 * k)], (x, y, z), tin, 18)
    for s in (-1, 1):
        pipe([(x + s * 0.07 * k, y + 0.05 * k, z), (x + s * 0.088 * k, y + 0.15 * k, z), (x + s * 0.055 * k, y + 0.25 * k, z)], 0.007 * k, tin, 6)
    pipe([(x + 0.075 * k * math.cos(a), y + 0.26 * k + 0.13 * k * math.sin(a), z) for a in [math.pi * i / 10 for i in range(11)]], 0.005 * k, metal("#5a5148"), 6)
    if hang:
        pipe([(x, y + 0.39 * k, z), (x, y + 0.39 * k + hang, z)], 0.008, metal("#5a5148"), 6)
    lamp((x, y + 0.14 * k, z + 0.3), power, "#ffb765", 0.1)


def van():
    C.shell("van", 0, 6, 0, wallpaper=boards("van", CREAM), dado=boards("van_low", "#9a5a30", 4), dado_print=boards("van_low", "#9a5a30", 4),
            floor_mat=("#a8794a", "#6d4728"), dado_h=0.9, light_x=2.6)
    chrome, teak = metal("#c4c0b4", 0.3), wood("#a4683a", "#643a1c")
    begin("van", at=(1.75, 0, C.BACK))
    C.window(0, 1.95, 0.95, 0.62)
    begin("van", at=(4.1, 0, C.BACK))
    C.window(0, 1.95, 1.05, 0.62)
    begin("van")
    # Gingham curtains on both windows
    ging = printed("gingham", plaid("#c8452f", "#9c3220", "#efe2c4"), (0.16, 0.16), 0.95)
    for x, w in ((1.75, 0.95), (4.1, 1.05)):
        rod((x - w / 2 - 0.14, 2.38, C.BACK + 0.16), (x + w / 2 + 0.14, 2.38, C.BACK + 0.16), 0.012, chrome)
        for s in (-1, 1):
            cx = x + s * (w / 2 - 0.02)
            sheet(lambda u, v, cx=cx, s=s: (cx + (u - 0.5) * (0.3 - 0.13 * math.sin(math.pi * min(1, (1 - v) * 1.4)) ** 2) + s * 0.05 * (1 - v), 1.62 + 0.76 * v, C.BACK + 0.16 + 0.025 * math.sin(u * math.tau * 3)), 26, 12, ging, thick=0.012)
    # Overhead lockers with rounded corners
    for x in (2.55, 3.3):
        pass
    box((0.74, 0.42, 0.34), (2.93, 2.5, C.BACK + 0.2), teak, 0.05)
    box((0.6, 0.3, 0.02), (2.93, 2.5, C.BACK + 0.375), wood("#b87a46", "#74441f"), 0.03)
    box((0.12, 0.025, 0.03), (2.93, 2.4, C.BACK + 0.4), chrome, 0.008)
    # Postcards of all the places he went uninvited
    for i, (x, y, c, t) in enumerate(((0.32, 2.1, "#7fa8a6", "SEA"), (0.62, 1.86, "#d9a637", "FUN"), (0.34, 1.62, "#b85a44", "HI!"))):
        panel(0.26, 0.18, (x + 0.85 - 0.85, y, C.BACK + 0.012 + 0.002 * i), flat("card%d" % i, _word(t, "#f4ead0", c, (200, 140), 66), 0.6), (0, 0, 0.12 * (i - 1)))
    # Rag rug, boots by the door
    rug = flat("van_rug", rug_image(560, 210, "#a8452f", "#3d5a58", "#d2a04a", "#e6d6b0"), 0.95)
    panel(2.6, 0.95, (3.5, 0.011, 0.1), rug, (-math.pi / 2, 0, 0))
    C.shoe((4.82, 0, -1.05), gloss("#5b6b3a", 0.35), 0.35, 1.15)
    C.shoe((5.02, 0, -1.15), gloss("#5b6b3a", 0.35), 0.1, 1.15)
    # The ladder up through the roof
    for z in (-1.56, -1.04):
        rod((0.6, 0, z), (0.6, C.H + 0.85, z), 0.026, wood("#b87a46", "#74441f", "y"), 10)
    for i in range(13):
        rod((0.6, 0.22 + i * 0.29, -1.58), (0.6, 0.22 + i * 0.29, -1.02), 0.022, wood("#b87a46", "#74441f", "z"), 10)
    # Bunting made of socks
    pipe([(4.75 + 1.1 * t / 12, 2.68 - 0.1 * math.sin(math.pi * t / 12), C.BACK + 0.13) for t in range(13)], 0.006, paint("#d8ccb0"), 6)

    begin("van", "larder", (1.7, 0, -2.0))
    # Kitchenette: hob, sink, jars
    box((1.24, 0.84, 0.6), (0, 0.44, -0.12), paint(ORANGE, 0.5, 0.3), 0.03)
    box((1.3, 0.05, 0.66), (0, 0.885, -0.1), wood("#c08a55", "#83552c"), 0.015)
    for i in (-1, 1):
        box((0.54, 0.62, 0.025), (i * 0.29, 0.45, 0.19), paint(CREAM, 0.5, 0.25), 0.02)
        pillow((0.045,) * 3, (i * 0.07, 0.6, 0.215), chrome, square=1, n=8)
    box((0.46, 0.02, 0.4), (-0.32, 0.92, -0.08), metal("#9a9890", 0.35), 0.006)
    for z in (-0.17, 0.02):
        pipe([(-0.32 + 0.075 * math.cos(a), 0.94, z + 0.075 * math.sin(a)) for a in [math.tau * i / 16 for i in range(17)]], 0.01, paint("#33271f"), 6)
    lathe([(0.1, 0), (0.105, 0.01), (0.1, 0.1), (0.108, 0.11)], (-0.32, 0.945, -0.17), gloss("#3d5a58", 0.2, 0.2), 24)
    rod((-0.22, 1.03, -0.13), (0.02, 1.05, 0.0), 0.013, paint("#33271f"), 8)
    # Mustard bottle and a bag of pancake mix
    lathe([(0.055, 0), (0.06, 0.02), (0.06, 0.15), (0.03, 0.19), (0.012, 0.25), (0.006, 0.27)], (0.13, 0.91, 0.02), gloss("#d9a520", 0.2), 18)
    pillow((0.2, 0.29, 0.14), (0.36, 1.05, -0.04), paint("#e8dcc0", 0.9, 0.2), (0, 0.15, 0.03), 0.3, 14, 0.05)
    panel(0.15, 0.12, (0.355, 1.05, 0.036), flat("mix", _word("MIX", "#a83d2a", "#efe2c4", (150, 120), 58), 0.8), (0, 0.15, 0.03))

    begin("van", "vanbed", (3.6, 0.2, -1.7))
    # Fold-out bed with his whole duvet
    box((2.02, 0.22, 1.0), (0, -0.09, 0), wood("#6a4023", "#3c2211"), 0.01)
    box((2.1, 0.32, 1.08), (0, 0.18, 0), teak, 0.03)
    for x in (-0.52, 0.52):
        box((0.92, 0.2, 0.02), (x, 0.17, 0.545), wood("#b87a46", "#74441f"), 0.02)
        box((0.16, 0.022, 0.03), (x, 0.21, 0.565), chrome, 0.008)
    pillow((2.06, 0.26, 1.06), (0, 0.45, 0), cloth("#e0d2ac", "#c4b288"), square=0.14, n=18)
    pillow((0.46, 0.2, 0.72), (-0.76, 0.62, 0), cloth("#ece4d0", "#cfc3a4"), (0, 0, 0.15), 0.5, 16, 0.06, 0.25)
    quilt = printed("van_quilt", _patchwork(), (0.84, 0.84), 0.95, 0.15, 0.3)

    def spread(u, v):
        t = (v - 0.5) * 1.66
        z = max(-0.55, min(0.55, -t))
        over = max(0.0, abs(t) - 0.55)
        return (-0.42 + 1.46 * u, 0.6 + 0.02 * math.sin(u * 13 + v * 7) - over * 0.95, z + math.copysign(0.05 + over * 0.06, -t) if over else z)
    sheet(spread, 28, 26, quilt, thick=0.03)

    begin("van", "vancloset", (5.35, 0, -2.0))
    up = wood("#a4683a", "#643a1c", "y")
    box((0.92, 2.2, 0.74), (0, 1.12, -0.08), up, 0.05)
    for s in (-1, 1):
        box((0.41, 1.9, 0.03), (s * 0.215, 1.12, 0.3), wood("#b87a46", "#74441f", "y"), 0.03)
        for i in range(5):
            box((0.28, 0.03, 0.012), (s * 0.215, 1.62 + i * 0.07, 0.318), up, 0.006, (0.5, 0, 0))
        rod((s * 0.05, 1.0, 0.35), (s * 0.05, 1.2, 0.35), 0.012, chrome, 8)
    # A sleeve that did not make it in
    pipe([(0.0, 0.78, 0.3), (0.03, 0.66, 0.36), (0.02, 0.45, 0.36)], [0.035, 0.05, 0.045], cloth("#c8a23a"), 12)


def _patchwork():
    im, d = canvas(384, 384, "#d8c79c")
    colors = ["#b8472f", "#d9a637", "#3f6f6a", "#e6d6b0", "#6b7d44", "#c9702f", "#54506e", "#e6d6b0", "#a5552f"]
    r = random.Random(5)
    for i in range(6):
        for j in range(6):
            x, y, c = i * 64, j * 64, colors[(i * 2 + j * 5) % 9]
            d.rectangle((x + 1, y + 1, x + 62, y + 62), fill=c)
            for _ in range(5):
                a, b = x + r.randint(10, 54), y + r.randint(10, 54)
                d.ellipse((a - 3, b - 3, a + 3, b + 3), fill="#efe2c4")
            d.rectangle((x + 5, y + 5, x + 58, y + 58), outline="#f3ead2")
    return im


def treehouse():
    C.shell("treehouse", 0, 6, 1, wallpaper=boards("tree", "#a9784a", 3), dado=boards("tree_low", "#7f5230", 7), dado_print=boards("tree_low", "#7f5230", 7),
            floor_mat=("#9a6d42", "#5f3f24"), dado_h=0.62, light_x=4.3)
    y0 = C.H
    begin("treehouse", at=(5.4, y0, C.BACK))
    C.window(0, 1.72, 0.66, 0.7)
    begin("treehouse", at=(0, y0, 0))
    # Uneven battens and beams, clearly built by a twelve-year-old
    beam = wood("#6e4727", "#3d2513")
    for x, a in ((0.22, 0.02), (3.4, -0.025), (4.98, 0.02)):
        box((0.11, 2.95, 0.07), (x, 1.5, C.BACK + 0.05), wood("#6e4727", "#3d2513", "y"), 0.012, (0, 0, a))
    box((5.9, 0.13, 0.1), (3.0, 2.62, C.BACK + 0.07), beam, 0.015, (0, 0, 0.008))
    # NO BAZ ALLOWED, corrected
    im, d = canvas(420, 250, "#d8bd88")
    d.rectangle((8, 8, 411, 241), outline="#6b4a2a", width=6)
    d.text((210, 62), "SECRET CLUB", fill="#4a3a28", font_size=46, anchor="mm")
    d.text((210, 130), "NO BAZ!", fill="#a5341f", font_size=66, anchor="mm")
    d.line((62, 130, 172, 126), fill="#2f5a66", width=11)
    d.text((210, 200), "he painted this out", fill="#2f5a66", font_size=30, anchor="mm")
    panel(0.72, 0.43, (4.15, 2.22, C.BACK + 0.06), flat("club", im, 0.85), (0, 0, -0.05))
    bunting(0.35, 3.3, 2.5, C.BACK + 0.14, 1)
    # Dreamcatcher
    hoop = wood("#8a6238", "#573a1f")
    pipe([(4.72 + 0.12 * math.cos(a), 1.72 + 0.12 * math.sin(a), C.BACK + 0.1) for a in [math.tau * i / 24 for i in range(25)]], 0.012, hoop, 8)
    for i in range(6):
        a = i * math.tau / 6
        rod((4.72 + 0.12 * math.cos(a), 1.72 + 0.12 * math.sin(a), C.BACK + 0.1), (4.72 + 0.12 * math.cos(a + 2.1), 1.72 + 0.12 * math.sin(a + 2.1), C.BACK + 0.1), 0.003, cloth("#e6d6b0"), 5)
    for dx, h in ((-0.07, 0.2), (0.0, 0.28), (0.07, 0.2)):
        rod((4.72 + dx, 1.6, C.BACK + 0.1), (4.72 + dx, 1.6 - h * 0.5, C.BACK + 0.1), 0.004, cloth("#e6d6b0"), 5)
        pillow((0.035, h * 0.55, 0.01), (4.72 + dx, 1.6 - h * 0.7, C.BACK + 0.1), cloth("#c8553a" if dx else "#d9a637"), square=0.9, n=8)
    # Round log slices for a rug, comics on the floor
    knit = [("#8e3f2e", 0.8), ("#d9c49a", 0.66), ("#5b6b3a", 0.52), ("#d9c49a", 0.38), ("#c9702f", 0.24)]
    for i, (c, rr) in enumerate(knit):
        lathe([(rr, 0), (rr + 0.01, 0.013 + i * 0.001), (rr - 0.02, 0.015 + i * 0.001)], (3.2, 0.002, 0.1), cloth(c, None, 60), 44, squash=0.55)
    for i, (x, z, a, c) in enumerate(((4.35, 0.5, 0.4, "#d9a637"), (4.6, 0.62, -0.3, "#b8472f"), (4.42, 0.7, 1.0, "#3f7a84"))):
        box((0.2, 0.012, 0.28), (x, 0.01 + i * 0.012, z), paint(c, 0.7), 0.003, (0, a, 0))

    begin("treehouse", "washbag", (1.45, y0, -2.1))
    # A stump with an open wash bag on it
    lathe([(0.29, 0), (0.25, 0.08), (0.235, 0.5), (0.24, 0.55)], (0, 0, 0), C.bark(), 26, flute=0.04, flutes=11)
    lathe([(0.23, 0.555), (0.0, 0.56)], (0, 0, 0), wood("#c99a62", "#94683a"), 26)
    bag = cloth("#3f6f7a", "#2b525b", 120)
    pillow((0.36, 0.24, 0.2), (0, 0.67, 0), bag, square=0.45, n=18, lump=0.05)
    pipe([(-0.17, 0.78, 0.0), (-0.1, 0.82, 0.05), (0.1, 0.82, 0.05), (0.17, 0.78, 0.0)], 0.012, metal("#c0923f"), 8)
    lathe([(0.02, 0), (0.02, 0.2)], (0.06, 0.74, -0.02), glow("#9dff63", 1.6), 12, (0, 0, -0.35))
    box((0.12, 0.07, 0.03), (-0.07, 0.82, 0.0), gloss("#b8e0d2", 0.3), 0.012, (0.2, 0, 0.3))

    begin("treehouse", "bugspray", (2.3, y0, -2.1))
    # Mirror on a crate, a fat tub of bug cream
    crate = wood(*PINE)
    for i in range(4):
        box((0.62, 0.17, 0.025), (0, 0.1 + i * 0.2, 0.2), crate, 0.006)
        box((0.025, 0.17, 0.4), (-0.3, 0.1 + i * 0.2, 0), wood(*PINE, "z"), 0.006)
        box((0.025, 0.17, 0.4), (0.3, 0.1 + i * 0.2, 0), wood(*PINE, "z"), 0.006)
    box((0.68, 0.04, 0.46), (0, 0.83, 0), crate, 0.01)
    pipe([(0.0 + 0.24 * math.cos(a), 1.42 + 0.3 * math.sin(a), -0.3) for a in [math.tau * i / 32 for i in range(33)]], 0.03, hoop, 10)
    prism([(0.23 * math.cos(math.tau * i / 28), 1.42 + 0.29 * math.sin(math.tau * i / 28)) for i in range(28)], 0.02, (0, 0, -0.31), gloss("#a9b8b2", 0.05), 0)
    lathe([(0.1, 0), (0.105, 0.02), (0.105, 0.15), (0.095, 0.16)], (0.12, 0.85, 0.05), gloss("#e4dcc4", 0.2), 24)
    lathe([(0.112, 0.16), (0.112, 0.21), (0.0, 0.215)], (0.12, 0.85, 0.05), gloss("#5b7d3a", 0.3), 24)
    im, d = canvas(200, 110, "#5b7d3a")
    d.text((100, 55), "BUG-OFF", fill="#f3ead2", font_size=44, anchor="mm")
    panel(0.15, 0.08, (0.12, 0.93, 0.157), flat("bugoff", im, 0.5))
    C.towel(-0.24, 0.8, 0.23, 0.2, 0.42, cloth("#c8553a", None, 90))

    begin("treehouse", "treelamp", (3.05, y0, -2.2))
    pipe([(0, 1.86, -0.24), (0, 1.94, -0.05), (0, 1.9, 0.05)], 0.014, metal("#5a5148"), 8)
    lantern((0, 1.38, 0.05), 40, 0.02)

    begin("treehouse", "bags", (3.85, y0, -2.05))
    rod((-0.52, 1.95, 0), (0.52, 1.95, 0), 0.025, hoop, 10)
    for s in (-1, 1):
        rod((s * 0.5, 1.95, 0), (s * 0.5, 2.85, -0.1), 0.01, cloth("#cbb27c"), 6)
    for x, c, c2 in ((-0.3, "#b8472f", "#8e3322"), (0.03, "#5b6b3a", "#414e28"), (0.33, "#c9902f", "#96691f")):
        m = cloth(c, c2, 110)
        pillow((0.33, 1.78, 0.24), (x, 1.06, 0.02), m, square=0.3, n=22, lump=0.05)
        for i in range(6):
            pillow((0.35, 0.05, 0.255), (x, 0.36 + i * 0.28, 0.02), m, square=0.4, n=12)
        rod((x + 0.02, 0.4, 0.15), (x + 0.02, 1.8, 0.15), 0.008, metal("#c0923f"), 6)

    begin("treehouse", "chest", (4.75, y0, -1.95))
    green = paint("#4e5f38", 0.55, 0.45)
    box((0.72, 0.36, 0.46), (0, 0.2, 0), green, 0.02)
    box((0.74, 0.14, 0.48), (0, 0.45, 0), green, 0.05)
    for x in (-0.24, 0.24):
        box((0.05, 0.5, 0.5), (x, 0.26, 0), paint("#5a3520", 0.6, 0.3), 0.012)
        box((0.06, 0.07, 0.02), (x, 0.38, 0.25), metal("#c0923f"), 0.005)
    panel(0.26, 0.11, (0, 0.21, 0.232), flat("scout", _word("SCOUTS", "#e6d6b0", "#4e5f38", (260, 110), 60), 0.7))
    net = cloth("#5d7a46", "#3f5530", 50)
    pillow((0.4, 0.14, 0.3), (0.05, 0.56, 0), net, square=0.7, n=14, lump=0.35)

    begin("treehouse", "howl", (5.4, y0, -2.3))
    # A cardboard megaphone on the sill
    pipe([(-0.18, 1.45, 0.12), (0.16, 1.5, 0.2)], [0.04, 0.12], paint("#c9a26a", 0.9, 0.3), 18)
    lathe([(0.115, 0), (0.0, 0.004)], (0.162, 1.5, 0.2), paint("#4a3423", 0.9), 18, (0, 0, -1.45))


def build():
    van()
    treehouse()
