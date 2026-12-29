class_name ElephantView
extends Node3D
## Mabel, behind the lodge. She walks past the back of it, looks in where the
## wall is open, and puts her trunk into whatever bucket she is called to. The
## trunk finds its own way there, joint by joint.

const SIZE := 6.0
## She stands on the ground, not on the floor boards.
const GROUND := -0.27
const LANE := -4.6
const RINGS := 5
const LEG := 0.27

var body: Node3D
var skeleton: Skeleton3D
var parts: Dictionary = {}
var angles: Dictionary = {}
var clock := 0.0
var blink := 2.0
var talking := 0.0
var stride := 0.0
var was := Vector3.INF
## Where the bucket hangs, and whoever gets what is in it.
var bucket := Vector3.INF
var target := Vector3.INF
var spray_left := 0.0
var high := false # it hangs upstairs
var trunk: Array[Quaternion] = []
var tip := Vector3.ZERO # the end of the last ring, seen from its joint
var jet: CPUParticles3D
var folds: Array[float] = [1.0, 1.0, 1.0, 1.0]


func setup(who: String) -> void:
	body = Mk.pivot(self, Vector3(0, GROUND, 0))
	var model: Node3D = load(CharacterView.ART + who + ".glb").instantiate()
	model.scale = Vector3.ONE * SIZE
	body.add_child(model)
	skeleton = model.find_children("*", "Skeleton3D", true, false)[0]
	var paint := CharacterView.painted(who)
	for part: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		parts[str(part.name)] = part
		part.material_override = paint
		part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		part.extra_cull_margin = 4.0
	for i in skeleton.get_bone_count():
		angles[skeleton.get_bone_name(i)] = Vector3.ZERO
	for i in RINGS:
		trunk.append(Quaternion.IDENTITY)
	tip = skeleton.get_bone_rest(skeleton.find_bone("trunk%d" % (RINGS - 1))).origin * Vector3(0, 0.5, 0) + Vector3(0, -0.005, 0.035)
	var shade := CharacterView.soft_shadow(Vector2(2.6, 3.6))
	shade.position.y += GROUND
	add_child(shade)
	_build_jet()


func _build_jet() -> void:
	jet = CPUParticles3D.new()
	jet.emitting = false
	jet.amount = 150
	jet.lifetime = 0.75
	jet.local_coords = false
	jet.spread = 5.0
	jet.gravity = Vector3(0, -7.0, 0)
	jet.scale_amount_min = 0.5
	jet.scale_amount_max = 1.4
	var drop := SphereMesh.new()
	drop.radius = 0.06
	drop.height = 0.12
	drop.radial_segments = 7
	drop.rings = 4
	var wet := StandardMaterial3D.new()
	wet.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	wet.vertex_color_use_as_albedo = true
	wet.vertex_color_is_srgb = true
	var shades := Gradient.new()
	shades.set_color(0, Color(0.72, 0.74, 0.8))
	shades.set_color(1, Color(1.12, 1.12, 1.1))
	jet.color_initial_ramp = shades
	drop.material = wet
	jet.mesh = drop
	jet.extra_cull_margin = 6.0
	jet.top_level = true
	add_child(jet)


## Everything in the bucket, at whoever was silly enough to walk by.
func spray(at: Vector3, color: Color, fling := false) -> void:
	target = at
	spray_left = 1.25
	if fling: # nothing comes out: something goes up
		target = at + Vector3(0, 2.4, 0)
		return
	jet.color = color
	jet.emitting = true


## Where the bucket is that she has been called to; `up` for the bath deck.
func reach_for(at: Vector3, up: bool) -> void:
	bucket = at
	high = up


