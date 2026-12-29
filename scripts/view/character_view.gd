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
const HEADS := {"baz": 1.42, "player": 1.5, "landlady": 1.5, "ranger": 1.5, "driver": 1.42, "tiny": 1.3, "pearl": 1.5, "coach": 1.42, "chef": 1.45, "duchess": 1.42, "conductor": 1.36, "manager": 1.42, "birder": 1.5}
## Eyebrows, likewise: they have to be read from across the house.
const BROWS := {"baz": 1.4, "player": 1.2, "landlady": 1.15, "ranger": 1.2, "driver": 1.15, "tiny": 1.3, "pearl": 1.15, "coach": 1.15, "chef": 1.15, "duchess": 1.1, "conductor": 1.2, "manager": 1.2, "birder": 1.2}
## How far each head is pushed down into its collar.
const NECKS := {"player": 0.05, "landlady": 0.045, "ranger": 0.045, "driver": 0.02, "tiny": 0.03, "pearl": 0.045, "coach": 0.02, "chef": 0.02, "duchess": 0.03, "conductor": 0.03, "manager": 0.035, "birder": 0.03}
## How far each upper lid hangs when nothing is going on, in radians.
const LIDS := {"baz": 0.12, "player": -0.45, "landlady": -0.05, "ranger": -0.1, "driver": -0.6, "tiny": 0.05, "pearl": -0.45, "coach": -0.35, "chef": 0.0, "duchess": 0.12, "conductor": -0.1, "manager": 0.05, "birder": -0.5}
## Where Baz's chest was sculpted, before his legs were shortened.
const SCULPTED_CHEST := 0.98
## Reactions that open with a "take": he freezes, then it hits him.
const TAKES := ["burn", "stuck", "stuck_sit", "stuck_phone", "nip", "feathers", "net", "itch", "blue", "puff", "kelp", "soot", "glow", "smoothie", "stuck_curl", "notice", "gasp", "soup", "mud"]
const TAKE_TIME := 0.5
## Poses on a seat, a bed or in a tub: he has to get on and off those.
const SEATS := ["sit", "fish", "soak", "steam", "bounce", "sleep", "drive"]
const SEAT_TIME := 0.55

## How everybody walks. `stride` is the length of two steps, `down` the share
## of it that each foot stays on the floor (under a half there is a hop in it),
## `lift` how high the feet go, `heel` and `toes` how far they roll, `half` half
## the distance between them. The rest is what the body makes of it: how much
## it bobs (lowest at `low`), sways and rolls over each foot, turns its hips and
## throws its arms, which hang `open` with bent `elbow`s that `pump`.
const GAIT := {"stride": 0.8, "down": 0.55, "lift": 0.09, "heel": 0.65, "toes": 0.4, "half": 0.06, "speed": 1.4,
	"bob": 0.018, "low": 0.1, "sway": 0.02, "roll": 0.05, "yaw": 0.14, "lean": 0.03, "nod": 0.03,
	"arms": 0.45, "open": 0.14, "elbow": 0.35, "pump": 0.3, "bend": 0.08, "hang": 0.0, "turn": 1.3}
const WALKS := {
	# Always slightly late for something
	"player": {"stride": 1.42, "down": 0.36, "lift": 0.15, "heel": 0.85, "toes": 0.45, "half": 0.05, "speed": 3.0, "bob": 0.036, "low": 0.17, "sway": 0.012, "yaw": 0.2, "arms": 0.75, "elbow": 0.85, "pump": 0.5, "bend": 0.17, "nod": 0.05},
	# Belly first, hands along for the ride
	"baz": {"stride": 0.98, "down": 0.5, "lift": 0.08, "heel": 0.5, "toes": 0.5, "half": 0.1, "speed": 1.7, "bob": 0.02, "low": 0.12, "sway": 0.05, "roll": 0.12, "yaw": 0.2, "lean": 0.1, "arms": 0.32, "open": 0.5, "elbow": 0.5, "pump": 0.25, "bend": -0.16, "nod": 0.05, "turn": 1.25},
	# Quick little steps, and a back like a broom
	"landlady": {"stride": 0.62, "down": 0.52, "lift": 0.055, "heel": 0.4, "toes": 0.25, "half": 0.045, "speed": 1.35, "bob": 0.01, "sway": 0.012, "roll": 0.06, "yaw": 0.22, "arms": 0.25, "open": 0.16, "elbow": 0.6, "pump": 0.1, "bend": 0.12, "nod": 0.02},
	"driver": {"stride": 1.06, "down": 0.55, "lift": 0.11, "heel": 0.8, "bob": 0.024, "sway": 0.025, "yaw": 0.2, "arms": 0.5, "elbow": 0.25, "bend": 0.14, "nod": 0.09},
	# On the march
	"ranger": {"stride": 0.68, "down": 0.52, "lift": 0.1, "heel": 0.45, "toes": 0.5, "bob": 0.014, "yaw": 0.1, "arms": 0.5, "elbow": 0.2, "pump": 0.15, "bend": -0.03, "nod": 0.02},
	# Shoulders too wide for his own arms
	"tiny": {"stride": 0.76, "down": 0.56, "lift": 0.08, "heel": 0.4, "half": 0.1, "speed": 1.2, "bob": 0.022, "sway": 0.05, "roll": 0.09, "yaw": 0.1, "lean": 0.12, "arms": 0.25, "open": 0.55, "elbow": 0.55, "pump": 0.1, "bend": 0.1},
	# Power walking, elbows and all
	"pearl": {"stride": 0.74, "down": 0.5, "lift": 0.08, "heel": 0.7, "half": 0.03, "speed": 1.3, "bob": 0.014, "sway": 0.03, "roll": 0.13, "yaw": 0.28, "arms": 0.7, "elbow": 1.45, "pump": 0.25, "bend": 0.05},
	# On springs
	"coach": {"stride": 1.05, "down": 0.42, "lift": 0.13, "heel": 0.95, "bob": 0.04, "low": 0.16, "arms": 0.6, "elbow": 1.1, "pump": 0.35, "bend": 0.03},
	# Nose first, knees high, always between two pans
	"chef": {"stride": 0.92, "down": 0.5, "lift": 0.14, "heel": 0.6, "toes": 0.4, "half": 0.035, "bob": 0.026, "roll": 0.09, "yaw": 0.22, "arms": 0.3, "open": 0.2, "elbow": 1.5, "pump": 0.2, "bend": 0.12, "nod": 0.05},
	# Glides. One does not hurry
	"duchess": {"stride": 0.5, "down": 0.6, "lift": 0.03, "heel": 0.2, "toes": 0.2, "half": 0.04, "speed": 0.9, "bob": 0.006, "sway": 0.03, "roll": 0.05, "yaw": 0.1, "arms": 0.12, "open": 0.35, "elbow": 0.95, "pump": 0.05, "bend": -0.09, "nod": 0.01},
	# On parade, chest first
	"conductor": {"stride": 0.78, "down": 0.52, "lift": 0.13, "heel": 0.75, "toes": 0.3, "half": 0.06, "bob": 0.02, "sway": 0.02, "roll": 0.06, "yaw": 0.12, "arms": 0.7, "open": 0.3, "elbow": 0.12, "pump": 0.05, "bend": -0.1, "nod": 0.03},
	# A tray on one hand: nothing above the belt may notice that he walks
	"manager": {"stride": 0.86, "down": 0.6, "lift": 0.05, "heel": 0.5, "toes": 0.35, "half": 0.035, "bob": 0.005, "sway": 0.008, "roll": 0.03, "yaw": 0.08, "arms": 0.16, "open": 0.12, "elbow": 0.5, "pump": 0.05, "bend": -0.03, "nod": 0.008},
	# Long steps of a small wader, neck first
	"birder": {"stride": 0.98, "down": 0.5, "lift": 0.16, "heel": 0.6, "toes": 0.5, "half": 0.035, "bob": 0.028, "roll": 0.06, "yaw": 0.15, "lean": 0.05, "arms": 0.3, "open": 0.16, "elbow": 1.0, "pump": 0.15, "bend": 0.2, "nod": 0.09},
	"lifeguard": {"stride": 1.08, "down": 0.58, "lift": 0.09, "heel": 0.7, "bob": 0.025, "sway": 0.035, "roll": 0.07, "yaw": 0.22, "lean": 0.07, "arms": 0.4, "open": 0.25, "elbow": 0.2, "bend": -0.05, "nod": 0.05},
}
## Changes to the usual walk, by pose. Lengths are for legs half a metre long.
const RUN := {"stride": 1.45, "down": 0.32, "lift": 0.17, "heel": 1.0, "toes": 0.3, "speed": 3.3, "bob": 0.045, "low": 0.16, "sway": 0.02, "roll": 0.08, "yaw": 0.25, "arms": 0.35, "open": 0.35, "elbow": 0.7, "pump": 0.3, "bend": 0.32, "hang": -2.1, "nod": 0.08}
const STAMP := {"stride": 0.9, "down": 0.56, "lift": 0.17, "heel": 0.3, "toes": 0.35, "bob": 0.04, "sway": 0.04, "roll": 0.1, "lean": 0.12, "arms": 0.5, "open": 0.42, "elbow": 0.6, "pump": 0.35, "bend": 0.3, "nod": 0.07}
const TIPTOE := {"stride": 1.0, "down": 0.55, "lift": 0.27, "heel": 0.75, "toes": -0.5, "half": 0.05, "speed": 1.5, "bob": 0.035, "low": 0.0, "sway": 0.03, "roll": 0.05, "yaw": 0.16, "arms": 0.25, "open": 0.3, "elbow": 1.9, "pump": 0.15, "bend": 0.42, "hang": -1.0, "nod": 0.04, "turn": 1.25}
const JOG := {"stride": 0.62, "down": 0.5, "lift": 0.09, "heel": 0.6, "toes": 0.2, "half": 0.08, "speed": 0.55, "belt": true, "bob": 0.022, "sway": 0.03, "roll": 0.08, "yaw": 0.15, "arms": 0.4, "open": 0.2, "elbow": 1.4, "pump": 0.2, "bend": -0.03, "hang": -0.35, "turn": 1.3}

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
var last_pose := "" # the one before
var is_baz := false
var who := ""
var feet := Footwork.new(SIZE)
var gaits: Dictionary = {}
## Where the hips are, away from their usual place, and how fast they move.
var pelvis := Vector3.ZERO
var pelvis_speed := Vector3.ZERO
var perch := Vector3.ZERO # where the whole body is
var sink := 0.0 # how much lower he stands so both feet reach the floor
var hold := 1.0 # 1 while the feet are on the floor, 0 while they dangle
var ankle_height := 0.1
var rig := Transform3D.IDENTITY # the skeleton, seen from the body
var rush := Vector2.ZERO # how fast he is going: now, and just before
var was := Vector3.INF
var climbed := 0.0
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
static var smiles := {}
var grin := 0.0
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
var tray: Node3D # and the hand that carries it
var scope: Node3D # a telescope, at one eye
var worn: Dictionary = {} # what a prank left on him: name -> {parts, left}


