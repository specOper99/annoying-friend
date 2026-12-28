"""Inside the city gym: locker room, gym floor and juice bar below, spa and
studio above. The roof terrace and the street are in street.py."""
import math
from kit import *
import common as C
from cabin import _word

RED, TEAL, MUSTARD, CREAM = "#b8402c", "#2f6f73", "#d9a036", "#e9dfc6"
ASH = ("#c9a06a", "#94683a")
WALNUT = ("#8a5a34", "#51301a")


def tiled(name, color, size=0.6, n=4, grout="#c9c2b0", accent=None, rough=0.25, vary=8):
    return printed("tiles_" + name, tiles(color, grout, n, vary, accent), (size, size), rough, 0.12, 0.12)


def floorboards(name, base):
    """Close-fitting sprung boards running left to right."""
    im, d = canvas(768, 384, base)
    r = random.Random(len(name))
    c = [int(base[i:i + 2], 16) for i in (1, 3, 5)]
    for j in range(8):
        x = -r.randint(0, 200)
        while x < 768:
            w, k = r.randint(210, 330), r.randint(-11, 9)
            w = 768 - x if x + w > 700 else w
            d.rectangle((x, j * 48, x + w, j * 48 + 47), fill=tuple(q + k for q in c))
            for _ in range(7):
                y = j * 48 + r.randint(4, 43)
                d.line((x + 3, y, x + w - 3, y + r.randint(-2, 2)), fill=tuple(q + k - r.randint(4, 12) for q in c), width=1)
            d.line((x, j * 48, x, j * 48 + 47), fill=tuple(int(q * 0.66) for q in c), width=2)
            x += w
        d.line((0, j * 48, 768, j * 48), fill=tuple(int(q * 0.66) for q in c), width=2)
    return printed("floor_" + name, im, (2.6, 1.3), 0.35, 0.15, 0.05)


def steel(rough=0.3):
    return metal("#bdbfc0", rough)


def black():
    return gloss("#2b2d30", 0.4, 0.2)


def poster(name, lines, at, w, h, base, ink, tilt=0.0, px=54, art=None):
    """A framed print: `lines` of text under an optional little drawing."""
    im, d = canvas(int(w * 520), int(h * 520), base)
    W, HH = im.size
    d.rectangle((9, 9, W - 10, HH - 10), outline=ink, width=5)
    if art:
        art(d, W, HH, ink)
    step = px * 1.12
    y = HH - 34 - step * (len(lines) - 0.5) if art else HH / 2 - step * (len(lines) - 1) / 2
    for i, t in enumerate(lines):
        d.text((W / 2, y + i * step), t, fill=ink, font_size=px, anchor="mm")
    box((w + 0.05, h + 0.05, 0.03), at, black(), 0.008, (0, 0, tilt))
    panel(w, h, (at[0], at[1], at[2] + 0.018), flat("poster_" + name, im, 0.5), (0, 0, tilt))


def dial(at, mat, label=True):
    """A fat red dial that goes up to eleven, on a yellow plate."""
    x, y, z = at
    box((0.27, 0.3, 0.05), (x, y, z), mat, 0.02)
    im, d = canvas(220, 244, "#f0c63c")
    for i in range(11):
        a = math.radians(215 - i * 25)
        c = "#b8301c" if i > 8 else "#33291c"
        d.line((110 + 72 * math.cos(a), 118 - 72 * math.sin(a), 110 + 92 * math.cos(a), 118 - 92 * math.sin(a)), fill=c, width=8)
    d.text((110, 216), "MAX 11", fill="#b8301c", font_size=34, anchor="mm")
    panel(0.235, 0.26, (x, y, z + 0.027), flat("dialface%.2f%.2f" % (x + origin[0], y + origin[1]), im, 0.4))
    turn = (math.pi / 2, 0, 0)
    lathe([(0.072, 0), (0.072, 0.03), (0.06, 0.042), (0.0, 0.044)], (x, y + 0.004, z + 0.03), gloss("#c23a22", 0.2, 0.1), 28, turn, flute=0.04, flutes=14)
    box((0.016, 0.062, 0.02), (x - 0.018, y + 0.034, z + 0.078), gloss("#f5ead0", 0.3), 0.005, (0, 0, 0.55))


def bottle(x, y, z, color, h=0.2, r=0.04, capcolor="#2b2d30"):
    lathe([(r, 0), (r * 1.05, 0.01), (r, h * 0.68), (r * 0.5, h * 0.84), (r * 0.5, h)], (x, y, z), gloss(color, 0.15), 14)
    lathe([(r * 0.58, h), (r * 0.58, h + 0.03)], (x, y, z), gloss(capcolor, 0.4), 12)


def bench(x, z, w, mat, legs):
    for i in range(3):
        box((w, 0.045, 0.1), (x, 0.44, z + (i - 1) * 0.12), mat, 0.012)
    for s in (-1, 1):
        box((0.05, 0.42, 0.32), (x + s * (w / 2 - 0.14), 0.21, z), legs, 0.01)


def ladder(x, level, mat, reach=0.85):
    y = level * C.H
    for z in (-1.56, -1.04):
        rod((x, y, z), (x, y + C.H + reach, z), 0.026, mat, 10)
    for i in range(13):
        rod((x, y + 0.22 + i * 0.29, -1.58), (x, y + 0.22 + i * 0.29, -1.02), 0.021, mat, 10)


# --- Downstairs -------------------------------------------------------------

