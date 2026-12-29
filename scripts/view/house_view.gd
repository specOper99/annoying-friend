class_name HouseView
extends Node3D
## Shows the pre-lit house made by art/bake.py and keeps its props in step
## with the simulation. Each prop is a node named after its spot.

const H := LevelData.FLOOR_HEIGHT
const LINK_Z := -1.3

## Render layers, one per storey, so that a shadow stays on its own floor.
const STOREY_LAYER := 16
## People have a layer of their own, for the lamps that only light them.
const PEOPLE := 1024
const STAR := preload("res://shaders/star.gdshader")
const ROOM := preload("res://shaders/room.gdshader")
const BEAM := preload("res://shaders/beam.gdshader")

var level: LevelData
var mood: Dictionary = {} # how this place is lit, from data/moods.json
var suns: Array[DirectionalLight3D] = [] # one per storey: these cast the shadows
var live: Array[Dictionary] = [] # lamps that flicker, and the rooms they light
var chosen := "" # the prop you are about to use
var chosen_mix := 0.0
var pointed: Dictionary = {} # what the mouse is on, which comes first
var edge: MeshInstance3D # the outline round it
var ring: MeshInstance3D # marks a bare patch of floor instead
var mask: MeshInstance3D # keeps the outline off the prop itself
var edges: Dictionary = {} # mesh -> its grown shape, made when first needed
var art: String # folder of this place
var front: String # the part that is outside every room
var spot_nodes: Dictionary = {}
var rest: Dictionary = {} # where each prop stands when nothing shakes it
var fumes: Dictionary = {} # machine id -> the cloud over it at full power
var markers: Dictionary = {}
var traps: Dictionary = {}
var room_materials: Dictionary = {}
var shades: Dictionary = {} # room id -> how bright it is shown just now
var beams: Array[Dictionary] = [] # light seen in the air of a room
var lamps: Dictionary = {} # room id -> the light that falls on characters there
var clock := 0.0
var doors: Array[DoorView] = []
var door_hinge: Node3D
var doorway: Node3D
var scenery: Scenery # only on a train
var carrier := "" # what Baz is riding on, if anything


func setup(level_data: LevelData) -> void:
	level = level_data
	art = "res://assets/%s/" % level.raw.get("place", "house")
	front = level.raw.get("front", "shell")
	mood = JSON.parse_string(FileAccess.get_file_as_string("res://data/moods.json"))[level.raw.get("place", "house")]
	for room: Dictionary in level.raw.rooms:
		_load_room(room.id, int(room.floor))
	_load_room(front, -1)
	_build_backdrop()
	if level.raw.has("tunnels"):
		scenery = Scenery.new()
		add_child(scenery)
		scenery.setup(self)
	if level.entrance == "front_door":
		_build_door()
	for spot: Dictionary in level.raw.spots:
		if spot.get("door", false):
			var view := DoorView.new()
			add_child(view)
			view.setup(spot, level, _room_material(load(DoorView.ART + ".webp")))
			for part: MeshInstance3D in view.leaf.find_children("*", "MeshInstance3D", true, false):
				part.layers = 1 | STOREY_LAYER << int(spot.floor)
			doors.append(view)
		_build_marker(spot)
	for room: Dictionary in level.raw.rooms:
		_build_lamp(room)
	_build_light()
	_build_air()
	if level.raw.get("night", false):
		_build_night()


## The textures already contain the light, so they are shown exactly as painted.
func _picture_material(texture: Texture2D) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.albedo_texture = texture
	m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	return m


func _room_material(texture: Texture2D, shaded := true) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = ROOM
	m.set_shader_parameter("picture", texture)
	m.set_shader_parameter("shade", Color.WHITE)
	if shaded:
		m.set_shader_parameter("shadow", Vector3(mood.shadow[0], mood.shadow[1], mood.shadow[2]))
	return m


## `storey` is -1 for the part outside every room, where nobody walks.
func _load_room(room: String, storey: int) -> void:
	var material := _room_material(load(art + room + ".webp"), storey >= 0)
	room_materials[room] = material
	shades[room] = Color.WHITE
	var scene: Node3D = load(art + room + ".glb").instantiate()
	add_child(scene)
	for part: MeshInstance3D in scene.find_children("*", "MeshInstance3D", true, false):
		part.material_override = material
		part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if storey >= 0:
			part.layers = 1 | STOREY_LAYER << storey
		if level.spots.has(str(part.name)):
			spot_nodes[str(part.name)] = part
			rest[str(part.name)] = part.position


