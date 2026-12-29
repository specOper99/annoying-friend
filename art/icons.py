"""The little pictures of what is in your pockets, all in one image:

    python art/icons.py [samples]

Writes assets/icons.webp and data/icons.json, which says where each one is.
Every item is a small model about one unit across, turned a little towards you.
"""
import json
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from PIL import Image, ImageDraw
import kit
from kit import *

SIZE, COLUMNS = 112, 8
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")


def ball(at, r, mat, squash=(1, 1, 1), rot=(0, 0, 0), n=18):
    points, faces = [], []
    for i in range(n + 1):
        a = math.pi * i / n
        for j in range(2 * n):
            b = math.pi * j / n
            points.append((r * squash[0] * (math.sin(a) + 0.002) * math.cos(b), -r * squash[1] * math.cos(a), r * squash[2] * (math.sin(a) + 0.002) * math.sin(b)))
    for i in range(n):
        for j in range(2 * n):
            k = (j + 1) % (2 * n)
            faces.append((i * 2 * n + j, (i + 1) * 2 * n + j, (i + 1) * 2 * n + k, i * 2 * n + k))
    return mesh(points, faces, mat, at, rot)


def bottle(color, label, cap="#3a2c22", wide=0.2, neck=0.07, shine=0.1):
    lathe([(wide * 0.92, -0.42), (wide, -0.38), (wide, 0.02), (wide * 0.8, 0.14), (neck, 0.24), (neck, 0.34)], (0, 0, 0), gloss(color, shine, 0.02))
    lathe([(neck * 1.35, 0.33), (neck * 1.35, 0.44), (neck * 1.1, 0.46)], (0, 0, 0), gloss(cap, 0.4))
    lathe([(wide * 1.02, -0.29), (wide * 1.02, -0.04)], (0, 0, 0), paint(label, 0.6, 0.05))


def jar(color, lid, label="#f1e4c4"):
    lathe([(0.27, -0.36), (0.3, -0.31), (0.3, 0.12), (0.25, 0.2)], (0, 0, 0), gloss(color, 0.08, 0.02))
    lathe([(0.27, 0.19), (0.29, 0.2), (0.29, 0.33), (0.26, 0.35)], (0, 0, 0), metal(lid, 0.35))
    lathe([(0.305, -0.22), (0.305, 0.03)], (0, 0, 0), paint(label, 0.7, 0.05))


def sack(color, tie, mark=None):
    pillow((0.68, 0.72, 0.5), (0, -0.1, 0), cloth(color), square=0.55, lump=0.06)
    lathe([(0.1, 0.2), (0.07, 0.26), (0.13, 0.36), (0.19, 0.43)], (0, 0, 0), cloth(color), flute=0.12, flutes=9)
    lathe([(0.105, 0.225), (0.115, 0.25), (0.105, 0.275)], (0, 0, 0), cloth(tie))
    if mark:
        lathe([(0.14, -0.01), (0.14, 0.01)], (0, -0.1, 0.25), paint(mark), rot=(math.pi / 2, 0, 0))


def tin(color, lid, band):
    lathe([(0.3, -0.36), (0.31, -0.34), (0.31, 0.2), (0.3, 0.22)], (0, 0, 0), gloss(color, 0.25))
    lathe([(0.33, 0.18), (0.33, 0.3), (0.3, 0.33), (0.1, 0.35)], (0, 0, 0), gloss(lid, 0.3))
    lathe([(0.315, -0.2), (0.315, 0.03)], (0, 0, 0), paint(band, 0.6))


def balls(colors, r, shiny=0.06):
    spots = [(-0.24, -0.2, 0.1), (0.06, -0.22, 0.24), (0.29, -0.18, 0.02), (-0.08, -0.2, -0.14), (-0.1, 0.09, 0.05), (0.17, 0.08, 0.08), (0.04, 0.33, 0.04)]
    for i, at in enumerate(spots):
        lathe([(r * math.sin(math.pi * k / 12) + 0.0005, -r * math.cos(math.pi * k / 12)) for k in range(13)], at, gloss(colors[i % len(colors)], shiny, 0.02))


def cubes(color):
    for at, turn in [((-0.17, -0.18, 0.05), 0.4), ((0.2, -0.2, 0.0), -0.3), ((0.02, 0.15, 0.0), 0.9)]:
        box((0.33, 0.33, 0.33), at, gloss(color, 0.05, 0.02), 0.05, (0.15, turn, 0.1))
        box((0.16, 0.05, 0.02), (at[0], at[1] + 0.1, at[2] + 0.2), gloss("#ffffff", 0.05), 0.01, (0.15, turn, 0.1))


