"""Outside of the night train: its roof, the engine in front, the carriage
behind, and the pictures of the snowy mountains that roll past."""
import math
import os
from kit import *
import common as C
from cabin import _word
from train import CREAM, MAHOGANY, STAIRS, TEAL, WALNUT, WINE, brass, veneer

RAIL = -1.0  # top of the rails
GROUND = -1.12


def livery(color, wear=0.16):
    return gloss(color, 0.3, wear)


def snow():
    import kit
    if "snow" not in kit._mats:
        n = Nodes("snow")
        soft = n.noise(3.0, 5, shift=False)
        n.bump(n.noise(60, 3, shift=False), 0.12, 0.006)
        kit._mats["snow"] = n.done(n.ramp(soft, [(0.3, lin("#dcd9ee")), (0.7, lin("#fbf6f4"))]), 0.7, spec=0.25)
    return kit._mats["snow"]


def drift(x, y, z, w, d, h, r):
    pillow((w, h, d), (x, y, z), snow(), (0, r.uniform(-0.3, 0.3), 0), 0.85, 18, 0.16)


def roof():
    begin("roof")
    r = random.Random(5)
    top, x0, x1 = 2 * C.H, -0.28, 13.98
    skin, gold = livery("#7a2a33", 0.25), brass(0.35)
    prof = [(C.FRONT + 0.2, -0.26), (C.FRONT + 0.14, -0.13), (C.FRONT - 0.1, -0.055), (C.FRONT - 0.5, -0.012), (0.6, 0.0), (C.LANE, 0.0)]
    back = [(C.LANE, 0.0), (-1.7, 0.0), (C.BACK + 0.25, -0.05), (C.BACK - 0.05, -0.12), (C.BACK - 0.2, -0.26)]
    sheet(lambda u, v: (x0 + (x1 - x0) * u, top + prof[round(v * 5)][1], prof[round(v * 5)][0]), 1, 5, skin)
    for a, b in C.back_spans(2, x0, x1):
        sheet(lambda u, v: (a + (b - a) * u, top + back[round(v * 4)][1], back[round(v * 4)][0]), 1, 4, skin)
    for _, a, b in [h for h in C.HOLES if h[0] == 2]:
        # What is behind the hatch, its rim, and the lid standing open
        sheet(lambda u, v: (a + (b - a) * u, top + back[1 + round(v * 3)][1], [-1.72, back[2][0], back[3][0], back[4][0]][round(v * 3)]), 1, 3, skin)
        for x in (a, b):
            box((0.07, 0.16, 1.06), (x, top + 0.05, (C.LANE - 1.72) / 2), gold, 0.014)
        box((b - a + 0.07, 0.16, 0.07), ((a + b) / 2, top + 0.05, -1.72), gold, 0.014)
        box((b - a, 0.9, 0.06), ((a + b) / 2, top + 0.55, -1.84), livery(TEAL), 0.03, (-0.14, 0, 0))
        box((b - a - 0.2, 0.7, 0.02), ((a + b) / 2, top + 0.55, -1.8), livery("#3f8a8e"), 0.02, (-0.14, 0, 0))
        rod((a + 0.1, top + 0.1, -1.7), (a + 0.1, top + 0.55, -1.8), 0.013, gold, 6)
        under = paint("#efe2c2", 0.6, 0.12)
        box((0.03, 0.24, 1.0), (a + 0.01, top - 0.1, (C.LANE - 1.72) / 2), under, 0)
        box((0.03, 0.24, 1.0), (b - 0.01, top - 0.1, (C.LANE - 1.72) / 2), under, 0)
    # Seams with rivets
    for i in range(9):
        x = x0 + 0.2 + i * 1.7
        if any(h[0] == 2 and h[1] - 0.1 < x < h[2] + 0.1 for h in C.HOLES):
            continue
        pipe([(x, top + h + 0.012, z) for z, h in prof + back[1:]], 0.022, skin, 6)
        for z in (1.3, 0.95, 0.5, 0.1, -0.3):
            pillow((0.035, 0.025, 0.035), (x + 0.09, top + (0.0 if z < 0.9 else -0.02), z), gold, square=1, n=6)
    # Snow that the wind has left: along the back, over the edge, round things
    for x, z, w, d, h in ((1.0, -2.1, 2.6, 0.7, 0.34), (4.4, -2.2, 3.0, 0.6, 0.26), (8.2, -2.2, 2.6, 0.7, 0.32), (10.4, -2.1, 1.8, 0.8, 0.26), (13.3, -2.1, 1.3, 0.8, 0.3),
                          (0.6, 1.2, 2.0, 0.6, 0.18), (3.2, 1.35, 1.9, 0.42, 0.16), (7.7, 1.3, 2.6, 0.5, 0.18), (12.6, 1.3, 2.4, 0.5, 0.2)):
        drift(x, top - 0.02 - (0.05 if z > 1 else 0.04), z, w, d, h, r)
    ice = gloss("#e6ecf8", 0.06, 0.02)
    for i in range(46):
        x = x0 + 0.2 + r.random() * (x1 - x0 - 0.4)
        k = r.uniform(0.07, 0.26)
        lathe([(0.0, -k), (0.012, -k * 0.6), (0.022, 0.0)], (x, top - 0.26, C.FRONT + 0.2 + r.uniform(-0.02, 0.02)), ice, 7)
    # The galley's chimney
    tin = metal("#9a8f86", 0.4)
    lathe([(0.2, 0), (0.17, 0.08), (0.12, 0.1), (0.12, 0.62), (0.15, 0.63), (0.15, 0.68)], (1.72, top, -1.75), tin, 22)
    lathe([(0.24, 0.0), (0.2, 0.05), (0.02, 0.16)], (1.72, top + 0.78, -1.75), tin, 22)
    for a in (0.3, 2.4, 4.5):
        rod((1.72 + 0.12 * math.cos(a), top + 0.66, -1.75 + 0.12 * math.sin(a)), (1.72 + 0.17 * math.cos(a), top + 0.8, -1.75 + 0.17 * math.sin(a)), 0.01, tin, 5)

    begin("roof", "snowdrift", (3.3, top, -0.95))
    for x, z, w, d, h in ((0, 0, 1.15, 0.8, 0.62), (-0.35, 0.1, 0.8, 0.6, 0.4), (0.38, 0.05, 0.75, 0.6, 0.44)):
        drift(x, 0.04, z, w, d, h, r)
    # Somebody has been here before: a paper bag, half filled
    box((0.26, 0.32, 0.18), (0.14, 0.4, 0.16), paint("#c99b62", 0.9, 0.2), 0.012, (0, -0.3, -0.1))
    pillow((0.24, 0.14, 0.17), (0.155, 0.57, 0.16), snow(), (0, -0.3, -0.1), 0.8, 12, 0.2)
    rod((-0.34, 0.12, 0.1), (-0.5, 0.86, -0.06), 0.018, wood(*WALNUT, "y"), 8)
    box((0.2, 0.26, 0.02), (-0.32, 0.16, 0.12), gloss("#c8344a", 0.3), 0.01, (0.2, 0, 0.2))

    begin("roof", "airvent", (9.2, top, -1.05))
    lathe([(0.34, 0), (0.3, 0.05), (0.2, 0.08), (0.2, 0.34), (0.22, 0.36)], (0, 0, 0), livery(TEAL), 28)
    lathe([(0.2, 0.34), (0.38, 0.36), (0.4, 0.4), (0.33, 0.5), (0.18, 0.57), (0, 0.6)], (0, 0, 0), brass(0.22), 30)
    for i in range(10):
        a = i * math.tau / 10
        box((0.02, 0.16, 0.05), (0.205 * math.sin(a), 0.2, 0.205 * math.cos(a)), brass(), 0.004, (0, a, 0))
    drift(-0.3, 0.02, -0.14, 0.7, 0.5, 0.2, r)