## The front door is part of the wall. For visitors, a loose door swings into
## the hall, and an open doorway with a glimpse of the garden stands in for it.
func _build_door() -> void:
	door_hinge = Mk.pivot(self, Vector3(19.8, 0, -0.6))
	var red := Color("6a1c12")
	Mk.box(door_hinge, Vector3(0.05, 2.08, 1.0), Vector3(0, 1.05, 0.5), red)
	for side: float in [-1.0, 1.0]:
		for z: float in [0.28, 0.72]:
			Mk.box(door_hinge, Vector3(0.016, 0.6, 0.32), Vector3(side * 0.03, 0.5, z), red.darkened(0.18))
			Mk.box(door_hinge, Vector3(0.016, 0.44, 0.32), Vector3(side * 0.03, 1.15, z), red.darkened(0.18))
		Mk.box(door_hinge, Vector3(0.016, 0.34, 0.74), Vector3(side * 0.03, 1.74, 0.5), Color("a87f45"))
		for z: float in [0.32, 0.5, 0.68]:
			Mk.box(door_hinge, Vector3(0.024, 0.34, 0.025), Vector3(side * 0.03, 1.74, z), red)
		Mk.ball(door_hinge, 0.04, Vector3(side * 0.07, 1.0, 0.92), Color("c99a4a"))
	var dusk := Gradient.new()
	dusk.offsets = [0.0, 0.62, 0.7, 0.72, 1.0]
	dusk.colors = [Color("a08a94"), Color("e2b184"), Color("e8c08c"), Color("55663a"), Color("7d8a4c")]
	var view := GradientTexture2D.new()
	view.gradient = dusk
	view.fill_from = Vector2(0, 0)
	view.fill_to = Vector2(0, 1)
	var quad := QuadMesh.new()
	quad.size = Vector2(1.04, 2.14)
	quad.orientation = PlaneMesh.FACE_X
	doorway = Mk.pivot(self, Vector3(19.86, 0, -0.1))
	var glimpse := Mk.add(doorway, quad, Vector3(0, 1.06, 0), _picture_material(view))
	glimpse.rotation.y = PI
	var cream := Color("c9b78f")
	for z: float in [-0.56, 0.56]:
		Mk.box(doorway, Vector3(0.1, 2.2, 0.12), Vector3(0, 1.1, z), cream)
	Mk.box(doorway, Vector3(0.1, 0.13, 1.28), Vector3(0, 2.2, 0), cream)
	swing_door(false, 1.0)


func swing_door(open: bool, delta: float) -> void:
	if door_hinge == null:
		return
	door_hinge.rotation.y = lerpf(door_hinge.rotation.y, -1.75 if open else 0.0, minf(1.0, delta * 7.0))
	door_hinge.visible = door_hinge.rotation.y < -0.03
	doorway.visible = door_hinge.visible
	spot_nodes.front_door.visible = not doorway.visible


func _build_backdrop() -> void:
	var quad := QuadMesh.new()
	quad.size = Vector2(84, 31.5)
	var paint := ShaderMaterial.new()
	paint.shader = preload("res://shaders/sky.gdshader")
	paint.set_shader_parameter("picture", load(art + "backdrop.webp"))
	if mood.has("water"):
		paint.set_shader_parameter("water", Vector2(mood.water[0], mood.water[1]))
	var sky := Mk.add(self, quad, Vector3(10, 9.6, -16), paint)
	sky.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for one: Dictionary in mood.get("layers", []):
		_layer(one)


## Trees, rooftops and grass: pictures that stand between the sky and the set,
## or right in front of it. `x` and `y` are what they cover, in metres.
func _layer(one: Dictionary) -> void:
	var sheet := QuadMesh.new()
	sheet.size = Vector2(absf(one.x[1] - one.x[0]), one.y[1] - one.y[0])
	var paint := ShaderMaterial.new()
	paint.shader = preload("res://shaders/layer.gdshader")
	paint.set_shader_parameter("picture", load(art + one.picture + ".webp"))
	paint.set_shader_parameter("size", sheet.size)
	paint.set_shader_parameter("sway", one.get("sway", 0.0))
	paint.set_shader_parameter("hangs", one.get("hangs", false))
	paint.set_shader_parameter("flicker", one.get("flicker", 0.0))
	paint.render_priority = one.get("order", -2) # before lamps, smoke and rain
	var node := Mk.add(self, sheet, Vector3((one.x[0] + one.x[1]) / 2.0, (one.y[0] + one.y[1]) / 2.0, one.z), paint)
	node.scale.x = signf(one.x[1] - one.x[0]) # from right to left: the other way round
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


