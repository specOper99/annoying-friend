"""Pieces shared by several rooms."""
import math
import random
from kit import *

BACK, FRONT, LANE, H, SLAB = -2.5, 1.5, -0.7, 3.2, 0.2
W = ("#8a5430", "#4c2a15")
# Painted panelling, used on both sides of a corner
DADO = {"hall": ("#4f7a74", 0.5, 0.3), "landing": ("#dccdaa", 0.5, 0.3)}
# Every place Baz has moved into: which modules build it, which rooms they
# make, and where its floors are open. Holes: floor index, x from, x to.
SETS = {
    "house": {
        "level": "couch_dweller", "modules": ["kitchen", "living", "hall", "bathroom", "bedroom", "landing", "attic", "shell"],
        "rooms": ["kitchen", "living", "hall", "bathroom", "bedroom", "landing", "attic", "shell"], "outside": "shell", "exposure": 1.3,
        "holes": [(1, 0.1, 1.1), (1, 15.2, 18.4), (2, 0.1, 1.1)],
        # The storm breaks at the end of the day: gold comes in under the cloud
        "view": "storm", "key": (12500, "#ffb870"), "key_at": ((37, 9, 13), (12, 2.4, -1.5), (1.5, 1.5)), "fill": (250, "#b6bcf2"), "pane": (90, "#ffc88e"),
        "pendant": (165, "#ffbe7c"), "pendants": {"kitchen": (185, "#ffc98a"), "bathroom": (180, "#ffe0b8"), "living": (150, "#ffb26c"), "bedroom": (150, "#ffbe84"), "hall": (240, "#ffc284")},
    },
    "cabin": {
        "level": "seaside", "modules": ["cabin", "seaside"],
        "rooms": ["galley", "den", "washroom", "bunkroom", "deck", "terrace", "beach"], "outside": "seaside", "exposure": 1.0,
        "holes": [(1, 9.0, 12.2), (1, 13.1, 14.1)],
        # The sun sits low over the water and rakes in from the right
        "view": "sea", "key": (6400, "#ffae74"), "key_at": ((30, 8, 11), (9, 1.6, -1.5), (1.5, 1.5)), "fill": (165, "#a9aef4"),
        "pane": (60, "#ffb988"), "pendant": (190, "#ffc383"), "pendants": {"den": (150, "#ffb470")},
    },
    "camp": {
        "level": "camp", "modules": ["camper", "woods"],
        "rooms": ["van", "treehouse", "clearing", "canopy", "jetty", "lookout", "woods"], "outside": "woods", "exposure": 1.2,
        "holes": [(1, 0.1, 1.1), (1, 10.4, 13.3), (1, 14.2, 14.8)],
        # Just after sunset: a rosy glow from across the lake, lanterns on
        "view": "dusk", "key": (5600, "#ffa27a"), "key_at": ((30, 7.5, 11), (9, 1.8, -1.5), (2.2, 2.2)), "fill": (240, "#b4b4f4"), "pane": (80, "#ff9f88"),
        "pendant": (230, "#ffc684"),
    },
    "gym": {
        "level": "gym", "modules": ["gym", "street"],
        "rooms": ["lockers", "gymfloor", "bar", "spa", "studio", "roof", "street"], "outside": "street", "exposure": 1.12,
        "holes": [(1, 0.1, 1.1), (1, 10.4, 13.3), (1, 14.2, 15.1)],
        # The sun goes down between the towers and looks in at every window
        "view": "city", "key": (9000, "#ff9e70"), "key_at": ((31, 8.5, 12), (9, 2.0, -1.5), (1.5, 1.5)), "fill": (205, "#b0acf4"), "pane": (75, "#ff9f88"),
        "pendant": (165, "#ffc282"), "pendants": {"lockers": (175, "#d6f3e6"), "spa": (110, "#ffc48c"), "studio": (130, "#ffc0a0"), "bar": (165, "#ffc674")},
    },
    "train": {
        "level": "train", "modules": ["train", "railway"],
        "rooms": ["galley", "diner", "baggage", "sleeper", "washroom", "lounge", "roof", "railway"], "outside": "railway", "exposure": 1.0,
        "holes": [(1, 15.0, 18.0), (2, 5.95, 6.75), (2, 11.7, 12.5)],
        # The last sun over the snow comes in low, through every window
        "view": "snow", "key": (5200, "#ffab72"), "key_at": ((29, 9, 13), (10, 2.2, -1.5), (1.6, 1.6)), "fill": (175, "#b3b0f2"),
        "pane": (95, "#ffb184"), "pendant": (185, "#ffc27e"), "pendants": {"galley": (210, "#ffd09a"), "washroom": (185, "#ffdcb0"), "baggage": (190, "#ffb870"), "diner": (120, "#ffc07a"), "lounge": (120, "#ffbe7a"), "sleeper": (170, "#ffb876")},
    },
    "safari": {
        "level": "safari", "modules": ["lodge", "savannah"],
        "rooms": ["shed", "cookhouse", "veranda", "tent", "bathdeck", "lounge", "lookout", "savanna"], "outside": "savannah", "exposure": 1.0,
        "holes": [(1, 0.1, 1.1), (1, 11.4, 12.2), (1, 15.2, 18.2), (2, 6.9, 7.7)],
        # Golden hour on the plain: it pours in from the right and through every open side
        "view": "plain", "key": (7600, "#ffb466"), "key_at": ((31, 9.5, 12), (9, 1.8, -1.5), (1.6, 1.6)), "fill": (190, "#a9c0ec"),
        "pane": (60, "#ffc07c"), "pendant": (180, "#ffc684"), "pendants": {"shed": (200, "#ffcf92")},
    },
}
HOLES = list(SETS["house"]["holes"])
place = SETS["house"]


