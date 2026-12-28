class_name CatView
extends Node3D
## Biscuit or Bandit. Same idea as CharacterView, but on four legs.

const SIZE := 1.3

var body: Node3D
var skeleton: Skeleton3D
var parts: Dictionary = {}
var angles: Dictionary = {}
var clock := 0.0
var blink := 2.0
var talking := 0.0
## The length of a leg, how far the paws have come, and where he was.
const LEG := 0.19
var stride := 0.0
var was := Vector3.INF
var trail := 0.0 # the tail swings out in the turns
var trail_speed := 0.0
var folds: Array[float] = [1.0, 1.0, 1.0, 1.0]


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
	var paws: Array[float] = []
	var gone := Vector2(position.x - was.x, position.y - was.y).length() if was != Vector3.INF else 0.0
	was = position
	var pitch := 0.0
	var roll := 0.0
	var roll_hips := 0.0
	var lift := 0.0
	var turn := 1.2
	var eyes := "calm"
	var yell := false
	match pose:
		"walk":
			# Paws in diagonal pairs, the back ones a moment later; each stays
			# where it is put until the body has passed over it.
			stride += (gone if gone > 0.0 and gone < 0.5 else 0.9 * delta) / 0.46
			for i in 4:
				var at := Footwork.paw(stride + [0.0, 0.5, 0.56, 0.06][i], 0.5)
				var angle := asin(clampf(at.x * 0.115 / (LEG * SIZE), -0.9, 0.9))
				legs[i] = -angle
				paws.append((1.0 - 0.3 * at.y) / cos(angle))
			var w := stride * TAU
			lift = 0.006 * cos(w * 2.0)
			chest = Vector3(0, 0.09 * sin(w), 0.05 * sin(w))
			roll_hips = 0.09 * sin(w + 0.4)
			head = Vector3(0.04 * cos(w * 2.0 - 0.8), -0.09 * sin(w), 0)
			tail = Vector3(-0.35, 0.12 * sin(w), 0)
			tip = Vector3(0.25 + 0.1 * cos(w), 0, 0.25 * sin(w - 0.9))
		"flee":
			# Gather, stretch, gather, stretch
			stride += (gone if gone > 0.0 and gone < 0.5 else 3.2 * delta) / 1.05
			for i in 4:
				var at := Footwork.paw(stride + [0.0, 0.08, 0.5, 0.56][i], 0.32)
				legs[i] = -at.x * 0.85
				paws.append(1.0 - 0.35 * at.y)
			var w := stride * TAU
			lift = 0.05 + 0.05 * cos(w * 2.0 - 1.0)
			pitch = 0.2 * sin(w + 0.3)
			chest.x = 0.22 * cos(w)
			head.x = -0.2 * cos(w) - pitch
			tail = Vector3(-0.7 + 0.3 * sin(w - 0.8), 0, 0)
			tip = Vector3(0.4 * sin(w - 1.6), 0, 0)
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
	var quick := 1.0 - exp(-delta * 45.0) if not paws.is_empty() else k
	if paws.is_empty():
		paws = [folded.x, folded.x, folded.y, folded.y]
	# Head first into a turn, and the tail swings out behind.
	var heading := angle_difference(rotation.y, turn * facing)
	head.y += clampf(heading, -1.0, 1.0) * 0.5
	trail_speed += ((heading * -0.5 - trail) * 90.0 - trail_speed * 7.0) * minf(delta, 0.03)
	trail += trail_speed * minf(delta, 0.03)
	tail.y += trail
	tip.y += trail * 1.4
	_ease("front.L", Vector3(legs[0], 0, 0), quick)
	_ease("front.R", Vector3(legs[1], 0, 0), quick)
	_ease("back.L", Vector3(legs[2], 0, 0), quick)
	_ease("back.R", Vector3(legs[3], 0, 0), quick)
	_ease("tail", tail, k)
	_ease("tip", tip, k)
	_ease("head", head, k)
	_ease("chest", chest, k)
	_ease("hips", Vector3(0, 0, roll_hips), k)
	for i in 4:
		folds[i] = lerpf(folds[i], paws[i], quick)
		skeleton.set_bone_pose_scale(skeleton.find_bone(["front.L", "front.R", "back.L", "back.R"][i]), Vector3(1, folds[i], 1))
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
