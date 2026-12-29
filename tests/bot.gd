extends RefCounted
## Plays a level through the same inputs a person has: a list of errands, done
## in order, while steering clear of Baz. Used to prove levels are winnable.

## A day at home that ends in gold.
const HOME_PLAN := [
	["cabinet", "search"], ["couch", "rig"], ["trunk", "search"], ["desk", "search"], ["bath_door", "rig"], ["shower", "rig"],
	["cupboard", "search"], ["sink", "rig"], ["shelf", "search"], ["couch", "rig"], ["basket", "rig"], ["sink", "rig"],
	["laptop", "distract"], ["stair_top", "rig"], ["fridge", "rig"], ["craft"], ["fridge", "rig"], ["bed", "rig"], ["bed", "rig"],
	["bath_door", "rig"], ["sink", "rig"], ["toybox", "search"],
]

## A day at the seaside that ends in gold.
const SEASIDE_PLAN := [
	["bucket", "search"], ["tub", "rig"], ["crate", "search"], ["den_floor", "rig"], ["washshelf", "search"],
	["terrace_floor", "rig"], ["bin", "rig"], ["grill", "search"], ["scope", "rig"], ["freezer", "search"], ["pool", "rig"],
	["cupboard", "search"], ["armchair", "rig"], ["tackle", "search"], ["hammock", "rig"], ["suitcase", "search"],
	["craft"], ["suncream", "rig"], ["tin", "rig"], ["wash_floor", "rig"],
]

## A night in the woods that ends in gold.
const CAMP_PLAN := [
	["baitbox", "search"], ["rod", "rig"], ["cooler", "search"], ["lake", "rig"], ["campchair", "rig"],
	["larder", "search"], ["firepit", "rig"], ["van_door", "rig"], ["washbag", "search"], ["bugspray", "rig"], ["tree_door", "rig"],
	["forage", "search"], ["canopy_floor", "rig"], ["decklamp", "snuff"], ["lookout_floor", "rig"], ["chest", "search"],
	["log", "search"], ["vanbed", "rig"], ["jetty_boards", "rig"],
]

## A morning at the gym that ends in gold.
const GYM_PLAN := [
	["powders", "search"], ["fridge", "search"], ["gascart", "search"], ["gymball", "rig"], ["spashelf", "search"], ["craft"],
	["plunge", "rig"], ["steamdial", "crank"], ["sportsbag", "search"], ["bronzer", "rig"], ["ballbin", "rig"],
	["chalkbowl", "search"], ["dumbbells", "rig"], ["locker_door", "rig"], ["blender", "rig"], ["treaddial", "crank"],
	["spa_door", "rig"], ["beltdial", "crank"], ["netcrate", "search"], ["bar_floor", "rig"],
]

## A night on the train that ends in gold.
const TRAIN_PLAN := [
	["writingdesk", "search"], ["shoeshine", "search"], ["van_floor", "rig"], ["knitting", "search"], ["basin", "rig"],
	["sleeper_door", "rig"], ["basin", "rig"], ["lounge_rug", "rig"], ["linen", "rig"], ["cord_wash", "pull", "berth"],
	["lounge_door", "rig"], ["sideboard", "search"], ["cord_van", "pull", "basin"], ["linen", "rig"], ["larderbox", "search"],
	["wedcake", "rig"], ["lounge_rug", "rig"], ["diner_aisle", "rig"], ["wingchair", "rig"], ["lounge_door", "rig"], ["sleeper_door", "rig"],
	["snowdrift", "search"], ["berth", "rig"], ["sleeper_door", "rig"], ["cord_wash", "pull", "trolley"], ["cord_wash", "pull", "basin"],
	["cord_van", "pull", "yourcase"], ["lounge_door", "rig"], ["showerstall", "until", "stargazer"], ["diner_aisle", "rig"],
	["spicerack", "search"], ["cord_van", "pull", "basin"], ["lounge_rug", "rig"], ["diner_aisle", "rig"], ["linen", "rig"],
	["cord_van", "pull", "supper"],
]