def lockers():
    C.shell("lockers", 0, 5.5, 0, wallpaper=paint("#d8dccb", 0.7, 0.25), dado=paint(TEAL), dado_print=tiled("teal", "#3f8083", 0.62, 4, "#c6cbbd"),
            floor_mat=ASH, floor_print=tiled("lockerfloor", "#d9d3c2", 0.9, 4, "#8e8878", "#7f9c97", 0.35), dado_h=1.35, light_x=2.9)
    begin("lockers")
    ladder(0.6, 0, gloss("#d9a036", 0.4, 0.35))
    # Pipes along the ceiling, because somebody saved money
    for z, r in ((-2.32, 0.045), (-2.2, 0.03)):
        pipe([(0.15, 2.72, z), (5.35, 2.72, z)], r, metal("#a8794a", 0.4), 12)
    for x in (1.4, 3.9):
        lathe([(0.062, 0), (0.062, 0.05)], (x, 2.72, -2.32), metal("#b9bab4"), 14, (0, 0, math.pi / 2))

    im = _word("LOCKER ROOM", CREAM, "#2f6f73", (420, 90), 52)
    panel(1.15, 0.25, (3.3, 2.43, C.BACK + 0.02), flat("lockersign", im, 0.5))
    for i, c in enumerate((CREAM, "#c8553a", "#7fa8a6")):
        x = 4.32 + i * 0.27
        rod((x, 1.86, C.BACK + 0.02), (x, 1.86, C.BACK + 0.1), 0.012, steel(), 8)
        C.towel(x, 1.85, C.BACK + 0.1, 0.21, 0.52, cloth(c, None, 90))
    # Wet-floor sign that nobody ever took away
    for s in (-1, 1):
        prism([(-0.15, 0), (0.15, 0), (0.09, 0.52), (-0.09, 0.52)], 0.014, (0.95 + 0.34, 0.0, -2.05 + s * 0.09), gloss("#e8c23a", 0.4), 0.006, (-s * 0.17, 0, 0))
    panel(0.13, 0.13, (1.29, 0.3, -1.9), flat("wetsign", _word("!", "#2b2d30", "#e8c23a", (100, 100), 92), 0.5), (-0.17, 0, 0))

    begin("lockers", "bronzer", (1.9, 0, -2.1))
    # Basin with a mirror ringed in bulbs, and a very large spray can
    white = gloss("#ece8dc", 0.12, 0.1)
    box((0.86, 0.1, 0.5), (0, 0.84, -0.12), white, 0.04)
    pillow((0.5, 0.14, 0.34), (-0.08, 0.885, -0.1), gloss("#c9cbc4", 0.15), square=0.5, n=14)
    for s in (-1, 1):
        rod((s * 0.34, 0, 0.02), (s * 0.34, 0.8, 0.02), 0.022, steel(), 10)
    pipe([(-0.08, 0.89, -0.32), (-0.08, 1.06, -0.32), (-0.08, 1.07, -0.18)], 0.018, steel(), 10)
    box((0.92, 1.02, 0.05), (0, 1.66, -0.36), wood(*WALNUT), 0.02)
    im, d = canvas(200, 230, "#b9c9c6")
    for i in range(230):
        k = i / 230
        d.line((0, i, 200, i), fill=(int(196 - 40 * k), int(212 - 34 * k), int(208 - 30 * k)))
    for x, w in ((40, 26), (84, 10)):
        d.polygon([(x + 60, 0), (x + 60 + w, 0), (x - 40 + w, 230), (x - 40, 230)], fill="#d5e0dc")
    panel(0.74, 0.84, (0, 1.66, -0.332), flat("gymmirror", im.filter(ImageFilter.GaussianBlur(5)), 0.1))
    for i in range(5):
        for s in (-1, 1):
            pillow((0.06,) * 3, (s * 0.41, 1.27 + i * 0.195, -0.31), glow("#fff0c4", 3.0), square=1, n=9)
    lamp((0, 1.66, 0.15), 22, "#ffedc8", 0.3)
    lathe([(0.055, 0), (0.057, 0.01), (0.057, 0.24), (0.035, 0.27)], (0.3, 0.89, 0.0), gloss("#c98a3a", 0.2), 20)
    lathe([(0.03, 0.27), (0.03, 0.31), (0.0, 0.315)], (0.3, 0.89, 0.0), gloss("#5a2f1c", 0.3), 16)
    panel(0.085, 0.1, (0.3, 1.02, 0.058), flat("tan", _word("TAN", CREAM, "#8a4a1c", (90, 100), 42), 0.4))

    begin("lockers", "locker", (3.3, 0, -2.05))
    blue, dark = paint("#4f7896", 0.4, 0.35), paint("#3a5b74", 0.45, 0.3)
    box((1.5, 0.1, 0.56), (0, 0.05, -0.08), dark, 0.01)
    box((1.5, 1.96, 0.58), (0, 1.08, -0.08), dark, 0.012)
    for i in range(4):
        x = -0.555 + i * 0.37
        box((0.345, 1.88, 0.025), (x, 1.08, 0.222), blue if i != 2 else paint("#b8553c", 0.4, 0.35), 0.01, (0, 0.05 if i == 2 else 0, 0))
        for k in range(4):
            box((0.2, 0.018, 0.012), (x, 1.76 + k * 0.05, 0.24), dark, 0.004)
        box((0.03, 0.13, 0.03), (x + 0.12, 1.02, 0.25), steel(), 0.008)
        panel(0.09, 0.055, (x, 1.62, 0.24), flat("no%d" % i, _word(["41", "42", "BAZ", "44"][i], "#2b2d30", CREAM, (90, 56), 40), 0.5))
    pipe([(0.17, 0.32, 0.23), (0.19, 0.25, 0.3), (0.185, 0.1, 0.3)], [0.03, 0.045, 0.04], cloth("#d9a036"), 10)

    begin("lockers", "sportsbag", (4.55, 0, -1.75))
    bench(0, 0, 1.35, wood(*ASH), steel())
    bag = cloth("#b8402c", "#8e2c1e", 110)
    pipe([(-0.36, 0.63, 0), (-0.33, 0.63, 0), (0.33, 0.63, 0), (0.36, 0.63, 0)], [0.12, 0.165, 0.165, 0.12], bag, 22)
    for x in (-0.18, 0.18):
        pipe([(x, 0.6 + 0.172 * math.sin(a), 0.01 + 0.175 * math.cos(a)) for a in [-0.6 + 0.25 * i for i in range(12)]], 0.017, cloth(CREAM, None, 60), 8)
    pipe([(-0.18, 0.76, 0.12), (-0.12, 0.9, 0.1), (0.12, 0.9, 0.1), (0.18, 0.76, 0.12)], 0.016, cloth(CREAM, None, 60), 8)
    C.shoe((-0.42, 0.0, 0.05), gloss("#ece8dc", 0.4), 0.3, 1.1)
    C.shoe((-0.22, 0.0, 0.1), gloss("#ece8dc", 0.4), -0.1, 1.1)
    C.towel(0.52, 0.47, 0.19, 0.24, 0.34, cloth("#7fa8a6", None, 90))


