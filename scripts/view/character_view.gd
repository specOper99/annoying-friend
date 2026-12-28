class_name CharacterView
extends Node3D
## A sculpted figure (made by art/people.py) posed in code. Call show_pose()
## every frame with the name of the pose; joints ease towards it.

const ART := "res://assets/people/"
## Slightly larger than life, so they read well from across the house.
const SIZE := 1.14
const SKIN_PARTS := ["skin", "lids", "shut"]
## Stay clean whatever is thrown at them: a face without eyes is only eerie.
const FACE_PARTS := ["eyes", "mouth", "lips"]
## Heads are this much larger than life. Faces do the comedy, and the camera
## is far away.
const HEADS := {"baz": 1.42, "player": 1.5, "landlady": 1.5, "ranger": 1.5, "driver": 1.42, "tiny": 1.3, "pearl": 1.5, "coach": 1.42}
## Eyebrows, likewise: they have to be read from across the house.
const BROWS := {"baz": 1.4, "player": 1.2, "landlady": 1.15, "ranger": 1.2, "driver": 1.15, "tiny": 1.3, "pearl": 1.15, "coach": 1.15}
## How far each head is pushed down into its collar.
const NECKS := {"player": 0.05, "landlady": 0.045, "ranger": 0.045, "driver": 0.02, "tiny": 0.03, "pearl": 0.045, "coach": 0.02}
## How far each upper lid hangs when nothing is going on, in radians.
const LIDS := {"baz": 0.12, "player": -0.45, "landlady": -0.05, "ranger": -0.1, "driver": -0.6, "tiny": 0.05, "pearl": -0.45, "coach": -0.35}
## Where Baz's chest was sculpted, before his legs were shortened.
const SCULPTED_CHEST := 0.98
## Reactions that open with a "take": he freezes, then it hits him.
const TAKES := ["burn", "stuck", "stuck_sit", "stuck_phone", "nip", "feathers", "net", "itch", "blue", "puff", "kelp", "soot", "glow", "smoothie", "stuck_curl", "notice", "gasp"]
const TAKE_TIME := 0.5

var body: Node3D
var skeleton: Skeleton3D
var parts: Dictionary = {}
var skin: ShaderMaterial
var outfit: ShaderMaterial
var hair: ShaderMaterial
var skin_tint := Color.WHITE
var skin_glow := Color.BLACK
var outfit_glow := Color.BLACK
var held: Dictionary = {}
var blob: MeshInstance3D
var tint := Color.WHITE
var tint_left := 0.0
var tint_all := false
var clock := 0.0
var pose_time := 0.0
var pose := ""
var is_baz := false
var blink := 2.0
var head_size := 1.0
var lid_rest := 0.0
var neck := 0.0
## What the shortened legs took off his height.
var drop := 0.0
## How angry he still is, 0 to 1: a red face, steam and stamping about.
var temper := 0.0
var steam: Array[CPUParticles3D] = []
## Which way the eyes point: x to his left, y up, in radians.
var gaze := Vector2.ZERO
var glance := Vector2.ZERO
var glance_left := 0.0
var gape := 0.0
var lids := 0.0
var bulge := 1.0
## Lengths of thigh and shin, to keep the feet on the ground.
var thigh := 0.0
var shin := 0.0
## The current angles, eased towards each pose: joint name -> Vector3.
var angles: Dictionary = {}
var speeds: Dictionary = {}
var trail: Dictionary = {} # what swings along: where it is and how fast
var talking := 0.0
var pizza: Node3D
var worn: Dictionary = {} # what a prank left on him: name -> {parts, left}


## `look` is the outfit: the name of the model to use, if not his usual one.
func setup(who: String, look := "") -> void:
	var baz := who == "baz"
	is_baz = baz
	clock = {"baz": 0.0, "player": 1.7}.get(who, 3.1)
	scale = Vector3.ONE * SIZE
	body = Mk.pivot(self, Vector3.ZERO)
	var model: Node3D = load(ART + (look if look != "" else who) + ".glb").instantiate()
	body.add_child(model)
	skeleton = model.find_children("*", "Skeleton3D", true, false)[0]
	var art := look if look != "" else who
	skin = painted(art, 1.0)
	outfit = painted(art)
	hair = painted(art, 0.0, 1.0)
	# Dull, or the black of the eyes would catch the light and look blind.
	var clean := StandardMaterial3D.new()
	clean.albedo_texture = load(ART + art + ".webp")
	clean.metallic_specular = 0.0
	clean.roughness = 1.0
	for part: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		parts[str(part.name)] = part
		part.material_override = skin if str(part.name) in SKIN_PARTS else clean if str(part.name) in FACE_PARTS else hair if str(part.name) == "hair" else outfit
		part.extra_cull_margin = 1.0
	for i in skeleton.get_bone_count():
		angles[skeleton.get_bone_name(i)] = Vector3.ZERO
	thigh = -skeleton.get_bone_rest(skeleton.find_bone("shin.L")).origin.y
	shin = -skeleton.get_bone_rest(skeleton.find_bone("foot.L")).origin.y
	head_size = HEADS.get(who, 1.42) if skeleton.find_bone("jaw") >= 0 else 1.0
	for side: String in [".L", ".R"]:
		if skeleton.find_bone("brow" + side) >= 0:
			_ease_part("brow" + side, Vector3(minf(1.15, BROWS.get(who, 1.15)), BROWS.get(who, 1.15), 1.15), 1.0)
	neck = NECKS.get(who, 0.03) if head_size > 1.0 and not baz else 0.0
	lid_rest = LIDS.get(who, -0.4)
	lids = lid_rest
	if baz:
		drop = SCULPTED_CHEST - skeleton.get_bone_global_rest(skeleton.find_bone("chest")).origin.y
	blob = soft_shadow(Vector2(1.09, 0.84) if baz else Vector2(0.88, 0.68))
	add_child(blob)
	if baz:
		_build_held()
		_build_worn()
		_build_steam()
	if who == "tiny":
		_build_barbell()
	if who in ["baz", "driver"]:
		_build_pizza()


## What a figure is covered in: skin, hair, or cloth if neither.
static func painted(art: String, flesh := 0.0, strands := 0.0) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = preload("res://shaders/people.gdshader")
	m.set_shader_parameter("picture", load(ART + art + ".webp"))
	m.set_shader_parameter("relief", load(ART + art + "_relief.webp"))
	m.set_shader_parameter("has_relief", true)
	m.set_shader_parameter("flesh", flesh)
	m.set_shader_parameter("strands", strands)
	return m


## A soft patch of shade for the floor.
static func soft_shadow(size: Vector2) -> MeshInstance3D:
	var fade := Gradient.new()
	fade.set_color(0, Color(0.05, 0.02, 0.02, 0.5))
	fade.set_color(1, Color(0.05, 0.02, 0.0, 0.0))
	var spot := GradientTexture2D.new()
	spot.gradient = fade
	spot.fill = GradientTexture2D.FILL_RADIAL
	spot.fill_from = Vector2(0.5, 0.5)
	spot.fill_to = Vector2(1.0, 0.5)
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.albedo_texture = spot
	var quad := QuadMesh.new()
	quad.size = size
	quad.orientation = PlaneMesh.FACE_Y
	var patch := MeshInstance3D.new()
	patch.mesh = quad
	patch.position.y = 0.012
	patch.material_override = m
	patch.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return patch


