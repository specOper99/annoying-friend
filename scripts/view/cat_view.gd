class_name CatView
extends Node3D
## Biscuit or Bandit. Same idea as CharacterView, but on four legs.

const SIZE := 1.3

var body: Node3D
var skeleton: Skeleton3D
var parts: Dictionary = {}
var angles: Dictionary = {}
var fold := Vector2.ONE # how long the front and back legs are drawn
var clock := 0.0
var blink := 2.0
var talking := 0.0


func setup(who: String) -> void:
	scale = Vector3.ONE * SIZE
	body = Mk.pivot(self, Vector3.ZERO)
	var model: Node3D = load(CharacterView.ART + who + ".glb").instantiate()
	body.add_child(model)
	skeleton = model.find_children("*", "Skeleton3D", true, false)[0]
	var paint := CharacterView.painted(load(CharacterView.ART + who + ".webp"))
	for part: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		parts[str(part.name)] = part
		part.material_override = paint
		part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		part.extra_cull_margin = 1.0
	for i in skeleton.get_bone_count():
		angles[skeleton.get_bone_name(i)] = Vector3.ZERO
	add_child(CharacterView.soft_shadow(Vector2(0.34, 0.6)))


func show_pose(pose: String, facing: int, delta: float) -> void:
	clock += delta
	talking = maxf(0.0, talking - delta)
	var sway := sin(clock * 1.6)
	var tail := Vector3(0.1, 0, sway * 0.25)
	var tip := Vector3(0, 0, sway * 0.4)
	var head := Vector3(0, sin(clock * 0.6) * 0.3, 0)
	var chest := Vector3.ZERO
	var legs := [0.0, 0.0, 0.0, 0.0] # front left, front right, back left, back right
	var folded := Vector2.ONE
	var pitch := 0.0
	var roll := 0.0
	var lift := 0.0
	var turn := 1.2
	var eyes := "calm"
	var yell := false
	match pose:
		"walk":
			var w := sin(clock * 9.0)
			legs = [w * 0.5, -w * 0.5, -w * 0.5, w * 0.5]
			lift = absf(cos(clock * 9.0)) * 0.008
			chest.z = w * 0.05
		"flee":
			var w := clock * 20.0
			legs = [sin(w) * 1.0, sin(w + 0.5) * 1.0, -sin(w) * 1.0, -sin(w + 0.5) * 1.0]
			lift = absf(sin(w * 0.5)) * 0.09
			pitch = sin(w) * 0.14
			tail = Vector3(-0.7, 0, 0)
			eyes = "wide"
			yell = true
		"loaf":
			folded = Vector2(0.28, 0.28)
			lift = -0.135 + sin(clock * 1.5) * 0.003
			tail = Vector3(-1.25, 0.9, 0)
			tip = Vector3(-0.2, 0.9 + sway * 0.3, 0)
			head = Vector3(0.12, 0.25, 0)
			turn = 0.9
			eyes = "shut" if fmod(clock, 9.0) < 5.0 else "calm"
		"sit":
			pitch = -0.62
			lift = -0.02
			folded = Vector2(1.0, 0.45)
			legs = [0.62, 0.62, -0.75, -0.75]
			head.x = 0.55
			tail = Vector3(-0.75, 0.5, 0)
			tip = Vector3(0.1, 0.6 + sway * 0.4, 0)
			turn = 0.8
		"slip":
			roll = clock * 14.0
			legs = [-0.9, 0.9, -0.9, 0.9]
			lift = 0.05
			eyes = "wide"
			yell = true
	var k := minf(1.0, delta * 12.0)
	_ease("front.L", Vector3(legs[0], 0, 0), k)
	_ease("front.R", Vector3(legs[1], 0, 0), k)
	_ease("back.L", Vector3(legs[2], 0, 0), k)
	_ease("back.R", Vector3(legs[3], 0, 0), k)
	_ease("tail", tail, k)
	_ease("tip", tip, k)
	_ease("head", head, k)
	_ease("chest", chest, k)
	fold = fold.lerp(folded, k)
	for side: String in [".L", ".R"]:
		skeleton.set_bone_pose_scale(skeleton.find_bone("front" + side), Vector3(1, fold.x, 1))
		skeleton.set_bone_pose_scale(skeleton.find_bone("back" + side), Vector3(1, fold.y, 1))
	body.rotation.x = lerp_angle(body.rotation.x, pitch, k)
	if pose == "slip":
		# Spins like a dropped pancake.
		body.rotation.y = roll
	else:
		body.rotation.y = lerp_angle(body.rotation.y, 0.0, k)
	body.position.y = lerpf(body.position.y, lift, k)
	rotation.y = lerp_angle(rotation.y, turn * facing, minf(1.0, delta * 9.0))
	blink -= delta
	if blink < -0.12:
		blink = randf_range(2.0, 5.0)
	parts.shut.visible = eyes == "shut" or (eyes == "calm" and blink < 0.0)
	parts.lids.visible = eyes == "calm"
	parts.mouth.visible = yell or talking > 0.0


func _ease(joint: String, goal: Vector3, k: float) -> void:
	angles[joint] = angles[joint].lerp(goal, k)
	skeleton.set_bone_pose_rotation(skeleton.find_bone(joint), Quaternion.from_euler(angles[joint]))
