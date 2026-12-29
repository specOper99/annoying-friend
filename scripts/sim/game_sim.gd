class_name GameSim
extends RefCounted
## All game rules, with no rendering. Advance it with step(); the view listens
## to `event` and reads the public state. Deterministic, so tests can replay it.

signal event(kind: String, data: Dictionary)

enum Baz { WALK, USE, SUSPICIOUS, NOTICE, CHASE, SEARCH, CHECK, REACT, THROWN, GLOAT, CHAT }

const REACH := 0.55
const PLAYER_WALK := 3.0
const PLAYER_SNEAK := 1.5
const SLIDE := 7.0 # down a chute
const THROW_TIME := 1.1
## How alert Baz is, unless the level says otherwise under "nerves": how fast he
## walks and runs, seconds before he sets off after you, how far away he hears
## you walk, how long he looks around once he has lost you, and how long he
## stays too angry to think, which is what chains are made of.
const NERVES := {"walk": 1.7, "chase": 3.25, "notice": 0.7, "hearing": 3.0, "search": 2.5, "fume": 18.0}
const SEARCH_TIME := 0.7
const RIG_TIME := 1.4
const DISTRACT_TIME := 0.8
const SLEEP_HEARING := 1.6
const DOORWAY_SIGHT := 2.5
const LINK_SIGHT := 4.0
const CATCH_RANGE := 0.65
const MAX_MULTIPLIER := 3.0
const POCKETS := 6
const UNRIG_TIME := 0.9
const STARTLE_TIME := 0.35
const CHAT_RANGE := 1.3
const CHAT_TIME := 4.0
const WITNESS_RANGE := 4.5
const WEDGE_TIME := 0.5
const CREAK := 5.0 # how far away he hears a door you open at a walk
const OVERHEAD := 2.5 # footsteps in the attic, heard from the room below
const OVERHEAD_AGAIN := 12.0
const SLEEP_CREAK := 2.5
const LANTERN_OUT := 22.0 # how long a lantern stays out, and then how long
const LANTERN_REST := 14.0 # until you can blow it out again
const DARK_SIGHT := 1.2
const POWER_TIME := 20.0 # how long a machine runs at full power, and then
const POWER_REST := 14.0 # how long its dial has to cool down
const POWER_BONUS := 1.5
const BRAKE_REST := 42.0 # until the emergency cord can be pulled again
const SKID := 4.0 # how far someone on his feet slides when the train brakes
const TUNNEL := 12.0 # how long a tunnel lasts, and how long before it
const WHISTLE := 6.0 # the engine whistles
const CALL_REST := 34.0 # until the elephant listens again
const TRUNK := 1.05 # how far from the bucket her aim is good
const WARNING := 12.0 # seconds of notice before a visitor arrives

var level: LevelData
var player: Actor
var baz: Actor
var time_left: float
var lives: int
var score := 0
var finished := false
var result: Dictionary = {}

# Player
var pockets: Dictionary = {} # item id -> uses left
var hidden_in := ""
var spying := false # watching Baz through the periscope
var sneaking := false
var action: Dictionary = {} # {kind, spot, left, total}
var safe_time := 0.0

# World
var stock: Dictionary = {} # spot id -> items still inside
var rigged: Dictionary = {} # spot id -> prank
var cooldowns: Dictionary = {} # distraction spot id -> seconds
var pending: Array = [] # distractions about to go off

# Doors
var doors: Array[Door] = []
var squirrels := 0.0 # seconds until footsteps overhead bother him again
var creak_x := INF # where you made a door creak this tick

# Bystanders
var bystanders: Array[Bystander] = []
var lost_points := 0
var witnesses := 0

# Baz
var state := Baz.WALK
var state_time := 0.0
var task: Dictionary
var routine_index := 0
var detour: Dictionary = {}
var use_left := 0.0
var wary: Dictionary = {} # prank category -> true
var fuming := 0.0
var chain := 0
var best_chain := 0
var reaction: Dictionary = {}
var throw_from := Vector2.ZERO
var last_seen: Dictionary = {}
var unseen_time := 0.0
var hide_blown := false
var noise_x := 0.0
var landed: Array = [] # names of pranks that worked
var times_spotted := 0
var times_caught := 0


func _init(level_data: LevelData) -> void:
	level = level_data
	player = Actor.new(level, true, level.raw.player_start)
	baz = Actor.new(level, false, level.raw.baz_start)
	time_left = level.raw.time_limit
	lives = int(level.raw.lives)
	for spot: Dictionary in level.raw.spots:
		if spot.has("contains"):
			stock[spot.id] = spot.contains.duplicate()
		if spot.get("door", false):
			doors.append(Door.new(spot))
	task = level.raw.routine[0]
	for info: Dictionary in level.raw.get("bystanders", []):
		bystanders.append(Bystander.new(level, info))


## input: {move: -1..1, climb: -1/0/1, sneak, interact, craft}; the last two are
## true only on the tick when they are pressed. `spot` and `item` may say what to
## interact with and what to use for it, instead of whatever is nearest.
func step(dt: float, input: Dictionary) -> void:
	if finished:
		return
	time_left = maxf(0.0, time_left - dt)
	_step_tunnels(dt)
	safe_time = maxf(0.0, safe_time - dt)
	if fuming > 0.0:
		fuming = maxf(0.0, fuming - dt)
		if fuming == 0.0:
			chain = 0
	for id: String in cooldowns.keys():
		var before: float = cooldowns[id]
		cooldowns[id] = maxf(0.0, before - dt)
		if before > LANTERN_REST and cooldowns[id] <= LANTERN_REST and level.spots.get(id, {}).has("lantern"):
			event.emit("relit", {"spot": id})
		if before > POWER_REST and cooldowns[id] <= POWER_REST and level.spots.get(id, {}).has("dial"):
			_power_down(id)
	_step_doors(dt)
	_step_player(dt, input)
	_push_doors(player, "player")
	if finished:
		return
	_step_pending(dt)
	_step_bystanders(dt)
	_step_baz(dt)
	_push_doors(baz, "baz")
	if time_left == 0.0 and not finished:
		_finish("time")


# --- Player ---------------------------------------------------------------