## Things Baz holds in his right hand, by pose.
func _build_held() -> void:
	var hand := BoneAttachment3D.new()
	skeleton.add_child(hand)
	hand.bone_name = "fore.R"
	var red := Color("8e2a1e")
	var phone := Mk.pivot(hand, Vector3(-0.03, -0.36, 0.05))
	Mk.pill(phone, 0.017, 0.22, Vector3.ZERO, red)
	for end: float in [-1.0, 1.0]:
		Mk.tube(phone, 0.034, 0.026, 0.035, Vector3(0.022, end * 0.1, 0), red).rotation.z = PI / 2
	var brush := Mk.pivot(hand, Vector3(-0.03, -0.38, 0.06))
	brush.rotation.x = PI / 2 - 0.3
	Mk.pill(brush, 0.008, 0.2, Vector3(0, 0.03, 0), Color("3f7f8c"))
	Mk.box(brush, Vector3(0.014, 0.035, 0.022), Vector3(0, 0.12, 0.014), Color("efe6d2"))
	var snack := Mk.pivot(hand, Vector3(-0.03, -0.4, 0.07))
	for layer: Array in [[-0.03, "c98f4e", 0.024], [-0.008, "7da047", 0.012], [0.004, "b5422f", 0.012], [0.027, "c98f4e", 0.026]]:
		Mk.box(snack, Vector3(0.12, layer[2], 0.12), Vector3(0, layer[0], 0), Color(layer[1]))
	# The smallest dumb-bell in the building, and a pint of something green
	var bell := Mk.pivot(hand, Vector3(-0.03, -0.4, 0.06))
	bell.rotation.y = 0.3
	Mk.pill(bell, 0.014, 0.17, Vector3.ZERO, Color("c9c4bb")).rotation.x = PI / 2
	for end: float in [-1.0, 1.0]:
		Mk.tube(bell, 0.052, 0.052, 0.05, Vector3(0, 0, end * 0.085), Color("e2708a")).rotation.x = PI / 2
	var glass := Mk.pivot(hand, Vector3(-0.03, -0.42, 0.08))
	glass.rotation.x = 1.9
	Mk.tube(glass, 0.052, 0.04, 0.19, Vector3(0, 0.03, 0), Color("8fbf4a")).material_override = Mk.shiny(Color("8fbf4a"))
	Mk.tube(glass, 0.054, 0.054, 0.02, Vector3(0, 0.13, 0), Color("dfeccb"))
	Mk.tube(glass, 0.007, 0.007, 0.16, Vector3(0.02, 0.19, 0), Color("d8452f"))
	for thing: Node3D in [phone, brush, snack, bell, glass]:
		thing.position += Vector3(0, -0.03, 0.01)
		thing.scale = Vector3.ONE * 1.3
	held = {"phone": phone, "stuck_phone": phone, "brush": brush, "eat": snack, "curl": bell, "stuck_curl": bell, "drink": glass}
	for thing: Node3D in held.values():
		thing.visible = false


## More plates than the bar was made for.
func _build_barbell() -> void:
	var bar := Mk.pivot(body, Vector3.ZERO)
	Mk.tube(bar, 0.018, 0.018, 1.9, Vector3.ZERO, Color("c9c4bb")).rotation.z = PI / 2
	for side: float in [-1.0, 1.0]:
		for i in 3:
			var plate := Mk.tube(bar, 0.24 - i * 0.035, 0.24 - i * 0.035, 0.06, Vector3(side * (0.68 + i * 0.075), 0, 0), Color(["2b2d30", "b8402c", "2b2d30"][i]))
			plate.rotation.z = PI / 2
	bar.visible = false
	held = {"press": bar}


## Two jets from the ears.
func _build_steam() -> void:
	for side: float in [-1.0, 1.0]:
		var jet := CPUParticles3D.new()
		var ball := SphereMesh.new()
		ball.radius = 0.055
		ball.height = 0.11
		ball.radial_segments = 10
		ball.rings = 5
		ball.material = Mk.fresh_mat(Color(1, 1, 1, 0.75))
		jet.mesh = ball
		jet.amount = 12
		jet.lifetime = 0.6
		jet.direction = Vector3(side, 0.55, 0)
		jet.spread = 12.0
		jet.initial_velocity_min = 0.9
		jet.initial_velocity_max = 1.3
		jet.gravity = Vector3(0, 0.9, 0)
		var swell := Curve.new()
		swell.add_point(Vector2(0, 0.35))
		swell.add_point(Vector2(0.45, 1.0))
		swell.add_point(Vector2(1, 0.0))
		jet.scale_amount_curve = swell
		jet.emitting = false
		_follow("head", Vector3(side * 0.18, 1.55, 0.01)).add_child(jet)
		steam.append(jet)


## A holder that follows one bone. `at` is measured on the figure as sculpted:
## standing upright, with a lifelike head and legs.
func _follow(bone: String, at: Vector3) -> Node3D:
	var holder := BoneAttachment3D.new()
	skeleton.add_child(holder)
	holder.bone_name = bone
	return Mk.pivot(holder, at - Vector3(0, drop, 0) - skeleton.get_bone_global_rest(skeleton.find_bone(bone)).origin)


func _build_worn() -> void:
	# A crab, attached where it hurts
	var crab := _follow("hips", Vector3(0.0, 0.86, -0.27))
	var shell := Mk.shiny(Color("d9482f"))
	var back := Mk.ball(crab, 0.1, Vector3.ZERO, Color.WHITE)
	back.scale = Vector3(1.15, 0.8, 0.6)
	back.material_override = shell
	for side: float in [-1.0, 1.0]:
		Mk.ball(crab, 0.022, Vector3(side * 0.035, 0.1, -0.03), Color("f6efe0"))
		Mk.ball(crab, 0.012, Vector3(side * 0.035, 0.103, -0.05), Color("1b1512"))
		var claw := Mk.ball(crab, 0.05, Vector3(side * 0.12, 0.08, 0.06), Color.WHITE)
		claw.scale = Vector3(0.8, 1.2, 0.8)
		claw.material_override = shell
		for i in 3:
			var leg := Mk.pill(crab, 0.011, 0.12, Vector3(side * 0.13, -0.03 - i * 0.035, -0.01), Color("c23a26"))
			leg.rotation.z = side * (1.1 + i * 0.3)
	# Kelp over the head and shoulders
	var weed := _follow("head", Vector3(0, 1.72, 0.0))
	var drape := _follow("chest", Vector3(0, 1.32, 0.0))
	for i in 9:
		var a := i * TAU / 9.0 + 0.3
		var ribbon := Mk.shiny(Color("4f7a33") if i % 2 else Color("6d8f3a"))
		for j in 5:
			var out := 0.2 + 0.03 * sin(j * 2.0 + i)
			var bit := Mk.ball(weed if i % 3 else drape, 0.05, Vector3(cos(a + j * 0.09) * out, 0.05 - j * 0.075, sin(a + j * 0.09) * out), Color.WHITE)
			bit.scale = Vector3(0.75, 1.1, 0.35)
			bit.rotation.y = -a + PI / 2
			bit.material_override = ribbon
	# Feathers, everywhere
	var plumes: Array[Node3D] = [_follow("chest", Vector3(0, 1.1, 0.02)), _follow("head", Vector3(0, 1.6, 0.0)), _follow("fore.L", Vector3(0.3, 0.85, 0)), _follow("fore.R", Vector3(-0.3, 0.85, 0)), _follow("hips", Vector3(0, 0.85, 0.02))]
	var spread := [Vector3(0.27, 0.2, 0.22), Vector3(0.17, 0.15, 0.17), Vector3(0.09, 0.14, 0.09), Vector3(0.09, 0.14, 0.09), Vector3(0.27, 0.13, 0.25)]
	for i in plumes.size():
		for j in [26, 12, 11, 11, 18][i]:
			var a: float = j * 2.4
			var h: float = 1.0 - 2.0 * (j + 0.5) / [26, 12, 11, 11, 18][i]
			var ring := sqrt(1.0 - h * h * 0.5)
			var plume := Mk.ball(plumes[i], 0.06, Vector3(cos(a) * ring, h, sin(a) * ring) * spread[i], Color("fbf6e8") if j % 3 else Color("e2d8c0"))
			plume.scale = Vector3(0.45, 1.15, 0.16)
			plume.rotation = Vector3(0.5 + 0.3 * sin(j), -a + PI / 2, 0.5 * sin(j * 1.7))
	# Icicles from the hat, moustache and elbows
	var frost := _follow("head", Vector3(0, 1.6, 0.0))
	var icy := Mk.shiny(Color("cdeef7"))
	for i in 11:
		var a := i * TAU / 11.0
		var length := 0.09 + 0.05 * absf(sin(i * 2.3))
		var spike := Mk.tube(frost, 0.02, 0.002, length, Vector3(cos(a) * 0.26, 0.09 - length / 2, sin(a) * 0.26), Color.WHITE)
		spike.material_override = icy
	for x: float in [-0.09, -0.045, 0.05, 0.095]:
		Mk.tube(frost, 0.011, 0.001, 0.07, Vector3(x, -0.21, 0.19), Color.WHITE).material_override = icy
	for i in 5:
		var cube := Mk.box(frost, Vector3.ONE * 0.075, Vector3(cos(i * 1.3) * 0.12, 0.33 + 0.03 * (i % 2), sin(i * 1.3) * 0.12), Color.WHITE)
		cube.rotation = Vector3(i, i * 2.0, i * 0.7)
		cube.material_override = icy
	# A sooty ring round one eye
	var ring := _follow("head", Vector3(-0.046, 1.582, 0.165))
	var torus := TorusMesh.new()
	torus.inner_radius = 0.034
	torus.outer_radius = 0.062
	torus.rings = 24
	torus.ring_segments = 8
	var smudge := Mk.add(ring, torus, Vector3.ZERO, Mk.mat(Color("17161a")))
	smudge.rotation = Vector3(PI / 2 + 0.05, 0, 0.25)
	smudge.scale = Vector3(1, 0.7, 1)
	# The net, hanging from the hat down to the knees
	var catch := _follow("chest", Vector3(0, 1.05, 0.02))
	var bell := CylinderMesh.new()
	bell.top_radius = 0.24
	bell.bottom_radius = 0.58
	bell.height = 1.45
	bell.cap_bottom = false
	Mk.add(catch, bell, Vector3(0, 0.05, 0), Props.net_material(Vector3(14, 9, 1)))
	for i in 9:
		var a := i * TAU / 9.0
		Mk.ball(catch, 0.045, Vector3(cos(a) * 0.58, -0.68, sin(a) * 0.58), Color("d9842f"))
	for entry: Array in [["nip", [crab]], ["kelp", [weed, drape]], ["feathers", plumes], ["freeze", [frost]], ["soot", [ring]], ["net", [catch]]]:
		worn[entry[0]] = {"parts": entry[1], "left": 0.0}
	take_off()