## Only the characters react to these; the rooms are already lit.
func _build_lamp(room: Dictionary) -> void:
	var lamp := OmniLight3D.new()
	lamp.position = Vector3((room.x[0] + room.x[1]) / 2.0, room.floor * H + 2.25, 1.3)
	lamp.omni_range = 5.5
	lamp.omni_attenuation = 0.8
	lamp.light_color = Color("ffcf9a")
	for one: Array in mood.pendants:
		if one[1] == room.floor and one[0] > room.x[0] and one[0] < room.x[1]:
			lamp.light_color = Color(str(one[2])).lerp(Color.WHITE, 0.2)
	lamp.light_energy = 2.0
	lamp.light_cull_mask = PEOPLE
	add_child(lamp)
	lamps[room.id] = lamp


## The light that falls on people, and the shadows they throw into the rooms.
func _build_light() -> void:
	var storeys := 0
	for room: Dictionary in level.raw.rooms:
		storeys = maxi(storeys, int(room.floor) + 1)
	for i in storeys:
		var sun := DirectionalLight3D.new()
		sun.rotation_degrees = Vector3(-52, -50, 0)
		sun.light_color = Color(str(mood.key))
		sun.light_energy = mood.energy
		sun.light_cull_mask = STOREY_LAYER << i
		sun.shadow_caster_mask = STOREY_LAYER << i
		sun.shadow_enabled = true
		sun.shadow_blur = 2.2
		sun.shadow_opacity = 0.95
		sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
		sun.directional_shadow_max_distance = 34.0
		add_child(sun)
		suns.append(sun)
	# A cool edge from behind lifts everyone off the wall.
	var rim := DirectionalLight3D.new()
	rim.rotation_degrees = Vector3(-28, 158, 0)
	rim.light_color = Color(str(mood.rim))
	rim.light_energy = mood.rim_energy
	rim.light_cull_mask = PEOPLE
	add_child(rim)
	for one: Dictionary in mood.live:
		var lamp := one.duplicate()
		lamp.color = Color(str(one.color))
		lamp.slot = live.filter(func(other: Dictionary) -> bool: return other.room == one.room).size()
		live.append(lamp)
	edge = MeshInstance3D.new()
	edge.material_override = ShaderMaterial.new()
	edge.material_override.shader = preload("res://shaders/outline.gdshader")
	edge.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	edge.material_override.render_priority = 2
	mask = MeshInstance3D.new()
	mask.material_override = ShaderMaterial.new()
	mask.material_override.shader = preload("res://shaders/outline_mask.gdshader")
	mask.material_override.render_priority = 1
	mask.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mask)
	ring = MeshInstance3D.new()
	ring.mesh = PlaneMesh.new()
	ring.mesh.size = Vector2(1.3, 1.5)
	ring.material_override = ShaderMaterial.new()
	ring.material_override.shader = preload("res://shaders/ring.gdshader")
	ring.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(ring)
	add_child(edge)


## Moves someone, with everything they wear and hold, to the light of a storey.
static func light_up(who: Node3D, storey: int) -> void:
	if who.get_meta("storey", -1) == storey:
		return
	who.set_meta("storey", storey)
	for part: Node in who.find_children("*", "GeometryInstance3D", true, false):
		if part is MeshInstance3D:
			part.layers = 1 | PEOPLE | STOREY_LAYER << storey


