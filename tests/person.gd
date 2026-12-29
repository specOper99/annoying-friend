extends "res://tests/bot.gd"
## Plays a level the way a person does: without a plan, noticing things late,
## dithering and misjudging. Many of them together show how hard a level is.

## late: seconds before they notice what Baz is up to. ahead: how many seconds
## of what he does next they can picture. sees: how far they think he can see.
## dither: longest pause between errands. guess: how far off their idea of the
## best errand is. rash: how often they just go for it. knack: how often they
## use the level's own trick at the right moment. plan: how much they care about
## one prank following on another, which is where the points are.
const SKILLS := {
	"beginner": {"late": 1.1, "ahead": 3.5, "sees": 5.0, "dither": 4.5, "guess": 1.0, "rash": 0.3, "knack": 0.3, "plan": 0.0},
	"regular": {"late": 0.6, "ahead": 8.0, "sees": 9.0, "dither": 2.2, "guess": 0.6, "rash": 0.12, "knack": 0.65, "plan": 0.5},
	"expert": {"late": 0.25, "ahead": 14.0, "sees": 20.0, "dither": 0.7, "guess": 0.25, "rash": 0.06, "knack": 0.95, "plan": 1.0},
}
const TOYS := {"lantern": "snuff", "dial": "crank", "brake": "pull", "trunk": "call", "distraction": "distract"}
const TICK := 0.35 # between two moments of a forecast

var skill: Dictionary
var rng := RandomNumberGenerator.new()
var look_in := 0.0 # until they next notice what he does
var looked := false # only just
var pause := 1.0
var forecast: Array = [] # where they expect him, every TICK
var hunted := false
var goal: Array = [] # [spot, kind]
var goal_age := 0.0
var refuge := "" # the hiding place they are making for
var away := "" # and the one they are running to
var careful := true # about this errand


func _init(game: GameSim, how: String, dice: int) -> void:
	super(game, [])
	skill = SKILLS[how]
	rng.seed = dice
	_look()


## The input for the next `dt` seconds.
func play(dt: float) -> Dictionary:
	look_in -= dt
	looked = look_in <= 0.0
	if looked:
		_look()
	goal_age += dt
	pause = maxf(0.0, pause - dt)
	var p := sim.player
	if not hunted:
		away = ""
	if hunted:
		goal = []
		refuge = ""
		return {} if sim.hidden_in != "" else _flee()
	if sim.hidden_in != "":
		refuge = ""
		if not looked or pause > 0.0:
			return {}
		goal = _choose()
		goal_age = 0.0
		return {} if goal.is_empty() else {"interact": true}
	if refuge != "":
		return _hide_in(refuge)
	if not sim.action.is_empty():
		if looked and careful and _meets(p.floor_index, p.x, sim.action.left) < minf(1.2, sim.action.left):
			return _take_cover()
		return {}
	if not goal.is_empty() and (goal_age > 16.0 or not _still(goal)):
		goal = []
	if goal.is_empty():
		if pause > 0.0:
			return _take_cover() if looked and p.link.is_empty() and _meets(p.floor_index, p.x, 1.5) < 1.5 else {}
		if not looked:
			return {}
		goal = _choose()
		goal_age = 0.0
		if goal.is_empty():
			return _take_cover()
	var spot: Dictionary = sim.level.spots[goal[0]]
	if looked and careful and _meets(int(spot.floor), spot.x, _work(goal[1])) < 3.0:
		return _take_cover()
	if p.link.is_empty() and p.floor_index == int(spot.floor) and absf(p.x - spot.x) < 0.1:
		if goal[1] == "leave":
			return {"interact": true}
		goal = []
		pause = rng.randf_range(0.1, skill.dither)
		return {"interact": true, "spot": spot.id}
	return _quietly(_steer(int(spot.floor), spot.x))


## Tiptoes where he could hear it, if they think of it.
func _quietly(steps: Dictionary) -> Dictionary:
	if careful and sim.player.link.is_empty() and forecast[0].floor == sim.player.floor_index and absf(forecast[0].x - sim.player.x) < 4.5:
		steps.sneak = true
	return steps


