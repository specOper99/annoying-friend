class_name GameSim
extends RefCounted
## All game rules, with no rendering. Advance it with step(); the view listens
## to `event` and reads the public state. Deterministic, so tests can replay it.

signal event(kind: String, data: Dictionary)

enum Baz { WALK, USE, SUSPICIOUS, NOTICE, CHASE, SEARCH, CHECK, REACT, THROWN, GLOAT }

const REACH := 0.55
const PLAYER_WALK := 3.0
const PLAYER_SNEAK := 1.5
const BAZ_WALK := 1.7
const BAZ_CHASE := 3.25
const SEARCH_TIME := 0.7
const RIG_TIME := 1.4
const DISTRACT_TIME := 0.8
const HEARING := 3.0
const SLEEP_HEARING := 1.6
const DOORWAY_SIGHT := 2.5
const LINK_SIGHT := 4.0
const CATCH_RANGE := 0.65
const NOTICE_TIME := 0.7
const LOOK_AROUND_TIME := 2.5
const FUME_TIME := 18.0
const MAX_MULTIPLIER := 3.0
const POCKETS := 5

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
var sneaking := false
var action: Dictionary = {} # {kind, spot, left, total}
var safe_time := 0.0

# World
var stock: Dictionary = {} # spot id -> items still inside
var rigged: Dictionary = {} # spot id -> prank
var cooldowns: Dictionary = {} # distraction spot id -> seconds
var pending: Array = [] # distractions about to go off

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
	task = level.raw.routine[0]


## input: {move: -1..1, climb: -1/0/1, sneak, interact, craft}; the last two are
## true only on the tick when they are pressed.
func step(dt: float, input: Dictionary) -> void:
	if finished:
		return
	time_left = maxf(0.0, time_left - dt)
	safe_time = maxf(0.0, safe_time - dt)
	if fuming > 0.0:
		fuming = maxf(0.0, fuming - dt)
		if fuming == 0.0:
			chain = 0
	for id: String in cooldowns.keys():
		cooldowns[id] = maxf(0.0, cooldowns[id] - dt)
	_step_player(dt, input)
	if finished:
		return
	_step_pending(dt)
	_step_baz(dt)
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
	if hidden_in != "":
		if input.get("interact", false) or move != 0.0 or climb != 0:
			hidden_in = ""
			hide_blown = false
			event.emit("unhide", {})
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
		if climb != 0:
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
			return
	if input.get("interact", false):
		_interact()
		return
	player.move_x(move * speed * dt)


func link_here(climb: int) -> Dictionary:
	if not player.link.is_empty():
		return {}
	for link: Dictionary in level.raw.links:
		var end: Array = link.a if climb > 0 else link.b
		if int(end[0]) == player.floor_index and absf(end[1] - player.x) <= REACH:
			return link
	return {}


## What pressing the action button would do right now, or {} for nothing.
## Results with kind "hint" describe a spot that cannot be used yet.
func available_action() -> Dictionary:
	if hidden_in != "":
		return {"kind": "unhide", "spot": hidden_in, "text": "Come out"}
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
		var rank := gap + (10.0 if option.kind == "hint" else 0.0)
		if rank < best_rank:
			best_rank = rank
			best = option
	return best


func _option_for(spot: Dictionary) -> Dictionary:
	var id: String = spot.id
	if not stock.get(id, []).is_empty():
		if pockets.size() >= POCKETS and not pockets.has(stock[id][0]):
			return {"kind": "hint", "spot": id, "text": "Pockets full"}
		return {"kind": "search", "spot": id, "text": "Search " + spot.name}
	if rigged.has(id):
		return {"kind": "hint", "spot": id, "text": "Rigged: " + rigged[id].name}
	for item: String in pockets:
		if not level.find_prank(item, id).is_empty():
			return {"kind": "rig", "spot": id, "item": item,
				"text": "%s + %s" % [level.raw.items[item].name, spot.name]}
	if spot.has("distraction"):
		if cooldowns.get(id, 0.0) > 0.0:
			return {"kind": "hint", "spot": id, "text": "%s: ready in %d s" % [spot.name, ceili(cooldowns[id])]}
		return {"kind": "distract", "spot": id, "text": spot.distraction.verb}
	if spot.get("hide", false):
		return {"kind": "hide", "spot": id, "text": "Hide: " + spot.name}
	if spot.get("exit", false):
		if score >= int(level.raw.medals.bronze):
			return {"kind": "exit", "spot": id, "text": "Leave and finish the day"}
		return {"kind": "hint", "spot": id, "text": "Not yet. Baz isn't annoyed enough"}
	if spot.has("hint"):
		return {"kind": "hint", "spot": id, "text": spot.hint}
	return {}


func _interact() -> void:
	var option := available_action()
	match option.get("kind", ""):
		"search":
			_begin(option, SEARCH_TIME)
		"rig":
			_begin(option, RIG_TIME)
		"distract":
			_begin(option, DISTRACT_TIME)
		"hide":
			hide_blown = state in [Baz.NOTICE, Baz.CHASE] and can_see_player()
			hidden_in = option.spot
			event.emit("hide", {"spot": option.spot})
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
		"distract":
			var info: Dictionary = level.spots[id].distraction
			cooldowns[id] = float(info.cooldown)
			pending.append({"left": float(info.delay), "spot": id})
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