func _step_player(dt: float, input: Dictionary) -> void:
	player.moving = false
	var move: float = input.get("move", 0.0)
	var climb: int = input.get("climb", 0)
	sneaking = input.get("sneak", false)
	if input.get("craft", false):
		craft()
	if player.floor_index == 2 and player.link.is_empty() and in_tunnel():
		return # flat on his face up there, until the sky is back
	if hidden_in != "":
		if input.get("interact", false) or move != 0.0 or climb != 0:
			hidden_in = ""
			hide_blown = false
			event.emit("unhide", {})
		return
	if spying:
		if input.get("interact", false) or move != 0.0 or climb != 0:
			spying = false
			event.emit("unspy", {})
		return
	if not action.is_empty():
		if move != 0.0 or climb != 0:
			action = {}
		else:
			action.left -= dt
			if action.left <= 0.0:
				var done := action
				action = {}
				_complete_action(done)
			return
	var speed := PLAYER_SNEAK if sneaking else PLAYER_WALK
	if not player.link.is_empty():
		if player.link.get("down_only", false):
			# There is no holding on in there.
			player.move_link(-1, SLIDE * dt)
			if player.link.is_empty():
				event.emit("slid", {})
		elif climb != 0:
			player.move_link(climb, speed * dt)
		elif move != 0.0:
			var slope: float = player.link.b[1] - player.link.a[1]
			if absf(slope) > 0.1:
				player.move_link(1 if move * slope > 0 else -1, speed * dt)
		return
	if climb != 0:
		var way := link_here(climb)
		if not way.is_empty():
			player.enter_link(way, climb > 0)
			player.move_link(climb, speed * dt)
			if way.get("down_only", false):
				event.emit("slide", {})
			return
	if input.get("interact", false):
		_interact(input.get("spot", ""), input.get("item", ""))
		return
	player.move_x(move * speed * dt)


# --- Doors ----------------------------------------------------------------

func door(id: String) -> Door:
	for one in doors:
		if one.id == id:
			return one
	return null


func shut_door_between(on_floor: int, x1: float, x2: float) -> bool:
	return doors.any(func(d: Door) -> bool: return d.is_shut() and d.stands_between(on_floor, x1, x2))


func _step_doors(dt: float) -> void:
	creak_x = INF
	squirrels = maxf(0.0, squirrels - dt)
	for one in doors:
		one.cooldown = maxf(0.0, one.cooldown - dt)
		if one.open_left > 0.0:
			one.open_left -= dt
			if one.is_shut():
				event.emit("door_shut", {"door": one})


## Doors give way to anyone walking at them.
func _push_doors(actor: Actor, who: String) -> void:
	if not actor.moving or actor.held:
		return
	for one in doors:
		if not one.is_reached_by(actor, Door.NEAR) or (one.x - actor.x) * actor.facing < -0.25:
			continue
		if one.wedged:
			# Only you know to kick the wedge away.
			if actor != player or absf(one.x - actor.x) > 0.3:
				continue
			one.let_go()
		if one.is_shut():
			one.swing = actor.facing
			var quiet := actor == player and sneaking
			if actor == player and not quiet:
				creak_x = one.x
			event.emit("door", {"door": one, "opened_by": who, "quiet": quiet})
		one.open_left = Door.STAY_OPEN


## Stops someone at a wedged door until they have shoved it open.
func _held_up(actor: Actor, before: float, dt: float) -> bool:
	actor.held = false
	if not actor.link.is_empty() or actor.x == before:
		return false
	for one in doors:
		if not one.wedged or not one.is_reached_by(actor, Door.ARM) or (one.x - before) * actor.facing < 0.0:
			continue
		if absf(before - one.x) >= Door.ARM:
			actor.x = one.x - Door.ARM * actor.facing
		else:
			actor.x = before
		actor.held = true
		if one.hold_left == Door.WEDGE_HOLDS:
			event.emit("door_stuck", {"door": one, "actor": actor})
		one.hold_left -= dt
		if one.hold_left <= 0.0:
			one.let_go()
			actor.held = false
			event.emit("door_forced", {"door": one})
		return true
	return false


## True while somebody shoves against it.
func is_pushed(one: Door) -> bool:
	if not one.wedged:
		return false
	return (baz.held and one.is_reached_by(baz, Door.ARM + 0.05)) or bystanders.any(func(who: Bystander) -> bool:
		return who.present() and who.actor.held and one.is_reached_by(who.actor, Door.ARM + 0.05))


func _can_wedge(one: Door) -> bool:
	if one.wedged or one.cooldown > 0.0 or one.is_reached_by(baz, Door.ARM):
		return false
	return not bystanders.any(func(who: Bystander) -> bool: return who.present() and not who.outdoors() and one.is_reached_by(who.actor, Door.ARM))


func link_here(climb: int) -> Dictionary:
	if not player.link.is_empty():
		return {}
	for link: Dictionary in level.raw.links:
		if climb > 0 and link.get("down_only", false):
			continue
		var end: Array = link.a if climb > 0 else link.b
		if int(end[0]) == player.floor_index and absf(end[1] - player.x) <= REACH:
			return link
	return {}


## What pressing the action button would do right now, or {} for nothing.
## Results with kind "hint" describe a spot that cannot be used yet.
func available_action() -> Dictionary:
	if hidden_in != "":
		return {"kind": "unhide", "spot": hidden_in, "text": "Come out"}
	if spying:
		return {"kind": "unspy", "spot": "", "text": "Stop watching"}
	if not player.link.is_empty() or not action.is_empty():
		return {}
	var best: Dictionary = {}
	var best_rank := INF
	for spot: Dictionary in level.raw.spots:
		var gap := absf(spot.x - player.x)
		if int(spot.floor) != player.floor_index or gap > REACH:
			continue
		var option := _option_for(spot)
		if option.is_empty():
			continue
		var rank: float = gap + {"hint": 10.0, "unrig": 3.0, "wedge": 2.0}.get(option.kind, 0.0)
		if rank < best_rank:
			best_rank = rank
			best = option
	# Anything useful at a spot comes before bothering the cat.
	if best_rank >= 5.0:
		for who in bystanders:
			if _can_startle(who):
				return {"kind": "startle", "spot": who.data.id, "text": who.data.startle.text}
	return best


