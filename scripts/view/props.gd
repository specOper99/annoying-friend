class_name Props
extends RefCounted
## What a rigged prank looks like to the player.

const WHITE := Color("f8f5f0")
const INK := Color("2b2d42")


static func build_trap(item: String, parent: Node3D) -> void:
	match item:
		"marbles":
			var colors := ["2f63a8", "b0382e", "d9a637", "3f8a5a", "e8e0cc"]
			for i in 16:
				var at := Vector3(sin(i * 2.4) * 0.4, 0.045, 0.1 + cos(i * 1.7) * 0.4)
				var marble := Mk.ball(parent, 0.045, at, Color(colors[i % 5]))
				marble.material_override = Mk.shiny(Color(colors[i % 5]))
		"soap":
			var bar := Mk.box(parent, Vector3(0.24, 0.07, 0.15), Vector3(0, 0.05, 0.15), Color("b7d1b0"))
			bar.rotation.y = 0.4
			for i in 9:
				Mk.ball(parent, 0.03 + 0.015 * (i % 3), Vector3(sin(i * 1.9) * 0.32, 0.03, 0.15 + cos(i * 1.3) * 0.25), Color(1, 1, 1, 0.45))
		"squash":
			for i in 13:
				var ball := Mk.ball(parent, 0.06, Vector3(sin(i * 2.4) * 0.42, 0.06, 0.1 + cos(i * 1.7) * 0.42), Color("27405a"))
				ball.material_override = Mk.shiny(Color("27405a"))
				Mk.ball(ball, 0.014, Vector3(0.02, 0.05, 0.03), Color("f0c63c"))
		"oil":
			# A golden puddle, with the bottle left lying beside it
			for i in 7:
				var pool := Mk.ball(parent, 0.17 + 0.05 * (i % 3), Vector3(sin(i * 2.1) * 0.27, 0.008, 0.18 + cos(i * 1.6) * 0.3), Color("e9b949"))
				pool.scale = Vector3(1.0, 0.05, 0.9)
				pool.material_override = Mk.shiny(Color("e9b949"))
			var flask := Mk.pill(parent, 0.045, 0.24, Vector3(0.36, 0.05, 0.62), Color("c98f2e"))
			flask.rotation = Vector3(0, 0.6, PI / 2)
		"flour", "mix", "chalk":
			# A bucket balanced over the door
			Mk.tube(parent, 0.15, 0.115, 0.26, Vector3(0, 1.98, 0.92), Color("8f9a9c"))
			Mk.tube(parent, 0.158, 0.158, 0.025, Vector3(0, 2.11, 0.92), Color("6d777a"))
			var heap := Mk.ball(parent, 0.13, Vector3(0, 2.11, 0.92), Color("f4ecd8"))
			heap.scale.y = 0.5
			Mk.tube(parent, 0.008, 0.008, 0.2, Vector3(0, 2.18, 0.92), Color("5a4632"))
		"honey", "glue", "syrup", "resin":
			var goo := Color("a4551e") if item == "syrup" else Color("d99a2b") if item == "resin" else Color("e8c23a")
			# Smeared over both handles, with a few drips
			for side: float in [-1.0, 1.0]:
				for blob: Array in [[0.0, 0.0, 0.075], [0.05, 0.03, 0.045], [-0.05, 0.01, 0.05], [0.01, -0.09, 0.035], [-0.03, -0.15, 0.026], [0.02, -0.21, 0.02]]:
					var drop := Mk.ball(parent, blob[2], Vector3(side * 0.1, 1.05 + blob[1], 0.605 + blob[0]), goo)
					drop.material_override = Mk.shiny(goo)
		"pinecones":
			for i in 11:
				var cone := Mk.ball(parent, 0.05, Vector3(sin(i * 2.4) * 0.42, 0.05, 0.1 + cos(i * 1.7) * 0.42), Color("8a5a35").darkened(0.12 * (i % 3)))
				cone.scale = Vector3(1.0, 0.95, 1.5)
				cone.rotation.y = i * 1.3
				for ring: float in [-0.03, 0.0, 0.03]:
					Mk.tube(cone, 0.036, 0.056 - absf(ring) * 0.5, 0.02, Vector3(0, 0, ring), Color("6d4426")).rotation.x = PI / 2
		"net":
			# Spread flat, with floats round the edge and a tripping cord
			var weave := Mk.box(parent, Vector3(1.0, 0.012, 1.3), Vector3(0, 0.02, 0.2), Color.WHITE)
			weave.material_override = net_material(Vector3(7, 9, 1))
			for i in 8:
				var a := i * TAU / 8.0
				var cork := Mk.ball(parent, 0.05, Vector3(cos(a) * 0.5, 0.045, 0.2 + sin(a) * 0.64), Color("d9842f"))
				cork.material_override = Mk.shiny(Color("d9842f"))
			Mk.box(parent, Vector3(0.015, 0.015, 1.9), Vector3(0.62, 0.08, 0.2), Color("cbb27c"))
		"film":
			Mk.box(parent, Vector3(0.02, 2.2, 2.1), Vector3(0, 1.1, 0.4), Color(0.85, 0.95, 1.0, 0.22))
			for y: float in [0.5, 1.1, 1.7]:
				Mk.box(parent, Vector3(0.03, 0.02, 2.1), Vector3(0, y, 0.4), Color(1, 1, 1, 0.35)).rotation.x = 0.12 * (y - 1.0)


## Knotted green mesh, see-through between the cords.
static func net_material(repeat: Vector3) -> StandardMaterial3D:
	var image := Image.create_empty(64, 64, true, Image.FORMAT_RGBA8)
	image.fill(Color("4d8076", 0.0))
	for i in 64:
		for w: int in range(-4, 5):
			image.set_pixel((i + w + 64) % 64, i, Color("3f7268"))
			image.set_pixel((64 - i + w + 64) % 64, i, Color("5b9184"))
	image.generate_mipmaps()
	var m := StandardMaterial3D.new()
	m.albedo_texture = ImageTexture.create_from_image(image)
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	m.uv1_scale = repeat
	return m
