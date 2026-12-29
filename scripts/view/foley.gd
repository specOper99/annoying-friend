class_name Foley
extends RefCounted
## Which sound goes with what happens. Hears the same events as the rest of the
## game and watches the same figures, but changes nothing about either.

const H := LevelData.FLOOR_HEIGHT

## What the floors are made of; wood where nothing is said.
const FLOORS := {
	"house": {"kitchen": "tile", "bathroom": "tile", "living": "carpet"},
	"cabin": {"washroom": "tile"},
	"camp": {"van": "carpet", "clearing": "grass"},
	"gym": {"lockers": "tile", "gymfloor": "carpet", "bar": "tile", "spa": "tile"},
	"train": {"galley": "tile", "diner": "carpet", "sleeper": "carpet", "washroom": "tile", "lounge": "carpet", "roof": "snow"},
	"safari": {"shed": "grass", "cookhouse": "tile", "tent": "carpet"},
}
## A trap going off: the thing itself, what Baz has to say, and when.
const REACT := {
	"burn": ["burn", "baz_hot", 0.5], "stuck": ["stuck", "baz_strain", 0.5], "splat": ["splat", "baz_yell", 0.2],
	"blue": ["spray", "baz_yell", 0.5], "puff": ["puff", "baz_cough", 0.5], "slip": ["skid", "baz_whoa", 0.0],
	"itch": ["itch", "baz_itch", 0.5], "nip": ["snap", "baz_yell", 0.45], "net": ["net", "baz_yell", 0.5],
	"freeze": ["freeze", "baz_brr", 0.4], "feathers": ["feathers", "baz_cough", 0.6], "kelp": ["slime", "baz_yell", 0.5],
	"soot": ["puff", "baz_cough", 0.5], "glow": ["glow", "baz_yell", 0.5], "smoothie": ["blend", "baz_yell", 0.8],
	"wobble": ["wobble", "baz_whoa", 0.15], "float": ["inflate", "baz_whoa", 0.6], "soup": ["soup", "baz_yell", 0.5],
	"cake": ["cake", "baz_strain", 0.6], "hosed": ["hose", "baz_brr", 0.5], "mud": ["mud", "baz_yell", 0.5],
}
const RIG := {
	"sticky": "rig_goo", "slimy": "rig_goo", "messy": "rig_powder", "powdery": "rig_powder", "foamy": "rig_powder", "itchy": "rig_powder",
	"spicy": "rig_powder", "colour": "rig_pour", "glowing": "rig_pour", "slip": "rig_rattle", "cold": "rig_rattle",
}
## What a trick to call Baz away sounds like.
const LURES := {
	"tv": "blare", "laptop": "order", "pipe": "moan", "kettle": "kettle", "icebell": "handbell", "howl": "howl",
	"bitebell": "shopbell", "recordbell": "shopbell", "dinnerbell": "handbell", "airvent": "gargle",
	"duckcall": "quack", "radio": "static",
}
## What goes on for as long as Baz is at it.
const HABITS := {
	"eat": "eat", "brush": "brush", "shower": "shower", "sleep": "sleep", "rub": "rub", "fish": "fish", "jog": "jog", "curl": "curl",
	"steam": "steam", "belt": "belt", "drink": "drink", "slurp": "slurp", "rummage": "rummage_on", "soak": "soak", "phone": "phone",
	"drive": "drive",
}
## Who talks how: whose recordings, and how high.
const PEOPLE := {
	"landlady": ["woman", 0.93], "driver": ["man", 1.14], "lifeguard": ["man", 1.02], "ranger": ["woman", 1.06], "tiny": ["man", 0.74],
	"pearl": ["woman", 0.84], "coach": ["woman", 1.0], "chef": ["woman", 0.95], "duchess": ["woman", 0.88], "conductor": ["man", 0.92],
	"manager": ["man", 0.86], "birder": ["man", 1.08],
}
const ANIMALS := {"cat": "yowl", "gull": "squawk", "raccoon": "chitter", "meerkat": "bark", "elephant": "trumpet"}
const BELLS := {"house": "doorbell", "train": "knock", "gym": "shopbell"}

var main: Node3D
var sfx: Sfx
var rungs: Dictionary = {} # someone's view -> the last rung they stood on
var last_second := 0
var last_hop := 0


func _init(game: Node3D, player: Sfx) -> void:
	main = game
	sfx = player


# --- Voices ---------------------------------------------------------------

## Baz says something. `how` is one of his voices, if it is not just talk.
func baz_says(text: String, how := "") -> void:
	sfx.play(how if how != "" else "baz_long" if text.length() > 20 else "baz_short", 1.0, _carried(_baz()) if how != "" else _baz())


func someone_says(who: Bystander, text: String) -> void:
	var voice: Array = PEOPLE.get(_model(who), [])
	if voice.is_empty():
		return # animals only speak when something happens to them
	sfx.play(voice[0] + ("_long" if text.length() > 22 else "_short"), voice[1], _of(who.actor))


