class_name Scenery
extends Node3D
## The country a train goes through. The carriage stands still and everything
## else moves past it to the right, the slower the further away it is.

const ART := "res://assets/train/"
const SPEED := 13.0 # metres a second, right beside the line
const GROUND := -1.12
const POLES := 34.0 # metres from one telegraph pole to the next
const SWEEP := 34.0 # how fast the mouth of a tunnel comes by
const OUT := Vector2(-999.0, -998.0)

## name, height above the ground of its foot, depth, tile, share of the speed
const LAYERS := [
	["far", -0.6, -15.4, Vector2(64, 13), 0.022, Color(1, 1, 1)],
	["mid", -1.7, -12.0, Vector2(50, 9.4), 0.13, Color(1, 1, 1)],
	["near", -1.9, -6.2, Vector2(38, 11.9), 0.62, Color(1, 1, 1)],
]

var strips: Array[Dictionary] = [] # everything that is drawn by a shader
var poles: Array[Node3D] = []
var wheels: Array[Dictionary] = []
var rod: Node3D # joins the big wheels of the engine
var rod_at := Vector3.ZERO
var pace := 1.0 # 1 at full speed, 0 when the train has stopped
var gone := 0.0 # metres so far
var dark := OUT # the tunnel, from x to x
var inside_wall: Node3D
var smoke: CPUParticles3D
var flakes: Array[CPUParticles3D] = []


func setup(train: Node3D) -> void:
	for layer: Array in LAYERS:
		var tile: Vector2 = layer[3]
		var quad := QuadMesh.new()
		quad.size = Vector2(110, tile.y)
		var paint := _strip(layer[0], tile, layer[4])
		Mk.add(self, quad, Vector3(10, layer[1] + tile.y / 2.0, layer[2]), paint)
	var floor_ := PlaneMesh.new()
	floor_.size = Vector2(110, 19)
	var track := _strip("track", Vector2(12, 13), 1.0)
	track.set_shader_parameter("ground", true)
	Mk.add(self, floor_, Vector3(10, GROUND, 5.5), track)
	var wall := QuadMesh.new()
	wall.size = Vector2(110, 24)
	var stone := ShaderMaterial.new()
	stone.shader = preload("res://shaders/tunnel.gdshader")
	stone.set_shader_parameter("picture", load(ART + "tunnel.webp"))
	strips.append({"paint": stone, "tile": 16.0, "share": 1.0})
	inside_wall = Mk.add(self, wall, Vector3(10, 10.4, -3.5), stone)
	for i in 3:
		poles.append(_pole())
	for part: Node in get_children():
		if part is MeshInstance3D:
			part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for part: MeshInstance3D in train.find_children("*", "MeshInstance3D", true, false):
		if str(part.name).begins_with("wheel"):
			# Its middle, since the mesh is where it belongs on the train
			var box := part.get_aabb()
			wheels.append({"node": part, "at": box.get_center(), "radius": box.size.y / 2.0})
		elif str(part.name) == "conrod":
			rod = part
			rod_at = part.position
	_build_smoke()
	for one: Array in [[Vector3(4, 5.5, -4.4), Vector3(15, 6.5, 0.6), 70], [Vector3(4, 9.6, 1.0), Vector3(15, 2.4, 0.8), 34]]:
		flakes.append(_flurry(one[0], one[1], one[2]))


func _strip(picture: String, tile: Vector2, share: float) -> ShaderMaterial:
	var paint := ShaderMaterial.new()
	paint.shader = preload("res://shaders/passing.gdshader")
	paint.set_shader_parameter("picture", load(ART + picture + ".webp"))
	paint.set_shader_parameter("tile", tile)
	strips.append({"paint": paint, "tile": tile.x, "share": share})
	return paint


## One pole with its lamp-black wires, which hang to where the next one stands.
func _pole() -> Node3D:
	var pole := Mk.pivot(self, Vector3(0, GROUND, -4.3))
	var wood := Color("4a2f3c")
	var parts: Array[MeshInstance3D] = [Mk.tube(pole, 0.06, 0.09, 8.6, Vector3(0, 4.3, 0), wood)]
	for y: float in [8.2, 7.6]:
		parts.append(Mk.box(pole, Vector3(0.1, 0.1, 1.5), Vector3(0, y, 0), wood))
		var wire := SurfaceTool.new()
		wire.begin(Mesh.PRIMITIVE_TRIANGLE_STRIP)
		for i in 25:
			var k := i / 24.0
			var at := Vector3(-POLES * k, y + 0.1 - 0.75 * 4.0 * k * (1.0 - k), 0.6)
			wire.add_vertex(at + Vector3(0, 0.016, 0))
			wire.add_vertex(at - Vector3(0, 0.016, 0))
		var line := Mk.add(pole, wire.commit(), Vector3.ZERO, null)
		parts.append(line)
	var flat := StandardMaterial3D.new()
	flat.albedo_color = wood
	flat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	flat.cull_mode = BaseMaterial3D.CULL_DISABLED
	for part in parts:
		part.material_override = flat
		part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		part.extra_cull_margin = POLES
	return pole