## `look` is the outfit: the name of the model to use, if not his usual one.
func setup(name_of: String, look := "") -> void:
	who = name_of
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
	ankle_height = skeleton.get_bone_global_rest(skeleton.find_bone("foot.L")).origin.y
	var up: Node3D = skeleton
	while up != body:
		rig = up.transform * rig
		up = up.get_parent()
	for kind: Array in [["walk", {}], ["run", RUN], ["stamp", STAMP], ["sneak", TIPTOE], ["jog", JOG]]:
		var gait := GAIT.duplicate()
		gait.merge(WALKS.get(who, {}), true)
		if kind[0] != "walk":
			gait.merge(kind[1], true)
			gait.stride *= clampf((thigh + shin) / 0.44, 0.75, 1.35)
		gaits[kind[0]] = gait
	head_size = HEADS.get(who, 1.42) if skeleton.find_bone("jaw") >= 0 else 1.0
	for side: String in [".L", ".R"]:
		if skeleton.find_bone("brow" + side) >= 0:
			_ease_part("brow" + side, Vector3(minf(1.15, BROWS.get(who, 1.15)), BROWS.get(who, 1.15), 1.15), 1.0)
	neck = NECKS.get(who, 0.03) if head_size > 1.0 and not baz else 0.0
	lid_rest = LIDS.get(who, -0.4)
	lids = lid_rest
	if skeleton.find_bone("jaw") >= 0:
		parts.mouth.mesh = _smiling(parts.mouth.mesh)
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
	if who in ["chef", "duchess", "manager", "birder"]:
		_build_service()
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
	var spoon := _spoon(hand, Color("d9d4cc"))
	var sock := Mk.pivot(hand, Vector3(-0.03, -0.42, 0.05))
	sock.rotation.x = 1.9
	for band in 4:
		Mk.tube(sock, 0.032, 0.03, 0.05, Vector3(0, -0.05 * band, 0), Color(["c8452f", "efe6d2"][band % 2]))
	Mk.pill(sock, 0.031, 0.15, Vector3(0, -0.2, 0.04), Color("c8452f")).rotation.x = PI / 2
	for thing: Node3D in [phone, brush, snack, bell, glass, spoon, sock]:
		thing.position += Vector3(0, -0.03, 0.01)
		thing.scale = Vector3.ONE * 1.3
	held = {"phone": phone, "stuck_phone": phone, "brush": brush, "eat": snack, "curl": bell, "stuck_curl": bell, "drink": glass, "slurp": spoon, "rummage": sock}
	for thing: Node3D in held.values():
		thing.visible = false


static func _spoon(hand: Node3D, color: Color) -> Node3D:
	var spoon := Mk.pivot(hand, Vector3(-0.03, -0.39, 0.06))
	spoon.rotation.x = PI / 2 - 0.25
	Mk.pill(spoon, 0.009, 0.24, Vector3(0, 0.05, 0), color)
	var bowl := Mk.ball(spoon, 0.036, Vector3(0, 0.19, 0), color)
	bowl.scale = Vector3(1, 1.3, 0.5)
	return spoon


## The chef's ladle, and the only cup on board that is good enough.
func _build_service() -> void:
	var hand := BoneAttachment3D.new()
	skeleton.add_child(hand)
	hand.bone_name = "fore.R"
	# Bones are measured on the sculpted figure, so this finds the fist.
	var fist := skeleton.get_bone_rest(skeleton.find_bone("grip.R")).origin if skeleton.find_bone("grip.R") >= 0 else Vector3(0, -0.3, 0)
	if who == "chef":
		var ladle := _spoon(hand, Color("c9955c"))
		ladle.position = fist + Vector3(0, -0.05, 0.035)
		ladle.rotation.x = PI / 2 + 0.5
		ladle.scale = Vector3.ONE * 1.45
		held = {"stir": ladle}
		ladle.visible = false
		return
	if who == "birder":
		# Older than the lodge, and longer than it needs to be
		var top := BoneAttachment3D.new()
		skeleton.add_child(top)
		top.bone_name = "head"
		var eyes: AABB = parts.eyes.get_aabb()
		var eye := eyes.get_center() + Vector3(-eyes.size.x * 0.27, 0, eyes.size.z * 0.5 + 0.02)
		scope = Mk.pivot(top, eye - skeleton.get_bone_global_rest(skeleton.find_bone("head")).origin)
		var brass := Mk.shiny(Color("e0b04a"))
		for part: Array in [[0.0, 0.024, 0.02, 0.024, false], [0.075, 0.017, 0.13, 0.017, true], [0.19, 0.022, 0.12, 0.022, false], [0.3, 0.028, 0.13, 0.028, true], [0.37, 0.034, 0.02, 0.032, false]]:
			var tube := Mk.tube(scope, part[1], part[3], part[2], Vector3(0, 0, part[0]), Color("6d3a26"))
			tube.rotation.x = PI / 2
			if not part[4]:
				tube.material_override = brass
		scope.visible = false
		return
	if who == "manager":
		# Balanced on the fingertips, whatever the rest of him is doing
		tray = Mk.pivot(self, Vector3.ZERO)
		Mk.tube(tray, 0.2, 0.17, 0.016, Vector3.ZERO, Color("d9d2c2")).material_override = Mk.shiny(Color("d9d2c2"))
		Mk.tube(tray, 0.207, 0.2, 0.012, Vector3(0, 0.012, 0), Color("c9a24c")).material_override = Mk.shiny(Color("e0b04a"))
		var pot := Mk.ball(tray, 0.066, Vector3(-0.06, 0.07, 0), Color("f3e7cd"))
		pot.material_override = Mk.shiny(Color("5fb0ae"))
		Mk.ball(tray, 0.017, Vector3(-0.06, 0.14, 0), Color("e0b04a"))
		Mk.tube(tray, 0.012, 0.018, 0.08, Vector3(-0.135, 0.085, 0), Color("5fb0ae")).rotation.z = 0.8
		for at: Array in [[0.075, 0.06], [0.09, -0.055]]:
			Mk.tube(tray, 0.034, 0.022, 0.045, Vector3(at[0], 0.036, at[1]), Color("fbf3e0"))
		return
	var cup := Mk.pivot(hand, fist + Vector3(0.0, -0.06, 0.08))
	cup.rotation.x = 1.9
	cup.scale = Vector3.ONE * 1.3
	Mk.tube(cup, 0.056, 0.03, 0.062, Vector3.ZERO, Color("f7efe0"))
	Mk.tube(cup, 0.058, 0.057, 0.01, Vector3(0, 0.031, 0), Color("e0a83e"))
	Mk.tube(cup, 0.048, 0.048, 0.004, Vector3(0, 0.035, 0), Color("a8622c"))
	Mk.tube(cup, 0.02, 0.026, 0.016, Vector3(0, -0.038, 0), Color("e0a83e"))
	held = {"tea": cup}
	cup.visible = false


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
	# Supper, the wrong way up
	var dish := _follow("head", Vector3(0.015, 1.735, 0.0))
	dish.rotation = Vector3(0.12, 0, -0.16)
	var china := SphereMesh.new()
	china.radius = 0.2
	china.height = 0.2
	china.is_hemisphere = true
	china.radial_segments = 28
	china.rings = 8
	Mk.add(dish, china, Vector3(0, -0.03, 0), Mk.shiny(Color("f6eddc")))
	Mk.tube(dish, 0.208, 0.208, 0.022, Vector3(0, -0.03, 0), Color("a83038"))
	Mk.tube(dish, 0.075, 0.09, 0.03, Vector3(0, 0.165, 0), Color("f6eddc"))
	for i in 13:
		var a := i * TAU / 13.0 + 0.2
		var long := 0.12 + 0.09 * absf(sin(i * 2.1))
		var noodle := Mk.pill(dish, 0.011, long, Vector3(sin(a) * 0.19, -0.03 - long / 2.0, cos(a) * 0.19), Color("f2cf74"))
		noodle.rotation = Vector3(0.12 * sin(i * 3.0), 0, 0.14 * cos(i * 2.0))
	for i in 5:
		var a := i * 1.3 - 1.2
		var slice := Mk.tube(dish, 0.032, 0.032, 0.012, Vector3(sin(a) * 0.2, -0.06 - 0.03 * (i % 3), cos(a) * 0.2), Color("f08a2c"))
		slice.rotation = Vector3(PI / 2 - 0.2, a, 0)
	# The top two tiers of somebody's wedding
	var tier := _follow("head", Vector3(-0.01, 1.76, -0.01))
	tier.rotation.z = 0.13
	var icing := Mk.shiny(Color("f9e6cc"))
	Mk.tube(tier, 0.17, 0.18, 0.13, Vector3(0, 0.0, 0), Color.WHITE).material_override = icing
	Mk.tube(tier, 0.105, 0.11, 0.11, Vector3(0, 0.12, 0), Color.WHITE).material_override = icing
	Mk.ball(tier, 0.032, Vector3(0, 0.2, 0), Color.WHITE).material_override = Mk.shiny(Color("c8203a"))
	for i in 14:
		var a := i * TAU / 14.0
		Mk.ball(tier, 0.03, Vector3(sin(a) * 0.178, -0.055 + 0.012 * (i % 2), cos(a) * 0.178), Color("f0a3b4") if i % 2 else Color("fdf3e6"))
		if i % 2:
			Mk.ball(tier, 0.02, Vector3(sin(a) * 0.108, 0.075, cos(a) * 0.108), Color("f0a3b4"))
	var cream := _follow("head", Vector3(0, 1.5, 0.15))
	for blob_at: Array in [[0.0, 0.03, 0.105, 0.06], [0.1, -0.03, 0.02, 0.07], [-0.11, -0.01, 0.01, 0.065], [0.05, -0.08, 0.055, 0.06], [-0.06, -0.09, 0.05, 0.065], [0.135, 0.06, -0.05, 0.04], [-0.02, -0.16, 0.015, 0.05]]:
		var dab := Mk.ball(cream, blob_at[3], Vector3(blob_at[0], blob_at[1], blob_at[2]), Color.WHITE)
		dab.scale = Vector3(1.0, 0.8, 0.7)
		dab.material_override = icing
	# What the waterhole left on him
	var muck := Mk.shiny(Color("5f3d20"))
	var clods: Array[Node3D] = [_follow("head", Vector3(0, 1.6, 0.0)), _follow("chest", Vector3(0, 1.1, 0.02)), _follow("hips", Vector3(0, 0.85, 0.02))]
	for i in 34:
		var where: int = [0, 1, 1, 2][i % 4]
		var a := i * 2.4
		var h: float = 1.0 - 2.0 * fmod(i * 0.618, 1.0)
		var size: Vector3 = [Vector3(0.18, 0.2, 0.19), Vector3(0.28, 0.2, 0.25), Vector3(0.29, 0.14, 0.27)][where]
		if where == 0 and sin(a) > 0.3 and h < 0.45:
			h = 0.75 # leaves the eyes free
		var at := Vector3(cos(a), h, sin(a)) * size
		var clod := Mk.ball(clods[where], 0.04 + 0.022 * fmod(i * 0.37, 1.0), at * Vector3(sqrt(1.0 - h * h * 0.6), 1, sqrt(1.0 - h * h * 0.6)), Color.WHITE)
		clod.scale = Vector3(1.25, 0.9 + 0.5 * fmod(i * 0.71, 1.0), 0.55)
		clod.rotation.y = -a + PI / 2
		clod.material_override = muck
	# A turtle that does not let go either
	var turtle := _follow("hips", Vector3(0.0, 0.88, -0.29))
	var dome := Mk.ball(turtle, 0.13, Vector3(0, -0.06, -0.05), Color.WHITE)
	dome.scale = Vector3(0.95, 1.2, 0.62)
	dome.material_override = Mk.shiny(Color("5d7d3a"))
	for i in 7:
		var a := i * TAU / 6.0
		var plate := Mk.ball(turtle, 0.045, Vector3(cos(a) * 0.066, -0.06 + sin(a) * 0.08, -0.105) if i < 6 else Vector3(0, -0.06, -0.122), Color("7f9c46") if i % 2 else Color("48652e"))
		plate.scale = Vector3(0.9, 1.0, 0.35)
	var beak := Mk.ball(turtle, 0.05, Vector3(0, 0.11, 0.02), Color("a5b565"))
	beak.scale = Vector3(0.95, 1.25, 0.9)
	for side: float in [-1.0, 1.0]:
		Mk.ball(turtle, 0.014, Vector3(side * 0.036, 0.12, -0.02), Color("17130f"))
		for low: float in [0.0, 1.0]:
			var leg := Mk.ball(turtle, 0.038, Vector3(side * 0.12, 0.03 - 0.17 * low, -0.02), Color("a5b565"))
			leg.scale = Vector3(1.4, 0.8, 0.6)
	# Half a mango, and a good deal of the other half
	var fruit := _follow("head", Vector3(0.02, 1.76, 0.02))
	fruit.rotation.z = -0.25
	for part: Array in [[0.0, 0.0, 0.11, "f2a02c"], [0.1, -0.05, 0.055, "f6bb3f"], [-0.12, -0.05, 0.06, "e8803a"], [0.03, -0.06, 0.09, "f6bb3f"]]:
		var bit := Mk.ball(fruit, part[2], Vector3(part[0], part[1], 0.05), Color.WHITE)
		bit.scale = Vector3(1.2, 0.8, 1.0)
		bit.material_override = Mk.shiny(Color(part[3]))
	var leaf := Mk.ball(fruit, 0.07, Vector3(0.05, 0.1, 0.0), Color("5f9a3c"))
	leaf.scale = Vector3(1.5, 0.25, 0.6)
	leaf.rotation.z = 0.6
	var pulp := _follow("chest", Vector3(0, 1.16, 0.0))
	for i in 11:
		var a := -1.3 + 2.6 * i / 10.0
		var drip := Mk.ball(pulp, 0.035 + 0.012 * (i % 3), Vector3(sin(a) * 0.27, 0.06 * sin(i * 2.3), cos(a) * 0.24), Color.WHITE)
		drip.scale = Vector3(1.0, 1.4, 0.5)
		drip.rotation.y = a
		drip.material_override = Mk.shiny(Color("f2a02c") if i % 3 else Color("e8803a"))
	for entry: Array in [["mango", [fruit, pulp]], ["mud", clods], ["turtle", [turtle]], ["soup", [dish]], ["cake", [tier, cream]], ["nip", [crab]], ["kelp", [weed, drape]], ["feathers", plumes], ["freeze", [frost]], ["soot", [ring]], ["net", [catch]]]:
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