def soap(color, wrap):
    pillow((0.76, 0.3, 0.46), (0, -0.14, 0), gloss(color, 0.25), (0, 0.35, 0.06), square=0.45)
    box((0.3, 0.02, 0.16), (0.0, 0.0, 0.06), gloss(wrap, 0.3), 0.02, (0.1, 0.35, 0.06))
    for x, y, r in [(-0.2, 0.16, 0.11), (0.03, 0.27, 0.15), (0.24, 0.13, 0.08), (0.3, 0.33, 0.05)]:
        lathe([(r * math.sin(math.pi * k / 12) + 0.0005, -r * math.cos(math.pi * k / 12)) for k in range(13)], (x, y, 0.1), gloss("#e8fbff", 0.03, 0.0))


def balloon(color, knot=True, size=1.0, spots=None):
    prof = [(0.03, -0.3), (0.12, -0.22), (0.25, -0.06), (0.31, 0.12), (0.27, 0.3), (0.15, 0.4), (0.001, 0.43)]
    lathe([(r * size, y * size) for r, y in prof], (0, 0.02, 0), gloss(color, 0.08, 0.02))
    lathe([(0.07, -0.37), (0.02, -0.31), (0.03, -0.28)], (0, 0.02, 0), gloss(color, 0.2))
    if knot:
        pipe([(0, -0.34, 0), (0.05, -0.4, 0), (-0.02, -0.46, 0), (0.04, -0.5, 0)], 0.012, cloth("#f4ead2"))


def tube(color, cap):
    sheet(lambda u, v: (0.21 * (1 - 0.25 * v) * math.cos(math.pi * (1 - u)) * (1 + 0.35 * v), -0.24 + 0.66 * v, 0.18 * math.sin(math.pi * u) * (1 - v * 0.96)), 20, 8, gloss(color, 0.2))
    lathe([(0.12, -0.42), (0.13, -0.4), (0.1, -0.24), (0.19, -0.235)], (0, 0, 0), gloss(cap, 0.35), flute=0.05, flutes=14)
    box((0.44, 0.07, 0.03), (0, 0.42, 0), gloss(color, 0.25), 0.01)
    box((0.24, 0.2, 0.02), (0, 0.06, 0.14), paint("#fff3d6"), 0.03, (-0.25, 0, 0))


def net_bundle(color, second, floats):
    for k in range(9):
        a = k * 0.7
        pipe([(0.36 * math.cos(a + t * 0.8) * (1 - 0.1 * math.sin(t * 5 + k)), 0.26 * math.sin(a + t * 0.8), 0.12 * math.sin(t * 3 + k * 1.7)) for t in [i * 0.45 for i in range(15)]], 0.022, cloth(color if k % 2 else second))
    for i in range(4):
        a = 0.6 + i * 1.6
        pillow((0.17, 0.15, 0.15), (0.34 * math.cos(a), 0.26 * math.sin(a), 0.16), gloss(floats, 0.25), square=0.9)


def cone_nut():
    for i in range(9):
        y = -0.32 + i * 0.075
        r = 0.27 * math.sin(math.pi * (0.2 + 0.72 * i / 9)) + 0.04
        lathe([(r * 0.5, y - 0.03), (r, y + 0.03), (r * 0.6, y + 0.07)], (0, 0, 0), wood("#a26a3c", "#5f3a1e"), flute=0.16, flutes=9, rot=(0, i * 0.35, 0))


def chilli_pepper():
    for sx, tilt, tone in [(-0.1, 0.35, "#e0341c"), (0.14, -0.15, "#f0532a")]:
        pipe([(sx + 0.05, 0.28, 0.0), (sx, 0.12, 0.04), (sx - 0.06 + tilt * 0.1, -0.12, 0.05), (sx + tilt * 0.4, -0.4, 0.03)], [0.1, 0.13, 0.1, 0.012], gloss(tone, 0.1), 16)
        pipe([(sx + 0.05, 0.26, 0.0), (sx + 0.05, 0.36, 0.0), (sx + 0.12, 0.45, 0.0)], [0.09, 0.035, 0.025], leaf("#5f8a3a", "#3f6428"), 12)