## What could be done with one particular thing, however far away it is. With an
## `item` in hand it is about that item alone.
func option_at(id: String, item := "") -> Dictionary:
	if id == hidden_in and id != "":
		return {"kind": "unhide", "spot": id, "text": "Come out"}
	if level.spots.has(id):
		if item == "":
			return _option_for(level.spots[id])
		var prank := level.find_prank(item, id)
		var both: String = level.raw.items[item].name + " + " + level.spots[id].name
		if prank.is_empty() or not pockets.has(item):
			return {"kind": "no_use", "spot": id, "text": both + "? No use"}
		if rigged.has(id):
			return {"kind": "hint", "spot": id, "text": "Rigged: " + rigged[id].name}
		return {"kind": "rig", "spot": id, "item": item, "text": both}
	var who := bystander(id)
	if who == null or item != "" or not _may_startle(who):
		return {}
	return {"kind": "startle", "spot": id, "text": who.data.startle.text}


func _in_reach(id: String) -> bool:
	if level.spots.has(id):
		return int(level.spots[id].floor) == player.floor_index and absf(level.spots[id].x - player.x) <= REACH
	return bystander(id) != null and _can_startle(bystander(id))


func _may_startle(who: Bystander) -> bool:
	return who.data.has("startle") and who.calm_in == 0.0 and who.present() and who.mood in [Bystander.Mood.WALK, Bystander.Mood.STAY]


func _can_startle(who: Bystander) -> bool:
	return _may_startle(who) and who.actor.link.is_empty() and who.actor.floor_index == player.floor_index and absf(who.actor.x - player.x) <= REACH


func _option_for(spot: Dictionary) -> Dictionary:
	var id: String = spot.id
	if not stock.get(id, []).is_empty():
		if pockets.size() >= POCKETS and not pockets.has(stock[id][0]):
			return {"kind": "hint", "spot": id, "text": "Pockets full"}
		return {"kind": "search", "spot": id, "text": "Search " + spot.name}
	# With him on your heels, only shutting him out matters.
	var way := door(id)
	var wedge := {"kind": "wedge", "spot": id, "text": "Wedge shut: " + spot.name}
	if way and state in [Baz.NOTICE, Baz.CHASE] and _can_wedge(way):
		return wedge
	if rigged.has(id) and rigged[id].trigger == "walk":
		var item: String = rigged[id].item
		if pockets.size() >= POCKETS and not pockets.has(item):
			return {"kind": "hint", "spot": id, "text": "Pockets full"}
		return {"kind": "unrig", "spot": id, "text": "Take back: " + level.raw.items[item].name}
	if rigged.has(id) and not spot.has("trunk"):
		return {"kind": "hint", "spot": id, "text": "Rigged: " + rigged[id].name}
	var pick := _best_item_for(id) if not rigged.has(id) else ""
	if pick != "":
		return {"kind": "rig", "spot": id, "item": pick, "text": "%s + %s" % [level.raw.items[pick].name, spot.name]}
	if way:
		if way.wedged:
			return {"kind": "hint", "spot": id, "text": "Wedged shut"}
		if way.cooldown > 0.0:
			return {"kind": "hint", "spot": id, "text": "Wedge: ready in %d s" % ceili(way.cooldown)}
		return wedge if _can_wedge(way) else {}
	if spot.has("lantern"):
		if cooldowns.get(id, 0.0) > 0.0:
			return {"kind": "hint", "spot": id, "text": "Out. He can't see much in here" if is_dark(spot.lantern) else "%s: ready in %d s" % [spot.name, ceili(cooldowns[id])]}
		return {"kind": "snuff", "spot": id, "text": "Blow out: " + spot.name}
	if spot.has("dial"):
		if cooldowns.get(id, 0.0) > 0.0:
			return {"kind": "hint", "spot": id, "text": "%s: at FULL POWER" % spot.name if is_running(spot.dial) else "%s: ready in %d s" % [spot.name, ceili(cooldowns[id])]}
		return {"kind": "crank", "spot": id, "text": "Turn up: " + spot.name}
	if spot.has("brake"):
		if cooldowns.get(id, 0.0) > 0.0:
			return {"kind": "hint", "spot": id, "text": "%s: ready in %d s" % [spot.name, ceili(cooldowns[id])]}
		var walking := bystanders.filter(_would_fall).map(func(who: Bystander) -> String: return who.data.name)
		return {"kind": "pull", "spot": id, "text": "Pull the emergency cord" + ("" if walking.is_empty() else " (%s will fall!)" % walking[0])}
	if spot.has("trunk"):
		return _trunk_option(spot)
	if spot.has("distraction"):
		if cooldowns.get(id, 0.0) > 0.0:
			return {"kind": "hint", "spot": id, "text": "%s: ready in %d s" % [spot.name, ceili(cooldowns[id])]}
		return {"kind": "distract", "spot": id, "text": spot.distraction.verb}
	if spot.get("spy", false):
		return {"kind": "spy", "spot": id, "text": "Spy on Baz"}
	if spot.get("hide", false):
		return {"kind": "hide", "spot": id, "text": "Hide: " + spot.name}
	if spot.get("exit", false):
		if score >= int(level.raw.medals.bronze):
			return {"kind": "exit", "spot": id, "text": "Leave and finish the day"}
		return {"kind": "hint", "spot": id, "text": "Not yet. Baz isn't annoyed enough"}
	if spot.has("hint"):
		return {"kind": "hint", "spot": id, "text": spot.hint}
	return {}


## The first pocket item that works here, but rather one he is not wary of.
func _best_item_for(id: String) -> String:
	var fallback := ""
	for item: String in pockets:
		var prank := level.find_prank(item, id)
		if prank.is_empty():
			continue
		if not wary.has(prank.category):
			return item
		if fallback == "":
			fallback = item
	return fallback


func _interact(id := "", item := "") -> void:
	var option := available_action()
	if id != "":
		option = option_at(id, item) if _in_reach(id) else {}
	match option.get("kind", ""):
		"search":
			_begin(option, SEARCH_TIME)
		"rig":
			_begin(option, RIG_TIME)
		"unrig":
			_begin(option, UNRIG_TIME)
		"wedge":
			_begin(option, WEDGE_TIME)
		"startle":
			_begin(option, STARTLE_TIME)
		"distract", "call":
			_begin(option, DISTRACT_TIME)
		"snuff", "crank", "pull":
			_begin(option, STARTLE_TIME)
		"hide":
			hide_blown = state in [Baz.NOTICE, Baz.CHASE] and can_see_player()
			hidden_in = option.spot
			event.emit("hide", {"spot": option.spot})
		"spy":
			spying = true
			event.emit("spy", {})
		"exit":
			_finish("left")


