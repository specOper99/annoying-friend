class_name HouseView
extends Node3D
## Builds the cutaway house from level data and keeps its props in step with
## the simulation.

const H := LevelData.FLOOR_HEIGHT
const BACK := -2.5
const FRONT := 1.5
const LANE := -0.7 # walls between rooms stop here, leaving the walkway open
const SLAB := 0.16
const LINK_Z := -1.3

var level: LevelData
var spot_nodes: Dictionary = {}
var markers: Dictionary = {}
var traps: Dictionary = {}
var lamps: Dictionary = {}
var clock := 0.0


func setup(level_data: LevelData) -> void:
	level = level_data
	for room: Dictionary in level.raw.rooms:
		_build_room(room)
	for link: Dictionary in level.raw.links:
		_build_link(link)
	for spot: Dictionary in level.raw.spots:
		_build_spot(spot)
	_build_shell()


func _build_room(room: Dictionary) -> void:
	var x0: float = room.x[0]
	var x1: float = room.x[1]
	var mid := (x0 + x1) / 2.0
	var y: float = room.floor * H
	var wall := Color(str(room.wall))
	Mk.box(self, Vector3(x1 - x0, H, 0.12), Vector3(mid, y + H / 2, BACK), wall)
	Mk.box(self, Vector3(x1 - x0, 0.75, 0.04), Vector3(mid, y + 0.38, BACK + 0.08), wall.lightened(0.35))
	Mk.box(self, Vector3(x1 - x0, 0.07, 0.07), Vector3(mid, y + 0.78, BACK + 0.09), Props.WHITE)
	_build_floor(x0, x1, int(room.floor), Color(str(room.tile)))
	if x0 > 0.0:
		var trim := wall.darkened(0.12)
		Mk.box(self, Vector3(0.14, H, LANE - BACK), Vector3(x0, y + H / 2, (LANE + BACK) / 2), trim)
		Mk.box(self, Vector3(0.14, H - 2.3, FRONT - LANE), Vector3(x0, y + (H + 2.3) / 2, (LANE + FRONT) / 2), trim)
	var lamp := OmniLight3D.new()
	lamp.position = Vector3(mid, y + H - 0.75, 0.2)
	lamp.omni_range = 5.5
	lamp.light_color = Color("ffe8c2")
	lamp.light_energy = 0.4
	add_child(lamp)
	lamps[room.id] = lamp
	Mk.tube(self, 0.015, 0.015, 0.4, Vector3(mid, y + H - 0.25, -0.9), Props.INK)
	var shade := CylinderMesh.new()
	shade.top_radius = 0.1
	shade.bottom_radius = 0.28
	shade.height = 0.22
	Mk.add(self, shade, Vector3(mid, y + H - 0.5, -0.9), Mk.mat(Color("ffe5a0"), 0.6))
	if room.id in ["living", "landing", "bedroom"]:
		var art := Mk.box(self, Vector3(0.8, 0.6, 0.05), Vector3(mid - 0.1, y + 1.95, BACK + 0.1), Props.DARK)
		Mk.box(art, Vector3(0.68, 0.48, 0.02), Vector3(0, 0, 0.03), wall.lightened(0.5))
		Mk.ball(art, 0.12, Vector3(0.12, 0.05, 0.0), Color("ff9f1c"))


## Floors leave an opening in the back lane wherever a link comes up.
func _build_floor(x0: float, x1: float, floor_index: int, color: Color) -> void:
	var y := floor_index * H - SLAB / 2
	var split := LANE + 0.05
	Mk.box(self, Vector3(x1 - x0, SLAB, FRONT - split), Vector3((x0 + x1) / 2, y, (FRONT + split) / 2), color)
	Mk.box(self, Vector3(x1 - x0, SLAB + 0.04, 0.06), Vector3((x0 + x1) / 2, y, FRONT), color.lightened(0.3))
	var from := x0
	for link: Dictionary in level.raw.links:
		if int(link.b[0]) != floor_index:
			continue
		var hole0: float = link.a[1] if link.kind == "stairs" else link.b[1] - 0.5
		var hole1: float = link.b[1] if link.kind == "stairs" else link.b[1] + 0.5
		if hole0 < x0 or hole1 > x1:
			continue
		_back_strip(from, hole0, y, split, color)
		from = hole1
	_back_strip(from, x1, y, split, color)


func _back_strip(x0: float, x1: float, y: float, split: float, color: Color) -> void:
	if x1 - x0 > 0.01:
		Mk.box(self, Vector3(x1 - x0, SLAB, split - BACK), Vector3((x0 + x1) / 2, y, (split + BACK) / 2), color)


