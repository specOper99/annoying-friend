"""Quick look at some rooms:  python art/preview.py out.png living [x] [samples]"""
import importlib
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import bpy
import kit


def camera(x, y=3.9, z=14.2, fov=35, tilt=-0.055):
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.sensor_fit = "VERTICAL"
    cam.data.angle = math.radians(fov)
    cam.location = (x, -z, y)
    cam.rotation_euler = (math.pi / 2 + tilt, 0, 0)
    bpy.context.scene.collection.objects.link(cam)
    bpy.context.scene.camera = cam


def setup(samples):
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.samples = samples
    s.cycles.use_denoising = True
    s.cycles.max_bounces = 5
    s.cycles.diffuse_bounces = 3
    s.view_settings.view_transform = "Standard"
    s.world = bpy.data.worlds.new("w")
    s.world.use_nodes = True
    bg = s.world.node_tree.nodes["Background"]
    import common
    color, power = common.sky_glow()
    bg.inputs[0].default_value = kit.lin(color)
    bg.inputs[1].default_value = power


def tag_random():
    for ob in bpy.data.objects:
        if ob.type == "MESH":
            a = ob.data.attributes.new("rnd", "FLOAT", "POINT")
            a.data.foreach_set("value", [ob.get("rnd", 0.5)] * len(ob.data.vertices))


if __name__ == "__main__":
    out, rooms = sys.argv[1], sys.argv[2].split(",")
    import common
    for name, place in common.SETS.items():
        if rooms[0] in place["modules"]:
            common.choose(name)
    kit.reset()
    for r in rooms:
        importlib.import_module(r).build()
    tag_random()
    for level in (0, 1):
        common.fill_light(level)
    if common.place is not common.SETS["house"]:
        common.key_light()
    setup(int(sys.argv[4]) if len(sys.argv) > 4 else 48)
    camera(float(sys.argv[3]) if len(sys.argv) > 3 else 9.5, *(float(v) for v in sys.argv[5:7]))
    r = bpy.context.scene.render
    r.resolution_x, r.resolution_y = 1280, 720
    r.filepath = os.path.abspath(out)
    bpy.ops.render.render(write_still=True)