func show_pose(pose: String, facing: int, delta: float) -> void:
	clock += delta
	talking = maxf(0.0, talking - delta)
	spray_left = maxf(0.0, spray_left - delta)
	if spray_left > 0.0:
		pose = "trunk"
	jet.emitting = jet.emitting and spray_left > 0.25
	var breath := sin(clock * 1.1)
	var head := Vector3(0.04 * breath, 0.1 * sin(clock * 0.45), 0)
	var chest := Vector3.ZERO
	var hips := Vector3.ZERO
	var tail := Vector3(0.05, 0, 0.35 * sin(clock * 1.9) * maxf(0.0, sin(clock * 0.6)))
	# The ears fan her, slowly, then twice quickly
	var flap := 0.12 * sin(clock * 1.3) + 0.35 * maxf(0.0, sin(clock * 0.7) - 0.6) * sin(clock * 7.0)
	var ear := 0.35 + flap
	var legs := [0.0, 0.0, 0.0, 0.0]
	var knees := [0.0, 0.0, 0.0, 0.0]
	var folded := [1.0, 1.0, 1.0, 1.0]
	var curl := [0.12 + 0.05 * sin(clock * 0.9), 0.04, 0.0, -0.05, -0.12]
	var swing := 0.1 * sin(clock * 0.8)
	var pitch := 0.0
	var lift := 0.0
	var turn := 1.35
	var depth := 0.0
	var speed := 5.0
	var gone := absf(position.x - was.x) if was != Vector3.INF else 0.0
	was = position
	match pose:
		"walk", "flee":
			# One foot at a time, the hind ones into the prints of the front ones
			var hurry := pose == "flee"
			stride += (gone if gone > 0.0 and gone < 0.6 else 1.1 * delta) / (2.7 if hurry else 2.2)
			for i in 4:
				var at := Footwork.paw(stride + [0.25, 0.75, 0.0, 0.5][i], 0.62 if not hurry else 0.5)
				var angle := asin(clampf(at.x * 0.55 / (LEG * SIZE), -0.7, 0.7))
				legs[i] = -angle - (0.25 * at.y if i < 2 else 0.1 * at.y)
				knees[i] = (0.75 if i < 2 else 0.55) * at.y
				folded[i] = 1.0 / cos(angle) if at.y <= 0.0 else 1.0
			var w := stride * TAU
			lift = 0.035 * cos(w * 2.0)
			hips = Vector3(0, 0.03 * sin(w), 0.03 * sin(w))
			chest = Vector3(0.02 * cos(w * 2.0), -0.04 * sin(w), -0.03 * sin(w))
			head = Vector3(0.06 * cos(w * 2.0 - 0.7), 0.05 * sin(w), 0)
			swing = 0.22 * sin(w - 0.6)
			curl = [0.1, 0.08 + 0.05 * cos(w), 0.02, -0.08, -0.2]
			if hurry:
				# Trunk up, ears out: peanuts!
				head.x -= 0.18
				ear = 0.95 + 0.25 * sin(w * 2.0)
				curl = [-0.55, -0.45, -0.4, 0.35, 0.6]
				tail.x = 0.9
			speed = 16.0
		"drink":
			# Down, a long pull, then up and in
			var c := fposmod(clock, 6.0)
			var up := smoothstep(2.6, 3.4, c) * (1.0 - smoothstep(5.2, 5.9, c))
			head.x = lerpf(0.28, 0.02, up)
			curl = [lerpf(0.1, 0.35, up), lerpf(-0.05, 0.65, up), lerpf(-0.1, 0.95, up), lerpf(-0.1, 0.8, up), lerpf(0.1, 0.45, up)]
			swing *= 1.0 - up
			turn = 0.95
		"graze":
			# Wraps it round a tuft, tugs, and stows it away
			var c := fposmod(clock, 5.0)
			var tug := smoothstep(1.4, 1.6, c) * (1.0 - smoothstep(1.6, 1.9, c))
			var up := smoothstep(1.9, 2.8, c) * (1.0 - smoothstep(4.0, 4.8, c))
			head.x = lerpf(0.22, 0.05, up) - 0.12 * tug
			head.y = 0.15 * (1.0 - up)
			curl = [lerpf(-0.05, 0.4, up), lerpf(0.05, 0.7, up), lerpf(0.15, 0.95, up), lerpf(0.4, 0.8, up), lerpf(0.75, 0.5, up)]
			turn = 0.9
		"trunk":
			# Face to the lodge. Downstairs she bows her head to look in; for the
			# bath she puts her front feet up on the edge of the deck.
			turn = 0.0
			swing = 0.0
			ear = 0.75 + flap
			if high:
				pitch = -0.72
				depth = 0.75
				lift = 1.75
				legs = [-0.55, -0.55, 0.72, 0.72]
				knees = [0.95, 0.95, 0.0, 0.0]
				chest.x = -0.1
				head.x = 0.62 + 0.05 * breath
			else:
				depth = -0.15
				lift = -0.62
				folded = [0.6, 0.6, 0.72, 0.72]
				head.x = 0.12 + 0.04 * breath
			if spray_left > 0.0:
				head.x += 0.05 * sin(clock * 34.0) * minf(1.0, spray_left * 2.0)
				ear = 1.15
			head.y = 0.0
	var k := 1.0 - exp(-delta * speed)
	var slow := 1.0 - exp(-delta * 4.0)
	for i in 4:
		var side: String = [".L", ".R"][i % 2]
		_ease(("front" if i < 2 else "back") + side, Vector3(legs[i], 0, 0), k)
		_ease(("knee" if i < 2 else "hock") + side, Vector3(knees[i], 0, 0), k)
		folds[i] = lerpf(folds[i], folded[i], k)
		skeleton.set_bone_pose_scale(skeleton.find_bone(("front" if i < 2 else "back") + side), Vector3(1, folds[i], 1))
	_ease("hips", hips, k)
	_ease("chest", chest, slow)
	_ease("head", head, slow)
	_ease("tail", tail, k)
	_ease("ear.L", Vector3(0, -ear + 0.55, 0), k)
	_ease("ear.R", Vector3(0, ear - 0.55, 0), k)
	rotation.y = lerp_angle(rotation.y, turn * facing, 1.0 - exp(-delta * 3.2))
	body.rotation.x = lerp_angle(body.rotation.x, pitch, 1.0 - exp(-delta * 3.0))
	body.position = body.position.lerp(Vector3(0, GROUND + lift, depth), 1.0 - exp(-delta * 3.5))
	if pose == "trunk" and bucket != Vector3.INF and absf(rotation.y) < 0.9:
		var goal := target if spray_left > 0.0 else bucket + Vector3(0, 0.02 * sin(clock * 3.0), 0)
		_reach(goal, 1.0 - exp(-delta * (11.0 if spray_left > 0.0 else 4.5)))
	else:
		for i in RINGS:
			trunk[i] = trunk[i].slerp(Quaternion.from_euler(Vector3(-curl[i], 0, swing * (0.5 + 0.2 * i))), 1.0 - exp(-delta * 4.5))
			skeleton.set_bone_pose_rotation(_ring(i), trunk[i])
	if jet.emitting:
		var from := nozzle()
		var way := target - from
		jet.global_position = from
		var time := clampf(way.length() / 7.0, 0.15, 0.5)
		jet.lifetime = time * 1.5
		jet.direction = (way / time + Vector3(0, 3.5 * time, 0)).normalized()
		var push := (way / time + Vector3(0, 3.5 * time, 0)).length()
		jet.initial_velocity_min = push * 0.85
		jet.initial_velocity_max = push * 1.1
	blink -= delta
	if blink < -0.18:
		blink = randf_range(2.0, 6.0)
	parts.shut.visible = blink < 0.0
	parts.lids.visible = true
	parts.mouth.visible = spray_left > 0.0 or talking > 0.0