def choose(name):
    global place
    place = SETS[name]
    HOLES[:] = SETS[name]["holes"]
    return SETS[name]


def sky_colors():
    """What a window shows: the top and the bottom of the sky."""
    return {"dusk": ((40, 44, 108), (246, 140, 122)), "storm": ((70, 86, 122), (255, 194, 116)), "city": ((58, 46, 116), (255, 138, 96)),
            "sea": ((72, 66, 126), (255, 160, 100)), "snow": ((78, 70, 140), (255, 176, 120)), "plain": ((86, 150, 164), (255, 206, 128))}[place["view"]]


def sky_glow():
    """The light that comes from everywhere at once: colour and strength."""
    return {"storm": ("#7488b8", 0.42), "dusk": ("#8878b8", 0.42), "city": ("#8a62a8", 0.42), "sea": ("#8f6ea6", 0.42), "snow": ("#9a78b4", 0.44), "plain": ("#9aa2b4", 0.46)}.get(place["view"], ("#8fa3c4", 0.35))


def pane(x, y, w, h):
    """Daylight, or what is left of it, falling in through a window."""
    if "pane" in place:
        power, color = place["pane"]
        import kit
        ox, oy, oz = kit.origin
        area((x + ox, y + oy, oz + 0.16), (x + ox + 0.25, y + oy - 1.1, oz + 1.6), power * w * h, (w * 0.8, h * 0.8), color)


