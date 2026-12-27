class_name CharacterView
extends Node3D
## A chunky puppet posed in code. Call show_pose() every frame with the name
## of the pose; limbs ease towards it.

var body: Node3D
var head: Node3D
var arm_l: Node3D
var arm_r: Node3D
var leg_l: Node3D
var leg_r: Node3D
var skin: StandardMaterial3D
var skin_color: Color
var tint := Color.WHITE
var tint_left := 0.0
var clock := 0.0
var pose_time := 0.0
var pose := ""
var is_baz := false
var hand_prop: MeshInstance3D


func setup(baz: bool) -> void:
	is_baz = baz
	skin_color = Color("f2b591") if baz else Color("c68863")
	skin = Mk.fresh_mat(skin_color)
	body = Mk.pivot(self, Vector3.ZERO)
	var robe := Color("e9a820") if baz else Color("17a398")
	var trousers := Color("7d5ba6") if baz else Color("33415c")
	var wide := 0.36 if baz else 0.25
	var hip := 0.68 if baz else 0.6
	var chest := hip + (0.4 if baz else 0.33)

	var torso := Mk.pill(body, wide, wide * 2 + 0.3, Vector3(0, chest, 0), robe)
	torso.scale.z = 0.9
	if baz:
		# Open bathrobe over a vest, tied under the belly.
		Mk.ball(body, 0.31, Vector3(0, chest - 0.05, 0.11), Props.WHITE)
		Mk.tube(body, 0.37, 0.38, 0.08, Vector3(0, chest - 0.2, 0), Color("b97f10")).scale.z = 0.95
		Mk.tube(body, 0.36, 0.42, 0.35, Vector3(0, hip - 0.02, -0.02), robe).scale.z = 0.85
	else:
		Mk.box(body, Vector3(0.26, 0.14, 0.05), Vector3(0, chest - 0.12, 0.21), Color("118a80"))
		Mk.pill(body, 0.15, 0.36, Vector3(0, chest + 0.27, -0.1), Color("118a80")).rotation.z = PI / 2

	head = Mk.pivot(body, Vector3(0, chest + (0.6 if baz else 0.5), 0.02))
	var r := 0.27 if baz else 0.24
	Mk.add(head, _sphere(r), Vector3.ZERO, skin)
	Mk.add(head, _sphere(r * 0.27), Vector3(0, -0.02, r), skin)
	for side: float in [-1.0, 1.0]:
		Mk.ball(head, r * 0.27, Vector3(side * r * 0.36, r * 0.22, r * 0.8), Color.WHITE)
		Mk.ball(head, r * 0.13, Vector3(side * r * 0.36, r * 0.22, r * 1.02), Props.INK)
		Mk.add(head, _sphere(r * 0.2), Vector3(side * r, 0, 0), skin)
	if baz:
		var hair := Color("7a3b1d")
		Mk.ball(head, 0.27, Vector3(0, 0.07, -0.05), hair)
		Mk.ball(head, 0.13, Vector3(0, 0.36, -0.06), hair)
		for side: float in [-1.0, 1.0]:
			var tache := Mk.pill(head, 0.05, 0.2, Vector3(side * 0.08, -0.1, 0.26), hair)
			tache.rotation.z = side * 1.2
			Mk.box(head, Vector3(0.11, 0.03, 0.04), Vector3(side * 0.1, 0.16, 0.24), hair)
	else:
		Mk.ball(head, 0.255, Vector3(0, 0.05, -0.03), Color("ff6b35"))
		Mk.tube(head, 0.255, 0.26, 0.09, Vector3(0, 0.1, 0.0), Color("ffa07a")).rotation.x = -0.15
		Mk.ball(head, 0.08, Vector3(0, 0.32, -0.05), Props.WHITE)

	var arm := 0.5 if baz else 0.42
	arm_l = _limb(Vector3(-wide - 0.03, chest + 0.2, 0), arm, 0.09 if baz else 0.075, robe, true)
	arm_r = _limb(Vector3(wide + 0.03, chest + 0.2, 0), arm, 0.09 if baz else 0.075, robe, true)
	leg_l = _limb(Vector3(-wide * 0.45, hip, 0), hip - 0.05, 0.11 if baz else 0.09, trousers, false)
	leg_r = _limb(Vector3(wide * 0.45, hip, 0), hip - 0.05, 0.11 if baz else 0.09, trousers, false)
	hand_prop = Mk.box(arm_r, Vector3(0.1, 0.24, 0.08), Vector3(0, -arm, 0.08), Color("c1121f"))
	hand_prop.visible = false