def carriage():
    """End walls, sills, lettering and what hangs under the floor."""
    begin("railway")
    r = random.Random(9)
    gold, wine, teal = brass(0.3), livery(WINE), livery(TEAL)
    mid, depth = (C.FRONT + C.BACK) / 2, C.FRONT - C.BACK
    iron = paint("#2e2a30", 0.6, 0.3)
    # Left end, with a glimpse of its lining
    box((0.2, 2 * C.H - 0.05, depth + 0.25), (-0.12, C.H - 0.1, mid), wine, 0.03)
    import kit
    for level, name, low in ((0, "galley_tiles", "galley_teal"), (1, "sleeper_paper", "veneer_mahogany")):
        y = level * C.H
        box((0.03, C.H - C.SLAB, depth), (0.0, y + (C.H - C.SLAB) / 2, mid), kit._mats[name], 0)
        box((0.04, 1.0, depth), (0.012, y + 0.5, mid), kit._mats[low], 0.004)
        box((0.07, 0.05, depth), (0.03, y + 1.02, mid), wood(*MAHOGANY, "z"), 0.01)
    # Right end: a way through below, glass above
    box((0.16, C.H - 0.25, C.LANE - C.BACK), (20.08, (C.H - 0.25) / 2, (C.LANE + C.BACK) / 2), kit._mats["van_boards"], 0.01)
    box((0.16, C.H - 0.25 - 2.25, C.FRONT - C.LANE), (20.08, (C.H - 0.25 + 2.25) / 2, (C.FRONT + C.LANE) / 2), kit._mats["van_boards"], 0.01)
    box((0.24, 2.25, 0.1), (20.08, 1.125, C.LANE + 0.03), wood(*MAHOGANY, "y"), 0.015)
    box((0.1, 0.9, depth), (20.04, C.H + 0.45, mid), kit._mats["veneer_walnut"], 0.01)
    box((0.16, 0.06, depth), (20.04, C.H + 0.92, mid), wood(*MAHOGANY, "z"), 0.012)
    for z, high in ((-1.9, 2.6), (-1.1, 3.05), (0.1, 3.1), (C.FRONT, 3.1)):
        rod((20.04, C.H + 0.9, z), (20.04, C.H + high, z), 0.03, gold, 8)
    # Sill, floor band and cornice in the colours of the line
    z = C.FRONT + 0.05
    box((20.4, 0.52, 0.08), (9.98, -0.25, z), wine, 0.02)
    for y in (-0.06, -0.44):
        box((20.4, 0.022, 0.02), (9.98, y, z + 0.042), gold, 0.005)
    box((20.4, 0.24, 0.08), (9.98, C.H - 0.1, z), teal, 0.02)
    for y in (C.H - 0.02, C.H - 0.18):
        box((20.4, 0.02, 0.02), (9.98, y, z + 0.042), gold, 0.005)
    im, d = canvas(1500, 90, WINE)
    d.text((750, 47), "T H E   M O U N T A I N   S L E E P E R", fill="#f0c878", font_size=62, anchor="mm")
    panel(5.0, 0.3, (9.4, -0.25, z + 0.042), flat("line_name", im, 0.4))
    for x in (6.55, 12.25):
        for k in (0.09, 0.05):
            lathe([(k, 0), (k, 0.012), (0, 0.016)], (x, -0.25, z + 0.04 + (0.01 if k < 0.09 else 0)), gold if k > 0.06 else teal, 20, (math.pi / 2, 0, 0))
    # Frame, battery boxes, steps
    box((20.2, 0.18, 2.4), (10, -0.42, 0), iron, 0)
    for x, w in ((6.2, 1.7), (9.2, 1.9), (12.4, 1.5)):
        box((w, 0.34, 0.5), (x, -0.68, 1.1), iron, 0.03)
        for k in (-0.25, 0.25):
            box((0.04, 0.36, 0.02), (x + k * w, -0.68, 1.36), gold, 0.004)
    for i in range(3):
        box((0.7, 0.04, 0.24), (19.5, -0.2 - i * 0.26, C.FRONT + 0.2 + i * 0.06), iron, 0.01)
    bogie(2.6, iron, gold)
    bogie(16.8, iron, gold)
    lamp((10, -0.3, 2.6), 10, "#ffb070", 0.4)


