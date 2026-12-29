"""Inside the night train: galley, dining car and luggage van below; sleeping
car, washroom and glass lounge above. The windows are real holes, because the
mountains behind them move. The roof and the engine are in railway.py."""
import math
import os
from kit import *
import common as C
from cabin import _word

WALNUT, MAHOGANY = ("#9a6238", "#5a3219"), ("#8a4a2c", "#4c2213")
TEAL, WINE, CREAM, GOLD, MUSTARD = "#2f6f74", "#8a2f38", "#eadcb8", "#d9a441", "#d79a35"
STAIRS = (18.0, 15.0)  # foot and top; they climb to the left
TOP = C.H - C.SLAB


def brass(rough=0.28):
    return metal("#cf9c46", rough)


def veneer(name, base, line):
    """Polished panelling with an inlaid line."""
    im, d = canvas(320, 256, base)
    r = random.Random(name)
    c = [int(base[i:i + 2], 16) for i in (1, 3, 5)]
    for x in range(0, 320, 2):
        k = int(9 * math.sin(x * 0.09 + 2 * math.sin(x * 0.021)) + r.randint(-5, 5))
        d.line((x, 0, x + r.randint(-3, 3), 256), fill=tuple(max(0, min(255, q + k)) for q in c), width=2)
    d.rectangle((0, 0, 319, 255), outline=tuple(int(q * 0.5) for q in c), width=5)
    d.rounded_rectangle((26, 26, 293, 229), 20, outline=line, width=5)
    return printed("veneer_" + name, im, (0.8, 0.9), 0.32, 0.12)


def stripes(name, a, b, gold=None):
    im, d = canvas(256, 64, a)
    for i in range(2):
        d.rectangle((i * 128 + 64, 0, i * 128 + 127, 64), fill=b)
        if gold:
            for x in (60, 124):
                d.rectangle((i * 128 + x, 0, i * 128 + x + 5, 64), fill=gold)
    return printed("stripes_" + name, im, (0.5, 0.12), 0.85, 0.12)


def parquet():
    im, d = canvas(384, 384, "#6b4021")
    r = random.Random(6)
    for i in range(4):
        for j in range(4):
            for k in range(4):
                s = r.randint(-10, 12)
                fill = (168 + s, 108 + s, 60 + s) if (i + j) % 2 else (150 + s, 92 + s, 50 + s)
                x, y = i * 96, j * 96
                box_ = (x + 1, y + k * 24 + 1, x + 94, y + k * 24 + 22) if (i + j) % 2 else (x + k * 24 + 1, y + 1, x + k * 24 + 22, y + 94)
                d.rectangle(box_, fill=fill)
    return printed("parquet", im, (1.2, 1.2), 0.38, 0.2)


def car(name, x0, x1, level, wall, low, floor, windows=(), low_h=1.0, lamps=(), end=None):
    """One room of a carriage. `windows` are (middle, width, from, to)."""
    y = level * C.H
    begin(name, "static", (0, y, 0))
    mid, w = (x0 + x1) / 2, x1 - x0
    trim, gold = wood(*MAHOGANY, "x", 0.3), brass()
    z = C.BACK - 0.05
    # The back wall, built round its windows
    x = x0
    for cx, ww, a, b in sorted(windows):
        l, r = cx - ww / 2, cx + ww / 2
        box((l - x, TOP, 0.1), ((x + l) / 2, TOP / 2, z), wall, 0)
        box((ww, a, 0.1), (cx, a / 2, z), wall, 0)
        box((ww, TOP - b, 0.1), (cx, (TOP + b) / 2, z), wall, 0)
        x = r
    box((x1 - x, TOP, 0.1), ((x + x1) / 2, TOP / 2, z), wall, 0)
    for one in windows:
        window(*one)
    box((w, low_h, 0.03), (mid, low_h / 2, C.BACK + 0.015), low, 0)
    box((w, 0.05, 0.08), (mid, low_h + 0.02, C.BACK + 0.04), trim, 0.014)
    box((w, 0.12, 0.05), (mid, 0.06, C.BACK + 0.04), trim, 0.012)
    box((w, 0.012, 0.012), (mid, low_h - 0.035, C.BACK + 0.037), gold, 0.003)
    # A cove instead of a corner under the ceiling
    cream = paint("#efe2c2", 0.6, 0.12)
    arc = [(C.BACK + 0.3 - 0.3 * math.cos(t), TOP - 0.3 + 0.3 * math.sin(t)) for t in [math.pi / 2 * i / 6 for i in range(7)]]
    sheet(lambda u, v: (x0 + w * u, arc[min(6, round(v * 6))][1], arc[min(6, round(v * 6))][0]), 1, 6, cream)
    box((w, 0.045, 0.05), (mid, TOP - 0.31, C.BACK + 0.02), trim, 0.012)
    for a, b in C.back_spans(level + 1, x0, x1):
        box((b - a, 0.02, C.LANE - C.BACK), ((a + b) / 2, TOP - 0.01, (C.LANE + C.BACK) / 2), cream, 0)
    box((w, 0.02, C.FRONT - C.LANE), (mid, TOP - 0.01, (C.FRONT + C.LANE) / 2), cream, 0)
    n = max(2, round(w / 1.4))
    for i in range(1, n):  # ribs across the ceiling
        rx = x0 + w * i / n
        if not any(lv == level + 1 and h0 - 0.1 < rx < h1 + 0.1 for lv, h0, h1 in C.HOLES):
            box((0.07, 0.05, C.FRONT - C.BACK - 0.3), (rx, TOP - 0.03, (C.FRONT + C.BACK) / 2 + 0.15), trim, 0.012)
    for a, b in C.back_spans(level, x0, x1):
        box((b - a, C.SLAB, C.LANE - C.BACK), ((a + b) / 2, -C.SLAB / 2, (C.LANE + C.BACK) / 2), floor, 0)
    box((w, C.SLAB, C.FRONT - C.LANE), (mid, -C.SLAB / 2, (C.FRONT + C.LANE) / 2), floor, 0)
    if x0 > 0:
        C.side_wall(x0, wall, low, low_h, trim)
    for lx in lamps or (mid,):
        tulip(lx, TOP, name)


def window(cx, w, a, b):
    """A carriage window: rounded corners, brass lip, a wooden frame."""
    trim, gold = wood(*MAHOGANY, "x", 0.3), brass()
    h, cy = b - a, (a + b) / 2
    z, r = C.BACK, 0.11
    for sx in (-1, 1):
        for sy in (-1, 1):
            px, py = cx + sx * w / 2, cy + sy * h / 2
            pts = [(px, py)] + [(px - sx * r + sx * r * math.sin(t), py - sy * r + sy * r * math.cos(t)) for t in [math.pi / 2 * i / 5 for i in range(6)]]
            if sx * sy < 0:
                pts = [pts[0]] + pts[1:][::-1]
            prism(pts, 0.11, (0, 0, z - 0.05), trim, 0)
    for dx, dy, sx, sy in ((0, h / 2 + 0.04, w + 0.18, 0.09), (0, -h / 2 - 0.04, w + 0.18, 0.09), (-w / 2 - 0.045, 0, 0.09, h), (w / 2 + 0.045, 0, 0.09, h)):
        box((sx, sy, 0.07), (cx + dx, cy + dy, z + 0.02), trim, 0.014)
    round_ = []
    for k, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        for i in range(5):
            t = math.pi / 2 * (k + i / 4)
            round_.append((cx + sx * (w / 2 - r) + r * math.cos(t), cy + sy * (h / 2 - r) + r * math.sin(t), z + 0.035))
    pipe(round_ + [round_[0]], 0.016, gold, 8)
    if w > 0.9:  # the bit that opens
        box((w, 0.03, 0.04), (cx, b - h * 0.27, z - 0.02), gold, 0.006)
    box((w + 0.3, 0.045, 0.17), (cx, a - 0.1, z + 0.08), trim, 0.016)
    C.pane(cx, cy, w, h)


def drapes(cx, w, a, b, mat, tie=True):
    """Velvet at both sides, gathered in the middle, on a brass rail."""
    gold = brass()
    rod((cx - w / 2 - 0.28, b + 0.1, C.BACK + 0.12), (cx + w / 2 + 0.28, b + 0.1, C.BACK + 0.12), 0.016, gold, 10)
    for s in (-1, 1):
        lathe([(0.0, -0.03), (0.032, 0), (0.0, 0.03)], (cx + s * (w / 2 + 0.29), b + 0.1, C.BACK + 0.12), gold, 12)
        edge = cx + s * (w / 2 + 0.17)

        def fold(u, v, s=s, edge=edge):
            pinch = 1 - 0.55 * math.exp(-((v - 0.36) / 0.16) ** 2) if tie else 1.0
            across = (u - 0.5) * 0.32 * pinch + (0.07 * s * (1 - pinch) / 0.55)
            return edge + across, a - 0.12 + (b - a + 0.22) * v, C.BACK + 0.1 + 0.026 * math.sin(u * math.tau * 3.2) * pinch
        sheet(fold, 26, 16, mat, thick=0.014)
        if tie:
            box((0.2, 0.045, 0.1), (edge + 0.07 * s, a - 0.12 + (b - a + 0.22) * 0.36, C.BACK + 0.1), gold, 0.015)