## Beams under the lamps, haloes, dust in the light, and the weather.
func _build_air() -> void:
	for one: Array in mood.pendants:
		var top: float = one[1] * H + 2.38
		_beam(Vector3(one[0], top - 1.12, -0.86), Vector2(3.6, 2.3), str(one[2]), 0.2, 0)
		_beam(Vector3(one[0], top + 0.04, -0.5), Vector2(1.5, 1.2), str(one[2]), 0.42, 1)
		var dust := _specks(Color(1.0, 0.86, 0.66), 7, 0.007, 9.0)
		dust.position = Vector3(one[0], top - 1.1, -0.3)
		dust.emission_box_extents = Vector3(1.1, 0.8, 0.5)
		dust.spread = 180.0
		dust.initial_velocity_min = 0.02
		dust.initial_velocity_max = 0.07
	for one: Array in mood.glows:
		_beam(Vector3(one[0], one[1], one[2] + 0.1), Vector2.ONE * one[3], str(one[4]), 0.4, 1)
	for at: Array in mood.get("smoke", []):
		_smoke(Vector3(at[0], at[1], at[2]))
	if mood.weather == "sun":
		# The last light catching the ripples
		var glints := _specks(Color(1.0, 0.8, 0.55), 40, 0.022, 0.9)
		glints.position = Vector3(10, -0.32, 6.6)
		glints.emission_box_extents = Vector3(15, 0.0, 1.5)
	if mood.weather == "rain":
		for sheet: Array in [[-6.0, 0.2, 3.4], [-3.4, 0.28, 2.2], [3.4, 0.34, 1.3]]:
			var quad := QuadMesh.new()
			quad.size = Vector2(60, 24)
			var wet := ShaderMaterial.new()
			wet.shader = preload("res://shaders/rain.gdshader")
			wet.set_shader_parameter("tone", Color(str(mood.rain)))
			wet.set_shader_parameter("strength", sheet[1])
			wet.set_shader_parameter("density", sheet[2])
			if sheet[0] < 0.0: # behind the house, so it needs no gap
				wet.set_shader_parameter("dry", Vector4.ZERO)
			Mk.add(self, quad, Vector3(10, 9, sheet[0]), wet)
		# Drops bursting on the ground in front
		var drops := _specks(Color(str(mood.rain)), 46, 0.016, 0.34)
		drops.position = Vector3(10, -0.2, 5.0)
		drops.emission_box_extents = Vector3(17, 0.0, 2.4)
		drops.spread = 40.0
		drops.initial_velocity_min = 0.5
		drops.initial_velocity_max = 1.1
		drops.gravity = Vector3(0, -5, 0)


## A thin plume from a chimney, leaning with the breeze.
func _smoke(at: Vector3) -> void:
	var plume := CPUParticles3D.new()
	plume.mesh = QuadMesh.new()
	plume.mesh.size = Vector2(0.55, 0.55)
	plume.material_override = Scenery.soft(Color("ffe2c4", 0.5))
	plume.position = at
	plume.amount = 14
	plume.lifetime = 5.0
	plume.preprocess = 5.0
	plume.direction = Vector3(-0.35, 1, 0)
	plume.spread = 7.0
	plume.initial_velocity_min = 0.4
	plume.initial_velocity_max = 0.6
	plume.gravity = Vector3(-0.09, 0.02, 0)
	plume.angle_max = 360.0
	var swell := Curve.new()
	swell.max_value = 3.0
	swell.add_point(Vector2(0, 0.35))
	swell.add_point(Vector2(1, 2.6))
	plume.scale_amount_curve = swell
	var fade := Gradient.new()
	fade.colors = PackedColorArray([Color(1, 1, 1, 0), Color(1, 1, 1, 0.7), Color(0.8, 0.8, 1.0, 0)])
	fade.offsets = PackedFloat32Array([0.0, 0.12, 1.0])
	plume.color_ramp = fade
	plume.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(plume)


func _beam(at: Vector3, size: Vector2, color: String, strength: float, kind: int) -> void:
	var quad := QuadMesh.new()
	quad.size = size
	var m := ShaderMaterial.new()
	m.shader = BEAM
	m.set_shader_parameter("tone", Color(color))
	m.set_shader_parameter("strength", strength)
	m.set_shader_parameter("kind", kind)
	var node := Mk.add(self, quad, at, m)
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var home := level.room_at(int(at.y / H), at.x)
	if not home.is_empty():
		beams.append({"room": home.id, "material": m, "strength": strength})


## A television, a flame, or a sign with a loose wire.
func _flicker(kind: String) -> float:
	match kind:
		"screen":
			return 0.55 + 0.3 * sin(floorf(clock * 2.3) * 12.9) + 0.06 * sin(clock * 31.0)
		"flame":
			return 0.62 + 0.16 * sin(clock * 9.1) + 0.12 * sin(clock * 14.7 + 1.3) + 0.08 * sin(clock * 23.0)
		_:
			var cut := fmod(clock, 7.3)
			return 0.12 if cut < 0.09 or (cut > 0.2 and cut < 0.26) else 0.42