func _begin(option: Dictionary, duration: float) -> void:
	action = option.duplicate()
	action.left = duration
	action.total = duration
	event.emit("begin", action)


func _complete_action(done: Dictionary) -> void:
	var id: String = done.spot
	match done.kind:
		"search":
			while not stock[id].is_empty() and (pockets.size() < POCKETS or pockets.has(stock[id][0])):
				var item: String = stock[id].pop_front()
				pockets[item] = pockets.get(item, 0) + int(level.raw.items[item].uses)
				event.emit("found", {"item": item, "spot": id})
		"rig":
			rigged[id] = level.find_prank(done.item, id)
			_spend(done.item)
			event.emit("rigged", {"spot": id, "prank": rigged[id]})
		"unrig":
			if rigged.has(id):
				var item: String = rigged[id].item
				rigged.erase(id)
				pockets[item] = pockets.get(item, 0) + 1
				event.emit("unrigged", {"spot": id, "item": item})
		"startle":
			_startle(id)
		"wedge":
			var one := door(id)
			if _can_wedge(one):
				one.wedged = true
				one.open_left = 0.0
				one.hold_left = Door.WEDGE_HOLDS
				event.emit("wedged", {"spot": id})
		"snuff":
			cooldowns[id] = LANTERN_OUT + LANTERN_REST
			event.emit("snuffed", {"spot": id, "room": level.spots[id].lantern})
		"crank":
			_power_up(id)
		"pull":
			_brake(id)
		"call":
			_call_elephant(id)
		"distract":
			var info: Dictionary = level.spots[id].distraction
			cooldowns[id] = float(info.cooldown)
			pending.append({"left": float(info.delay), "spot": id, "info": info, "brings": info.get("brings", "")})
			event.emit("distract", {"spot": id})


func _spend(item: String) -> void:
	pockets[item] -= 1
	if pockets[item] <= 0:
		pockets.erase(item)


func craftable() -> Dictionary:
	for recipe: Dictionary in level.raw.recipes:
		if pockets.has(recipe.a) and pockets.has(recipe.b):
			return recipe
	return {}


func craft() -> void:
	var recipe := craftable()
	if recipe.is_empty():
		return
	_spend(recipe.a)
	_spend(recipe.b)
	pockets[recipe.result] = pockets.get(recipe.result, 0) + int(level.raw.items[recipe.result].uses)
	event.emit("crafted", {"item": recipe.result})


# --- Lanterns --------------------------------------------------------------

## A room whose lantern is out. Kept with the other cooldowns, so the lantern
## comes back by itself.
func is_dark(room: String) -> bool:
	return room != "" and (in_tunnel() or cooldowns.keys().any(func(id: String) -> bool:
		return cooldowns[id] > LANTERN_REST and level.spots.get(id, {}).get("lantern", "") == room))


# --- Machines --------------------------------------------------------------

## True while somebody has turned the dial of this machine all the way up. Kept
## with the other cooldowns, so it calms down by itself.
func is_running(machine: String) -> bool:
	return cooldowns.keys().any(func(id: String) -> bool:
		return cooldowns[id] > POWER_REST and level.spots.get(id, {}).get("dial", "") == machine)


## A room with a roaring machine in it swallows every other sound.
func is_loud(room: String) -> bool:
	return room != "" and (in_tunnel() or cooldowns.keys().any(func(id: String) -> bool:
		var spot: Dictionary = level.spots.get(id, {})
		return cooldowns[id] > POWER_REST and spot.has("dial") and level.room_at(int(spot.floor), spot.x).id == room))


## Full power is a prank of its own, unless there is already something in the
## machine; then it makes that one worse. If he is on it, it happens right away.
func _power_up(id: String) -> void:
	var machine: String = level.spots[id].dial
	cooldowns[id] = POWER_TIME + POWER_REST
	if not rigged.has(machine):
		rigged[machine] = level.find_prank("power", machine)
	event.emit("powered", {"spot": id, "machine": machine})
	if state == Baz.USE and task.spot == machine:
		_trigger(rigged[machine])


func _power_down(id: String) -> void:
	var machine: String = level.spots[id].dial
	if rigged.has(machine) and rigged[machine].item == "power" and not (state == Baz.CHECK and reaction.spot == machine):
		rigged.erase(machine)
	event.emit("unpowered", {"spot": id, "machine": machine})


# --- The train --------------------------------------------------------------

func _tunnels() -> Array:
	return level.raw.get("tunnels", [])


## Pitch dark and very loud, all over the train.
func in_tunnel() -> bool:
	var elapsed: float = level.raw.time_limit - time_left
	return _tunnels().any(func(at: float) -> bool: return elapsed >= at and elapsed < at + TUNNEL)


## Seconds until the next tunnel, or INF.
func next_tunnel() -> float:
	var elapsed: float = level.raw.time_limit - time_left
	for at: float in _tunnels():
		if at > elapsed:
			return at - elapsed
	return INF


func _step_tunnels(dt: float) -> void:
	var elapsed: float = level.raw.time_limit - time_left
	for at: float in _tunnels():
		for mark: Array in [[at - WHISTLE, "tunnel_soon"], [at, "tunnel"], [at + TUNNEL, "daylight"]]:
			if elapsed >= mark[0] and elapsed - dt < mark[0]:
				event.emit(mark[1], {})


## Nobody who stands still, sits or holds on to a banister falls over.
func _would_fall(who: Bystander) -> bool:
	return who.present() and who.mood in [Bystander.Mood.WALK, Bystander.Mood.FLEE] and who.actor.link.is_empty()


## The train brakes, and whatever is loose carries on towards the engine, which
## is to the left. What becomes of Baz depends on what he was doing; on his
## feet he slides as far as the first trap in his way.
func _brake(id: String) -> void:
	for spot: Dictionary in level.raw.spots:
		if spot.has("brake"):
			cooldowns[spot.id] = BRAKE_REST
	event.emit("braked", {"spot": id})
	for who in bystanders:
		if _would_fall(who):
			_knock_over(who, {})
	if not baz.link.is_empty() or state in [Baz.REACT, Baz.THROWN, Baz.GLOAT]:
		return
	var prank := level.find_prank("brake", task.spot) if state == Baz.USE and detour.is_empty() else {}
	if prank.is_empty():
		prank = _skid()
	_trigger(prank)