func _cry(who: Bystander, how: String) -> void:
	var model := _model(who)
	if ANIMALS.has(model):
		sfx.play(ANIMALS[model], 1.0, _carried(_of(who.actor)))
	elif model == "tiny" and how == "_yell":
		sfx.play("roar", 1.0, _carried(_of(who.actor)))
	else:
		var voice: Array = PEOPLE.get(model, ["man", 1.0])
		sfx.play(voice[0] + how, voice[1], _carried(_of(who.actor)))


func _model(who: Bystander) -> String:
	return who.data.get("model", who.data.id)


# --- Places ---------------------------------------------------------------

func _baz() -> Vector3:
	return _of(main.sim.baz)


func _of(who: Actor) -> Vector3:
	return Vector3(who.pos().x, who.pos().y, 0)


func _spot(id: String) -> Vector3:
	var spot: Dictionary = main.level.spots.get(id, {})
	return Vector3.INF if spot.is_empty() else Vector3(spot.x, spot.floor * H, 0)


## What nobody should miss carries: from its own side, but never from far away.
func _carried(at: Vector3) -> Vector3:
	return sfx.ear + (at - sfx.ear).limit_length(5.0)


func _door(one: Door) -> Vector3:
	return Vector3(one.x, one.floor_index * H, 0)


func _place() -> String:
	return main.level.raw.get("place", "house")


# --- What happens ---------------------------------------------------------

func hear(kind: String, data: Dictionary) -> void:
	match kind:
		"begin":
			if data.kind == "search":
				sfx.play("rummage", 1.0, _spot(data.spot))
		"found", "unrigged":
			sfx.play("found")
		"rigged":
			sfx.play(RIG.get(data.prank.category, "rig"), 1.0, _spot(data.spot))
		"crafted":
			sfx.play("craft")
		"distract":
			sfx.play(LURES[data.spot], 1.0, _spot(data.spot), 0.0, 0.0)
		"snuffed":
			sfx.play("snuff", 1.0, _spot(data.spot))
		"relit":
			sfx.play("relit", 1.0, _spot(data.spot))
		"powered":
			sfx.play("power", 1.0, _spot(data.machine), 0.0, 0.0)
		"unpowered":
			sfx.play("calm", 1.0, _spot(data.machine), 0.0, 0.0)
		"lured":
			baz_says("", "baz_ooh")
		"door":
			if not data.quiet:
				# Baz's own doors creak lower, so you can tell he is coming.
				sfx.play("door", {"player": 1.2, "baz": 0.82}.get(data.opened_by, 1.0), _door(data.door))
		"door_shut":
			sfx.play("shut", 1.0, _door(data.door))
		"wedged":
			sfx.play("wedge", 1.0, _spot(data.spot))
		"door_stuck":
			sfx.play("jammed", 1.0, _door(data.door))
		"door_forced":
			sfx.play("burst", 1.0, _door(data.door))
		"called":
			sfx.play("peanuts", 1.0, _spot(data.spot))
			sfx.later(0.9, "trumpet", 1.0, _carried(_of(data.who.actor)), -5.0)
		"sprayed":
			if data.prank.react == "splat": # nothing in it: she does it by hand
				sfx.play("trumpet", 1.0, _carried(_spot(data.spot)))
			elif data.missed or data.target != main.sim.baz:
				sfx.play("hose", 1.0, _carried(_spot(data.spot)))
		"braked":
			sfx.play("screech", 1.0, Vector3.INF, 0.0, 0.0)
		"tunnel_soon":
			sfx.play("whistle", 1.0, Vector3.INF, 0.0, 0.0)
		"tunnel":
			sfx.play("slide", 0.6)
		"hide":
			sfx.play("hide")
		"unhide":
			sfx.play("unhide")
		"spy":
			sfx.play("rig", 1.3)
		"slide":
			sfx.play("slide")
		"slid":
			sfx.play("thud", 1.2, Vector3.INF, -4.0)
		"caught":
			sfx.play("grab")
		"visit_soon":
			sfx.play("paper")
		"visit":
			if BELLS.has(_place()):
				sfx.play(BELLS[_place()], 1.0, _spot(main.level.entrance), 0.0, 0.0)
			var voice: Array = PEOPLE.get(_model(data.who), [])
			if not voice.is_empty():
				sfx.later(0.9, voice[0] + "_long", voice[1], _spot(main.level.entrance))
		"served":
			sfx.play("pop", 1.0, _of(data.who.actor))
		"startled":
			_cry(data.who, "_yell")
		"witness":
			_cry(data.who, "_gasp")
		"bystander_hit":
			_cry(data.who, "_yell")
			if not ANIMALS.has(_model(data.who)):
				sfx.play("skid", 1.0, _of(data.who.actor))
				sfx.later(0.4, "thud", 1.15, _of(data.who.actor), -3.0)
		"prank":
			_trap(data.prank)
		"landed":
			_landing(main.level.spots[data.spot])
		"medal":
			if main.lesson == null:
				sfx.play("medal", 1.0, Vector3.INF, 0.0, 0.0)
		"finished":
			if main.lesson == null and data.won:
				sfx.play("cheer", 1.0, Vector3.INF, 0.0, 0.0)
			elif main.lesson == null:
				if data.reason != "caught":
					sfx.play("alarm", 1.0, Vector3.INF, 0.0, 0.0)
				sfx.later(0.9, "deflate")
			else:
				sfx.play("medal", 1.0, Vector3.INF, 0.0, 0.0)