def gymfloor():
    brick = printed("gymbrick", _brick(), (0.95, 0.95), 0.85, 0.3, 0.5)
    C.shell("gymfloor", 5.5, 14, 0, wallpaper=brick, dado=paint("#294f4a", 0.45, 0.3), floor_mat=ASH, floor_print=floorboards("gym", "#b98a55"), dado_h=1.05, light_x=7.0)
    begin("gymfloor")
    C.pendant(10.0, C.H - C.SLAB)
    # Tall factory windows
    for x in (8.9, 11.4):
        begin("gymfloor", at=(x, 0, C.BACK))
        _factory_window(0, 1.95, 1.35 if x < 10 else 1.0, 1.25)
    begin("gymfloor")
    # Court lines and rubber mats
    line = paint("#e9dfc6", 0.6, 0.35)
    for w, d_, x, z in ((8.3, 0.05, 9.75, 1.2), (0.05, 1.9, 5.95, 0.25), (0.05, 1.9, 13.4, 0.25)):
        box((w, 0.004, d_), (x, 0.002, z), line, 0)
    im, d = canvas(330, 330, "#33373a")
    r = random.Random(4)
    for _ in range(2600):
        a, b = r.randint(0, 329), r.randint(0, 329)
        d.point((a, b), fill=r.choice(["#5f6a70", "#48575e", "#8a4a3a"]))
    rubber = printed("rubber", im, (0.8, 0.8), 0.9, 0.2)
    for x, w in ((8.85, 2.0), (11.2, 1.5)):
        box((w, 0.02, 1.15), (x, 0.01, -1.55), rubber, 0.006)

    def arm(d, W, HH, ink):
        d.line((W * 0.2, HH * 0.55, W * 0.5, HH * 0.6, W * 0.62, HH * 0.24), fill=ink, width=int(W * 0.13), joint="curve")
        d.ellipse((W * 0.34, HH * 0.36, W * 0.56, HH * 0.6), fill=ink)
        d.ellipse((W * 0.52, HH * 0.12, W * 0.72, HH * 0.28), fill=ink)
    poster("pain", ["NO PAIN.", "GOOD."], (6.62, 1.98, C.BACK + 0.03), 0.62, 0.86, "#d9a036", "#5a1f14", -0.02, 44, arm)
    poster("wipe", ["WIPE IT", "DOWN,", "BAZ"], (12.75, 2.2, C.BACK + 0.03), 0.52, 0.5, "#e9dfc6", "#b8301c", 0.03, 48)
    _stairs()
    # A clock and a coil of rope
    lathe([(0.2, 0), (0.2, 0.05), (0.17, 0.06)], (7.72, 2.3, C.BACK + 0.0), black(), 28, (math.pi / 2, 0, 0))
    im, d = canvas(160, 160, "#f0e8d4")
    for i in range(12):
        a = i * math.tau / 12
        d.line((80 + 60 * math.cos(a), 80 + 60 * math.sin(a), 80 + 72 * math.cos(a), 80 + 72 * math.sin(a)), fill="#2b2d30", width=6)
    d.line((80, 80, 80, 28), fill="#2b2d30", width=7)
    d.line((80, 80, 44, 98), fill="#2b2d30", width=9)
    panel(0.24, 0.24, (7.72, 2.3, C.BACK + 0.066), flat("gymclock", im, 0.4))

    begin("gymfloor", "ballbin", (6.45, 0, -1.45))
    # A big mesh bin, full to the brim
    frame = gloss("#d9a036", 0.35, 0.3)
    for y in (0.05, 0.4, 0.74):
        pipe([(-0.62, y, 0.44), (0.62, y, 0.44), (0.62, y, -0.44), (-0.62, y, -0.44), (-0.62, y, 0.44)], 0.022, frame, 8)
    for i in range(11):
        x = -0.62 + i * 0.124
        rod((x, 0.05, 0.44), (x, 0.74, 0.44), 0.007, frame, 6)
    for z in (-0.3, -0.15, 0, 0.15, 0.3):
        for s in (-1, 1):
            rod((s * 0.62, 0.05, z), (s * 0.62, 0.74, z), 0.007, frame, 6)
    colors = [RED, "#3f8083", MUSTARD, "#e9dfc6", "#6f8f4a", "#c9702f"]
    r = random.Random(9)
    for j in range(4):
        for i in range(6):
            for k in range(3 if j == 3 else 1):
                pillow((0.21,) * 3, (-0.5 + i * 0.2 + r.uniform(-0.03, 0.03), 0.13 + j * 0.185 + r.uniform(-0.02, 0.03), 0.32 - k * 0.3 + r.uniform(-0.03, 0.03)), gloss(colors[(i * 2 + j * 3 + k) % 6], 0.55, 0.1), square=1, n=10)

    begin("gymfloor", "punchbag", (7.4, 0, -1.95))
    leather = printed("bagleather", _leather(), (0.7, 0.7), 0.5, 0.3)
    for a in range(4):
        t = a * math.tau / 4 + 0.5
        rod((0.2 * math.cos(t), 2.18, 0.2 * math.sin(t)), (0, 2.6, 0), 0.008, steel(), 6)
    rod((0, 2.58, 0), (0, 3.0, 0), 0.016, steel(), 8)
    lathe([(0.24, 0.28), (0.29, 0.32), (0.3, 0.7), (0.295, 1.6), (0.29, 2.1), (0.24, 2.18)], (0, 0, 0), leather, 34)
    for y in (0.62, 1.86):
        lathe([(0.303, 0), (0.303, 0.13)], (0, y, 0), gloss("#2b2d30", 0.5, 0.3), 34)
    panel(0.3, 0.24, (0.0, 1.32, 0.305), flat("bagface", _bag_face(), 0.6))

    begin("gymfloor", "treadmill", (8.9, 0, -1.5))
    grey, dark = gloss("#c7cac8", 0.3, 0.2), black()
    box((1.66, 0.15, 0.72), (0.0, 0.13, 0), grey, 0.05)
    box((1.42, 0.02, 0.5), (-0.06, 0.212, 0), rubber, 0.004)
    for i in range(9):
        box((0.012, 0.004, 0.5), (-0.7 + i * 0.16, 0.223, 0), paint("#6d7478"), 0)
    for x in (-0.79, 0.67):
        rod((x, 0.17, -0.27), (x, 0.17, 0.27), 0.05, dark, 16)
    pillow((0.36, 0.24, 0.74), (0.72, 0.24, 0), gloss(RED, 0.25, 0.15), square=0.4, n=14)
    for z in (-0.33, 0.33):
        pipe([(0.72, 0.3, z), (0.84, 1.1, z), (0.72, 1.2, z), (0.3, 1.1, z)], 0.03, steel(), 12)
    box((0.1, 0.34, 0.74), (0.83, 1.29, 0), dark, 0.03, (0, 0, 0.35))
    box((0.02, 0.2, 0.42), (0.776, 1.3, 0), glow("#ff8a4a", 1.6), 0.004, (0, 0, 0.35))

    begin("gymfloor", "treaddial", (8.1, 0, -1.9))
    # The motor it is all wired to
    box((0.3, 1.28, 0.05), (0, 0.66, -0.06), paint("#4a5358", 0.5, 0.3), 0.012)
    dial((0, 1.24, 0.0), black())
    pipe([(0.0, 0.05, 0.0), (0.12, 0.03, 0.15), (0.2, 0.05, 0.3)], 0.018, black(), 8)

    begin("gymfloor", "dumbbells", (11.1, 0, -2.0))
    for s in (-1, 1):
        prism([(-0.02, 0), (0.05, 0), (0.05, 1.0), (-0.02, 1.0)], 0.5, (s * 0.62, 0, 0), dark, 0.01)
    sizes = ((0.105, 4), (0.088, 5), (0.062, 6))
    for j, (rad, n) in enumerate(sizes):
        y = 0.2 + j * 0.34
        for z in (-0.12, 0.12):
            box((1.26, 0.035, 0.05), (0, y, z - 0.03 * j), steel(), 0.008, (0, 0, 0))
        for i in range(n):
            x = -0.5 + i * 1.0 / (n - 1)
            c = [gloss("#33373a", 0.4), gloss("#33373a", 0.4), gloss([RED, "#3f8083", MUSTARD, "#c97fa0", "#6f8f4a", "#e9dfc6"][i], 0.3)][j]
            rod((x, y + rad + 0.01, -0.13 - 0.03 * j), (x, y + rad + 0.01, 0.13 - 0.03 * j), 0.018, steel(), 8)
            for s in (-1, 1):
                rod((x, y + rad + 0.01, s * 0.08 - 0.03 * j), (x, y + rad + 0.01, s * 0.17 - 0.03 * j), rad, c, 8)

    begin("gymfloor", "chalkbowl", (13.6, 0, -1.9))
    lathe([(0.22, 0), (0.22, 0.04), (0.05, 0.08), (0.045, 0.72), (0.2, 0.8), (0.3, 0.93), (0.31, 0.96), (0.27, 0.95)], (0, 0, 0), gloss("#3a4448", 0.35, 0.3), 28)
    pillow((0.52, 0.16, 0.5), (0, 0.93, 0), paint("#f4f1ea", 0.95, 0.12), square=1, n=16, lump=0.25)
    box((0.12, 0.08, 0.1), (0.06, 1.02, 0.08), paint("#f7f5ef", 0.95), 0.02, (0.2, 0.5, 0.2))
    lathe([(0.05, 0), (0.055, 0.1), (0.05, 0.11)], (-0.12, 0.98, 0.05), gloss("#b87a2a", 0.15), 16)