func _skid() -> Dictionary:
	var prank: Dictionary = level.raw.pranks.filter(func(one: Dictionary) -> bool: return one.item == "brake" and level.spots[one.spot].has("brake"))[0].duplicate()
	var nearest := SKID
	for id: String in rigged:
		var spot: Dictionary = level.spots[id]
		var far: float = baz.x - spot.x
		if rigged[id].trigger != "walk" or int(spot.floor) != baz.floor_index or far <= 0.0 or far > nearest:
			continue
		if shut_door_between(baz.floor_index, spot.x + 0.01, baz.x):
			continue
		nearest = far
		prank.throw_to = id
		prank.lane = 0.0
	return prank


# --- The elephant -----------------------------------------------------------

## Whoever puts a trunk in these buckets, or null.
func elephant() -> Bystander:
	for who in bystanders:
		if who.data.route.any(func(stop: Dictionary) -> bool: return stop.has("window")):
			return who
	return null


## The bucket she has her trunk in at the moment, or "".
func trunk_at() -> String:
	var who := elephant()
	return who.stop().get("window", "") if who and who.mood == Bystander.Mood.STAY and who.left > 0.0 else ""


## One elephant for every bucket, so they all wait for her together.
func _trunk_option(spot: Dictionary) -> Dictionary:
	var id: String = spot.id
	var full: String = " (%s)" % rigged[id].name if rigged.has(id) else ""
	if cooldowns.get(id, 0.0) > 0.0:
		var called: bool = elephant().stop().get("window", "") == id
		return {"kind": "hint", "spot": id, "text": "Mabel is at it. Stand back!" if called else "%s%s: Mabel is back in %d s" % [spot.name, full, ceili(cooldowns[id])]}
	var near := bystanders.filter(func(who: Bystander) -> bool: return _in_the_way(who, spot))
	return {"kind": "call", "spot": id, "text": "Call Mabel" + full + ("" if near.is_empty() else ". Mind %s!" % near[0].data.name)}


func _in_the_way(who: Bystander, spot: Dictionary) -> bool:
	return who.present() and not who.outdoors() and who.mood != Bystander.Mood.HURT and _by_bucket(who.actor, spot)


func _by_bucket(actor: Actor, spot: Dictionary) -> bool:
	return actor.link.is_empty() and actor.floor_index == int(spot.floor) and absf(actor.x - spot.x) <= TRUNK


func _call_elephant(id: String) -> void:
	for spot: Dictionary in level.raw.spots:
		if spot.has("trunk"):
			cooldowns[spot.id] = CALL_REST
	var who := elephant()
	who.step = who.data.route.find_custom(func(stop: Dictionary) -> bool: return stop.get("window", "") == id)
	who.mood = Bystander.Mood.FLEE
	event.emit("called", {"spot": id, "who": who})


## With her trunk in a bucket she soaks the first one who comes by, whoever it
## is; only you are safe, since you bring the peanuts.
func _step_elephant(who: Bystander) -> void:
	var id := trunk_at()
	if id == "":
		return
	var spot: Dictionary = level.spots[id]
	var prank: Dictionary = rigged.get(id, level.find_prank("trunk", id))
	if _by_bucket(baz, spot) and state not in [Baz.CHECK, Baz.REACT, Baz.THROWN, Baz.GLOAT]:
		who.left = 0.0
		var wise := would_notice(prank)
		event.emit("sprayed", {"who": who, "spot": id, "prank": prank, "target": baz, "missed": wise})
		_meet_prank(prank)
		return
	for other in bystanders:
		if _in_the_way(other, spot):
			who.left = 0.0
			rigged.erase(id)
			event.emit("sprayed", {"who": who, "spot": id, "prank": prank, "target": other.actor, "missed": false})
			_knock_over(other, prank)
			return


# --- Baz ------------------------------------------------------------------

func nerve(what: String) -> float:
	return level.raw.get("nerves", NERVES).get(what, NERVES[what])


func _set_state(new_state: Baz, duration := 0.0) -> void:
	state = new_state
	state_time = duration


func _step_pending(dt: float) -> void:
	for entry: Dictionary in pending.duplicate():
		entry.left -= dt
		if entry.brings != "" and entry.left < 2.0:
			bystander(entry.brings).come()
			entry.brings = ""
		if entry.left > 0.0:
			continue
		# He finishes what he is reacting to before he answers.
		if state not in [Baz.WALK, Baz.USE]:
			continue
		pending.erase(entry)
		var info: Dictionary = entry.info
		detour = {"spot": info.to, "x": info.get("x", level.spots[info.to].x), "label": info.get("label", "what's that noise?"), "pose": "look", "time": info.stay,
			"facing": 1 if info.to == level.entrance else -1, "z": 0.0, "line": info.line}
		task = detour
		_set_state(Baz.WALK)
		event.emit("lured", {"spot": entry.spot, "line": info.line})


