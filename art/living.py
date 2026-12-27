"""Living room, x 6 to 13 on the ground floor."""
import math
from kit import *
import common as C


def build():
    C.shell("living", 6, 13, 0,
            wallpaper=printed("wp_living", damask("#8e3f2e", "#a85a3f", "#86392a"), (0.42, 0.63), 0.8),
            dado=wood("#7a4526", "#4a2714", "y"), floor_mat=("#9a6236", "#5e3519"))
    begin("living")
    W, D = ("#8a5430", "#4c2a15"), ("#5a321b", "#2f190d")

    # Rug, a little crooked because nobody straightens it.
    rug = flat("rug", rug_image(640, 330, "#7c2a22", "#23324a", "#c08a3a", "#d9c39a"), 0.95)
    panel(3.1, 1.55, (10.15, 0.012, 0.15), rug, (-math.pi / 2, 0.03, 0))

    # Pictures and clock
    C.picture((9.35, 2.12, 0), 0.62, 0.44, 11)
    C.picture((10.35, 2.24, 0), 0.8, 0.58, 12)
    C.picture((11.25, 2.05, 0), 0.4, 0.5, 13)
    C.picture((6.75, 2.2, 0), 0.42, 0.52, 14)
    for r, m in ((0.21, wood(*W, "y")), (0.175, paint("#efe3c6"))):
        lathe([(r, 0), (r, 0.05 if r > 0.2 else 0.066), (r * 0.95, 0.055 if r > 0.2 else 0.07)], (7.6, 2.3, C.BACK + 0.02), m, 28, (math.pi / 2, 0, 0))
    box((0.014, 0.12, 0.01), (7.6, 2.35, C.BACK + 0.1), paint("#221a14"), 0.002)
    box((0.09, 0.014, 0.01), (7.64, 2.3, C.BACK + 0.1), paint("#221a14"), 0.002)

    # Floor lamp behind the couch
    brass = metal("#b98d45", 0.3)
    lathe([(0.17, 0), (0.17, 0.025), (0.05, 0.05), (0.018, 0.08), (0.018, 1.5), (0.03, 1.52), (0.012, 1.56)], (9.05, 0, -2.12), brass)
    lathe([(0.24, 1.42), (0.13, 1.76)], (9.05, 0, -2.12), glow("#ffcf8d", 1.6), 26)
    lamp((9.05, 1.4, -1.95), 22, "#ffb870", 0.1)
    lamp((9.05, 1.95, -2.0), 9, "#ffb870", 0.08)

    # What three months of Baz looks like
    for i, (x, z, r) in enumerate(((11.75, 0.55, 0.3), (11.78, 0.53, -0.1), (11.72, 0.56, 0.12))):
        box((0.42, 0.045, 0.42), (x, 0.03 + i * 0.047, z), paint("#c9a77a", 0.8, 0.35), 0.006, (0, r, 0))
    panel(0.3, 0.3, (11.72, 0.15, 0.56), flat("pizza_logo", _pizza_lid(), 0.8), (-math.pi / 2, 0, 0.12))
    sock = cloth("#c8c2b4", "#a59e8d")
    pillow((0.3, 0.07, 0.12), (8.35, 0.05, 0.6), sock, (0, 0.5, 0), 0.7, 12, 0.3)
    pillow((0.13, 0.08, 0.1), (8.22, 0.05, 0.7), sock, (0, 0, 0), 0.8, 10, 0.3)
    for x, z, c in ((9.15, 0.62, "#4d7a4f"), (9.32, 0.5, "#a33327")):
        lathe([(0.032, 0), (0.034, 0.01), (0.034, 0.105), (0.027, 0.12)], (x, 0.034, z), metal(c, 0.35), 16, (math.pi / 2, 0, x * 9))

    begin("living", "tv", (7.1, 0, -1.95))
    box((1.3, 0.05, 0.52), (0, 0.5, 0), wood(*W), 0.012)
    box((1.3, 0.05, 0.52), (0, 0.13, 0), wood(*W), 0.01)
    for x in (-0.62, 0.62):
        box((0.05, 0.42, 0.5), (x, 0.31, 0), wood(*W, "y"), 0.01)
        for z in (-0.2, 0.2):
            lathe([(0.02, 0), (0.032, 0.11)], (x * 0.93, 0, z), wood(*D, "y"), 12)
    box((0.4, 0.09, 0.3), (-0.3, 0.21, 0.05), gloss("#2b2826", 0.3), 0.01)
    for i in range(4):
        box((0.03, 0.26, 0.2), (0.15 + i * 0.045, 0.29, 0.02), paint(["#a2432f", "#d1a24a", "#3f5f6b", "#e0d3b8"][i]), 0.003, (0, 0, -0.03 * i))
    # A heavy old tube television
    box((0.98, 0.76, 0.42), (0, 0.93, -0.02), wood("#6b3e22", "#3a1f10"), 0.045, segs=4)
    box((0.6, 0.5, 0.2), (0, 0.93, -0.28), gloss("#1f1b19", 0.5), 0.06)
    box((0.74, 0.62, 0.04), (-0.08, 0.94, 0.2), gloss("#191614", 0.25), 0.02)
    screen = flat("telly", _telly(), 0.4, 0.55)
    ob = sheet(lambda u, v: ((u - 0.5) * 0.64, (v - 0.5) * 0.5, 0.045 * (1 - (2 * u - 1) ** 2 * 0.6 - (2 * v - 1) ** 2 * 0.4)), 12, 10, screen, (-0.08, 0.94, 0.2))
    uv = ob.data.uv_layers.new(name="pic")
    for loop in ob.data.loops:
        i, j = loop.vertex_index % 13, loop.vertex_index // 13
        uv.data[loop.index].uv = (i / 12, j / 10)
    for y in (1.14, 1.0):
        lathe([(0.036, 0), (0.036, 0.02), (0.028, 0.035)], (0.38, y, 0.2), brass, 18, (math.pi / 2, 0, 0))
    for i in range(6):
        box((0.12, 0.009, 0.01), (0.38, 0.88 - i * 0.03, 0.2), paint("#231712"), 0.002)
    for s in (-1, 1):
        rod((s * 0.02, 1.31, -0.05), (s * 0.3, 1.78, -0.12), 0.006, metal("#cfcac0"))
    lathe([(0.07, 0), (0.05, 0.05)], (0, 1.31, -0.05), gloss("#1f1b19", 0.4), 16)
    lamp((-0.08, 0.95, 1.0), 3.5, "#8fb6d8", 0.25)

    begin("living", "shelf", (8.35, 0, -2.2))
    for x in (-0.47, 0.47):
        box((0.045, 1.85, 0.36), (x, 0.925, 0), wood(*W, "y"), 0.008)
    box((0.93, 1.8, 0.02), (0, 0.93, -0.17), wood(*D, "y"), 0)
    for y in (0.08, 0.53, 0.98, 1.42, 1.85):
        box((0.99 if y > 1.8 else 0.9, 0.04, 0.38 if y > 1.8 else 0.34), (0, y, 0), wood(*W), 0.006)
    C.books(-0.4, 0.1, 1.0, 0, 0.27)
    C.books(-0.42, 0.42, 1.44, 0, 0.25)
    # Jar of marbles
    lathe([(0.075, 0), (0.09, 0.02), (0.09, 0.16), (0.06, 0.19), (0.065, 0.21)], (0.28, 1.0, 0.03), gloss("#9fb7b4", 0.1), 20)
    lathe([(0.07, 0.21), (0.07, 0.235)], (0.28, 1.0, 0.03), metal("#b98d45"), 20)
    for i in range(16):
        a = i * 2.4
        pillow((0.035,) * 3, (0.28 + 0.08 * math.cos(a), 1.03 + (i % 4) * 0.036, 0.03 + 0.08 * math.sin(a)), gloss(["#2f63a8", "#b0382e", "#d9a637", "#3f8a5a"][i % 4]), square=1, n=6)
    # Teddy, wooden train, ball, board games
    fur = cloth("#a87443", "#7d5128", 90)
    pillow((0.2, 0.22, 0.17), (-0.25, 0.65, 0.03), fur, square=0.9, n=12)
    pillow((0.17, 0.16, 0.15), (-0.25, 0.81, 0.04), fur, square=1, n=12)
    for s in (-1, 1):
        pillow((0.06, 0.06, 0.04), (-0.25 + s * 0.07, 0.88, 0.03), fur, square=1, n=8)
        pillow((0.07, 0.07, 0.15), (-0.25 + s * 0.07, 0.585, 0.11), fur, square=1, n=8)
        pillow((0.014,) * 3, (-0.25 + s * 0.03, 0.83, 0.115), gloss("#17110d"), square=1, n=6)
    pillow((0.06, 0.045, 0.04), (-0.25, 0.79, 0.115), cloth("#d3b088"), square=1, n=8)
    pillow((0.21, 0.21, 0.21), (0.05, 0.655, 0.03), gloss("#b23a2c", 0.3), square=1, n=14)
    for i, c in enumerate(("#3a5d6e", "#c28b33", "#87392c")):
        box((0.36 - i * 0.03, 0.055, 0.26), (0.2, 0.13 + i * 0.057, 0), paint(c), 0.004, (0, 0.06 * i, 0))
    pillow((0.3, 0.12, 0.25), (0.27, 0.62, 0.0), cloth("#53684f"), square=0.7, n=10, lump=0.2)

    begin("living", "couch", (10.3, 0, -1.4))
    C.couch()

    begin("living", "curtain", (12.2, 0, C.BACK))
    C.window(0, 1.55, 1.0, 1.35)
    rod((-0.78, 2.62, 0.27), (0.72, 2.62, 0.27), 0.02, brass)
    for s in (-0.78, 0.72):
        pillow((0.08,) * 3, (s, 2.62, 0.27), brass, square=1, n=10)
    velvet = cloth("#6d2238", "#43101f", 160)
    for x0, x1, waves in ((-0.74, -0.3, 5), (0.02, 0.68, 7)):
        w = x1 - x0
        sheet(lambda u, v, x0=x0, w=w, k=waves: (x0 + w * u + 0.03 * math.sin(v * 5) * (1 - v), 0.05 + 2.55 * v,
              0.29 + (0.055 - 0.02 * v) * math.sin(u * math.tau * k + math.sin(v * 3) * 0.6)), waves * 9, 14, velvet, thick=0.012)

    # Slice of leftover pizza under the couch corner
    begin("living")
    prism([(-0.09, -0.1), (0.09, -0.1), (0, 0.14)], 0.018, (11.35, 0.02, -0.55), paint("#d99a45", 0.5), 0.004, (-math.pi / 2, 0, 0.6))


def _pizza_lid():
    im, d = canvas(200, 200, "#c9a77a")
    d.ellipse((30, 30, 170, 170), outline="#a5311f", width=12)
    d.polygon([(100, 52), (140, 135), (60, 135)], fill="#a5311f")
    for x, y in ((100, 90), (86, 118), (114, 118)):
        d.ellipse((x - 8, y - 8, x + 8, y + 8), fill="#e4c08a")
    return im


def _telly():
    im = landscape(320, 250, 5, ("#e9d9a8", "#7db0c4"), ("#89a25c", "#c49a4c", "#5b7d4a"))
    d = ImageDraw.Draw(im)
    # A nature programme: one unimpressed goose
    d.ellipse((130, 130, 230, 190), fill="#efeae0")
    d.line((142, 150, 122, 84), fill="#efeae0", width=18)
    d.ellipse((102, 62, 140, 94), fill="#efeae0")
    d.polygon([(104, 74), (76, 84), (106, 88)], fill="#dc8a2e")
    d.ellipse((112, 70, 119, 77), fill="#201a16")
    for y in range(0, 250, 4):
        d.line((0, y, 320, y), fill=None)
    return im.filter(ImageFilter.GaussianBlur(1.0))