wheels = 0


def wheel(x, y, z, radius, spokes=8, color="#b8402f", crank=0.0):
    """Has a name of its own, so that the game can turn it."""
    global wheels
    begin("railway", "wheel%d" % wheels, (x, y, z))
    wheels += 1
    steel, red = metal("#c8c0b6", 0.25), gloss(color, 0.3, 0.2)
    hoop = lambda q: [(q * math.cos(t), q * math.sin(t), 0) for t in [math.tau * i / 40 for i in range(41)]]
    pipe(hoop(radius * 0.94), radius * 0.075 + 0.012, steel, 10)
    pipe(hoop(radius * 0.82), radius * 0.075 + 0.012, red, 10)
    for i in range(spokes):
        a = i * math.tau / spokes
        rod((0, 0, 0), (radius * 0.8 * math.cos(a), radius * 0.8 * math.sin(a), 0), radius * 0.06, red, 6)
    lathe([(radius * 0.2, -0.05), (radius * 0.2, 0.06), (radius * 0.1, 0.09), (0, 0.095)], (0, 0, 0), brass(), 20, (math.pi / 2, 0, 0))
    if crank:
        prism([(-radius * 0.62, -radius * 0.42), (-radius * 0.36, -radius * 0.62), (radius * 0.2, -radius * 0.74), (radius * 0.6, -radius * 0.42), (radius * 0.2, -radius * 0.34), (-radius * 0.2, -radius * 0.3)], 0.06, (0, 0, 0.01), red, 0.01)
        lathe([(0.07, 0), (0.07, 0.12), (0, 0.13)], (0, crank, 0.04), steel, 14, (math.pi / 2, 0, 0))


def bogie(x, iron, gold):
    for dx in (-0.78, 0.78):
        wheel(x + dx, RAIL + 0.4, 1.22, 0.4)
    begin("railway")
    prism([(-1.35, 0.1), (-1.2, -0.02), (-0.5, -0.08), (-0.35, -0.22), (0.35, -0.22), (0.5, -0.08), (1.2, -0.02), (1.35, 0.1), (1.2, 0.16), (-1.2, 0.16)], 0.08, (x, -0.55, 1.34), iron, 0.012)
    for i in range(3):
        lathe([(0.05, 0), (0.09, 0.015), (0.09, 0.035), (0.05, 0.05)], (x, -0.76 + i * 0.07, 1.42), iron, 14)
    for dx in (-0.78, 0.78):
        lathe([(0.1, 0), (0.1, 0.06), (0.05, 0.09), (0, 0.095)], (x + dx, RAIL + 0.42, 1.36), gold, 18, (math.pi / 2, 0, 0))