func _step_baz(dt: float) -> void:
	baz.moving = false
	baz.held = false
	state_time = maxf(0.0, state_time - dt)
	if state in [Baz.WALK, Baz.USE, Baz.SUSPICIOUS, Baz.SEARCH, Baz.CHECK, Baz.CHAT]:
		if can_see_player():
			times_spotted += 1
			_set_state(Baz.NOTICE, nerve("notice"))
			unseen_time = 0.0
			_remember_player()
			_face(player.pos().x)
			event.emit("spotted", {})
			return
		if state in [Baz.WALK, Baz.USE] and _hears_player():
			noise_x = player.x if creak_x == INF else creak_x
			_set_state(Baz.SUSPICIOUS, 1.9)
			if player.floor_index > baz.floor_index:
				squirrels = OVERHEAD_AGAIN
			event.emit("suspicious", {"overhead": player.floor_index > baz.floor_index})
			return
	match state:
		Baz.WALK:
			var spot: Dictionary = level.spots[task.spot]
			var before := baz.x
			var arrived := baz.travel(int(spot.floor), task.get("x", spot.x), nerve("walk") * dt)
			if _held_up(baz, before, dt):
				return
			if _crossed_trap(before):
				return
			if arrived:
				_arrive()
		Baz.USE:
			use_left -= dt
			if use_left <= 0.0:
				_next_task()
		Baz.SUSPICIOUS:
			if state_time < 1.4:
				_face(noise_x)
			if state_time == 0.0:
				_resume()
		Baz.NOTICE:
			if can_see_player():
				_remember_player()
				_face(player.pos().x)
				unseen_time = 0.0
			else:
				unseen_time += dt # gone while he was still gasping
			if state_time == 0.0:
				_set_state(Baz.CHASE)
		Baz.CHASE:
			_chase(dt)
		Baz.SEARCH:
			# Glance both ways, then give up.
			if fmod(state_time, 1.0) < dt and state_time > 0.3:
				baz.facing = -baz.facing
			if state_time == 0.0:
				event.emit("gave_up", {})
				_resume()
		Baz.CHECK:
			if state_time == 0.0:
				event.emit("disarmed", {"spot": reaction.spot, "prank": reaction})
				rigged.erase(reaction.spot)
				reaction = {}
				_resume()
		Baz.THROWN:
			if state_time == 0.0:
				_land()
		Baz.REACT:
			if state_time == 0.0:
				var was_use: bool = reaction.trigger == "use" or (reaction.trigger == "trunk" and _at_task())
				reaction = {}
				event.emit("recovered", {})
				if was_use:
					_next_task()
				else:
					_resume()
		Baz.GLOAT, Baz.CHAT:
			if state_time == 0.0:
				_resume()


func _resume() -> void:
	# Walking back to the current task restarts it if he had wandered off.
	_set_state(Baz.USE if use_left > 0.0 and _at_task() else Baz.WALK)
	if state == Baz.USE:
		baz.facing = int(task.facing)


func _at_task() -> bool:
	var spot: Dictionary = level.spots[task.spot]
	return baz.link.is_empty() and baz.floor_index == int(spot.floor) and absf(baz.x - task.get("x", spot.x)) < 0.05


func _next_task() -> void:
	use_left = 0.0
	if detour.is_empty():
		routine_index = (routine_index + 1) % level.raw.routine.size()
	detour = {}
	task = level.raw.routine[routine_index]
	_set_state(Baz.WALK)
	event.emit("task", {"task": task})


func next_label() -> String:
	var routine: Array = level.raw.routine
	return routine[routine_index if not detour.is_empty() else (routine_index + 1) % routine.size()].label


## What he plans to do after this, soonest first.
func next_labels(count: int) -> Array:
	var routine: Array = level.raw.routine
	var first := routine_index if not detour.is_empty() else routine_index + 1
	return range(count).map(func(i: int) -> String: return routine[(first + i) % routine.size()].label)


func _arrive() -> void:
	baz.facing = int(task.facing)
	if rigged.has(task.spot) and rigged[task.spot].trigger == "use":
		_meet_prank(rigged[task.spot])
		return
	use_left = task.time
	_set_state(Baz.USE)
	event.emit("use", {"task": task})


func _crossed_trap(before: float) -> bool:
	if not baz.link.is_empty():
		return false
	for id: String in rigged:
		var spot: Dictionary = level.spots[id]
		if rigged[id].trigger != "walk" or int(spot.floor) != baz.floor_index:
			continue
		if minf(before, baz.x) <= spot.x and spot.x <= maxf(before, baz.x) and before != baz.x:
			_meet_prank(rigged[id])
			return true
	return false


## He looks before he leaps at tricks he already knows, unless he is too angry
## to think. Running after someone also leaves no time to look, and in the dark
## there is nothing to see.
func would_notice(prank: Dictionary) -> bool:
	return wary.has(prank.category) and fuming == 0.0 and state != Baz.CHASE and not is_dark(baz.room_id())


func _meet_prank(prank: Dictionary) -> void:
	if would_notice(prank):
		reaction = prank
		_set_state(Baz.CHECK, 1.8)
		event.emit("checking", {"spot": prank.spot})
		return
	_trigger(prank)


func _trigger(prank: Dictionary) -> void:
	rigged.erase(prank.spot)
	chain += 1
	best_chain = maxi(best_chain, chain)
	fuming = nerve("fume")
	wary[prank.category] = true
	var before := medal()
	var boosted: bool = prank.item != "power" and is_running(prank.spot)
	var gained := roundi(prank.points * multiplier() * (POWER_BONUS if boosted else 1.0))
	score += gained
	for who in bystanders:
		if who.data.has("witness") and _in_view_of(who, baz):
			score += int(who.data.witness)
			witnesses += 1
			event.emit("witness", {"who": who, "points": int(who.data.witness)})
	landed.append(prank.name)
	reaction = prank
	use_left = 0.0
	# Settle the state before telling anyone, so listeners never see half of it.
	if prank.has("throw_to"):
		throw_from = baz.pos()
		_set_state(Baz.THROWN, THROW_TIME)
	else:
		_set_state(Baz.REACT, prank.time)
	event.emit("prank", {"prank": prank, "gained": gained, "boosted": boosted, "chain": chain, "multiplier": multiplier()})
	if medal() != before:
		event.emit("medal", {"medal": medal()})


func _land() -> void:
	var spot: Dictionary = level.spots[reaction.throw_to]
	baz.place(int(spot.floor), spot.x)
	event.emit("landed", {"spot": spot.id})
	if rigged.has(spot.id):
		_trigger(rigged[spot.id])
	else:
		_set_state(Baz.REACT, reaction.time)


func multiplier() -> float:
	return clampf(1.0 + 0.5 * (chain - 1), 1.0, MAX_MULTIPLIER)


## Baz's position, including the arc while he is tumbling.
func baz_pos() -> Vector2:
	if state != Baz.THROWN:
		return baz.pos()
	var spot: Dictionary = level.spots[reaction.throw_to]
	var goal := Vector2(spot.x, spot.floor * LevelData.FLOOR_HEIGHT)
	var k := 1.0 - state_time / THROW_TIME
	if not reaction.has("via"):
		return throw_from.lerp(goal, k)
	# Along the floor first, then straight down.
	var edge := Vector2(reaction.via, throw_from.y)
	return throw_from.lerp(edge, k * 2.0) if k < 0.5 else edge.lerp(goal, k * 2.0 - 1.0)


## True while he is out of sight on his way down a chute.
func baz_in_chute() -> bool:
	return state == Baz.THROWN and reaction.has("via") and state_time < THROW_TIME * 0.45