def tulip(x, top, name, z=-0.9):
    """A ceiling lamp with a glass shade; trains have no room for more."""
    gold = brass()
    lathe([(0.03, -0.06), (0.05, -0.04), (0.11, -0.012), (0.11, 0)], (x, top, z), gold, 22)
    rod((x, top - 0.16, z), (x, top - 0.04, z), 0.014, gold, 8)
    lathe([(0.055, -0.34), (0.13, -0.33), (0.16, -0.26), (0.13, -0.19), (0.05, -0.15)], (x, top, z), glow("#ffd592", 2.6), 26, flute=0.06, flutes=10)
    lathe([(0.02, -0.375), (0.06, -0.35), (0.06, -0.33)], (x, top, z), gold, 16)
    power, color = C.place["pendants"].get(name, C.place["pendant"])
    spot = lamp((x, top - 0.4, z + 0.1), power * 1.5, color, 0.1)
    spot.data.type = "SPOT"
    spot.data.spot_size, spot.data.spot_blend = math.radians(150), 0.75
    lamp((x, top - 0.46, z + 0.12), power * 0.2, color, 0.2)


def table_lamp(x, y, z, shade="#e8a24a", power=7, size=1.0):
    k = size
    lathe([(0.07 * k, 0), (0.07 * k, 0.012), (0.02 * k, 0.03), (0.014 * k, 0.17 * k), (0.02 * k, 0.2 * k)], (x, y, z), brass(), 18)
    lathe([(0.115 * k, 0.17 * k), (0.06 * k, 0.32 * k)], (x, y, z), glow(shade, 2.0), 22)
    lamp((x, y + 0.13 * k, z + 0.1), power, "#ffb765", 0.06)


def rack(x0, x1, y, load=()):
    """A brass luggage rack with string netting."""
    gold, string = brass(), cloth("#d8c391", "#b59a63", 40)
    for z in (C.BACK + 0.08, C.BACK + 0.52):
        rod((x0, y, z), (x1, y, z), 0.016, gold, 8)
    rod((x0, y + 0.12, C.BACK + 0.55), (x1, y + 0.12, C.BACK + 0.55), 0.012, gold, 8)
    n = max(2, round((x1 - x0) / 0.75))
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        pipe([(x, y - 0.24, C.BACK + 0.02), (x, y - 0.17, C.BACK + 0.2), (x, y - 0.03, C.BACK + 0.44), (x, y, C.BACK + 0.53), (x, y + 0.12, C.BACK + 0.55)], 0.013, gold, 8)
    for i in range(round((x1 - x0) / 0.085)):
        x = x0 + 0.085 * (i + 0.5)
        rod((x, y - 0.012, C.BACK + 0.08), (x, y - 0.012, C.BACK + 0.52), 0.005, string, 4)
    for x, w, h, c, band in load:
        case(x, y + 0.01, C.BACK + 0.3, w, h, 0.3, c, band)


def case(x, y, z, w, h, d, color, band="#5a3520", rot=(0, 0, 0), label=None):
    """A suitcase with straps, corners and a handle."""
    leather, strap, gold = paint(color, 0.5, 0.4), paint(band, 0.55, 0.3), brass(0.35)
    c, s = math.cos(rot[2]), math.sin(rot[2])
    put = lambda dx, dy, dz: (x + dx * c - dy * s, y + h / 2 + dx * s + dy * c, z + dz)
    box((w, h, d), put(0, 0, 0), leather, min(0.035, h * 0.2), rot)
    for k in (-0.3, 0.3):
        box((0.045, h + 0.012, d + 0.012), put(k * w, 0, 0), strap, 0.006, rot)
        box((0.055, 0.04, 0.012), put(k * w, h * 0.2, d / 2 + 0.01), gold, 0.004, rot)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box((0.055, 0.055, d + 0.014), put(sx * (w / 2 - 0.025), sy * (h / 2 - 0.025), 0), strap, 0.012, rot)
    box((0.13, 0.03, 0.03), put(0, h * 0.24, d / 2 + 0.022), strap, 0.012, rot)
    if label:
        panel(min(0.2, w * 0.36), min(0.14, h * 0.45), put(0.04, -h * 0.16, d / 2 + 0.004), label, rot)


def cord(room_, spot, x, y0):
    """The red handle nobody is supposed to touch."""
    begin(room_, spot, (x, y0, C.BACK + 0.06))
    gold, red = brass(0.2), gloss("#d8321f", 0.18, 0.04)
    box((0.34, 0.5, 0.03), (0, 1.78, 0), gold, 0.02)
    im, d = canvas(300, 430, "#f3e7c8")
    d.rectangle((10, 10, 289, 419), outline="#b3261a", width=10)
    d.rectangle((10, 10, 289, 98), fill="#b3261a")
    d.text((150, 54), "STOP", fill="#fff3d6", font_size=76, anchor="mm")
    for i, t in enumerate(("do not", "pull for", "fun")):
        d.text((150, 300 + i * 40), t, fill="#7a2418", font_size=38, anchor="mm")
    panel(0.28, 0.43, (0, 1.79, 0.017), flat("cord_plate_" + spot, im, 0.4))
    pipe([(0, 2.62, 0.02), (0, 2.1, 0.06), (0, 1.86, 0.08)], 0.01, cloth("#c23a26"), 8)
    lathe([(0.016, 0.06), (0.03, 0.045), (0.02, 0.0)], (0, 1.84, 0.08), gold, 14)
    pipe([(-0.085, 1.75, 0.085), (-0.08, 1.83, 0.085), (0.08, 1.83, 0.085), (0.085, 1.75, 0.085), (-0.085, 1.75, 0.085)], 0.021, red, 12)
    lathe([(0.03, 0), (0.035, 0.02), (0.02, 0.05)], (0, 2.6, 0.02), gold, 12)


def dumbwaiter(name, y0):
    begin(name, at=(0.6, y0, C.BACK))
    frame, steel = wood(*MAHOGANY), metal("#b9b4a8", 0.35)
    box((0.86, 1.14, 0.12), (0, 1.0, 0.06), frame, 0.02)
    box((0.68, 0.46, 0.03), (0, 1.27, 0.125), steel, 0.01)
    box((0.68, 0.46, 0.03), (0, 0.77, 0.14), steel, 0.01)
    for y in (0.95, 1.1):
        box((0.26, 0.03, 0.04), (0, y, 0.17), brass(), 0.01)
    for i, c in enumerate(("#e2b14a", "#5a3d22")):
        lathe([(0.0, 0.0), (0.024, 0.0), (0.024, 0.016), (0.0, 0.02)], (-0.06 + i * 0.12, 1.66, 0.02), glow(c, 2.0) if i == 0 else gloss(c), 14, (math.pi / 2, 0, 0))
    panel(0.44, 0.1, (0, 1.54, 0.124), flat("dumb%.0f" % y0, _word("FOOD ONLY", "#f3e7c8", "#6b2028", (330, 78), 54), 0.5))


# --- Below ------------------------------------------------------------------

