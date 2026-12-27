class_name Props
extends RefCounted
## Furniture, built from primitives. Each builder draws around the origin with
## the floor at y = 0 and the open side of the house towards +z.

const WOOD := Color("9c6644")
const DARK := Color("5c3d2e")
const PALE := Color("e6ccb2")
const WHITE := Color("f8f5f0")
const STEEL := Color("b8c4cc")
const INK := Color("2b2d42")


static func build(kind: String, parent: Node3D) -> void:
	match kind:
		"fridge":
			Mk.box(parent, Vector3(0.95, 1.9, 0.8), Vector3(0, 0.95, -0.4), Color("d8f3dc"))
			Mk.box(parent, Vector3(0.97, 0.03, 0.82), Vector3(0, 1.25, -0.4), Color("95d5b2"))
			Mk.box(parent, Vector3(0.05, 0.4, 0.06), Vector3(0.36, 1.55, 0.03), STEEL)
			Mk.box(parent, Vector3(0.05, 0.5, 0.06), Vector3(0.36, 0.8, 0.03), STEEL)
			Mk.box(parent, Vector3(0.18, 0.22, 0.02), Vector3(-0.15, 1.6, 0.02), Color("ffd166"))
			Mk.box(parent, Vector3(0.14, 0.14, 0.02), Vector3(-0.25, 1.05, 0.02), Color("ef476f"))
		"cupboard":
			Mk.box(parent, Vector3(1.3, 0.85, 0.7), Vector3(0, 0.43, 0), Color("457b9d"))
			Mk.box(parent, Vector3(1.4, 0.08, 0.8), Vector3(0, 0.89, 0.02), PALE)
			for x: float in [-0.32, 0.32]:
				Mk.box(parent, Vector3(0.56, 0.66, 0.03), Vector3(x, 0.44, 0.36), Color("5a93b8"))
				Mk.ball(parent, 0.035, Vector3(x * 0.35, 0.5, 0.4), Color("ffd166"))
			Mk.box(parent, Vector3(1.3, 0.6, 0.35), Vector3(0, 1.95, -0.2), Color("457b9d"))
			Mk.tube(parent, 0.14, 0.11, 0.2, Vector3(-0.35, 1.03, 0), Color("e63946"))
			Mk.tube(parent, 0.05, 0.05, 0.3, Vector3(0.4, 1.08, -0.1), Color("fca311"))
		"pantry":
			Mk.box(parent, Vector3(0.95, 2.0, 0.6), Vector3(0, 1.0, 0), WOOD)
			for x: float in [-0.23, 0.23]:
				Mk.box(parent, Vector3(0.42, 1.8, 0.03), Vector3(x, 1.02, 0.31), Color("bc8a5f"))
				for y: float in [0.6, 0.9, 1.2, 1.5]:
					Mk.box(parent, Vector3(0.3, 0.04, 0.02), Vector3(x, y, 0.34), DARK)
		"tv":
			Mk.box(parent, Vector3(1.2, 0.45, 0.5), Vector3(0, 0.23, 0), DARK)
			Mk.box(parent, Vector3(1.15, 0.72, 0.1), Vector3(0, 0.9, 0), INK)
			var screen := BoxMesh.new()
			screen.size = Vector3(1.03, 0.6, 0.02)
			Mk.add(parent, screen, Vector3(0, 0.9, 0.06), Mk.mat(Color("8ecae6"), 0.8))
		"shelf":
			Mk.box(parent, Vector3(0.95, 0.06, 0.4), Vector3(0, 0.05, 0), WOOD)
			for y: float in [0.6, 1.15, 1.7]:
				Mk.box(parent, Vector3(0.95, 0.05, 0.4), Vector3(0, y, 0), WOOD)
			for x: float in [-0.47, 0.47]:
				Mk.box(parent, Vector3(0.05, 1.72, 0.4), Vector3(x, 0.86, 0), WOOD)
			var colors := ["ef476f", "ffd166", "06d6a0", "118ab2", "f78c6b"]
			for i in 5:
				Mk.box(parent, Vector3(0.1, 0.3 + 0.04 * (i % 3), 0.25), Vector3(-0.32 + i * 0.13, 1.35, 0), Color(colors[i]))
			Mk.tube(parent, 0.12, 0.12, 0.26, Vector3(0.1, 0.76, 0.02), Color("a2d2ff"))
			Mk.ball(parent, 0.13, Vector3(-0.25, 0.75, 0.02), Color("ef476f"))
			Mk.box(parent, Vector3(0.3, 0.2, 0.25), Vector3(-0.15, 0.2, 0.02), Color("ffd166"))
		"couch":
			var cloth := Color("3d8b7d")
			Mk.box(parent, Vector3(2.1, 0.4, 0.95), Vector3(0, 0.25, 0), cloth)
			Mk.box(parent, Vector3(2.1, 0.75, 0.28), Vector3(0, 0.72, -0.45), cloth.darkened(0.1))
			for x: float in [-0.48, 0.48]:
				Mk.box(parent, Vector3(0.9, 0.14, 0.75), Vector3(x, 0.5, 0.08), cloth.lightened(0.15))
			for x: float in [-1.08, 1.08]:
				var arm := Mk.pill(parent, 0.16, 1.0, Vector3(x, 0.62, 0), cloth.darkened(0.05))
				arm.rotation.x = PI / 2
				Mk.box(parent, Vector3(0.24, 0.55, 0.95), Vector3(x, 0.3, 0), cloth.darkened(0.05))
			var cushion := Mk.box(parent, Vector3(0.4, 0.4, 0.14), Vector3(0.72, 0.78, -0.2), Color("ffb703"))
			cushion.rotation = Vector3(-0.3, 0, 0.25)
			Mk.box(parent, Vector3(0.45, 0.05, 0.45), Vector3(-0.9, 0.03, 0.75), Color("d4a373"))
			Mk.tube(parent, 0.05, 0.05, 0.13, Vector3(1.15, 0.86, 0.25), Color("e63946"))
		"curtain":
			Mk.box(parent, Vector3(1.3, 1.3, 0.04), Vector3(0, 1.55, -0.3), Color("bde0fe"))
			Mk.box(parent, Vector3(1.5, 0.06, 0.06), Vector3(0, 2.55, 0.05), DARK)
			for i in 7:
				if i in [2, 3, 4]:
					continue
				Mk.pill(parent, 0.13, 2.4, Vector3(-0.6 + i * 0.2, 1.3, 0.05), Color("9d4edd"))
			for i in 3:
				Mk.pill(parent, 0.13, 2.4, Vector3(-0.2 + i * 0.13, 1.3, 0.05), Color("b16ae8"))
		"phone":
			Mk.box(parent, Vector3(0.6, 0.06, 0.45), Vector3(0, 0.82, 0), WOOD)
			for x: float in [-0.25, 0.25]:
				Mk.box(parent, Vector3(0.05, 0.8, 0.35), Vector3(x, 0.4, 0), DARK)
			Mk.box(parent, Vector3(0.3, 0.12, 0.24), Vector3(0, 0.9, 0), Color("e63946"))
			Mk.box(parent, Vector3(0.4, 0.06, 0.08), Vector3(0, 1.0, 0), Color("c1121f"))
		"basket":
			Mk.tube(parent, 0.4, 0.3, 0.5, Vector3(0, 0.25, 0), Color("ddb892"))
			Mk.tube(parent, 0.43, 0.43, 0.07, Vector3(0, 0.5, 0), Color("b08968"))
			Mk.ball(parent, 0.2, Vector3(-0.12, 0.5, 0.05), Color("ef476f"))
			Mk.ball(parent, 0.18, Vector3(0.15, 0.52, 0), Color("ffd166"))
			Mk.ball(parent, 0.16, Vector3(0.02, 0.52, 0.18), WHITE)
		"understairs":
			Mk.box(parent, Vector3(0.75, 1.5, 0.05), Vector3(0, 0.75, 0.53), Color("6d9b85"))
			Mk.box(parent, Vector3(0.6, 1.3, 0.04), Vector3(0, 0.75, 0.56), Color("92c4ab"))
			Mk.ball(parent, 0.045, Vector3(-0.22, 0.75, 0.6), Color("ffd166"))
		"doormat":
			Mk.box(parent, Vector3(0.95, 0.04, 0.8), Vector3(0, 0.02, 0), Color("bc6c25"))
			Mk.box(parent, Vector3(0.75, 0.05, 0.6), Vector3(0, 0.02, 0), Color("dda15e"))
		"front_door":
			Mk.box(parent, Vector3(0.1, 2.3, 1.3), Vector3(0.52, 1.15, -0.3), Color("fefae0"))
			Mk.box(parent, Vector3(0.12, 2.1, 1.05), Vector3(0.5, 1.05, -0.3), Color("d62828"))
			Mk.ball(parent, 0.07, Vector3(0.4, 1.0, 0.1), Color("ffd166"))
		"shower":
			Mk.box(parent, Vector3(1.3, 0.15, 1.1), Vector3(0, 0.08, 0), WHITE)
			var glass := Color(0.75, 0.93, 1.0, 0.28)
			Mk.box(parent, Vector3(1.3, 1.9, 0.03), Vector3(0, 1.1, 0.53), glass)
			Mk.box(parent, Vector3(0.03, 1.9, 1.1), Vector3(-0.64, 1.1, 0), glass)
			Mk.box(parent, Vector3(0.03, 1.9, 1.1), Vector3(0.64, 1.1, 0), glass)
			Mk.box(parent, Vector3(0.06, 2.1, 0.06), Vector3(0, 1.1, -0.5), STEEL)
			Mk.box(parent, Vector3(0.06, 0.06, 0.4), Vector3(0, 2.25, -0.3), STEEL)
			Mk.tube(parent, 0.06, 0.18, 0.1, Vector3(0, 2.2, -0.1), STEEL)
		"sink":
			Mk.tube(parent, 0.1, 0.16, 0.75, Vector3(0, 0.38, 0), WHITE)
			Mk.tube(parent, 0.36, 0.22, 0.2, Vector3(0, 0.82, 0.05), WHITE)
			Mk.box(parent, Vector3(0.05, 0.2, 0.05), Vector3(0, 1.0, -0.18), STEEL)
			Mk.box(parent, Vector3(0.8, 0.9, 0.05), Vector3(0, 1.7, -0.4), Color("ffd166"))
			Mk.box(parent, Vector3(0.68, 0.78, 0.06), Vector3(0, 1.7, -0.39), Color("dff6ff"))
			Mk.tube(parent, 0.05, 0.05, 0.13, Vector3(0.25, 0.98, 0.05), Color("06d6a0"))
			Mk.box(parent, Vector3(0.02, 0.2, 0.02), Vector3(0.25, 1.1, 0.05), Color("ef476f"))
		"cabinet":
			Mk.box(parent, Vector3(0.75, 1.0, 0.4), Vector3(0, 0.5, 0), Color("f4f1de"))
			for y: float in [0.27, 0.72]:
				Mk.box(parent, Vector3(0.65, 0.38, 0.03), Vector3(0, y, 0.21), Color("ffc8dd"))
				Mk.ball(parent, 0.035, Vector3(0, y, 0.24), STEEL)
			for i in 3:
				Mk.pill(parent, 0.09, 0.42, Vector3(-0.2 + i * 0.2, 1.1, 0), [Color("ffafcc"), Color("a2d2ff"), Color("cdb4db")][i]).rotation.x = PI / 2
		"film":
			for z: float in [-0.72]:
				Mk.box(parent, Vector3(0.24, 2.2, 0.08), Vector3(0, 1.1, z), WHITE)
		"toybox":
			Mk.box(parent, Vector3(0.95, 0.5, 0.6), Vector3(0, 0.25, 0), Color("f72585"))
			Mk.box(parent, Vector3(1.0, 0.1, 0.65), Vector3(0, 0.55, 0), Color("ffca3a"))
			Mk.box(parent, Vector3(0.15, 0.52, 0.62), Vector3(0, 0.26, 0), Color("ffca3a"))
			var hat := Mk.tube(parent, 0.0, 0.15, 0.35, Vector3(0.25, 0.77, 0), Color("4cc9f0"))
			hat.rotation.z = -0.2
		"bed":
			Mk.box(parent, Vector3(2.4, 0.3, 1.25), Vector3(0, 0.25, 0), WOOD)
			Mk.box(parent, Vector3(2.3, 0.25, 1.15), Vector3(0, 0.5, 0), WHITE)
			Mk.box(parent, Vector3(0.12, 1.2, 1.3), Vector3(-1.2, 0.6, 0), DARK)
			Mk.box(parent, Vector3(0.12, 0.7, 1.3), Vector3(1.2, 0.35, 0), DARK)
			Mk.box(parent, Vector3(1.3, 0.12, 1.2), Vector3(0.48, 0.62, 0), Color("4361ee"))
			Mk.box(parent, Vector3(0.2, 0.13, 1.21), Vector3(-0.1, 0.63, 0), Color("a5b4fc"))
			Mk.pill(parent, 0.18, 0.95, Vector3(-0.85, 0.68, 0), Color("fff1e6")).rotation.x = PI / 2
		"wardrobe":
			Mk.box(parent, Vector3(1.3, 2.2, 0.7), Vector3(0, 1.1, 0), Color("7f5539"))
			for x: float in [-0.32, 0.32]:
				Mk.box(parent, Vector3(0.58, 1.95, 0.04), Vector3(x, 1.1, 0.36), Color("b08968"))
				Mk.ball(parent, 0.045, Vector3(x * 0.25, 1.1, 0.41), Color("ffd166"))
			Mk.box(parent, Vector3(0.6, 0.3, 0.4), Vector3(0.2, 2.35, 0), Color("e07a5f"))
		"desk":
			Mk.box(parent, Vector3(1.9, 0.07, 0.65), Vector3(0.5, 0.8, 0), PALE)
			Mk.box(parent, Vector3(0.55, 0.75, 0.55), Vector3(0, 0.4, 0), WOOD)
			for y: float in [0.25, 0.55]:
				Mk.box(parent, Vector3(0.45, 0.24, 0.03), Vector3(0, y, 0.29), PALE)
				Mk.ball(parent, 0.03, Vector3(0, y, 0.32), DARK)
			Mk.box(parent, Vector3(0.07, 0.78, 0.55), Vector3(1.38, 0.39, 0), WOOD)
			Mk.tube(parent, 0.02, 0.02, 0.45, Vector3(-0.2, 1.05, -0.1), INK)
			Mk.tube(parent, 0.08, 0.2, 0.2, Vector3(-0.2, 1.32, -0.1), Color("ffb703"))
		"laptop":
			Mk.box(parent, Vector3(0.5, 0.03, 0.34), Vector3(0, 0.86, 0.05), STEEL)
			var lid := BoxMesh.new()
			lid.size = Vector3(0.5, 0.34, 0.02)
			Mk.add(parent, lid, Vector3(0, 1.03, -0.14), Mk.mat(Color("cdeffd"), 0.7)).rotation.x = -0.2
		"plant":
			Mk.tube(parent, 0.4, 0.28, 0.55, Vector3(0, 0.28, 0), Color("e76f51"))
			for i in 9:
				var leaf := Mk.pill(parent, 0.17, 1.2, Vector3(cos(i * 0.7) * 0.32, 1.05 + 0.12 * (i % 4), sin(i * 0.7) * 0.25), Color("2a9d5c") if i % 2 else Color("52b788"))
				leaf.rotation = Vector3(sin(i * 0.7) * 0.5, 0, -cos(i * 0.7) * 0.6)


## What a rigged prank looks like to the player.
static func build_trap(item: String, parent: Node3D) -> void:
	match item:
		"marbles":
			var colors := ["3a86ff", "ff006e", "ffbe0b", "8338ec", "06d6a0"]
			for i in 14:
				var at := Vector3(sin(i * 2.4) * 0.4, 0.06, cos(i * 1.7) * 0.4)
				Mk.ball(parent, 0.06, at, Color(colors[i % 5]))
		"soap":
			Mk.box(parent, Vector3(0.28, 0.09, 0.18), Vector3(0, 0.08, 0.1), Color("80ed99"))
			for i in 6:
				Mk.ball(parent, 0.05 + 0.02 * (i % 3), Vector3(sin(i * 1.9) * 0.3, 0.06, cos(i * 1.3) * 0.25), Color(1, 1, 1, 0.7))
		"film":
			Mk.box(parent, Vector3(0.03, 2.1, 2.1), Vector3(0, 1.1, 0.4), Color(0.8, 0.95, 1.0, 0.35))
