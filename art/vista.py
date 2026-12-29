"""What stands behind and around a set: forests, crowns, gardens, city blocks.
They are far too detailed to be sent to a player as shapes, so they are modelled
leaf by leaf, lit like the set they belong to, rendered once with Cycles and
kept as pictures with clear edges.

    python art/vista.py camp forest,crown [scale] [samples]
"""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy
import numpy as np
from mathutils import Vector
from PIL import Image

import kit
from kit import lin

TAU = math.tau


# --- Shapes made of very many small pieces ----------------------------------

def foliage_mat(name="vista_leaf", through=0.35, rough=0.6):
    """Coloured piece by piece, and lit from behind like real leaves."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    t = m.node_tree
    t.nodes.clear()
    new, link = t.nodes.new, t.links.new
    tint = new("ShaderNodeAttribute")
    tint.attribute_name = "tint"
    skin, glowing, mix, out = new("ShaderNodeBsdfPrincipled"), new("ShaderNodeBsdfTranslucent"), new("ShaderNodeMixShader"), new("ShaderNodeOutputMaterial")
    skin.inputs["Roughness"].default_value = rough
    skin.inputs["Specular IOR Level"].default_value = 0.25
    warm = new("ShaderNodeMix")
    warm.data_type, warm.blend_type = "RGBA", "MULTIPLY"
    warm.inputs[0].default_value = 1.0
    warm.inputs[7].default_value = (1.5, 1.35, 0.7, 1)
    link(tint.outputs["Color"], skin.inputs["Base Color"])
    link(tint.outputs["Color"], warm.inputs[6])
    link(warm.outputs[2], glowing.inputs["Color"])
    mix.inputs[0].default_value = through
    link(skin.outputs[0], mix.inputs[1])
    link(glowing.outputs[0], mix.inputs[2])
    link(mix.outputs[0], out.inputs[0])
    return m


def pieces(name, points, corners, tints, mat):
    """One mesh of loose triangles (3) or quads (4): points in game axes,
    `corners` of them to a piece, and a linear colour for every piece."""
    points = np.asarray(points, np.float32).reshape(-1, 3)
    n = len(points) // corners
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(points))
    me.vertices.foreach_set("co", np.stack([points[:, 0], -points[:, 2], points[:, 1]], 1).ravel())
    me.loops.add(len(points))
    me.loops.foreach_set("vertex_index", np.arange(len(points), dtype=np.int32))
    me.polygons.add(n)
    me.polygons.foreach_set("loop_start", np.arange(n, dtype=np.int32) * corners)
    me.polygons.foreach_set("loop_total", np.full(n, corners, np.int32))
    me.update(calc_edges=True)
    a = me.attributes.new("tint", "FLOAT_COLOR", "POINT")
    rgba = np.ones((n, 4), np.float32)
    rgba[:, :3] = tints
    a.data.foreach_set("color", np.repeat(rgba, corners, 0).ravel())
    me.materials.append(mat)
    return me


def place(me, at=(0, 0, 0), turn=0.0, size=1.0, tall=1.0):
    ob = bpy.data.objects.new(me.name, me)
    ob.location = (at[0], -at[2], at[1])
    ob.rotation_euler = (0, 0, turn)
    ob.scale = (size, size, size * tall)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def mixed(g, colors, n, spread=0.16):
    """n linear colours, picked between the given ones and shaken a little."""
    base = np.array([lin(c)[:3] for c in colors])
    a, b = base[g.integers(0, len(base), n)], base[g.integers(0, len(base), n)]
    t = g.random((n, 1))
    return np.clip((a * t + b * (1 - t)) * g.normal(1, spread, (n, 1)), 0, 1)


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-6)


def bark_mat():
    import common
    return common.bark()


def fir(seed, h=10.0, wide=0.2, colors=("#2c4a35", "#3d6146", "#1e3829", "#4d7350")):
    """A spruce with every branch drooping on its own and dressed in needles."""
    g = np.random.default_rng(seed)
    tris, tints = [], []
    n = 210
    turn = g.uniform(0, TAU)
    for i in range(n):
        t = (i / (n - 1)) ** 0.86  # up the trunk
        y = h * (0.1 + 0.885 * t)
        a = turn + i * 2.39996 + g.normal(0, 0.2)
        reach = (h * wide * (1 - t) ** 0.94 + 0.05) * g.uniform(0.62, 1.2)
        if g.random() < 0.07:
            reach *= 0.5
        steps = max(5, int(reach * 17))
        s = np.linspace(0.03, 1, steps)
        droop = reach * (0.16 + 0.3 * (1 - t)) * g.uniform(0.7, 1.3)
        line = np.stack([np.cos(a) * reach * s, y - droop * s ** 1.15 + reach * 0.13 * s ** 5, np.sin(a) * reach * s], 1)
        side = np.array([-math.sin(a), 0, math.cos(a)])
        ahead = np.array([math.cos(a), -0.35, math.sin(a)])
        # Side twigs, hanging, longest in the middle of the branch
        for k in range(steps):
            span = reach * 0.42 * math.sin(math.pi * min(1, 0.2 + 0.72 * s[k])) * g.uniform(0.7, 1.2) + 0.05
            for w in (-1, 1):
                m = 3 + int(span * 20)
                q = np.linspace(0, 1, m)[:, None]
                hang = np.array([0, -1.0, 0]) * (0.38 * span) * q ** 1.4
                twig = line[k] + (side * w * 0.86 + ahead * 0.55) * span * q + hang
                for _ in range(5):
                    out = unit(side * w * g.uniform(0.0, 0.9, (m, 1)) + ahead * g.uniform(0.1, 0.9, (m, 1)) + g.normal(0, 0.45, (m, 3)) + np.array([0, -0.35, 0]))
                    ln = g.uniform(0.06, 0.14, (m, 1)) * (0.55 + 0.45 * (1 - t))
                    cross = unit(np.cross(out, g.normal(0, 1, (m, 3)))) * 0.0085
                    tris.append(np.stack([twig - cross, twig + cross, twig + out * ln], 1).reshape(-1, 3))
                    c = mixed(g, colors, m)
                    # New growth at the tips is paler; the inside stays dark
                    c *= (0.55 + 0.75 * s[k] * (0.5 + 0.5 * q)) * (0.8 + 0.35 * t)
                    tints.append(c)
    me = pieces("fir%d" % seed, np.concatenate(tris), 3, np.concatenate(tints), foliage_mat("vista_needle", 0.22, 0.55))
    return me


def trunk(at, h, r, mat=None):
    kit.pipe([(at[0], at[1] - 0.2, at[2]), (at[0] + 0.02 * h, at[1] + h * 0.5, at[2]), (at[0], at[1] + h, at[2])], [r, r * 0.6, 0.01], mat or bark_mat(), 12)


def leaves(name, blobs, per, size, colors, seed, flat=0.55, through=0.4):
    """Leaves in rounded clumps. Each blob: x, y, z, and its three radii."""
    g = np.random.default_rng(seed)
    quads, tints = [], []
    for x, y, z, rx, ry, rz in blobs:
        n = int(per * (rx * ry * rz) ** (2 / 3))
        d = unit(g.normal(0, 1, (n, 3)))
        # Small bunches sit on the clump, so its edge is ragged and has gaps
        lobes = unit(g.normal(0, 1, (22, 3)))
        near = (d @ lobes.T).max(1)
        k = (0.55 + 0.5 * np.clip((near - 0.62) / 0.36, 0, 1)) * (g.random(n) ** 0.22) * np.where(g.random(n) < 0.12, g.uniform(1.0, 1.3, n), 1)
        p = np.array([x, y, z]) + d * k[:, None] * np.array([rx, ry, rz])
        out = unit(d * 0.8 + g.normal(0, 0.55, (n, 3)) + np.array([0, 0.45, 0]))
        along = unit(np.cross(out, g.normal(0, 1, (n, 3))) + np.array([0, -0.35, 0]))
        wide = np.cross(out, along)
        s = size * g.uniform(0.6, 1.25, (n, 1))
        quads.append(np.stack([p - along * s, p - wide * s * flat + out * s * 0.12, p + along * s, p + wide * s * flat + out * s * 0.12], 1).reshape(-1, 3))
        c = mixed(g, colors, n, 0.2)
        c *= (0.5 + 0.6 * k[:, None]) * (0.78 + 0.34 * np.clip(d[:, 1:2] + 0.3, 0, 1.2))
        tints.append(c)
    return pieces(name, np.concatenate(quads), 4, np.concatenate(tints), foliage_mat("vista_leaf", through))


def limb(points, r, seed=0, fork=3, depth=2, mat=None):
    """A branch that splits into thinner ones; returns where they end."""
    r_ = random.Random(seed)
    kit.pipe(points, r, mat or bark_mat(), 12 if depth > 1 else 7)
    tips = [points[-1]]
    if depth:
        for i in range(fork):
            j = r_.randint(max(1, len(points) // 2), len(points) - 1)
            a, b = Vector(points[j - 1]), Vector(points[j])
            start = a.lerp(b, r_.uniform(0.2, 0.95))
            way = (b - a).normalized() + Vector((r_.uniform(-0.8, 0.8), r_.uniform(-0.1, 0.9), r_.uniform(-0.35, 0.35)))
            ln = sum((Vector(points[k + 1]) - Vector(points[k])).length for k in range(len(points) - 1)) * r_.uniform(0.35, 0.55)
            way = way.normalized() * ln
            mid = start + way * 0.5 + Vector((r_.uniform(-0.1, 0.1), r_.uniform(0.0, 0.12), 0)) * ln
            end = start + way
            w = (r[j] if isinstance(r, (list, tuple)) else r) * 0.6
            tips += limb([tuple(start), tuple(mid), tuple(end)], [w, w * 0.7, w * 0.35], seed * 7 + i, fork, depth - 1, mat)
    return tips


def blades(spots, seed, colors, tall=(0.18, 0.4), width=0.007, lean=0.35):
    """Grass: spots are x, y, z, how many, how wide the tuft, how tall."""
    g = np.random.default_rng(seed)
    tris, tints = [], []
    for x, y, z, n, wide, k in spots:
        base = np.stack([x + g.normal(0, wide, n), np.full(n, y), z + g.normal(0, wide * 0.5, n)], 1)
        a, ln = g.uniform(0, TAU, n), g.uniform(*tall, n) * k
        tip = base + np.stack([np.cos(a) * ln * lean * g.uniform(0.2, 1.6, n), ln, np.sin(a) * ln * lean], 1)
        mid = base + (tip - base) * 0.55 + np.stack([np.zeros(n), ln * 0.1, np.zeros(n)], 1)
        side = np.stack([np.full(n, width), np.zeros(n), np.zeros(n)], 1) * g.uniform(0.6, 1.4, (n, 1))
        c = mixed(g, colors, n, 0.15)
        for q in ((base - side, base + side, mid + side * 0.8), (base - side, mid + side * 0.8, mid - side * 0.8), (mid - side * 0.8, mid + side * 0.8, tip)):
            tris.append(np.stack(q, 1).reshape(-1, 3))
        tints += [c * 0.6, c * 0.75, c * 1.15]
    return place(pieces("grass%d" % seed, np.concatenate(tris), 3, np.concatenate(tints), foliage_mat("vista_leaf", 0.4)))


def flowers(spots, seed, palette, size=0.035):
    """Little blossoms on stems: spots are x, y, z of the head."""
    g = np.random.default_rng(seed)
    quads, tints = [], []
    for x, y, z in spots:
        c = np.array(lin(palette[g.integers(0, len(palette))])[:3])
        s = size * g.uniform(0.75, 1.25)
        tilt = g.normal(0, 0.35, 2)
        for i in range(6):
            a = i * TAU / 6 + g.uniform(0, 0.4)
            d, w = np.array([math.cos(a), math.sin(a) * 0.8 + tilt[1] * 0.3, 0.35]), np.array([-math.sin(a), math.cos(a) * 0.8, 0]) * 0.42
            o = np.array([x, y, z])
            quads.append(np.stack([o, o + (d * 0.6 + w) * s, o + d * s, o + (d * 0.6 - w) * s]))
            tints.append(c * g.uniform(0.85, 1.1))
        o = np.array([x, y, z + 0.4 * s])
        quads.append(np.stack([o + np.array(q) * s * 0.24 for q in ((-1, 0, 0), (0, -1, 0), (1, 0, 0), (0, 1, 0))]))
        tints.append(np.array(lin("#e6b23a")[:3]))
    return place(pieces("bloom%d" % seed, np.concatenate(quads), 4, np.clip(np.array(tints), 0, 1), foliage_mat("vista_leaf", 0.4)))


# --- Buildings --------------------------------------------------------------

def facade_mat(name, skin, light, power):
    """A painted front; `light` shows what glows after dark."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    t = m.node_tree
    b = t.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.55
    for im, sock in ((skin, "Base Color"), (light, "Emission Color")):
        im = im.convert("RGBA")
        i = bpy.data.images.new(name + sock, *im.size)
        i.pixels.foreach_set((np.asarray(im, np.float32)[::-1] / 255).ravel())
        i.pack()
        n = t.nodes.new("ShaderNodeTexImage")
        n.image = i
        t.links.new(n.outputs[0], b.inputs[sock])
    b.inputs["Emission Strength"].default_value = power
    return m