## Sparks from the campfire and fireflies over the grass.
func _build_night() -> void:
	var fire: Dictionary = level.spots.firepit
	var sparks := _specks(Color("ffb04a"), 16, 0.016, 2.2)
	sparks.position = Vector3(fire.x, 0.55, fire.z + 0.05)
	sparks.emission_box_extents = Vector3(0.12, 0.05, 0.08)
	sparks.spread = 14.0
	sparks.initial_velocity_min = 0.5
	sparks.initial_velocity_max = 1.1
	sparks.tangential_accel_min = -0.5
	sparks.tangential_accel_max = 0.5
	for at: Vector3 in [Vector3(9.5, 1.2, -3.2), Vector3(3.0, 0.9, 2.6), Vector3(12.0, 4.4, -3.4)]:
		var flies := _specks(Color("d8ff7a"), 9, 0.018, 5.0)
		flies.position = at
		flies.emission_box_extents = Vector3(3.4, 0.8, 0.5)
		flies.spread = 180.0
		flies.initial_velocity_min = 0.08
		flies.initial_velocity_max = 0.25


func _specks(color: Color, count: int, size: float, seconds: float) -> CPUParticles3D:
	var p := CPUParticles3D.new()
	var ball := SphereMesh.new()
	ball.radius = size
	ball.height = size * 2.0
	ball.radial_segments = 6
	ball.rings = 3
	p.mesh = ball
	p.material_override = Mk.fresh_mat(color)
	p.material_override.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	p.amount = count
	p.lifetime = seconds
	p.preprocess = seconds
	p.randomness = 0.6
	p.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	p.direction = Vector3.UP
	p.gravity = Vector3.ZERO
	p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var swell := Curve.new()
	swell.add_point(Vector2(0, 0))
	swell.add_point(Vector2(0.4, 1))
	swell.add_point(Vector2(1, 0))
	p.scale_amount_curve = swell
	add_child(p)
	return p


func _build_marker(spot: Dictionary) -> void:
	var quad := QuadMesh.new()
	quad.size = Vector2(0.5, 0.5)
	var paint := ShaderMaterial.new()
	paint.shader = STAR
	paint.set_shader_parameter("phase", spot.x * 2.7)
	var high := 2.0
	if spot_nodes.has(spot.id): # just above the thing itself
		var node: MeshInstance3D = spot_nodes[spot.id]
		high = clampf(node.position.y + node.get_aabb().end.y - spot.floor * H + 0.22, 0.75, 2.25)
	var marker := Mk.add(self, quad, Vector3(spot.x, spot.floor * H + high, 0.1), paint)
	marker.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	marker.extra_cull_margin = 1.0
	marker.set_meta("home", marker.position.y)
	markers[spot.id] = marker