# --- Baz ------------------------------------------------------------------

func _set_state(new_state: Baz, duration := 0.0) -> void:
	state = new_state
	state_time = duration


func _step_pending(dt: float) -> void:
	for entry: Dictionary in pending.duplicate():
		entry.left -= dt
		if entry.left > 0.0:
			continue
		# He finishes what he is reacting to before he answers.
		if state not in [Baz.WALK, Baz.USE]:
			continue
		pending.erase(entry)
		var info: Dictionary = level.spots[entry.spot].distraction
		detour = {"spot": info.to, "label": "what's that noise?", "pose": "look", "time": info.stay,
			"facing": 1 if info.to == "front_door" else -1, "z": 0.0, "line": info.line}
		task = detour
		_set_state(Baz.WALK)
		event.emit("lured", {"spot": entry.spot, "line": info.line})


func _step_baz(dt: float) -> void:
	baz.moving = false
	state_time = maxf(0.0, state_time - dt)
	if state in [Baz.WALK, Baz.USE, Baz.SUSPICIOUS, Baz.SEARCH, Baz.CHECK]:
		if can_see_player():
			times_spotted += 1
			_set_state(Baz.NOTICE, NOTICE_TIME)
			_remember_player()
			_face(player.pos().x)
			event.emit("spotted", {})
			return
		if state in [Baz.WALK, Baz.USE] and _hears_player():
			noise_x = player.x
			_set_state(Baz.SUSPICIOUS, 1.9)
			event.emit("suspicious", {})
			return
	match state:
		Baz.WALK:
			var spot: Dictionary = level.spots[task.spot]
			var before := baz.x
			var arrived := baz.travel(int(spot.floor), spot.x, BAZ_WALK * dt)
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
			if state_time == 0.0:
				unseen_time = 0.0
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
				var was_use: bool = reaction.trigger == "use"
				reaction = {}
				event.emit("recovered", {})
				if was_use:
					_next_task()
				else:
					_resume()
		Baz.GLOAT:
			if state_time == 0.0:
				_resume()


func _resume() -> void:
	# Walking back to the current task restarts it if he had wandered off.
	_set_state(Baz.USE if use_left > 0.0 and _at_task() else Baz.WALK)
	if state == Baz.USE:
		baz.facing = int(task.facing)


func _at_task() -> bool:
	var spot: Dictionary = level.spots[task.spot]
	return baz.link.is_empty() and baz.floor_index == int(spot.floor) and absf(baz.x - spot.x) < 0.05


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
## to think. Running after someone also leaves no time to look.
func would_notice(prank: Dictionary) -> bool:
	return wary.has(prank.category) and fuming == 0.0 and state != Baz.CHASE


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
	fuming = FUME_TIME
	wary[prank.category] = true
	var before := medal()
	var gained := roundi(prank.points * multiplier())
	score += gained
	landed.append(prank.name)
	reaction = prank
	use_left = 0.0
	# Settle the state before telling anyone, so listeners never see half of it.
	if prank.has("throw_to"):
		throw_from = baz.pos()
		_set_state(Baz.THROWN, 1.1)
	else:
		_set_state(Baz.REACT, prank.time)
	event.emit("prank", {"prank": prank, "gained": gained, "chain": chain, "multiplier": multiplier()})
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
	return throw_from.lerp(goal, 1.0 - state_time / 1.1)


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
	if baz.facing * gap.x < -0.2:
		return false
	if player.link.is_empty() and baz.link.is_empty():
		if player.floor_index != baz.floor_index:
			return false
		return player.room_id() == baz.room_id() or absf(gap.x) < DOORWAY_SIGHT
	if gap.length() > LINK_SIGHT:
		return false
	if not player.link.is_empty() and not baz.link.is_empty():
		return player.link.id == baz.link.id
	var on_link := baz if player.link.is_empty() else player
	var on_floor := player if player.link.is_empty() else baz
	# Only the half of the link nearest that floor is in view.
	return on_floor.floor_index == (int(on_link.link.a[0]) if on_link.t < 0.5 else int(on_link.link.b[0]))


func _hears_player() -> bool:
	if not player.moving or sneaking or safe_time > 0.0 or _task_flag("deaf"):
		return false
	if not player.link.is_empty() or not baz.link.is_empty():
		return false
	var radius := SLEEP_HEARING if _task_flag("blind") else HEARING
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
	if reachable and safe_time == 0.0 and player.pos().distance_to(baz.pos()) < CATCH_RANGE:
		_catch()
		return
	var before := baz.x
	var arrived := baz.travel(last_seen.floor, last_seen.x, BAZ_CHASE * dt)
	if _crossed_trap(before):
		return
	if arrived and not can_see_player():
		_set_state(Baz.SEARCH, LOOK_AROUND_TIME)
		event.emit("searching", {})


func _catch() -> void:
	times_caught += 1
	lives -= 1
	hidden_in = ""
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
		"time_left": time_left,
	}
	event.emit("finished", result)
