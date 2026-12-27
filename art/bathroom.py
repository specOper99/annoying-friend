"""Bathroom, x 0 to 6 upstairs."""
import math
from kit import *
import common as C


def build():
    C.shell("bathroom", 0, 6, 1, wallpaper=paint("#c9c39b", 0.8, 0.35), dado=None, floor_mat=None, dado_h=1.5,
            dado_print=printed("bath_tiles", tiles("#8fae9c", "#cfd3bf", 4, 10), (0.56, 0.56), 0.2, 0.22, 0.25),
            floor_print=printed("bath_floor", tiles("#d8d3c0", "#8a8674", 4, 6, "#4b5a58"), (0.8, 0.8), 0.3, 0.3, 0.1))
    y0 = C.H
    white, brass, steel = gloss("#e9e4d6", 0.12, 0.15), metal("#b98d45"), metal()
    begin("bathroom", at=(0, y0, 0))

    # Toilet
    x, z = 2.92, -2.05
    box((0.4, 0.36, 0.18), (x, 0.92, -2.36), white, 0.03)
    box((0.43, 0.035, 0.21), (x, 1.115, -2.36), white, 0.012)
    pillow((0.36, 0.42, 0.5), (x, 0.3, z + 0.02), white, square=0.8, n=18)
    lathe([(0.15, 0), (0.12, 0.1), (0.1, 0.2)], (x, 0, z), white, 22)
    pillow((0.4, 0.06, 0.52), (x, 0.485, z + 0.03), wood("#8a5430", "#4c2a15", "z"), square=0.75, n=18)

    # Bath mat, scales, duck, puddle towel
    mat = cloth("#b0573a", "#8a3f29", 60)
    pillow((0.95, 0.05, 0.55), (1.9, 0.02, -0.85), mat, (0, 0.06, 0), 0.25, 16, 0.12)
    tw = cloth("#d2a94f", "#b38a35", 90)
    pillow((0.5, 0.16, 0.36), (2.95, 0.06, -0.92), tw, (0, 0.4, 0), 0.7, 18, 0.5)
    C.picture((5.45, 2.1, 0), 0.4, 0.34, 31)
    rod((5.1, 1.25, C.BACK + 0.13), (5.8, 1.25, C.BACK + 0.13), 0.013, brass)
    C.towel(5.3, 1.26, C.BACK + 0.155, 0.27, 0.55, cloth("#a9462f", "#87331f", 90))
    C.towel(5.62, 1.26, C.BACK + 0.155, 0.24, 0.44, cloth("#e0d3b0", "#c4b38a", 90), 1)
    lathe([(0.17, 0), (0.19, 0.03), (0.21, 0.44), (0.215, 0.46), (0.2, 0.47)], (5.5, 0, -2.15), printed("hamper", _weave(), (0.14, 0.14), 0.9, 0.3, 0.4), 26)
    pillow((0.36, 0.2, 0.34), (5.5, 0.5, -2.15), cloth("#6f86a0", "#52677f"), square=0.7, n=14, lump=0.4)

    begin("bathroom", "shower", (1.85, y0, -1.75))
    # Clawfoot tub
    n, seg = 12, 40
    v, f = [], []
    prof = [(0.60, 0.13), (0.78, 0.15), (0.9, 0.3), (0.97, 0.5), (1.0, 0.62), (1.05, 0.645), (1.05, 0.665), (0.98, 0.67), (0.93, 0.62), (0.88, 0.4), (0.78, 0.24), (0.6, 0.2)]
    for r, y in prof:
        for i in range(seg):
            a = math.tau * i / seg
            c, s = math.cos(a), math.sin(a)
            v.append((math.copysign(abs(c) ** 0.6, c) * 0.68 * r, y, math.copysign(abs(s) ** 0.75, s) * 0.37 * r))
    for j in range(n - 1):
        for i in range(seg):
            a, b = j * seg + i, j * seg + (i + 1) % seg
            f.append((a, a + seg, b + seg, b))
    f += [tuple(range(seg)), tuple(reversed(range((n - 1) * seg, n * seg)))]
    mesh(v, f, white)
    for sx in (-0.46, 0.46):
        for sz in (-0.2, 0.22):
            lathe([(0.045, 0), (0.05, 0.03), (0.025, 0.08), (0.05, 0.16)], (sx, 0, sz), brass, 14)
    # Riser pipe, rose, ring and half-drawn curtain
    pipe([(0.55, 0.6, -0.42), (0.55, 2.25, -0.42), (0.5, 2.36, -0.36), (0.2, 2.38, -0.12), (0.1, 2.36, -0.05)], 0.014, brass)
    lathe([(0.1, 0), (0.09, 0.025), (0.02, 0.06)], (0.1, 2.29, -0.05), brass, 22)
    for s in (-1, 1):
        lathe([(0.03, 0), (0.03, 0.03), (0.012, 0.05)], (0.55 + s * 0.08, 0.9, -0.4), brass, 12, (math.pi / 2, 0, 0))
    ring = [(0.7 * math.cos(a), 2.12, 0.4 * math.sin(a)) for a in [math.tau * i / 36 for i in range(37)]]
    pipe(ring, 0.011, brass, 8)
    curtain = printed("bath_curtain", _spots(), (0.34, 0.34), 0.7, 0.2)

    def hang(u, v):
        a = math.pi * (1.42 - 0.72 * u)
        k = 1 + 0.07 * math.sin(u * math.tau * 9)
        return (0.7 * k * math.cos(a), 0.38 + 1.72 * v, -0.42 * k * math.sin(a))
    sheet(hang, 90, 10, curtain, thick=0.008)
    # Duck on the rim
    yellow = gloss("#e2b02c", 0.3)
    pillow((0.12, 0.08, 0.09), (0.52, 0.7, 0.27), yellow, square=0.9, n=12)
    pillow((0.065,) * 3, (0.49, 0.765, 0.27), yellow, square=1, n=10)
    pillow((0.035, 0.014, 0.03), (0.452, 0.76, 0.275), gloss("#cc6a22"), square=1, n=6)

    begin("bathroom", "sink", (3.6, y0, -2.15))
    lathe([(0.15, 0), (0.13, 0.04), (0.075, 0.12), (0.07, 0.55), (0.11, 0.7)], (0, 0, 0), white, 26)
    lathe([(0.1, 0.66), (0.24, 0.74), (0.31, 0.86), (0.32, 0.88), (0.29, 0.885), (0.2, 0.8), (0.05, 0.77)], (0, 0, 0.03), white, 34, squash=0.8)
    pipe([(0, 0.86, -0.19), (0, 1.0, -0.19), (0, 1.03, -0.13), (0, 0.99, -0.07)], 0.014, brass)
    for s in (-1, 1):
        lathe([(0.025, 0), (0.03, 0.03), (0.012, 0.045)], (s * 0.12, 0.88, -0.18), brass, 12)
    # Oval mirror, shelf, shaving clutter
    mz = C.BACK + 2.15 + 0.03
    lathe([(0.34, 0), (0.355, 0.02), (0.33, 0.045)], (0, 1.95, mz), brass, 40, (math.pi / 2, 0, 0), 1.25)
    lathe([(0.315, 0), (0.315, 0.052)], (0, 1.95, mz), gloss("#a9bdb9", 0.05), 40, (math.pi / 2, 0, 0), 1.25)
    box((0.6, 0.025, 0.15), (0, 1.38, mz + 0.07), wood("#8a5430", "#4c2a15"), 0.006)
    lathe([(0.032, 0), (0.036, 0.09)], (0.18, 1.395, mz + 0.08), gloss("#7f9fae"), 18)
    for dx, lean, c in ((-0.012, 0.15, "#b5402f"), (0.012, -0.2, "#3a6f8a")):
        rod((0.18 + dx, 1.42, mz + 0.08), (0.18 + dx - lean * 0.17, 1.58, mz + 0.08), 0.006, gloss(c), 8)
    lathe([(0.03, 0), (0.03, 0.13), (0.012, 0.15), (0.012, 0.18)], (-0.2, 1.395, mz + 0.08), gloss("#4d7a5a", 0.1), 16)
    lathe([(0.04, 0), (0.042, 0.05), (0.02, 0.055)], (-0.07, 1.395, mz + 0.08), gloss("#d9cfae"), 16)
    box((0.09, 0.03, 0.06), (0.19, 0.9, 0.1), gloss("#b7d1b0", 0.3), 0.012, (0, 0.4, 0))

    begin("bathroom", "cabinet", (4.6, y0, -2.23))
    C.drawers(0.78, 0.96, 0.44, (0, 0, 0), wood("#a06a3c", "#5f3a1c"), 3, white, 1, 0.1)
    box((0.86, 0.035, 0.5), (0, 0.975, 0.01), wood("#a06a3c", "#5f3a1c"), 0.012)
    for i, c in enumerate(("#d7c9a2", "#7f9c94", "#b56a45")):
        pillow((0.44, 0.085, 0.3), (-0.12, 1.035 + i * 0.075, 0), cloth(c, None, 90), square=0.3, n=12)
    lathe([(0.05, 0), (0.055, 0.02), (0.05, 0.17), (0.02, 0.21), (0.02, 0.24)], (0.26, 0.99, 0.05), gloss("#2f5fa8", 0.1), 18)
    lathe([(0.035, 0), (0.035, 0.12), (0.015, 0.14)], (0.34, 0.99, -0.06), gloss("#b98d45", 0.15), 16)
    begin("bathroom", at=(4.6, y0, C.BACK))
    C.window(0, 2.0, 0.62, 0.72)


def _weave():
    from kitchen import _wicker
    return _wicker()


def _spots():
    im, d = canvas(256, 256, "#e6dcc0")
    for i, (x, y) in enumerate(((64, 64), (192, 192))):
        d.ellipse((x - 26, y - 26, x + 26, y + 26), fill="#b0573a")
        d.ellipse((x - 11, y - 11, x + 11, y + 11), fill="#e6dcc0")
    for x, y in ((192, 64), (64, 192)):
        d.ellipse((x - 13, y - 13, x + 13, y + 13), fill="#6f9488")
    return im