## One heave at something that will not let go, over and over: 0 is slack, 1 is
## as far as it goes, and just below 0 is where it snaps back to.
static func heave(time: float) -> float:
	var c := fmod(time, 1.5) / 1.5
	if c < 0.18:
		return -0.35 * sin(c / 0.18 * PI)
	if c < 0.72:
		return smoothstep(0.18, 0.42, c) + 0.04 * sin(time * 40.0)
	return exp(-(c - 0.72) * 22.0) * cos((c - 0.72) * 40.0) * 0.6


func show_pose(new_pose: String, facing: int, delta: float) -> void:
	clock += delta
	pose_time += delta
	var moved := position - was if was != Vector3.INF else Vector3.ZERO
	if moved.length() > 0.5:
		moved = Vector3.ZERO
	was = position
	climbed += moved.y
	talking = maxf(0.0, talking - delta)
	if new_pose != pose:
		last_pose = pose
		pose = new_pose
		pose_time = 0.0
		if scope:
			scope.visible = false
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
	var across := 0.0 # and the left one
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
	var hip := Vector3.ZERO # moves the hips over the feet
	var hips := Vector3.ZERO # and turns them
	var twist := 0.0 # chest, round the spine
	var apart := 0.015 # the feet, on each side
	var gait: Dictionary = {}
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
				var side := smoothstep(-0.3, 0.3, sin(clock * 0.7)) * 2.0 - 1.0
				hip = Vector3(0.04 * side, -0.012, 0.02)
				hips = Vector3(0, 0, 0.09 * side)
				sway = -0.13 * side
				tilt = 0.05 * side
				apart = 0.03
				al = Vector2(0.1, 0.42)
				ar = Vector2(-0.45, 0.25)
				er = 1.25
				inward = 0.75
				if beat < 2.0:
					al = Vector2(0.75, 0.2)
					el = 0.35 + sin(clock * 15.0) * 0.18
					hips.z = -0.12
					hips.y = 0.2
					sway = 0.15
					aim = Vector2(0.0, 0.3)
				elif beat > 7.2:
					# A yawn with everything in it
					al = Vector2(-2.5, 0.5)
					el = 1.2
					bend = -0.25
					nod = -0.25
					face = "yawn"
			else:
				# The weight goes from one leg to the other, and back
				var side := smoothstep(-0.35, 0.35, sin(clock * 0.75)) * 2.0 - 1.0
				hip = Vector3(0.028 * side, -0.008, 0)
				hips = Vector3(0, 0.05 * side, 0.07 * side)
				sway = -0.09 * side
				tilt = 0.04 * side
				kl = 0.16
				ll = -0.08
				al = Vector2(0.06, 0.15 + 0.03 * side)
				ar = Vector2(-0.08, 0.15 - 0.03 * side)
				el = 0.4
				er = 0.45
				look = 0.5 * signf(sin(clock * 0.8)) * smoothstep(0.3, 0.6, absf(sin(clock * 0.8)))
				match who:
					"player":
						if beat > 5.0 and beat < 7.4:
							# Is he looking? A hand up to the hat, just in case
							ar = Vector2(-1.25, 0.45)
							er = 2.0 + 0.1 * sin(clock * 9.0)
							bend = 0.02
							nod = -0.08
					"landlady":
						# One foot has opinions
						ar = Vector2(0.3, 0.85)
						er = 0.3
						inward = 1.75
						bend = 0.02
						hip.x = 0.03
						hips.z = 0.08
						sway = -0.08
						if beat < 5.0:
							nod = 0.03 * sin(clock * 12.0)
							lr = -0.3
							kr = 0.25 + 0.2 * maxf(0.0, sin(clock * 12.0))
					"ranger":
						# Fists on hips, up on the toes and down again
						al = Vector2(0.2, 0.12)
						ar = Vector2(0.3, 0.85)
						er = 0.3
						inward = 1.75
						bend = -0.08
						hip.y = 0.012 * smoothstep(0.5, 0.9, sin(clock * 2.4))
						nod = -0.05
					"driver":
						# Bouncing on his heels
						hip.y = -0.02 - 0.02 * cos(clock * 5.0)
						kl = 0.3
						kr = 0.3
						ll = -0.15
						lr = -0.15
						nod = 0.06 * sin(clock * 5.0)
						al.x += 0.12 * sin(clock * 5.0 - 0.8)
						ar.x -= 0.12 * sin(clock * 5.0 - 0.8)
					"tiny":
						# The arms do not go down
						al = Vector2(0.05, 0.6)
						ar = Vector2(0.05, 0.6)
						el = 0.6
						er = 0.6
						if beat > 5.5 and beat < 8.0:
							# Is this one bigger than yesterday?
							ar = Vector2(-1.0, 1.0)
							er = 2.1 + 0.08 * sin(clock * 6.0)
							look = -0.6
							tilt = -0.1
							face = "smug"
					"coach":
						# Never quite stands still
						lift = maxf(0.0, sin(clock * 7.0)) * 0.05
						al = Vector2(-0.35, 0.2)
						ar = Vector2(-0.35, 0.2)
						el = 1.5
						er = 1.5
						kl = 0.25
						kr = 0.25
						ll = -0.13
						lr = -0.13
					"lifeguard":
						if beat > 4.5 and beat < 8.0:
							# All quiet on the water
							ar = Vector2(-1.35, 0.5)
							er = 2.15
							look = 0.6 * sin((beat - 4.5) * 1.8)
							nod = -0.05
						else:
							ar = Vector2(0.3, 0.85)
							er = 0.3
							inward = 1.75
		"walk":
			gait = gaits.walk
			look = 0.0
			if is_baz and temper > 0.35:
				# Stamping off, fists down, chin out
				gait = gaits.stamp
				nod = -0.2
				face = "cross"
				snap = 24.0
			elif is_baz:
				nod = -0.05
		"run":
			gait = gaits.run
			look = 0.0
			snap = 25.0
			face = "shout" if is_baz else "scream"
			brow = -1.0 if is_baz else 1.0
			nod = -0.1
		"sneak":
			# Enormous tiptoe steps, paws up, forever checking behind
			gait = gaits.sneak
			var back := fmod(clock, 2.6) < 0.7
			nod = -0.3
			face = "wide" if back else "calm"
			look = -1.25 * facing if back else 0.0
			aim = Vector2(-0.4 * facing, 0.0) if back else Vector2.INF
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
			# Hand over hand, as fast as he gets up the rungs
			var w := climbed / 0.62 * TAU
			var reach := sin(w)
			al = Vector2(-2.45 + reach * 0.42, 0.05)
			ar = Vector2(-2.45 - reach * 0.42, 0.05)
			el = 0.75 + reach * 0.65
			er = 0.75 - reach * 0.65
			ll = -0.85 + reach * 0.55
			lr = -0.85 - reach * 0.55
			kl = 1.25 - reach * 0.75
			kr = 1.25 + reach * 0.75
			hip = Vector3(0.03 * reach, 0, 0)
			hips = Vector3(0, 0.1 * reach, 0.12 * reach)
			sway = -0.16 * reach
			nod = -0.22
			look = 0.12 * reach
			lift = 0.02
			grounded = false
		"slide":
			# Down the pole, holding on with everything
			grounded = false
			al = Vector2(-2.35, 0.0)
			ar = Vector2(-1.75, 0.0)
			el = 0.7
			er = 1.0
			ll = -1.15
			lr = -0.85
			kl = 1.5
			kr = 1.25
			bend = 0.1
			nod = 0.15
			lift = 0.1
			turn = 2.35
			look = -1.0 * facing
			face = "joy"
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
			# Up, a bite, and a good long chew
			var c := fmod(clock, 1.7)
			var bite := smoothstep(0.0, 0.25, c) * (1.0 - smoothstep(0.42, 0.65, c))
			ar = Vector2(-0.55 - 0.32 * bite, 0.1)
			inward = 0.6 + 0.15 * bite
			er = 1.45 + 0.38 * bite
			al = Vector2(-0.3, 0.3)
			el = 1.1
			across = 0.95
			bend = 0.02 + 0.14 * bite
			nod = 0.14 * bite + (0.05 * sin(clock * 16.0) if c > 0.65 else 0.0)
			hip.x = 0.02 * sin(clock * 1.8)
			hips.z = 0.05 * sin(clock * 1.8)
			sway = -hips.z
			turn = 0.6
			if c < 0.4:
				face = "shout"
			else:
				face = "smug"
				talking = 0.1 if sin(clock * 16.0) > 0.0 else 0.0
			brow = 0.5
		"slurp":
			# Down to the plate, up with the spoon, and the noise of a drain
			var c := fmod(clock, 1.5)
			var dip := 1.0 - smoothstep(0.0, 0.3, c) + smoothstep(1.1, 1.5, c)
			ar = Vector2(-0.95 + 0.1 * dip, 0.12)
			er = 1.75 - 0.75 * dip
			inward = 0.55 - 0.15 * dip
			al = Vector2(-0.7, 0.3)
			el = 1.0
			across = 0.6
			bend = 0.3 + 0.08 * dip
			nod = 0.05 + 0.16 * dip
			hip.z = -0.05
			turn = 1.0
			aim = Vector2(0.0, -0.35 * dip)
			face = "shout" if c > 0.22 and c < 0.5 else "smug"
			talking = 0.1 if c >= 0.5 and c < 0.95 and sin(clock * 15.0) > 0.0 else 0.0
			brow = 0.5
		"rummage":
			# Both arms in up to the elbows; one sock deserves a closer look
			var c := fmod(pose_time, 3.4)
			var find := smoothstep(1.9, 2.15, c) * (1.0 - smoothstep(3.1, 3.35, c))
			var dig := sin(clock * 13.0) * (1.0 - find)
			bend = lerpf(0.75, 0.05, find) + 0.05 * dig
			nod = lerpf(-0.1, 0.05, find)
			al = Vector2(lerpf(-1.15, -0.3, find) + 0.3 * dig, 0.12)
			ar = Vector2(lerpf(-1.15, -1.0, find) - 0.3 * dig, 0.12)
			el = lerpf(0.35, 1.0, find) + 0.25 * dig
			er = lerpf(0.35, 0.95, find) - 0.25 * dig
			ll = -0.25
			lr = -0.25
			kl = 0.5 * (1.0 - find) + 0.05
			kr = kl
			hip = Vector3(0.03 * sin(clock * 6.5) * (1.0 - find), 0, -0.08 * (1.0 - find))
			turn = lerpf(2.2, 0.7, find)
			held.rummage.visible = find > 0.5
			face = "smug" if find > 0.5 else "calm"
			brow = 0.6
		"drive":
			# Nought to sixty without moving an inch
			var road := clock * 1.3
			var steer := sin(road) * 0.8 + 0.2 * sin(road * 2.7)
			var bump := absf(sin(clock * 9.0))
			grounded = false
			lift = -0.14 + drop + 0.02 * bump
			lean = -0.06
			roll = 0.1 * steer
			ll = -1.25
			lr = -1.35 + 0.1 * sin(clock * 5.0)
			kl = 0.55
			kr = 0.6
			al = Vector2(-1.2 + 0.28 * steer, 0.12)
			ar = Vector2(-1.2 - 0.28 * steer, 0.12)
			el = 0.5
			er = 0.5
			inward = 0.15
			across = 0.15
			sway = -0.1 * steer
			twist = 0.12 * steer
			nod = 0.04 * bump
			look = 0.25 * steer
			turn = PI / 2 - 0.32
			face = "smug"
			brow = 0.7
			talking = 0.1 if fmod(clock, 2.6) < 1.7 and sin(clock * 18.0) > 0.0 else 0.0
			if fmod(clock, 4.6) > 3.9:
				# HONK
				ar = Vector2(-1.35 + 0.25 * sin(clock * 26.0), 0.05)
				face = "shout"
				brow = -0.8
		"tray":
			# At your service, whatever that service may be
			var glance_ := smoothstep(0.55, 0.75, sin(clock * 0.55))
			al = Vector2(0.28, 0.12)
			el = 1.5
			across = -0.6
			bend = -0.02 + 0.1 * glance_
			nod = 0.05 + 0.1 * glance_
			tilt = 0.05
			hip = Vector3(0.015 * sin(clock * 0.8), 0, 0)
			turn = 0.6
			look = 0.35 * sin(clock * 0.4)
			brow = 0.75 * glance_
			face = "suspicious" if glance_ > 0.5 else "calm"
		"spot":
			# Glasses up, a slow sweep, then a very quick note
			var c := fmod(pose_time, 5.4)
			var up := smoothstep(0.1, 0.5, c) * (1.0 - smoothstep(3.6, 3.9, c))
			var jot := sin(clock * 24.0) * (1.0 - up)
			al = Vector2(lerpf(-0.6, -2.0, up), lerpf(0.1, 0.05, up))
			ar = Vector2(lerpf(-0.75, -1.62, up), lerpf(0.1, 0.5, up))
			el = lerpf(1.35, 0.75, up)
			er = lerpf(1.2, 1.95, up) + 0.06 * jot
			across = lerpf(0.6, 0.35, up)
			inward = lerpf(0.45, 0.55, up) + 0.08 * jot
			scope.visible = up > 0.35
			bend = lerpf(0.2, 0.12, up)
			nod = lerpf(0.32, -0.12, up)
			ll = -0.12
			lr = 0.14
			hip.z = 0.03
			turn = lerpf(0.6, 0.85 + 0.5 * sin(clock * 0.9), up)
			look = 0.0
			face = "wide"
			brow = 0.6 if up < 0.5 else 1.0
		"stir":
			# Round and round, now and then a taste, never quite right
			var c := fmod(clock, 6.5)
			var taste := smoothstep(4.6, 4.9, c) * (1.0 - smoothstep(6.0, 6.4, c))
			var round_ := clock * 5.5
			ar = Vector2(lerpf(-0.95 + 0.14 * sin(round_), -0.85, taste), 0.15)
			er = lerpf(0.85 + 0.12 * cos(round_), 2.05, taste)
			inward = lerpf(0.15 + 0.22 * cos(round_), 0.55, taste)
			al = Vector2(0.35, 0.75)
			el = 1.75
			across = 0.9
			hip = Vector3(0.035, 0, 0)
			hips.z = 0.08
			sway = -0.07
			twist = 0.06 * sin(round_) * (1.0 - taste)
			held.stir.rotation.x = lerpf(-0.75, 2.5, taste)
			bend = 0.16 * (1.0 - taste)
			nod = lerpf(0.14, -0.05, taste)
			turn = lerpf(1.75, 0.8, taste)
			face = "suspicious" if taste > 0.5 else "calm"
			brow = -0.6 * taste
		"tea":
			# Finger out, eyes half shut, one sip a minute
			var c := fmod(clock, 5.0)
			var sip := smoothstep(0.6, 1.2, c) * (1.0 - smoothstep(2.1, 2.7, c))
			ar = Vector2(-0.55 - 0.3 * sip, 0.22)
			er = 1.45 + 0.65 * sip
			inward = 0.45 + 0.2 * sip
			al = Vector2(-0.35, 0.22)
			el = 1.25
			across = 0.85
			bend = -0.06
			nod = -0.14 * sip - 0.04
			tilt = 0.05
			turn = 0.55
			face = "shut" if sip > 0.6 else "smug"
			brow = 0.7
		"flat":
			# Nose on the roof, both hands on the hat
			grounded = false
			lean = PI / 2
			lift = 0.29
			shift = -0.72
			bend = -0.08
			turn = PI / 2 - 0.25
			al = Vector2(-2.75, 0.35)
			ar = Vector2(-2.75, 0.35)
			el = 1.1
			er = 1.1
			ll = 0.0
			lr = 0.05
			nod = -0.75
			look = 0.45 * facing
			tilt = 0.05 * shake
			snap = 24.0
			face = "scream"
			brow = 1.0
		"ride":
			# No brakes, no plan
			var wild := sin(clock * 23.0)
			grounded = false
			lift = 0.06 + 0.02 * absf(wild)
			lean = -0.3
			ar = Vector2(-1.25, 0.1)
			al = Vector2(-1.25, 0.1)
			el = 0.35
			er = 0.35
			ll = -0.75 + 0.12 * wild
			lr = -0.6 - 0.12 * wild
			kl = 0.25
			kr = 0.25
			bend = -0.05
			nod = -0.1
			look = -0.75 * facing
			turn = PI / 2 - 0.2
			snap = 30.0
			face = "scream"
			brow = 1.0
		"skid":
			# Heels first, windmilling
			var mill := clock * 21.0
			grounded = false
			lift = 0.05
			lean = -0.42
			al = Vector2(-1.6 + 1.3 * sin(mill), 0.9)
			ar = Vector2(-1.6 - 1.3 * sin(mill), 0.9)
			el = 0.3
			er = 0.3
			ll = -0.55
			lr = -0.25
			kl = 0.15
			kr = 0.35
			bend = 0.35
			look = -0.6 * facing
			turn = PI / 2 - 0.35
			snap = 30.0
			face = "scream"
			brow = 1.0
		"phone":
			# Now and then the other end says something very funny
			var fun := fmod(clock, 5.2) > 3.7
			var side := sin(clock * 1.3)
			ar = Vector2(-0.75, 0.6)
			er = 2.45
			al = Vector2(-0.4 + sin(clock * 4.0) * 0.25, 0.25)
			el = 1.2 + sin(clock * 5.0) * 0.35
			tilt = -0.15
			nod = sin(clock * 3.0) * 0.07
			hip.x = 0.035 * side
			hips.z = 0.08 * side
			sway = -0.1 * side
			turn = 0.55
			talking = 0.1
			if fun:
				var ha := sin(clock * 19.0)
				al = Vector2(-0.45, 0.25)
				el = 1.15
				across = 0.9
				bend = -0.26 + ha * 0.05
				nod = -0.25
				hip.y = -0.02 + ha * 0.012
				face = "laugh"
				talking = 0.0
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
			# Hands folded on his belly, which rises and falls
			lift = 0.79 + sin(clock * 1.8) * 0.012
			shift = 0.88
			turn = PI / 2
			bend = 0.0
			al = Vector2(-0.1, 0.55)
			ar = Vector2(-0.1, 0.55)
			el = 1.15
			er = 1.15
			across = 1.15
			inward = 1.15
			ll = 0.3
			lr = 0.3
			nod = -0.12
			look = 0.35
			face = "shut"
		"look":
			# Hand over the eyes: left... right... and what was that?
			var over := smoothstep(-0.45, 0.45, sin(clock * 2.6)) * 2.0 - 1.0
			look = over * 0.75
			twist = over * 0.3
			hip.x = 0.03 * over
			hips.z = 0.05 * over
			sway = -0.05 * over
			aim = Vector2(over * 0.5, 0.0)
			bend = 0.22
			kl = 0.25
			kr = 0.25
			ll = -0.12
			lr = -0.12
			brow = -0.5
			face = "suspicious"
			ar = Vector2(-1.4, 0.55)
			er = 2.1
			al = Vector2(0.25, 0.3)
			el = 0.5
		"notice":
			# "YOU!" A lunge, and one finger as straight as a signpost
			var stab := exp(-maxf(0.0, pose_time - TAKE_TIME) * 5.0) * sin(maxf(0.0, pose_time - TAKE_TIME) * 26.0)
			turn = 1.05
			ar = Vector2(-1.8 + 0.12 * stab, 0.0)
			er = 0.05 + shake * 0.03
			al = Vector2(0.95, 0.55)
			el = 1.5
			bend = 0.22
			twist = 0.35 * facing
			nod = -0.12
			ll = -0.55
			lr = 0.45
			kl = 0.6
			lift = 0.0
			hip.z = 0.04
			snap = 25.0
			look = -0.8 * facing
			face = "shout"
			brow = -1.0
		"check":
			# Nose first: high, low, and once more to be sure
			var peek := sin(clock * 2.6)
			bend = 0.72 + 0.14 * peek
			nod = -0.3 - 0.12 * peek
			ll = -0.3
			lr = -0.3
			kl = 0.5
			kr = 0.5
			hip = Vector3(0.03 * sin(clock * 1.7), -0.03 - 0.03 * peek, -0.05)
			ar = Vector2(-1.3 + 0.25 * peek, 0.1)
			er = 0.5
			al = Vector2(0.45, 0.35)
			el = 1.0
			look = sin(clock * 3.3) * 0.35
			tilt = 0.12 * sin(clock * 1.7)
			aim = Vector2(0.0, -0.4)
			brow = -0.4
			face = "suspicious"
		"gloat":
			# Fists on hips and a laugh from the belly, then a little jig
			turn = 0.35
			talking = 0.1
			face = "smug"
			if fmod(pose_time, 3.0) < 1.5:
				var ha := sin(clock * 20.0)
				al = Vector2(0.3, 0.85)
				ar = Vector2(0.3, 0.85)
				el = 0.3
				er = 0.3
				inward = 1.7
				across = 1.7
				bend = -0.34 + ha * 0.05
				nod = -0.22 + ha * 0.05
				hip = Vector3(0, -0.02 + ha * 0.012, 0.05)
				apart = 0.05
				face = "laugh"
				talking = 0.0
			else:
				var beat := pose_time * 9.5
				var side := sin(beat)
				hip = Vector3(0.05 * side, -0.05 * absf(side), 0)
				hips = Vector3(0, 0.25 * side, 0.2 * side)
				sway = -0.3 * side
				tilt = 0.15 * side
				bend = -0.1
				kl = 0.35
				kr = 0.35
				ll = -0.17 - 0.45 * maxf(0.0, -side - 0.3)
				lr = -0.17 - 0.45 * maxf(0.0, side - 0.3)
				kl += 0.8 * maxf(0.0, -side - 0.3)
				kr += 0.8 * maxf(0.0, side - 0.3)
				al = Vector2(-0.15 + 0.5 * side, 0.5)
				ar = Vector2(-0.15 - 0.5 * side, 0.5)
				el = 1.35
				er = 1.35
				snap = 22.0
		"cheer":
			# Down... and up, all of him, and down again
			var c := fmod(pose_time, 0.78) / 0.78
			turn = 0.2
			face = "joy"
			brow = 0.7
			snap = 26.0
			if c < 0.34:
				var dip := sin(c / 0.34 * PI)
				kl = 0.2 + 1.0 * dip
				kr = kl
				ll = -0.1 - 0.5 * dip
				lr = ll
				bend = 0.1 + 0.3 * dip
				al = Vector2(-0.6 + 1.0 * dip, 0.35)
				ar = al
				el = 0.9
				er = 0.9
				nod = -0.2 * dip
				squash = Vector3(1.0 + 0.07 * dip, 1.0 - 0.1 * dip, 1.0 + 0.07 * dip)
			else:
				var u := (c - 0.34) / 0.66
				var up := 4.0 * u * (1.0 - u)
				var odd := int(pose_time / 0.78) % 2 == 0
				lift = 0.34 * up
				al = Vector2(-2.7, 0.35)
				ar = Vector2(-2.7, 0.35)
				el = 0.2
				er = 0.2
				bend = -0.12
				# Heels up behind, one a little more than the other
				kl = (1.5 if odd else 0.7) * up
				kr = (0.7 if odd else 1.5) * up
				ll = -0.1
				lr = -0.1
				roll = (0.1 if odd else -0.1) * up
				squash = Vector3(1.0 - 0.04 * up, 1.0 + 0.06 * up, 1.0 - 0.04 * up)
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
			# Both hands are staying, the rest of him wants to leave
			var pull := heave(pose_time)
			var hard := maxf(0.0, pull)
			turn = 0.85
			al = Vector2(-1.15 - 0.35 * hard, 0.2)
			ar = Vector2(-1.15 - 0.35 * hard, 0.2)
			el = 0.9 - 0.8 * pull
			er = 0.9 - 0.8 * pull
			bend = 0.15 - 0.55 * pull
			hip = Vector3(0, -0.07 * hard, -0.1 * pull)
			nod = -0.3 * hard
			look = -0.35 * facing + shake * 0.06 * hard
			ll = -0.45
			lr = -0.15
			kl = 0.4
			kr = 0.55
			if fmod(pose_time, 3.0) > 1.75 and pull > 0.5:
				# With a foot against it, then
				ll = -1.35
				kl = 0.5
			squash = Vector3(1.0 - hard * 0.06, 1.0 + hard * 0.09, 1.0)
			snap = 22.0
			face = "strain" if pull > 0.35 else "wide"
			brow = -1.0
		"stuck_sit":
			var pull := heave(pose_time)
			var hard := maxf(0.0, pull)
			grounded = false
			lift = -0.13 + drop + pull * 0.17
			ll = -1.3 + pull * 0.6
			lr = -1.3 + pull * 0.6
			kl = 1.15 - pull * 0.3
			kr = 1.15 - pull * 0.3
			lean = pull * 0.12
			bend = 0.05 + pull * 0.6
			al = Vector2(0.45 + 0.25 * hard, 0.3)
			ar = Vector2(0.45 + 0.25 * hard, 0.3)
			el = 0.6 - 0.5 * hard
			er = 0.6 - 0.5 * hard
			roll = shake * 0.025 * hard
			nod = -0.45 * hard
			turn = 0.4
			look = shake * 0.06 * hard
			squash = Vector3(1.0 - pull * 0.1, 1.0 + pull * 0.17, 1.0 - pull * 0.05)
			snap = 22.0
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
			# Flat against it, and slowly, squeakily, down
			var slid := smoothstep(0.35, 2.6, pose_time)
			var smack := exp(-pose_time * 9.0) * cos(pose_time * 38.0)
			al = Vector2(-2.0 + 0.5 * slid, 0.9)
			ar = Vector2(-2.3 + 0.5 * slid, 0.7)
			el = 0.9
			er = 0.7
			squash = Vector3(1.18 + 0.12 * smack, 1.03 - 0.06 * slid, 0.5 - 0.15 * smack)
			hip.y = -0.17 * slid
			roll = 0.05 * sin(slid * 14.0)
			tilt = 0.3 * slid
			look = 0.5
			turn = PI / 2 - 0.35
			snap = 30.0
			face = "wide" if pose_time < 1.6 else "deadpan"
			brow = 1.0
		"nip":
			# Leaping about with both hands on the damage, looking over his
			# shoulder at what has got hold of him
			var c := fmod(pose_time, 0.42) / 0.42
			var hop := 4.0 * c * (1.0 - c)
			var odd := int(pose_time / 0.42) % 2 == 0
			al = Vector2(0.8 + shake * 0.08, 0.3)
			ar = Vector2(0.8 - shake * 0.08, 0.3)
			el = 0.4
			er = 0.4
			bend = 0.18 - 0.35 * hop
			hip = Vector3(0, 0, 0.09)
			lift = hop * 0.3
			ll = (-0.9 if odd else 0.1) * hop
			lr = (0.1 if odd else -0.9) * hop
			kl = 1.1 * hop
			kr = 1.1 * hop
			roll = (0.14 if odd else -0.14) * hop
			turn = 1.95 + sin(clock * 5.0) * 0.25
			twist = -0.6 * facing
			look = -0.95 * facing
			nod = 0.1
			squash = Vector3(1.0, 0.94 + 0.12 * hop, 1.0)
			face = "scream"
			brow = 1.0
			snap = 28.0
		"freeze":
			# Hugging himself, from one foot to the other
			var side := sin(clock * 7.0)
			ar = Vector2(-0.75 + shake * 0.05, 0.1)
			al = Vector2(-0.75 - shake * 0.05, 0.1)
			er = 1.8
			el = 1.8
			inward = 0.9
			across = 0.9
			bend = 0.26
			hip = Vector3(0.035 * side + shake * 0.006, -0.035, 0)
			hips = Vector3(0, shake * 0.03, 0.08 * side)
			sway = -0.1 * side + sin(clock * 31.0) * 0.03
			roll = shake * 0.02
			nod = shake * 0.03
			apart = -0.02
			ll = -0.2 - 0.5 * maxf(0.0, -side - 0.25)
			lr = -0.2 - 0.5 * maxf(0.0, side - 0.25)
			kl = 0.4 + 1.1 * maxf(0.0, -side - 0.25)
			kr = 0.4 + 1.1 * maxf(0.0, side - 0.25)
			turn = 0.3
			face = "scream" if shake > 0.0 else "wide"
			brow = 1.0
			snap = 40.0
		"feathers":
			# If it looks like a chicken and walks like a chicken...
			var flap := sin(clock * 15.0)
			var strut := sin(clock * 7.0)
			var peck := pow(maxf(0.0, sin(clock * 7.0 + 0.8)), 3.0)
			al = Vector2(0.35, 0.95 + flap * 0.5)
			ar = Vector2(0.35, 0.95 + flap * 0.5)
			el = 1.5
			er = 1.5
			bend = 0.42
			hip = Vector3(0.03 * strut, -0.05, -0.08)
			hips.z = 0.1 * strut
			sway = -0.1 * strut
			nod = -0.35 + 0.5 * peck
			lift = maxf(0.0, flap) * 0.07 if fmod(clock, 2.0) < 0.9 else 0.0
			ll = -0.2 - 0.8 * maxf(0.0, -strut)
			lr = -0.2 - 0.8 * maxf(0.0, strut)
			kl = 0.4 + 1.2 * maxf(0.0, -strut)
			kr = 0.4 + 1.2 * maxf(0.0, strut)
			turn = 0.6
			look = 0.3 * signf(sin(clock * 3.5))
			face = "scream" if fmod(clock, 2.0) < 0.9 else "wide"
			brow = 1.0
			snap = 26.0
		"net":
			# Going nowhere, in every direction
			var side := sin(clock * 6.0)
			al = Vector2(-1.1 + sin(clock * 11.0) * 0.5, 0.35)
			ar = Vector2(-1.1 - sin(clock * 11.0) * 0.5, 0.35)
			el = 1.3
			er = 1.3
			hip = Vector3(0.06 * side, -0.03, 0)
			hips = Vector3(0, 0.3 * side, 0.12 * side)
			sway = 0.22 * side
			roll = sin(clock * 5.0) * 0.08
			bend = 0.2 + 0.12 * sin(clock * 4.3)
			ll = -0.55 * maxf(0.0, -side - 0.2)
			lr = -0.55 * maxf(0.0, side - 0.2)
			kl = 1.1 * maxf(0.0, -side - 0.2)
			kr = 1.1 * maxf(0.0, side - 0.2)
			look = sin(clock * 7.0) * 0.5
			turn = 0.3 + sin(clock * 2.5) * 0.5
			face = "scream"
			brow = -1.0
		"dunk":
			# Head first into the clean sheets; the slippers wave goodbye
			var kick := sin(clock * 19.0)
			var calm := smoothstep(1.6, 2.6, pose_time)
			grounded = false
			lean = PI - 0.12 + 0.05 * kick * (1.0 - calm)
			lift = 2.12 - 0.06 * absf(sin(clock * 7.0)) * (1.0 - calm)
			ll = -0.3 + 0.55 * kick * (1.0 - calm)
			lr = -0.3 - 0.55 * kick * (1.0 - calm)
			kl = 0.5 + 0.5 * maxf(0.0, kick) + 0.5 * calm
			kr = 0.5 + 0.5 * maxf(0.0, -kick) + 0.2 * calm
			al = Vector2(-0.3, 0.5)
			ar = Vector2(-0.3, 0.5)
			bend = -0.15
			turn = 0.35
			shift = -0.1
			snap = 30.0
			face = "scream"
		"cake":
			# In up to the shoulders, and only the legs have an opinion
			var out := smoothstep(1.35, 1.6, pose_time)
			if out < 0.5:
				var kick := sin(clock * 24.0)
				bend = 1.35
				nod = 0.45
				lean = 0.25
				hip.z = -0.12
				shift = -0.5
				al = Vector2(-0.4 + 0.5 * kick, 1.0)
				ar = Vector2(-0.4 - 0.5 * kick, 1.0)
				el = 0.6
				er = 0.6
				ll = 0.5 * maxf(0.0, kick)
				lr = 0.5 * maxf(0.0, -kick)
				kl = 1.2 * maxf(0.0, kick)
				kr = 1.2 * maxf(0.0, -kick)
				turn = 2.3
				snap = 30.0
				face = "scream"
			elif pose_time < 2.5:
				al = Vector2(0.0, 0.45)
				ar = Vector2(0.0, 0.45)
				turn = 0.1
				look = 0.0
				face = "deadpan"
			else:
				# Well. It IS cake.
				var lick := sin(clock * 9.0)
				ar = Vector2(-0.9, 0.12)
				er = 2.0 + 0.12 * lick
				inward = 0.7
				al = Vector2(-0.1, 0.4)
				el = 0.5
				nod = 0.04 * lick
				tilt = 0.1
				turn = 0.3
				face = "smug"
				talking = 0.1 if lick > 0.0 else 0.0
				brow = 0.8
		"blue", "puff", "kelp", "soot", "glow", "soup":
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
		"hosed":
			# Head on into it, then what is left of the hairdo
			if pose_time < 1.15:
				var gust := sin(clock * 31.0)
				grounded = false
				lean = -0.34 + 0.04 * gust
				lift = 0.03
				al = Vector2(-1.55 + 0.25 * gust, 0.75)
				ar = Vector2(-1.45 - 0.25 * gust, 0.75)
				el = 1.0
				er = 1.0
				ll = 0.32
				lr = -0.3
				kr = 0.2
				bend = -0.12
				nod = -0.2
				tilt = 0.18 * gust
				squash = Vector3(1.0, 1.03, 0.93)
				turn = 2.35
				snap = 30.0
				face = "scream"
				brow = 1.0
			elif pose_time < 2.3:
				# Dripping
				al = Vector2(0.0, 0.62)
				ar = Vector2(0.0, 0.62)
				el = 0.15
				er = 0.15
				bend = 0.12
				nod = 0.12
				look = 0.0
				turn = 0.15
				face = "deadpan" if pose_time < 1.9 else "shut"
				brow = 0.4
			else:
				# Shakes it out like a dog, starting at the top
				var wring := sin(clock * 27.0)
				tilt = 0.3 * wring
				twist = 0.4 * sin(clock * 27.0 - 0.8)
				hips.y = 0.25 * sin(clock * 27.0 - 1.6)
				al = Vector2(0.1, 0.75 + 0.2 * wring)
				ar = Vector2(0.1, 0.75 - 0.2 * wring)
				bend = 0.15
				look = 0.35 * wring
				turn = 0.2
				snap = 34.0
				face = "shut"
				brow = -0.6
		"mud":
			# One wipe of the eyes, two of the tongue
			if pose_time < 1.4:
				al = Vector2(0.0, 0.7)
				ar = Vector2(0.0, 0.7)
				look = 0.0
				turn = 0.12
				face = "deadpan"
			elif pose_time < 2.6:
				var wipe := smoothstep(1.4, 1.8, pose_time)
				al = Vector2(-1.25, 0.35)
				ar = Vector2(-1.25, 0.35)
				el = 2.1
				er = 2.1
				inward = lerpf(0.75, 0.2, wipe)
				across = inward
				nod = 0.15
				look = 0.0
				turn = 0.15
				face = "shut" if pose_time < 2.1 else "wide"
				brow = 1.0
			else:
				var spit := sin(clock * 8.0)
				bend = 0.35 + 0.12 * maxf(0.0, spit)
				nod = 0.1 + 0.2 * maxf(0.0, spit)
				al = Vector2(-0.35, 0.8 + 0.12 * spit)
				ar = Vector2(-0.35, 0.8 - 0.12 * spit)
				el = 0.8
				er = 0.8
				look = 0.4 * signf(sin(clock * 4.0))
				turn = 0.35
				snap = 22.0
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
			# It is a very small one, and it is not coming off
			var pull := heave(pose_time)
			var hard := maxf(0.0, pull)
			ar = Vector2(-1.0 - 0.3 * hard, 0.1)
			er = 1.0 - 0.7 * pull
			al = Vector2(-0.9 - 0.2 * hard, 0.0)
			el = 1.35 - 0.3 * hard
			across = 0.45
			inward = 0.35
			twist = 0.45 * pull
			bend = 0.1 - 0.35 * pull
			hip = Vector3(0.05 * pull, -0.05 * hard, -0.06 * pull)
			kl = 0.4
			kr = 0.4
			ll = -0.2
			lr = -0.2
			apart = 0.05
			roll = shake * 0.02 * hard
			look = 0.1 + sin(clock * 5.0) * 0.15
			turn = 0.5
			snap = 22.0
			face = "strain" if pull > 0.35 else "scream"
			brow = -1.0
		"jog":
			# As slow as the belt will go
			gait = gaits.jog
			look = 0.0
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
			# A dip, a drive, a wobble at the top, and down. Slowly.
			var c := fmod(clock, 4.2) / 4.2
			var up := smoothstep(0.2, 0.36, c) * (1.0 - smoothstep(0.7, 0.92, c))
			var dip := sin(clampf(c / 0.2, 0.0, 1.0) * PI) + 0.35 * sin(clampf((c - 0.88) / 0.12, 0.0, 1.0) * PI)
			al = Vector2(-0.9 - up * 1.75, 0.55 - up * 0.2)
			ar = al
			el = 1.95 - up * 1.65
			er = el
			bend = -0.06 - 0.06 * up
			apart = 0.08
			ll = -0.1 - 0.4 * dip
			lr = ll
			kl = 0.15 + 0.8 * dip
			kr = kl
			look = 0.0
			nod = -0.1 - 0.12 * up
			turn = 0.3
			roll = shake * 0.006 * up
			sway = 0.05 * sin(clock * 5.0) * up
			hip.x = 0.02 * sin(clock * 5.0) * up
			face = "strain" if dip > 0.3 or (up > 0.05 and up < 0.95) else "shout" if up > 0.9 and c < 0.45 else "calm"
			brow = -1.0
		"aerobics":
			# And stretch, and side, and knees up
			var beat := clock * 4.4
			var move := int(clock / 3.2) % 3
			var side := sin(beat)
			hip = Vector3(0.045 * side, -0.02 - 0.02 * cos(beat * 2.0), 0)
			hips.z = 0.12 * side
			if move == 0:
				# Over to one side, over to the other, a heel up each time
				al = Vector2(-2.6, 0.45 + side * 0.4)
				ar = Vector2(-2.6, 0.45 - side * 0.4)
				sway = -side * 0.4
				el = 0.25
				er = 0.25
				ll = -0.25 * maxf(0.0, -side - 0.3)
				lr = -0.25 * maxf(0.0, side - 0.3)
				kl = 1.3 * maxf(0.0, -side - 0.3)
				kr = 1.3 * maxf(0.0, side - 0.3)
			elif move == 1:
				ll = -1.3 * maxf(0.0, -side)
				lr = -1.3 * maxf(0.0, side)
				kl = 1.45 * maxf(0.0, -side)
				kr = 1.45 * maxf(0.0, side)
				al = Vector2(-0.8 + side * 0.65, 0.2)
				ar = Vector2(-0.8 - side * 0.65, 0.2)
				el = 1.5
				er = 1.5
				hips.y = 0.2 * side
				twist = -0.4 * side
				sway = -0.1 * side
			else:
				al = Vector2(-0.2, 1.5)
				ar = Vector2(-0.2, 1.5)
				el = 0.3 + 1.5 * maxf(0.0, side)
				er = 0.3 + 1.5 * maxf(0.0, -side)
				kl = 0.2 + 0.5 * maxf(0.0, side)
				kr = 0.2 + 0.5 * maxf(0.0, -side)
				ll = -kl * 0.5
				lr = -kr * 0.5
				apart = 0.06
				sway = -0.12 * side
				look = 0.45 * side
			look += 0.1
			turn = 0.35
			brow = 0.6
			talking = 0.1 if fmod(clock, 3.2) > 2.4 else 0.0
		"slip":
			# Both feet from under him, a thump, a bounce, and flat out
			var fall := minf(1.0, pose_time / 0.38)
			var after := maxf(0.0, pose_time - 0.38)
			grounded = false
			lean = -PI / 2 * fall * fall * (3.0 - 2.0 * fall)
			lift = 0.2 * fall + sin(fall * PI) * 0.55 + 0.16 * absf(sin(after * 9.0)) * exp(-after * 5.0)
			shift = 0.5 * fall
			var kick := exp(-after * 1.6)
			ll = -0.25 - 1.0 * kick + sin(clock * 14.0) * 0.4 * kick
			lr = -0.15 - 1.0 * kick - sin(clock * 14.0) * 0.4 * kick
			kl = 0.3 + 0.5 * kick
			kr = 0.2 + 0.5 * kick
			al = Vector2(-0.5 * kick - 0.15, 1.3)
			ar = Vector2(-0.5 * kick - 0.15, 1.3)
			el = 0.5
			er = 0.3
			nod = 0.4
			squash = Vector3(1.0, 1.0, 1.0 - 0.25 * exp(-after * 9.0) * minf(1.0, after * 40.0))
			snap = 40.0
			face = "scream"
			brow = 1.0
			if after > 0.8:
				# Counting the stars
				face = "wide" if fmod(after, 1.2) < 0.9 else "shut"
				aim = Vector2(sin(clock * 6.0), cos(clock * 6.0)) * 0.45
				tilt = 0.2 * sin(clock * 3.0)
				nod = 0.25
		"itch":
			# Hopping about, scratching everywhere at once
			var s := sin(clock * 22.0) * 0.25
			var swap := sin(clock * 3.0) > 0.0
			var side := sin(clock * 9.0)
			ar = Vector2(-0.5 + s, 0.25) if swap else Vector2(-1.5, 0.7)
			er = 1.7 - s if swap else 2.2 + s
			al = Vector2(-1.5, 0.7) if swap else Vector2(-0.5 - s, 0.25)
			el = 2.2 + s if swap else 1.7 + s
			inward = 0.7
			hip = Vector3(0.05 * side, -0.03, 0)
			hips = Vector3(0, 0.35 * side, 0.2 * side)
			sway = -0.22 * side
			bend = 0.12 + sin(clock * 6.0) * 0.16
			ll = -1.0 * maxf(0.0, -side - 0.1)
			lr = -1.0 * maxf(0.0, side - 0.1)
			kl = 0.2 + 1.5 * maxf(0.0, -side - 0.1)
			kr = 0.2 + 1.5 * maxf(0.0, side - 0.1)
			turn = 0.35 + sin(clock * 3.0) * 0.5
			look = s
			tilt = 0.15 * side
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
			# One finger, going like a metronome, and a foot that agrees
			var word := absf(sin(clock * 4.0))
			bend = 0.1 + 0.14 * word
			ar = Vector2(-1.05, 0.45)
			er = 1.25
			inward = 0.1 + 0.45 * sin(clock * 11.0)
			al = Vector2(0.1, 0.3)
			el = 0.7
			hip = Vector3(0.03, -0.01 - 0.015 * word, 0.02)
			hips.z = 0.07
			sway = -0.07
			nod = -0.05 + 0.12 * word
			tilt = 0.06 * sin(clock * 4.0)
			if fmod(clock, 1.57) < 0.4:
				lr = -0.55
				kr = 0.8
			look = 0.0
			brow = -1.0
			face = "cross"
			talking = 0.1
		"sheepish":
			# Hands clasped, one toe drawing circles, best behaviour.
			var side := sin(clock * 2.2)
			ar = Vector2(-0.4, 0.12)
			al = Vector2(-0.4, 0.12)
			er = 0.85
			el = 0.85
			inward = 0.75
			across = 0.75
			bend = 0.14
			nod = 0.16 + sin(clock * 5.0) * 0.06
			hip = Vector3(0.05, -0.015, 0)
			hips = Vector3(0, 0.18 * side, 0.1)
			twist = -0.1 * side
			sway = -0.12
			tilt = 0.16
			lr = 0.05 + 0.1 * side
			kr = 0.3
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
	if pose in SEATS and last_pose != "" and last_pose not in SEATS and not last_pose.begins_with("stuck"):
		# Getting on: down with the behind, a hop, a plop, and comfortable.
		var t := pose_time / SEAT_TIME
		if t < 0.36:
			grounded = true
			lift = 0.0
			lean = 0.0
			shift = 0.0
			ll = -0.75
			lr = -0.75
			kl = 1.3
			kr = 1.3
			bend = 0.5
			nod = -0.25
			al = Vector2(0.85, 0.25)
			ar = Vector2(0.85, 0.25)
			el = 0.3
			er = 0.3
			inward = 0.0
			face = "calm"
			snap = 20.0
		elif t < 0.8:
			var u := (t - 0.36) / 0.44
			if pose == "sleep":
				# Sits on the edge first
				lift = -0.1 + drop
				lean = 0.0
				shift = 0.0
				ll = -1.3
				lr = -1.3
				kl = 1.0
				kr = 1.0
			lift += 0.13 * sin(u * PI)
			ll -= 0.15
			lr -= 0.15
			bend = 0.25
			al = Vector2(-0.3, 1.0)
			ar = Vector2(-0.3, 1.0)
			el = 0.5
			er = 0.5
			inward = 0.0
			snap = 24.0
		elif t < 1.15:
			squash = Vector3(1.1, 0.86, 1.1)
			if pose == "sleep":
				lift = -0.1 + drop
				lean = 0.0
				shift = 0.0
				ll = -1.3
				lr = -1.3
				kl = 1.0
				kr = 1.0
			bend = 0.18
			nod = 0.2
			face = "shut"
			snap = 24.0
		elif pose == "sleep" and t < 2.6:
			# And over he goes, legs last
			var u := smoothstep(1.15, 2.2, t)
			lean *= u
			lift = lerpf(-0.1 + drop, lift, u) - 0.2 * sin(u * PI)
			shift *= u
			ll = lerpf(-1.3, lerpf(-0.5, 0.3, smoothstep(1.9, 2.6, t)), u)
			lr = ll
			kl = 0.9 * (1.0 - smoothstep(1.9, 2.5, t))
			kr = kl
	elif grounded and (last_pose in SEATS or last_pose in ["slip", "tumble"]) and pose_time < 0.4 and pose not in TAKES:
		# Getting off: rock forward, push, and up.
		var t := pose_time / 0.4
		bend += 0.6 * sin(t * PI)
		nod -= 0.25 * sin(t * PI)
		if t < 0.6 and gait.is_empty():
			al = Vector2(0.6, 0.35)
			ar = al
			el = 0.3
			er = 0.3
			inward = 0.0
			lift = 0.1 * sin(t / 0.6 * PI)
			if last_pose == "sleep":
				lift = 0.75 * (1.0 - smoothstep(0.1, 0.6, t))
				lean = -PI / 2 * (1.0 - smoothstep(0.0, 0.5, t))
			elif last_pose == "slip":
				lift = 0.25 * (1.0 - smoothstep(0.1, 0.6, t))
				lean = -PI / 2 * (1.0 - smoothstep(0.0, 0.6, t))
				kl = 1.2
				kr = 1.2
				ll = -0.7
				lr = -0.7
	if pose in TAKES and pose_time < TAKE_TIME:
		# Shrink down with eyes like saucers, then shoot up.
		var up := pose_time > TAKE_TIME * 0.45
		squash = Vector3(0.88, 1.16, 0.88) if up else Vector3(1.14, 0.8, 1.14)
		look = 0.0
		face = "scream" if up else "deadpan"
		brow = 1.0
		aim = Vector2.ZERO
		snap = 30.0
	if tray:
		tray.visible = pose in ["walk", "idle", "tray", "scold"]
	if tray and tray.visible:
		# The arm belongs to the tray, not to him
		ar = Vector2(-0.75, 0.42)
		er = 1.75
		inward = -0.35
	if pizza and pizza.visible:
		ar = Vector2(-0.45, 0.12)
		al = Vector2(-0.45, 0.12)
		er = 1.15
		el = 1.15
	# Setting off, he leans into it; pulling up, he leans back.
	var pace := 0.0
	if delta > 0.0:
		pace = Vector2(moved.x, moved.y).length() / delta
	rush.x = lerpf(rush.x, pace, minf(1.0, delta * 14.0))
	rush.y = lerpf(rush.y, pace, minf(1.0, delta * 5.0))
	# Eyes first, then the head, then the shoulders, then the rest of him.
	var heading := angle_difference(rotation.y, turn * facing if pose != "climb" else PI)
	if absf(heading) > 0.9 and blink > 0.15 and face == "calm":
		blink = 0.0
	if grounded:
		look += clampf(heading, -1.0, 1.0) * 0.45
		twist += clampf(heading, -1.0, 1.0) * 0.2
		bend += clampf((rush.x - rush.y) * 0.13, -0.26, 0.24)
	if not gait.is_empty():
		turn = gait.turn
		feet.walk(gait, position, rotation.y, facing, delta)
		var w := feet.phase * TAU
		var fore := cos(w) # 1 when the left foot lands ahead, -1 for the right
		var onto := cos(w - PI * float(gait.down)) # over the left foot, over the right
		var bob := cos(2.0 * w - 2.0 * TAU * float(gait.low))
		hip = Vector3(gait.sway * onto, -gait.bob * (bob + 0.8), 0)
		hips = Vector3(0, -gait.yaw * fore, gait.roll * onto)
		twist += gait.yaw * 1.8 * fore - 0.1 * facing
		sway += (-gait.roll - gait.lean) * onto
		tilt += gait.lean * 0.6 * onto
		look += -gait.yaw * 0.8 * fore
		bend += gait.bend - 0.02 * bob
		nod += gait.nod * cos(2.0 * w - 2.0 * TAU * float(gait.low) - 0.9)
		al = Vector2(gait.hang + 0.05 + gait.arms * fore, gait.open)
		ar = Vector2(gait.hang + 0.05 - gait.arms * fore, gait.open)
		el = gait.elbow + gait.pump * (0.4 - cos(w - 0.6))
		er = gait.elbow + gait.pump * (0.4 + cos(w - 0.6))
		if tray and tray.visible:
			ar = Vector2(-0.75, 0.42)
			er = 1.75
		if pizza and pizza.visible:
			al = Vector2(-0.45, 0.12)
			ar = al
			el = 1.15
			er = 1.15
			twist = -0.2 * facing
			sway *= 0.4
		snap = maxf(snap, 20.0)
	var goals: Array = []
	if grounded and gait.is_empty():
		# The hips go just low enough for the straighter leg to reach the floor.
		var tall := [thigh * cos(ll) + shin * cos(ll + kl), thigh * cos(lr) + shin * cos(lr + kr)]
		var reach := maxf(tall[0], tall[1])
		for i in 2:
			var leg: Array = [[ll, kl], [lr, kr]][i]
			var up: float = reach - tall[i]
			goals.append(Vector3([1.0, -1.0][i] * (leg_out() + apart), maxf(0.0, lift) + (up if up > 0.06 else 0.0), -thigh * sin(leg[0]) - shin * sin(leg[0] + leg[1])))
		lift += reach - thigh - shin

	var k := minf(1.0, delta * snap)
	_swing("hips", hips, snap, delta)
	_sway_hips(hip, snap, delta)
	_swing("arm.L", Vector3(al.x, 0, al.y), snap, delta)
	_swing("arm.R", Vector3(ar.x, 0, -ar.y), snap, delta)
	_swing("fore.L", Vector3(-el, 0, -across), snap, delta)
	_swing("fore.R", Vector3(-er, 0, inward), snap, delta)
	_swing("chest", Vector3(bend, twist, sway), snap, delta)
	_swing("head", Vector3(nod - bend * 0.5, look, tilt), snap, delta)
	_curl(face, k)
	if face == "calm" and temper > 0.35 and pose != "sleep":
		face = "cross"
	if aim == Vector2.INF and not gait.is_empty():
		# On the move they look where they are going, not at the audience.
		aim = Vector2(0.12 * facing, -0.04)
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
	blob.visible = pose not in ["climb", "slide", "tumble", "sleep", "sit", "fish", "stuck_sit", "shower", "steam", "flat", "drive"]
	blob.scale = Vector3.ONE * clampf(1.0 - body.position.y, 0.6, 1.1)
	if pose == "tumble":
		body.rotation.x = -pose_time * 16.0
		var up := Vector3(0, cos(body.rotation.x), sin(body.rotation.x))
		body.position = Vector3(0, 0.75, 0) - up * 0.75
		perch = body.position
		hold = 0.0
		_dangle(ll, lr, kl, kr, k)
		_jiggle(delta)
		return
	body.rotation.x = lerp_angle(body.rotation.x, lean, k)
	body.rotation.z = lerpf(body.rotation.z, roll, k)
	perch = perch.lerp(Vector3(0, lift, shift), k)
	body.position = perch + Vector3(0, sink, 0)
	if grounded and gait.is_empty():
		feet.stand(goals, position, rotation.y, delta, 1.0 if snap < 20.0 else 1.7)
	hold = move_toward(hold, 1.0 if grounded else 0.0, delta * 9.0)
	_dangle(ll, lr, kl, kr, k)
	_plant(delta)
	if pose == "press":
		_hold_barbell()
	if tray and tray.visible:
		# Level, on the flat of the hand, however the arm swings
		var palm := skeleton.find_bone("tips.R") if skeleton.find_bone("tips.R") >= 0 else skeleton.find_bone("grip.R")
		tray.position = to_local(skeleton.to_global(skeleton.get_bone_global_pose(palm).origin)) + Vector3(0, 0.07, 0)
		tray.rotation = Vector3(0.03 * sin(clock * 5.0), 0, 0.03 * sin(clock * 3.7))
	_jiggle(delta)