def crab():
    red = gloss("#e0523a", 0.25)
    pillow((0.56, 0.32, 0.42), (0, -0.04, 0), red, square=0.8)
    for s in (-1, 1):
        for k in range(3):
            pipe([(s * 0.2, -0.1, 0.1 - k * 0.1), (s * 0.38, -0.06 - k * 0.04, 0.12), (s * (0.42 - k * 0.05), -0.32, 0.14)], [0.04, 0.035, 0.015], red)
        pipe([(s * 0.22, 0.0, 0.1), (s * 0.4, 0.12, 0.14), (s * 0.36, 0.24, 0.16)], 0.045, red)
        pillow((0.24, 0.26, 0.16), (s * 0.32, 0.32, 0.17), red, (0, 0, s * 0.5), square=0.8)
        pipe([(s * 0.1, 0.08, 0.14), (s * 0.11, 0.2, 0.17)], 0.025, red)
        pillow((0.11, 0.11, 0.11), (s * 0.11, 0.24, 0.18), gloss("#fdf7e8"), square=1.0)
        pillow((0.05, 0.05, 0.05), (s * 0.1, 0.24, 0.235), gloss("#1c1512"), square=1.0)


def fronds():
    for i in range(6):
        x = -0.28 + i * 0.11
        sheet(lambda u, v, x=x, i=i: (x + (u - 0.5) * 0.15 * (1 - v * 0.7) + 0.09 * math.sin(v * 5 + i), -0.42 + 0.86 * v * (0.75 + 0.05 * (i % 4)), 0.1 * math.sin(i * 2.1) + 0.05 * math.sin(v * 9 + u * 3)), 4, 18, leaf(["#6f9a44", "#4f7a34", "#86a94e"][i % 3], "#3c5c26"), thick=0.015)


def feathers(tone, tip):
    for i, (x, a) in enumerate([(-0.17, 0.5), (0.02, 0.02), (0.19, -0.45)]):
        ca, sa = math.cos(a), math.sin(a)
        def fn(u, v, x=x, ca=ca, sa=sa, i=i):
            w = 0.15 * math.sin(math.pi * min(1, v * 0.92 + 0.06)) ** 0.7
            px, py = (u - 0.5) * 2 * w, -0.3 + 0.72 * v
            return (x + px * ca - py * sa * 0.6, px * sa * 0.5 + py, 0.05 * i + 0.05 * math.cos(u * 3.1) - 0.04)
        sheet(fn, 8, 16, cloth(tone if i != 1 else tip, None, 60), thick=0.01)
        pipe([(x + 0.24 * sa * 0.8, -0.42, 0.05 * i + 0.03), (x - 0.4 * sa * 0.5, 0.36, 0.05 * i + 0.03)], [0.014, 0.005], paint("#d8c9a0"))


def berries():
    lathe([(0.2, -0.36), (0.33, -0.12), (0.35, -0.08), (0.33, -0.08)], (0, 0, 0), wood("#c08a4e", "#7d5228"), flute=0.03, flutes=18)
    for i in range(15):
        a, r = i * 2.4, 0.075 * math.sqrt(i)
        pillow((0.17, 0.16, 0.17), (r * math.cos(a), 0.02 + 0.12 * (1 - i / 15), r * math.sin(a)), gloss(["#3f51b5", "#33408f", "#5563c8"][i % 3], 0.3), square=1.0)
    pillow((0.2, 0.03, 0.1), (0.1, 0.2, 0.05), leaf("#6f9a44", "#41682a"), (0, 0.4, 0.5), square=0.8)


def spool(color):
    for y in (-0.27, 0.27):
        lathe([(0.3, y - 0.03), (0.32, y), (0.3, y + 0.03)], (0, 0, 0), wood("#c99456", "#86592c"))
    lathe([(0.21 + 0.012 * (k % 2), -0.24 + 0.024 * k) for k in range(21)], (0, 0, 0), gloss(color, 0.3))
    pipe([(0.2, 0.1, 0.1), (0.36, -0.05, 0.12), (0.3, -0.3, 0.2), (0.42, -0.42, 0.15)], 0.014, gloss(color, 0.3))


def cord():
    for k in range(3):
        pipe([((0.3 - 0.03 * k) * math.cos(t), (0.24 - 0.02 * k) * math.sin(t) + 0.02, 0.07 * k) for t in [i * math.tau / 24 for i in range(25)]], 0.04, cloth(["#ff7a3d", "#e8602a", "#ff9a5c"][k]))
    for s in (-1, 1):
        pipe([(s * 0.1, -0.22, 0.15), (s * 0.24, -0.34, 0.18), (s * 0.33, -0.42, 0.18), (s * 0.42, -0.36, 0.18), (s * 0.38, -0.28, 0.18)], 0.026, metal("#d6d2c6", 0.25))


