class_name Debris
extends Node3D
## Loose things that really bounce, roll and get kicked about: marbles, foam
## balls, ice, a falling bucket. Only for show: the game's rules never look here,
## so a replay plays out the same however they land.

const MOST := 90
const STAY := 7.0

var pieces: Array[Dictionary] = []
var feet: Dictionary = {} # someone's view -> the body that kicks things for them
var rng := RandomNumberGenerator.new()


func setup(level: LevelData) -> void:
	for room: Dictionary in level.raw.rooms:
		var wide: float = room.x[1] - room.x[0]
		var middle: float = (room.x[0] + room.x[1]) / 2.0
		var y: float = room.floor * LevelData.FLOOR_HEIGHT
		_solid(Vector3(wide, 0.4, 4.0), Vector3(middle, y - 0.2, -0.5))
		_solid(Vector3(wide, 2.6, 0.4), Vector3(middle, y + 1.3, -2.7))
	_solid(Vector3(60, 0.4, 20), Vector3(10, -0.52, 8.0)) # the ground in front


func _solid(size: Vector3, at: Vector3) -> void:
	var body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	shape.shape = BoxShape3D.new()
	shape.shape.size = size
	body.add_child(shape)
	body.position = at
	add_child(body)


## Whoever walks through the mess kicks it out of the way.
func walk(views: Array) -> void:
	for view: Node3D in views:
		if not feet.has(view):
			var body := AnimatableBody3D.new()
			body.sync_to_physics = false
			var shape := CollisionShape3D.new()
			shape.shape = CapsuleShape3D.new()
			shape.shape.radius = 0.24
			shape.shape.height = 1.2
			body.add_child(shape)
			add_child(body)
			feet[view] = body
		feet[view].position = view.position + Vector3(0, 0.6 if view.visible else -30.0, 0)


func _physics_process(delta: float) -> void:
	for i in range(pieces.size() - 1, -1, -1):
		var piece := pieces[i]
		piece.left -= delta
		if piece.left < 0.5:
			piece.look.scale = Vector3.ONE * maxf(0.01, piece.left * 2.0)
		if piece.left <= 0.0 or piece.body.position.y < -6.0:
			piece.body.queue_free()
			pieces.remove_at(i)


func clear() -> void:
	for piece in pieces:
		piece.body.queue_free()
	pieces.clear()


## Throws `count` pieces up from a point. `push` is how hard, in metres a second.
func burst(what: String, at: Vector3, count: int, colors: Array, push := 2.4) -> void:
	for i in count:
		var angle := rng.randf() * TAU
		var body := _piece(what, Color(colors[i % colors.size()]))
		body.position = at + Vector3(rng.randf_range(-0.2, 0.2), rng.randf_range(0.0, 0.25), rng.randf_range(-0.2, 0.2))
		body.linear_velocity = Vector3(cos(angle) * push * rng.randf_range(0.3, 1.0), push * rng.randf_range(0.6, 1.5), sin(angle) * push * 0.45)
		body.angular_velocity = Vector3(rng.randf_range(-9, 9), rng.randf_range(-9, 9), rng.randf_range(-9, 9))


## One thing let go, to fall and clatter.
func drop(what: String, at: Vector3, color: String, spin := Vector3.ZERO, push := Vector3.ZERO) -> void:
	var body := _piece(what, Color(color))
	body.position = at
	body.angular_velocity = spin
	body.linear_velocity = push


