"""Landing with a little home office, x 13 to 20 upstairs."""
import math
from kit import *
import common as C

W = ("#8a5430", "#4c2a15")


def build():
    C.shell("landing", 13, 20, 1,
            wallpaper=printed("wp_landing", damask("#b98a5a", "#cda474", "#b28252"), (0.44, 0.66), 0.8),
            dado=wood("#7a4526", "#45260f", "y"), floor_mat=("#a87040", "#6a3f1f"))
    y0 = C.H
    brass = metal("#b98d45")
    begin("landing", at=(0, y0, 0))
    C.picture((15.45, 2.1, 0), 0.62, 0.46, 61)
    C.picture((17.95, 2.12, 0), 0.4, 0.52, 62)
    C.picture((18.55, 2.0, 0), 0.3, 0.38, 63)
    # Cork board over the desk
    im, d = canvas(330, 230, "#b98850")
    for x, y, w, h, c in ((20, 20, 70, 86, "#efe6cf"), (104, 28, 60, 60, "#e6cf6a"), (180, 16, 96, 70, "#a9bfc4"), (30, 124, 90, 74, "#e3b0a0"), (140, 110, 60, 86, "#efe6cf"), (222, 108, 78, 90, "#d9e0c0")):
        d.rectangle((x, y, x + w, y + h), fill=c)
        for k in range(10, h - 12, 12):
            d.line((x + 8, y + k + 6, x + w - 12, y + k + 6), fill="#7a6c58", width=2)
        d.ellipse((x + w / 2 - 4, y - 1, x + w / 2 + 4, y + 7), fill="#a8301f")
    C.picture((14.35, 1.98, 0), 0.92, 0.62, 64, image=im)

    begin("landing", at=(16.75, y0, C.BACK))
    C.window(0, 1.85, 1.15, 1.05)
    rod((-0.82, 2.55, 0.22), (0.82, 2.55, 0.22), 0.016, brass)
    green = cloth("#5d6b41", "#434f2d", 150)
    for x0, x1 in ((-0.78, -0.44), (0.44, 0.78)):
        sheet(lambda u, v, x0=x0, x1=x1: (x0 + (x1 - x0) * u, 1.12 + 1.42 * v, 0.24 + 0.035 * math.sin(u * math.tau * 4 + v)), 34, 8, green, thick=0.01)

    begin("landing", "desk", (13.98, y0, -2.12))
    t = wood(*W)
    box((1.7, 0.045, 0.66), (0.48, 0.78, 0), t, 0.012)
    C.drawers(0.44, 0.75, 0.56, (-0.08, 0, 0), t, 3, brass, 1, 0.06)
    for z in (-0.25, 0.25):
        lathe([(0.02, 0), (0.035, 0.7), (0.035, 0.76)], (1.24, 0, z), wood(*W, "y"), 14)
    box((1.1, 0.12, 0.03), (0.7, 0.7, 0.28), t, 0.008)
    # Banker's lamp, mug of pens, papers
    lathe([(0.08, 0), (0.08, 0.02), (0.02, 0.035), (0.013, 0.26)], (-0.16, 0.8, -0.12), brass, 20)
    pillow((0.32, 0.13, 0.16), (-0.13, 1.09, -0.08), glow("#79a565", 0.9), square=0.6, n=14)
    lamp((-0.13, 1.0, 0.04), 7, "#ffd08a", 0.06)
    lathe([(0.038, 0), (0.04, 0.1), (0.037, 0.1)], (0.18, 0.803, -0.15), gloss("#a8452f"), 18)
    for i in range(4):
        rod((0.18, 0.83, -0.15), (0.15 + i * 0.022, 0.98, -0.15 + 0.01 * i), 0.004, gloss(["#d9a637", "#3a5f86", "#8e3a2c", "#2f2a26"][i]), 6)
    for i in range(3):
        box((0.2, 0.004, 0.28), (0.26 + 0.02 * i, 0.806 + i * 0.005, 0.12), paint("#e6dcc4", 0.8), 0, (0, 0.2 * i - 0.1, 0))

    begin("landing", "laptop", (14.85, y0, -2.1))
    grey = gloss("#5a5753", 0.35)
    box((0.42, 0.022, 0.29), (0, 0.815, 0.1), grey, 0.008)
    box((0.36, 0.004, 0.13), (0, 0.828, 0.07), paint("#25211e"), 0.001)
    box((0.42, 0.28, 0.016), (0, 0.96, -0.075), grey, 0.008, (-0.2, 0, 0))
    scr, d = canvas(300, 200, "#f1e4c4")
    d.rectangle((0, 0, 300, 34), fill="#a8301f")
    d.text((12, 4), "PIZZA NOW", fill="#f1e4c4", font_size=24)
    d.pieslice((86, 60, 216, 190), -20, 300, fill="#d99a45")
    for x, y in ((125, 100), (150, 150), (175, 115)):
        d.ellipse((x - 12, y - 12, x + 12, y + 12), fill="#a8301f")
    panel(0.385, 0.24, (0, 0.964, -0.064), flat("laptop_screen", scr, 0.1, 1.3), (-0.2, 0, 0))
    lamp((0, 1.0, 0.2), 1.5, "#cfe0ee", 0.1)

    begin("landing", at=(0, y0, 0))
    # Railing around the stairwell, behind the walkway
    white = paint("#d8c9a6", 0.45, 0.3)
    z = C.LANE - 0.06
    a, b = 15.2, 17.75
    n = 17
    for i in range(n):
        lathe([(0.02, 0), (0.025, 0.12), (0.014, 0.2), (0.025, 0.42), (0.014, 0.6), (0.02, 0.74)], (a + 0.1 + (b - a - 0.2) * i / (n - 1), 0, z), white, 10)
    box((b - a, 0.055, 0.08), ((a + b) / 2, 0.76, z), t, 0.02)
    box((b - a, 0.04, 0.07), ((a + b) / 2, 0.03, z), t, 0.008)
    for x in (a, b):
        lathe([(0.05, 0), (0.05, 0.2), (0.035, 0.24), (0.045, 0.6), (0.035, 0.76), (0.052, 0.8), (0.052, 0.86), (0.03, 0.88), (0.055, 0.94), (0, 1.0)], (x, 0, z), wood(*W, "y"), 16)
    runner = flat("runner2", rug_image(620, 190, "#6d241d", "#33473f", "#c08a3a", "#d9c39a"), 0.95)
    panel(3.0, 0.75, (15.4, 0.012, 0.4), runner, (-math.pi / 2, 0, 0))
    C.shoe((14.0, 0, -1.4), gloss("#ded4bd", 0.5), 0.8)

    begin("landing", "plant", (19.3, y0, -1.75))
    pot = gloss("#a2512f", 0.5, 0.45)
    lathe([(0.24, 0), (0.27, 0.03), (0.34, 0.42), (0.38, 0.44), (0.38, 0.52), (0.34, 0.53), (0.32, 0.46)], (0, 0, 0), pot, 32)
    lathe([(0.32, 0.4), (0.3, 0.47)], (0, 0, 0), paint("#2e2014", 0.95), 24)
    g = [leaf("#5f8a3c", "#33582b"), leaf("#4b7a3a", "#294a26"), leaf("#7a9a48", "#47682f")]
    r = random.Random(12)
    for i in range(30):
        a = i * 2.4
        tall = 0.75 + 1.05 * r.random()
        reach = 0.2 + 0.42 * r.random()
        tip = (math.cos(a) * reach, 0.45 + tall, math.sin(a) * reach * 0.75)
        pipe([(0, 0.45, 0), (tip[0] * 0.4, 0.45 + tall * 0.6, tip[2] * 0.4), tip], [0.014, 0.011, 0.006], g[1], 7)
        s = 0.3 + 0.2 * r.random()

        def blade(u, v, s=s):
            w = math.sin(math.pi * min(1, v * 1.02)) ** 0.7 * (1 - 0.35 * v)
            notch = 1 - 0.3 * abs(math.sin(v * 11)) * (abs(u - 0.5) * 2) ** 2
            x = (u - 0.5) * 2 * w * s * 0.42 * notch
            return (x, s * v * 0.95 - s * 0.35 * v * v, 0.22 * abs(x) + s * 0.55 * v)
        sheet(blade, 8, 12, g[i % 3], tip, (r.uniform(0.1, 0.8), math.pi / 2 - a, 0))
