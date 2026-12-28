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
## The length of a leg, how far the feet have come, and where it was.
const LEG := 0.19
var stride := 0.0
var was := Vector3.INF
var folds := Vector2.ONE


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
	add_child(CharacterView.soft_shadow(Vector2(0.34, 0.5)))


func show_pose(pose: String, facing: int, delta: float) -> void:
	clock += delta
	talking = maxf(0.0, talking - delta)
	var head := Vector3(0, sin(clock * 0.8) * 0.5, 0)
	var chest := Vector3.ZERO
	var legs := Vector2.ZERO
	var wing := Vector2(0.0, 0.0) # spread and sweep
	var pitch := 0.0
	var waddle := 0.0
	var raised := Vector2.ONE
	var gone := Vector2(position.x - was.x, position.y - was.y).length() if was != Vector3.INF else 0.0
	was = position
	var lift := 0.0
	var turn := 1.2
	var speed := 12.0
	var eyes := "calm"
	var yell := false
	match pose:
		"walk":
			# Feet stay where they are put; the head stays put as well, then
			# catches up with a jerk. That is how they do it.
			stride += (gone if gone > 0.0 and gone < 0.5 else 0.9 * delta) / 0.36
			for i in 2:
				var at := Footwork.paw(stride + i * 0.5, 0.55)
				legs[i] = -asin(clampf(at.x * 0.1 / (LEG * SIZE), -0.9, 0.9))
				raised[i] = 1.0 - 0.3 * at.y if at.y > 0.0 else 1.0 / cos(legs[i])
			var w := stride * TAU
			var jerk := fposmod(stride * 2.0, 1.0)
			head = Vector3(lerpf(-0.18, 0.2, jerk) if jerk < 0.7 else lerpf(0.2, -0.18, (jerk - 0.7) / 0.3), 0, 0)
			waddle = 0.13 * cos(w - 0.9)
			lift = 0.006 * cos(w * 2.0)
			speed = 40.0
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
	folds = folds.lerp(raised, k)
	skeleton.set_bone_pose_scale(skeleton.find_bone("leg.L"), Vector3(1, folds.x, 1))
	skeleton.set_bone_pose_scale(skeleton.find_bone("leg.R"), Vector3(1, folds.y, 1))
	_ease("hips", Vector3(0, 0, waddle), k)
	head.y += clampf(angle_difference(rotation.y, turn * facing), -1.0, 1.0) * 0.5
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
