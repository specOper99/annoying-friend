class_name HouseView
extends Node3D
## Shows the pre-lit house made by art/bake.py and keeps its props in step
## with the simulation. Each prop is a node named after its spot.

const H := LevelData.FLOOR_HEIGHT
const LINK_Z := -1.3
const ART := "res://assets/house/"
const ROOMS := ["kitchen", "living", "hall", "bathroom", "bedroom", "landing", "shell"]

var level: LevelData
var spot_nodes: Dictionary = {}
var markers: Dictionary = {}
var traps: Dictionary = {}
var room_materials: Dictionary = {}
var clock := 0.0


func setup(level_data: LevelData) -> void:
	level = level_data
	for room: String in ROOMS:
		_load_room(room)
	_build_backdrop()
	for spot: Dictionary in level.raw.spots:
		_build_marker(spot)
	for room: Dictionary in level.raw.rooms:
		_build_lamp(room)


## The textures already contain the light, so they are shown exactly as painted.
func _picture_material(texture: Texture2D) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.albedo_texture = texture
	m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	return m


func _load_room(room: String) -> void:
	var material := _picture_material(load(ART + room + ".webp"))
	room_materials[room] = material
	var scene: Node3D = load(ART + room + ".glb").instantiate()
	add_child(scene)
	for part: MeshInstance3D in scene.find_children("*", "MeshInstance3D", true, false):
		part.material_override = material
		part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if level.spots.has(str(part.name)):
			spot_nodes[str(part.name)] = part


func _build_backdrop() -> void:
	var quad := QuadMesh.new()
	quad.size = Vector2(84, 31.5)
	var sky := Mk.add(self, quad, Vector3(10, 9.6, -16), _picture_material(load(ART + "backdrop.webp")))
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


func _build_marker(spot: Dictionary) -> void:
	var gem := SphereMesh.new()
	gem.radius = 0.08
	gem.height = 0.24
	gem.radial_segments = 4
	gem.rings = 1
	var marker := Mk.add(self, gem, Vector3(spot.x, spot.floor * H + 2.0, 0.2), Mk.fresh_mat(Color.WHITE, 0.6))
	marker.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	markers[spot.id] = marker


func refresh(sim: GameSim, delta: float) -> void:
	clock += delta
	# Dim the rooms you are not in, just enough to guide the eye.
	var here := sim.player.room_id()
	for id: String in room_materials:
		var level_of_light := 1.0 if id in [here, "shell"] or here == "" else 0.8
		var m: StandardMaterial3D = room_materials[id]
		m.albedo_color = m.albedo_color.lerp(Color(level_of_light, level_of_light, level_of_light), minf(1.0, delta * 5.0))
	for id: String in markers:
		var marker: MeshInstance3D = markers[id]
		var is_rigged := sim.rigged.has(id)
		var is_full: bool = not sim.stock.get(id, []).is_empty()
		marker.visible = is_rigged or is_full
		if marker.visible:
			marker.rotation.y = clock * 2.0
			marker.position.y = level.spots[id].floor * H + 2.0 + sin(clock * 3.0) * 0.05
			var color := Color("e8503a") if is_rigged else Color("ffe9b8")
			marker.material_override.albedo_color = color
			marker.material_override.emission = color
		if is_rigged and not traps.has(id):
			traps[id] = Mk.pivot(self, Vector3(level.spots[id].x, level.spots[id].floor * H, 0))
			Props.build_trap(sim.rigged[id].item, traps[id])
		elif not is_rigged and traps.has(id):
			traps[id].queue_free()
			traps.erase(id)
	# Whatever you are hiding in shivers a little.
	for id: String in spot_nodes:
		spot_nodes[id].rotation.z = sin(clock * 22.0) * 0.008 if id == sim.hidden_in else 0.0


## A quick squash, to show a prop was used.
func bump(id: String) -> void:
	if not spot_nodes.has(id):
		return
	var node: Node3D = spot_nodes[id]
	var tween := create_tween()
	tween.tween_property(node, "scale", Vector3(1.03, 0.96, 1.03), 0.08)
	tween.tween_property(node, "scale", Vector3.ONE, 0.35).set_trans(Tween.TRANS_ELASTIC).set_ease(Tween.EASE_OUT)