func _look() -> void:
	look_in = skill.late * rng.randf_range(0.5, 1.5)
	hunted = sim.state in [GameSim.Baz.NOTICE, GameSim.Baz.CHASE]
	forecast = []
	var him := Actor.new(sim.level, false, [0, 0.0])
	for key: String in ["floor_index", "x", "facing", "link", "t"]:
		him.set(key, sim.baz.get(key))
	var routine: Array = sim.level.raw.routine
	var next := sim.routine_index
	var task := sim.task
	var busy: float = {GameSim.Baz.USE: sim.use_left, GameSim.Baz.WALK: 0.0}.get(sim.state, sim.state_time)
	var at_it := sim.state == GameSim.Baz.USE
	var harmless := sim.state in [GameSim.Baz.REACT, GameSim.Baz.THROWN, GameSim.Baz.GLOAT]
	for i in ceili(skill.ahead / TICK):
		forecast.append({"floor": him.floor_index, "x": him.pos().x, "facing": him.facing, "up": not him.link.is_empty(), "room": him.room_id(),
			"wary": sim.state in [GameSim.Baz.SEARCH, GameSim.Baz.SUSPICIOUS] and i * TICK < sim.state_time, "harmless": harmless or (at_it and task.get("blind", false))})
		if busy > 0.0:
			busy -= TICK
			if busy <= 0.0:
				harmless = false
				if at_it:
					next = (next + 1) % routine.size()
					task = routine[next]
					at_it = false
			continue
		var place: Dictionary = sim.level.spots[task.spot]
		if him.travel(int(place.floor), task.get("x", place.x), sim.nerve("walk") * TICK):
			at_it = true
			busy = task.time
			him.facing = int(task.facing)


## In how many seconds he would notice them on the way there and at work, or INF.
func _meets(floor_index: int, x: float, work: float) -> float:
	var me := Actor.new(sim.level, true, [0, 0.0])
	for key: String in ["floor_index", "x", "facing", "link", "t"]:
		me.set(key, sim.player.get(key))
	var there := false
	for i in forecast.size():
		var him: Dictionary = forecast[i]
		if not him.harmless and (i > 0 or not sim.shut_door_between(me.floor_index, me.x, him.x)) and _would_see(him, me):
			return i * TICK
		if there:
			work -= TICK
			if work <= 0.0:
				return INF
		else:
			there = me.travel(floor_index, x, GameSim.PLAYER_WALK * TICK)
	return INF


func _would_see(him: Dictionary, me: Actor) -> bool:
	var gap := me.pos().x - float(him.x)
	if me.floor_index == 2 and me.link.is_empty():
		return false
	if him.up or not me.link.is_empty():
		return absf(gap) < minf(GameSim.LINK_SIGHT, skill.sees) and absf(me.pos().y - him.floor * LevelData.FLOOR_HEIGHT) < 4.0
	if me.floor_index != him.floor or sim.is_dark(me.room_id()) and absf(gap) > GameSim.DARK_SIGHT:
		return false
	if gap * him.facing < 0.0 and not him.wary:
		return absf(gap) < 0.8 # behind his back, on tiptoe
	return absf(gap) < skill.sees and (me.room_id() == him.room or absf(gap) < GameSim.DOORWAY_SIGHT)


func _work(kind: String) -> float:
	return {"search": GameSim.SEARCH_TIME, "rig": GameSim.RIG_TIME, "leave": 0.0}.get(kind, GameSim.DISTRACT_TIME)


## The nearest hiding place they can still get to unseen.
func _take_cover() -> Dictionary:
	goal = []
	if sim.player.floor_index == 2 and sim.player.link.is_empty():
		return {}
	var best := INF
	for spot: Dictionary in sim.level.raw.spots:
		if not spot.get("hide", false):
			continue
		var cost := sim.level.route_cost(sim.player.floor_index, sim.player.x, int(spot.floor), spot.x, true)
		if cost < best + 40.0 and _meets(int(spot.floor), spot.x, 0.0) < cost / GameSim.PLAYER_WALK:
			cost += 40.0
		if cost < best:
			best = cost
			refuge = spot.id
	pause = rng.randf_range(0.2, 0.5 + skill.dither)
	return _hide_in(refuge)


func _hide_in(id: String) -> Dictionary:
	var spot: Dictionary = sim.level.spots[id]
	var p := sim.player
	if p.link.is_empty() and p.floor_index == int(spot.floor) and absf(p.x - spot.x) < 0.1:
		return {"interact": true, "spot": id}
	return _quietly(_steer(int(spot.floor), spot.x))