## Leaves something on him for a while, if that prank leaves anything.
func wear(what: String, seconds: float) -> void:
	if worn.has(what):
		worn[what].left = seconds
		for part: Node3D in worn[what].parts:
			part.visible = true


func take_off() -> void:
	for what: String in worn:
		worn[what].left = 0.0
		for part: Node3D in worn[what].parts:
			part.visible = false


func _build_pizza() -> void:
	var front := BoneAttachment3D.new()
	skeleton.add_child(front)
	front.bone_name = "chest"
	pizza = Mk.pivot(front, Vector3(0, 0.06, 0.42 if is_baz else 0.33))
	Mk.box(pizza, Vector3(0.44, 0.055, 0.44), Vector3.ZERO, Color("cfa873"))
	Mk.box(pizza, Vector3(0.445, 0.006, 0.445), Vector3(0, 0.012, 0), Color("a5824f"))
	Mk.tube(pizza, 0.14, 0.14, 0.004, Vector3(0, 0.029, 0), Color("b23a26"))
	Mk.tube(pizza, 0.07, 0.07, 0.004, Vector3(0.02, 0.032, 0), Color("ecdcb8"))
	pizza.visible = false


## Tints the skin, or everything when `all` is set, for a while.
func stain(color: Color, seconds: float, all := false) -> void:
	tint = color
	tint_left = seconds
	tint_all = all


func _show_tint(delta: float) -> void:
	tint_left = maxf(0.0, tint_left - delta)
	var k := minf(1.0, delta * 8.0)
	var on := tint_left > 0.0
	var mix := tint.lerp(Color.WHITE, 0.25)
	var plain := Color.WHITE.lerp(Color(1.0, 0.62, 0.54), temper)
	skin_tint = skin_tint.lerp(mix if on else plain, k)
	skin_glow = skin_glow.lerp(tint * (0.22 if tint_all else 0.3) if on else Color.BLACK, k)
	outfit_glow = outfit_glow.lerp(tint * 0.3 if on and tint_all else Color.BLACK, k)
	skin.set_shader_parameter("tint", skin_tint)
	skin.set_shader_parameter("glow", skin_glow)
	outfit.set_shader_parameter("glow", outfit_glow)
	hair.set_shader_parameter("glow", outfit_glow)