## `filming` lights the room Baz is in, and leaves out the helpful markers.
func refresh(sim: GameSim, delta: float, filming := false) -> void:
	clock += delta
	# Dim the rooms you are not in, just enough to guide the eye.
	var here := sim.baz.room_id() if filming else sim.player.room_id()
	for id: String in room_materials:
		var m: ShaderMaterial = room_materials[id]
		var shade := Color(1.1, 1.1, 1.1) if id in [here, front] or here == "" else Color(0.9, 0.91, 0.96)
		if sim.is_dark(id):
			shade = Color(0.3, 0.38, 0.62)
		shades[id] = shades[id].lerp(shade, minf(1.0, delta * 5.0))
		var seen: Color = shades[id]
		m.set_shader_parameter("shade", Vector3(seen.r, seen.g, seen.b))
		if lamps.has(id):
			lamps[id].light_energy = lerpf(lamps[id].light_energy, 0.25 if sim.is_dark(id) else 2.0, minf(1.0, delta * 5.0))
	for beam in beams:
		beam.material.set_shader_parameter("strength", beam.strength * maxf(0.0, minf(1.0, shades[beam.room].r * 1.6 - 0.6)))
	_light_live(sim)
	var pet: Actor = null
	for who in sim.bystanders:
		if who.data.get("flap", false):
			pet = who.actor
	for view in doors:
		var door := sim.door(view.door_id)
		view.refresh(door, here, pet, sim.is_pushed(door), delta)
	for id: String in markers:
		var marker: MeshInstance3D = markers[id]
		var is_rigged := sim.rigged.has(id)
		var is_full: bool = not sim.stock.get(id, []).is_empty()
		marker.visible = (is_rigged or (is_full and id != chosen)) and not filming
		if marker.visible:
			marker.position.y = marker.get_meta("home") + sin(clock * 2.4 + marker.position.x) * 0.04
			var there := shades[level.room_at(int(level.spots[id].floor), level.spots[id].x).get("id", front)] as Color
			var color := Color("ff5a3c") if is_rigged else Color("ffe7a6")
			color.a = 1.0 if there.r > 1.0 else 0.6
			marker.material_override.set_shader_parameter("tone", color)
		if is_rigged and not traps.has(id):
			traps[id] = Mk.pivot(self, Vector3(level.spots[id].x, level.spots[id].floor * H, 0))
			if sim.rigged[id].trigger == "walk": # the rest stays out of sight in the prop
				Props.build_trap(sim.rigged[id].item, traps[id])
				for part: MeshInstance3D in traps[id].find_children("*", "MeshInstance3D", true, false):
					part.layers = 1 | PEOPLE # the lamps light it like the people
		elif not is_rigged and traps.has(id):
			traps[id].queue_free()
			traps.erase(id)
	_shake_machines(sim)
	if scenery:
		_travel(sim, delta)
	_show_choice(sim, delta, filming)
	# Whatever you are hiding in shivers a little.
	for id: String in spot_nodes:
		spot_nodes[id].rotation.z = sin(clock * 22.0) * 0.008 if id == sim.hidden_in else 0.0


func _light_live(sim: GameSim) -> void:
	var at: Dictionary = {}
	var colors: Dictionary = {}
	for lamp in live:
		if not at.has(lamp.room):
			at[lamp.room] = [Vector4.ZERO, Vector4.ZERO, Vector4.ZERO, Vector4.ZERO]
			colors[lamp.room] = [Vector3.ZERO, Vector3.ZERO, Vector3.ZERO, Vector3.ZERO]
		var glow: Color = lamp.color * (0.0 if sim.is_dark(lamp.room) else _flicker(lamp.kind))
		at[lamp.room][lamp.slot] = Vector4(lamp.at[0], lamp.at[1], lamp.at[2], lamp.reach)
		colors[lamp.room][lamp.slot] = Vector3(glow.r, glow.g, glow.b)
	for room: String in at:
		if room_materials.has(room):
			room_materials[room].set_shader_parameter("spots_at", at[room])
			room_materials[room].set_shader_parameter("spots_color", colors[room])


## The country goes by, tunnels swallow the sun, and a trolley without brakes
## takes Baz along.
func _travel(sim: GameSim, delta: float) -> void:
	scenery.refresh(sim, delta)
	for sun in suns:
		sun.light_energy = mood.energy * lerpf(1.0, 0.12, scenery.gloom())
	var rides: String = sim.reaction.get("ride", "") if sim.state == GameSim.Baz.THROWN else ""
	if rides != "":
		carrier = rides
		spot_nodes[carrier].position.x = minf(rest[carrier].x, sim.baz_pos().x - 0.45)
	elif carrier != "" and sim.state != GameSim.Baz.REACT:
		# Somebody wheels it back while nobody is looking.
		var node: Node3D = spot_nodes[carrier]
		node.position.x = move_toward(node.position.x, rest[carrier].x, delta * 2.2)
		if node.position.x == rest[carrier].x:
			carrier = ""