func _face(target_x: float) -> void:
	if absf(target_x - baz.pos().x) > 0.05:
		baz.facing = 1 if target_x > baz.pos().x else -1


func _task_flag(flag: String) -> bool:
	return state == Baz.USE and task.get(flag, false)


func can_see_player() -> bool:
	if hidden_in != "" or safe_time > 0.0 or _task_flag("blind"):
		return false
	if state in [Baz.REACT, Baz.THROWN, Baz.GLOAT]:
		return false
	var gap := player.pos() - baz.pos()
	if player.link.get("closed", false) or (in_tunnel() and gap.length() > DARK_SIGHT):
		return false
	if baz.facing * gap.x < -0.2:
		return false
	if player.link.is_empty() and baz.link.is_empty():
		if player.floor_index != baz.floor_index:
			return false
		if shut_door_between(baz.floor_index, player.x, baz.x):
			return false
		if absf(gap.x) > DARK_SIGHT and is_dark(player.room_id()):
			return false
		return player.room_id() == baz.room_id() or absf(gap.x) < DOORWAY_SIGHT
	if gap.length() > LINK_SIGHT:
		return false
	if not player.link.is_empty() and not baz.link.is_empty():
		return player.link.id == baz.link.id
	var on_link := baz if player.link.is_empty() else player
	var on_floor := player if player.link.is_empty() else baz
	if shut_door_between(on_floor.floor_index, on_floor.x, on_link.pos().x):
		return false
	# Only the half of the link nearest that floor is in view.
	return on_floor.floor_index == (int(on_link.link.a[0]) if on_link.t < 0.5 else int(on_link.link.b[0]))


func _hears_player() -> bool:
	if not player.moving or sneaking or safe_time > 0.0 or _task_flag("deaf") or is_loud(baz.room_id()) or is_loud(player.room_id()):
		return false
	if creak_x != INF and baz.link.is_empty() and player.floor_index == baz.floor_index \
			and absf(creak_x - baz.x) < (SLEEP_CREAK if _task_flag("blind") else CREAK):
		return true
	if not player.link.is_empty() or not baz.link.is_empty():
		return false
	if player.floor_index == 2 and baz.floor_index == 1:
		return squirrels == 0.0 and not _task_flag("blind") and absf(player.x - baz.x) < OVERHEAD
	var radius := SLEEP_HEARING if _task_flag("blind") else nerve("hearing")
	return player.floor_index == baz.floor_index and player.room_id() == baz.room_id() \
		and absf(player.x - baz.x) < radius


func _remember_player() -> void:
	last_seen = {"floor": player.floor_index, "x": player.x}
	if player.link.is_empty():
		return
	var link := player.link
	if not baz.link.is_empty():
		last_seen = {"floor": int(link.b[0]), "x": link.b[1]} if player.t > baz.t \
			else {"floor": int(link.a[0]), "x": link.a[1]}
	elif link.player_only:
		var end: Array = link.a if int(link.a[0]) == baz.floor_index else link.b
		last_seen = {"floor": int(end[0]), "x": end[1]}
	else:
		var far: Array = link.b if int(link.a[0]) == baz.floor_index else link.a
		last_seen = {"floor": int(far[0]), "x": far[1]}


func _chase(dt: float) -> void:
	if can_see_player():
		unseen_time = 0.0
		_remember_player()
	else:
		unseen_time += dt
		# He can guess where you were heading for a moment after losing you.
		if unseen_time < 0.35 and hidden_in == "":
			_remember_player()
	var reachable := hidden_in == "" or hide_blown
	if player.link.is_empty() and baz.link.is_empty() and shut_door_between(baz.floor_index, player.x, baz.x):
		reachable = false
	if reachable and safe_time == 0.0 and player.pos().distance_to(baz.pos()) < CATCH_RANGE:
		_catch()
		return
	var before := baz.x
	var arrived := baz.travel(last_seen.floor, last_seen.x, nerve("chase") * dt)
	if _held_up(baz, before, dt):
		return
	if _crossed_trap(before):
		return
	if arrived and not can_see_player():
		_set_state(Baz.SEARCH, nerve("search"))
		event.emit("searching", {})


func _catch() -> void:
	times_caught += 1
	lives -= 1
	hidden_in = ""
	spying = false
	hide_blown = false
	action = {}
	event.emit("caught", {"lives": lives})
	if lives <= 0:
		_finish("caught")
		return
	player.place(int(level.raw.player_start[0]), level.raw.player_start[1])
	player.facing = -1
	safe_time = 5.0
	_set_state(Baz.GLOAT, 3.0)


# --- Bystanders -----------------------------------------------------------

func bystander(id: String) -> Bystander:
	for who in bystanders:
		if who.data.id == id:
			return who
	return null


## The next announced visit as {name, left}, or {} when there are none.
func next_visit() -> Dictionary:
	var elapsed: float = level.raw.time_limit - time_left
	for who in bystanders:
		if who.present():
			continue
		for at: float in who.data.get("arrives", []):
			if at > elapsed:
				return {"name": who.data.name, "left": at - elapsed}
	return {}


func _in_view_of(who: Bystander, target: Actor) -> bool:
	if not who.present() or who.mood == Bystander.Mood.HURT or not who.actor.link.is_empty() or not target.link.is_empty():
		return false
	if who.actor.floor_index != target.floor_index or shut_door_between(target.floor_index, who.actor.x, target.x):
		return false
	return who.actor.room_id() == target.room_id() or absf(who.actor.x - target.x) < WITNESS_RANGE


func _step_bystanders(dt: float) -> void:
	var elapsed: float = level.raw.time_limit - time_left
	for who in bystanders:
		who.actor.moving = false
		who.calm_in = maxf(0.0, who.calm_in - dt)
		for at: float in who.data.get("arrives", []):
			if elapsed >= at - WARNING and elapsed - dt < at - WARNING:
				event.emit("visit_soon", {"who": who})
			if elapsed >= at and elapsed - dt < at and not who.present():
				who.come()
				event.emit("visit", {"who": who})
		if who.present():
			_step_bystander(who, dt)
			if not who.data.get("flap", false) and not who.outdoors():
				_push_doors(who.actor, who.data.id)
	if elephant():
		_step_elephant(elephant())