def front(w, h, r, wall, floor_h=3.0, bay=2.2, lit=0.4, px=34, style=0, glass=("#3a3560", "#ff9f78")):
    """Paints one side of a town block: windows with frames, sills and blinds."""
    from PIL import ImageDraw, ImageFilter
    W_, H_ = max(8, int(w * px)), max(8, int(h * px))
    im, em = Image.new("RGB", (W_, H_), wall), Image.new("RGB", (W_, H_), "#000000")
    d, e = ImageDraw.Draw(im), ImageDraw.Draw(em)
    rgb = lambda c: tuple(int(c.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)) if isinstance(c, str) else c
    base = rgb(wall)
    tone = lambda k: tuple(int(min(255, v * k)) for v in base)
    if style != 2:  # courses of brick
        for y in range(0, H_, 4):
            for x in range(-(y // 4 % 2) * 5, W_, 10):
                d.rectangle((x, y, x + 8, y + 2), fill=tone(r.uniform(0.86, 1.1)))
    cols, rows = max(1, int(w / bay)), max(1, int((h - 0.6) / floor_h))
    cw, ch = W_ / cols, floor_h * px
    ww, wh = cw * (0.8 if style == 2 else 0.44), ch * (0.62 if style == 2 else 0.56)
    top_c, low_c = rgb(glass[0]), rgb(glass[1])
    for j in range(rows):
        y0 = 0.55 * px + j * ch
        if style != 2 and j % 3 == 0:
            d.rectangle((0, y0 - ch * 0.14, W_, y0 - ch * 0.09), fill=tone(1.35))
        for i in range(cols):
            x0 = cw * (i + 0.5) - ww / 2
            box_ = (x0, y0, x0 + ww, y0 + wh)
            f = tone(1.5) if style != 1 else (222, 208, 190)
            d.rectangle((x0 - 3, y0 - 3, x0 + ww + 3, y0 + wh + 3), fill=f)
            d.rectangle((x0 - 5, y0 + wh + 2, x0 + ww + 5, y0 + wh + 6), fill=tone(1.6))
            if r.random() < lit:
                c = r.choice(((255, 196, 112), (255, 178, 92), (255, 216, 150), (255, 206, 128), (190, 214, 255)))
                k = r.uniform(0.55, 1.0)
                c = tuple(int(v * k) for v in c)
                d.rectangle(box_, fill=c)
                e.rectangle(box_, fill=c)
                if r.random() < 0.5:  # a blind, or curtains
                    q = r.uniform(0.2, 0.6)
                    dim = tuple(int(v * 0.6) for v in c)
                    for dd in (d, e):
                        dd.rectangle((x0, y0, x0 + ww, y0 + wh * q), fill=dim)
                elif r.random() < 0.5:
                    dim = tuple(int(v * 0.5) for v in c)
                    for dd in (d, e):
                        dd.rectangle((x0, y0, x0 + ww * 0.2, y0 + wh), fill=dim)
                        dd.rectangle((x0 + ww * 0.8, y0, x0 + ww, y0 + wh), fill=dim)
            else:  # the sky in the glass
                t = 0.25 + 0.6 * j / rows + r.uniform(-0.12, 0.12)
                c = tuple(int(a + (b - a) * min(1, max(0, t))) for a, b in zip(top_c, low_c))
                d.rectangle(box_, fill=c)
            d.line((x0 + ww / 2, y0, x0 + ww / 2, y0 + wh), fill=f, width=2)
            d.line((x0, y0 + wh * 0.45, x0 + ww, y0 + wh * 0.45), fill=f, width=2)
    return im, em


_blocks = [0]


def block(x, z, w, h, deep, r, wall, y=-1.0, power=2.2, **look):
    """A house in the town, with everything its flat roof has collected."""
    from kit import box, gloss, lathe, metal, paint, panel, pipe, prism, rod, wood
    _blocks[0] += 1
    name = "block%d" % _blocks[0]
    skin = paint(wall, 0.8, 0.2)
    box((w, h, deep), (x, y + h / 2, z - deep / 2), skin, 0)
    a = facade_mat(name, *front(w, h, r, wall, **look), power)
    b = facade_mat(name + "s", *front(deep, h, r, wall, **look), power)
    panel(w, h, (x, y + h / 2, z + 0.02), a)
    for s in (-1, 1):
        panel(deep, h, (x + s * (w / 2 + 0.02), y + h / 2, z - deep / 2), b, (0, s * math.pi / 2, 0))
    top = y + h
    stone = paint(look.get("trim", "#cbb8a6"), 0.7, 0.2)
    box((w + 0.5, 0.35, deep + 0.5), (x, top + 0.05, z - deep / 2), stone, 0.03)
    box((w + 0.2, 0.6, deep + 0.2), (x, top + 0.4, z - deep / 2), skin, 0)
    iron = paint("#3a3440", 0.7)
    roof, mid = top + 0.7, z - deep * 0.4
    what = r.random()
    if what < 0.34 and w > 3:  # a water tank on legs
        q, s = x + r.uniform(-0.22, 0.22) * w, min(1.0, w / 6)
        for u in (-1, 1):
            for v in (-1, 1):
                rod((q + u * 0.8 * s, roof - 0.2, mid + v * 0.8 * s), (q + u * 0.7 * s, roof + 1.7 * s, mid + v * 0.7 * s), 0.09 * s, iron, 6)
        lathe([(1.05 * s, 1.7 * s), (1.12 * s, 1.8 * s), (1.05 * s, 3.8 * s)], (q, roof, mid), wood("#8a5c42", "#4a2e24", "y"), 20)
        lathe([(1.25 * s, 3.8 * s), (0.0, 4.8 * s)], (q, roof, mid), metal("#8f8a92", 0.5), 20)
    elif what < 0.6:  # the lift house, a dish
        box((w * 0.34, 1.7, 1.8), (x - w * 0.18, roof + 0.8, mid), skin, 0)
        box((w * 0.38, 0.16, 2.0), (x - w * 0.18, roof + 1.7, mid), stone, 0)
        lathe([(0.0, 0.0), (0.45, 0.16)], (x + w * 0.22, roof + 0.9, mid), paint("#d8d2cc", 0.5), 16, (1.0, 0, 0.3))
        rod((x + w * 0.22, roof - 0.2, mid), (x + w * 0.22, roof + 0.9, mid), 0.05, iron, 6)
    elif what < 0.82:  # chimneys and an aerial
        for k in range(r.randint(2, 4)):
            q = x + (k - 1.5) * w * 0.2
            box((0.5, 1.1, 0.5), (q, roof + 0.4, mid), skin, 0)
            lathe([(0.13, 0), (0.1, 0.4)], (q, roof + 0.95, mid), paint("#a2583c"), 8)
        rod((x + w * 0.38, roof, mid), (x + w * 0.38, roof + 2.4, mid), 0.035, iron, 5)
        for k in range(4):
            rod((x + w * 0.38 - 0.5 + k * 0.08, roof + 1.6 + k * 0.22, mid), (x + w * 0.38 + 0.5 - k * 0.08, roof + 1.6 + k * 0.22, mid), 0.022, iron, 5)
    else:  # somebody's roof garden
        for k in range(5):
            place(leaves(name + "g%d" % k, [(0, 0, 0, 0.5, 0.45, 0.5)], 900, 0.09, ("#4f7038", "#7a9444"), k), (x + (k - 2) * w * 0.17, roof + 0.3, z - 0.4))


# --- Light and camera -------------------------------------------------------

def sun(way, power, color, soft=0.05):
    """`way` points from the sun to the ground, in game axes."""
    light = bpy.data.lights.new("sun", "SUN")
    light.energy, light.color, light.angle = power, lin(color)[:3], soft
    ob = bpy.data.objects.new("sun", light)
    ob.rotation_euler = Vector((way[0], -way[2], way[1])).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(ob)
    return ob


def shoot(x0, x1, y0, y1, px, samples, sky=("#8fa3c4", 0.35), eye=None, eye_z=0.0):
    """Photographs what lies between those corners, straight on; returns RGBA
    as floats. `eye` = (x, y, distance) looks from a point instead, and the
    corners are then measured at the depth `eye_z`."""
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.samples = samples
    s.cycles.use_denoising = True
    s.cycles.max_bounces, s.cycles.diffuse_bounces, s.cycles.transmission_bounces = 6, 3, 4
    s.cycles.sample_clamp_indirect = 3.0
    s.render.film_transparent = True
    s.view_settings.view_transform = "Standard"
    s.world = s.world or bpy.data.worlds.new("w")
    s.world.use_nodes = True
    bg = s.world.node_tree.nodes["Background"]
    bg.inputs[0].default_value, bg.inputs[1].default_value = lin(sky[0]), sky[1]
    w, h = x1 - x0, y1 - y0
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = max(w, h)
    cam.data.clip_end = 500
    cam.location = ((x0 + x1) / 2, -60, (y0 + y1) / 2)
    if eye:  # seen as the player sees it, through a frame at that depth
        ex, ey, away = eye
        cam.data.type = "PERSP"
        cam.data.sensor_width = cam.data.sensor_height = 36
        cam.data.lens = 36 * away / max(w, h)
        cam.data.shift_x, cam.data.shift_y = ((x0 + x1) / 2 - ex) / max(w, h), ((y0 + y1) / 2 - ey) / max(w, h)
        cam.location = (ex, -(eye_z + away), ey)
    cam.rotation_euler = (math.pi / 2, 0, 0)
    s.collection.objects.link(cam)
    s.camera = cam
    r = s.render
    r.resolution_x, r.resolution_y, r.resolution_percentage = int(round(w * px)), int(round(h * px)), 100
    r.image_settings.file_format, r.image_settings.color_mode, r.image_settings.color_depth = "PNG", "RGBA", "16"
    path = os.path.join(os.environ.get("TMPDIR", "/tmp"), "vista%d.png" % os.getpid())
    r.filepath = path
    bpy.ops.render.render(write_still=True)
    img = bpy.data.images.load(path)
    img.colorspace_settings.name = "Non-Color"
    img.alpha_mode = "CHANNEL_PACKED"
    a = np.empty(r.resolution_x * r.resolution_y * 4, np.float32)
    img.pixels.foreach_get(a)
    bpy.data.images.remove(img)
    os.remove(path)
    return a.reshape(r.resolution_y, r.resolution_x, 4)[::-1].copy()


def keep(a, path, quality=86):
    """Saves a picture with clear parts; colours run on under the edge, so it
    never shows a dark or pale line."""
    from scipy.ndimage import distance_transform_edt
    solid = a[..., 3] > 0.5
    near = distance_transform_edt(~solid, return_distances=False, return_indices=True)
    rgb = np.where((a[..., 3] > 0.5)[..., None], a[..., :3], a[near[0], near[1], :3])
    out = np.dstack([rgb, a[..., 3]])
    Image.fromarray((np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA").save(path, quality=quality, method=6, alpha_quality=90, exact=True)


def haze(a, color, strength):
    """Air between us and it. `strength` is one number or one for each row."""
    k = np.asarray(strength, float)
    k = k.reshape(-1, 1, 1) if k.ndim else k
    c = np.array([int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)])
    a[..., :3] = a[..., :3] * (1 - k) + c * k
    return a


def main():
    where, only = sys.argv[1], sys.argv[2].split(",") if len(sys.argv) > 2 else None
    scale = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
    samples = int(sys.argv[4]) if len(sys.argv) > 4 else 48
    import common
    chosen = common.choose(where)
    out = os.environ.get("BAKE_OUT") or os.path.join(HERE, "..", "assets", where)
    os.makedirs(out, exist_ok=True)
    for name, make in __import__(chosen["outside"]).VISTAS.items():
        if only and name not in only:
            continue
        kit.reset()
        kit.begin("vista")
        keep(make(scale, samples), os.path.join(out, name + ".webp"))
        print("painted", name, flush=True)


if __name__ == "__main__":
    main()