## Lights up and outlines the prop that the action button would use now.
func _show_choice(sim: GameSim, delta: float, filming: bool) -> void:
	var option := {} if filming or sim.finished else sim.available_action()
	if not pointed.is_empty() and not filming:
		option = pointed
	elif not sim.action.is_empty() and not filming:
		option = {"spot": sim.action.get("spot", "")}
	var id: String = option.get("spot", "")
	if option.get("kind", "") in ["hint", "unspy", "no_use"] or not level.spots.has(id):
		id = ""
	if id != chosen:
		var before := _prop(chosen)
		if before:
			before.set_instance_shader_parameter("lit", 0.0)
		chosen = id
		chosen_mix = 0.0
		var now := _prop(id)
		if now:
			edge.mesh = _grown(now.mesh)
			mask.mesh = now.mesh
	var node := _prop(chosen)
	edge.visible = node != null
	mask.visible = edge.visible
	ring.visible = chosen != "" and node == null
	chosen_mix = minf(1.0, chosen_mix + delta * 7.0)
	var pulse := 0.5 + 0.5 * sin(clock * 5.0)
	if ring.visible:
		var spot: Dictionary = level.spots[chosen]
		ring.position = Vector3(spot.x, spot.floor * H + 0.03, 0.2)
		ring.material_override.set_shader_parameter("tone", Color(1.0, 0.86, 0.5, chosen_mix * (0.65 + 0.3 * pulse)))
	if node == null:
		return
	edge.global_transform = node.global_transform
	mask.global_transform = node.global_transform
	edge.material_override.set_shader_parameter("width", (2.6 + 0.7 * pulse) * chosen_mix)
	node.set_instance_shader_parameter("lit", (0.55 + 0.35 * pulse) * chosen_mix)


## The model of a spot, or null for a bare patch of floor.
func _prop(id: String) -> MeshInstance3D:
	if spot_nodes.has(id):
		return spot_nodes[id]
	for view in doors:
		if view.door_id == id:
			for part: MeshInstance3D in view.leaf.find_children("*", "MeshInstance3D", true, false):
				if part.name != "flap":
					return part
	return null


## The shape of a prop with every corner pointing outwards, so that growing it
## leaves no gaps. Props are exported without normals to keep them small.
func _grown(shape: Mesh) -> Mesh:
	if edges.has(shape):
		return edges[shape]
	var points := PackedVector3Array()
	var order := PackedInt32Array()
	var known: Dictionary = {}
	for surface in shape.get_surface_count():
		var arrays := shape.surface_get_arrays(surface)
		var from: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		for i: int in arrays[Mesh.ARRAY_INDEX]:
			var key := Vector3i((from[i] * 400.0).round())
			if not known.has(key):
				known[key] = points.size()
				points.append(from[i])
			order.append(known[key])
	var normals := PackedVector3Array()
	normals.resize(points.size())
	for i in range(0, order.size(), 3):
		var a := points[order[i]]
		var way := (points[order[i + 2]] - a).cross(points[order[i + 1]] - a)
		for k in 3:
			normals[order[i + k]] += way
	for i in normals.size():
		normals[i] = normals[i].normalized()
	var made := []
	made.resize(Mesh.ARRAY_MAX)
	made[Mesh.ARRAY_VERTEX] = points
	made[Mesh.ARRAY_NORMAL] = normals
	made[Mesh.ARRAY_INDEX] = order
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, made)
	edges[shape] = mesh
	return mesh


## Machines at full power rattle on their feet, and steam or smoke a little.
func _shake_machines(sim: GameSim) -> void:
	for spot: Dictionary in level.raw.spots:
		if not spot.has("dial") or not spot_nodes.has(spot.dial):
			continue
		var on := sim.is_running(spot.dial)
		for id: String in [spot.id, spot.dial]:
			var node: Node3D = spot_nodes[id]
			var home := Vector3.ZERO
			if on:
				home = Vector3(sin(clock * 47.0), absf(sin(clock * 39.0)), sin(clock * 43.0)) * 0.012
			node.position = rest[id] + home
		if on and not fumes.has(spot.dial):
			var machine: Dictionary = level.spots[spot.dial]
			var cloud := _specks(Color(0.95, 0.96, 1.0, 0.55), 16, 0.09, 1.3)
			cloud.material_override.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
			cloud.position = Vector3(machine.x, machine.floor * H + 1.1, machine.z + 0.5)
			cloud.emission_box_extents = Vector3(0.5, 0.35, 0.1)
			cloud.initial_velocity_min = 0.35
			cloud.initial_velocity_max = 0.8
			fumes[spot.dial] = cloud
		elif not on and fumes.has(spot.dial):
			fumes[spot.dial].queue_free()
			fumes.erase(spot.dial)


## A quick squash, to show a prop was used.
func bump(id: String) -> void:
	if not spot_nodes.has(id):
		return
	var node: Node3D = spot_nodes[id]
	var tween := create_tween()
	tween.tween_property(node, "scale", Vector3(1.03, 0.96, 1.03), 0.08)
	tween.tween_property(node, "scale", Vector3.ONE, 0.35).set_trans(Tween.TRANS_ELASTIC).set_ease(Tween.EASE_OUT)