def roll():
    lathe([(0.17, -0.38), (0.18, -0.36), (0.18, 0.36), (0.17, 0.38)], (0, 0, 0), gloss("#cfe8f3", 0.05, 0.02), rot=(0, 0, 0.9))
    lathe([(0.08, -0.45), (0.08, 0.45)], (0, 0, 0), paint("#a9804f"), rot=(0, 0, 0.9))
    sheet(lambda u, v: (-0.3 + 0.62 * u, 0.12 - 0.38 * v - 0.42 * u + 0.12, 0.2 + 0.05 * math.sin(v * 7 + u * 3)), 10, 10, gloss("#e2f4fb", 0.04, 0.0), thick=0.01)


def dial():
    lathe([(0.4, -0.05), (0.42, -0.02), (0.42, 0.04), (0.36, 0.07)], (0, 0, 0), metal("#c9a04e", 0.25), rot=(math.pi / 2, 0, 0))
    lathe([(0.34, 0.06), (0.34, 0.08)], (0, 0, 0), paint("#fbeed3"), rot=(math.pi / 2, 0, 0))
    bolt = [(0.06, 0.28), (-0.17, -0.04), (-0.02, -0.04), (-0.07, -0.28), (0.17, 0.07), (0.02, 0.07)]
    prism(bolt, 0.07, (0, 0, 0.12), gloss("#f2a51d", 0.2), 0.01)


def powder_jar(color, shaker):
    lathe([(0.21, -0.4), (0.23, -0.37), (0.23, 0.12), (0.2, 0.18)], (0, 0, 0), gloss(color, 0.25))
    lathe([(0.22, 0.17), (0.22, 0.3), (0.12, 0.38), (0.001, 0.4)], (0, 0, 0), metal("#cfcabd", 0.3))
    lathe([(0.235, -0.26), (0.235, 0.0)], (0, 0, 0), paint(shaker, 0.6))
    for i in range(5):
        a = i * math.tau / 5
        pillow((0.03, 0.02, 0.03), (0.09 * math.cos(a), 0.375, 0.09 * math.sin(a)), paint("#2b2320"), square=1.0)


def ants():
    dark = gloss("#7a3b22", 0.2)
    for x, y, s, turn in [(-0.17, 0.17, 1.0, 0.3), (0.16, -0.18, 1.25, -0.25)]:
        c, k = math.cos(turn), math.sin(turn)
        put = lambda a, b, z=0.0: (x + s * (a * c - b * k), y + s * (a * k + b * c), z)
        for at, w in [(-0.17, 0.2), (0.0, 0.12), (0.13, 0.15)]:
            pillow((w * s, w * 0.85 * s, w * 0.9 * s), put(at, 0.02, 0.05), dark, square=1.0)
        for i in range(3):
            for z in (-1, 1):
                pipe([put(-0.02 + 0.03 * i, 0, 0.05), put(-0.1 + 0.1 * i, 0.09 * z + 0.02, 0.09), put(-0.16 + 0.16 * i, 0.16 * z, 0.02)], 0.011 * s, dark, 6)
        for z in (-1, 1):
            pipe([put(0.18, 0.04, 0.08), put(0.25, 0.08 + 0.05 * z, 0.1)], 0.008 * s, dark, 6)


def tub(color, label):
    lathe([(0.33, -0.36), (0.35, -0.33), (0.35, 0.18), (0.33, 0.2)], (0, 0, 0), gloss("#26262c", 0.3))
    lathe([(0.37, 0.17), (0.37, 0.33), (0.34, 0.36)], (0, 0, 0), gloss(color, 0.3), flute=0.02, flutes=30)
    lathe([(0.355, -0.25), (0.355, 0.08)], (0, 0, 0), paint(label, 0.5))


def bowl(outside, mix, whisk=True):
    lathe([(0.16, -0.32), (0.3, -0.22), (0.4, 0.02), (0.42, 0.08), (0.39, 0.08), (0.36, 0.0)], (0, 0, 0), gloss(outside, 0.15))
    pillow((0.76, 0.16, 0.76), (0, 0.04, 0), gloss(mix, 0.3), square=0.9, lump=0.05)
    if whisk:
        pipe([(0.05, 0.1, 0.0), (0.26, 0.44, -0.05)], 0.03, wood("#c08a4e", "#7d5228"))


def lemons():
    for at, turn, k in (((-0.14, -0.12, 0.05), 0.5, 1.0), ((0.22, -0.16, 0.12), -0.4, 0.85)):
        lathe([(0.0, -0.36), (0.04, -0.33), (0.07, -0.29), (0.2, -0.2), (0.27, -0.03), (0.25, 0.12), (0.15, 0.25), (0.06, 0.3), (0.035, 0.35), (0, 0.37)], at, gloss("#f4cf2a", 0.35, 0.05), 30, (0.2, 0, turn))
    prism([(0, 0), (0.12, 0.07), (0.27, 0.05), (0.36, -0.03), (0.22, -0.06), (0.08, -0.05)], 0.02, (-0.32, 0.22, 0.1), leaf("#5f9b3c", "#7fb552"), 0.005, (0.2, 0.3, 0.5))