def engine():
    begin("railway")
    gold, wine, teal, iron = brass(0.22), livery(WINE), livery("#24595f"), gloss("#2b282d", 0.4, 0.2)
    r = random.Random(14)
    f = 1.36  # how far it stands out towards the viewer
    bellows(-0.62, 0.7)
    # Tender, heaped with coal
    box((3.7, 2.9, 2.6), (-3.0, 1.0, 0.0), wine, 0.06)
    box((3.86, 0.1, 2.76), (-3.0, 2.48, 0.0), gold, 0.03)
    box((3.8, 0.12, 2.7), (-3.0, -0.4, 0.0), iron, 0.02)
    for y0, y1, x0, x1 in ((-0.1, 2.1, -4.6, -1.4),):
        pipe([(x0, y0, f - 0.04), (x1, y0, f - 0.04), (x1, y1, f - 0.04), (x0, y1, f - 0.04), (x0, y0, f - 0.04)], 0.02, gold, 6)
    im, d = canvas(420, 300, WINE)
    d.ellipse((80, 20, 340, 280), outline="#f0c878", width=10)
    d.polygon([(120, 220), (190, 100), (225, 160), (255, 120), (305, 220)], fill="#f0c878")
    d.polygon([(190, 100), (172, 130), (190, 138), (206, 128)], fill="#fff3da")
    panel(1.4, 1.0, (-3.0, 1.0, f - 0.055), flat("crest", im, 0.4))
    coal = gloss("#26232a", 0.35, 0.3)
    for i in range(120):
        x, z = r.uniform(-4.6, -1.4), r.uniform(-1.1, 1.1)
        k = r.uniform(0.16, 0.34)
        pillow((k * 1.2, k, k), (x, 2.5 + 0.55 * (1 - (abs(x + 3.0) / 1.9) ** 2) * (1 - 0.5 * z * z) + r.uniform(-0.1, 0.05), z), coal, (r.uniform(0, 3), r.uniform(0, 3), 0), 0.45, 7, 0.4)
    for x in (-4.4, -2.0):
        pillow((1.3, 0.2, 0.8), (x, 2.62, 0.95), snow(), square=0.8, n=12, lump=0.3)
    for x in (-4.2, -3.0, -1.8):
        wheel(x, RAIL + 0.46, 1.3, 0.46, 9)
    begin("railway")
    # Cab with an arched roof and a warm window
    box((2.1, 3.5, 2.7), (-6.1, 1.35, 0.0), teal, 0.05)
    arch = [(-1.25, 0.0), (1.25, 0.0)] + [(1.25 * math.cos(a), 0.12 + 0.42 * math.sin(a)) for a in [math.pi * i / 14 for i in range(15)]]
    prism(arch, 3.0, (-6.1, 3.1, 0.0), iron, 0.02)
    pillow((2.0, 0.24, 2.6), (-6.0, 3.66, 0.0), snow(), square=0.7, n=16, lump=0.15)
    box((1.05, 1.0, 0.06), (-6.0, 2.2, f), gold, 0.03)
    box((0.92, 0.87, 0.08), (-6.0, 2.2, f), glow("#ffb458", 1.5), 0.02)
    box((0.04, 0.9, 0.1), (-6.0, 2.2, f + 0.01), gold, 0.006)
    pipe([(-7.0, 0.1, f), (-5.2, 0.1, f), (-5.2, 1.4, f), (-7.0, 1.4, f), (-7.0, 0.1, f)], 0.02, gold, 6)
    lamp((-6.0, 2.0, 2.2), 26, "#ffb060", 0.2)
    # Boiler with bands, domes, funnel, lamp
    cy, br = 1.75, 1.18
    turn = (0, 0, math.pi / 2)
    lathe([(br, 0), (br, 5.6)], (-7.0, cy, 0), teal, 48, turn)
    lathe([(br + 0.06, 0), (br + 0.06, 1.15), (br - 0.12, 1.22), (0, 1.26)], (-12.55, cy, 0), iron, 48, turn)
    for i in range(6):
        lathe([(br + 0.005, 0), (br + 0.03, 0.02), (br + 0.03, 0.1), (br + 0.005, 0.12)], (-7.1 - i * 1.05, cy, 0), gold, 48, turn)
    top = cy + br
    lathe([(0.55, -0.12), (0.46, 0.02), (0.44, 0.42), (0.36, 0.62), (0.18, 0.74), (0, 0.77)], (-8.4, top, 0), gold, 30)
    lathe([(0.5, -0.12), (0.4, 0.0), (0.38, 0.3), (0.3, 0.46), (0, 0.55)], (-10.3, top, 0), teal, 30)
    lathe([(0.46, -0.12), (0.3, 0.02), (0.26, 0.5), (0.3, 1.0), (0.46, 1.22), (0.5, 1.26), (0.5, 1.34), (0.4, 1.34)], (-13.1, top, 0), iron, 32)
    lathe([(0.51, 1.22), (0.53, 1.25), (0.53, 1.35), (0.5, 1.38)], (-13.1, top, 0), gold, 32)
    lathe([(0.24, 0), (0.24, 0.3), (0.28, 0.32), (0.28, 0.36)], (-13.7, top + 0.14, 0), gold, 24, turn)
    lathe([(0.0, 0.36), (0.22, 0.365)][::-1], (-13.7, top + 0.14, 0), glow("#ffe0a0", 5.0), 24, turn)
    rod((-7.2, top - 0.35, 1.02), (-13.0, top - 0.35, 1.02), 0.03, gold, 8)
    # Running board, cylinders, buffers and the plough
    box((7.6, 0.08, 2.8), (-10.6, 0.42, 0.0), iron, 0.02)
    box((7.6, 0.12, 0.05), (-10.6, 0.4, 1.4), gold, 0.012)
    lathe([(0.36, 0), (0.36, 1.1), (0.3, 1.14), (0, 1.15)], (-12.3, -0.28, 1.25), iron, 24, turn)
    for i in (0.05, 1.0):
        lathe([(0.37, 0), (0.39, 0.02), (0.39, 0.08), (0.37, 0.1)], (-12.3 - i, -0.28, 1.25), gold, 24, turn)
    prism([(-14.9, RAIL + 0.08), (-13.7, RAIL + 0.08), (-13.7, 0.35), (-14.1, 0.2)], 2.7, (0, 0, 0), gloss("#b8402f", 0.3, 0.2), 0.03)
    for x in (-8.0, -9.75, -11.5):
        wheel(x, RAIL + 0.78, 1.3, 0.78, 12, "#b8402f", 0.36)
    wheel(-13.25, RAIL + 0.4, 1.3, 0.4, 8)
    begin("railway", "conrod", (-9.75, RAIL + 0.78 + 0.36, 1.47))
    steel = metal("#d6cec2", 0.2)
    box((3.5, 0.1, 0.05), (0, 0, 0), steel, 0.02)
    for x in (-1.75, 0, 1.75):
        lathe([(0.11, -0.04), (0.11, 0.05), (0.05, 0.07), (0, 0.075)], (x, 0, 0), gold, 18, (math.pi / 2, 0, 0))
    begin("railway")