func show_pose(new_pose: String, facing: int, delta: float) -> void:
	clock += delta
	pose_time += delta
	talking = maxf(0.0, talking - delta)
	if new_pose != pose:
		pose = new_pose
		pose_time = 0.0
		for key: String in held:
			held[key].visible = false
		if held.has(pose):
			held[pose].visible = true
	_show_tint(delta)
	for what: String in worn:
		if worn[what].left > 0.0:
			worn[what].left -= delta
			if worn[what].left <= 0.0:
				for part: Node3D in worn[what].parts:
					part.visible = false

	# Arms: (swing, spread); a negative swing or leg angle goes forwards.
	# Elbows and knees: how far they bend, 0 is straight.
	var al := Vector2(-0.05, 0.06)
	var ar := Vector2(-0.05, 0.06)
	var el := 0.25
	var er := 0.25
	var ll := 0.0
	var lr := 0.0
	var kl := 0.04
	var kr := 0.04
	var inward := 0.0 # right forearm, across the body
	var lean := 0.0 # whole body
	var bend := 0.08 + sin(clock * 2.0) * 0.012 # at the waist
	var roll := 0.0
	var sway := 0.0 # chest, sideways
	var nod := 0.0
	var tilt := 0.0
	var look := sin(clock * 0.7) * 0.12
	var lift := 0.0
	var shift := 0.0
	var turn := 0.72 # the face has to show, whichever way he walks
	var squash := Vector3.ONE
	var snap := 14.0
	var grounded := true
	var face := "calm"
	var brow := 0.0
	var aim := Vector2.INF # where the eyes go; left alone, they wander
	var stride := sin(clock * 9.0)
	var shake := sin(clock * 38.0)
	match pose:
		"idle":
			var beat := fmod(clock, 9.0)
			if is_baz:
				# Belly out, weight on one leg; now and then a thorough scratch
				bend = -0.1 + sin(clock * 1.8) * 0.02
				roll = sin(clock * 0.9) * 0.02
				al = Vector2(0.1, 0.42)
				ar = Vector2(-0.45, 0.25)
				er = 1.25
				inward = 0.75
				if beat < 2.0:
					al = Vector2(0.75, 0.2)
					el = 0.35 + sin(clock * 15.0) * 0.18
					roll = 0.05
					aim = Vector2(0.0, 0.3)
				elif beat > 7.2:
					# A yawn with everything in it
					al = Vector2(-2.5, 0.5)
					el = 1.2
					bend = -0.25
					nod = -0.25
					face = "yawn"
			else:
				kl = 0.22
				ll = -0.12
				roll = sin(clock * 1.1) * 0.015
				sway = sin(clock * 1.1) * 0.04
				al = Vector2(0.1, 0.16)
				ar = Vector2(-0.12, 0.16)
				el = 0.45
				er = 0.5
				look = 0.5 * signf(sin(clock * 0.8)) * smoothstep(0.3, 0.6, absf(sin(clock * 0.8)))
		"walk":
			ll = -stride * 0.5
			lr = stride * 0.5
			kl = 0.12 + 0.75 * maxf(0.0, cos(clock * 9.0))
			kr = 0.12 + 0.75 * maxf(0.0, -cos(clock * 9.0))
			al.x = stride * 0.45
			ar.x = -stride * 0.45
			el = 0.35
			er = 0.35
			bend = 0.1
			if is_baz and temper > 0.35:
				# Stamping off, fists down, chin out
				ll *= 1.25
				lr *= 1.25
				kl *= 1.5
				kr *= 1.5
				bend = 0.3
				nod = -0.2
				roll = stride * 0.06
				al = Vector2(0.15 + stride * 0.35, 0.42)
				ar = Vector2(0.15 - stride * 0.35, 0.42)
				el = 0.5
				er = 0.5
				look = 0.0
				face = "cross"
				snap = 24.0
			elif is_baz:
				# A proud waddle, belly first, hands along for the ride
				bend = -0.16
				nod = -0.05
				roll = stride * 0.1
				sway = -stride * 0.12
				lift = absf(cos(clock * 9.0)) * 0.025
				al = Vector2(0.1 + stride * 0.3, 0.5)
				ar = Vector2(0.1 - stride * 0.3, 0.5)
				el = 0.55
				er = 0.55
			else:
				roll = stride * 0.03
				lift = absf(cos(clock * 9.0)) * 0.03
		"run":
			var w := clock * 15.0
			ll = -sin(w) * 0.85
			lr = sin(w) * 0.85
			kl = 0.2 + 1.3 * maxf(0.0, cos(w))
			kr = 0.2 + 1.3 * maxf(0.0, -cos(w))
			bend = 0.3
			lift = absf(cos(w)) * 0.07
			al = Vector2(-2.1 + sin(w) * 0.35, 0.35)
			ar = Vector2(-2.1 - sin(w) * 0.35, 0.35)
			el = 0.7
			er = 0.7
			snap = 25.0
			face = "shout"
			brow = -1.0
		"sneak":
			# Enormous tiptoe steps, paws up, forever checking behind
			var w := clock * 6.5
			ll = -0.55 - sin(w) * 0.6 - 0.35 * maxf(0.0, cos(w))
			lr = -0.55 + sin(w) * 0.6 - 0.35 * maxf(0.0, -cos(w))
			kl = 0.75 + 1.0 * maxf(0.0, cos(w))
			kr = 0.75 + 1.0 * maxf(0.0, -cos(w))
			lift = absf(sin(w)) * 0.05
			bend = 0.45 + sin(w * 2.0) * 0.06
			nod = -0.3
			al = Vector2(-1.0 + sin(w) * 0.25, 0.3)
			ar = Vector2(-1.0 - sin(w) * 0.25, 0.3)
			el = 1.9
			er = 1.9
			face = "wide" if fmod(clock, 2.6) < 0.7 else "calm"
			aim = Vector2(-0.5, 0.0) if fmod(clock, 2.6) < 0.7 else Vector2(0.35, 0.0)
			look = -0.7 if fmod(clock, 2.6) < 0.7 else 0.1
		"crouch":
			ll = -0.85
			lr = -0.65
			kl = 1.35
			kr = 1.25
			bend = 0.5
			nod = -0.4
			al = Vector2(-0.7, 0.2)
			ar = Vector2(-0.7, 0.2)
			el = 1.6
			er = 1.6
			look = sin(clock * 1.7) * 0.5
		"climb":
			al = Vector2(-2.5 + stride * 0.35, 0.05)
			ar = Vector2(-2.5 - stride * 0.35, 0.05)
			el = 0.6 + stride * 0.4
			er = 0.6 - stride * 0.4
			ll = -0.75 + stride * 0.45
			lr = -0.75 - stride * 0.45
			kl = 1.1 - stride * 0.5
			kr = 1.1 + stride * 0.5
			grounded = false
		"work":
			al = Vector2(-1.0 + sin(clock * 16.0) * 0.15, 0.1)
			ar = Vector2(-1.0 - sin(clock * 16.0) * 0.15, 0.1)
			el = 0.9
			er = 0.9
			bend = 0.3
			kl = 0.3
			kr = 0.3
			ll = -0.2
			lr = -0.2
			turn = 2.5
		"sit":
			grounded = false
			lift = -0.13 + drop
			lean = -0.12
			bend = -0.05
			ll = -1.3
			lr = -1.38
			kl = 1.05
			kr = 1.2
			al = Vector2(-0.35, 0.5)
			el = 0.7
			ar = Vector2(-0.55, 0.12)
			er = 1.1
			if fmod(clock, 5.0) < 2.2:
				# A satisfied belly scratch.
				er = 1.25 + sin(clock * 11.0) * 0.12
				inward = 0.7
			nod = 0.12
			turn = 0.45
		"fish":
			# On the stool, holding on to the rod, nodding off
			grounded = false
			lift = -0.1 + drop
			ll = -1.3
			lr = -1.38
			kl = 1.15
			kr = 1.25
			var tug := maxf(0.0, sin(clock * 2.6) - 0.8) * 0.8
			al = Vector2(-0.75 - tug, 0.05)
			ar = Vector2(-0.85 - tug, 0.05)
			el = 0.75
			er = 0.6
			inward = 0.35
			lean = -0.04 - tug * 0.3
			nod = 0.1 + 0.16 * absf(sin(clock * 0.45))
			turn = 1.15
			face = "shut" if fmod(clock, 7.0) < 2.5 else "calm"
		"soak":
			# Elbows on the rim, not a care in the world
			grounded = false
			lift = -0.1 + drop + sin(clock * 1.4) * 0.012
			lean = -0.2
			ll = -1.3
			lr = -1.38
			kl = 1.05
			kr = 1.2
			al = Vector2(-0.35, 1.25)
			ar = Vector2(-0.35, 1.25)
			el = 0.75
			er = 0.75
			nod = -0.12 + sin(clock * 1.4) * 0.04
			turn = 0.3
			face = "shut" if fmod(clock, 6.0) < 3.0 else "calm"
		"rub":
			# Cream on the belly, cream on the cheeks
			var s := sin(clock * 8.0)
			var high := fmod(clock, 4.0) < 1.8
			ar = Vector2(-0.95, 0.15) if high else Vector2(-0.5 + s * 0.12, 0.2)
			er = 2.2 + s * 0.12 if high else 1.35
			al = Vector2(-0.5 - s * 0.12, 0.2)
			el = 1.35
			inward = 0.75
			bend = -0.04
			nod = 0.1
			turn = 0.5
		"peer":
			bend = 0.34
			nod = 0.12
			ar = Vector2(-1.35, 0.1)
			al = Vector2(-1.5, 0.1)
			er = 0.75
			el = 0.6
			ll = 0.2
			lr = -0.25
			kr = 0.35
			look = sin(clock * 0.9) * 0.08
			turn = 1.35
		"eat":
			ar = Vector2(-0.85, 0.1)
			inward = 0.75
			er = 1.7 + sin(clock * 7.0) * 0.22
			al = Vector2(-0.6, 0.15)
			el = 1.5
			nod = 0.1 + sin(clock * 7.0) * 0.08
			turn = 0.6
			face = "shout" if sin(clock * 7.0) > 0.0 else "calm"
		"phone":
			ar = Vector2(-0.75, 0.6)
			er = 2.45
			al = Vector2(-0.4 + sin(clock * 4.0) * 0.25, 0.25)
			el = 1.2 + sin(clock * 5.0) * 0.35
			tilt = -0.15
			nod = sin(clock * 3.0) * 0.07
			turn = 0.55
			talking = 0.1
		"brush":
			ar = Vector2(-0.95, 0.3)
			inward = 0.85
			er = 1.7 + sin(clock * 20.0) * 0.1
			al = Vector2(-0.3, 0.3)
			el = 1.3
			nod = 0.05
			tilt = sin(clock * 20.0) * 0.03
			turn = 0.65
		"shower":
			grounded = false
			lift = 0.14
			al = Vector2(-2.1 + sin(clock * 9.0) * 0.2, 0.55)
			ar = Vector2(-2.1 - sin(clock * 9.0) * 0.2, 0.55)
			el = 1.7
			er = 1.7
			sway = sin(clock * 4.0) * 0.1
			nod = -0.15
			turn = 0.4
			face = "shut"
		"sleep":
			grounded = false
			lean = -PI / 2
			lift = 0.84 + sin(clock * 1.8) * 0.012
			shift = 0.88
			turn = PI / 2
			bend = 0.0
			al = Vector2(-0.35, 0.15)
			ar = Vector2(-0.35, 0.15)
			el = 1.35
			er = 1.35
			look = 0.35
			face = "shut"
		"look":
			look = sin(clock * 3.0) * 0.8
			aim = Vector2(sin(clock * 3.0) * 0.5, 0.0)
			bend = 0.18
			brow = -0.5
			face = "suspicious"
			ar = Vector2(-0.7, 0.3)
			er = 2.2
		"notice":
			# "YOU!" One finger out, the other fist ready
			ar = Vector2(-1.5, 0.05)
			er = 0.1 + shake * 0.04
			al = Vector2(0.75, 0.8)
			el = 1.7
			# Lunging from the back foot
			bend = 0.3
			nod = -0.2
			ll = 0.45
			lr = -0.5
			kr = 0.6
			lift = maxf(0.0, sin(pose_time * 12.0)) * 0.2 * maxf(0.0, 1.0 - pose_time * 2.0)
			snap = 25.0
			look = 0.0
			face = "wide"
			brow = 1.0
		"check":
			bend = 0.75
			nod = -0.25
			ll = -0.3
			lr = -0.3
			kl = 0.5
			kr = 0.5
			ar = Vector2(-1.3, 0.1)
			er = 0.5
			al = Vector2(0.3, 0.3)
			el = 1.4
			look = sin(clock * 5.0) * 0.3
			aim = Vector2(0.0, -0.4)
			brow = -0.4
			face = "suspicious"
		"gloat":
			al = Vector2(0.35, 0.75)
			ar = Vector2(0.35, 0.75)
			el = 1.75
			er = 1.75
			bend = -0.38
			roll = sin(clock * 4.5) * 0.06
			lift = absf(sin(clock * 9.0)) * 0.05
			nod = -0.12 + sin(clock * 9.0) * 0.06
			turn = 0.35
			talking = 0.1
			face = "smug"
		"cheer":
			al = Vector2(-2.7, 0.35)
			ar = Vector2(-2.7, 0.35)
			lift = absf(sin(clock * 8.0)) * 0.22
			kl = 0.5 * absf(cos(clock * 8.0))
			kr = kl
			turn = 0.2
			face = "joy"
			brow = 1.0
		"burn":
			# Fanning the fire with both hands
			al = Vector2(-1.15, 0.35 + shake * 0.12)
			ar = Vector2(-1.15, 0.35 - shake * 0.12)
			el = 1.75 + shake * 0.35
			er = 1.75 - shake * 0.35
			ll = sin(clock * 20.0) * 0.6
			lr = -ll
			kl = 0.7
			kr = 0.7
			nod = -0.35
			lift = absf(sin(clock * 11.0)) * 0.22
			turn = 0.75 * signf(sin(clock * 5.0))
			snap = 30.0
			face = "scream"
			brow = 1.0
		"stuck":
			var pull := absf(sin(clock * 3.5))
			bend = 0.2 + pull * 0.4
			al = Vector2(-0.9 - pull * 0.6, 0.4)
			ar = Vector2(-0.9 - pull * 0.6, 0.4)
			el = 0.8
			er = 0.8
			turn = 0.4
			squash = Vector3(1.0 - pull * 0.08, 1.0 + pull * 0.13, 1.0)
			face = "strain" if pull > 0.35 else "wide"
			brow = -1.0
		"stuck_sit":
			var pull := absf(sin(clock * 3.5))
			grounded = false
			lift = -0.13 + drop + pull * 0.07
			ll = -1.3 + pull * 0.25
			lr = -1.3 + pull * 0.25
			kl = 1.15
			kr = 1.15
			lean = pull * 0.2
			bend = 0.1 + pull * 0.45
			al = Vector2(0.15, 0.3)
			ar = Vector2(0.15, 0.3)
			el = 0.35
			er = 0.35
			roll = shake * 0.02
			nod = -0.3 * pull
			turn = 0.4
			look = shake * 0.05 * pull
			squash = Vector3(1.0 - pull * 0.05, 1.0 + pull * 0.09, 1.0)
			face = "strain" if pull > 0.35 else "deadpan"
			brow = -1.0
		"stuck_phone":
			ar = Vector2(-0.75 + shake * 0.06, 0.6)
			er = 2.45
			al = Vector2(-1.3, 0.3)
			el = 2.1 + shake * 0.1
			sway = sin(clock * 9.0) * 0.2
			tilt = sin(clock * 9.0) * 0.3
			turn = 0.35
			face = "scream"
			brow = 1.0
		"splat":
			al = Vector2(-1.5, 1.2)
			ar = Vector2(-1.5, 1.2)
			el = 1.2
			er = 1.2
			squash = Vector3(1.18, 1.03, 0.5)
			roll = sin(clock * 10.0) * 0.06
			look = 0.5
			turn = PI / 2 - 0.35
			snap = 30.0
			face = "wide"
			brow = 1.0
		"nip":
			# Leaping about with both hands on the damage
			var hop := absf(sin(clock * 10.0))
			al = Vector2(0.75 + shake * 0.08, 0.35)
			ar = Vector2(0.75 - shake * 0.08, 0.35)
			el = 0.5
			er = 0.5
			bend = -0.22
			nod = -0.25
			lift = hop * 0.3
			ll = -0.35 * hop
			lr = 0.3 * hop
			kl = 0.9 * hop
			kr = 0.9 * hop
			turn = 2.1 + sin(clock * 5.0) * 0.35
			face = "scream"
			brow = 1.0
			snap = 28.0
		"freeze":
			# Hugging himself, knees knocking
			ar = Vector2(-0.75 + shake * 0.05, 0.1)
			al = Vector2(-0.75 - shake * 0.05, 0.1)
			er = 1.8
			el = 1.8
			inward = 0.9
			bend = 0.22
			roll = shake * 0.025
			sway = sin(clock * 31.0) * 0.03
			ll = -0.12
			lr = -0.12
			kl = 0.3 + shake * 0.1
			kr = 0.3 - shake * 0.1
			turn = 0.3
			face = "scream" if shake > 0.0 else "wide"
			brow = 1.0
			snap = 40.0
		"feathers":
			# If it looks like a chicken...
			var flap := sin(clock * 15.0)
			al = Vector2(0.1, 0.95 + flap * 0.45)
			ar = Vector2(0.1, 0.95 + flap * 0.45)
			el = 1.9
			er = 1.9
			bend = 0.18
			nod = sin(clock * 9.0) * 0.28
			lift = maxf(0.0, flap) * 0.12
			ll = -0.3 * maxf(0.0, sin(clock * 7.0))
			lr = -0.3 * maxf(0.0, -sin(clock * 7.0))
			kl = -ll * 2.5
			kr = -lr * 2.5
			turn = 0.5
			face = "scream"
			brow = 1.0
			snap = 26.0
		"net":
			# Going nowhere, in every direction
			al = Vector2(-1.1 + sin(clock * 11.0) * 0.4, 0.3)
			ar = Vector2(-1.1 - sin(clock * 11.0) * 0.4, 0.3)
			el = 1.5
			er = 1.5
			sway = sin(clock * 6.0) * 0.16
			roll = sin(clock * 5.0) * 0.06
			bend = 0.15
			look = sin(clock * 7.0) * 0.5
			turn = 0.3 + sin(clock * 2.5) * 0.4
			face = "scream"
			brow = -1.0
		"blue", "puff", "kelp", "soot", "glow":
			lift = maxf(0.0, sin(pose_time * 9.0)) * 0.2 * maxf(0.0, 1.0 - pose_time)
			look = 0.0
			turn = 0.12
			if pose_time < 1.5:
				# Nothing. Just a long look at the audience.
				al = Vector2(0.0, 0.3)
				ar = Vector2(0.0, 0.3)
				bend = 0.05
				face = "deadpan"
			elif pose_time < 2.3:
				# So what has happened to these hands?
				al = Vector2(-0.95, 0.2)
				ar = Vector2(-0.95, 0.2)
				el = 1.3
				er = 1.3
				nod = 0.4
				look = 0.35 if pose_time > 1.9 else -0.35
				aim = Vector2(look, -0.45)
				face = "wide"
				brow = 1.0
			else:
				# Ah. THAT has happened.
				# One fist at the heavens, the whole of him thrown off balance,
				# then the same again the other way.
				var stamp := sin(clock * 13.0)
				var flip := 1.0 if fmod(pose_time, 1.7) < 0.95 else -1.0
				var high := Vector2(-2.75 + stamp * 0.3, 0.3)
				var wide := Vector2(-0.5, 1.05 + stamp * 0.1)
				al = high if flip > 0.0 else wide
				ar = wide if flip > 0.0 else high
				el = 0.5 + stamp * 0.35 if flip > 0.0 else 0.9
				er = 0.9 if flip > 0.0 else 0.5 + stamp * 0.35
				ll = -0.95 * maxf(0.0, stamp) if flip < 0.0 else 0.1
				lr = -0.95 * maxf(0.0, stamp) if flip > 0.0 else 0.1
				kl = maxf(0.0, -ll) * 1.7
				kr = maxf(0.0, -lr) * 1.7
				roll = flip * 0.2
				sway = flip * 0.16
				tilt = -flip * 0.12
				nod = -0.25
				turn = flip * 0.3
				snap = 26.0
				face = "shout"
				brow = -1.0
		"smoothie":
			# Dripping, from the eyebrows down
			var wipe := sin(clock * 7.0)
			al = Vector2(-1.15 + wipe * 0.3, 0.2)
			ar = Vector2(-1.15 - wipe * 0.3, 0.2)
			el = 1.9
			er = 1.9
			inward = 0.4
			nod = 0.12
			look = wipe * 0.25
			lift = maxf(0.0, sin(pose_time * 9.0)) * 0.2 * maxf(0.0, 1.0 - pose_time)
			turn = 0.2
			face = "scream" if fmod(clock, 1.4) < 0.9 else "shut"
			brow = 1.0
		"wobble":
			# Everything he has, in every direction at once
			al = Vector2(-0.8 + shake * 0.3, 0.7 + sin(clock * 31.0) * 0.25)
			ar = Vector2(-0.8 - shake * 0.3, 0.7 - sin(clock * 29.0) * 0.25)
			el = 0.9
			er = 0.9
			sway = shake * 0.12
			roll = sin(clock * 33.0) * 0.06
			nod = sin(clock * 41.0) * 0.12
			tilt = sin(clock * 27.0) * 0.16
			lift = 0.06 + absf(shake) * 0.03
			kl = 0.25 + shake * 0.15
			kr = 0.25 - shake * 0.15
			ll = -0.12
			lr = -0.12
			squash = Vector3(1.0 + sin(clock * 24.0) * 0.1, 1.0 - sin(clock * 24.0) * 0.05, 1.0 - sin(clock * 24.0) * 0.08)
			turn = 0.35
			snap = 45.0
			face = "scream"
			brow = 1.0
		"float":
			# Up, round, and down again with a bump
			var up := smoothstep(0.0, 1.4, pose_time) * (1.0 - smoothstep(4.3, 4.75, pose_time))
			grounded = false
			lift = up * (0.62 + sin(clock * 2.2) * 0.12)
			squash = Vector3(1.0 + up * 0.4, 1.0 + up * 0.04, 1.0 + up * 0.4)
			roll = sin(clock * 1.7) * 0.3 * up
			al = Vector2(-0.3 + sin(clock * 9.0) * 0.4, 1.35)
			ar = Vector2(-0.3 - sin(clock * 9.0) * 0.4, 1.35)
			el = 0.3
			er = 0.3
			ll = -0.2 + sin(clock * 8.0) * 0.45
			lr = -0.2 - sin(clock * 8.0) * 0.45
			kl = 0.5
			kr = 0.5
			turn = 0.25 + sin(clock * 1.1) * 0.8 * up
			nod = 0.25
			face = "scream" if up > 0.3 else "wide"
			brow = 1.0
		"stuck_curl":
			var pull := absf(sin(clock * 3.5))
			ar = Vector2(-0.9 - pull * 0.5, 0.15)
			er = 0.9 - pull * 0.5
			al = Vector2(-1.0 - pull * 0.4, 0.1)
			el = 1.2 - pull * 0.5
			inward = 0.35
			bend = 0.1 - pull * 0.35
			roll = shake * 0.02
			look = sin(clock * 5.0) * 0.3
			turn = 0.5
			face = "scream"
			brow = -1.0
		"jog":
			# As slow as the belt will go
			var w := clock * 5.0
			ll = -sin(w) * 0.4
			lr = sin(w) * 0.4
			kl = 0.12 + 0.6 * maxf(0.0, cos(w))
			kr = 0.12 + 0.6 * maxf(0.0, -cos(w))
			al = Vector2(-0.4 + sin(w) * 0.35, 0.2)
			ar = Vector2(-0.4 - sin(w) * 0.35, 0.2)
			el = 1.4
			er = 1.4
			bend = -0.03
			roll = sin(w) * 0.035
			turn = 1.2
			nod = -0.08
		"curl":
			# One. Tiny. Dumb-bell.
			var up := 0.5 - 0.5 * cos(clock * 2.6)
			ar = Vector2(-0.35, 0.15)
			er = 0.5 + 1.75 * up
			al = Vector2(0.3, 0.7)
			el = 1.7
			bend = -0.1 - up * 0.08
			nod = 0.18 * up
			look = -0.35 * up
			turn = 0.4
			face = "shout" if up > 0.75 else "calm"
			brow = -0.8 * up
		"steam":
			# Slumped on the bench, slowly cooking
			grounded = false
			lift = -0.24
			lean = -0.16
			ll = -1.35
			lr = -1.42
			kl = 1.2
			kr = 1.3
			al = Vector2(-0.45, 0.4)
			ar = Vector2(-0.45, 0.4)
			el = 0.8
			er = 0.8
			nod = 0.16 + 0.2 * absf(sin(clock * 0.6))
			tilt = sin(clock * 0.6) * 0.12
			turn = 0.25
			face = "shut"
		"belt":
			# The belt does the work
			var wob := sin(clock * 26.0)
			sway = wob * 0.045
			roll = -wob * 0.02
			al = Vector2(-0.75, 0.35)
			ar = Vector2(-0.75, 0.35)
			el = 1.5 + wob * 0.06
			er = 1.5 - wob * 0.06
			inward = 0.3
			squash = Vector3(1.0 + wob * 0.03, 1.0, 1.0 - wob * 0.03)
			tilt = wob * 0.03
			nod = -0.08
			turn = 0.45
			snap = 40.0
		"bounce":
			var hop := absf(sin(clock * 4.2))
			grounded = false
			lift = -0.06 + hop * 0.16
			ll = -1.15 + hop * 0.2
			lr = -1.22 + hop * 0.2
			kl = 1.0 - hop * 0.2
			kr = 1.08 - hop * 0.2
			al = Vector2(-0.5 - hop * 0.3, 0.75)
			ar = Vector2(-0.5 - hop * 0.3, 0.75)
			el = 0.8
			er = 0.8
			bend = 0.05 - hop * 0.08
			nod = -0.1 + hop * 0.1
			turn = 0.45
		"drink":
			var sip := fmod(clock, 3.0) < 2.0
			ar = Vector2(-0.95, 0.2) if sip else Vector2(-0.5, 0.2)
			inward = 0.7
			er = 2.0 if sip else 1.4
			al = Vector2(0.25, 0.65)
			el = 1.7
			bend = -0.14 if sip else 0.0
			nod = -0.22 if sip else 0.05
			turn = 0.6
			face = "shut" if sip else "calm"
		"press":
			# Up it goes. Slowly.
			var up := smoothstep(0.25, 0.75, 0.5 - 0.5 * cos(clock * 1.5))
			al = Vector2(-0.9 - up * 1.75, 0.55 - up * 0.2)
			ar = al
			el = 1.95 - up * 1.65
			er = el
			bend = -0.06
			ll = -0.16
			lr = 0.12
			kl = 0.3 * (1.0 - up)
			kr = 0.3 * (1.0 - up)
			look = 0.0
			nod = -0.1
			turn = 0.3
			roll = shake * 0.006 * up
			face = "shout" if up > 0.1 and up < 0.9 else "calm"
			brow = -1.0
		"aerobics":
			# And stretch, and side, and knees up
			var beat := clock * 4.4
			var move := int(clock / 3.2) % 3
			if move == 0:
				al = Vector2(-2.6, 0.5 + sin(beat) * 0.35)
				ar = Vector2(-2.6, 0.5 - sin(beat) * 0.35)
				sway = sin(beat) * 0.3
				el = 0.2
				er = 0.2
			elif move == 1:
				var knee := sin(beat)
				ll = -1.25 * maxf(0.0, knee)
				lr = -1.25 * maxf(0.0, -knee)
				kl = 1.4 * maxf(0.0, knee)
				kr = 1.4 * maxf(0.0, -knee)
				al = Vector2(-0.8 + knee * 0.6, 0.2)
				ar = Vector2(-0.8 - knee * 0.6, 0.2)
				el = 1.5
				er = 1.5
			else:
				var reach := sin(beat)
				al = Vector2(-0.2, 1.5)
				ar = Vector2(-0.2, 1.5)
				el = 0.3 + 1.5 * maxf(0.0, reach)
				er = 0.3 + 1.5 * maxf(0.0, -reach)
				kl = 0.35 * absf(reach)
				kr = kl
				ll = -kl * 0.5
				lr = ll
			look = 0.1
			turn = 0.35
			brow = 0.6
			talking = 0.1 if fmod(clock, 3.2) > 2.4 else 0.0
		"slip":
			var fall := minf(1.0, pose_time * 3.0)
			grounded = false
			lean = -PI / 2 * fall
			lift = 0.24 * fall + sin(fall * PI) * 0.6
			shift = 0.5 * fall
			ll = -0.9 + sin(clock * 12.0) * 0.3
			lr = -0.9 - sin(clock * 12.0) * 0.3
			kl = 0.6
			kr = 0.6
			al = Vector2(-0.7, 1.2)
			ar = Vector2(-0.7, 1.2)
			nod = 0.4
			snap = 40.0
			face = "scream"
			brow = 1.0
		"itch":
			# Hopping about, scratching everywhere at once
			var s := sin(clock * 22.0) * 0.25
			var swap := sin(clock * 3.0) > 0.0
			ar = Vector2(-0.5 + s, 0.25) if swap else Vector2(-1.5, 0.7)
			er = 1.7 - s if swap else 2.2 + s
			al = Vector2(-1.5, 0.7) if swap else Vector2(-0.5 - s, 0.25)
			el = 2.2 + s if swap else 1.7 + s
			inward = 0.7
			sway = sin(clock * 9.0) * 0.14
			bend = 0.12 + sin(clock * 6.0) * 0.12
			lift = absf(sin(clock * 9.0)) * 0.09
			turn = 0.35 + sin(clock * 3.0) * 0.4
			look = s
			face = "scream"
			brow = 1.0
			snap = 25.0
		"shove":
			var heave := maxf(0.0, sin(clock * 9.0))
			bend = 0.3 + heave * 0.12
			ar = Vector2(0.1, 0.2)
			al = Vector2(0.1, 0.2)
			er = 2.0 - heave * 0.25
			el = 2.0 - heave * 0.25
			ll = 0.45
			lr = -0.35
			kr = 0.5
			look = 0.0
			brow = -1.0
			face = "shout"
		"inspect":
			bend = 0.32
			look = sin(clock * 1.3) * 0.55
			nod = sin(clock * 2.1) * 0.1
			ar = Vector2(-1.0, 0.1)
			er = 1.0 + sin(clock * 5.0) * 0.12
			al = Vector2(-0.25, 0.12)
			el = 1.3
			turn = 1.1 + sin(clock * 0.8) * 0.5
			brow = -0.8
			face = "suspicious"
		"scold":
			bend = 0.16
			ar = Vector2(-1.15, 0.15)
			er = 1.35 + sin(clock * 12.0) * 0.3
			al = Vector2(-0.25, 0.12)
			el = 1.3
			nod = sin(clock * 6.0) * 0.08
			look = 0.0
			brow = -1.0
			face = "cross"
			talking = 0.1
		"sheepish":
			# Hands clasped, best behaviour.
			ar = Vector2(-0.55, 0.05)
			al = Vector2(-0.55, 0.05)
			er = 1.15
			el = 1.15
			inward = 0.6
			bend = 0.12
			nod = 0.12 + sin(clock * 5.0) * 0.08
			sway = sin(clock * 2.5) * 0.05
			look = 0.0
			brow = 1.0
			face = "wide"
		"gasp":
			ar = Vector2(-0.8, 0.25)
			al = Vector2(-0.8, 0.25)
			er = 2.1
			el = 2.1
			bend = -0.12
			look = 0.0
			face = "scream"
			brow = 1.0
			snap = 25.0
		"tumble":
			grounded = false
			al = Vector2(-1.6, 0.8)
			ar = Vector2(-1.6, 0.8)
			ll = -1.6
			lr = -1.0
			kl = 1.6
			kr = 1.2
			bend = 0.6
			turn = PI / 2
			snap = 40.0
			face = "scream"
			brow = 1.0
	if pose in TAKES and pose_time < TAKE_TIME:
		# Shrink down with eyes like saucers, then shoot up.
		var up := pose_time > TAKE_TIME * 0.45
		squash = Vector3(0.88, 1.16, 0.88) if up else Vector3(1.14, 0.8, 1.14)
		look = 0.0
		face = "scream" if up else "deadpan"
		brow = 1.0
		aim = Vector2.ZERO
		snap = 30.0
	if pizza and pizza.visible:
		ar = Vector2(-0.45, 0.12)
		al = Vector2(-0.45, 0.12)
		er = 1.15
		el = 1.15
	if grounded:
		# Lower the hips just enough for the straighter leg to reach the floor.
		var reach := maxf(thigh * cos(ll) + shin * cos(ll + kl), thigh * cos(lr) + shin * cos(lr + kr))
		lift += reach - thigh - shin

	var k := minf(1.0, delta * snap)
	_swing("arm.L", Vector3(al.x, 0, al.y), snap, delta)
	_swing("arm.R", Vector3(ar.x, 0, -ar.y), snap, delta)
	_swing("fore.L", Vector3(-el, 0, 0), snap, delta)
	_swing("fore.R", Vector3(-er, 0, inward), snap, delta)
	_ease("leg.L", Vector3(ll, 0, 0.03), k)
	_ease("leg.R", Vector3(lr, 0, -0.03), k)
	_ease("shin.L", Vector3(kl, 0, 0), k)
	_ease("shin.R", Vector3(kr, 0, 0), k)
	# Soles stay level while they carry weight.
	var level := 0.85 if grounded and pose != "run" else 0.3
	_ease("foot.L", Vector3(-(ll + kl) * level, 0, 0), k)
	_ease("foot.R", Vector3(-(lr + kr) * level, 0, 0), k)
	_swing("chest", Vector3(bend, 0, sway), snap, delta)
	_swing("head", Vector3(nod - bend * 0.5, look, tilt), snap, delta)
	_curl(face, k)
	if pose == "press":
		_hold_barbell()
	if face == "calm" and temper > 0.35 and pose != "sleep":
		face = "cross"
	if aim == Vector2.INF:
		# At rest the eyes flick about by themselves.
		glance_left -= delta
		if glance_left < 0.0:
			glance_left = randf_range(0.6, 2.2)
			glance = Vector2(randf_range(-0.45, 0.45), randf_range(-0.15, 0.15)) if randf() < 0.65 else Vector2.ZERO
		aim = glance if face in ["calm", "smug", "cross"] else Vector2.ZERO
	if face == "deadpan":
		# Straight at the audience, whichever way he stands
		aim = Vector2(clampf(-rotation.y - look, -0.5, 0.5), 0.0)
	_show_face(face, brow, aim, delta)
	for jet in steam:
		jet.emitting = temper > 0.35 and not (pose in TAKES and pose_time < TAKE_TIME)
	rotation.y = lerp_angle(rotation.y, turn * facing if pose != "climb" else PI, minf(1.0, delta * 12.0))
	body.scale = body.scale.lerp(squash, k)
	blob.visible = pose not in ["climb", "tumble", "sleep", "sit", "fish", "stuck_sit", "shower", "steam"]
	blob.scale = Vector3.ONE * clampf(1.0 - body.position.y, 0.6, 1.1)
	if pose == "tumble":
		body.rotation.x = -pose_time * 16.0
		var up := Vector3(0, cos(body.rotation.x), sin(body.rotation.x))
		body.position = Vector3(0, 0.75, 0) - up * 0.75
		_jiggle(delta)
		return
	body.rotation.x = lerp_angle(body.rotation.x, lean, k)
	body.rotation.z = lerpf(body.rotation.z, roll, k)
	body.position = body.position.lerp(Vector3(0, lift, shift), k)
	_jiggle(delta)


