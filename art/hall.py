"""Hallway, x 13 to 20 on the ground floor, and the stairs."""
import math
from kit import *
import common as C

W = ("#8a5430", "#4c2a15")
D = ("#5a321b", "#2f190d")


def coat(x, y, z, w, h, mat):
    def f(u, v):
        flare = 0.62 + 0.38 * (1 - v)
        a = math.pi * u
        return (-math.cos(a) * w / 2 * flare + 0.012 * math.sin(v * 9), (v - 1) * h, math.sin(a) * 0.11 * (1.3 - v) + 0.02 * math.sin(u * math.tau * 4) * (1 - v))
    sheet(f, 30, 14, mat, (x, y, z), thick=0.02)
    for s in (-1, 1):
        pillow((0.11, h * 0.62, 0.1), (x + s * w * 0.36, y - h * 0.36, z + 0.05), mat, (0, 0, s * 0.1), 0.6, 12, 0.15)


def build():
    C.shell("hall", 13, 20, 0,
            wallpaper=printed("wp_hall", damask("#7c8452", "#969c66", "#72794a"), (0.4, 0.6), 0.8),
            dado=wood("#7a4526", "#45260f", "y"), floor_mat=("#9a6236", "#5e3519"))
    begin("hall")
    brass = metal("#b98d45")
    # Coat hooks by the door
    box((1.0, 0.1, 0.03), (19.2, 1.85, C.BACK + 0.05), wood(*W), 0.01)
    for i in range(4):
        x = 18.85 + i * 0.23
        pipe([(x, 1.87, C.BACK + 0.06), (x, 1.86, C.BACK + 0.13), (x, 1.9, C.BACK + 0.15)], 0.01, brass, 8)
    coat(18.95, 1.86, C.BACK + 0.14, 0.42, 1.05, cloth("#3f5560", "#2c3f49"))
    coat(19.42, 1.86, C.BACK + 0.14, 0.4, 0.86, cloth("#b98a35", "#946a22"))
    # Umbrella stand
    lathe([(0.11, 0), (0.13, 0.02), (0.12, 0.45), (0.135, 0.48), (0.12, 0.48)], (19.62, 0, -1.85), gloss("#3f6a72", 0.2, 0.3), 24)
    for a, c in ((0.12, "#8e3a2c"), (-0.14, "#2f2a26")):
        rod((19.62, 0.1, -1.85), (19.62 + a, 0.85, -1.8), [0.03, 0.012], cloth(c))
        pipe([(19.62 + a, 0.85, -1.8), (19.62 + a * 1.1, 0.95, -1.8), (19.62 + a * 1.1 + 0.04, 0.99, -1.8), (19.62 + a * 1.1 + 0.08, 0.95, -1.8)], 0.012, wood(*W), 8)
    for x, z, r, c in ((18.72, -2.1, 0.1, "#5b3420"), (18.9, -2.1, -0.1, "#5b3420"), (19.1, -2.05, 0.4, "#ded4bd"), (19.3, -2.1, -0.2, "#ded4bd")):
        C.shoe((x, 0, z), gloss(c, 0.5, 0.4), r, 0.95)
    # Pictures climbing with the stairs, a mirror over the phone
    for i in range(2):
        C.picture((15.35 + i * 0.72, 1.95 + i * 0.3, 0), 0.36, 0.44, 51 + i)
    lathe([(0.27, 0), (0.28, 0.02), (0.26, 0.045)], (13.8, 1.85, C.BACK + 0.02), brass, 36, (math.pi / 2, 0, 0), 1.3)
    lathe([(0.245, 0), (0.245, 0.052)], (13.8, 1.85, C.BACK + 0.02), gloss("#a7b3a4", 0.05), 36, (math.pi / 2, 0, 0), 1.3)
    # Runner
    runner = flat("runner", rug_image(760, 210, "#33473f", "#6d241d", "#c08a3a", "#d9c39a"), 0.95)
    panel(3.6, 0.8, (15.9, 0.012, 0.45), runner, (-math.pi / 2, 0, 0))

    begin("hall", "phone", (13.8, 0, -2.18))
    t = wood(*W)
    lathe([(0.3, 0.74), (0.32, 0.755), (0.32, 0.775), (0.3, 0.785)], (0, 0, 0), t, 32)
    lathe([(0.04, 0.12), (0.055, 0.2), (0.03, 0.3), (0.045, 0.5), (0.03, 0.66), (0.09, 0.74)], (0, 0, 0), wood(*W, "y"), 18)
    for i in range(3):
        a = i * math.tau / 3 + 0.5
        pipe([(0, 0.2, 0), (0.12 * math.cos(a), 0.14, 0.12 * math.sin(a)), (0.24 * math.cos(a), 0.02, 0.24 * math.sin(a))], [0.035, 0.03, 0.022], wood(*W, "y"))
    red = gloss("#9c2a1e", 0.12, 0.1)
    prism([(-0.13, 0), (0.13, 0), (0.09, 0.1), (-0.09, 0.1)], 0.2, (-0.03, 0.785, 0.0), red, 0.02)
    lathe([(0.065, 0), (0.06, 0.012)], (-0.03, 0.84, 0.095), gloss("#e6dcc0"), 24, (math.pi / 2 - 0.25, 0, 0))
    lathe([(0.02, 0), (0.02, 0.02)], (-0.03, 0.84, 0.095), red, 14, (math.pi / 2 - 0.25, 0, 0))
    pipe([(-0.17, 0.89, 0), (-0.13, 0.925, 0), (0.07, 0.925, 0), (0.11, 0.89, 0)], [0.034, 0.02, 0.02, 0.034], red, 14)
    box((0.11, 0.02, 0.15), (0.19, 0.795, 0.06), paint("#e9e0c6"), 0.002, (0, -0.3, 0))

    begin("hall", "basket", (14.62, 0, -1.05))
    from kitchen import _wicker
    wick = printed("wicker", _wicker(), (0.12, 0.12), 0.9, 0.3, 0.4)
    lathe([(0.27, 0), (0.3, 0.02), (0.36, 0.38), (0.385, 0.4), (0.385, 0.43), (0.35, 0.43), (0.33, 0.3)], (0, 0, 0), wick, 34, squash=0.85)
    for dx, dz, s, c in ((-0.12, 0.03, 0.4, "#ddd2b6"), (0.14, 0.05, 0.36, "#8e3f2e"), (0.02, -0.12, 0.42, "#5b6f86"), (0.0, 0.14, 0.3, "#c9a35a")):
        pillow((s, s * 0.6, s * 0.85), (dx, 0.42, dz), cloth(c), (0, dx * 9, dx), 0.7, 18, 0.5)
    pillow((0.1, 0.34, 0.12), (0.31, 0.36, 0.17), cloth("#ddd2b6"), (0.2, 0, 0.25), 0.7, 12, 0.3)

    begin("hall", "stairs")
    x0, x1, z0, z1, n = 15.2, 18.4, -1.8, -0.8, 14
    tread, white = wood("#9a6236", "#5e3519", "z"), paint("#d8c9a6", 0.45, 0.3)
    run, rise = (x1 - x0) / n, C.H / n
    carpet = cloth("#7c2a22", "#5e1d17", 90)
    for i in range(n):
        x, y = x0 + run * i, rise * (i + 1)
        box((0.02, rise, z1 - z0), (x + 0.01, y - rise / 2, (z0 + z1) / 2), white, 0)
        box((run + 0.045, 0.035, z1 - z0 + 0.04), (x + run / 2 - 0.02, y - 0.018, (z0 + z1) / 2 + 0.02), tread, 0.008)
        box((run + 0.055, 0.012, 0.56), (x + run / 2 - 0.022, y + 0.004, (z0 + z1) / 2), carpet, 0.004)
        box((0.014, rise, 0.56), (x - 0.004, y - rise / 2, (z0 + z1) / 2), carpet, 0)
    side = [(x0, 0), (x1, 0), (x1, C.H - 0.04)]
    for i in reversed(range(n)):
        side += [(x0 + run * i, rise * (i + 1) - 0.04)] if i == n - 1 else [(x0 + run * (i + 1), rise * (i + 1) - 0.04), (x0 + run * i, rise * (i + 1) - 0.04)]
    prism(side, 0.05, (0, 0, z1 - 0.03), wood("#7a4526", "#45260f", "y"), 0)
    # Panels on the side of the stairs
    for x, w, h in ((16.35, 0.42, 0.62), (18.12, 0.3, 2.2)):
        box((w, h, 0.03), (x, h / 2 + 0.16, z1), wood("#8a5430", "#4c2a15", "y"), 0.014)
    # Banister going up
    post = wood(*W, "y")
    for i in range(n - 3):
        x, y = x0 + run * (i + 0.5), rise * (i + 1)
        top = 0.8 - 0.02
        lathe([(0.018, 0), (0.024, 0.1), (0.014, 0.2), (0.024, 0.45), (0.014, 0.6), (0.018, top)], (x, y, z1 - 0.04), white, 10)
    a, b = (x0 + run * 0.1, rise * 0.6 + 0.82, z1 - 0.04), (x0 + run * (n - 3.2), rise * (n - 3.2 + 0.5) + 0.82, z1 - 0.04)
    rod(a, b, 0.034, wood(*W), 14)
    lathe([(0.06, 0), (0.06, 0.22), (0.04, 0.26), (0.055, 0.7), (0.04, 0.95), (0.06, 1.0), (0.06, 1.08), (0.035, 1.1), (0.065, 1.17), (0.0, 1.24)], (x0 - 0.02, 0, z1 - 0.04), post, 18)

    begin("hall", "understairs", (17.35, 0, -0.79))
    C.door(0.66, 1.62, (0, 0.02, 0.01), wood("#a06a3c", "#5f3a1c", "y"), brass, -1, 2)
    for dx, w, h, y in ((-0.37, 0.07, 1.7, 0.85), (0.37, 0.07, 1.7, 0.85), (0, 0.81, 0.07, 1.7)):
        box((w, h, 0.05), (dx, y, 0.01), wood(*W, "y" if h > 1 else "x"), 0.01)

    begin("hall", "doormat", (18.6, 0, 0.35))
    m, d = canvas(360, 230, "#8a6236")
    d.rectangle((14, 14, 345, 215), outline="#3f2a18", width=9)
    d.text((180, 115), "GO HOME", fill="#3f2a18", font_size=56, anchor="mm")
    mm = np.asarray(m).astype(float) + np.random.default_rng(1).normal(0, 16, (230, 360, 1))
    box((0.96, 0.03, 0.62), (0, 0.016, 0), cloth("#8a6236", "#6e4c27", 60), 0.008)
    panel(0.94, 0.6, (0, 0.034, 0), flat("doormat", Image.fromarray(np.clip(mm, 0, 255).astype(np.uint8)), 0.95), (-math.pi / 2, 0, 0))

    begin("hall", "front_door", (19.9, 0, -0.1))
    red = paint("#7e2a20", 0.35, 0.3)
    trim = paint("#e2d3b4", 0.45, 0.25)
    box((0.06, 2.1, 1.02), (0, 1.05, 0), red, 0.01)
    for y, h in ((0.5, 0.62), (1.18, 0.5)):
        for z in (-0.23, 0.23):
            box((0.03, h, 0.36), (-0.035, y, z), red, 0.014)
    panel(0.72, 0.36, (-0.034, 1.75, 0), glow("#c9a86a", 0.7), (0, -math.pi / 2, 0))
    for y in (-0.18, 0, 0.18):
        box((0.03, 0.4, 0.03), (-0.04, 1.75, y * 1.9), red, 0.005)
    for z in (-0.56, 0.56):
        box((0.1, 2.2, 0.12), (-0.01, 1.1, z), trim, 0.015)
    box((0.1, 0.13, 1.28), (-0.01, 2.2, 0), trim, 0.015)
    pillow((0.07,) * 3, (-0.09, 1.0, 0.38), brass, square=1, n=12)
    box((0.02, 0.05, 0.24), (-0.04, 0.88, 0), brass, 0.005)