func _step_bystander(who: Bystander, dt: float) -> void:
	who.left = maxf(0.0, who.left - dt)
	match who.mood:
		Bystander.Mood.WALK:
			_walk_bystander(who, dt)
		Bystander.Mood.FLEE:
			var before := who.actor.x
			var stop: Array = who.stop().at
			if who.actor.travel(int(stop[0]), stop[1], Bystander.RUN * dt):
				who.mood = Bystander.Mood.STAY
				who.left = who.stop().stay
				if who.stop().has("window"):
					event.emit("trunk_in", {"who": who, "spot": who.stop().window})
			_trip(who, before)
		Bystander.Mood.STAY:
			if who.left == 0.0:
				who.step += 1
				# An elephant only goes to the buckets when she is called.
				while who.step < who.data.route.size() and who.stop().has("window"):
					who.step += 1
				if who.step >= who.data.route.size():
					who.step = 0
					who.leaving = not who.data.get("resident", false)
					if who.leaving:
						event.emit("visit_over", {"who": who})
				who.mood = Bystander.Mood.WALK
		Bystander.Mood.WAIT:
			_wait_at_door(who)
		Bystander.Mood.CHAT:
			if who.left == 0.0:
				who.mood = Bystander.Mood.WALK
		Bystander.Mood.HURT:
			if who.left == 0.0:
				if who.data.get("resident", false):
					_flee(who)
				else:
					who.leaving = true
					who.mood = Bystander.Mood.WALK


func _walk_bystander(who: Bystander, dt: float) -> void:
	var goal: Array = who.stop().at
	if who.leaving:
		goal = [0, Bystander.OUTSIDE]
	elif who.data.has("door") and not who.called_in:
		goal = who.data.door
	var before := who.actor.x
	var arrived := who.actor.travel(int(goal[0]), goal[1], who.data.speed * dt)
	if not who.data.get("flap", false) and _held_up(who.actor, before, dt):
		return
	if _trip(who, before):
		return
	if _meet_baz(who):
		return
	if not arrived:
		return
	if who.leaving:
		who.mood = Bystander.Mood.AWAY
	elif who.data.has("door") and not who.called_in:
		who.mood = Bystander.Mood.WAIT
		who.left = who.data.patience
	else:
		who.mood = Bystander.Mood.STAY
		who.left = who.stop().stay
		event.emit("stop", {"who": who, "stop": who.stop()})


## Deliveries wait outside; if nobody comes, they let themselves in.
func _wait_at_door(who: Bystander) -> void:
	var at_door: bool = state == Baz.USE and task.spot == level.entrance
	if at_door and not who.served:
		who.served = true
		event.emit("served", {"who": who})
	if who.served and not at_door:
		who.leaving = true
		who.mood = Bystander.Mood.WALK
	elif not who.served and who.left == 0.0:
		who.called_in = true
		who.mood = Bystander.Mood.WALK


func _trip(who: Bystander, before: float) -> bool:
	if not who.actor.link.is_empty() or before == who.actor.x:
		return false
	for id: String in rigged:
		var prank: Dictionary = rigged[id]
		var spot: Dictionary = level.spots[id]
		if prank.trigger != "walk" or int(spot.floor) != who.actor.floor_index or prank.category not in who.data.trips_on:
			continue
		if minf(before, who.actor.x) <= spot.x and spot.x <= maxf(before, who.actor.x):
			rigged.erase(id)
			_knock_over(who, prank)
			return true
	return false


func _knock_over(who: Bystander, prank: Dictionary) -> void:
	var lost := mini(score, int(who.data.penalty))
	score -= lost
	lost_points += lost
	who.mood = Bystander.Mood.HURT
	who.left = 2.4
	event.emit("bystander_hit", {"who": who, "prank": prank, "lost": lost})


## Mrs. Crumb corners Baz for a word, once per visit.
func _meet_baz(who: Bystander) -> bool:
	if who.chatted or not who.data.has("chat_line") or state not in [Baz.WALK, Baz.USE] or _task_flag("blind"):
		return false
	if not who.actor.link.is_empty() or not baz.link.is_empty() or who.actor.floor_index != baz.floor_index:
		return false
	if absf(who.actor.x - baz.x) > CHAT_RANGE:
		return false
	who.chatted = true
	who.mood = Bystander.Mood.CHAT
	who.left = CHAT_TIME
	who.actor.facing = 1 if baz.x > who.actor.x else -1
	baz.facing = -who.actor.facing
	_set_state(Baz.CHAT, CHAT_TIME)
	event.emit("chat", {"who": who})
	return true


## A frightened cat is loud: Baz comes to look at the nearest thing to it.
func _startle(id: String) -> void:
	var who := bystander(id)
	if who.mood not in [Bystander.Mood.WALK, Bystander.Mood.STAY]:
		return
	var info: Dictionary = who.data.startle
	var nearest := ""
	var gap := INF
	for spot: Dictionary in level.raw.spots:
		if not spot.get("door", false) and int(spot.floor) == player.floor_index and absf(spot.x - player.x) < gap:
			gap = absf(spot.x - player.x)
			nearest = spot.id
	who.calm_in = float(info.cooldown)
	pending.append({"left": 1.2, "spot": nearest, "brings": "",
		"info": {"to": nearest, "stay": info.stay, "line": info.line}})
	event.emit("startled", {"who": who})
	_flee(who)


## Bolts for the stop that is furthest from the player.
func _flee(who: Bystander) -> void:
	var furthest := -1.0
	for i in who.data.route.size():
		var at: Array = who.data.route[i].at
		var gap := absf(at[1] - player.pos().x) + absf(at[0] - player.floor_index) * 8.0
		if gap > furthest:
			furthest = gap
			who.step = i
	who.mood = Bystander.Mood.FLEE


# --- Outcome --------------------------------------------------------------

func medal() -> String:
	for name: String in ["gold", "silver", "bronze"]:
		if score >= int(level.raw.medals[name]):
			return name
	return ""


func _finish(reason: String) -> void:
	finished = true
	result = {
		"reason": reason,
		"won": reason != "caught" and medal() != "",
		"medal": medal() if reason != "caught" else "",
		"score": score,
		"best_chain": best_chain,
		"spotted": times_spotted,
		"caught": times_caught,
		"pranks": landed.size(),
		"witnesses": witnesses,
		"lost": lost_points,
		"time_left": time_left,
	}
	event.emit("finished", result)