## The bar rests in both fists, wherever they are.
func _hold_barbell() -> void:
	var fists := Vector3.ZERO
	for side: String in ["fore.L", "fore.R"]:
		var at := skeleton.get_bone_global_pose(skeleton.find_bone(side)) * Vector3(0, -0.36, 0.04)
		fists += body.to_local(skeleton.to_global(at)) / 2.0
	held.press.position = Vector3(0, fists.y, fists.z)


func _ease(joint: String, goal: Vector3, k: float) -> void:
	angles[joint] = angles[joint].lerp(goal, k)
	skeleton.set_bone_pose_rotation(skeleton.find_bone(joint), Quaternion.from_euler(angles[joint]))


## Like _ease, but with weight behind it: a limb arrives with a swing, goes a
## little too far and settles.
func _swing(joint: String, goal: Vector3, snap: float, delta: float) -> void:
	var pull := snap * 1.3
	var steps := maxi(1, ceili(delta * 120.0))
	var dt := minf(delta, 0.1) / steps
	var speed: Vector3 = speeds.get(joint, Vector3.ZERO)
	var at: Vector3 = angles[joint]
	for i in steps:
		speed += ((goal - at) * pull * pull - speed * 1.2 * pull) * dt
		at += speed * dt
	speeds[joint] = speed
	angles[joint] = at
	skeleton.set_bone_pose_rotation(skeleton.find_bone(joint), Quaternion.from_euler(at))