## An afternoon at the lodge that ends in gold.
const SAFARI_PLAN := [
	["bootscraper", "search"], ["stewpot", "rig"], ["bucket_veranda", "call", "buffet"], ["toolbench", "search"], ["washstand", "search"],
	["bucket_veranda", "rig"], ["pantryshelf", "search"], ["bucket_hatch", "rig"], ["breadbin", "search"], ["stewpot", "rig"],
	["shed_floor", "rig"], ["haybale", "rig"], ["netbed", "rig"], ["coppertub", "rig"], ["jeep", "rig"], ["craft"], ["bucket_hatch", "rig"],
	["cook_door", "rig"], ["lilypond", "rig"], ["shed_door", "rig"], ["tent_door", "rig"], ["bucket_hatch", "rig"],
	["bucket_hatch", "call", "stewpot"], ["tent_door", "rig"], ["stewpot", "rig"], ["bucket_hatch", "call", "stewpot"],
	["bucket_bath", "rig"], ["travelchest", "search"], ["beehive", "search"], ["bucket_veranda", "rig"], ["cook_floor", "rig"],
	["fanchair", "rig"], ["bucket_hatch", "rig"], ["bucket_veranda", "call", "buffet"], ["lilypond", "rig"], ["terrarium", "search"],
]

var sim: GameSim
var errands: Array # [spot, what to do there], and for "pull" and "until" his errand to wait for
var index := 0


func _init(game: GameSim, list: Array) -> void:
	sim = game
	errands = list


func input() -> Dictionary:
	if index >= errands.size():
		# Everything is set: sit tight until he has walked into enough of it.
		if sim.medal() == "gold" or sim.rigged.is_empty():
			return _go(sim.level.entrance, true)
		return {} if sim.hidden_in != "" or sim.player.floor_index == 2 else _dodge()
	var errand: Array = errands[index]
	if errand[0] == "craft":
		index += 1
		return {"craft": true}
	var spot: Dictionary = sim.level.spots[errand[0]]
	var wants: String = errand[1]
	# Move on once the errand's effect is visible in the world.
	match wants:
		"search":
			if sim.stock[spot.id].is_empty() or sim.pockets.size() >= GameSim.POCKETS:
				index += 1
				return {}
		"rig":
			if sim.rigged.has(spot.id) or _landed_at(spot.id) or (sim.action.is_empty() and sim._best_item_for(spot.id) == ""):
				index += 1
				return {}
		"distract", "snuff", "crank":
			if sim.cooldowns.get(spot.id, 0.0) > 0.0:
				index += 1
				return {}
		"pull": # one brake for every cord, so an earlier pull does not count
			if sim.cooldowns.get(spot.id, 0.0) > GameSim.BRAKE_REST - 1.0:
				index += 1
				return {}
		"call": # one elephant for every bucket
			if sim.cooldowns.get(spot.id, 0.0) > GameSim.CALL_REST - 1.0:
				index += 1
				return {}
	if wants == "call" and (sim.cooldowns.get(spot.id, 0.0) > 0.0 or not _due(errand[2], 4.0, 9.0)):
		return _lurk(spot)
	if wants == "crank" and not _due(spot.dial):
		return _lurk(spot)
	if wants == "until": # out of the way for now
		if sim.task.spot == errand[2]:
			index += 1
		return _lurk(spot)
	if wants == "pull":
		return _dash(spot) if sim.state == GameSim.Baz.USE and sim.task.spot == errand[2] and sim.use_left > 0.6 else _lurk(spot)
	return _go(spot.id, true)


## Turning a machine up only pays off shortly before he gets to it.
func _due(machine: String, soonest := 1.0, latest := GameSim.POWER_TIME - 4.0) -> bool:
	var spot: Dictionary = sim.level.spots[machine]
	var wait := sim.level.route_cost(sim.baz.floor_index, sim.baz.x, int(spot.floor), spot.x, false) / sim.nerve("walk")
	var routine: Array = sim.level.raw.routine
	if sim.task.spot != machine:
		if sim.state != GameSim.Baz.USE or routine[(sim.routine_index + 1) % routine.size()].spot != machine:
			return false
		wait += sim.use_left
	return sim.state in [GameSim.Baz.WALK, GameSim.Baz.USE] and wait > soonest and wait < latest