def galley():
    tile = printed("galley_tiles", tiles("#f0e4c6", "#cdbb96", 4, 7), (0.62, 0.62), 0.2, 0.15)
    low = printed("galley_teal", tiles("#3b7d7f", "#2a5a5e", 4, 9), (0.62, 0.62), 0.2, 0.15)
    check, d = canvas(256, 256, "#e6d6b0")
    d.rectangle((0, 0, 127, 127), fill="#8a3a36")
    d.rectangle((128, 128, 255, 255), fill="#8a3a36")
    car("galley", 0, 5.2, 0, tile, low, printed("galley_floor", check, (0.7, 0.7), 0.35, 0.25), [(3.05, 1.15, 1.45, 2.3)], 0.95, (2.6,))
    steel, copper, gold = metal("#bdb8ac", 0.32), metal("#c8703a", 0.25), brass()
    dumbwaiter("galley", 0)
    begin("galley")
    # The range, black iron with brass rails, and a hood over it
    iron = gloss("#2c2a2c", 0.35, 0.3)
    box((1.3, 0.86, 0.62), (1.72, 0.45, -2.16), iron, 0.025)
    box((1.36, 0.05, 0.66), (1.72, 0.9, -2.15), steel, 0.012)
    for x in (1.42, 2.02):
        box((0.5, 0.46, 0.03), (x, 0.46, -1.84), gloss("#3a3638", 0.3, 0.3), 0.02)
        rod((x - 0.18, 0.62, -1.79), (x + 0.18, 0.62, -1.79), 0.013, gold, 8)
        box((0.3, 0.12, 0.01), (x, 0.42, -1.822), glow("#ff8a3c", 1.6), 0.004)
    rod((1.05, 0.8, -1.78), (2.39, 0.8, -1.78), 0.017, gold, 10)
    lamp((1.72, 0.45, -1.5), 5, "#ff8a40", 0.1)
    for x, r, h, m in ((1.45, 0.17, 0.26, copper), (1.98, 0.13, 0.2, steel)):
        lathe([(r * 0.95, 0), (r, 0.02), (r, h), (r + 0.012, h + 0.01), (r * 0.9, h + 0.03), (0.02, h + 0.07), (0.03, h + 0.1), (0, h + 0.11)], (x, 0.925, -2.12), m, 28)
        for s in (-1, 1):
            pipe([(x + s * r, 1.1, -2.12), (x + s * (r + 0.06), 1.11, -2.12), (x + s * (r + 0.05), 1.05, -2.12), (x + s * r, 1.04, -2.12)], 0.011, gold, 6)
    hood = [(-0.72, 0), (0.72, 0), (0.42, 0.42), (0.3, 0.72), (-0.3, 0.72), (-0.42, 0.42)]
    prism(hood, 0.5, (1.72, 2.24, -2.24), copper, 0.02)
    box((1.5, 0.05, 0.56), (1.72, 2.25, -2.22), gold, 0.014)
    # Worktop under the window, a rail of ladles and pans above
    box((2.5, 0.05, 0.62), (3.75, 0.9, -2.17), wood("#c49460", "#8a5c33"), 0.014)
    box((1.95, 0.86, 0.56), (4.05, 0.44, -2.19), paint("#2f6f74", 0.45, 0.25), 0.012)
    for i in range(4):
        x = 3.34 + i * 0.48
        box((0.43, 0.66, 0.025), (x, 0.46, -1.9), paint("#3a8084", 0.45, 0.25), 0.014)
        pillow((0.04,) * 3, (x + (0.15 if i % 2 == 0 else -0.15), 0.66, -1.875), gold, square=1, n=8)
    rod((2.35, 2.52, -2.3), (3.95, 2.52, -2.3), 0.015, gold, 8)
    for i, (x, r) in enumerate(((2.45, 0.1), (3.0, 0.12), (3.5, 0.09), (3.88, 0.13))):
        rod((x, 2.52, -2.28), (x, 2.36, -2.28), 0.008, iron, 6)
        lathe([(0.0, 0), (r, 0.004), (r * 1.05, 0.045), (r * 0.98, 0.045)], (x, 2.36 - r, -2.3), [copper, steel][i % 2], 24, (math.pi / 2, 0, 0))
    for x, h, c in ((4.62, 0.3, "#e8a24a"), (4.78, 0.22, "#c8503a")):
        lathe([(0.05, 0), (0.055, h * 0.7), (0.02, h * 0.85), (0.022, h)], (x, 0.925, -2.25), gloss(c, 0.1), 16)
    im, d = canvas(230, 280, "#2b3a34")
    for i, t in enumerate(("TODAY", "soup", "soup", "pudding", "no Baz")):
        d.text((115, 36 + i * 52), t, fill="#f0e6c8" if i < 4 else "#ff9a7a", font_size=40 if i else 46, anchor="mm")
    box((0.46, 0.56, 0.03), (4.75, 1.95, C.BACK + 0.02), wood(*WALNUT), 0.012)
    panel(0.4, 0.49, (4.75, 1.95, C.BACK + 0.037), flat("menu", im, 0.85))
    m, d = canvas(400, 130, "#d8c59a")
    for i in range(0, 400, 40):
        d.rectangle((i, 0, i + 18, 130), fill="#2f6f74")
    panel(1.9, 0.62, (2.2, 0.012, 0.0), flat("galley_mat2", m, 0.95), (-math.pi / 2, 0, 0))

    begin("galley", "spicerack", (1.65, 0, -2.15))
    box((0.98, 0.04, 0.17), (0.02, 1.5, -0.25), wood(*WALNUT), 0.01)
    box((0.98, 0.04, 0.17), (0.02, 1.82, -0.25), wood(*WALNUT), 0.01)
    for j in range(2):
        for i in range(7):
            c = ["#d8421f", "#e0a030", "#6d8a3a", "#8a4a26", "#e9dfc8", "#b8862f", "#a83a5a"][(i + j * 3) % 7]
            lathe([(0.042, 0), (0.045, 0.01), (0.045, 0.12), (0.03, 0.14)], (-0.38 + i * 0.132, 1.52 + j * 0.32, -0.25), gloss(c, 0.12), 14)
            lathe([(0.034, 0.14), (0.034, 0.17)], (-0.38 + i * 0.132, 1.52 + j * 0.32, -0.25), gold, 14)

    begin("galley", "larderbox", (2.65, 0, -2.1))
    mint = gloss("#9cc4b4", 0.22, 0.15)
    box((0.62, 1.18, 0.6), (0, 0.64, 0), mint, 0.07)
    box((0.54, 0.72, 0.04), (0, 0.82, 0.3), mint, 0.05)
    box((0.54, 0.28, 0.04), (0, 0.28, 0.3), mint, 0.05)
    for y in (0.84, 0.3):
        box((0.035, 0.18, 0.05), (0.2, y, 0.34), steel, 0.014)
    panel(0.26, 0.1, (-0.06, 1.04, 0.322), flat("cold", _word("COLD", "#2f6f74", "#e9dfc8", (220, 90), 66), 0.4))
    for x, z in ((-0.24, 0.2), (0.24, 0.2), (-0.24, -0.2), (0.24, -0.2)):
        rod((x, 0, z), (x, 0.08, z), 0.025, iron, 8)
    # Butter dish and a cabbage on top
    box((0.24, 0.02, 0.16), (-0.12, 1.24, 0.04), gloss("#f0e6d0", 0.15), 0.008)
    box((0.17, 0.07, 0.09), (-0.12, 1.28, 0.04), gloss("#f5d77a", 0.35), 0.012)
    pillow((0.2, 0.18, 0.2), (0.15, 1.31, 0.0), leaf("#9ab85c", "#64843a"), square=1, n=14, lump=0.35)

    begin("galley", "aprons", (3.7, 0, -2.05))
    for s in (-1, 1):
        rod((s * 0.5, 0, 0.12), (s * 0.5, 2.0, 0.12), 0.024, gold, 10)
        box((0.07, 0.04, 0.42), (s * 0.5, 0.02, 0.12), gold, 0.012)
    rod((-0.55, 1.98, 0.12), (0.55, 1.98, 0.12), 0.022, gold, 10)
    for i, (x, c, h) in enumerate(((-0.36, "#f3ead6", 1.5), (-0.1, "#b23a3a", 1.62), (0.16, "#f3ead6", 1.56), (0.38, "#3a8084", 1.6))):
        sheet(lambda u, v, x=x, h=h, i=i: (x + (u - 0.5) * (0.34 - 0.1 * v), 1.94 - h * (1 - v), 0.12 + 0.035 * math.sin(u * 13 + i) * (1.2 - v) + 0.02 * i), 20, 12, cloth(c), thick=0.016)
        pipe([(x - 0.08, 1.9, 0.14 + 0.02 * i), (x, 2.01, 0.14), (x + 0.08, 1.9, 0.14 + 0.02 * i)], 0.008, cloth(c), 6)

    begin("galley", "dinnerbell", (4.55, 0, -2.15))
    pipe([(0, 1.62, -0.3), (0, 1.7, -0.2), (0, 1.66, -0.02), (0, 1.6, 0)], 0.018, gold, 10)
    lathe([(0.15, 0), (0.145, 0.02), (0.1, 0.09), (0.085, 0.18), (0.04, 0.23), (0, 0.24)], (0, 1.36, 0), metal("#e0ac48", 0.16), 28)
    pillow((0.05,) * 3, (0, 1.35, 0), gold, square=1, n=10)
    pipe([(0, 1.35, 0), (0.01, 1.22, 0), (0, 1.12, 0)], 0.012, cloth("#b23a3a"), 8)
    pillow((0.05, 0.09, 0.05), (0, 1.09, 0), cloth("#b23a3a"), square=0.9, n=10)


def dining_chair(x, z, mat, turn=1):
    leg, gold = wood(*MAHOGANY, "y"), brass()
    for dx in (-0.19, 0.19):
        for dz in (-0.18, 0.18):
            rod((x + dx, 0, z + dz), (x + dx, 0.44, z + dz), 0.022, leg, 8)
    pillow((0.48, 0.14, 0.46), (x, 0.48, z), mat, square=0.3, n=16)
    b = x - turn * 0.21
    pillow((0.1, 0.56, 0.44), (b, 0.82, z), mat, (0, 0, turn * 0.1), 0.35, 16)
    for dz in (-0.21, 0.21):
        rod((b, 0.44, z + dz), (b - turn * 0.06, 1.12, z + dz), 0.02, leg, 8)
        pillow((0.045,) * 3, (b - turn * 0.06, 1.14, z + dz), gold, square=1, n=8)


def white_cloth(w, d, h, at, drop, mat, n=44):
    """A table cloth: flat on top, hanging in folds."""
    x, y, z = at

    def fall(u, v):
        a = (1 - u) * math.tau # so that the front faces out
        k = max(0.0, v - 0.35) / 0.65
        ca, sa = math.cos(a), math.sin(a)
        sq = lambda c: math.copysign(abs(c) ** 0.45, c)
        r = min(1.0, v / 0.35)
        wave = 1 + 0.05 * k * math.sin(a * 11)
        return x - sq(ca) * w / 2 * r * (1 + 0.09 * k) * wave, y + h - drop * k, z + sq(sa) * d / 2 * r * (1 + 0.12 * k) * wave
    sheet(fall, n * 2, 12, mat)