def shell(name, x0, x1, level, wallpaper, dado, floor_mat, floor_print=None, dado_h=0.95, dado_print=None, light_x=None):
    y = level * H
    begin(name, "static", (0, y, 0))
    mid, w = (x0 + x1) / 2, x1 - x0
    top = H - SLAB
    trim = paint("#e2d3b4", 0.45, 0.25)
    # The holes in walls between rooms stay open along the walkway.
    box((w, top, 0.1), (mid, top / 2, BACK - 0.05), wallpaper, 0)
    ceiling = paint("#d9cdb2", 0.9, 0.2)
    for a, b in back_spans(level + 1, x0, x1):
        box((b - a, 0.02, LANE - BACK), ((a + b) / 2, top - 0.01, (LANE + BACK) / 2), ceiling, 0)
    box((w, 0.02, FRONT - LANE), (mid, top - 0.01, (FRONT + LANE) / 2), ceiling, 0)

    if dado_print:
        box((w, dado_h, 0.03), (mid, dado_h / 2, BACK + 0.015), dado_print, 0)
    else:
        n = max(3, round(w / 0.78))
        pw = w / n
        box((w, dado_h, 0.02), (mid, dado_h / 2, BACK + 0.01), dado, 0)
        for i in range(n):
            cx = x0 + pw * (i + 0.5)
            box((pw - 0.16, dado_h - 0.34, 0.025), (cx, dado_h / 2 + 0.05, BACK + 0.03), dado, 0.012)
            box((0.09, dado_h, 0.03), (x0 + pw * i, dado_h / 2, BACK + 0.028), dado, 0.006)
    rail = dado if not dado_print else trim
    box((w, 0.05, 0.07), (mid, dado_h + 0.02, BACK + 0.035), rail, 0.012)
    box((w, 0.13, 0.05), (mid, 0.065, BACK + 0.045), rail, 0.012)
    box((w, 0.07, 0.09), (mid, top - 0.045, BACK + 0.045), trim, 0.02)
    box((w, 0.04, 0.05), (mid, top - 0.1, BACK + 0.025), trim, 0.012)

    # Floor: planks running left to right, or a printed surface
    if floor_print:
        for a, b in back_spans(level, x0, x1):
            box((b - a, SLAB, LANE - BACK), ((a + b) / 2, -SLAB / 2, (LANE + BACK) / 2), floor_print, 0)
        box((w, SLAB, FRONT - LANE), (mid, -SLAB / 2, (FRONT + LANE) / 2), floor_print, 0)
    else:
        rows = 16
        d = (FRONT - BACK) / rows
        r = random.Random(x0)
        for j in range(rows):
            z = BACK + d * (j + 0.5)
            spans = [(x0, x1)] if z > LANE else back_spans(level, x0, x1)
            for a, b in spans:
                x = a - r.random() * 1.2
                while x < b:
                    e = x + 1.3 + r.random() * 0.9
                    lo, hi = max(a, x), min(b, e)
                    if hi - lo > 0.05:
                        box((hi - lo - 0.005, 0.05, d - 0.006), ((lo + hi) / 2, -0.025, z), wood(*floor_mat), 0)
                    x = e
        for a, b in back_spans(level, x0, x1):
            box((b - a, 0.04, LANE - BACK), ((a + b) / 2, -0.07, (LANE + BACK) / 2), paint("#2a1c12"), 0)
        box((w, 0.04, FRONT - LANE), (mid, -0.07, (FRONT + LANE) / 2), paint("#2a1c12"), 0)
    # Cut edge facing the viewer
    box((w, SLAB + 0.02, 0.05), (mid, -SLAB / 2 - 0.005, FRONT + 0.02), wood("#5b3a22", "#352012"), 0.008)

    # Dividing wall on the left side, seen edge-on
    if x0 > 0:
        side_wall(x0, wallpaper, dado, dado_h, trim)
    pendant(light_x or mid, top, name=name)


def back_spans(level, x0, x1):
    spans, a = [], x0
    for lv, h0, h1 in HOLES:
        if lv == level and h0 >= x0 and h1 <= x1:
            spans.append((a, h0))
            a = h1
    spans.append((a, x1))
    return [s for s in spans if s[1] - s[0] > 0.02]


def side_wall(x, wallpaper, dado, dado_h, trim):
    top = H - SLAB
    box((0.14, top, LANE - BACK), (x, top / 2, (LANE + BACK) / 2), wallpaper, 0.004)
    box((0.17, dado_h, LANE - BACK), (x, dado_h / 2, (LANE + BACK) / 2), dado, 0.008)
    box((0.14, top - 2.25, FRONT - LANE), (x, (top + 2.25) / 2, (FRONT + LANE) / 2), wallpaper, 0.004)
    box((0.22, 2.25, 0.09), (x, 1.125, LANE + 0.03), trim, 0.015)
    box((0.22, 0.1, FRONT - LANE + 0.03), (x, 2.27, (FRONT + LANE) / 2 + 0.015), trim, 0.015)


def pendant(x, top, z=-0.9, name=""):
    lathe([(0.05, 0), (0.05, 0.025), (0.02, 0.04)], (x, top - 0.04, z), metal("#b98d45"), 16)
    rod((x, top - 0.4, z), (x, top, z), 0.007, paint("#2a211a"))
    lathe([(0.235, 0), (0.22, 0.05), (0.15, 0.13), (0.06, 0.18), (0.03, 0.2)], (x, top - 0.6, z), glow("#ffd08a", 2.6 if "pane" in place else 1.5), 28, flute=0.03, flutes=14)
    power, color = place.get("pendants", {}).get(name, place.get("pendant", (62, "#ffc98c")))
    if "pane" in place:
        # The shade throws a pool on the floor and leaves the corners alone
        spot = lamp((x, top - 0.66, z + 0.1), power * 1.5, color, 0.1)
        spot.data.type = "SPOT"
        spot.data.spot_size, spot.data.spot_blend = math.radians(148), 0.75
        lamp((x, top - 0.78, z + 0.12), power * 0.2, color, 0.2)
    else:
        lamp((x, top - 0.72, z + 0.1), power, color, 0.14)