def butter_dish():
    lathe([(0.0, -0.3), (0.38, -0.3), (0.44, -0.26), (0.45, -0.23)], (0, 0, 0), gloss("#7fb7bd", 0.15, 0.02), 40)
    box((0.52, 0.27, 0.34), (0, -0.12, 0), gloss("#f7d667", 0.35, 0.03), 0.035, (0, 0.35, 0))
    box((0.1, 0.26, 0.33), (0.34, -0.14, 0.02), gloss("#f9de7e", 0.35, 0.03), 0.03, (0, 0.35, -0.35))
    pillow((0.24, 0.08, 0.16), (-0.08, 0.04, 0.04), gloss("#fbe795", 0.3), (0, 0.6, 0), 0.8, 14, 0.1)


def wool_ball(color, dark):
    r = random.Random(4)
    for i in range(34):
        a, b, k = r.uniform(0, math.pi), r.uniform(0, math.tau), r.uniform(0.27, 0.31)
        u = Vector((math.sin(a) * math.cos(b), math.cos(a), math.sin(a) * math.sin(b)))
        v = u.orthogonal().normalized()
        w = u.cross(v)
        pipe([tuple(v * k * math.cos(t) + w * k * math.sin(t) + u * r.uniform(-0.02, 0.02) - Vector((0, 0.06, 0))) for t in [math.tau * j / 28 for j in range(29)]], 0.026, cloth(color if i % 3 else dark), 7)
    pipe([(0.2, -0.3, 0.1), (0.32, -0.36, 0.12), (0.42, -0.3, 0.1), (0.46, -0.38, 0.1)], 0.024, cloth(color), 7)
    for a in (0.55, -0.5):
        rod((-0.45 * math.sin(a), -0.38, 0.1), (0.5 * math.sin(a), 0.42, -0.1), 0.02, wood("#e0b67c", "#b0854f", "y"), 10)


def brake_handle():
    red = gloss("#d8362a", 0.2, 0.05)
    box((0.58, 0.72, 0.08), (0, -0.02, -0.08), paint("#f6ecd6", 0.5, 0.06), 0.03)
    box((0.58, 0.16, 0.1), (0, 0.27, -0.07), red, 0.02)
    pipe([(-0.1, 0.22, 0.02), (-0.2, 0.02, 0.1), (-0.2, -0.16, 0.12), (0.2, -0.16, 0.12), (0.2, 0.02, 0.1), (0.1, 0.22, 0.02)], 0.045, red, 12)


def snowball():
    lathe([(0.17, -0.4), (0.21, -0.38), (0.27, 0.0), (0.28, 0.04)], (0, 0, 0), paint("#c99b62", 0.9, 0.15), 28, flute=0.03, flutes=9)
    for x, y, z, k in ((0, 0.12, 0, 0.5), (-0.13, 0.05, 0.1, 0.34), (0.15, 0.06, 0.08, 0.32)):
        pillow((k, k * 0.85, k), (x, y, z), gloss("#f1f4ff", 0.5, 0.03), square=0.95, n=20, lump=0.12)


def trunk():
    """The end of Mabel's trunk, asking for more."""
    skin = paint("#8f96a8", 0.7, 0.2)
    path = [(0.42, -0.42, 0), (0.12, -0.44, 0.02), (-0.16, -0.32, 0.04), (-0.28, -0.06, 0.06), (-0.2, 0.2, 0.08), (0.02, 0.32, 0.1), (0.2, 0.27, 0.12)]
    n = 60
    points = []
    for i in range(n + 1):
        t = i / n * (len(path) - 1)
        k = min(int(t), len(path) - 2)
        a, b, c, d = path[max(k - 1, 0)], path[k], path[k + 1], path[min(k + 2, len(path) - 1)]
        u = t - k
        points.append(tuple(0.5 * (2 * b[q] + (c[q] - a[q]) * u + (2 * a[q] - 5 * b[q] + 4 * c[q] - d[q]) * u * u + (3 * b[q] - a[q] - 3 * c[q] + d[q]) * u ** 3) for q in range(3)))
    for i, at in enumerate(points):
        r = 0.23 - 0.125 * i / n
        ball(at, r, skin)
    tip = points[-1]
    ball((tip[0] + 0.075, tip[1] - 0.005, tip[2]), 0.096, gloss("#d99a94", 0.5), (0.4, 1, 1))
    for z in (-0.036, 0.036):
        ball((tip[0] + 0.105, tip[1] - 0.005, tip[2] + z), 0.028, paint("#6a3f42", 0.9), (0.6, 1.2, 1))