## Fingers: spread in a fright, clenched in a temper, closed round whatever he
## holds, and otherwise loosely curled.
func _curl(face: String, k: float) -> void:
	for side: float in [1.0, -1.0]:
		var end := ".L" if side > 0.0 else ".R"
		if skeleton.find_bone("grip" + end) < 0:
			return
		var grip := 0.32
		if (side < 0.0 and held.has(pose) and pose != "press") or pose in ["press", "climb"]:
			grip = 1.25
		elif face in ["scream", "wide", "yawn"]:
			grip = -0.12
		elif face in ["cross", "strain", "shout"]:
			grip = 1.15
		elif pose in ["walk", "run", "sneak"]:
			grip = 0.6
		_ease("grip" + end, Vector3(0, 0, -side * grip), k * 0.8)
		_ease("tips" + end, Vector3(0, 0, -side * grip * 1.15), k * 0.8)


## Soft things trail behind the body and swing past it: the bun or the bobble,
## the belly and the hem of the robe.
const SOFT := {
	"bob": {"pull": 17.0, "loss": 0.22, "most": 0.05, "tip": Vector3(0, 0.1, 0)},
	"belly": {"pull": 21.0, "loss": 0.25, "most": 0.022, "tip": Vector3.ZERO},
	"hem": {"pull": 13.0, "loss": 0.3, "most": 0.05, "tip": Vector3(0, -0.3, 0)},
}