## Straight there, while he is busy elsewhere.
func _dash(spot: Dictionary) -> Dictionary:
	var p := sim.player
	if sim.hidden_in != "":
		return {"interact": true}
	if not sim.action.is_empty():
		return {}
	if p.link.is_empty() and p.floor_index == int(spot.floor) and absf(p.x - spot.x) < 0.08:
		return {"interact": true}
	return _steer(int(spot.floor), spot.x)


## Waits in the hiding place nearest to a spot.
func _lurk(near: Dictionary) -> Dictionary:
	var best: Dictionary = {}
	for spot: Dictionary in sim.level.raw.spots:
		if spot.get("hide", false) and spot.floor == near.floor and (best.is_empty() or absf(spot.x - near.x) < absf(best.x - near.x)):
			best = spot
	if sim.hidden_in == best.id:
		return {}
	return _go(best.id, true)


func _landed_at(spot: String) -> bool:
	for prank: Dictionary in sim.level.raw.pranks:
		if prank.spot == spot and prank.name in sim.landed and prank.item != "brake":
			return true
	return false


func _danger(floor_index: int, x: float) -> bool:
	if sim.state in [GameSim.Baz.REACT, GameSim.Baz.THROWN, GameSim.Baz.GLOAT]:
		return false
	if sim._task_flag("blind") and sim.use_left > 2.5:
		return false
	if floor_index == 2:
		return false # he cannot get up there
	if not sim.baz.link.is_empty():
		return absf(sim.baz.pos().x - x) < 6.0
	return sim.baz.floor_index == floor_index and absf(sim.baz.x - x) < 5.5


func _go(id: String, use: bool) -> Dictionary:
	var p := sim.player
	var spot: Dictionary = sim.level.spots[id]
	if sim.hidden_in != "":
		return {} if _danger(p.floor_index, p.x) else {"interact": true}
	if p.link.is_empty() and _danger(p.floor_index, p.x):
		return _dodge()
	if not sim.action.is_empty():
		return {}
	if p.link.is_empty() and p.floor_index == int(spot.floor) and absf(p.x - spot.x) < 0.08:
		return {"interact": use}
	return _steer(int(spot.floor), spot.x)


func _dodge() -> Dictionary:
	var p := sim.player
	var best: Dictionary = {}
	var best_cost := INF
	for spot: Dictionary in sim.level.raw.spots:
		if not spot.get("hide", false) or int(spot.floor) != p.floor_index:
			continue
		var cost := absf(spot.x - p.x)
		# Never run past Baz to reach a hiding place.
		if (spot.x - p.x) * (sim.baz.pos().x - p.x) > 0 and absf(spot.x - p.x) > absf(sim.baz.pos().x - p.x) - 1.5:
			cost += 50.0
		if cost < best_cost:
			best_cost = cost
			best = spot
	if best_cost >= 50.0:
		# Cornered by the ladder: use it.
		var out := INF
		for link: Dictionary in sim.level.raw.links:
			if link.kind == "ladder" and int(link.a[0]) == 0 and absf(link.a[1] - p.x) < absf(out - p.x):
				out = link.a[1]
		return _steer(1 - p.floor_index, out)
	if absf(best.x - p.x) < 0.08:
		return {"interact": true}
	return _steer(p.floor_index, best.x)


func _steer(floor_index: int, x: float) -> Dictionary:
	var p := sim.player
	if not p.link.is_empty():
		return {"climb": 1 if floor_index >= int(p.link.b[0]) else -1}
	if p.floor_index != floor_index:
		var hop := sim.level.best_link(p.floor_index, p.x, floor_index, x, true)
		var near: Array = hop.link.a if hop.from_a else hop.link.b
		if absf(near[1] - p.x) < 0.1:
			return {"climb": 1 if hop.from_a else -1}
		x = near[1]
	return {"move": clampf((x - p.x) * 20.0, -1.0, 1.0)}