## How far each hip is from the middle.
func leg_out() -> float:
	return skeleton.get_bone_rest(skeleton.find_bone("leg.L")).origin.x


## The hips are heavy: they arrive a little late and settle.
func _sway_hips(goal: Vector3, snap: float, delta: float) -> void:
	var pull := snap * 1.4
	var steps := maxi(1, ceili(delta * 120.0))
	var dt := minf(delta, 0.1) / steps
	for i in steps:
		pelvis_speed += ((goal - pelvis) * pull * pull - pelvis_speed * 1.4 * pull) * dt
		pelvis += pelvis_speed * dt
	_shift("hips", pelvis)


## Legs that carry no weight just hang the way the pose says.
func _dangle(ll: float, lr: float, kl: float, kr: float, k: float) -> void:
	_ease("leg.L", Vector3(ll, 0, 0.03), k)
	_ease("leg.R", Vector3(lr, 0, -0.03), k)
	_ease("shin.L", Vector3(kl, 0, 0), k)
	_ease("shin.R", Vector3(kr, 0, 0), k)
	_ease("foot.L", Vector3(-(ll + kl) * 0.3, 0, 0), k)
	_ease("foot.R", Vector3(-(lr + kr) * 0.3, 0, 0), k)


## Bends the legs so that each foot is where the footwork wants it, and lowers
## the body if a leg would be too short for that.
func _plant(delta: float) -> void:
	var middle := skeleton.find_bone("hips")
	if hold <= 0.0:
		# Remember where the feet hang, to start from there on landing.
		var stage := transform * body.transform * rig
		for foot in feet.feet:
			var at := stage * skeleton.get_bone_global_pose(skeleton.find_bone("foot" + (".L" if foot.side > 0.0 else ".R"))).origin
			foot.at = at - Vector3(0, ankle_height * SIZE, 0)
			foot.yaw = rotation.y
			foot.air = 0.0
			foot.pitch = 0.0
			foot.step = 1.0
			foot.down = true
		feet.last = position
		feet.walking = false
		sink = lerpf(sink, 0.0, minf(1.0, delta * 10.0))
		return
	var frame := transform * body.transform * rig * skeleton.get_bone_global_pose(middle)
	var need := INF # how much higher the hips could be
	var longest := (thigh + shin) * Footwork.LONGEST * SIZE
	for foot in feet.feet:
		if foot.down:
			var at := feet.ankle(foot, ankle_height).origin
			var joint: Vector3 = frame * skeleton.get_bone_rest(skeleton.find_bone("leg" + (".L" if foot.side > 0.0 else ".R"))).origin
			var flat := Vector2(at.x - joint.x, at.z - joint.z).length()
			need = minf(need, at.y + sqrt(maxf(0.0, longest * longest - flat * flat)) - joint.y)
	var goal := clampf(sink + need / SIZE, -0.22, 0.0) if need < INF else 0.0
	var fresh := goal if goal < sink else lerpf(sink, goal, minf(1.0, delta * 9.0))
	body.position.y += fresh - sink
	sink = fresh
	frame = (transform * body.transform * rig * skeleton.get_bone_global_pose(middle)).affine_inverse()
	for foot in feet.feet:
		var end := ".L" if foot.side > 0.0 else ".R"
		var at := frame * feet.ankle(foot, ankle_height)
		var turns := Footwork.bend(at.origin - skeleton.get_bone_rest(skeleton.find_bone("leg" + end)).origin, thigh, shin)
		turns.append((turns[0] * turns[1]).inverse() * at.basis.get_rotation_quaternion())
		for i in 3:
			var bone := skeleton.find_bone(["leg", "shin", "foot"][i] + end)
			skeleton.set_bone_pose_rotation(bone, skeleton.get_bone_pose_rotation(bone).slerp(turns[i], hold))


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
		if (side < 0.0 and held.has(pose) and pose != "press") or pose in ["press", "climb", "slide", "stuck_curl"]:
			grip = 1.25
		elif pose == "notice" and side < 0.0:
			grip = 0.05
		elif tray and tray.visible and side < 0.0:
			grip = -0.05 # on the fingertips
		elif scope and scope.visible:
			grip = 1.1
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
	"joy": {"lid": -0.8, "set": true, "slant": 0.0, "bulge": 1.12, "gape": 0.62, "grin": 1.0},
	"laugh": {"lid": 1.1, "set": true, "slant": -0.3, "bulge": 1.0, "gape": 0.8, "grin": 0.5},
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
	grin = lerpf(grin, f.get("grin", 0.0), k)
	parts.mouth.set_blend_shape_value(0, grin)
	_ease_part("gape", Vector3(0.6 + 0.4 * minf(1.0, gape) + 0.6 * grin, maxf(0.05, gape), 1.0), 1.0)
	_shift("jaw", Vector3(0, -0.085 * gape, -0.012 * gape))
	for side: float in [1.0, -1.0]:
		var end := ".L" if side > 0.0 else ".R"
		# Behind a closed lid the eye draws back, or its white shows from aside.
		_ease_part("eye" + end, Vector3.ONE * bulge * (1.0 - 0.8 * smoothstep(0.9, 1.33, lids)), 1.0)
		_ease_part("lid" + end, Vector3.ONE * bulge, 1.0)
		skeleton.set_bone_pose_rotation(skeleton.find_bone("eye" + end), Quaternion.from_euler(Vector3(-gaze.y, gaze.x, 0)))
		skeleton.set_bone_pose_rotation(skeleton.find_bone("lid" + end), Quaternion.from_euler(Vector3(lids, 0, side * f.slant)))
		# One brow has a mind of its own.
		var up := brow * (0.03 if brow > 0.0 else 0.022)
		if face in ["smug", "deadpan", "suspicious"] and side < 0.0:
			up += 0.022
		var key := "brow" + end
		angles[key] = angles[key].lerp(Vector3(0, up, side * (f.slant * 1.1 - (0.35 * maxf(0.0, brow) if face not in ["joy", "laugh"] else 0.1))), k)
		_shift(key, Vector3(0, angles[key].y + (bulge - 1.0) * 0.03, 0))
		skeleton.set_bone_pose_rotation(skeleton.find_bone(key), Quaternion.from_euler(Vector3(0, 0, angles[key].z)))
	if skeleton.find_bone("tache") >= 0:
		_shift("tache", Vector3(0, 0.014 * minf(1.0, gape), 0))