def line_poster():
    """What the railway thinks of itself, in four colours."""
    import railway
    from PIL import ImageFont
    im, d = canvas(440, 450, "#f4b46a")
    for y in range(330):  # an evening sky
        t = y / 330
        d.line((0, y, 440, y), fill=tuple(int(a + (b - a) * t) for a, b in zip((196, 78, 92), (255, 208, 130))))
    d.ellipse((268, 62, 352, 146), fill="#fff0c4")
    hills = railway._range(5, 440, 260, 236, 210, 26, (255, 236, 214), (92, 88, 160), (74, 62, 118), 1.0, 1.0, nx=3, octaves=6, d=420)
    layer = Image.fromarray(np.clip(hills * [1, 1, 1, 255], 0, 255).astype(np.uint8))
    im.paste(layer, (0, 84), layer)
    d.polygon([(0, 300), (150, 286), (300, 300), (440, 284), (440, 450), (0, 450)], fill="#f6e9da")
    r = random.Random(3)
    for i in range(16):
        x, s = r.choice((r.randint(-10, 120), r.randint(330, 450))), r.randint(46, 92)
        railway._pine(d, x, 318 + r.randint(-6, 8), s, r, (26, 52, 66), (40, 78, 88), ((255, 244, 232), (206, 206, 232)))
    # The train itself, coming round the bend
    d.rounded_rectangle((96, 300, 356, 342), 5, fill="#8a2030")
    d.rectangle((96, 318, 356, 322), fill="#e3b04a")
    for i in range(9):
        for y in (305, 326):
            d.rectangle((106 + i * 28, y, 122 + i * 28, y + 9), fill="#ffd98c")
    d.rounded_rectangle((30, 312, 94, 342), 8, fill="#20505c")
    d.rectangle((40, 296, 50, 314), fill="#20505c")
    for i in range(14):
        d.ellipse((34 + i * 25, 336, 48 + i * 25, 350), fill="#3a2430")
    for i in range(7):
        k = 9 + i * 4
        d.ellipse((46 + i * 26 - k, 284 - i * 7 - k, 46 + i * 26 + k, 284 - i * 7 + k), fill="#fff3e4")
    font = lambda px: ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fonts", "Fredoka.ttf"), px)
    d.rectangle((0, 362, 440, 450), fill="#8a2030")
    d.rectangle((0, 362, 440, 367), fill="#e3b04a")
    d.text((220, 394), "The Mountain Sleeper", fill="#ffe9c0", font=font(36), anchor="mm")
    d.text((220, 428), "wake up somewhere else", fill="#f0bf76", font=font(24), anchor="mm")
    return im