def _brick():
    im, d = canvas(512, 512, "#a8988a")
    r = random.Random(11)
    for j in range(16):
        for i in range(8):
            x, y, k = i * 64 + (32 if j % 2 else 0), j * 32, r.randint(-14, 14)
            c = (168 + k, 100 + k // 2, 76 + k // 3) if r.random() > 0.14 else (196 + k, 150 + k, 122 + k)
            wrap_draw(im, lambda a, b: d.rounded_rectangle((a + 2, b + 2, a + 60, b + 28), 3, fill=c), x, y)
    return im.filter(ImageFilter.GaussianBlur(0.6))


def _leather():
    im, d = canvas(256, 256, "#a8432c")
    r = random.Random(3)
    for _ in range(1500):
        x, y = r.randint(0, 255), r.randint(0, 255)
        d.line((x, y, x + r.randint(-7, 7), y + r.randint(-3, 3)), fill=r.choice(["#93371f", "#bb543a", "#9c3c26"]), width=1)
    d.line((0, 128, 256, 128), fill="#6e2616", width=3)
    return im


def _bag_face():
    """Somebody has drawn Baz on it."""
    im, d = canvas(200, 160, "#a8432c")
    ink = "#2b1712"
    for x in (68, 132):
        d.ellipse((x - 11, 38, x + 11, 60), outline=ink, width=6)
        d.line((x - 17, 24, x + 17, 32 if x < 100 else 20), fill=ink, width=7)
    d.ellipse((86, 58, 114, 86), outline=ink, width=6)
    d.arc((44, 74, 100, 122), 190, 350, fill=ink, width=12)
    d.arc((100, 74, 156, 122), 190, 350, fill=ink, width=12)
    d.line((72, 132, 128, 132), fill=ink, width=6)
    return im


def _factory_window(x, y, w, h):
    im, d = canvas(300, 280, "#cfe4ee")
    for j in range(280):
        k = j / 280
        d.line((0, j, 300, j), fill=tuple(int(a + (b - a) * k) for a, b in zip(*C.sky_colors())))
    r = random.Random(x + origin[0])
    q = 0
    while q < 300:
        b, t = r.randint(26, 54), r.randint(70, 190)
        d.rectangle((q, t, q + b, 280), fill=r.choice(["#2b2f5c", "#353567", "#23294e"]))
        for wy in range(t + 10, 280, 18):
            for wx in range(q + 7, q + b - 6, 13):
                d.rectangle((wx, wy, wx + 5, wy + 8), fill=r.choice(["#ffcf86", "#ffb867", "#39406f", "#2d3360", "#2d3360"]))
        q += b
    panel(w, h, (x, y, 0.03), flat("factory%.1f" % (x + origin[0] + origin[1]), im.filter(ImageFilter.GaussianBlur(1.6)), 0.1, 0.9))
    C.pane(x, y, w, h)
    frame = paint("#294f4a", 0.45, 0.3)
    cols = max(2, round(w / 0.34))
    for i in range(cols + 1):
        box((0.06 if i in (0, cols) else 0.024, h + 0.06, 0.06), (x - w / 2 + w * i / cols, y, 0.05), frame, 0.006)
    for j in range(5):
        box((w + 0.06, 0.06 if j in (0, 4) else 0.024, 0.06), (x, y - h / 2 + h * j / 4, 0.05), frame, 0.006)
    box((w + 0.2, 0.05, 0.16), (x, y - h / 2 - 0.05, 0.08), paint("#d8d2c0", 0.5, 0.3), 0.012)


def _stairs():
    begin("gymfloor", "stairs")
    x0, x1, z0, z1, k = 13.3, 10.4, -1.8, -0.8, 14
    run, rise = (x1 - x0) / k, C.H / k
    tread, iron = wood(*ASH, "z"), gloss("#294f4a", 0.35, 0.3)
    for i in range(k):
        x, y = x0 + run * i, rise * (i + 1)
        box((-run + 0.05, 0.05, z1 - z0 + 0.02), (x + run / 2 + 0.01, y - 0.026, (z0 + z1) / 2), tread, 0.012)
    a = math.atan2(C.H, x1 - x0)
    for z in (z0 + 0.06, z1 - 0.02):
        box((math.hypot(C.H, x1 - x0) - 0.06, 0.2, 0.05), ((x0 + x1) / 2 + 0.05, C.H / 2 - 0.13, z), iron, 0.012, (0, 0, a))
    for i in range(0, k, 1):
        x, y = x0 + run * (i + 0.5), rise * (i + 1)
        rod((x, y - 0.05, z1), (x, y + 0.82, z1), 0.012, iron, 8)
    rod((x0 + run * 0.3, rise * 0.8 + 0.84, z1), (x0 + run * (k - 0.5), rise * k + 0.84, z1), 0.03, wood(*WALNUT), 12)


def bar():
    C.shell("bar", 14, 20, 0, wallpaper=paint("#e2b04a", 0.6, 0.18), dado=paint(CREAM), dado_print=tiled("bar", "#f0ece0", 0.5, 4, "#b9b3a2"),
            floor_mat=ASH, floor_print=tiled("barfloor", "#efe8d6", 1.1, 4, "#8e8878", "#b8503a", 0.3), dado_h=1.1, light_x=19.0)
    begin("bar")
    # Chalkboard menu
    im, d = canvas(700, 330, "#27322e")
    d.text((350, 40), "JUICE BAR", fill="#f0c63c", font_size=52, anchor="mm")
    for i, (a, b) in enumerate((("Green Regret", "4"), ("Banana Drama", "5"), ("The Triple Baz", "UNPAID"))):
        d.text((40, 108 + i * 58), a, fill="#ece8dc" if i < 2 else "#ff9a86", font_size=42)
        d.text((660, 108 + i * 58), b, fill="#ece8dc" if i < 2 else "#ff9a86", font_size=42, anchor="ra")
    d.rectangle((6, 6, 693, 323), outline="#8a5a34", width=12)
    box((1.5, 0.74, 0.04), (17.05, 2.28, C.BACK + 0.03), wood(*WALNUT), 0.012)
    panel(1.44, 0.68, (17.05, 2.28, C.BACK + 0.053), flat("juicemenu", im, 0.8))
    # Stools
    for x in (16.35, 18.3 - 0.75):
        lathe([(0.17, 0), (0.17, 0.02), (0.03, 0.05), (0.025, 0.56)], (x, 0, -1.02 - 0.08), steel(), 20)
        lathe([(0.17, 0.56), (0.19, 0.59), (0.18, 0.65), (0.0, 0.67)], (x, 0, -1.02 - 0.08), gloss(RED, 0.35), 24)
    # Climbing wall up to the terrace, holds and all
    ply = wood("#d2aa74", "#a67c48", "y")
    box((0.05, C.H + 0.8, 0.92), (14.93, (C.H + 0.8) / 2, -1.6), ply, 0.006)
    r = random.Random(6)
    for i in range(14):
        y = 0.24 + i * 0.27
        for z in (-1.44, -1.78):
            pillow((0.15, 0.1, 0.16), (14.87, y + r.uniform(-0.05, 0.05), z + r.uniform(-0.05, 0.05)), gloss([RED, "#3f8083", "#6f8f4a", "#d9702f", "#8a5296"][(i + int(z * 9)) % 5], 0.5), (r.uniform(0, 2), 0, 0), 0.8, 9, 0.3)
    # Rungs, so that it reads as a way up
    for i in range(13):
        rod((14.65, 0.22 + i * 0.29, -1.95), (14.65, 0.22 + i * 0.29, -1.25), 0.02, gloss("#d9702f", 0.4), 8)
    for z in (-1.95, -1.25):
        rod((14.65, 0, z), (14.65, C.H + 0.85, z), 0.024, gloss("#d9702f", 0.4), 10)
    # Fruit crate
    box((0.5, 0.26, 0.36), (18.45 + 0.02, 0.14, -1.5 - 0.62), wood(*ASH), 0.012)

    begin("bar", "fridge", (15.6, 0, -2.05))
    box((0.78, 1.96, 0.66), (0, 1.0, -0.06), gloss(RED, 0.2, 0.15), 0.05)
    box((0.62, 1.4, 0.02), (0, 1.14, 0.275), glow("#dcecee", 0.55), 0.01)
    for j in range(4):
        y = 0.5 + j * 0.34
        box((0.62, 0.02, 0.05), (0, y, 0.31), steel(), 0.004)
        for i in range(6):
            bottle(-0.255 + i * 0.102, y + 0.01, 0.31, ["#7fb04a", "#e08a2e", "#b0245c", "#3f8f9c", "#e8c23a"][(i + j * 2) % 5], 0.2, 0.037)
    for x in (-0.35, 0.35):
        box((0.05, 1.46, 0.05), (x, 1.14, 0.34), steel(), 0.01)
    rod((0.35, 0.95, 0.4), (0.35, 1.35, 0.4), 0.016, steel(), 8)
    panel(0.56, 0.13, (0, 1.9, 0.276), flat("coldsign", _word("COLD", CREAM, RED, (330, 80), 66), 0.4))

    begin("bar", "blender", (16.95, 0, -1.75))
    # Counter with the enormous blender
    im = planks_image()
    front = printed("barfront", im, (1.2, 0.6), 0.5, 0.2)
    box((1.05, 0.98, 0.52), (-0.02, 0.49, -0.12), front, 0.012)
    box((1.12, 0.06, 0.62), (-0.02, 1.01, -0.1), wood(*WALNUT), 0.02)
    lathe([(0.16, 0), (0.15, 0.06), (0.11, 0.17), (0.12, 0.2)], (0.05, 1.04, -0.08), gloss("#e9e4d6", 0.2), 26)
    lathe([(0.1, 0.2), (0.15, 0.5), (0.155, 0.56)], (0.05, 1.04, -0.08), gloss("#d77f9c", 0.1), 26)
    lathe([(0.157, 0.56), (0.157, 0.6), (0.06, 0.62), (0.05, 0.66), (0.0, 0.66)], (0.05, 1.04, -0.08), black(), 26)
    pipe([(0.19, 1.3, -0.08), (0.27, 1.36, -0.08), (0.27, 1.52, -0.08), (0.2, 1.57, -0.08)], 0.018, black(), 8)
    for i, (x, c) in enumerate(((-0.4, "#e08a2e"), (-0.3, "#e08a2e"), (-0.35, "#c23a26"))):
        pillow((0.1,) * 3, (x, 1.09 + (0.075 if i == 2 else 0), 0.02), gloss(c, 0.4), square=1, n=12)
    pipe([(-0.36, 1.06, -0.2), (-0.26, 1.1, -0.2), (-0.17, 1.17, -0.18)], [0.012, 0.03, 0.01], gloss("#e8c93a", 0.4), 10)

    begin("bar", "blenddial", (17.6, 0, -1.7))
    box((0.3, 0.98, 0.5), (0.02, 0.49, -0.17), front, 0.012)
    box((0.34, 0.06, 0.6), (0.02, 1.01, -0.15), wood(*WALNUT), 0.02)
    dial((0.01, 0.72, 0.11), black())

    begin("bar", "powders", (18.2, 0, -2.1))
    for y in (0.95, 1.4, 1.85):
        box((0.62, 0.035, 0.28), (0, y, -0.22), wood(*WALNUT), 0.01)
    for s in (-1, 1):
        box((0.035, 1.05, 0.28), (s * 0.31, 1.45, -0.22), wood(*WALNUT, "y"), 0.01)
    for j, y in enumerate((0.97, 1.42)):
        for i in range(3):
            c = [["#2b2d30", RED, "#3f8083"], [MUSTARD, "#2b2d30", "#8a5296"]][j][i]
            lathe([(0.085, 0), (0.09, 0.01), (0.09, 0.22), (0.075, 0.24)], (-0.19 + i * 0.19, y, -0.2), gloss(c, 0.25), 20)
            lathe([(0.08, 0.24), (0.08, 0.3), (0.0, 0.305)], (-0.19 + i * 0.19, y, -0.2), gloss("#e9dfc6", 0.4), 20)
            panel(0.12, 0.09, (-0.19 + i * 0.19, y + 0.12, -0.108), flat("tub%d%d" % (j, i), _word(["BULK", "HUGE", "WHEY", "MEGA", "BIG", "OW"][j * 3 + i], "#2b2d30", "#f0c63c", (120, 86), 40), 0.5))
    lathe([(0.05, 0), (0.09, 0.03), (0.1, 0.12), (0.02, 0.17)], (0.0, 1.87, -0.2), metal("#d2a13f", 0.2), 16)

    begin("bar", "palm", (18.85, 0, -1.75))
    lathe([(0.24, 0), (0.3, 0.36), (0.32, 0.4), (0.26, 0.4)], (0, 0, 0), gloss("#3f8083", 0.3, 0.25), 26)
    lathe([(0.27, 0.36), (0.0, 0.38)], (0, 0, 0), paint("#3a2a1c", 0.95), 18)
    r = random.Random(8)
    green = leaf("#5f8f45", "#356030")
    for i in range(6):
        a = i * 1.05
        pipe([(0.06 * math.cos(a), 0.36, 0.06 * math.sin(a)), (0.09 * math.cos(a), 1.0, 0.08 * math.sin(a)), (0.13 * math.cos(a), 1.35 + 0.1 * (i % 3), 0.1 * math.sin(a))], [0.03, 0.022, 0.014], leaf("#7a6a3a", "#5a4a26"), 8)
    for i in range(30):
        a, up = i * 2.4, 0.75 + 1.05 * (i / 30)
        out = 0.55 * r.uniform(0.75, 1.0)

        def frond(u, v, a=a, up=up, out=out):
            t = u
            wide = 0.085 * math.sin(math.pi * min(1, t * 0.92 + 0.08)) * (v - 0.5) * 2
            x = math.cos(a) * out * t - math.sin(a) * wide
            z = (math.sin(a) * out * t + math.cos(a) * wide) * 0.6
            return (x, up + 0.42 * t - 0.62 * t * t - abs(v - 0.5) * 0.05, z)
        sheet(frond, 9, 2, green, thick=0.004)


def planks_image():
    from cabin import planks
    return planks("#3f8083", 7, 8, 5)


# --- Upstairs ---------------------------------------------------------------

def spa():
    C.shell("spa", 0, 5.5, 1, wallpaper=tiled("spa", "#a9cfc8", 0.5, 8, "#dfe8e0", "#bfdcd4", 0.2), dado=paint(TEAL), dado_print=tiled("spalow", "#4f9a98", 0.5, 8, "#d5e2da", "#3f8583", 0.2),
            floor_mat=ASH, floor_print=tiled("spafloor", "#ded8c8", 0.8, 4, "#a9a392", "#cfc7b2", 0.25), dado_h=0.95, light_x=2.4)
    y0 = C.H
    begin("spa", at=(0, y0, 0))
    im = _word("RELAX", "#2f6f73", CREAM, (300, 90), 66)
    box((0.92, 0.32, 0.03), (1.95, 2.3, C.BACK + 0.03), wood(*ASH), 0.012)
    panel(0.86, 0.26, (1.95, 2.3, C.BACK + 0.047), flat("relax", im, 0.6))
    # Shelf of folded towels and a fern
    box((1.0, 0.035, 0.24), (1.95, 1.72, C.BACK + 0.13), wood(*ASH), 0.01)
    for i, c in enumerate((CREAM, "#c98a6a", "#7fa8a6")):
        for k in range(3 - i % 2):
            pillow((0.24, 0.07, 0.2), (1.62 + i * 0.27, 1.775 + k * 0.066, C.BACK + 0.13), cloth(c, None, 90), square=0.35, n=12)
    lathe([(0.06, 0), (0.08, 0.12), (0.07, 0.12)], (2.37, 1.738, C.BACK + 0.13), gloss("#d9a036", 0.4), 16)
    r = random.Random(2)
    for i in range(16):
        a = i * 2.4
        pipe([(2.37, 1.84, C.BACK + 0.13), (2.37 + 0.08 * math.cos(a), 1.98 + r.uniform(0, 0.08), C.BACK + 0.13 + 0.05 * math.sin(a)), (2.37 + 0.19 * math.cos(a), 1.9 + r.uniform(-0.1, 0.1), C.BACK + 0.15 + 0.1 * math.sin(a))], [0.008, 0.013, 0.003], leaf("#5f8f45", "#356030"), 5)

    begin("spa", "plunge", (1.85, y0, -1.55))
    # A tiled tank with a rim to climb over
    t = tiled("tank", "#3f8fa0", 0.32, 4, "#d5e2da", "#5aa6b0", 0.15)
    rim = gloss("#ece8dc", 0.2, 0.1)
    for size, at in (((1.5, 0.74, 0.1), (0, 0.37, 0.52)), ((1.5, 0.74, 0.1), (0, 0.37, -0.52)), ((0.1, 0.74, 1.1), (-0.72, 0.37, 0)), ((0.1, 0.74, 1.1), (0.72, 0.37, 0))):
        box(size, at, t, 0.01)
    for size, at in (((1.62, 0.07, 0.17), (0, 0.76, 0.52)), ((1.62, 0.07, 0.17), (0, 0.76, -0.52)), ((0.17, 0.07, 1.1), (-0.72, 0.76, 0)), ((0.17, 0.07, 1.1), (0.72, 0.76, 0))):
        box(size, at, rim, 0.03)
    n = Nodes("plungewater")
    wave = n.noise(9, 3, shift=False)
    n.bump(wave, 0.4, 0.02)
    water = n.done(n.ramp(wave, [(0.35, lin("#2f93a8")), (0.65, lin("#7fd0d6"))]), 0.06, 0, 0.7)
    sheet(lambda u, v: (-0.68 + 1.36 * u, 0.68, 0.48 - 0.96 * v), 14, 10, water)
    pipe([(0.5, 0.74, -0.5), (0.5, 1.12, -0.5), (0.5, 1.12, -0.25), (0.5, 0.86, -0.2)], 0.022, steel(), 10)
    panel(0.4, 0.17, (-0.35, 0.44, 0.573), flat("cold4", _word("4 C  BRR", CREAM, "#c23a26", (260, 110), 52), 0.4))

    begin("spa", "steam", (3.45, y0, -1.7))
    # Cedar cabin, open at the front
    cedar, slat = wood("#b9804a", "#80522b", "y"), wood("#c9925a", "#8d5c32")
    box((1.34, 2.3, 0.05), (0, 1.15, -0.62), cedar, 0.004)
    for s in (-1, 1):
        box((0.07, 2.3, 1.05), (s * 0.67, 1.15, -0.1), cedar, 0.01)
    box((1.5, 0.1, 1.2), (0, 2.32, -0.08), cedar, 0.02)
    for i in range(6):
        box((1.24, 0.035, 0.012), (0, 1.0 + i * 0.2, -0.588), slat, 0.004)
    for i in range(5):
        box((1.26, 0.04, 0.085), (0, 0.5, -0.5 + i * 0.1), slat, 0.01)
    box((1.26, 0.42, 0.03), (0, 0.25, -0.08), cedar, 0.006)
    # Hot stones in the corner and an amber lamp
    lathe([(0.13, 0.52), (0.15, 0.76), (0.13, 0.76)], (0.47, 0, -0.42), black(), 16)
    for i in range(8):
        pillow((0.1, 0.07, 0.09), (0.47 + 0.07 * math.cos(i * 2.4), 0.78 + 0.03 * (i % 3), -0.42 + 0.06 * math.sin(i * 2.4)), paint("#6f6a66", 0.9), (i, i, 0), 0.8, 8)
    pillow((0.13, 0.17, 0.09), (-0.45, 1.95, -0.54), glow("#ffb45a", 3.0), square=0.7, n=12)
    lamp((-0.2, 1.85, -0.1), 26, "#ffa85a", 0.25)
    panel(0.62, 0.17, (0, 2.32, 0.525), flat("steamsign", _word("STEAM", CREAM, "#80402a", (300, 80), 62), 0.5))

    begin("spa", "steamdial", (4.35, y0, -1.7))
    copper = metal("#b8703a", 0.3)
    lathe([(0.17, 0.1), (0.19, 0.14), (0.19, 0.86), (0.12, 0.98), (0.04, 1.0)], (0, 0, -0.2), copper, 24)
    for y in (0.22, 0.78):
        lathe([(0.196, 0), (0.196, 0.04)], (0, y, -0.2), metal("#d2a13f", 0.25), 24)
    for a in (0.7, 2.4, 4.7):
        rod((0.13 * math.cos(a), 0.12, -0.2 + 0.13 * math.sin(a)), (0.15 * math.cos(a), 0, -0.2 + 0.15 * math.sin(a)), 0.02, black(), 8)
    pipe([(0, 1.0, -0.2), (0, 1.55, -0.2), (-0.1, 1.65, -0.2), (-0.22, 1.65, -0.2)], 0.035, copper, 12)
    dial((0, 0.56, 0.02), black())

    begin("spa", "robes", (5.0, y0, -2.1))
    rod((-0.42, 1.88, 0), (0.42, 1.88, 0), 0.018, steel(), 10)
    for s in (-1, 1):
        rod((s * 0.42, 0, 0), (s * 0.42, 1.88, 0), 0.02, steel(), 10)
    for i, c in enumerate(("#f0ece0", "#a9cfc8", "#f0ece0", "#e2b0a0")):
        x = -0.28 + i * 0.185
        m = cloth(c, None, 70)
        pillow((0.25, 1.42, 0.36), (x, 1.08, 0.0), m, (0, 0.5, 0), 0.4, 18, 0.12)
        pipe([(x + 0.02, 1.68, 0.14), (x + 0.04, 1.35, 0.2), (x + 0.03, 1.02, 0.2)], [0.05, 0.06, 0.065], m, 10)
        box((0.02, 0.08, 0.02), (x, 1.84, 0), wood(*WALNUT), 0.004)


def studio():
    C.shell("studio", 5.5, 14, 1, wallpaper=paint("#e6b7a0", 0.75, 0.18), dado=paint("#e9dfc6", 0.5, 0.2), floor_mat=ASH, floor_print=floorboards("studio", "#c99a66"), dado_h=0.85, light_x=7.3)
    y0 = C.H
    begin("studio")
    C.pendant(9.6, y0 + C.H - C.SLAB)
    begin("studio", at=(0, y0, 0))
    # The mirrored wall, with a barre across it
    im, d = canvas(720, 300, "#c9d8d4")
    for j in range(300):
        k = j / 300
        d.line((0, j, 720, j), fill=(int(226 - 34 * k), int(214 - 26 * k), int(200 - 14 * k)))
    d.rectangle((0, 214, 720, 300), fill="#c79b68")
    for x in range(0, 720, 60):
        d.line((x, 214, x - 40, 300), fill="#ad8250", width=3)
    for x, w in ((90, 60), (190, 20), (430, 80), (560, 26)):
        d.polygon([(x + 110, 0), (x + 110 + w, 0), (x + w, 300), (x, 300)], fill="#e2e6dd")
    m = flat("studiomirror", im.filter(ImageFilter.GaussianBlur(7)), 0.08)
    box((3.5, 1.56, 0.03), (9.35, 1.62, C.BACK + 0.045), wood(*WALNUT), 0.012)
    panel(3.4, 1.46, (9.35, 1.62, C.BACK + 0.063), m)
    for i in range(1, 4):
        box((0.02, 1.46, 0.02), (7.65 + 0.85 * i, 1.62, C.BACK + 0.07), steel(), 0.003)
    rod((7.7, 1.1, C.BACK + 0.24), (10.35, 1.1, C.BACK + 0.24), 0.026, wood(*ASH), 12)
    for x in (7.9, 9.0, 10.15):
        rod((x, 1.1, C.BACK + 0.08), (x, 1.1, C.BACK + 0.24), 0.013, steel(), 8)

    def stretch(d, W, HH, ink):
        d.ellipse((W * 0.42, HH * 0.12, W * 0.58, HH * 0.24), fill=ink)
        d.line((W * 0.5, HH * 0.24, W * 0.5, HH * 0.46), fill=ink, width=16)
        d.line((W * 0.16, HH * 0.2, W * 0.5, HH * 0.32, W * 0.84, HH * 0.2), fill=ink, width=13)
        d.line((W * 0.14, HH * 0.62, W * 0.5, HH * 0.46, W * 0.86, HH * 0.62), fill=ink, width=14)
    poster("pearl", ["WITH PEARL", "SINCE 1962"], (12.05, 1.8, C.BACK + 0.03), 0.66, 0.86, "#7fb3ab", "#5a1f3a", 0.02, 40, stretch)
    begin("studio", at=(13.2, y0, C.BACK))
    _factory_window(0, 1.85, 0.95, 1.1)
    begin("studio", at=(0, y0, 0))
    # Railing round the stairwell
    iron = gloss("#294f4a", 0.35, 0.3)
    for i in range(16):
        rod((10.42 + i * 0.192, 0, -1.9), (10.42 + i * 0.192, 0.9, -1.9), 0.011, iron, 8)
    rod((10.4, 0.92, -1.9), (13.32, 0.92, -1.9), 0.026, wood(*WALNUT), 10)
    # Yoga mats left out, and a step box
    for x, z, a, c in ((8.55, 0.72, 0.05, "#8a5296"), (11.6, 0.75, -0.04, "#3f8083")):
        box((1.55, 0.015, 0.55), (x, 0.009, z), cloth(c, None, 60), 0.004, (0, a, 0))
        pipe([(x + 0.77, 0.045 + 0.028 * math.sin(k * 0.8) * (1 - k / 14), z - 0.27) for k in range(2)], 0.03, cloth(c, None, 60), 10)

    begin("studio", "spashelf", (6.05, y0, -2.0))
    for y in (0.2, 0.62, 1.02):
        box((0.62, 0.03, 0.4), (0, y, -0.05), gloss("#ece8dc", 0.3), 0.01)
    for sx in (-1, 1):
        for sz in (-1, 1):
            rod((sx * 0.29, 0.08, -0.05 + sz * 0.18), (sx * 0.29, 1.12, -0.05 + sz * 0.18), 0.014, metal("#d2a13f", 0.25), 8)
            pillow((0.08, 0.08, 0.04), (sx * 0.29, 0.045, -0.05 + sz * 0.18), black(), square=1, n=8)
    bottle(-0.18, 1.035, 0, "#d9a94a", 0.24, 0.045)
    bottle(-0.06, 1.035, -0.05, "#d9a94a", 0.2, 0.04)
    lathe([(0.08, 0), (0.09, 0.12), (0.08, 0.13)], (0.15, 1.035, 0), gloss("#a9cfc8", 0.15), 20)
    for i in range(5):
        pillow((0.06,) * 3, (0.15 + 0.045 * math.cos(i * 1.3), 1.18, 0.045 * math.sin(i * 1.3)), paint(["#7fd1c7", "#e2a0b4", "#f0e08a"][i % 3], 0.8), square=1, n=8)
    for i in range(3):
        pillow((0.42, 0.075, 0.28), (0, 0.675 + i * 0.07, -0.05), cloth([CREAM, "#c98a6a", CREAM][i], None, 90), square=0.35, n=12)

    begin("studio", "mats", (6.8, y0, -2.0))
    # Mats stood on end in a rack, tall enough to stand behind
    box((0.9, 0.1, 0.5), (0, 0.05, -0.05), wood(*WALNUT), 0.012)
    for i, (x, z, c, h) in enumerate(((-0.28, -0.12, "#8a5296", 1.7), (0.0, -0.14, "#3f8083", 1.82), (0.28, -0.12, "#c98a3a", 1.66), (-0.16, 0.08, "#b8503a", 1.56), (0.15, 0.08, "#6f8f4a", 1.62))):
        lathe([(0.145, 0.1), (0.15, 0.12), (0.15, h - 0.02), (0.145, h)], (x, 0, z), cloth(c, None, 60), 22)
        pipe([(x + (0.035 + 0.011 * k * 0.5) * math.cos(k * 0.7), h + 0.004, z + (0.035 + 0.011 * k * 0.5) * math.sin(k * 0.7)) for k in range(18)], 0.006, paint("#e9dfc6"), 5)
    rod((-0.44, 0.95, 0.24), (0.44, 0.95, 0.24), 0.016, steel(), 8)

    begin("studio", "belt", (8.0, y0, -1.7))
    # The wobble belt: pedestal, motor head, and a broad canvas strap
    mint = gloss("#8fc2b2", 0.25, 0.25)
    lathe([(0.42, 0), (0.43, 0.02), (0.41, 0.07), (0.1, 0.1)], (-0.05, 0, 0.05), mint, 30)
    lathe([(0.4, 0.071), (0.4, 0.078)], (-0.05, 0, 0.05), printed("rubber2", canvas(8, 8, "#33373a")[0], (1, 1), 0.9), 30)
    pipe([(-0.42, 0.06, -0.12), (-0.44, 0.7, -0.12), (-0.42, 1.12, -0.1)], [0.07, 0.06, 0.07], mint, 16)
    pillow((0.36, 0.34, 0.34), (-0.42, 1.2, -0.06), mint, square=0.55, n=18)
    lathe([(0.09, 0), (0.09, 0.03), (0.05, 0.05)], (-0.42, 1.2, 0.1), steel(), 22, (math.pi / 2, 0, 0))
    strap = cloth("#c98a5a", "#9c6538", 60)
    # The far side of the loop hangs behind him
    sheet(lambda u, v: (-0.36 + 0.68 * math.sin(math.pi * u) ** 0.7 * 0.9, 1.0 + 0.13 * v, -0.18 + 0.38 * u - 0.12 * math.sin(math.pi * u)), 26, 3, strap, thick=0.014)

    begin("studio", "beltdial", (8.8, y0, -1.7))
    lathe([(0.2, 0), (0.2, 0.03), (0.04, 0.07), (0.035, 1.02)], (0, 0, -0.05), mint, 22)
    dial((0, 1.15, 0.0), mint)


def build():
    lockers()
    gymfloor()
    bar()
    spa()
    studio()
