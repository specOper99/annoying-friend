class_name GullView
extends Node3D
## Chips the seagull. Same idea as CatView, but on two legs and with wings.

const SIZE := 1.25

var body: Node3D
var skeleton: Skeleton3D
var parts: Dictionary = {}
var angles: Dictionary = {}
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
	add_child(CharacterView.soft_shadow(Vector2(0.34, 0.5)))


func show_pose(pose: String, facing: int, delta: float) -> void:
	clock += delta
	talking = maxf(0.0, talking - delta)
	var head := Vector3(0, sin(clock * 0.8) * 0.5, 0)
	var chest := Vector3.ZERO
	var legs := Vector2.ZERO
	var wing := Vector2(0.0, 0.0) # spread and sweep
	var pitch := 0.0
	var lift := 0.0
	var turn := 1.2
	var speed := 12.0
	var eyes := "calm"
	var yell := false
	match pose:
		"walk":
			var w := sin(clock * 11.0)
			legs = Vector2(w, -w) * 0.55
			head = Vector3(absf(cos(clock * 11.0)) * 0.22 - 0.1, 0, 0)
			lift = absf(cos(clock * 11.0)) * 0.008
		"flee":
			# Up and away, all wings and noise
			wing = Vector2(1.45 + sin(clock * 26.0) * 0.85, 0.2)
			lift = 0.55 + sin(clock * 9.0) * 0.12
			legs = Vector2(0.9, 0.7)
			pitch = 0.25
			speed = 24.0
			eyes = "wide"
			yell = true
		"loaf":
			# Tucked down on folded legs
			lift = -0.15 + sin(clock * 1.5) * 0.003
			legs = Vector2(1.45, 1.45)
			head = Vector3(0.15, 0.5, 0)
			turn = 0.9
			eyes = "shut" if fmod(clock, 8.0) < 4.0 else "calm"
		"peck":
			var dip := maxf(0.0, sin(clock * 2.6)) * absf(sin(clock * 10.0))
			pitch = dip * 0.75
			legs = Vector2(-pitch, -pitch)
			chest.x = dip * 0.5
			head.x = dip * 0.5
			head.y *= 1.0 - dip
			turn = 0.9
		"slip":
			wing = Vector2(1.5 + sin(clock * 30.0) * 0.5, 0)
			legs = Vector2(-0.9, 0.9)
			lift = 0.05
			eyes = "wide"
			yell = true
			speed = 24.0
		"gasp":
			wing = Vector2(0.8, 0)
			eyes = "wide"
			yell = true
	var k := minf(1.0, delta * speed)
	_ease("leg.L", Vector3(legs.x, 0, 0), k)
	_ease("leg.R", Vector3(legs.y, 0, 0), k)
	_ease("wing.L", Vector3(0, wing.y, wing.x), k)
	_ease("wing.R", Vector3(0, -wing.y, -wing.x), k)
	_ease("chest", chest, k)
	_ease("head", head, k)
	_ease("tail", Vector3(sin(clock * 1.3) * 0.08, 0, 0), k)
	body.rotation.x = lerp_angle(body.rotation.x, pitch, k)
	body.rotation.y = clock * 14.0 if pose == "slip" else lerp_angle(body.rotation.y, 0.0, k)
	body.position.y = lerpf(body.position.y, lift, minf(1.0, delta * 7.0))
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