def diner():
    wall = printed("diner_paper", damask("#a8433c", "#b9544a"), (0.55, 0.82), 0.8, 0.12)
    wins = [(8.35, 1.5, 1.2, 2.25), (10.2, 1.3, 1.2, 2.25), (11.9, 1.2, 1.2, 2.25)]
    car("diner", 5.2, 13.4, 0, wall, veneer("walnut", "#7d4a2a", "#d8a04a"), parquet(), wins, 1.0, (7.0, 10.9))
    begin("diner")
    gold, white = brass(), cloth("#f4ecda", "#ded2b8")
    teal = cloth("#2f7378", "#1f555c", 120)
    for cx, w, a, b in wins:
        drapes(cx, w, a, b, teal)
    # A runner down the aisle
    panel(7.4, 1.0, (9.3, 0.01, 0.15), flat("diner_runner", rug_image(900, 130, "#7b2a34", "#2f6f74", "#d8a04a", "#ecdcb4"), 0.95), (-math.pi / 2, 0, 0))
    # The line's own poster behind the cake, and wall lamps between the windows
    box((0.98, 1.0, 0.04), (6.95, 1.75, C.BACK + 0.03), gold, 0.03)
    panel(0.88, 0.9, (6.95, 1.75, C.BACK + 0.056), flat("line_poster", line_poster(), 0.35))
    for x in (7.55, 9.35, 11.08, 12.75):
        lathe([(0.05, 0), (0.05, 0.02), (0.02, 0.03)], (x, 1.98, C.BACK + 0.01), gold, 14, (math.pi / 2, 0, 0))
        pipe([(x, 1.98, C.BACK + 0.02), (x, 1.93, C.BACK + 0.12), (x, 1.99, C.BACK + 0.15)], 0.012, gold, 8)
        lathe([(0.065, 0), (0.035, 0.12)], (x, 1.99, C.BACK + 0.15), glow("#ffbe68", 2.6), 16)
        lamp((x, 2.0, C.BACK + 0.32), 6, "#ffb45e", 0.06)
    cord("diner", "cord_diner", 5.9, 0)

    begin("diner", "wedcake", (6.95, 0, -1.55))
    white_cloth(0.98, 0.8, 0.62, (0, 0, 0), 0.54, white)
    ice, pink = gloss("#fbf3e6", 0.4, 0.05), gloss("#e8909e", 0.35, 0.05)
    y = 0.63
    lathe([(0.4, 0), (0.41, 0.012), (0.4, 0.024)], (0, y, 0), metal("#d9cfc0", 0.2), 36)
    y += 0.024
    for r, h in ((0.34, 0.2), (0.255, 0.18), (0.175, 0.16), (0.1, 0.13)):
        lathe([(r, 0), (r, h - 0.02), (r - 0.02, h), (0, h)], (0, y, 0), ice, 40)
        n = round(r * 46)
        for i in range(n):
            a = i * math.tau / n
            pillow((0.045, 0.04, 0.045), (r * math.cos(a), y + 0.015, r * math.sin(a)), ice, square=1, n=7)
            if i % 2 == 0:
                q, e = i * math.tau / n, (i + 2) * math.tau / n
                pipe([((r + 0.006) * math.cos(q + (e - q) * t / 4), y + h - 0.02 - 0.045 * math.sin(math.pi * t / 4), (r + 0.006) * math.sin(q + (e - q) * t / 4)) for t in range(5)], 0.008, pink, 5)
        for i in range(3):
            a = 0.7 + i * 2.2 + r * 9
            pillow((0.06, 0.045, 0.06), ((r - 0.045) * math.cos(a), y + h + 0.012, (r - 0.045) * math.sin(a)), gloss(["#c8344a", "#e8909e", "#d8a04a"][i], 0.4), square=1, n=9, lump=0.3)
        y += h
    for x, c in ((-0.03, "#26262c"), (0.032, "#fbf6ec")):
        lathe([(0.024, 0), (0.014, 0.07), (0.0, 0.08)], (x, y, 0), cloth(c), 12)
        pillow((0.032,) * 3, (x, y + 0.09, 0), paint("#e2ab84"), square=1, n=8)

    begin("diner", "supper", (8.35, 0, -1.6))
    plush = cloth("#9c2f3c", "#741f2c", 110)
    white_cloth(0.96, 0.74, 0.76, (0, 0, -0.32), 0.3, white)
    lathe([(0.2, 0), (0.18, 0.03), (0.04, 0.08), (0.035, 0.72)], (0, 0, -0.32), wood(*MAHOGANY, "y"), 18)
    dining_chair(0.02 - 0.82, -0.3, plush, 1)
    dining_chair(0.02 + 0.82, -0.3, plush, -1)
    table_lamp(0.0, 0.77, -0.52, "#ffb050", 8, 1.0)
    lathe([(0.1, 0), (0.17, 0.05), (0.2, 0.13), (0.205, 0.14), (0.18, 0.14)], (-0.18, 0.765, -0.2), gloss("#f0e6d0", 0.12), 28)
    lathe([(0.17, 0.115), (0.0, 0.118)][::-1], (-0.18, 0.765, -0.2), gloss("#d8662a", 0.12), 28)
    for x, z in ((0.2, -0.16), (0.3, -0.42)):
        lathe([(0.032, 0), (0.006, 0.01), (0.006, 0.09), (0.035, 0.12), (0.032, 0.18)], (x, 0.765, z), gloss("#e6d8c4", 0.05), 14)
    pillow((0.12, 0.08, 0.09), (0.14, 0.8, -0.26), paint("#c98a48", 0.8), square=0.8, n=10, lump=0.2)

    begin("diner", "tablecloth", (10.1, 0, -1.7))
    # The long buffet; the cloth reaches the floor
    white_cloth(1.36, 0.72, 0.84, (0, 0, 0), 0.82, white, 60)
    for i in range(6):
        sheet(lambda u, v, i=i: (-0.62 + i * 0.208 + 0.208 * u, 0.74 - 0.09 * math.sin(math.pi * u) - 0.05 * (1 - v), 0.43), 8, 2, cloth("#2f7378"), thick=0.012)
    for x, k in ((-0.42, 1), (0.42, 0.8)):
        lathe([(0.2 * k, 0), (0.2 * k, 0.015), (0.03, 0.03), (0.025, 0.14), (0.16 * k, 0.16), (0.16 * k, 0.172)], (x, 0.85, -0.02), metal("#d9cfc0", 0.2), 26)
        for i in range(9):
            a = i * math.tau / 7
            q = 0.09 * k if i < 7 else 0.02
            pillow((0.075,) * 3, (x + q * math.cos(a), 1.05 + (0.05 if i > 6 else 0), -0.02 + q * math.sin(a)), gloss(["#c8344a", "#e0a030", "#8aa040"][i % 3], 0.25), square=1, n=9)
    lathe([(0.0, 0), (0.2, 0.0), (0.19, 0.09), (0.1, 0.17), (0.0, 0.19)], (0, 0.86, 0.06), metal("#d9cfc0", 0.1), 28)
    pillow((0.04,) * 3, (0, 1.07, 0.06), gold, square=1, n=8)

    begin("diner", "trolley", (11.35, 0, -1.35))
    for y in (0.3, 0.82):
        box((0.86, 0.03, 0.5), (0, y, 0), wood(*WALNUT), 0.01)
        for z in (-0.25, 0.25):
            rod((-0.43, y + 0.07, z), (0.43, y + 0.07, z), 0.011, gold, 8)
    for x in (-0.42, 0.42):
        for z in (-0.24, 0.24):
            rod((x, 0.1, z), (x, 0.98, z), 0.016, gold, 8)
            lathe([(0.07, -0.014), (0.085, 0), (0.07, 0.014)], (x, 0.09, z + (0.03 if z > 0 else -0.03)), gloss("#2c2a2c", 0.3), 18, (math.pi / 2, 0, 0))
    pipe([(0.43, 0.96, -0.24), (0.54, 1.02, -0.24), (0.54, 1.02, 0.24), (0.43, 0.96, 0.24)], 0.016, gold, 10)
    # Trifle, jelly, eclairs
    lathe([(0.09, 0), (0.12, 0.1), (0.135, 0.17)], (-0.24, 0.84, 0.02), gloss("#c8344a", 0.08), 24)
    lathe([(0.136, 0.17), (0.12, 0.215), (0.05, 0.25), (0, 0.27)], (-0.24, 0.84, 0.02), gloss("#f8edd4", 0.4), 24, flute=0.05, flutes=9)
    pillow((0.05,) * 3, (-0.24, 1.12, 0.02), gloss("#d8241f", 0.1), square=1, n=9)
    lathe([(0.12, 0), (0.115, 0.03), (0.085, 0.13), (0.05, 0.15), (0, 0.155)], (0.08, 0.84, 0.04), gloss("#e8892c", 0.05), 24, flute=0.12, flutes=8)
    for i in range(4):
        pillow((0.08, 0.055, 0.2), (0.24 + (i % 2) * 0.1, 0.87 + (i // 2) * 0.05, 0.02), gloss("#6b3a1e", 0.25), square=0.9, n=10)
    for i in range(5):
        lathe([(0.1, 0), (0.1, 0.012)], (-0.2, 0.32 + i * 0.016, 0), gloss("#f0e6d0", 0.12), 20)
    lathe([(0.0, 0), (0.17, 0.0), (0.17, 0.1), (0.0, 0.1)], (0.2, 0.32, 0.02), paint("#7a4522", 0.6), 26)

    begin("diner", "sideboard", (12.65, 0, -2.1))
    C.drawers(0.98, 0.92, 0.5, (0, 0, 0), wood(*MAHOGANY), 2, gold, 2, 0.12)
    for i, (x, c) in enumerate(((-0.34, "#b81f43"), (-0.21, "#b81f43"), (-0.08, "#e0a030"))):
        lathe([(0.055, 0), (0.058, 0.01), (0.058, 0.11), (0.045, 0.13)], (x, 0.925, 0.04), gloss(c, 0.08), 18)
        lathe([(0.062, 0.125), (0.06, 0.15), (0.0, 0.16)], (x, 0.925, 0.04), printed("jam_lid", plaid("#e9dfc8", "#c8503a", "#c8503a"), (0.05, 0.05), 0.9), 18)
    lathe([(0.1, 0), (0.12, 0.02), (0.13, 0.11), (0.09, 0.2), (0.04, 0.22), (0.02, 0.25), (0, 0.26)], (0.24, 0.925, 0), metal("#d9cfc0", 0.12), 26)
    pipe([(0.35, 1.0, 0), (0.44, 1.06, 0), (0.46, 1.12, 0)], [0.025, 0.018, 0.014], metal("#d9cfc0", 0.12), 10)


def _tag(text, base="#ead9a8", ink="#3a2418"):
    return flat("tag_" + text, _word(text, ink, base, (200, 140), 60), 0.7)


def baggage():
    im, d = canvas(384, 256, "#8d5e38")
    r = random.Random(8)
    for j in range(4):
        k = r.randint(-12, 12)
        d.rectangle((0, j * 64, 384, j * 64 + 60), fill=(150 + k, 102 + k, 62 + k))
        d.rectangle((0, j * 64 + 60, 384, j * 64 + 63), fill=(62, 38, 22))
        for _ in range(7):
            y = j * 64 + r.randint(4, 56)
            d.line((r.randint(0, 200), y, r.randint(200, 384), y), fill=(136 + k, 90 + k, 54 + k), width=2)
    wall = printed("van_boards", im, (1.8, 0.86), 0.7, 0.3)
    car("baggage", 13.4, 20, 0, wall, wall, printed("van_floor", im, (1.6, 0.8), 0.6, 0.35), [(18.95, 0.6, 1.4, 2.1)], 0.9, (17.4,))
    gold = brass()
    begin("baggage")
    rack(13.6, 14.95, 2.02, ((13.92, 0.46, 0.27, "#2f6f74", "#caa04a"), (14.52, 0.56, 0.32, "#b5503a", "#5a3520")))
    case(14.1, 2.32, C.BACK + 0.28, 0.38, 0.2, 0.28, "#d8a04a", "#7a4a26", (0, 0, 0.05))
    # Trunks and hat boxes piled by the far wall
    case(18.37, 0, -2.18, 0.7, 0.42, 0.42, "#7a4a2c", "#c89a4a")
    lathe([(0.2, 0), (0.2, 0.2), (0.215, 0.2), (0.215, 0.27), (0, 0.28)], (18.32, 0.43, -2.18), printed("hatbox", floral("#e9d3c0", "#c8505a", "#e8b04a", "#4f7a5a"), (0.3, 0.3), 0.7), 28)
    begin("baggage", "stairs")
    x0, x1 = STAIRS
    z0, z1, n = -1.8, -0.8, 14
    run, rise = (x1 - x0) / n, C.H / n
    tread, riser = wood(*MAHOGANY, "z"), paint("#e6d3a8", 0.45, 0.25)
    for i in range(n):
        x, y = x0 + run * i, rise * (i + 1)
        box((0.02, rise, z1 - z0), (x - 0.01, y - rise / 2, (z0 + z1) / 2), riser, 0)
        box((-run + 0.045, 0.035, z1 - z0 + 0.04), (x + run / 2 + 0.02, y - 0.018, (z0 + z1) / 2 + 0.02), tread, 0.008)
        box((-run + 0.02, 0.01, 0.56), (x + run / 2 + 0.01, y + 0.003, (z0 + z1) / 2), cloth("#8a2f38"), 0)
        rod((x - 0.005, y - rise + 0.015, z0 + 0.2), (x - 0.005, y - rise + 0.015, z1 - 0.2), 0.009, gold, 6)
    side = [(x1, C.H - 0.04), (x1, 0), (x0, 0)]
    for i in range(n):
        side += [(x0 + run * i, rise * (i + 1) - 0.04), (x0 + run * (i + 1), rise * (i + 1) - 0.04)]
    prism(side[:-1], 0.05, (0, 0, z1 - 0.03), veneer("stair", "#2f6a6e", "#d8a04a"), 0)
    for i in range(0, n - 3):
        rod((x0 + run * (i + 0.5), rise * (i + 1), z1 - 0.04), (x0 + run * (i + 0.5), rise * (i + 1) + 0.78, z1 - 0.04), 0.012, gold, 8)
    rod((x0 + run * 0.1, rise * 0.6 + 0.82, z1 - 0.04), (x0 + run * (n - 3.2), rise * (n - 2.7) + 0.82, z1 - 0.04), 0.034, wood(*MAHOGANY), 12)
    lathe([(0.055, 0), (0.05, 0.4), (0.055, 1.08), (0.075, 1.1), (0.075, 1.14), (0.04, 1.17), (0.055, 1.22), (0, 1.28)], (x0 + 0.02, 0, z1 - 0.04), gold, 16)
    begin("baggage", "mailbags", (15.6, 0, -0.79))
    C.door(0.72, 1.74, (0, 0.02, 0.01), wood(*WALNUT, "y"), gold, 1, 2)
    panel(0.4, 0.15, (0, 1.42, 0.04), flat("mail", _word("MAIL", "#f3e7c8", "#8a2f38", (260, 100), 72), 0.5))
    box((0.3, 0.045, 0.03), (0, 1.12, 0.035), gold, 0.008)
    canvas_ = cloth("#cdb98c", "#a8925f", 60)
    pillow((0.42, 0.5, 0.36), (-0.56, 0.24, 0.12), canvas_, (0, 0, 0.12), 0.6, 18, 0.25)
    lathe([(0.05, 0), (0.09, 0.09)], (-0.6, 0.47, 0.12), canvas_, 14)

    begin("baggage", "shoeshine", (13.85, 0, -2.05))
    box((0.5, 0.3, 0.36), (0, 0.17, 0), wood(*WALNUT), 0.015)
    box((0.54, 0.035, 0.4), (0, 0.33, 0), wood(*WALNUT), 0.01)
    prism([(-0.12, 0), (0.12, 0), (0.05, 0.12), (-0.05, 0.12)], 0.1, (0.0, 0.35, 0), wood(*WALNUT), 0.008)
    C.shoe((0.0, 0.46, 0.0), gloss("#4a2418", 0.12, 0.05), 0.3, 1.0)
    for x, c in ((-0.17, "#1f1d20"), (0.18, "#7a3a20")):
        lathe([(0.05, 0), (0.052, 0.035), (0.0, 0.04)], (x, 0.35, 0.09), gloss(c, 0.2), 18)
    panel(0.3, 0.12, (0, 0.18, 0.183), flat("shine", _word("SHINE", "#f3d48a", "#5a3219", (260, 100), 66), 0.5))
    # The luggage net, folded over a hook
    string = cloth("#d8b878", "#a8854a", 40)
    for i in range(6):
        pipe([(-0.24 + i * 0.05, 1.42, -0.36), (-0.27 + i * 0.06, 1.1, -0.33), (-0.2 + i * 0.045, 0.82, -0.32)], 0.011, string, 6)
    for i in range(5):
        pipe([(-0.27 + 0.01 * i, 1.3 - i * 0.1, -0.32), (-0.1, 1.27 - i * 0.1, -0.31), (0.06 - 0.01 * i, 1.3 - i * 0.1, -0.32)], 0.01, string, 6)
    pipe([(-0.12, 1.5, -0.42), (-0.12, 1.45, -0.34), (-0.12, 1.5, -0.3)], 0.014, gold, 8)

    begin("baggage", "yourcase", (14.55, 0, -1.75))
    box((0.78, 0.4, 0.4), (0, 0.2, -0.05), wood(*WALNUT), 0.012)
    tan = paint("#c48a3f", 0.45, 0.3)
    box((0.74, 0.17, 0.42), (0, 0.49, 0), tan, 0.03)
    box((0.74, 0.42, 0.1), (0, 0.76, -0.25), tan, 0.03, (-0.18, 0, 0))
    box((0.66, 0.34, 0.03), (0, 0.76, -0.19), printed("case_lining", plaid("#2f6f74", "#24565c", "#e9d6a0"), (0.2, 0.2), 0.9), 0.01, (-0.18, 0, 0))
    for i, (x, z, c) in enumerate(((-0.2, 0.05, "#e9dfc8"), (0.05, -0.02, "#c8503a"), (0.24, 0.08, "#3a8084"), (-0.02, 0.12, "#e0a030"))):
        pillow((0.27, 0.13, 0.2), (x, 0.6, z), cloth(c), (0, i, 0.1), 0.6, 12, 0.3)
    sheet(lambda u, v: (0.2 + 0.12 * u, 0.62 - 0.34 * (1 - v), 0.22 + 0.03 * math.sin(v * 5)), 6, 8, printed("sock", stripes_image("#e9dfc8", "#c8344a"), (0.1, 0.1), 0.95), thick=0.02)
    panel(0.24, 0.15, (-0.2, 0.49, 0.214), _tag("YOU"), (0, 0, 0.06))

    cord("baggage", "cord_van", 18.55, 0)

    begin("baggage", "nextcar", (19.5, 0, -1.2))
    # A sliding door, pushed open, and a sign over the way through
    leafm = veneer("door", "#7d4a2a", "#d8a04a")
    box((0.86, 2.2, 0.05), (-0.02, 1.1, -1.18), leafm, 0.012)
    box((0.5, 0.62, 0.06), (-0.02, 1.52, -1.17), glow("#ffb868", 1.1), 0.03)
    pipe([(-0.27, 1.21, -1.13), (0.23, 1.21, -1.13), (0.23, 1.83, -1.13), (-0.27, 1.83, -1.13), (-0.27, 1.21, -1.13)], 0.018, gold, 8)
    box((0.04, 0.34, 0.05), (0.3, 1.0, -1.13), gold, 0.014)
    rod((-0.5, 2.26, -1.15), (0.46, 2.26, -1.15), 0.022, gold, 10)
    im, d = canvas(520, 170, "#1f5a5e")
    d.rounded_rectangle((8, 8, 511, 161), 24, outline="#e8c070", width=8)
    d.text((215, 85), "NEXT CAR", fill="#ffedc4", font_size=70, anchor="mm")
    d.polygon([(410, 60), (450, 60), (450, 36), (496, 85), (450, 134), (450, 110), (410, 110)], fill="#ffc65a")
    box((0.96, 0.33, 0.05), (-0.04, 2.6, -1.1), gold, 0.02)
    panel(0.9, 0.29, (-0.04, 2.6, -1.073), flat("next_sign", im, 0.4, 0.35))


def stripes_image(a, b):
    im, d = canvas(64, 64, a)
    d.rectangle((0, 0, 64, 31), fill=b)
    return im


# --- Above ------------------------------------------------------------------

def sleeper():
    wall = printed("sleeper_paper", damask("#d9b268", "#e4c280"), (0.5, 0.75), 0.8, 0.12)
    carpet = printed("sleeper_carpet", damask("#2c5a66", "#3a6f79"), (0.42, 0.62), 0.95, 0.15)
    wins = [(1.75, 0.8, 1.3, 2.2), (3.8, 1.5, 1.45, 2.25)]
    car("sleeper", 0, 7, 1, wall, veneer("mahogany", "#7c3f28", "#d8a04a"), carpet, wins, 1.0, (2.75,))
    y0 = C.H
    gold = brass()
    dumbwaiter("sleeper", y0)
    begin("sleeper", at=(0, y0, 0))
    wine = cloth("#8f2c3a", "#6b1e2b", 120)
    drapes(*wins[0], wine)
    drapes(*wins[1], wine)
    rack(2.55, 5.0, 2.44, ())
    pillow((0.62, 0.2, 0.36), (3.2, 2.56, C.BACK + 0.3), cloth("#d8c39a"), square=0.5, n=14, lump=0.2)
    lathe([(0.17, 0), (0.17, 0.17), (0.18, 0.17), (0.18, 0.22), (0, 0.225)], (4.5, 2.46, C.BACK + 0.3), kit_print("hatbox2", floral("#cfe0d6", "#d8707a", "#e8b04a", "#4f7a5a"), 0.3), 26)
    C.shoe((4.55, 0, -0.78), gloss("#8a4a2a", 0.3), 0.5)
    C.shoe((4.8, 0, -0.72), gloss("#8a4a2a", 0.3), 0.15)
    ladder(6.35, 1)

    begin("sleeper", "linen", (1.65, y0, -1.5))
    # A wicker basket on wheels, heaped with sheets
    weave = kit_print("wicker", _wicker(), 0.16)
    lathe([(0.42, 0.1), (0.47, 0.14), (0.52, 0.55), (0.55, 0.58), (0.55, 0.62), (0.5, 0.62), (0.46, 0.3)], (0, 0, 0), weave, 36, squash=0.72)
    for x in (-0.3, 0.3):
        for z in (-0.18, 0.2):
            lathe([(0.045, -0.02), (0.055, 0), (0.045, 0.02)], (x, 0.055, z), gloss("#2c2a2c", 0.3), 14, (math.pi / 2, 0, 0))
    for i, (x, y, z, c) in enumerate(((-0.2, 0.62, 0.05, "#f6efe0"), (0.2, 0.62, 0.0, "#f6efe0"), (0.0, 0.7, -0.05, "#e9dcc4"), (0.05, 0.64, 0.16, "#f6efe0"), (-0.05, 0.76, 0.02, "#cfe0dc"))):
        pillow((0.5, 0.22, 0.4), (x, y, z), cloth(c), (0, i * 1.1, 0.1), 0.7, 18, 0.35)
    sheet(lambda u, v: (-0.36 + 0.3 * u, 0.64 - 0.34 * (1 - v), 0.42 + 0.03 * math.sin(u * 12)), 14, 8, cloth("#f6efe0"), thick=0.02)

    begin("sleeper", "berth", (3.75, y0, -1.7))
    frame, up = wood(*MAHOGANY), wood(*MAHOGANY, "y")
    box((2.3, 0.34, 1.06), (0, 0.27, 0), frame, 0.02)
    for x in (-0.58, 0.58):
        box((0.98, 0.2, 0.03), (x, 0.27, 0.535), veneer("mahogany", "#7c3f28", "#d8a04a"), 0.012)
        pillow((0.05,) * 3, (x, 0.29, 0.565), gold, square=1, n=8)
    for s, h in ((-1, 1.02), (1, 0.8)):
        box((0.07, h, 1.1), (s * 1.17, h / 2, 0), up, 0.03)
        rod((s * 1.17, h + 0.02, -0.52), (s * 1.17, h + 0.02, 0.52), 0.03, gold, 10)
    pillow((2.24, 0.26, 1.02), (0, 0.53, 0), cloth("#efe5cf", "#d8cbae"), square=0.14, n=18)
    for i, (x, y) in enumerate(((-0.86, 0.72), (-0.76, 0.8))):
        pillow((0.42, 0.2, 0.72), (x, y, 0.0), cloth("#f6efe0", "#ddd2ba"), (0, 0, 0.35 + 0.2 * i), 0.5, 18, 0.06, 0.25)
    quilt = printed("berth_quilt", _quilt(), (0.62, 0.62), 0.95, 0.12)

    def spread(u, v):
        t = (v - 0.5) * 1.66
        z = max(-0.52, min(0.52, -t))
        over = max(0.0, abs(t) - 0.52)
        return (-0.42 + 1.54 * u, 0.665 + 0.024 * math.sin(u * 10 + v * 8) + 0.02 * math.sin(v * 21) - over * 0.95, z + math.copysign(0.05 + over * 0.06, -t) if over else z)
    sheet(spread, 28, 28, quilt, thick=0.03)
    sheet(lambda u, v: (-0.56 + 0.2 * u, 0.68 + 0.03 * math.sin(math.pi * u) - max(0.0, abs((v - 0.5) * 1.6) - 0.52) * 0.95, max(-0.55, min(0.55, -(v - 0.5) * 1.6))), 6, 24, cloth("#f6efe0"), thick=0.03)
    # Reading lamp on the wall
    pipe([(-0.98, 1.24, -0.78), (-0.98, 1.3, -0.62), (-0.9, 1.26, -0.52)], 0.013, gold, 8)
    lathe([(0.075, -0.07), (0.03, 0.03)], (-0.88, 1.25, -0.5), glow("#ffb050", 2.4), 16, (0.3, 0, 0.3))
    lamp((-0.86, 1.12, -0.42), 5, "#ffb45e", 0.05)

    begin("sleeper", "robecloset", (5.45, y0, -2.05))
    box((0.96, 2.18, 0.66), (0, 1.11, 0), up, 0.014)
    box((1.04, 0.08, 0.74), (0, 2.22, 0), frame, 0.02)
    for s in (-1, 1):
        C.door(0.45, 1.98, (s * 0.232, 0.08, 0.335), veneer("closet", "#8a4a2c", "#d8a04a"), gold, -s, 2)
    box((0.3, 0.44, 0.02), (-0.232, 1.55, 0.37), gloss("#cdb6a4", 0.04, 0.02), 0.012)


def _quilt():
    im, d = canvas(320, 320, "#2f6f74")
    for i in range(4):
        for j in range(4):
            x, y = i * 80, j * 80
            c = ["#c8503a", "#e0b04a", "#ead9b0", "#2f6f74"][(i + 2 * j) % 4]
            d.polygon([(x + 40, y + 4), (x + 76, y + 40), (x + 40, y + 76), (x + 4, y + 40)], fill=c)
            d.polygon([(x + 40, y + 22), (x + 58, y + 40), (x + 40, y + 58), (x + 22, y + 40)], fill="#f3e7c8" if (i + j) % 2 else "#8a2f38")
    return im


def _wicker():
    im, d = canvas(128, 128, "#8a5e30")
    for i in range(4):
        for j in range(8):
            x, y = i * 32 + (16 if j % 2 else 0), j * 16
            wrap_draw(im, lambda a, b: d.rounded_rectangle((a + 1, b + 1, a + 29, b + 13), 6, fill="#c8955a"), x, y)
    return im


def kit_print(name, im, size):
    return printed(name, im, (size, size), 0.8, 0.2)


def ladder(x, level):
    """Brass rungs up to a hatch."""
    import kit
    gold = brass(0.35)
    y = level * C.H
    begin(kit.room, at=(x, y, 0))
    for s in (-1, 1):
        rod((s * 0.22, 0, -1.3), (s * 0.22, C.H + 0.55, -1.3), 0.024, gold, 10)
    for i in range(11):
        rod((-0.22, 0.25 + i * 0.29, -1.3), (0.22, 0.25 + i * 0.29, -1.3), 0.018, gold, 8)


def washroom():
    wall = printed("wash_tiles", tiles("#e9e2cc", "#c2b894", 4, 6), (0.56, 0.56), 0.15, 0.1)
    low = printed("wash_wine", tiles("#93404a", "#6b2a34", 4, 8), (0.56, 0.56), 0.15, 0.1)
    car("washroom", 7, 11.4, 1, wall, low, printed("wash_floor", _hex(), (0.5, 0.5), 0.3, 0.15), [(7.52, 0.6, 1.35, 2.2)], 1.05, (8.9,))
    y0 = C.H
    begin("washroom", at=(0, y0, 0))
    gold, china = brass(), gloss("#f3ecdc", 0.1, 0.06)
    for i, c in enumerate(("#8a2f38", "#ead9b0", "#8a2f38")):
        lathe([(0.55 - i * 0.14, 0), (0.56 - i * 0.14, 0.012 + 0.002 * i), (0.5 - i * 0.14, 0.014 + 0.002 * i)], (8.3, 0.002, -0.4), cloth(c, None, 60), 40, squash=0.6)
    cord("washroom", "cord_wash", 10.7, y0)
    begin("washroom", "basin", (8.25, y0, -2.1))
    box((1.0, 0.74, 0.5), (0, 0.4, -0.05), veneer("wash", "#7c3f28", "#d8a04a"), 0.015)
    box((1.08, 0.05, 0.58), (0, 0.8, -0.03), gloss("#efe3d0", 0.08, 0.2), 0.014)
    lathe([(0.12, 0.0), (0.24, 0.04), (0.27, 0.1), (0.275, 0.115), (0.245, 0.11), (0.18, 0.04), (0.0, 0.02)], (0, 0.79, 0.02), china, 32, squash=0.8)
    pipe([(0, 0.83, -0.22), (0, 1.06, -0.22), (0, 1.1, -0.14), (0, 1.04, -0.08)], 0.018, gold, 10)
    for s in (-1, 1):
        lathe([(0.022, 0), (0.022, 0.05), (0.04, 0.06), (0.04, 0.075), (0, 0.08)], (s * 0.13, 0.83, -0.2), gold, 14)
    # An oval mirror with bulbs round it
    lathe([(0.0, 0), (0.4, 0.0), (0.42, 0.02), (0.38, 0.045), (0.34, 0.04)], (0, 1.75, -0.38), gold, 40, (math.pi / 2, 0, 0))
    lathe([(0.35, 0.0), (0.0, 0.001)], (0, 1.75, -0.335), gloss("#cfd6cc", 0.03, 0.02), 40, (math.pi / 2, 0, 0))
    for i in range(7):
        a = math.pi * i / 6
        pillow((0.07,) * 3, (0.46 * math.cos(a), 1.75 + 0.46 * math.sin(a), -0.33), glow("#ffe0a0", 3.0), square=1, n=10)
    lamp((0, 2.15, 0.15), 14, "#ffd59a", 0.2)
    lathe([(0.04, 0), (0.045, 0.1)], (0.36, 0.83, 0.02), gloss("#3a8084", 0.15), 16)
    for a, c in ((0.25, "#d8421f"), (-0.2, "#e9dfc8")):
        rod((0.36, 0.86, 0.02), (0.36 + 0.13 * math.sin(a), 1.04, 0.02), 0.009, gloss(c, 0.2), 6)
    pillow((0.13, 0.05, 0.09), (-0.38, 0.86, 0.06), gloss("#e8909e", 0.3), square=0.7, n=10)

    begin("washroom", "showerstall", (9.6, y0, -1.8))
    pipe([(-0.52, 2.2, -0.62), (-0.52, 2.2, 0.2), (-0.44, 2.2, 0.32), (0.44, 2.2, 0.32), (0.52, 2.2, 0.2), (0.52, 2.2, -0.62)], 0.018, gold, 10)
    im, d = canvas(256, 256, "#f0e2c0")
    r = random.Random(4)
    for i in range(4):
        for j in range(4):  # little fish, all going the same way
            x, y = i * 64 + (32 if j % 2 else 0), j * 64 + 32
            c = ["#c8503a", "#2f7378", "#e0a030"][(i + j) % 3]
            wrap_draw(im, lambda a, b: (d.ellipse((a - 16, b - 9, a + 12, b + 9), fill=c), d.polygon([(a + 8, b), (a + 24, b - 10), (a + 24, b + 10)], fill=c)), x, y)
    m = printed("curtain_fish", im, (0.62, 0.62), 0.8)
    sheet(lambda u, v: ((u - 0.5) * 1.02, 0.12 + 2.05 * v, 0.32 + 0.045 * math.sin(u * math.tau * 6) * (1.15 - 0.4 * v)), 70, 12, m, thick=0.012)
    box((1.08, 0.13, 0.98), (0, 0.065, -0.14), china, 0.03)
    for i in range(9):
        lathe([(0.02, 0), (0.027, 0.01), (0.02, 0.02)], (-0.46 + i * 0.115, 2.19, 0.32), gold, 10, (0, 0, math.pi / 2))


def _hex():
    im, d = canvas(208, 240, "#b9a988")
    for j in range(5):
        for i in range(5):
            x, y = i * 52 + (26 if j % 2 else 0), j * 60
            c = "#2f6f74" if (i + j * 2) % 4 == 0 and j % 2 == 0 else "#f0e6d0"
            wrap_draw(im, lambda a, b: d.polygon([(a + 24 * math.sin(k * math.pi / 3), b + 24 * 1.2 * math.cos(k * math.pi / 3)) for k in range(6)], fill=c), x, y)
    return im


def wing_chair(mat, turn=0.0):
    dark, gold = wood(*MAHOGANY, "y"), brass()
    pillow((0.92, 0.36, 0.84), (0, 0.32, 0), mat, square=0.18, n=20)
    pillow((0.88, 1.06, 0.26), (0, 0.84, -0.36), mat, (-0.13, 0, 0), 0.3, 24, 0.02)
    pillow((0.62, 0.2, 0.64), (0, 0.52, 0.08), mat, square=0.35, n=20, lump=0.05)
    for s in (-1, 1):
        pillow((0.2, 0.6, 0.36), (s * 0.42, 1.0, -0.18), mat, (0, s * -0.25, 0), 0.5, 16)
        pillow((0.23, 0.4, 0.8), (s * 0.42, 0.46, 0.02), mat, square=0.28, n=16)
        pillow((0.27, 0.2, 0.84), (s * 0.43, 0.68, 0.03), mat, square=0.65, n=16)
        for z in (-0.32, 0.34):
            lathe([(0.02, 0), (0.042, 0.06), (0.036, 0.15)], (s * 0.36, 0, z), dark, 12)
    for i in range(3):
        for j in range(3):
            pillow((0.035, 0.035, 0.02), (-0.2 + 0.2 * i, 0.82 + 0.2 * j, -0.225 - 0.026 * j), gold, square=1, n=7)


def lounge():
    """Mostly glass: the best view on the train."""
    wall = printed("lounge_paper", damask("#2c6469", "#3a777b"), (0.5, 0.75), 0.8, 0.1)
    wins = [(12.75, 1.5, 1.2, 2.35)]
    x0, x1, x2, y0 = 11.4, 14.0, 20.0, C.H
    trim, gold = wood(*MAHOGANY, "x", 0.3), brass()
    low, floor = veneer("walnut", "#7d4a2a", "#d8a04a"), parquet()
    car("lounge", x0, x1, 1, wall, low, floor, wins, 1.0, (13.2,))
    drapes(*wins[0], cloth("#c8862f", "#a0661f", 120))
    # From here on the wall and the ceiling are windows between brass ribs
    begin("lounge", at=(0, y0, 0))
    for a, b in C.back_spans(1, x1, x2):
        box((b - a, C.SLAB, C.LANE - C.BACK), ((a + b) / 2, -C.SLAB / 2, (C.LANE + C.BACK) / 2), floor, 0)
    box((x2 - x1, C.SLAB, C.FRONT - C.LANE), ((x1 + x2) / 2, -C.SLAB / 2, (C.FRONT + C.LANE) / 2), floor, 0)
    box((x2 - x1, 0.86, 0.1), ((x1 + x2) / 2, 0.43, C.BACK - 0.05), low, 0)
    box((x2 - x1, 0.06, 0.2), ((x1 + x2) / 2, 0.88, C.BACK + 0.02), trim, 0.016)
    box((x2 - x1, 0.012, 0.012), ((x1 + x2) / 2, 0.8, C.BACK + 0.007), gold, 0.003)
    # The glass curves up from the back and over: ribs, and two long bars
    arc = lambda t: (C.BACK + 1.75 * (1 - math.cos(t)) * 0.92, 0.9 + (TOP + 0.12 - 0.9) * math.sin(t))
    ts = [math.pi / 2 * i / 14 for i in range(15)]
    n = 6
    for i in range(n + 1):
        x = x1 + 0.04 + (x2 - x1 - 0.1) * i / n
        r = 0.05 if i in (0, n) else 0.032
        pipe([(x, arc(t)[1], arc(t)[0]) for t in ts] + [(x, TOP + 0.12, C.FRONT)], r, gold if i not in (0, n) else trim, 10)
    for t in (0.45, 0.95, 1.35):
        z, y = arc(t)
        rod((x1, y, z), (x2, y, z), 0.02, gold, 8)
    box((x2 - x1, 0.16, 0.1), ((x1 + x2) / 2, TOP + 0.12, C.FRONT), trim, 0.03)
    for i in range(1, 12):  # small lamps along the front arch
        x = x1 + (x2 - x1) * i / 12
        pillow((0.06, 0.08, 0.06), (x, TOP, C.FRONT - 0.02), glow("#ffd48a", 2.4), square=1, n=8)
    for x in (15.6, 17.2, 18.9):
        lamp((x, TOP - 0.15, 0.4), 34, "#ffc27c", 0.25)
    area((17, 2.9 + y0, -4.6), (17, 0.6 + y0, 0.2), 320, (5.6, 2.2), "#ffae7c")
    # Banister round the stairwell, and the wall behind it
    box((3.04, 0.24, 0.08), (16.5, -0.1, C.BACK - 0.02), low, 0)
    for i in range(15):
        rod((15.08 + i * 0.205, 0, -2.36), (15.08 + i * 0.205, 0.72, -2.36), 0.012, gold, 8)
    box((3.0, 0.045, 0.07), (16.5, 0.74, -2.36), trim, 0.015)
    panel(3.0, 1.1, (13.75, 0.01, 0.1), flat("lounge_rug_pic", rug_image(700, 260, "#8a2f38", "#24565c", "#d8a04a", "#ecdcb4"), 0.95), (-math.pi / 2, 0, 0))
    panel(1.8, 1.0, (18.9, 0.01, 0.1), flat("lounge_rug2", rug_image(460, 260, "#24565c", "#8a2f38", "#d8a04a", "#ecdcb4"), 0.95), (-math.pi / 2, 0, 0))
    import kit
    kit.room = "lounge"
    ladder(12.1, 1)

    begin("lounge", "knitting", (12.75, y0, -1.6))
    lathe([(0.2, 0), (0.24, 0.02), (0.3, 0.3), (0.32, 0.32), (0.3, 0.34), (0.26, 0.2)], (0, 0, 0), kit_print("wicker", _wicker(), 0.16), 28, squash=0.8)
    for x, y, z, c in ((-0.12, 0.36, 0.05, "#d9853b"), (0.11, 0.38, 0.03, "#8a2f38"), (0.0, 0.4, -0.08, "#3a8084"), (0.02, 0.45, 0.06, "#d9853b")):
        pillow((0.2,) * 3, (x, y, z), cloth(c, None, 40), square=1, n=14)
        for i in range(4):
            a = i * 0.8
            pipe([(x + 0.1 * math.cos(t) * math.cos(a), y + 0.1 * math.sin(t), z + 0.1 * math.cos(t) * math.sin(a)) for t in [math.tau * k / 14 for k in range(15)]], 0.007, cloth(c, None, 40), 5)
    for a in (0.5, -0.4):
        rod((0.02, 0.42, 0), (0.02 + 0.34 * math.sin(a), 0.42 + 0.34 * math.cos(a), 0.05), 0.009, gloss("#e8d6a8", 0.3), 6)

    begin("lounge", "wingchair", (13.6, y0, -1.6))
    wing_chair(cloth("#c8862f", "#a4691f", 90))
    pillow((0.34, 0.34, 0.13), (0.18, 0.78, -0.12), kit_print("cushion_f", floral("#2c5a66", "#e8909e", "#e8b04a", "#8ab08a"), 0.26), (-0.3, 0, 0.35), 0.55, 14, 0.08, 0.3)

    begin("lounge", "fern", (14.6, y0, -1.9))
    lathe([(0.17, 0), (0.24, 0.03), (0.29, 0.34), (0.31, 0.36), (0.31, 0.4), (0.26, 0.4)], (0, 0, 0), gloss("#c8503a", 0.25, 0.2), 28, flute=0.03, flutes=16)
    frond = [leaf("#5f9148", "#35602f"), leaf("#7aa652", "#477a37")]
    r = random.Random(21)
    for i in range(34):
        a, h, out = r.uniform(0, math.tau), r.uniform(0.9, 1.75), r.uniform(0.25, 0.62)
        spine = [(out * math.cos(a) * (t ** 1.5), 0.38 + (h - 0.38) * math.sin(t * 1.9) / math.sin(1.9), out * 0.7 * math.sin(a) * (t ** 1.5)) for t in [k / 11 for k in range(12)]]
        pipe(spine, [0.01 * (1 - k / 13) for k in range(12)], frond[i % 2], 4)
        for k in range(2, 12):
            p, q = spine[k], spine[k - 1]
            wide = 0.15 * math.sin(math.pi * k / 12.5)
            dx, dz = -math.sin(a), math.cos(a)
            for s in (-1, 1):
                mesh([p, (q[0], q[1] - 0.012, q[2]), ((p[0] + q[0]) / 2 + s * dx * wide, p[1] - 0.05, (p[2] + q[2]) / 2 + s * dz * wide)], [(0, 1, 2) if s > 0 else (0, 2, 1)], frond[i % 2], closed=False)

    begin("lounge", "writingdesk", (18.5, y0, -2.0))
    top = wood(*MAHOGANY)
    box((0.98, 0.05, 0.52), (0, 0.76, 0), top, 0.014)
    box((0.92, 0.12, 0.46), (0, 0.68, 0), top, 0.01)
    for s in (-1, 1):
        for z in (-0.2, 0.2):
            lathe([(0.018, 0), (0.028, 0.3), (0.034, 0.62)], (s * 0.43, 0, z), wood(*MAHOGANY, "y"), 12)
        pillow((0.035,) * 3, (s * 0.2, 0.68, 0.24), gold, square=1, n=8)
    box((0.6, 0.006, 0.36), (0, 0.79, 0.04), cloth("#2f6f74"), 0.002)
    panel(0.26, 0.19, (-0.06, 0.797, 0.06), flat("letter", _letter(), 0.8), (-math.pi / 2, 0, 0))
    lathe([(0.045, 0), (0.05, 0.05), (0.025, 0.06), (0.028, 0.075)], (0.2, 0.787, 0.02), gloss("#4a1f86", 0.08), 18)
    pipe([(0.21, 0.83, 0.02), (0.27, 0.98, 0.0), (0.36, 1.1, -0.02)], [0.004, 0.016, 0.004], cloth("#f3ead6"), 6)
    lathe([(0.12, 0), (0.13, 0.02), (0.15, 0.06)], (-0.34, 0.787, -0.06), metal("#d9cfc0", 0.15), 22)
    for i in range(4):
        pillow((0.1, 0.08, 0.08), (-0.34 + 0.05 * math.cos(i * 1.6), 0.86 + 0.03 * (i % 2), -0.06 + 0.05 * math.sin(i * 1.6)), gloss("#f4d13d", 0.35), (0, i, 0), 0.95, 10)
    table_lamp(0.38, 0.787, -0.14, "#ffb050", 6, 0.9)

    begin("lounge", "stargazer", (19.35, y0, -1.45))
    for a in (0.5, 2.6, 4.7):
        rod((0, 1.05, 0), (0.33 * math.cos(a), 0, 0.33 * math.sin(a)), 0.022, wood(*MAHOGANY, "y"), 8)
    lathe([(0.06, 1.0), (0.06, 1.1)], (0, 0, 0), gold, 16)
    a, b = (-0.36, 1.2, 0.1), (0.36, 1.46, -0.16)
    at = lambda t: tuple(p + (q - p) * t for p, q in zip(a, b))
    pipe([a, at(0.2), at(0.21), at(0.55), at(0.56), b], [0.035, 0.035, 0.052, 0.052, 0.072, 0.075], metal("#d8a13c", 0.16), 20)
    for t, q in ((0.2, 0.062), (0.55, 0.08), (0.97, 0.086)):
        pipe([at(t), at(t + 0.04)], q, wood(*MAHOGANY), 20)


def _letter():
    im, d = canvas(280, 200, "#f6ecd2")
    r = random.Random(1)
    for i in range(7):
        d.line((24, 40 + i * 20, r.randint(170, 250), 40 + i * 20), fill="#5a3a86", width=4)
    return im


def build():
    galley()
    diner()
    baggage()
    sleeper()
    washroom()
    lounge()