def bellows(x, w):
    """The folding passage between two carriages."""
    rubber = cloth("#3a3036", "#282127", 60)
    n = 7
    for i in range(n):
        k = 0.06 if i % 2 else 0.0
        box((w / n + 0.01, 2.9 - k * 2, 2.5 - k * 2), (x - w / 2 + w * (i + 0.5) / n, 1.25, -0.1), rubber, 0.03)
    box((w + 0.3, 0.1, 2.2), (x, -0.32, 0), paint("#2e2a30", 0.6, 0.3), 0.02)


def next_carriage():
    begin("railway")
    gold, wine, teal = brass(0.3), livery(WINE), livery(TEAL)
    r = random.Random(33)
    bellows(20.62, 0.86)
    x0, x1 = 21.15, 38.0
    mid, w, f = (x0 + x1) / 2, x1 - x0, C.FRONT
    box((w, 6.7, 3.95), (mid, 2.85, -0.5), wine, 0.08)
    for y0, y1, m in ((3.0, 3.24, teal), (0.35, 0.5, gold)):
        box((w + 0.02, y1 - y0, 0.06), (mid, (y0 + y1) / 2, f), m, 0.012)
    for y in (-0.44, -0.06, 2.96, 3.27, 6.1):
        box((w + 0.02, 0.022, 0.05), (mid, y, f + 0.01), gold, 0.005)
    for i in range(9):
        x = x0 + 1.15 + i * 1.85
        for level in (0, 1):
            y = 1.75 + level * 3.1
            box((1.2, 1.15, 0.07), (x, y, f), gold, 0.05)
            box((1.08, 1.03, 0.09), (x, y, f), glow(["#ffbe6a", "#ffa850", "#ffcf88"][r.randint(0, 2)], 1.25), 0.04)
            c = cloth(["#8f2c3a", "#2f7378"][level], None, 80)
            for s in (-1, 1):
                sheet(lambda u, v, x=x, y=y, s=s: (x + s * 0.42 + (u - 0.5) * 0.28, y - 0.5 + v, f + 0.055 + 0.012 * math.sin(u * 16)), 10, 2, c)
        lamp((x, 1.4, f + 1.2), 5, "#ffb060", 0.3)
    pipe([(x0 - 0.02, 6.2, f), (x1, 6.2, f)], 0.05, gold, 8)
    for x in (22.6, 25.8, 29.3):
        pillow((3.1, 0.34, 2.9), (x, 6.2, -0.4), snow(), square=0.7, n=18, lump=0.2)
    lathe([(0.3, 0), (0.2, 0.05), (0.2, 0.3), (0.38, 0.34), (0.2, 0.5), (0, 0.54)], (24.2, 6.25, -0.3), teal, 24)
    iron = paint("#2e2a30", 0.6, 0.3)
    bogie(23.4, iron, gold)
    begin("railway")
    box((w, 0.16, 2.4), (mid, -0.56, 0), iron, 0)


# --- The view ---------------------------------------------------------------

def _noise(g, nx, ny, w, h):
    """Smooth noise that repeats from left to right."""
    from scipy.ndimage import map_coordinates
    a = g.normal(size=(ny + 3, nx))
    a = np.concatenate([a, a[:, :3]], 1)
    X, Y = np.meshgrid(np.arange(w) / w * nx, np.linspace(0, ny, h))
    return map_coordinates(a, [Y, X], order=1)


def _ridges(g, w, h, nx, ny, octaves, gain=0.5):
    from scipy.ndimage import gaussian_filter
    total, amp = np.zeros((h, w)), 1.0
    for k in range(octaves):
        n = _noise(g, nx * 2 ** k, ny * 2 ** k, w, h)
        n = gaussian_filter(n, (0.18 * h / (ny * 2 ** k), 0.18 * w / (nx * 2 ** k)), mode=("nearest", "wrap"))
        n /= n.std() + 1e-6
        total += amp * (1 - np.abs(n) * 0.9)
        amp *= gain
    return total


def _range(seed, w, h, foot, high, deep, sun, shade, rock, haze, haze_to, nx=5, octaves=6, snowline=0.0, d=900):
    """A mountain range seen from the side, painted from back to front."""
    from scipy.ndimage import gaussian_filter1d
    g = np.random.default_rng(seed)
    # d rows, enough that none is taller than a dot
    land = _ridges(g, w, d, nx, 3, octaves, 0.5 if octaves < 7 else 0.54)
    land = (land - land.min()) / (land.max() - land.min())
    land = land ** 1.5
    fade = np.sin(np.linspace(0.12, 1, d) * math.pi / 2)[::-1]  # lower towards us
    land = land * (0.25 + 0.75 * fade[:, None])
    dx = (np.roll(land, -1, 1) - np.roll(land, 1, 1)) * w / nx * 0.055
    dz = np.gradient(land, axis=0) * d / 3 * 0.12
    light = np.clip((0.55 - dx * 1.0 - dz * 0.35) / np.sqrt(1 + dx * dx + dz * dz), 0, 1)
    light = np.clip((light - 0.28) / 0.5, 0, 1)
    steep = np.clip(np.hypot(dx, dz) * 0.8 - 0.85, 0, 1) * np.clip(1.15 - land * 1.1 + snowline, 0, 1)
    out = np.zeros((h, w, 4), np.float32)
    rows = np.arange(h)[:, None]
    for i in range(d):  # row 0 is furthest away
        t = i / (d - 1)
        y = foot - land[i] * high + deep * t
        near = haze + (haze_to - haze) * t
        c = np.array(shade)[None] * (1 - light[i][:, None]) + np.array(sun)[None] * light[i][:, None]
        c = c * (1 - steep[i][:, None] * 0.75) + np.array(rock)[None] * (0.55 + 0.6 * light[i][:, None]) * steep[i][:, None] * 0.75
        c = c * near + np.array((226, 150, 142))[None] * (1 - near)
        # What lies lower is painted over by the rows to come
        band = slice(max(0, int(y.min()) - 1), h if i == d - 1 else min(h, int(y.max()) + 16))
        cover = np.clip(rows[band] - y[None] + 0.5, 0, 1)[..., None].astype(np.float32)
        out[band, :, :3] = out[band, :, :3] * (1 - cover) + c[None].astype(np.float32) * cover
        out[band, :, 3:] = np.maximum(out[band, :, 3:], cover)
    return out


