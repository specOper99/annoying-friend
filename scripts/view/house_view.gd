class_name HouseView
extends Node3D
## Shows the pre-lit house made by art/bake.py and keeps its props in step
## with the simulation. Each prop is a node named after its spot.

const H := LevelData.FLOOR_HEIGHT
const LINK_Z := -1.3

var level: LevelData
var art: String # folder of this place
var front: String # the part that is outside every room
var spot_nodes: Dictionary = {}
var rest: Dictionary = {} # where each prop stands when nothing shakes it
var fumes: Dictionary = {} # machine id -> the cloud over it at full power
var markers: Dictionary = {}
var traps: Dictionary = {}
var room_materials: Dictionary = {}
var lamps: Dictionary = {} # room id -> the light that falls on characters there
var clock := 0.0
var doors: Array[DoorView] = []
var door_hinge: Node3D
var doorway: Node3D


func setup(level_data: LevelData) -> void:
	level = level_data
	art = "res://assets/%s/" % level.raw.get("place", "house")
	front = level.raw.get("front", "shell")
	for room: Dictionary in level.raw.rooms:
		_load_room(room.id)
	_load_room(front)
	_build_backdrop()
	if level.entrance == "front_door":
		_build_door()
	for spot: Dictionary in level.raw.spots:
		if spot.get("door", false):
			var view := DoorView.new()
			add_child(view)
			view.setup(spot, level, _picture_material(load(DoorView.ART + ".webp")))
			doors.append(view)
		_build_marker(spot)
	for room: Dictionary in level.raw.rooms:
		_build_lamp(room)
	if level.raw.get("night", false):
		_build_night()


## The textures already contain the light, so they are shown exactly as painted.
func _picture_material(texture: Texture2D) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.albedo_texture = texture
	m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	return m


func _load_room(room: String) -> void:
	var material := _picture_material(load(art + room + ".webp"))
	room_materials[room] = material
	var scene: Node3D = load(art + room + ".glb").instantiate()
	add_child(scene)
	for part: MeshInstance3D in scene.find_children("*", "MeshInstance3D", true, false):
		part.material_override = material
		part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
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
	var sky := Mk.add(self, quad, Vector3(10, 9.6, -16), _picture_material(load(art + "backdrop.webp")))
	sky.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


## Only the characters react to these; the rooms are already lit.
func _build_lamp(room: Dictionary) -> void:
	var lamp := OmniLight3D.new()
	lamp.position = Vector3((room.x[0] + room.x[1]) / 2.0, room.floor * H + 2.25, 1.3)
	lamp.omni_range = 5.5
	lamp.omni_attenuation = 0.8
	lamp.light_color = Color("ffcf9a")
	lamp.light_energy = 2.4
	add_child(lamp)
	lamps[room.id] = lamp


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
	var gem := SphereMesh.new()
	gem.radius = 0.08
	gem.height = 0.24
	gem.radial_segments = 4
	gem.rings = 1
	var marker := Mk.add(self, gem, Vector3(spot.x, spot.floor * H + 2.0, 0.2), Mk.fresh_mat(Color.WHITE, 0.6))
	marker.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	markers[spot.id] = marker


## `filming` lights the room Baz is in, and leaves out the helpful markers.
func refresh(sim: GameSim, delta: float, filming := false) -> void:
	clock += delta
	# Dim the rooms you are not in, just enough to guide the eye.
	var here := sim.baz.room_id() if filming else sim.player.room_id()
	for id: String in room_materials:
		var level_of_light := 1.0 if id in [here, front] or here == "" else 0.8
		var m: StandardMaterial3D = room_materials[id]
		var shade := Color(level_of_light, level_of_light, level_of_light)
		if sim.is_dark(id):
			shade = Color(0.3, 0.38, 0.62)
		m.albedo_color = m.albedo_color.lerp(shade, minf(1.0, delta * 5.0))
		if lamps.has(id):
			lamps[id].light_energy = lerpf(lamps[id].light_energy, 0.25 if sim.is_dark(id) else 2.4, minf(1.0, delta * 5.0))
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
		marker.visible = (is_rigged or is_full) and not filming
		if marker.visible:
			marker.rotation.y = clock * 2.0
			marker.position.y = level.spots[id].floor * H + 2.0 + sin(clock * 3.0) * 0.05
			var color := Color("e8503a") if is_rigged else Color("ffe9b8")
			marker.material_override.albedo_color = color
			marker.material_override.emission = color
		if is_rigged and not traps.has(id):
			traps[id] = Mk.pivot(self, Vector3(level.spots[id].x, level.spots[id].floor * H, 0))
			if sim.rigged[id].trigger == "walk": # the rest stays out of sight in the prop
				Props.build_trap(sim.rigged[id].item, traps[id])
		elif not is_rigged and traps.has(id):
			traps[id].queue_free()
			traps.erase(id)
	_shake_machines(sim)
	# Whatever you are hiding in shivers a little.
	for id: String in spot_nodes:
		spot_nodes[id].rotation.z = sin(clock * 22.0) * 0.008 if id == sim.hidden_in else 0.0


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