def picture(at, w, h, seed, frame=("#7a4a26", "#3f2310"), image=None):
    x, y, _ = at
    m = wood(*frame)
    tilt = random.Random(seed).uniform(-0.03, 0.03)
    z = BACK + 0.03
    box((w, h, 0.03), (x, y, z), paint("#e6dcc4", 0.8), 0.004, (0, 0, tilt))
    t = 0.05
    for dx, dy, sx, sy in ((0, h / 2, w + t, t), (0, -h / 2, w + t, t), (-w / 2, 0, t, h), (w / 2, 0, t, h)):
        c, s = math.cos(tilt), math.sin(tilt)
        box((sx, sy, 0.05), (x + dx * c - dy * s, y + dx * s + dy * c, z + 0.01), m, 0.012, (0, 0, tilt))
    im = image or landscape(int(w * 420), int(h * 420), seed)
    panel(w * 0.8, h * 0.78, (x, y, z + 0.017), flat("pic%d" % seed, im, 0.6), (0, 0, tilt))


BOOK = ["#7b2d26", "#2f4858", "#c08b3c", "#4e6e58", "#d8c7a1", "#54324a", "#a5552f", "#26353c"]


def books(x0, x1, y, z, h):
    r = random.Random(x0 * 7 + y * 13)
    x = x0
    while x < x1 - 0.02:
        t = r.uniform(0.022, 0.05)
        k = h * r.uniform(0.75, 1.05)
        lean = -0.16 if x + t > x1 - 0.05 else 0
        box((t, k, 0.19), (x + t / 2, y + k / 2, z), paint(r.choice(BOOK), 0.7), 0.005, (0, 0, lean))
        box((t + 0.002, 0.012, 0.01), (x + t / 2, y + k * 0.8, z + 0.093), metal("#c9a34e"), 0)
        x += t + 0.002


_far = {}


def outlook(x, y, w, h, dots=190):
    """What really stands behind a pane at x, y in the back wall: the finished
    backdrop and the layers in front of it, from where the player looks."""
    import json
    import os
    art = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
    name = next(k for k, v in SETS.items() if v is place)
    if not _far:
        with open(os.path.join(art, "data", "moods.json")) as f:
            layers = json.load(f)[name].get("layers", [])
        _far["sheets"] = [("backdrop", (-32, 52), (-6.15, 25.35), -16)] + [(q["picture"], q["x"], q["y"], q["z"]) for q in layers if q["z"] < BACK and q["x"][0] < q["x"][1]]
        folder = os.path.join(art, "assets", name)
        _far["images"] = [Image.open(os.path.join(folder, q[0] + ".webp")).convert("RGBA") for q in _far["sheets"]]
    ex, ey, ez = 10.0, 4.2, 19.5
    out = Image.new("RGBA", (int(w * dots), int(h * dots)))
    for (_, xs, ys, z), im in zip(_far["sheets"], _far["images"]):
        k = (ez - z) / (ez - BACK)
        a, b = ex + (x - w / 2 - ex) * k, ex + (x + w / 2 - ex) * k
        lo, hi = ey + (y - h / 2 - ey) * k, ey + (y + h / 2 - ey) * k
        px, py = im.width / (xs[1] - xs[0]), im.height / (ys[1] - ys[0])
        piece = im.transform(out.size, Image.EXTENT, ((a - xs[0]) * px, (ys[1] - hi) * py, (b - xs[0]) * px, (ys[1] - lo) * py), Image.BICUBIC)
        out.alpha_composite(piece)
    return out.convert("RGB")