def _pine(d, x, y, s, r, dark, mid, cap, sun=1):
    """One small fir with snow on its branches, brighter towards the sun."""
    n = 5
    for i in range(n):
        t = i / n
        base, tip = y - s * (0.06 + 0.8 * t), y - s * min(1.0, 0.36 + 0.8 * t)
        w = s * 0.25 * (1 - t) ** 0.85 + s * 0.03
        d.polygon([(x, tip), (x - w, base + s * 0.02), (x, base)], fill=dark)
        d.polygon([(x, tip), (x + w, base + s * 0.02), (x, base)], fill=mid)
        for side, c in ((-1, cap[1]), (1, cap[0])):
            d.polygon([(x, tip), (x + side * w * 0.7, base - s * 0.05), (x, base - s * 0.11)], fill=c)


def _fir(d, x, y, s, r):
    """A tall fir, branch by branch: needles below, snow lying on top."""
    d.polygon([(x - s * 0.014, y), (x + s * 0.014, y), (x + s * 0.002, y - s * 0.95), (x - s * 0.002, y - s * 0.95)], fill=(58, 38, 52))
    tiers = 30
    for i in range(tiers):
        t = i / (tiers - 1)
        at = y - s * (0.07 + 0.9 * t)
        wide = s * (0.235 * (1 - t) ** 0.8 + 0.012) * r.uniform(0.82, 1.12)
        n = max(3, int(15 * (1 - t) + 4))
        order = [(-1 + 2 * (k + r.uniform(0.1, 0.9)) / n) for k in range(n)]
        for q in sorted(order, key=lambda v: -abs(v)):  # those pointing at us come last
            reach, drop = wide * q, s * (0.05 * (1 - t) + 0.016) * (1.15 - 0.35 * abs(q)) * r.uniform(0.8, 1.25)
            tip = (x + reach, at + drop)
            thick = s * (0.017 * (1 - t) + 0.006) * r.uniform(0.8, 1.2)
            lit = 0.5 + 0.5 * q
            k = r.uniform(-7, 7)
            c = tuple(int(a + (b - a) * lit + k) for a, b in zip((36, 34, 72), (92, 62, 82)))
            half = (x + reach * 0.55, at + drop * 0.35)
            d.polygon([(x, at - thick), half, tip, (half[0], half[1] + thick * 2.1), (x, at + thick * 1.6)], fill=c)
            for j in range(3):  # hanging twigs
                e = 0.45 + 0.25 * j
                px, py = x + reach * e, at + drop * e * 0.9
                d.polygon([(px - thick * 0.5, py), (px + thick * 0.5, py), (px + reach * 0.06, py + thick * 2.6)], fill=c)
            if r.random() < 0.9:
                snow_ = tuple(int(a + (b - a) * lit ** 0.8 + k) for a, b in zip((146, 130, 194), (255, 208, 182)))
                a0, a1 = r.uniform(0.1, 0.3), r.uniform(0.85, 1.0)
                p = lambda e: (x + reach * e, at + drop * (0.35 * e / 0.55 if e < 0.55 else 0.35 + 0.65 * (e - 0.55) / 0.45) - thick * 0.35)
                m = (a0 + a1) / 2
                d.polygon([p(a0), (p(m)[0], p(m)[1] - thick * 1.5), p(a1), (p(m)[0], p(m)[1] + thick * 0.9)], fill=snow_)


def _save(a, path, quality=82):
    im = a if isinstance(a, Image.Image) else Image.fromarray(np.clip(a * ([1, 1, 1, 255] if a.shape[2] == 4 else 1), 0, 255).astype(np.uint8))
    im.save(path, quality=quality, method=6)


def _bleed(im):
    """Colour under the see-through part, so edges do not turn dark."""
    from scipy.ndimage import distance_transform_edt
    a = np.asarray(im).copy()
    near = distance_transform_edt(a[..., 3] < 128, return_distances=False, return_indices=True)
    a[..., :3] = a[near[0], near[1], :3]
    return Image.fromarray(a)