func _jiggle(delta: float) -> void:
	if delta <= 0.0 or not is_inside_tree():
		return
	for what: String in SOFT:
		var i := skeleton.find_bone(what)
		if i < 0:
			continue
		var rule: Dictionary = SOFT[what]
		var parent := skeleton.global_transform * skeleton.get_bone_global_pose(skeleton.get_bone_parent(i))
		var goal: Vector3 = parent * (skeleton.get_bone_rest(i).origin + rule.tip)
		if not trail.has(what) or trail[what].at.distance_to(goal) > 0.6:
			trail[what] = {"at": goal, "speed": Vector3.ZERO}
		var t: Dictionary = trail[what]
		var steps := maxi(1, ceili(delta * 120.0))
		var dt := minf(delta, 0.1) / steps
		for n in steps:
			t.speed += ((goal - t.at) * rule.pull * rule.pull - t.speed * 2.0 * rule.loss * rule.pull) * dt
			t.at += t.speed * dt
		var off: Vector3 = parent.basis.inverse() * (t.at - goal)
		off = off.limit_length(rule.most)
		if what == "bob":
			# Tips over from its root, and stretches a little
			skeleton.set_bone_pose_rotation(i, Quaternion.from_euler(Vector3(off.z, 0, -off.x) * 9.0))
			skeleton.set_bone_pose_scale(i, Vector3(1, 1 + off.y * 4.0, 1))
		else:
			skeleton.set_bone_pose_position(i, skeleton.get_bone_rest(i).origin + off)