def window(x, y, w, h, sea=False):
    im, d = canvas(256, 340, "#000")
    for j in range(340):
        t = j / 340
        c = [int(a * (1 - t) + b * t) for a, b in zip(*sky_colors())]
        d.line((0, j, 256, j), fill=tuple(c))
    outside = place["view"] in ("dusk", "storm", "city")
    if not outside:
        for px, pr in ((40, 70), (130, 50), (215, 80)):
            d.ellipse((px - pr, 270 - pr * 0.4, px + pr, 270 + pr * 1.8), fill="#2f4438")
    else:
        im = outlook(x + origin[0], y + origin[1], w, h)
        d = ImageDraw.Draw(im)
    if place["view"] == "storm":
        r = random.Random(int(x * 10))
        for _ in range(int(60 * w * h)):  # drops still running down
            q, j, k = r.randint(0, im.width), r.randint(0, im.height), r.randint(4, 18)
            d.line((q, j, q - 1, j + k), fill="#fff0d6", width=1)
    pane(x, y, w, h)
    if sea:
        d.rectangle((0, 214, 256, 340), fill="#5f8f96")
        d.rectangle((0, 214, 256, 222), fill="#d8a583")
        for i in range(14):
            r = random.Random(i)
            q, j = r.randint(0, 230), 226 + i * 8
            d.line((q, j, q + r.randint(12, 40), j), fill="#c9c0a6", width=2)
    name = "view%.1f%.1f" % (x + origin[0], y + origin[1])
    panel(w, h, (x, y, 0.035), flat(name, im.filter(ImageFilter.GaussianBlur(1.5 if sea else 0.7 if outside else 3)), 0.1, 0.9))
    m = paint("#e6d9bd", 0.4, 0.25)
    for dx, sx, sy, dy in ((-w / 2, 0.08, h + 0.1, 0), (w / 2, 0.08, h + 0.1, 0), (0, 0.04, h, 0), (0, w, 0.04, h * 0.18)):
        box((sx, sy, 0.07), (x + dx, y + dy, 0.05), m, 0.012)
    box((w + 0.1, 0.08, 0.08), (x, y + h / 2, 0.05), m, 0.012)
    box((w + 0.24, 0.05, 0.18), (x, y - h / 2 - 0.02, 0.09), m, 0.015)


def couch():
    """A sagging corduroy couch, dented where Baz lives."""
    cord = cord_mat()
    dark = wood("#5a321b", "#2f190d", "y")
    pillow((2.15, 0.34, 0.98), (0, 0.3, 0.0), cord, square=0.16, n=20)
    # Back: two fat cushions
    pillow((2.2, 0.86, 0.34), (0, 0.66, -0.42), cord, (-0.12, 0, 0), 0.2, 20)
    for x in (-0.49, 0.49):
        pillow((0.96, 0.52, 0.28), (x, 0.8, -0.22), cord, (-0.2, 0, 0.02 * x), 0.36, 20, 0.05)

    def seat(cx, dent):
        ob = pillow((0.98, 0.24, 0.82), (cx, 0.5, 0.1), cord, square=0.3, n=24, lump=0.03)
        if dent:
            for v in ob.data.vertices:
                px, pz, py = v.co.x - origin[0] - cx, -v.co.y - origin[2] - 0.05, v.co.z
                if py > 0.5:
                    v.co.z -= 0.09 * math.exp(-(px * px + pz * pz) / 0.07)
    seat(-0.49, False)
    seat(0.49, False)
    for s in (-1, 1):
        pillow((0.3, 0.46, 0.98), (s * 1.14, 0.42, 0.0), cord, square=0.25, n=18)
        pillow((0.36, 0.26, 1.04), (s * 1.15, 0.66, 0.0), cord, square=0.6, n=18)
        for z in (-0.38, 0.4):
            lathe([(0.025, 0), (0.045, 0.06), (0.04, 0.14)], (s * 1.05, 0, z), dark, 14)
    # Crocheted throw over the left arm and a squashed cushion
    knit = printed("throw", _throw(), (0.36, 0.36), 0.95, 0.15, 0.3)
    def drape(u, v):
        t = v * math.pi * 1.25 - 0.45
        x = -1.15 - math.cos(t) * 0.2
        y = 0.67 + math.sin(t) * 0.155 if 0 < t < math.pi else 0.67 - (abs(t if t < 0 else t - math.pi)) * 0.42
        return (x + 0.01 * math.sin(u * 22), y + 0.012 * math.sin(u * 17 + v * 3), -0.32 + 0.66 * u + 0.02 * math.sin(v * 9))
    ob = sheet(drape, 26, 22, knit, thick=0.02)
    pillow((0.44, 0.42, 0.16), (0.76, 0.78, 0.02), printed("cushion", plaid("#b98a35", "#7d3b26", "#e4d3a6"), (0.3, 0.3), 0.9), (-0.35, 0, 0.3), 0.55, 16, 0.08, 0.3)


def _throw():
    im, d = canvas(256, 256, "#3d2f2a")
    for i in range(2):
        for j in range(2):
            x, y = i * 128, j * 128
            for k, c in ((6, ["#a8452f", "#d6b25e", "#4f7466", "#c8772f"][i * 2 + j]), (26, "#e2d3ae"), (44, ["#4f7466", "#a8452f", "#c8772f", "#d6b25e"][i * 2 + j])):
                d.rounded_rectangle((x + k, y + k, x + 127 - k, y + 127 - k), 8, fill=c)
    return im