func _sphere(radius: float) -> SphereMesh:
	var mesh := SphereMesh.new()
	mesh.radius = radius
	mesh.height = radius * 2
	mesh.radial_segments = 20
	mesh.rings = 10
	return mesh


func _limb(at: Vector3, length: float, thick: float, color: Color, is_arm: bool) -> Node3D:
	var joint := Mk.pivot(body, at)
	Mk.pill(joint, thick, length, Vector3(0, -length / 2, 0), color)
	if is_arm:
		Mk.add(joint, _sphere(thick * 1.15), Vector3(0, -length, 0), skin)
	else:
		var shoe := Mk.pill(joint, thick * 0.95, thick * 3.2, Vector3(0, -length, thick * 0.6), Color("ef476f") if is_baz else Props.WHITE)
		shoe.rotation.x = PI / 2
	return joint


func stain(color: Color, seconds: float) -> void:
	tint = color
	tint_left = seconds


func show_pose(new_pose: String, facing: int, delta: float) -> void:
	clock += delta
	pose_time += delta
	if new_pose != pose:
		pose = new_pose
		pose_time = 0.0
	tint_left = maxf(0.0, tint_left - delta)
	skin.albedo_color = skin.albedo_color.lerp(tint if tint_left > 0.0 else skin_color, minf(1.0, delta * 8.0))

	# Limb targets are (pitch, roll); a negative pitch swings a limb forwards.
	var al := Vector2(0, -0.15)
	var ar := Vector2(0, 0.15)
	var ll := 0.0
	var lr := 0.0
	var lean := 0.0
	var roll := 0.0
	var lift := sin(clock * 2.2) * 0.012
	var shift := 0.0
	var turn := 0.95
	var look := 0.0
	var squash := Vector3.ONE
	var snap := 14.0
	var stride := sin(clock * 9.0)
	var shake := sin(clock * 38.0)
	match pose:
		"walk":
			ll = stride * 0.6
			lr = -stride * 0.6
			al.x = -stride * 0.5
			ar.x = stride * 0.5
			lift = absf(cos(clock * 9.0)) * 0.05
			roll = stride * 0.05 if is_baz else 0.0
		"run":
			stride = sin(clock * 15.0)
			ll = stride
			lr = -stride
			lean = 0.3
			al.x = -2.4 + stride * 0.4
			ar.x = -2.4 - stride * 0.4
			lift = absf(cos(clock * 15.0)) * 0.1
			snap = 25.0
		"sneak":
			stride = sin(clock * 6.0)
			ll = stride * 0.5 - 0.4
			lr = -stride * 0.5 - 0.4
			lean = 0.45
			al = Vector2(-1.5 + stride * 0.2, -0.2)
			ar = Vector2(-1.5 - stride * 0.2, 0.2)
			lift = -0.08
		"crouch":
			ll = -0.4
			lr = -0.4
			lean = 0.4
			al.x = -1.2
			ar.x = -1.2
			lift = -0.08
		"climb":
			al.x = -2.6 + stride * 0.4
			ar.x = -2.6 - stride * 0.4
			ll = -0.5 + stride * 0.4
			lr = -0.5 - stride * 0.4
			turn = PI / 2 if facing > 0 else PI / 2
		"work":
			al.x = -1.4 + sin(clock * 16.0) * 0.25
			ar.x = -1.4 - sin(clock * 16.0) * 0.25
			lean = 0.2
			turn = 2.6
		"sit":
			ll = -1.5
			lr = -1.5
			lift = -0.06
			lean = -0.12
			al.x = -0.5
			ar.x = -0.9 + (sin(clock * 3.0) * 0.5 if fmod(clock, 5.0) < 2.0 else 0.0)
			turn = 0.25
		"eat":
			ar.x = -1.9 + sin(clock * 7.0) * 0.5
			al.x = -1.2
			look = sin(clock * 7.0) * 0.08
		"phone":
			ar = Vector2(-2.7, 0.35)
			al.x = -0.6 + sin(clock * 4.0) * 0.4
			look = 0.15
		"brush":
			ar.x = -2.2 + sin(clock * 20.0) * 0.12
			turn = 0.7
		"shower":
			al = Vector2(-2.7 + sin(clock * 9.0) * 0.3, 0.2)
			ar = Vector2(-2.7 - sin(clock * 9.0) * 0.3, -0.2)
			roll = sin(clock * 4.0) * 0.08
			turn = 0.4
		"sleep":
			lean = -PI / 2
			lift = 0.86 + sin(clock * 1.8) * 0.03
			shift = 0.85
			turn = PI / 2
		"look":
			look = sin(clock * 3.0) * 0.6
		"notice":
			al = Vector2(-2.6, -0.6)
			ar = Vector2(-2.6, 0.6)
			lift = maxf(0.0, sin(pose_time * 12.0)) * 0.2 * maxf(0.0, 1.0 - pose_time * 2.0)
			snap = 25.0
		"check":
			lean = 0.6
			ar.x = -1.6
			al.x = 0.6
			look = sin(clock * 5.0) * 0.3
		"gloat":
			al = Vector2(0.3, -0.9)
			ar = Vector2(0.3, 0.9)
			lift = absf(sin(clock * 9.0)) * 0.05
			turn = 0.3
		"cheer":
			al = Vector2(-2.9, -0.4)
			ar = Vector2(-2.9, 0.4)
			lift = absf(sin(clock * 8.0)) * 0.25
			turn = 0.2
		"burn":
			al = Vector2(-2.2 + shake * 0.5, -0.5)
			ar = Vector2(-2.2 - shake * 0.5, 0.5)
			ll = sin(clock * 20.0) * 0.6
			lr = -ll
			lift = absf(sin(clock * 11.0)) * 0.3
			turn = 0.95 * signf(sin(clock * 5.0))
			snap = 30.0
		"stuck", "stuck_sit":
			var pull := absf(sin(clock * 3.5))
			lean = 0.2 + pull * 0.5
			al = Vector2(-1.2 - pull, -0.5)
			ar = Vector2(-1.2 - pull, 0.5)
			roll = shake * 0.03
			turn = 0.4
			squash = Vector3(1.0 - pull * 0.1, 1.0 + pull * 0.16, 1.0)
			if pose == "stuck_sit":
				ll = -1.5
				lr = -1.5
				lift = -0.06
		"stuck_phone":
			ar = Vector2(-2.7, 0.35)
			al = Vector2(-2.6 + shake * 0.1, 0.5)
			roll = sin(clock * 9.0) * 0.25
			turn = 0.3
		"splat":
			al = Vector2(-1.6, -1.2)
			ar = Vector2(-1.6, 1.2)
			squash = Vector3(1.2, 1.05, 0.4)
			roll = sin(clock * 10.0) * 0.08
			turn = PI / 2 - 0.3
			snap = 30.0
		"blue", "puff":
			al = Vector2(-2.7 + shake * 0.06, 0.3)
			ar = Vector2(-2.7 + shake * 0.06, -0.3)
			lift = maxf(0.0, sin(pose_time * 9.0)) * 0.25 * maxf(0.0, 1.0 - pose_time)
			look = sin(clock * 6.0) * 0.4
			turn = 0.15
		"slip":
			var fall := minf(1.0, pose_time * 3.0)
			lean = -PI / 2 * fall
			lift = 0.25 * fall + sin(fall * PI) * 0.7
			shift = 0.5 * fall
			ll = -1.1 + sin(clock * 12.0) * 0.3
			lr = -1.1 - sin(clock * 12.0) * 0.3
			al = Vector2(-1.0, -1.2)
			ar = Vector2(-1.0, 1.2)
			turn = 0.9
			snap = 40.0
		"tumble":
			al = Vector2(-2.5, -1.0)
			ar = Vector2(-2.5, 1.0)
			ll = -1.0
			lr = -0.3
			turn = PI / 2
			snap = 40.0

	var k := minf(1.0, delta * snap)
	_ease_limb(arm_l, al, k)
	_ease_limb(arm_r, ar, k)
	leg_l.rotation.x = lerpf(leg_l.rotation.x, ll, k)
	leg_r.rotation.x = lerpf(leg_r.rotation.x, lr, k)
	rotation.y = lerp_angle(rotation.y, turn * facing if pose != "climb" else PI, minf(1.0, delta * 12.0))
	head.rotation.y = lerpf(head.rotation.y, look, k)
	body.scale = body.scale.lerp(squash, k)
	if pose == "tumble":
		body.rotation.x = -pose_time * 16.0
		var up := Vector3(0, cos(body.rotation.x), sin(body.rotation.x))
		body.position = Vector3(0, 0.8, 0) - up * 0.8
		return
	body.rotation.x = lerp_angle(body.rotation.x, lean, k)
	body.rotation.z = lerpf(body.rotation.z, roll, k)
	body.position = body.position.lerp(Vector3(0, lift, shift), k)


func _ease_limb(limb: Node3D, goal: Vector2, k: float) -> void:
	limb.rotation.x = lerpf(limb.rotation.x, goal.x, k)
	limb.rotation.z = lerpf(limb.rotation.z, goal.y, k)