func _ring(i: int) -> int:
	return skeleton.find_bone("trunk%d" % i)


## The end of the trunk, in the world.
func nozzle() -> Vector3:
	return skeleton.global_transform * (skeleton.get_bone_global_pose(_ring(RINGS - 1)) * tip)


## Turns each ring a little, from the last to the first, until the end of the
## trunk points where it should. Rings bend only so far, which keeps the curve.
func _reach(at: Vector3, k: float) -> void:
	var goal := skeleton.global_transform.affine_inverse() * at
	var wanted := trunk.duplicate()
	for turn_ in 6:
		for i in range(RINGS - 1, -1, -1):
			var bone := _ring(i)
			var here := skeleton.get_bone_global_pose(bone)
			var end := skeleton.get_bone_global_pose(_ring(RINGS - 1)) * tip
			var a := (end - here.origin).normalized()
			var b := (goal - here.origin).normalized()
			if a.dot(b) > 0.9999 or a.dot(b) < -0.999:
				continue
			var parent := skeleton.get_bone_global_pose(skeleton.get_bone_parent(bone)).basis.orthonormalized().get_rotation_quaternion()
			var local: Quaternion = parent.inverse() * Quaternion(a, b) * parent * wanted[i]
			var most: float = [1.9, 1.0, 0.8, 0.75, 0.7][i]
			var angle := local.get_angle()
			if angle > PI:
				angle -= TAU
			if absf(angle) > most:
				local = Quaternion.IDENTITY.slerp(local, most / absf(angle))
			wanted[i] = local.normalized()
			skeleton.set_bone_pose_rotation(bone, wanted[i])
	for i in RINGS:
		trunk[i] = trunk[i].slerp(wanted[i], k)
		skeleton.set_bone_pose_rotation(_ring(i), trunk[i])


func _ease(joint: String, goal: Vector3, k: float) -> void:
	angles[joint] = angles[joint].lerp(goal, k)
	skeleton.set_bone_pose_rotation(skeleton.find_bone(joint), Quaternion.from_euler(angles[joint]))
