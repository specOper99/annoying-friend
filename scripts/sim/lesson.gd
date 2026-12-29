class_name Lesson
extends RefCounted
## The tutorial: looks at a day and says what to do next. Baz sleeps until both
## pranks are set and you are hidden, so nothing can go wrong before that.
## Every step is read from the state of the day, so undoing one brings it back.

const FILE := "res://data/levels/lesson.json"
const STEPS := ["walk", "search", "glue", "stairs", "marbles", "hide", "watch", "chain", "leave"]
const HIDING_PLACE := "curtain"

var sim: GameSim
var awake := false


func _init(day: GameSim) -> void:
	sim = day


## Call after every step of the day.
func follow() -> void:
	if not awake and sim.hidden_in != "" and _all_set():
		awake = true
		sim.use_left = 0.0


func _all_set() -> bool:
	return sim.rigged.has("couch") and sim.rigged.has("stair_top")


func step() -> String:
	if awake:
		if sim.landed.size() >= 2 or sim.rigged.is_empty():
			return "leave"
		return "watch" if sim.landed.is_empty() else "chain"
	if not sim.stock.shelf.is_empty():
		return "search" if sim.player.floor_index == 0 and absf(sim.player.x - sim.level.spots.shelf.x) <= GameSim.REACH else "walk"
	if not sim.rigged.has("couch"):
		return "glue"
	if not sim.rigged.has("stair_top"):
		return "marbles" if sim.player.floor_index == 1 and sim.player.link.is_empty() else "stairs"
	return "hide"


## He is after you, which comes before any lesson.
func in_trouble() -> bool:
	return sim.state in [GameSim.Baz.NOTICE, GameSim.Baz.CHASE] and sim.hidden_in == ""


## What to do, naming the keys, the buttons on the screen or what to click.
func text(touch: bool, mouse := false) -> String:
	if in_trouble():
		return "He saw you! Run to another room and hide."
	if mouse and not touch:
		var click := _click_text()
		if click != "":
			return click
	var act := "Tap Act" if touch else "Press E"
	match step():
		"walk":
			return "Baz is asleep upstairs. Walk to the toy shelf: %s." % ("hold < or >" if touch else "A and D")
		"search":
			return "%s to search it." % act
		"glue":
			return "Glue and marbles! Walk to his favourite couch.\n%s to glue it." % act
		"stairs":
			return "Now the marbles. Go to the stairs and climb: %s." % ("hold Up" if touch else "hold W")
		"marbles":
			return "He can hear footsteps when he's awake. %s to sneak.\nThen %s to drop the marbles at the top step." % ["Tap Sneak" if touch else "Hold Shift", act.to_lower().replace(" e", " E").replace(" act", " Act")]
		"hide":
			if sim.player.floor_index > 0:
				return "Both pranks are set. Go back down: %s." % ("hold Down" if touch else "hold S")
			return "Hide before he wakes up. %s at the curtain." % act
		"watch":
			return "Here he comes. Stay hidden and watch."
		"chain":
			return "He's fuming! A prank that lands now is worth more."
	return "That's a chain! He's stuck, so come out now\nand leave by the front door."


func _click_text() -> String:
	match step():
		"walk", "search":
			return "Baz is asleep upstairs.\nClick the toy shelf to walk over and search it."
		"glue":
			return "Glue and marbles!\nClick his favourite couch to glue it."
		"stairs":
			return "Now the marbles. Click the stairs to go up."
		"marbles":
			return "He can hear footsteps when he's awake, but not a right-click: that's sneaking.\nClick the top step to drop the marbles."
		"hide":
			if sim.player.floor_index > 0:
				return "Both pranks are set. Click the stairs to go back down."
			return "Hide before he wakes up. Click the curtain."
	return ""


## The spot to point at, or "" for none.
func target() -> String:
	if in_trouble():
		return ""
	return {"walk": "shelf", "search": "shelf", "glue": "couch", "stairs": "stair_top", "marbles": "stair_top", "hide": HIDING_PLACE, "leave": sim.level.entrance}.get(step(), "")


## Where to point: the spot, or the stairs that lead to its floor.
func arrow() -> Array:
	var id := target()
	if id == "" or sim.hidden_in != "" and step() != "leave":
		return []
	var spot: Dictionary = sim.level.spots[id]
	var p := sim.player
	if not p.link.is_empty() or p.floor_index == int(spot.floor):
		return [int(spot.floor), spot.x]
	var stairs: Dictionary = sim.level.raw.links[0]
	return stairs.a if p.floor_index == 0 else stairs.b