def turtle():
    shell, skin = gloss("#5f8a3c", 0.25, 0.1), paint("#a9b868", 0.6)
    ball((0, 0.0, 0), 0.34, shell, (1.12, 0.74, 0.95))
    lathe([(0.3, -0.1), (0.42, -0.1), (0.42, -0.04), (0.33, 0.0)], (0, 0, 0), gloss("#d9b35a", 0.3), 36)
    for x, y, z, r in ((0, 0.22, 0.05, 0.13), (-0.2, 0.13, 0.14, 0.1), (0.2, 0.13, 0.14, 0.1), (0.0, 0.08, 0.27, 0.11), (-0.27, 0.0, 0.13, 0.08), (0.27, 0.0, 0.13, 0.08)):
        ball((x, y, z), r, gloss("#86ab4c", 0.25, 0.1), (1, 0.62, 0.7))
    ball((0.42, 0.06, 0.14), 0.15, skin, (1.1, 0.95, 0.9))
    for z in (0.09, 0.24):
        ball((0.49, 0.12, z), 0.034, gloss("#17130f", 0.05))
    rod((0.44, 0.17, 0.27), (0.55, 0.13, 0.27), 0.014, paint("#4a5a24"))
    for x, z in ((-0.26, 0.24), (0.24, 0.27), (-0.3, -0.18)):
        ball((x, -0.17, z), 0.1, skin, (1.2, 0.6, 1.0))


def spring_coil():
    steel = metal("#9aa6b4", 0.25)
    last = None
    for i in range(121):
        a = i / 120 * math.tau * 5
        at = (math.cos(a) * 0.23, -0.38 + 0.76 * i / 120, math.sin(a) * 0.23)
        if last:
            rod(last, at, 0.04, steel)
        last = at
    for y in (-0.42, 0.42):
        lathe([(0, y - 0.02), (0.29, y - 0.02), (0.3, y), (0.29, y + 0.02), (0, y + 0.02)], (0, 0, 0), gloss("#d9603a", 0.25), 32)


def mangoes():
    for x, y, z, r, c, turn in ((-0.16, -0.16, 0.05, 0.26, "#f2a22e", 0.5), (0.2, -0.2, 0.1, 0.23, "#e8803a", -0.4), (0.03, 0.15, 0.0, 0.25, "#f6bb3f", 0.1)):
        ball((x, y, z), r, gloss(c, 0.3, 0.1), (1.0, 1.16, 0.9), (0, 0, turn))
        rod((x - math.sin(turn) * r * 1.1, y + r * 1.08, z), (x - math.sin(turn) * r * 1.3, y + r * 1.32, z), 0.018, paint("#5a4024"))
    ball((0.17, 0.4, 0.02), 0.13, paint("#5f9a3c", 0.5), (1.5, 0.35, 0.6), (0, 0, 0.5))


def mud_pail():
    lathe([(0.2, -0.42), (0.22, -0.4), (0.33, 0.06), (0.35, 0.08), (0.33, 0.1), (0.3, 0.06)], (0, 0, 0), gloss("#4fa6a4", 0.2), 40)
    lathe([(0.262, -0.24), (0.292, -0.12)], (0, 0, 0), paint("#fbf1dc", 0.4), 40)
    mud = gloss("#6b4224", 0.12, 0.06)
    for i in range(14):
        a = i * 2.4
        ball((math.cos(a) * 0.17, 0.08 + 0.05 * (i % 3), math.sin(a) * 0.17), 0.13, mud, (1, 0.75, 1))
    ball((0.0, 0.25, 0.0), 0.13, mud, (1, 0.9, 1))
    for x, y in ((-0.2, 0.0), (-0.16, -0.12), (0.1, -0.02), (0.22, 0.02)):
        ball((x, y, 0.28 - abs(x) * 0.35), 0.055, mud, (0.8, 1.9, 0.5))