## Every face: how far the lids hang (added to the usual droop, unless `set`),
## their slant (inner corner down is cross), how far the eyes pop out and how
## wide the mouth is open.
const FACES := {
	"calm": {"lid": 0.0, "slant": 0.0, "bulge": 1.0, "gape": 0.0},
	"smug": {"lid": 0.35, "slant": 0.0, "bulge": 1.0, "gape": 0.0},
	"deadpan": {"lid": -0.1, "set": true, "slant": 0.0, "bulge": 1.12, "gape": 0.0},
	"suspicious": {"lid": 0.3, "set": true, "slant": 0.25, "bulge": 1.0, "gape": 0.0},
	"cross": {"lid": -0.05, "set": true, "slant": 0.45, "bulge": 1.05, "gape": 0.0},
	"wide": {"lid": -1.2, "set": true, "slant": 0.0, "bulge": 1.25, "gape": 0.25},
	"shut": {"lid": 1.35, "set": true, "slant": 0.0, "bulge": 1.0, "gape": 0.0},
	"yawn": {"lid": 1.2, "set": true, "slant": -0.2, "bulge": 1.0, "gape": 1.0},
	"strain": {"lid": 1.0, "set": true, "slant": 0.4, "bulge": 1.1, "gape": 0.45},
	"shout": {"lid": -0.25, "set": true, "slant": 0.45, "bulge": 1.1, "gape": 0.85},
	"joy": {"lid": -0.7, "set": true, "slant": -0.15, "bulge": 1.12, "gape": 0.8},
	"scream": {"lid": -1.3, "set": true, "slant": 0.0, "bulge": 1.4, "gape": 1.15},
}


## brow: 1 is up in surprise, -1 is down in anger.
func _show_face(face: String, brow: float, aim: Vector2, delta: float) -> void:
	blink -= delta
	if blink < -0.12:
		blink = randf_range(1.8, 4.5)
	var speaking := talking > 0.0 and sin(clock * 17.0) + sin(clock * 11.3) > 0.2
	var k := minf(1.0, delta * 18.0)
	_ease_part("head", Vector3.ONE * head_size, k)
	_shift("head", Vector3(0, -neck, 0))
	if skeleton.find_bone("jaw") < 0:
		_show_plain_face(face, brow, speaking, k)
		return
	var f: Dictionary = FACES[face]
	var lid: float = f.lid if f.has("set") else lid_rest + f.lid
	if blink < 0.0 and face != "scream":
		lid = 1.35
	lids = lerpf(lids, lid, minf(1.0, delta * 30.0))
	bulge = lerpf(bulge, f.bulge, k)
	gaze = gaze.lerp(aim, minf(1.0, delta * 22.0))
	# A mouth that shakes a little says more than one that is merely open.
	var open: float = maxf(f.gape, 0.45 if speaking else 0.0)
	if face == "scream":
		open += sin(clock * 34.0) * 0.08
	gape = lerpf(gape, open, minf(1.0, delta * 26.0))
	parts.mouth.visible = gape > 0.06
	if parts.has("lips"):
		parts.lips.visible = gape <= 0.06
	_ease_part("gape", Vector3(0.6 + 0.4 * minf(1.0, gape), maxf(0.05, gape), 1.0), 1.0)
	_shift("jaw", Vector3(0, -0.085 * gape, -0.012 * gape))
	for side: float in [1.0, -1.0]:
		var end := ".L" if side > 0.0 else ".R"
		_ease_part("eye" + end, Vector3.ONE * bulge, 1.0)
		_ease_part("lid" + end, Vector3.ONE * bulge, 1.0)
		skeleton.set_bone_pose_rotation(skeleton.find_bone("eye" + end), Quaternion.from_euler(Vector3(-gaze.y, gaze.x, 0)))
		skeleton.set_bone_pose_rotation(skeleton.find_bone("lid" + end), Quaternion.from_euler(Vector3(lids, 0, side * f.slant)))
		# One brow has a mind of its own.
		var up := brow * (0.03 if brow > 0.0 else 0.022)
		if face in ["smug", "deadpan", "suspicious"] and side < 0.0:
			up += 0.022
		var key := "brow" + end
		angles[key] = angles[key].lerp(Vector3(0, up, side * (f.slant * 1.1 - 0.35 * maxf(0.0, brow))), k)
		_shift(key, Vector3(0, angles[key].y + (bulge - 1.0) * 0.03, 0))
		skeleton.set_bone_pose_rotation(skeleton.find_bone(key), Quaternion.from_euler(Vector3(0, 0, angles[key].z)))
	if skeleton.find_bone("tache") >= 0:
		_shift("tache", Vector3(0, 0.014 * minf(1.0, gape), 0))


## For figures made without hinged eyes and jaw.
func _show_plain_face(face: String, brow: float, speaking: bool, k: float) -> void:
	parts.shut.visible = face in ["shut", "yawn", "strain"] or (face not in ["wide", "scream"] and blink < 0.0)
	parts.lids.visible = face not in ["wide", "scream", "shut", "yawn", "strain"]
	parts.mouth.visible = face in ["shout", "scream", "yawn", "joy"] or speaking
	angles.brow = angles.brow.lerp(Vector3(0, brow * (0.022 if brow > 0.0 else 0.012), 0), k)
	_shift("brow", angles.brow)


func _ease_part(joint: String, goal: Vector3, k: float) -> void:
	var i := skeleton.find_bone(joint)
	skeleton.set_bone_pose_scale(i, skeleton.get_bone_pose_scale(i).lerp(goal, k))


## Moves a joint away from where it rests.
func _shift(joint: String, by: Vector3) -> void:
	var i := skeleton.find_bone(joint)
	skeleton.set_bone_pose_position(i, skeleton.get_bone_rest(i).origin + by)