## Away from him, and out of his sight before hiding, which is no use while he
## watches.
func _flee() -> Dictionary:
	var p := sim.player
	var seen := sim.can_see_player()
	var best := INF
	var where: Dictionary = {}
	if away != "":
		where = sim.level.spots[away]
		if absf(p.x - where.x) < 0.1 and p.floor_index == int(where.floor) and p.link.is_empty():
			away = ""
			if not seen:
				return {"interact": true, "spot": where.id}
		else:
			return _steer(int(where.floor), where.x)
	for spot: Dictionary in sim.level.raw.spots:
		if not spot.get("hide", false):
			continue
		var cost := sim.level.route_cost(p.floor_index, p.x, int(spot.floor), spot.x, true)
		if p.link.is_empty() and sim.baz.floor_index == p.floor_index:
			# The way there may lead past him.
			var first: float = spot.x
			if int(spot.floor) != p.floor_index:
				var hop := sim.level.best_link(p.floor_index, p.x, int(spot.floor), spot.x, true)
				first = hop.link.a[1] if hop.from_a else hop.link.b[1]
			if (first - p.x) * (sim.baz.pos().x - p.x) > 0.0 and absf(first - p.x) > absf(sim.baz.pos().x - p.x) - 1.0:
				cost += 40.0
		if seen and int(spot.floor) == p.floor_index and sim.level.room_at(p.floor_index, spot.x) == sim.level.room_at(p.floor_index, p.x):
			cost += 15.0
		if cost < best:
			best = cost
			where = spot
	away = where.id
	if p.link.is_empty() and p.floor_index == int(where.floor) and absf(p.x - where.x) < 0.1:
		away = ""
		return {"interact": true, "spot": where.id}
	return _steer(int(where.floor), where.x)


func _still(what: Array) -> bool:
	if what[1] == "leave":
		return true
	return sim.option_at(what[0]).get("kind", "") == what[1]


func _choose() -> Array:
	var worth := []
	var medal := sim.medal()
	var idle: bool = sim.rigged.is_empty() and sim.pockets.is_empty() and sim.stock.values().all(func(l: Array) -> bool: return l.is_empty())
	if medal == "gold" or (medal != "" and (idle or sim.time_left < 24.0 + 8.0 * skill.late)):
		return [sim.level.entrance, "leave"]
	if not sim.craftable().is_empty() and rng.randf() < skill.knack:
		sim.craft()
	for spot: Dictionary in sim.level.raw.spots:
		var option := sim.option_at(spot.id)
		var kind: String = option.get("kind", "")
		var value := 0.0
		if kind == "search":
			value = 22.0
		elif kind == "rig":
			var prank := sim.level.find_prank(option.item, spot.id)
			var in_a_row := _in_a_row(spot.id)
			value = prank.points * (1.0 + 0.5 * skill.plan * in_a_row)
			if sim.wary.has(prank.category) and sim.fuming == 0.0:
				value *= 0.45 if in_a_row > 0 else lerpf(0.45, 0.15, skill.plan)
			if prank.trigger == "land":
				value *= 0.6
		elif kind in TOYS.values():
			value = _toy(spot, kind)
		if value <= 0.0:
			continue
		var cost := sim.level.route_cost(sim.player.floor_index, sim.player.x, int(spot.floor), spot.x, true) / GameSim.PLAYER_WALK + 2.5
		if cost == INF:
			continue
		worth.append([value / cost * exp(rng.randfn(0.0, skill.guess)), spot.id, kind])
	worth.sort_custom(func(a: Array, b: Array) -> bool: return a[0] > b[0])
	careful = rng.randf() > skill.rash
	for one: Array in worth.slice(0, 7):
		var place: Dictionary = sim.level.spots[one[1]]
		if not careful or _meets(int(place.floor), place.x, _work(one[2]) + 0.5) == INF:
			return one.slice(1)
	return []


## How many of the things he does just before and after this one are rigged.
func _in_a_row(id: String) -> int:
	var routine: Array = sim.level.raw.routine
	var at := routine.find_custom(func(task: Dictionary) -> bool: return task.spot == id)
	if at < 0:
		return 1 if sim.rigged.size() > 1 else 0 # somewhere on his way
	var count := 0
	for way: int in [-1, 1]:
		for i in range(1, 3):
			if not sim.rigged.has(routine[posmod(at + way * i, routine.size())].spot):
				break
			count += 1
	return count


## What the level's own trick is worth right now.
func _toy(spot: Dictionary, kind: String) -> float:
	if rng.randf() > skill.knack:
		return 0.0
	match kind:
		"crank":
			return 45.0 if _due(spot.dial) else 0.0
		"pull":
			if sim.state == GameSim.Baz.USE and not sim.level.find_prank("brake", sim.task.spot).is_empty() and sim.use_left > 3.5:
				return 60.0
			return 0.0
		"call":
			for task: Dictionary in sim.level.raw.routine:
				var place: Dictionary = sim.level.spots[task.spot]
				if int(place.floor) == int(spot.floor) and absf(task.get("x", place.x) - spot.x) < GameSim.TRUNK and _due(task.spot, 5.0, 13.0):
					return 60.0
			return 0.0
		"snuff":
			return 8.0 if not sim.rigged.is_empty() and rng.randf() < 0.2 else 0.0
		"distract":
			return 7.0 if sim.rigged.size() > 2 and rng.randf() < 0.1 else 0.0
	return 0.0