ITEMS = {
    "hot_sauce": lambda: bottle("#c8281e", "#f7d9a0", "#e9dfc6", 0.17, 0.06),
    "flour": lambda: sack("#f2e8d2", "#a5462f", "#c98f4a"),
    "glue": lambda: tube("#ffd21c", "#d8402c"),
    "marbles": lambda: balls(["#2f63a8", "#b0382e", "#d9a637", "#3f8a5a", "#e8e0cc", "#7a4ea0"], 0.17),
    "balloon": lambda: balloon("#ff5d8f"),
    "soap": lambda: soap("#a9dccb", "#e6fbf3"),
    "dye": lambda: bottle("#1d4ed8", "#e9f0ff", "#f2b544", 0.23, 0.08),
    "film": roll,
    "flour_bomb": lambda: (balloon("#ffc2d1"), pillow((0.4, 0.1, 0.3), (0, -0.4, 0.05), cloth("#fbf4e2"), square=0.8, lump=0.2)),
    "itch": lambda: powder_jar("#a7c957", "#fff3d2"),
    "itching": lambda: powder_jar("#a7c957", "#fff3d2"),
    "chilli_oil": lambda: bottle("#d62828", "#ffd78c", "#5a3a20", 0.21, 0.06),
    "honey": lambda: jar("#e59a1c", "#d8b457"),
    "ice": lambda: cubes("#a8dcec"),
    "bungee": cord,
    "net": lambda: net_bundle("#4d8076", "#6b9c8f", "#e0812f"),
    "feathers": lambda: feathers("#fbf4e4", "#f0dfc0"),
    "crab": crab,
    "kelp": fronds,
    "soot": lambda: tin("#4a4a50", "#2d2c31", "#c8553a"),
    "plumage": lambda: (bowl("#8fb7c9", "#f7ead0", False), feathers("#fffaf0", "#f3dfa8")),
    "mustard": lambda: bottle("#e0a91c", "#8a2f1c", "#c9402a", 0.2, 0.05),
    "mix": lambda: sack("#fff0cf", "#3f7a84", "#d9842f"),
    "syrup": lambda: bottle("#8a3f14", "#f4e2b8", "#c9a04e", 0.23, 0.07),
    "ants": ants,
    "line": lambda: spool("#7fd1c7"),
    "goo": lambda: jar("#8dff5a", "#4c5a52", "#26352a"),
    "net_camo": lambda: net_bundle("#5d7a46", "#8c8a52", "#6d5434"),
    "berries": berries,
    "pinecones": cone_nut,
    "batter": lambda: bowl("#3f7a84", "#f0cf8a"),
    "power": dial,
    "beet": lambda: bottle("#a01d54", "#fbe3ec", "#3f8a5a", 0.22, 0.09),
    "chalk": lambda: (box((0.5, 0.4, 0.4), (0.0, -0.12, 0), paint("#f4f1ea", 0.9), 0.04, (0.0, 0.5, 0)), box((0.22, 0.2, 0.2), (0.25, 0.18, 0.05), paint("#e8e4da", 0.9), 0.03, (0.2, 0.2, 0.3))),
    "resin": lambda: tin("#c98a2b", "#8a5a1e", "#fbe6b4"),
    "chilli": chilli_pepper,
    "protein": lambda: tub("#e2553a", "#f2b544"),
    "fizz": lambda: balls(["#7fd1c7", "#f7b7cb", "#cdeee8"], 0.18, 0.5),
    "oil": lambda: bottle("#e3b04a", "#f8f0da", "#6d8f7a", 0.18, 0.05, 0.05),
    "squash": lambda: balls(["#2a3f58", "#33506b"], 0.17, 0.4),
    "gas": lambda: (lathe([(0.2, -0.42), (0.22, -0.38), (0.22, 0.1), (0.14, 0.24), (0.06, 0.28), (0.06, 0.4)], (0, 0, 0), gloss("#e8799a", 0.2)), lathe([(0.225, -0.2), (0.225, -0.06)], (0, 0, 0), paint("#fff3d2")), rod((-0.12, 0.37, 0), (0.12, 0.37, 0), 0.035, metal("#c9c4bb"))),
    "net_white": lambda: net_bundle("#efe6d2", "#cfc3a4", "#3f7a84"),
    "volcano": lambda: (tub("#8a4fb0", "#f3d9ef"), balls(["#f7ecf6", "#ead2e8"], 0.1, 0.5)),
    "paprika": lambda: tin("#c8321c", "#e3b04a", "#fbe6b4"),
    "baking": lambda: tin("#2f7f86", "#d9d4cc", "#fbf4e4"),
    "lemon": lemons,
    "froth": lambda: (tube("#bfeee0", "#2f8f96"), balls(["#f4fffb", "#dff7ef"], 0.09, 0.2)),
    "butter": butter_dish,
    "sugar": lambda: sack("#f7eef2", "#c2577c", "#e79ab4"),
    "jam": lambda: jar("#a5143a", "#c8323f", "#fbe9d6"),
    "polish": lambda: (lathe([(0.0, -0.13), (0.34, -0.13), (0.36, -0.1), (0.36, 0.04), (0.33, 0.06)], (-0.06, -0.2, 0.0), gloss("#23252d", 0.2, 0.05), 40), lathe([(0.0, 0.06), (0.32, 0.055)][::-1], (-0.06, -0.2, 0.0), gloss("#3a3134", 0.15), 40),
                       lathe([(0.0, 0.05), (0.33, 0.05), (0.37, 0.03), (0.37, -0.05)], (0.14, 0.12, -0.1), gloss("#b8323a", 0.2, 0.05), 40, (0.95, 0, -0.3)), lathe([(0.0, 0.053), (0.2, 0.053)][::-1], (0.14, 0.12, -0.1), paint("#e3b04a", 0.4), 40, (0.95, 0, -0.3))),
    "cargo": lambda: net_bundle("#b98a4e", "#96683a", "#7a4a28"),
    "ink": lambda: (box((0.5, 0.42, 0.42), (0, -0.18, 0), gloss("#5a24a6", 0.06, 0.02), 0.09), lathe([(0.12, 0.02), (0.12, 0.12), (0.17, 0.14), (0.17, 0.26), (0.12, 0.29), (0, 0.3)], (0, 0, 0), gloss("#e3b04a", 0.2), 26), box((0.34, 0.2, 0.02), (0, -0.18, 0.21), paint("#f7ead0", 0.7), 0.01)),
    "wool": lambda: wool_ball("#e08a3a", "#b8622a"),
    "snow": snowball,
    "brake": brake_handle,
    "trunk": trunk,
    "mud": mud_pail,
    "mango": mangoes,
    "peanut": lambda: jar("#c98a4a", "#2f8f8a", "#f2b63c"),
    "spring": spring_coil,
    "turtle": turtle,
}
# Where a level gives an item a look of its own
SWAPS = {"seaside/chilli": "chilli_oil", "camp/net": "net_camo", "gym/net": "net_white"}