func _build_link(link: Dictionary) -> void:
	var bottom := Vector3(link.a[1], link.a[0] * H, LINK_Z)
	var top := Vector3(link.b[1], link.b[0] * H, LINK_Z)
	if link.kind == "ladder":
		for z: float in [-0.25, 0.25]:
			Mk.box(self, Vector3(0.06, H + 0.9, 0.06), Vector3(bottom.x - 0.25, bottom.y + (H + 0.9) / 2, LINK_Z + z), Color("e63946"))
		for i in 12:
			Mk.box(self, Vector3(0.05, 0.05, 0.5), Vector3(bottom.x - 0.25, bottom.y + 0.25 + i * 0.32, LINK_Z), Color("ff7b7b"))
		return
	var steps := 13
	for i in steps:
		var k := (i + 0.5) / steps
		var rise := H * (i + 1) / steps
		var at := bottom.lerp(top, k)
		Mk.box(self, Vector3((top.x - bottom.x) / steps, rise, 0.95), Vector3(at.x, bottom.y + rise / 2, LINK_Z), Color("92c4ab"))
		Mk.box(self, Vector3((top.x - bottom.x) / steps + 0.05, 0.06, 1.0), Vector3(at.x, bottom.y + rise, LINK_Z + 0.02), Props.WOOD)
	# Banister round the opening upstairs, on the far side of the walkway.
	for i in 9:
		Mk.box(self, Vector3(0.05, 0.75, 0.05), Vector3(lerpf(bottom.x, top.x - 0.75, i / 8.0), top.y + 0.38, LANE - 0.05), Props.WHITE)
	Mk.box(self, Vector3(top.x - bottom.x - 0.65, 0.07, 0.09), Vector3((bottom.x + top.x - 0.75) / 2, top.y + 0.78, LANE - 0.05), Props.WOOD)


func _build_spot(spot: Dictionary) -> void:
	var node := Mk.pivot(self, Vector3(spot.x, spot.floor * H, spot.z))
	spot_nodes[spot.id] = node
	Props.build(spot.prop, node)
	var gem := SphereMesh.new()
	gem.radius = 0.11
	gem.height = 0.3
	gem.radial_segments = 4
	gem.rings = 1
	var marker := Mk.add(self, gem, Vector3(spot.x, spot.floor * H + 2.05, 0.3), Mk.fresh_mat(Color.WHITE, 0.6))
	marker.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	markers[spot.id] = marker


func _build_shell() -> void:
	var top := 2 * H
	var brick := Color("c8553d")
	for x: float in [-0.12, 20.12]:
		Mk.box(self, Vector3(0.24, top, FRONT - BACK + 0.1), Vector3(x, top / 2, (FRONT + BACK) / 2), brick)
	Mk.box(self, Vector3(20.9, 0.25, FRONT - BACK + 0.5), Vector3(10, top + 0.12, (FRONT + BACK) / 2), Color("6d597a"))
	var roof := PrismMesh.new()
	roof.size = Vector3(21.0, 1.7, FRONT - BACK)
	Mk.add(self, roof, Vector3(10, top + 1.1, (FRONT + BACK) / 2 - 0.2), Mk.mat(Color("355070")))
	Mk.box(self, Vector3(0.8, 1.6, 0.8), Vector3(14.5, top + 1.5, -0.6), brick)
	Mk.box(self, Vector3(90, 0.3, 40), Vector3(10, -0.32, -8), Color("7bc96f"))
	Mk.box(self, Vector3(90, 0.32, 2.2), Vector3(10, -0.32, 4.6), Color("cfcfd4"))
	for i in 12:
		var x := -22.0 + i * 5.8
		var deep := -9.0 - 3.0 * (i % 3)
		Mk.tube(self, 0.22, 0.3, 2.4, Vector3(x, 1.0, deep), Props.WOOD)
		Mk.ball(self, 1.7 + 0.3 * (i % 2), Vector3(x, 3.3, deep), Color("40916c") if i % 2 else Color("52b788"))
	for x: float in [-3.5, -1.9, 22.0, 23.6, 25.2]:
		Mk.ball(self, 0.85, Vector3(x, 0.45, -0.5), Color("40916c"))


func refresh(sim: GameSim, delta: float) -> void:
	clock += delta
	var here := sim.player.room_id()
	for id: String in lamps:
		var goal := 0.85 if id == here else 0.2
		lamps[id].light_energy = lerpf(lamps[id].light_energy, goal, minf(1.0, delta * 5.0))
	for id: String in markers:
		var marker: MeshInstance3D = markers[id]
		var is_rigged := sim.rigged.has(id)
		var is_full: bool = not sim.stock.get(id, []).is_empty()
		marker.visible = is_rigged or is_full
		if marker.visible:
			marker.rotation.y = clock * 2.0
			marker.position.y = level.spots[id].floor * H + 2.05 + sin(clock * 3.0) * 0.06
			var color := Color("ff4d9d") if is_rigged else Color.WHITE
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
		spot_nodes[id].rotation.z = sin(clock * 22.0) * 0.012 if id == sim.hidden_in else 0.0


## A quick squash, to show a prop was used.
func bump(id: String) -> void:
	var node: Node3D = spot_nodes[id]
	var tween := create_tween()
	tween.tween_property(node, "scale", Vector3(1.08, 0.9, 1.08), 0.08)
	tween.tween_property(node, "scale", Vector3.ONE, 0.35).set_trans(Tween.TRANS_ELASTIC).set_ease(Tween.EASE_OUT)