def cord_mat():
    if "cord" in kit_mats():
        return kit_mats()["cord"]
    n = Nodes("cord")
    c = n.ramp(n.noise(5, 5, shift=False), [(0.3, lin("#4d5a34")), (0.7, lin("#7d8a50"))])
    wave = n.new("ShaderNodeTexWave", bands_direction="X")
    wave.inputs["Scale"].default_value = 17
    wave.inputs["Distortion"].default_value = 0.4
    n.link(n.pos, wave.inputs["Vector"])
    c = n.mix(c, n.ramp(wave.outputs["Fac"], [(0.1, (0.62, 0.6, 0.55, 1)), (0.6, (1, 1, 1, 1))]), 1.0, "MULTIPLY")
    n.bump(wave.outputs["Fac"], 0.5, 0.008)
    n.bsdf.inputs["Sheen Weight"].default_value = 0.4
    kit_mats()["cord"] = n.done(c, 0.95, spec=0.1)
    return kit_mats()["cord"]


def kit_mats():
    import kit
    return kit._mats


def fill_light(level):
    """Soft light from the open side, so nothing falls into murk."""
    y = level * H
    power, color = place.get("fill", (520, "#ffe9cf"))
    area((10, y + 2.3, 9), (10, y + 1.2, -2), power, (22, 3), color)


def key_light():
    """The low sun, or the moon."""
    power, color = place.get("key", (5200, "#ffd9b0"))
    at, target, size = place.get("key_at", ((6, 14, 20), (10, 0, 0), (14, 6)))
    area(at, target, power, size, color)


def bark():
    if "bark" not in kit_mats():
        n = Nodes("bark")
        ridge = n.noise(5.5, 7, (1, 1, 0.16), 0.62, False)
        c = n.ramp(ridge, [(0.36, lin("#22160e")), (0.5, lin("#5d4430")), (0.68, lin("#8f7355"))])
        c = n.mix(c, lin("#5f7038"), n.ramp(n.noise(1.7, 5, shift=False), [(0.55, (0, 0, 0, 1)), (0.68, (0.75,) * 3 + (1,))]))
        n.bump(ridge, 1.0, 0.05)
        kit_mats()["bark"] = n.done(c, 0.95, spec=0.1)
    return kit_mats()["bark"]


def shoe(at, mat, rot=0.0, size=1.0):
    k = size
    pillow((0.11 * k, 0.09 * k, 0.28 * k), (at[0], at[1] + 0.05 * k, at[2]), mat, (0, rot, 0), 0.7, 12)
    pillow((0.1 * k, 0.1 * k, 0.13 * k), (at[0] - 0.07 * k * math.sin(rot), at[1] + 0.09 * k, at[2] - 0.07 * k * math.cos(rot)), mat, (0, rot, 0), 0.8, 10)


def towel(x, y, z, w, h, mat, waves=2):
    sheet(lambda u, v: ((u - 0.5) * w, (v - 1) * h, 0.012 * math.sin(u * math.tau * waves) * (1 - v * 0.6)), 20, 10, mat, (x, y, z), thick=0.018)


def drawers(w, h, d, at, mat, rows, knob, cols=1, legs=0.0):
    x, y, z = at
    box((w, h - legs, d), (x, y + legs + (h - legs) / 2, z), mat, 0.012)
    rh = (h - legs - 0.05) / rows
    cw = (w - 0.04) / cols
    for r in range(rows):
        for c in range(cols):
            cx, cy = x - w / 2 + 0.02 + cw * (c + 0.5), y + legs + 0.025 + rh * (r + 0.5)
            box((cw - 0.03, rh - 0.03, 0.025), (cx, cy, z + d / 2 + 0.008), mat, 0.01)
            pillow((0.045, 0.045, 0.045), (cx, cy, z + d / 2 + 0.035), knob, square=1, n=8)


def door(w, h, at, mat, knob, side=1, panels=2):
    x, y, z = at
    box((w, h, 0.045), (x, y + h / 2, z), mat, 0.01)
    ph = h / panels
    for i in range(panels):
        box((w - 0.2, ph - 0.18, 0.02), (x, y + ph * (i + 0.5), z + 0.026), mat, 0.014)
    pillow((0.055,) * 3, (x + side * (w / 2 - 0.08), y + h * 0.47, z + 0.055), knob, square=1, n=10)