def _motion(im, k):
    from scipy.ndimage import uniform_filter1d
    a = np.asarray(im).astype(np.float32)
    a[..., :3] *= a[..., 3:] / 255
    a = uniform_filter1d(a, k, axis=1, mode="wrap")
    a[..., :3] /= np.maximum(a[..., 3:] / 255, 1e-3)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def scenery(folder):
    r = random.Random(7)
    save = lambda name: os.path.join(folder, name + ".webp")
    # Peaks on the horizon
    far = _range(20, 2048, 512, 470, 430, 50, (255, 214, 170), (98, 80, 168), (84, 64, 122), 0.8, 0.96, octaves=8)
    _save(_bleed(Image.fromarray(np.clip(far * [1, 1, 1, 255], 0, 255).astype(np.uint8))), save("far"))
    # Wooded hills, twice as close
    k = 2
    mid = _range(41, 2048 * k, 384 * k, 330 * k, 210 * k, 70 * k, (250, 196, 178), (134, 116, 176), (110, 92, 140), 0.92, 1.0, 4, 4, -0.6, 420)
    im = Image.fromarray(np.clip(mid * [1, 1, 1, 255], 0, 255).astype(np.uint8))
    top = np.argmax(mid[..., 3] > 0.5, axis=0)
    d = ImageDraw.Draw(im)
    trees = []
    for i in range(1500):
        x = r.randrange(2048 * k)
        cluster = math.sin(x / (2048 * k) * math.tau * 3 + 1) + math.sin(x / (2048 * k) * math.tau * 7)
        if cluster < r.uniform(-1.6, 1.0):
            continue
        y = top[x] + r.random() ** 0.8 * (384 * k - top[x] - 10)
        trees.append((y, x, (13 + 26 * (y / (384 * k))) * k * r.uniform(0.7, 1.25)))
    for y, x, s in sorted(trees):
        t = y / (384 * k)
        c = lambda a, b: tuple(int(p + (q - p) * t) for p, q in zip(a, b))
        for ox in (-2048 * k, 0, 2048 * k):
            if -60 * k < x + ox < 2108 * k:
                _pine(d, x + ox, y, s, r, c((96, 78, 132), (52, 48, 92)), c((126, 92, 128), (92, 72, 104)), (c((255, 208, 180), (255, 214, 190)), c((170, 146, 196), (156, 140, 200))))
    # A village with lit windows, halfway up
    for x0 in (900, 2700):
        for i in range(9):
            x = (x0 + i * 58 + r.randint(-14, 14)) % (2048 * k)
            y = min(384 * k - 40, top[x] + 90 + r.randint(0, 90))
            w, h = r.randint(26, 38), r.randint(20, 28)
            d.rectangle((x, y - h, x + w, y), fill=(122, 74, 84))
            d.polygon([(x - 6, y - h), (x + w + 6, y - h), (x + w / 2, y - h - 20)], fill=(255, 220, 200))
            d.polygon([(x - 6, y - h), (x + w / 2, y - h - 20), (x + w / 2, y - h)], fill=(196, 172, 210))
            for q in range(2):
                d.rectangle((x + 6 + q * (w - 18), y - h + 7, x + 12 + q * (w - 18), y - h + 14), fill=(255, 206, 110))
    im = im.resize((2048, 384), Image.LANCZOS)
    _save(_bleed(im), save("mid"))
    # Tall firs beside the line, on a bank of snow; and what the wind took
    w, h = 2048, 640
    im = Image.new("RGBA", (w * k, h * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    bank = [h * k - (110 + 34 * math.sin(x / (w * k) * math.tau * 2) + 20 * math.sin(x / (w * k) * math.tau * 5 + 1)) * k for x in range(0, w * k + 1, 8)]
    spots = []
    for middle, n in ((170, 7), (520, 2), (820, 8), (1290, 3), (1620, 6), (1910, 1)):
        for i in range(n):
            spots.append(((middle + r.gauss(0, 66)) * k, r.uniform(0.55, 1.0)))
    for x, s in sorted(spots, key=lambda q: q[1]):
        y = bank[int(x % (w * k)) // 8] + 30 * k
        for ox in (-w * k, 0, w * k):
            _fir(d, x + ox, y, s * 430 * k, random.Random(int(x)))
    d.polygon([(x * 8, y) for x, y in enumerate(bank)] + [(w * k, h * k), (0, h * k)], fill=(206, 172, 204))
    for j in range(60):  # light catching the top of the bank
        t = j / 60
        d.line([(x * 8, y + j * 2) for x, y in enumerate(bank)], fill=tuple(int(a + (b - a) * t) for a, b in zip((255, 218, 196), (206, 172, 204))), width=3)
    for i in range(300):
        x, y = r.randrange(w * k), h * k - r.randint(0, 50 * k)
        d.line((x, y, x + r.randint(60, 400), y), fill=(184, 156, 200) if i % 2 else (232, 196, 204), width=r.randint(2, 6))
    im = im.resize((w, h), Image.LANCZOS)
    _save(_motion(_bleed(im), 3), save("near"))
    _track(save("track"), r)
    _tunnel(save("tunnel"), r)


def _track(path, r):
    """Seen from above: snow, ballast, sleepers and rails, 12 m by 13 m."""
    from scipy.ndimage import gaussian_filter, uniform_filter1d
    w, h = 1024, 1108  # 85 pixels a metre; top is z = -4, bottom is z = 9
    g = np.random.default_rng(3)
    n = gaussian_filter(g.normal(size=(h, w)), (14, 40), mode="wrap")
    n = n / n.std()
    a = np.array((236, 206, 214))[None, None] + n[..., None] * np.array((10, 12, 9))
    row = lambda z: (z + 4) * h / 13
    stones = g.normal(size=(h, w))
    stones = gaussian_filter(stones, 2.0, mode="wrap")
    stones /= stones.std()
    Y = np.arange(h)[:, None]
    edge = 6 * gaussian_filter(g.normal(size=w), 24, mode="wrap")[None] * 8
    bed = np.clip((Y - row(-2.4) - edge) / 26, 0, 1) * np.clip((row(2.5) + edge - Y) / 26, 0, 1)
    gravel = np.array((124, 104, 122))[None, None] + stones[..., None] * np.array((26, 22, 22))
    a = a * (1 - bed[..., None]) + gravel * bed[..., None]
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    for i in range(16):
        x = i * w / 16 + 12
        d.rectangle((x, row(-1.75), x + 26, row(1.85)), fill=(92, 60, 58))
        d.rectangle((x, row(-1.75), x + 5, row(1.85)), fill=(134, 92, 80))
    a = np.asarray(im).astype(np.float32)
    # Snow lies along the track; the speed smears it all a little
    a = uniform_filter1d(a, 15, axis=1, mode="wrap")
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    for z in (-1.2, 1.28):
        d.rectangle((0, row(z) - 9, w, row(z) + 9), fill=(82, 62, 74))
        d.rectangle((0, row(z) - 5, w, row(z) + 4), fill=(214, 182, 178))
        d.rectangle((0, row(z) - 2, w, row(z) + 1), fill=(255, 232, 206))
    _save(im, path, 80)


def _tunnel(path, r):
    """Rough stone going by, with a lamp every eight metres."""
    from scipy.ndimage import uniform_filter1d
    w, h = 1024, 1024  # 16 m by 16 m
    im, d = canvas(w, h, "#1d1a2c")
    for j in range(20):
        x = -r.randint(0, 80)
        while x < w:
            q = r.randint(60, 120)
            k = r.randint(-7, 7)
            for ox in (0, w):
                d.rounded_rectangle((x + ox + 2, j * 52 + 2, x + ox + q - 3, j * 52 + 49), 8, fill=(44 + k, 38 + k, 62 + k))
            x += q
    a = uniform_filter1d(np.asarray(im).astype(np.float32), 46, axis=1, mode="wrap")
    Y, X = np.mgrid[0:h, 0:w]
    for x in (256, 768):
        for y in (806, 604):  # one behind each row of windows
            dist = np.hypot((X - x) / 1.9, Y - y)
            a += (np.exp(-dist / 60) * 0.75)[..., None] * np.array((255, 168, 84))
            a = np.where((np.abs(X - x) < 44)[..., None] & (np.abs(Y - y) < 9)[..., None], np.array((255, 232, 180)), a)
    a *= np.linspace(0.75, 1.0, h)[:, None, None]
    _save(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), path, 78)


def backdrop(path):
    """An evening sky with the last of the sun; the land comes in front of it."""
    from scipy.ndimage import gaussian_filter, zoom
    w, h, low = 2048, 768, 560
    ys = np.arange(h)
    img = np.zeros((h, w, 3))
    stops = [(0, (44, 46, 112)), (170, (92, 76, 150)), (330, (190, 104, 140)), (440, (246, 150, 112)), (520, (255, 200, 132)), (h, (255, 216, 160))]
    for c in range(3):
        img[..., c] = np.interp(ys, [s[0] for s in stops], [s[1][c] for s in stops])[:, None]
    g = np.random.default_rng(29)
    X, Y = np.meshgrid(np.arange(w), ys)
    sx, sy = 1255, 352
    dist = np.hypot(X - sx, Y - sy)
    # Long banks of cloud, lit from below
    cloud = sum(zoom(g.normal(size=(7 * 2 ** k, 4 * 2 ** k)), (h / (7 * 2 ** k), w / (4 * 2 ** k)), order=3) / 1.8 ** k for k in range(6))
    cloud = gaussian_filter(cloud, 1.5)
    a = np.clip((cloud - 0.15) * 0.75, 0, 0.85) * np.clip((500 - ys) / 120, 0, 1)[:, None] * np.clip(ys / 120 + 0.25, 0, 1)[:, None]
    under = np.clip(cloud - np.roll(cloud, -9, 0), -0.3, 0.5)[..., None] * 1.6
    warm = np.exp(-dist / 620)[..., None]
    tone = np.array((132, 92, 156)) * (1 - warm) + np.array((255, 158, 122)) * warm + under * np.array((150, 90, 60))
    img = img * (1 - a[..., None]) + tone * a[..., None]
    halo = (np.exp(-dist / 130) * 0.9)[..., None]
    img = img * (1 - halo) + np.array((255, 214, 140)) * halo
    disc = np.clip((38 - dist) / 2, 0, 1)[..., None]
    img = img * (1 - disc) + (np.array((255, 246, 206)) * (1 - (dist / 38).clip(0, 1) ** 3)[..., None] + np.array((255, 206, 122)) * ((dist / 38).clip(0, 1) ** 3)[..., None]) * disc
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    r = random.Random(2)
    for _ in range(70):  # the first stars
        x, y, k = r.randrange(w), r.randint(0, 190), r.random()
        d.point((x, y), fill=tuple(int(p + (255 - p) * k) for p in im.getpixel((x, y))))
    im.save(path, quality=90)
    scenery(os.path.dirname(os.path.abspath(path)))


def build():
    global wheels
    wheels = 0
    roof()
    carriage()
    engine()
    next_carriage()
