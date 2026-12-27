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
		"film":
			Mk.box(parent, Vector3(0.02, 2.2, 2.1), Vector3(0, 1.1, 0.4), Color(0.85, 0.95, 1.0, 0.22))
			for y: float in [0.5, 1.1, 1.7]:
				Mk.box(parent, Vector3(0.03, 0.02, 2.1), Vector3(0, y, 0.4), Color(1, 1, 1, 0.35)).rotation.x = 0.12 * (y - 1.0)