func _trap(prank: Dictionary) -> void:
	var at := _carried(_baz())
	var sounds: Array = REACT.get(prank.react, ["splat", "baz_yell", 0.3])
	sfx.play(sounds[0], 0.82 if prank.react == "soot" else 1.0, at)
	sfx.later(sounds[2], sounds[1], 1.0, at)
	if prank.react == "slip" and not prank.has("throw_to"):
		# Down he goes, and up again a little, and down
		sfx.later(0.36, "thud", 1.0, at)
		sfx.later(0.72, "thud", 1.25, at, -8.0)
	sfx.later(1.9, "baz_rant", 1.0, at)
	match prank.item:
		"marbles":
			sfx.play("marbles", 1.0, at)
		"squash", "pinecones", "cargo":
			sfx.play("balls", 0.9 if prank.item == "squash" else 0.7, at)
		"ice":
			sfx.play("shards", 1.0, at)
		"flour", "mix", "chalk", "sugar":
			if str(prank.spot).ends_with("door"):
				sfx.later(0.55, "bucket", 1.0, at)


func _landing(spot: Dictionary) -> void:
	var at := _carried(_spot(spot.id))
	if spot.get("cake", false):
		sfx.play("cake", 1.0, at)
	elif spot.get("soft", false) and _place() == "safari":
		sfx.play("straw", 1.0, at)
	elif spot.get("soft", false):
		sfx.play("boing", 0.9, at)
		sfx.play("balls", 1.0, at)
	else:
		sfx.play("splash" if spot.get("wet", false) else "thud", 1.0, at)


# --- What goes on ---------------------------------------------------------

## Every frame in which the figures move.
func watch(playing: bool) -> void:
	var sim: GameSim = main.sim
	var place := _place()
	sfx.air_db = 7.0 if sim.in_tunnel() else 0.0
	match place:
		"house":
			sfx.hum("clock", Vector3(6.6, 0, 0))
		"camp":
			sfx.hum("fire", _spot("firepit"))
			sfx.hum("lap", _spot("lake"))
	if not playing:
		return
	for spot: Dictionary in main.level.spots.values():
		if spot.has("dial") and sim.is_running(spot.dial):
			sfx.hum("machine", _spot(spot.dial))
	_steps(main.player_view, sim.player, 1.08, -15.0 if sim.sneaking else 0.0)
	_steps(main.baz_view, sim.baz, 0.82, 2.0)
	for who in sim.bystanders:
		var view: Node3D = main.extras[who.data.id]
		if who.present() and view is CharacterView:
			_steps(view, who.actor, 0.8 if _model(who) == "tiny" else 0.96, -4.0)
	if sim.state == GameSim.Baz.USE:
		var pose: String = sim.task.pose
		if HABITS.has(pose):
			sfx.hum(HABITS[pose], _baz())
		elif pose == "sit" and sim.task.spot == "couch":
			sfx.hum("telly", _spot("tv"))
		elif pose == "bounce":
			var hop := int(main.baz_view.clock * 4.2 / PI)
			if hop != last_hop:
				sfx.play("boing", 1.0, _baz(), -4.0)
			last_hop = hop
	# The last half minute ticks.
	var second := ceili(sim.time_left)
	if second != last_second and second <= 30 and second > 0 and main.mode == main.Mode.PLAY and main.lesson == null:
		sfx.play("second", 1.0 if second % 2 == 0 else 0.92, Vector3.INF, lerpf(5.0, 0.0, second / 30.0), 0.0)
	last_second = second


func _steps(view: CharacterView, who: Actor, pitch: float, db: float) -> void:
	var down: bool = view.feet.landed
	view.feet.landed = false
	if not who.moving or not view.visible:
		return
	if not who.link.is_empty() and who.link.kind in ["ladder", "pole"]:
		var rung := int(who.pos().y / 0.34)
		if rungs.get(view, rung) != rung:
			sfx.play("rung", pitch, _of(who), db)
		rungs[view] = rung
	elif down:
		var under: String = "wood" if not who.link.is_empty() else FLOORS.get(_place(), {}).get(who.room_id(), "wood")
		sfx.play("step_" + under, pitch, _of(who), db)
