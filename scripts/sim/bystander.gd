class_name Bystander
extends RefCounted
## Someone other than Baz: a pet, a visitor or a delivery. They follow the
## errands in the level file and set off floor traps that lie in their way.

enum Mood { AWAY, WALK, STAY, WAIT, CHAT, HURT, FLEE }

## How far outside the front door visitors appear and vanish.
const OUTSIDE := 24.5
const RUN := 3.4

var data: Dictionary
var actor: Actor
var mood := Mood.AWAY
var left := 0.0 # seconds left in STAY, WAIT, CHAT or HURT
var step := 0
var leaving := false
var chatted := false
var served := false
var called_in := false
var calm_in := 0.0 # seconds until a pet can be startled again


func _init(level: LevelData, info: Dictionary) -> void:
	data = info
	actor = Actor.new(level, false, info.get("start", [0, OUTSIDE]))
	if info.get("resident", false):
		mood = Mood.STAY
		left = info.route[0].stay
		if info.has("bounds"):
			actor.bounds = info.bounds
	else:
		actor.bounds = [level.raw.bounds[0], OUTSIDE]


## Too big to come in: she walks past behind the house, doors or no doors.
func outdoors() -> bool:
	return data.get("outdoors", false)


func present() -> bool:
	return mood != Mood.AWAY


## Visitors only count once they are through the door.
func inside() -> bool:
	return present() and actor.pos().x < 20.0


func come() -> void:
	actor.place(0, OUTSIDE)
	actor.facing = -1
	mood = Mood.WALK
	step = 0
	leaving = false
	chatted = false
	served = false
	called_in = false


func stop() -> Dictionary:
	return data.route[step]