func _piece(what: String, color: Color) -> RigidBody3D:
	if pieces.size() >= MOST:
		pieces.pop_front().body.queue_free()
	var body := RigidBody3D.new()
	var shape := CollisionShape3D.new()
	var look := Node3D.new()
	body.add_child(look)
	body.add_child(shape)
	body.physics_material_override = PhysicsMaterial.new()
	body.physics_material_override.friction = 0.5
	var bounce := 0.45
	var r: float = {"marble": 0.05, "foam": 0.1, "sheet": 0.06, "squash": 0.065, "blob": 0.05, "cone": 0.07, "straw": 0.02, "mud": 0.055, "mango": 0.07}.get(what, 0.0)
	if r > 0.0:
		shape.shape = SphereShape3D.new()
		shape.shape.radius = r
	match what:
		"marble", "squash":
			Mk.ball(look, r, Vector3.ZERO, color).material_override = Mk.glossy(color)
			bounce = 0.55 if what == "marble" else 0.72
		"foam":
			Mk.ball(look, r, Vector3.ZERO, color)
			bounce = 0.6
			body.linear_damp = 0.6
		"sheet":
			# Crumpled linen
			for i in 3:
				var fold := Mk.ball(look, 0.12, Vector3(0.05 * (i - 1), 0.02 * (i % 2), 0.03 * sin(i * 2.0)), color.darkened(0.05 * i))
				fold.scale = Vector3(1.0, 0.24, 0.75)
				fold.rotation = Vector3(0.3 * (i - 1), i * 0.9, 0.35 * (1 - i))
			bounce = 0.05
			body.linear_damp = 1.4
		"blob":
			Mk.ball(look, r, Vector3.ZERO, color).material_override = Mk.glossy(color)
			bounce = 0.05
			body.linear_damp = 0.5
		"mud":
			Mk.ball(look, r, Vector3.ZERO, color).scale = Vector3(1.25, 0.75, 1.0)
			bounce = 0.02
			body.linear_damp = 0.6
			body.angular_damp = 6.0
		"straw":
			var stalk := Mk.pill(look, 0.009, 0.24, Vector3.ZERO, color)
			stalk.rotation = Vector3(PI / 2, rng.randf() * TAU, 0)
			bounce = 0.0
			body.linear_damp = 1.8
			body.angular_damp = 3.0
		"mango":
			var stone := Mk.ball(look, r, Vector3.ZERO, color)
			stone.scale = Vector3(1.25, 0.9, 0.85)
			stone.material_override = Mk.glossy(color)
			bounce = 0.35
			body.angular_damp = 1.5
		"coil":
			shape.shape = SphereShape3D.new()
			shape.shape.radius = 0.1
			for i in 6:
				var ring := TorusMesh.new()
				ring.inner_radius = 0.075
				ring.outer_radius = 0.1
				ring.rings = 18
				ring.ring_segments = 6
				Mk.add(look, ring, Vector3(0, 0.05 * (i - 2.5), 0), Mk.glossy(color)).rotation.x = 0.16
			bounce = 0.8
		"cone":
			var cone := Mk.ball(look, r, Vector3.ZERO, color)
			cone.scale = Vector3(0.85, 0.85, 1.3)
			body.angular_damp = 2.5
		"ice":
			shape.shape = BoxShape3D.new()
			shape.shape.size = Vector3.ONE * 0.12
			Mk.box(look, Vector3.ONE * 0.12, Vector3.ZERO, color).material_override = Mk.glossy(color)
			body.physics_material_override.friction = 0.08
			bounce = 0.25
		"soap":
			shape.shape = BoxShape3D.new()
			shape.shape.size = Vector3(0.24, 0.08, 0.15)
			Mk.box(look, Vector3(0.24, 0.08, 0.15), Vector3.ZERO, color).material_override = Mk.glossy(color)
			body.physics_material_override.friction = 0.05
			bounce = 0.3
		"bucket":
			shape.shape = CylinderShape3D.new()
			shape.shape.radius = 0.15
			shape.shape.height = 0.26
			Mk.tube(look, 0.15, 0.115, 0.26, Vector3.ZERO, color)
			Mk.tube(look, 0.158, 0.158, 0.025, Vector3(0, 0.13, 0), color.darkened(0.3))
			Mk.tube(look, 0.14, 0.14, 0.01, Vector3(0, 0.14, 0), Color("f4ecd8"))
			bounce = 0.35
	body.physics_material_override.bounce = bounce
	for part: MeshInstance3D in look.find_children("*", "MeshInstance3D", true, false):
		part.layers = 1 | 1024
	add_child(body)
	pieces.append({"body": body, "look": look, "left": STAY + rng.randf() * 1.5})
	return body
