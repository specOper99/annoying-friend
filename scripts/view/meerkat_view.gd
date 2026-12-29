class_name MeerkatView
extends Node3D
## Corporal Twitch. Same idea as CatView, but standing to attention: he only
## goes down on all fours when there is a snake about.

const SIZE := 1.25

var body: Node3D
var skeleton: Skeleton3D
var parts: Dictionary = {}
var angles: Dictionary = {}
var clock := 0.0
var blink := 2.0
var talking := 0.0
var stride := 0.0
var was := Vector3.INF
var watch := 0.0 # which way he is looking
var watch_left := 0.0


func setup(who: String) -> void:
	scale = Vector3.ONE * SIZE
	body = Mk.pivot(self, Vector3.ZERO)
	var model: Node3D = load(CharacterView.ART + who + ".glb").instantiate()
	body.add_child(model)
	skeleton = model.find_children("*", "Skeleton3D", true, false)[0]
	var paint := CharacterView.painted(who)
	for part: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		parts[str(part.name)] = part
		part.material_override = paint
		part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		part.extra_cull_margin = 1.0
	for i in skeleton.get_bone_count():
		angles[skeleton.get_bone_name(i)] = Vector3.ZERO
	add_child(CharacterView.soft_shadow(Vector2(0.28, 0.4)))


func show_pose(pose: String, facing: int, delta: float) -> void:
	clock += delta
	talking = maxf(0.0, talking - delta)
	# His head jumps from one horizon to the next and stays there
	watch_left -= delta
	if watch_left <= 0.0:
		watch_left = randf_range(0.5, 1.6)
		watch = randf_range(-1.1, 1.1)
	var head := Vector3(0, watch, 0)
	var chest := Vector3.ZERO
	var hips := Vector3.ZERO
	var arms := Vector2(0.0, 0.0)
	var legs := Vector2.ZERO
	var tail := Vector3(0, 0.15 * sin(clock * 1.7), 0)
	var tip := Vector3(0, 0.4 * sin(clock * 2.3), 0)
	var pitch := 0.0
	var roll := 0.0
	var lift := 0.0
	var turn := 0.75
	var speed := 14.0
	var stretch := 1.0
	var yell := false
	var eyes := "calm"
	var gone := Vector2(position.x - was.x, position.y - was.y).length() if was != Vector3.INF else 0.0
	was = position
	match pose:
		"sentry":
			# On his toes, then a little taller still
			var alert := smoothstep(0.75, 0.9, sin(clock * 0.9))
			stretch = 1.0 + 0.09 * alert + 0.006 * sin(clock * 5.0)
			chest.x = -0.08 * alert
			arms = Vector2(0.12, 0.12) * sin(clock * 0.8)
			if alert > 0.5:
				eyes = "wide"
		"walk":
			# Marches: chest out, knees up, tail level
			stride += (gone if gone > 0.0 and gone < 0.5 else 1.3 * delta) / 0.42
			var w := stride * TAU
			legs = Vector2(sin(w), -sin(w)) * 0.8
			arms = Vector2(-sin(w), sin(w)) * 0.7
			hips.z = 0.12 * cos(w)
			chest = Vector3(-0.08, 0.1 * sin(w), -0.08 * cos(w))
			lift = 0.018 * absf(cos(w))
			head.y *= 0.25
			tail.x = 0.35
			turn = 1.25
			speed = 34.0
		"flee":
			# Forget the marching
			stride += (gone if gone > 0.0 and gone < 0.5 else 3.0 * delta) / 0.7
			var w := stride * TAU
			pitch = 1.15 + 0.15 * sin(w)
			lift = 0.13 + 0.05 * cos(w)
			legs = Vector2(sin(w) - 0.6, sin(w + 0.4) - 0.6) * 0.9
			arms = Vector2(-sin(w) - 0.7, -sin(w + 0.4) - 0.7) * 1.1
			head = Vector3(-1.0, 0, 0)
			tail = Vector3(-1.0, 0, 0)
			turn = 1.3
			speed = 34.0
			eyes = "wide"
			yell = true
		"slip":
			roll = clock * 14.0
			lift = 0.05
			legs = Vector2(-0.9, 0.9)
			arms = Vector2(-1.8, -1.2)
			eyes = "wide"
			yell = true
		"gasp":
			arms = Vector2(-1.5, -1.5)
			stretch = 1.12
			head.y = 0.0
			eyes = "wide"
			yell = true
	var k := 1.0 - exp(-delta * speed)
	head.y += clampf(angle_difference(rotation.y, turn * facing), -1.0, 1.0) * 0.4
	_ease("back.L", Vector3(legs.x, 0, 0), k)
	_ease("back.R", Vector3(legs.y, 0, 0), k)
	_ease("front.L", Vector3(arms.x, 0, 0), k)
	_ease("front.R", Vector3(arms.y, 0, 0), k)
	_ease("hips", hips, k)
	_ease("chest", chest, k)
	_ease("head", head, 1.0 - exp(-delta * 22.0))
	_ease("tail", tail, k)
	_ease("tip", tip, k)
	skeleton.set_bone_pose_scale(skeleton.find_bone("chest"), skeleton.get_bone_pose_scale(skeleton.find_bone("chest")).lerp(Vector3(2.0 - stretch, stretch, 2.0 - stretch), k))
	body.rotation.x = lerp_angle(body.rotation.x, pitch, minf(1.0, delta * 12.0))
	body.rotation.y = roll if pose == "slip" else lerp_angle(body.rotation.y, 0.0, k)
	body.position.y = lerpf(body.position.y, lift, k)
	rotation.y = lerp_angle(rotation.y, turn * facing, minf(1.0, delta * 9.0))
	blink -= delta
	if blink < -0.1:
		blink = randf_range(1.0, 4.0)
	parts.shut.visible = eyes == "calm" and blink < 0.0
	parts.lids.visible = eyes == "calm"
	parts.mouth.visible = yell or talking > 0.0


func _ease(joint: String, goal: Vector3, k: float) -> void:
	angles[joint] = angles[joint].lerp(goal, k)
	skeleton.set_bone_pose_rotation(skeleton.find_bone(joint), Quaternion.from_euler(angles[joint]))