## For figures made without hinged eyes and jaw.
func _show_plain_face(face: String, brow: float, speaking: bool, k: float) -> void:
	parts.shut.visible = face in ["shut", "yawn", "strain", "laugh"] or (face not in ["wide", "scream"] and blink < 0.0)
	parts.lids.visible = face not in ["wide", "scream", "shut", "yawn", "strain", "laugh"]
	parts.mouth.visible = face in ["shout", "scream", "yawn", "joy", "laugh"] or speaking
	angles.brow = angles.brow.lerp(Vector3(0, brow * (0.022 if brow > 0.0 else 0.012), 0), k)
	_shift("brow", angles.brow)


## The mouth as it is made, with a second shape to blend to: the corners up.
static func _smiling(mouth: Mesh) -> Mesh:
	if smiles.has(mouth):
		return smiles[mouth]
	var made := mouth.surface_get_arrays(0)
	var points: PackedVector3Array = made[Mesh.ARRAY_VERTEX]
	var box := mouth.get_aabb()
	for i in points.size():
		var aside := absf(points[i].x) / (box.size.x / 2.0)
		points[i] += Vector3(0, 0.55 * box.size.y * (aside * aside - 0.25), 0.1 * box.size.z * aside)
	var shape := []
	shape.resize(Mesh.ARRAY_MAX)
	shape[Mesh.ARRAY_VERTEX] = points
	shape[Mesh.ARRAY_NORMAL] = made[Mesh.ARRAY_NORMAL]
	shape[Mesh.ARRAY_TANGENT] = made[Mesh.ARRAY_TANGENT]
	var both := ArrayMesh.new()
	both.add_blend_shape("smile")
	both.blend_shape_mode = Mesh.BLEND_SHAPE_MODE_NORMALIZED
	var eight: int = mouth.surface_get_format(0) & Mesh.ARRAY_FLAG_USE_8_BONE_WEIGHTS
	both.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, made, [shape], {}, eight)
	smiles[mouth] = both
	return both


func _ease_part(joint: String, goal: Vector3, k: float) -> void:
	var i := skeleton.find_bone(joint)
	skeleton.set_bone_pose_scale(i, skeleton.get_bone_pose_scale(i).lerp(goal, k))


## Moves a joint away from where it rests.
func _shift(joint: String, by: Vector3) -> void:
	var i := skeleton.find_bone(joint)
	skeleton.set_bone_pose_position(i, skeleton.get_bone_rest(i).origin + by)