if __name__ == "__main__":
    kit.reset()
    rows = math.ceil(len(ITEMS) / COLUMNS)
    for i, (name, make) in enumerate(ITEMS.items()):
        before = set(bpy.data.objects)
        begin(name)
        make()
        holder = bpy.data.objects.new(name, None)
        bpy.context.scene.collection.objects.link(holder)
        for ob in set(bpy.data.objects) - before - {holder}:
            ob.parent = holder
            a = ob.data.attributes.new("rnd", "FLOAT", "POINT")
            a.data.foreach_set("value", [0.6] * len(ob.data.vertices))
        holder.rotation_euler = (math.radians(24), 0, math.radians(-14))
        holder.location = (i % COLUMNS + 0.5, 0, rows - i // COLUMNS - 0.5)
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.samples = int(sys.argv[1]) if len(sys.argv) > 1 else 64
    s.cycles.use_denoising = True
    s.cycles.max_bounces = 5
    s.render.film_transparent = True
    s.view_settings.view_transform = "Standard"
    s.world = bpy.data.worlds.new("w")
    s.world.use_nodes = True
    s.world.node_tree.nodes["Background"].inputs[0].default_value = lin("#a9b4e0")
    s.world.node_tree.nodes["Background"].inputs[1].default_value = 0.6
    middle = (COLUMNS / 2, rows / 2, 0)
    for way, power, color in [((-0.45, 0.75, 0.6), 2.6, "#ffe2b8"), ((0.8, 0.25, -0.35), 2.2, "#8fb0ff")]:
        data = bpy.data.lights.new("sun", "SUN")
        data.energy, data.color, data.angle = power, lin(color)[:3], 0.35
        ob = bpy.data.objects.new("sun", data)
        ob.rotation_euler = Vector((-way[0], way[2], -way[1])).to_track_quat("-Z", "Y").to_euler()
        s.collection.objects.link(ob)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = max(COLUMNS, rows)
    cam.location = (middle[0], -20, middle[1])
    cam.rotation_euler = (math.pi / 2, 0, 0)
    s.collection.objects.link(cam)
    s.camera = cam
    s.render.resolution_x, s.render.resolution_y = COLUMNS * SIZE, rows * SIZE
    s.render.image_settings.color_mode = "RGBA"
    s.render.filepath = "/tmp/icons.png"
    bpy.ops.render.render(write_still=True)
    Image.open("/tmp/icons.png").save(os.path.join(ROOT, "assets/icons.webp"), quality=90, method=6)
    with open(os.path.join(ROOT, "data/icons.json"), "w") as f:
        json.dump({"columns": COLUMNS, "size": SIZE, "order": list(ITEMS), "swaps": SWAPS}, f, indent="\t")
        f.write("\n")
    print("icons", len(ITEMS), os.path.getsize(os.path.join(ROOT, "assets/icons.webp")))
