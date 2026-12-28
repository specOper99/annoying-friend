"""The inside door, shared by every doorway. Lit evenly from both sides, since
it swings between rooms:

    python art/door.py [preview.png]

Built with its hinge at the origin, reaching along x. The cat flap is its own
piece, hung from its top edge.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bake
from kit import *
import kit
import preview

W, TALL = 1.3, 2.18
FLAP = (0.92, 0.56)  # centre and hinge height


def build():
    begin("door", "leaf")
    across, up = wood("#a5693a", "#5c3519"), wood("#a5693a", "#5c3519", "y")
    inset = wood("#8d552c", "#4b2a13", "y")
    brass = metal("#c99a4a")
    iron = gloss("#3a2a20", 0.4)
    t = 0.05
    fx, fy = FLAP
    for x in (0.07, W - 0.07):
        box((0.14, TALL, t), (x, TALL / 2, 0), up, 0.008)
    for y, h in ((TALL - 0.08, 0.16), (1.02, 0.16), (0.68, 0.12)):
        box((W - 0.27, h, t), (W / 2, y, 0), across, 0.008)
    box((0.11, 0.86, t), (W / 2, 1.53, 0), up, 0.008)
    # Bottom panelling, with room for the cat
    box((fx - 0.21 - 0.13, 0.63, t), ((fx - 0.21 + 0.13) / 2, 0.315, 0), up, 0.004)
    box((W - 0.13 - fx - 0.21, 0.63, t), ((fx + 0.21 + W - 0.13) / 2, 0.315, 0), up, 0.004)
    box((0.44, 0.63 - fy, t), (fx, (fy + 0.63) / 2, 0), across, 0.004)
    box((0.44, 0.06, t), (fx, 0.03, 0), across, 0.004)
    for x in (0.365, W - 0.365):
        box((0.46, 0.88, 0.02), (x, 1.53, 0), inset, 0)
    box((W - 0.26, 0.2, 0.02), (W / 2, 0.84, 0), inset, 0)
    for s in (1, -1):
        for x in (0.365, W - 0.365):
            box((0.32, 0.7, 0.014), (x, 1.53, s * 0.014), inset, 0.012)
        box((W - 0.42, 0.1, 0.012), (W / 2, 0.84, s * 0.013), inset, 0.008)
        for dx in (-0.2, 0.2):
            box((0.035, 0.54, 0.018), (fx + dx, 0.31, s * 0.03), iron, 0.006)
        for y in (0.05, fy + 0.01):
            box((0.435, 0.035, 0.018), (fx, y, s * 0.03), iron, 0.006)
        box((0.06, 0.2, 0.012), (W - 0.075, 1.02, s * 0.03), brass, 0.006)
        rod((W - 0.075, 1.05, 0), (W - 0.075, 1.05, s * 0.08), 0.013, brass)
        pillow((0.068, 0.068, 0.05), (W - 0.075, 1.05, s * 0.1), brass, square=1, n=14)
    begin("door", "flap")
    box((0.355, 0.47, 0.018), (fx, 0.3, 0), paint("#5f7f78", 0.5, 0.35), 0.01)
    for s in (1, -1):  # a paw print, so there is no doubt whose it is
        cream = paint("#e6d6b0", 0.6, 0.1)
        pillow((0.09, 0.075, 0.012), (fx, 0.27, s * 0.01), cream, square=1, n=12)
        for dx, dy in ((-0.055, 0.05), (-0.02, 0.078), (0.02, 0.078), (0.055, 0.05)):
            pillow((0.032, 0.04, 0.012), (fx + dx, 0.27 + dy, s * 0.01), cream, square=1, n=10)


HERE_OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "house")


def main():
    kit.reset()
    build()
    for s in (1, -1):
        area((W / 2 + 1.4, 3.4, s * 3.0), (W / 2, 1.0, 0), 190, (2.4, 2.4), "#ffdcb4")
        area((W / 2 - 1.6, 1.2, s * 3.2), (W / 2, 1.0, 0), 45, (2.0, 2.0), "#ffd0a0")
    preview.setup(48)
    preview.camera(2.2, 1.5, 4.4, target=(0.65, 1.05, 0)) if "target" in preview.camera.__code__.co_varnames else preview.camera(0.65, 1.1, 5.0)
    merged = bake.merge()
    obs = list(merged.values())
    if len(sys.argv) > 1:
        preview.render(sys.argv[1]) if hasattr(preview, "render") else None
    size = 1024
    bake.unwrap(obs, lambda ob: 1.0, 0.004)
    color = bake.bake(obs, size, "DIFFUSE", {"COLOR"}, 4)
    light = bake.denoise(bake.bake(obs, size // 2, "DIFFUSE", {"DIRECT", "INDIRECT"}, 64), size)
    shine = bake.denoise(bake.bake(obs, size // 2, "GLOSSY", {"DIRECT", "INDIRECT", "COLOR"}, 32), size)
    x = np.clip(np.nan_to_num(color * light + shine * 0.6), 0, 50)
    x = np.where(x > 0.7, 0.7 + 0.3 * (1 - np.exp(-(x - 0.7) / 0.3)), x)
    srgb = np.where(x <= 0.0031308, x * 12.92, 1.055 * np.maximum(x, 1e-6) ** (1 / 2.4) - 0.055)
    print("mean brightness", srgb.mean())
    Image.fromarray((np.clip(srgb, 0, 1)[::-1] * 255 + 0.5).astype(np.uint8)).save(os.path.join(HERE_OUT, "door.webp"), quality=88, method=6)
    bake.export("door", obs, {"flap": {"x": FLAP[0], "z": 0, "floor": FLAP[1] / bake.common.H}}, HERE_OUT)
    print("door: %d triangles" % sum(len(p.vertices) - 2 for o in obs for p in o.data.polygons))


if __name__ == "__main__":
    main()