static func soft(color: Color) -> StandardMaterial3D:
	var glow := GradientTexture2D.new()
	glow.fill = GradientTexture2D.FILL_RADIAL
	glow.fill_from = Vector2(0.5, 0.5)
	glow.fill_to = Vector2(0.5, 0.02)
	glow.gradient = Gradient.new()
	glow.gradient.colors = PackedColorArray([Color(1, 1, 1, 0.6), Color(1, 1, 1, 0.42), Color(1, 1, 1, 0)])
	glow.gradient.offsets = PackedFloat32Array([0.0, 0.45, 1.0])
	var m := StandardMaterial3D.new()
	m.albedo_color = color
	m.albedo_texture = glow
	m.vertex_color_use_as_albedo = true
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	m.billboard_keep_scale = true
	return m


## Steam from the funnel, blown back along the roof.
func _build_smoke() -> void:
	smoke = CPUParticles3D.new()
	smoke.mesh = QuadMesh.new()
	smoke.mesh.size = Vector2(1.5, 1.5)
	smoke.material_override = soft(Color("ffd9cf"))
	smoke.position = Vector3(-13.1, 4.3, -0.3)
	smoke.amount = 54
	smoke.lifetime = 4.6
	smoke.preprocess = 5.0
	smoke.direction = Vector3(0.8, 0.62, 0)
	smoke.spread = 5.0
	smoke.initial_velocity_min = 7.0
	smoke.initial_velocity_max = 8.4
	smoke.gravity = Vector3(0.5, -0.95, 0)
	smoke.angle_max = 360.0
	smoke.scale_amount_min = 0.8
	smoke.scale_amount_max = 1.5
	var swell := Curve.new()
	swell.max_value = 3.0
	swell.add_point(Vector2(0, 0.3))
	swell.add_point(Vector2(0.3, 1.2))
	swell.add_point(Vector2(1, 2.6))
	smoke.scale_amount_curve = swell
	var fade := Gradient.new()
	fade.colors = PackedColorArray([Color(1, 1, 1, 0.9), Color(0.96, 0.9, 1.0, 0.6), Color(0.86, 0.8, 1.0, 0)])
	fade.offsets = PackedFloat32Array([0.0, 0.4, 1.0])
	smoke.color_ramp = fade
	smoke.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(smoke)


func _flurry(at: Vector3, room: Vector3, count: int) -> CPUParticles3D:
	var p := CPUParticles3D.new()
	p.mesh = QuadMesh.new()
	p.mesh.size = Vector2(0.075, 0.075)
	p.material_override = soft(Color("fff4ee"))
	p.position = at
	p.amount = count
	p.lifetime = 3.0
	p.preprocess = 3.0
	p.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	p.emission_box_extents = room
	p.direction = Vector3(1, -0.24, 0)
	p.spread = 7.0
	p.initial_velocity_min = 4.0
	p.initial_velocity_max = 7.5
	p.gravity = Vector3(0, -0.4, 0)
	p.scale_amount_min = 0.5
	p.scale_amount_max = 1.3
	p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(p)
	return p


## How fast the train is going, by the time since somebody pulled the cord.
static func pace_after(seconds: float) -> float:
	if seconds < 1.1:
		return 1.0 - smoothstep(0.0, 1.1, seconds)
	return smoothstep(3.4, 11.0, seconds)


func refresh(sim: GameSim, delta: float) -> void:
	var since := INF
	for spot: Dictionary in sim.level.raw.spots:
		if spot.has("brake") and sim.cooldowns.get(spot.id, 0.0) > 0.0:
			since = GameSim.BRAKE_REST - sim.cooldowns[spot.id]
	pace = pace_after(since)
	var metres := SPEED * pace * delta
	gone += metres
	for strip in strips:
		strip.paint.set_shader_parameter("gone", fposmod(gone * strip.share / strip.tile, 1.0))
		strip.paint.set_shader_parameter("smear", SPEED * pace * strip.share * 0.006)
	for i in poles.size():
		poles[i].position.x = fposmod(gone * 0.95 + i * POLES, POLES * poles.size()) - POLES + 4.0
	for wheel in wheels:
		wheel.turn = fposmod(wheel.get("turn", 0.0) + metres / wheel.radius, TAU)
		var turned := Basis(Vector3.BACK, wheel.turn)
		wheel.node.transform = Transform3D(turned, wheel.at - turned * wheel.at)
	if rod != null and not wheels.is_empty():
		var turn: float = wheels.reduce(func(big: Dictionary, one: Dictionary) -> Dictionary: return one if one.radius > big.radius else big).turn
		rod.position = rod_at + Vector3(-sin(turn), cos(turn) - 1.0, 0) * 0.36
	_go_through(sim.in_tunnel(), delta)
	smoke.speed_scale = 0.35 + 0.65 * pace
	for flurry in flakes:
		flurry.speed_scale = 0.3 + 0.7 * pace


## The mouth comes from the engine's side and sweeps along the carriages.
func _go_through(inside: bool, delta: float) -> void:
	if inside:
		if dark == OUT:
			dark = Vector2(-60.0, -24.0)
		dark.y = minf(dark.y + SWEEP * delta, 200.0)
	elif dark != OUT:
		dark.x = -24.0 if dark.x < -24.0 else dark.x + SWEEP * delta
		dark.y += SWEEP * delta
		if dark.x > 60.0:
			dark = OUT
	for strip in strips:
		strip.paint.set_shader_parameter("tunnel", dark)
	inside_wall.visible = dark != OUT
	for part: CPUParticles3D in [smoke] + flakes:
		part.visible = dark == OUT


## How dark it is on the carriage itself, from 0 to 1.
func gloom() -> float:
	return smoothstep(-2.0, 18.0, dark.y) * (1.0 - smoothstep(2.0, 20.0, dark.x)) if dark != OUT else 0.0
