class_name Errand
extends RefCounted
## What a click asks for: go somewhere, then use what is there. It is carried
## out through the same input a player at the keyboard gives, so nothing is
## possible with the mouse alone, and the highlights replay it like any other.

var floor_index := 0
var x := 0.0
var spot := "" # what to use on arrival: a spot, or somebody to startle
var item := "" # what to use there, or "" to leave that to the simulation
var way: Dictionary = {} # stairs or a ladder to take from end to end
var upwards := true
var sneak := false
var done := false


static func to_floor(level: LevelData, on_floor: int, at: float) -> Errand:
	var one := Errand.new()
	one.floor_index = on_floor
	var limits := level.bounds_on(on_floor)
	one.x = clampf(at, limits[0], limits[1])
	return one


static func to_spot(level: LevelData, id: String, with := "") -> Errand:
	var one := Errand.new()
	one.spot = id
	one.item = with
	if level.spots.has(id):
		one.floor_index = int(level.spots[id].floor)
		one.x = level.spots[id].x
	return one


static func through(link: Dictionary, up: bool) -> Errand:
	var one := Errand.new()
	one.way = link
	one.upwards = up
	var end: Array = link.b if up else link.a
	one.floor_index = int(end[0])
	one.x = end[1]
	return one


## The input for the next step of the day. Sets `done` once it has all been asked.
func input(sim: GameSim) -> Dictionary:
	var wish := _wish(sim)
	if sneak and not wish.is_empty():
		wish.sneak = true
	return wish


func _wish(sim: GameSim) -> Dictionary:
	var p := sim.player
	if done or sim.finished:
		done = true
		return {}
	if sim.hidden_in != "" or sim.spying:
		done = spot != "" and spot == sim.hidden_in # only asked to come out
		return {"interact": true}
	var who := sim.bystander(spot) if spot != "" and not sim.level.spots.has(spot) else null
	if who:
		if not who.present():
			done = true
			return {}
		floor_index = who.actor.floor_index
		x = who.actor.pos().x
	if not way.is_empty():
		return _take_way(p)
	if p.link.is_empty() and p.floor_index == floor_index and absf(p.x - x) < (GameSim.REACH * 0.8 if who else 0.06):
		if spot == "":
			done = true
			return {}
		if not sim.action.is_empty():
			return {} # finish the other thing first
		done = true
		return {"interact": true, "spot": spot, "item": item}
	return _steer(sim)


func _take_way(p: Actor) -> Dictionary:
	var near: Array = way.a if upwards else way.b
	if p.link.get("id", "") == way.id:
		return {"climb": 1 if upwards else -1}
	if p.link.is_empty() and p.floor_index == floor_index:
		done = true
		return {}
	if p.link.is_empty() and p.floor_index == int(near[0]):
		if absf(p.x - near[1]) < 0.1:
			return {"climb": 1 if upwards else -1}
		return _walk(p, near[1])
	way = {} # elsewhere in the building: any way there will do
	return {}


func _steer(sim: GameSim) -> Dictionary:
	var p := sim.player
	if not p.link.is_empty():
		return {"climb": 1 if floor_index >= int(p.link.b[0]) else -1}
	if p.floor_index == floor_index:
		return _walk(p, x)
	var hop := sim.level.best_link(p.floor_index, p.x, floor_index, x, true)
	if hop.link.is_empty():
		done = true # no way there
		return {}
	var near: Array = hop.link.a if hop.from_a else hop.link.b
	if absf(near[1] - p.x) < 0.1:
		return {"climb": 1 if hop.from_a else -1}
	return _walk(p, near[1])


func _walk(p: Actor, to: float) -> Dictionary:
	# Slows down for the last few centimetres, or he would step past it.
	return {"move": clampf((to - p.x) * 20.0, -1.0, 1.0)}
