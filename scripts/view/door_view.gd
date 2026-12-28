class_name DoorView
extends Node3D
## One inside door: a leaf that swings, a flap for the cat, and a wedge.
## The model and its texture come from art/door.py.

const ART := "res://assets/house/door"
const HINGE_Z := -0.62
const SHUT := -PI / 2

var door_id: String
var rooms: Array = [] # ids of the two rooms it joins
var leaf: Node3D
var flap: Node3D
var wedge: Node3D
var material: ShaderMaterial
var shade := 1.0
var clock := 0.0


func setup(spot: Dictionary, level: LevelData, paint: ShaderMaterial) -> void:
	door_id = spot.id
	material = paint
	rooms = [level.room_at(int(spot.floor), spot.x - 0.1).id, level.room_at(int(spot.floor), spot.x + 0.1).id]
	position = Vector3(spot.x, spot.floor * LevelData.FLOOR_HEIGHT, HINGE_Z)
	leaf = Mk.pivot(self, Vector3.ZERO)
	leaf.rotation.y = SHUT
	leaf.add_child(load(ART + ".glb").instantiate())
	for part: MeshInstance3D in leaf.find_children("*", "MeshInstance3D", true, false):
		part.material_override = material
		part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	flap = leaf.find_child("flap", true, false)
	wedge = Mk.pivot(self, Vector3.ZERO)
	for side: float in [-1.0, 1.0]:
		var block := PrismMesh.new()
		block.size = Vector3(0.3, 0.15, 0.13)
		block.left_to_right = 0.0 if side > 0.0 else 1.0
		Mk.add(wedge, block, Vector3(side * 0.17, 0.075, 1.1), Mk.mat(Color("c98d3d")))


func refresh(door: Door, here: String, cat: Actor, pushed: bool, delta: float) -> void:
	clock += delta
	var goal := SHUT
	if not door.is_shut():
		# Not quite flat against the wall, so it still looks like a door ajar.
		goal = -0.2 if door.swing > 0 else -PI + 0.2
	leaf.rotation.y = lerpf(leaf.rotation.y, goal, minf(1.0, delta * (13.0 if goal != SHUT else 7.0)))
	if pushed:
		leaf.rotation.y = SHUT + absf(sin(clock * 16.0)) * 0.05
	wedge.visible = door.wedged
	var push := 0.0
	if cat and cat.link.is_empty() and cat.floor_index == door.floor_index and door.is_shut():
		var gap := cat.x - door.x
		if absf(gap) < 0.5:
			push = cos(gap * PI) * 1.25 * cat.facing
	flap.rotation.x = lerpf(flap.rotation.x, push, minf(1.0, delta * 12.0))
	shade = lerpf(shade, 1.0 if here in rooms or here == "" else 0.82, minf(1.0, delta * 5.0))
	material.set_shader_parameter("shade", Vector3(shade, shade, shade * 1.04))
