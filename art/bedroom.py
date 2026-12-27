"""Bedroom, x 6 to 13 upstairs. It used to be yours."""
import math
from kit import *
import common as C

W = ("#8a5430", "#4c2a15")


def build():
    C.shell("bedroom", 6, 13, 1,
            wallpaper=printed("wp_bedroom", floral("#64798a", "#d9c6a0", "#b5703a", "#465a52"), (0.62, 0.62), 0.85),
            dado=paint("#cbbd98", 0.5, 0.3), floor_mat=("#a87040", "#6a3f1f"))
    y0 = C.H
    brass = metal("#b98d45")
    begin("bedroom", at=(0, y0, 0))
    C.picture((8.0, 2.18, 0), 0.5, 0.62, 41)
    poster, d = canvas(210, 290, "#d8b25a")
    d.ellipse((38, 60, 172, 194), fill="#a33b28")
    d.polygon([(105, 80), (150, 180), (60, 180)], fill="#efe2bf")
    for i, t in enumerate(("MOON", "PIZZA")):
        d.text((26, 200 + i * 38), t, fill="#3a2418", font_size=42)
    panel(0.52, 0.72, (11.0, 2.1, C.BACK + 0.012), flat("poster", poster, 0.8), (0, 0, -0.03))
    # Oval braided rug
    for i in range(8):
        k = 1 - i / 8.5
        lathe([(1.0 * k, 0), (1.0 * k + 0.02, 0.012), (1.0 * k, 0.022 + i * 0.0004)], (9.7, 0.002, 0.05), cloth(["#8e3f2e", "#c9a35a", "#3f5560", "#d8c9a4"][i % 4], None, 60), 48, squash=0.5)
    C.shoe((8.75, 0.02, -0.35), cloth("#c77d86", "#a55f69"), 0.5)
    C.shoe((9.02, 0.02, -0.28), cloth("#c77d86", "#a55f69"), -0.9)
    # Heap of Baz's laundry
    for x, z, s, c in ((11.05, -1.9, 0.55, "#5b6f86"), (11.2, -1.72, 0.42, "#a8452f"), (10.98, -1.65, 0.36, "#c9b98f")):
        pillow((s, s * 0.45, s * 0.8), (x, s * 0.17, z), cloth(c), (0, x * 5, 0), 0.7, 18, 0.55)

    # Night table and lamp
    C.drawers(0.42, 0.56, 0.38, (7.98, 0, -2.2), wood(*W), 2, brass, 1, 0.12)
    lathe([(0.07, 0), (0.075, 0.015), (0.05, 0.05), (0.075, 0.11), (0.03, 0.2), (0.012, 0.23), (0.012, 0.26)], (7.98, 0.56, -2.22), gloss("#4d7a74", 0.15), 22)
    lathe([(0.15, 0.24), (0.085, 0.42)], (7.98, 0.56, -2.22), glow("#ffcf8d", 1.6), 24)
    lamp((7.98, 0.78, -2.05), 13, "#ffb870", 0.08)
    lamp((7.98, 1.12, -2.15), 6, "#ffb870", 0.08)

    begin("bedroom", at=(9.65, y0, C.BACK))
    C.window(0, 1.92, 0.95, 1.0)
    rod((-0.72, 2.58, 0.22), (0.72, 2.58, 0.22), 0.016, brass)
    lace = cloth("#dccfab", "#c4b48a", 120)
    for s in (-1, 1):
        def drape(u, v, s=s):
            pull = 0.16 * math.sin(min(1, (1 - v) * 1.5) * math.pi / 2)
            x = s * (0.68 - (0.36 - pull) * u)
            return (x if s < 0 else x, 1.28 + 1.29 * v, 0.24 + 0.03 * math.sin(u * math.tau * 4))
        sheet(drape if s < 0 else (lambda u, v: drape(1 - u, v)), 34, 12, lace, thick=0.01)

    begin("bedroom", "toybox", (7.25, y0, -1.98))
    chest = paint("#8e3a2c", 0.5, 0.45)
    box((0.9, 0.44, 0.52), (0, 0.26, 0), chest, 0.015)
    lid = [(math.cos(a) * 0.27, math.sin(a) * 0.16) for a in [math.pi * i / 10 for i in range(11)]]
    prism(lid, 0.94, (0, 0.485, 0), chest, 0.006, (0, math.pi / 2, 0))
    for x in (-0.33, 0.33):
        box((0.06, 0.46, 0.54), (x, 0.26, 0), brass, 0.006)
    box((0.12, 0.14, 0.03), (0, 0.44, 0.27), brass, 0.01)
    # Bunting pinned across the front, party hat, a stray balloon
    flags = ["#d9a637", "#3f7a74", "#e0d3b0", "#c8662f", "#5b6f86"]
    for i in range(6):
        x = -0.4 + i * 0.16
        y = 0.4 - 0.05 * math.sin(i / 5 * math.pi)
        prism([(x - 0.06, y), (x, y - 0.13), (x + 0.06, y)], 0.008, (0, 0, 0.275), paint(flags[i % 5]), 0)
    lathe([(0.1, 0), (0.0, 0.26)], (-0.2, 0.63, 0.02), paint("#d9a637"), 22, (0, 0, 0.12))
    pillow((0.05,) * 3, (-0.23, 0.89, 0.02), cloth("#c8662f"), square=1, n=8)
    pillow((0.2, 0.24, 0.2), (0.22, 0.75, 0.0), gloss("#b8453a", 0.15), (0, 0, -0.5), 1, 16)

    begin("bedroom", "bed", (9.6, y0, -1.62))
    dark = wood("#7a4526", "#3d2010", "z")
    post = wood("#7a4526", "#3d2010", "y")
    for x, h in ((-1.2, 1.25), (1.2, 0.8)):
        for z in (-0.6, 0.6):
            lathe([(0.04, 0), (0.05, 0.08), (0.035, 0.12), (0.045, h - 0.1), (0.03, h - 0.06), (0.055, h), (0.03, h + 0.06), (0.0, h + 0.07)], (x, 0, z), post, 16)
        box((0.045, h - 0.35, 1.16), (x, 0.3 + (h - 0.35) / 2, 0), dark, 0.012)
        box((0.07, 0.06, 1.2), (x, h - 0.04, 0), dark, 0.02)
    for z in (-0.58, 0.58):
        box((2.4, 0.17, 0.045), (0, 0.33, z), wood("#7a4526", "#3d2010"), 0.01)
    pillow((2.36, 0.28, 1.14), (0, 0.46, 0), cloth("#ddd2b6", "#c9bb98"), square=0.14, n=22)
    for z, r in ((-0.27, 0.1), (0.27, -0.08)):
        pillow((0.42, 0.2, 0.56), (-0.9, 0.68, z), cloth("#e6dcc4", "#cdbf9f"), (0, r, 0.18), 0.5, 18, 0.06, 0.25)
    quilt = printed("quilt", _quilt(), (0.8, 0.8), 0.95, 0.2, 0.25)

    def spread(u, v):
        x = -0.42 + 1.55 * u + 0.05 * math.sin(v * 8)
        t = (v - 0.5) * 1.95
        z = max(-0.6, min(0.6, -t * 1.0))
        over = max(0.0, abs(t) - 0.6)
        side = math.copysign(1, -t)
        puff = 0.035 * abs(math.sin(u * math.pi * 6) * math.sin(v * math.pi * 7)) + 0.03 * math.sin(u * 9 + v * 4)
        y = 0.63 + puff * (1 if over == 0 else 0.3) - over * 1.05
        return (x, y, z + side * (0.03 + over * 0.12 + (0.02 * math.sin(u * 30) if over else 0)))
    sheet(spread, 60, 46, quilt, thick=0.03)

    begin("bedroom", "wardrobe", (12.05, y0, -2.12))
    oak = wood("#7f4a28", "#432412", "y")
    box((1.36, 2.02, 0.66), (0, 1.12, 0), oak, 0.012)
    box((1.46, 0.12, 0.74), (0, 0.08, 0), oak, 0.02)
    prism([(-0.76, 0), (0.76, 0), (0.76, 0.08), (0.42, 0.13), (0, 0.27), (-0.42, 0.13), (-0.76, 0.08)], 0.74, (0, 2.13, 0), oak, 0.015)
    for s in (-1, 1):
        C.door(0.62, 1.42, (s * 0.325, 0.62, 0.335), oak, brass, -s, 2)
        box((0.6, 0.32, 0.03), (s * 0.325, 0.36, 0.335), oak, 0.012)
        pillow((0.05,) * 3, (s * 0.325, 0.36, 0.365), brass, square=1, n=8)
    pillow((0.1, 0.07, 0.03), (0, 2.27, 0.38), brass, square=1, n=10)


def _quilt():
    im, d = canvas(384, 384, "#d8c9a4")
    colors = ["#8e3f2e", "#4c6a72", "#c98f3a", "#66784d", "#d8c9a4", "#7a5a72"]
    for i in range(4):
        for j in range(4):
            x, y = i * 96, j * 96
            a, b = colors[(i * 2 + j) % 6], colors[(i + j * 3 + 2) % 6]
            d.rectangle((x, y, x + 95, y + 95), fill=a)
            if (i + j) % 2:
                d.polygon([(x + 48, y + 8), (x + 88, y + 48), (x + 48, y + 88), (x + 8, y + 48)], fill=b)
            else:
                d.polygon([(x, y), (x + 95, y), (x, y + 95)], fill=b)
            for k in range(0, 96, 8):
                d.line((x + k, y + 3, x + k + 4, y + 3), fill="#efe6cf", width=1)
                d.line((x + 3, y + k, x + 3, y + k + 4), fill="#efe6cf", width=1)
    return im
