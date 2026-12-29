class_name LevelData
extends RefCounted
## Loads a level JSON file and answers lookups about it. Holds no play state.

const FLOOR_HEIGHT := 3.2

var raw: Dictionary
var spots: Dictionary = {}
var spot_order: Array = []
var entrance := "" # the way out for you, and in for visitors


static func load_file(path: String) -> LevelData:
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	assert(parsed is Dictionary, "Level file is missing or not valid JSON: " + path)
	var level := LevelData.new()
	level.raw = parsed
	if parsed.has("based_on"):
		level.raw = _build_on(parsed)
	for spot: Dictionary in level.raw.spots:
		level.spots[spot.id] = spot
		level.spot_order.append(spot.id)
		if spot.get("exit", false):
			level.entrance = spot.id
	return level


## The same place with other things going on: every key replaces the original's,
## and only the spots in `contents` hold anything. Nothing there distracts Baz.
static func _build_on(changes: Dictionary) -> Dictionary:
	var all: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(changes.based_on))
	all.merge(changes, true)
	for spot: Dictionary in all.spots:
		spot.erase("distraction")
		spot.erase("contains")
		if changes.contents.has(spot.id):
			spot.contains = changes.contents[spot.id]
	return all


## A line this level words in its own way, or the usual one.
func say(key: String, usual: String) -> String:
	return raw.get("lines", {}).get(key, usual)


## Returns a list of authoring mistakes; empty means the level is consistent.
func validate() -> Array[String]:
	var problems: Array[String] = []
	var items: Dictionary = raw.items
	if entrance == "":
		problems.append("there is no way out")
	for spot: Dictionary in raw.spots:
		if room_at(int(spot.floor), spot.x).is_empty():
			problems.append("spot %s is outside every room" % spot.id)
		for item: String in spot.get("contains", []):
			if not items.has(item):
				problems.append("spot %s contains unknown item %s" % [spot.id, item])
		if spot.get("door", false) and not raw.rooms.any(func(r: Dictionary) -> bool: return int(r.floor) == int(spot.floor) and r.x[1] == spot.x):
			problems.append("door %s is not between two rooms" % spot.id)
		if spot.has("distraction") and not spots.has(spot.distraction.to):
			problems.append("distraction %s leads nowhere" % spot.id)
	for prank: Dictionary in raw.pranks:
		if not items.has(prank.item):
			problems.append("prank %s needs unknown item" % prank.name)
		if not spots.has(prank.spot):
			problems.append("prank %s uses unknown spot" % prank.name)
		if prank.has("throw_to") and not spots.has(prank.throw_to):
			problems.append("prank %s throws to unknown spot" % prank.name)
		if (prank.trigger == "trunk") != spots.get(prank.spot, {}).has("trunk"):
			problems.append("prank %s is not one for a bucket" % prank.name)
		if prank.trigger not in ["use", "walk", "land", "trunk"]:
			problems.append("prank %s has unknown trigger" % prank.name)
		if not _obtainable(prank.item):
			problems.append("item %s can never be obtained" % prank.item)
	for who: Dictionary in raw.get("bystanders", []):
		for stop: Dictionary in who.route:
			if stop.has("window") and not spots.get(stop.window, {}).has("trunk"):
				problems.append("%s looks for a bucket at %s" % [who.id, stop.window])
			if not who.get("outdoors", false) and room_at(int(stop.at[0]), stop.at[1]).is_empty():
				problems.append("%s stops outside every room" % who.id)
	for spot: Dictionary in raw.spots:
		var brings: String = spot.get("distraction", {}).get("brings", "")
		if brings != "" and not raw.get("bystanders", []).any(func(w: Dictionary) -> bool: return w.id == brings):
			problems.append("distraction %s brings unknown %s" % [spot.id, brings])
	for spot: Dictionary in raw.spots:
		if spot.has("lantern") and room_at(int(spot.floor), spot.x).get("id", "") != spot.lantern:
			problems.append("lantern %s is not in %s" % [spot.id, spot.lantern])
	for spot: Dictionary in raw.spots:
		if spot.has("dial") and find_prank("power", spot.dial).is_empty():
			problems.append("dial %s has nothing to turn up" % spot.id)
	for spot: Dictionary in raw.spots:
		if spot.has("trunk") and (find_prank("trunk", spot.id).is_empty() or not raw.bystanders.any(func(w: Dictionary) -> bool:
				return w.route.any(func(stop: Dictionary) -> bool: return stop.get("window", "") == spot.id))):
			problems.append("nobody ever puts a trunk in %s" % spot.id)
	for what: String in raw.get("nerves", {}):
		if not GameSim.NERVES.has(what):
			problems.append("Baz has no such nerve as %s" % what)
	for task: Dictionary in raw.routine:
		if not spots.has(task.spot):
			problems.append("routine visits unknown spot %s" % task.spot)
	return problems


func _obtainable(item: String) -> bool:
	for spot: Dictionary in raw.spots:
		if item == "power" and spot.has("dial"):
			return true
		if item == "brake" and spot.has("brake"):
			return true
		if item == "trunk" and spot.has("trunk"):
			return true
		if item in spot.get("contains", []):
			return true
	for recipe: Dictionary in raw.recipes:
		if recipe.result == item:
			return _obtainable(recipe.a) and _obtainable(recipe.b)
	return false


func bounds_on(floor_index: int) -> Array:
	return raw.get("floor_bounds", {}).get(str(floor_index), raw.bounds)


func room_at(floor_index: int, x: float) -> Dictionary:
	for room: Dictionary in raw.rooms:
		if int(room.floor) == floor_index and x >= room.x[0] and x <= room.x[1]:
			return room
	return {}


func find_prank(item: String, spot: String) -> Dictionary:
	for prank: Dictionary in raw.pranks:
		if prank.item == item and prank.spot == spot:
			return prank
	return {}


func link_length(link: Dictionary) -> float:
	return Vector2(link.b[1] - link.a[1], (link.b[0] - link.a[0]) * FLOOR_HEIGHT).length()


## Walking distance between two places, or INF when there is no way through.
func route_cost(f1: int, x1: float, f2: int, x2: float, is_player: bool, used: Array = []) -> float:
	if f1 == f2:
		return absf(x1 - x2)
	return best_link(f1, x1, f2, x2, is_player, used).cost


## The first link to take from (f1, x1) towards (f2, x2).
func best_link(f1: int, x1: float, f2: int, x2: float, is_player: bool, used: Array = []) -> Dictionary:
	var best := {"cost": INF, "link": {}, "from_a": true}
	for link: Dictionary in raw.links:
		if link.id in used or (link.player_only and not is_player):
			continue
		for from_a: bool in [true, false]:
			var near: Array = link.a if from_a else link.b
			var far: Array = link.b if from_a else link.a
			if int(near[0]) != f1 or (from_a and link.get("down_only", false)):
				continue
			var cost: float = absf(x1 - near[1]) + link_length(link) \
				+ route_cost(int(far[0]), far[1], f2, x2, is_player, used + [link.id])
			if cost < best.cost:
				best = {"cost": cost, "link": link, "from_a": from_a}
	return best
