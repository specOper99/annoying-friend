class_name Door
extends RefCounted
## An inside door. It opens for whoever walks up to it and falls shut behind
## them. Shut doors block sight; a wedged one also holds people up.

const NEAR := 0.8
const STAY_OPEN := 0.7
const ARM := 0.5 # how close someone gets to a door that will not budge
const WEDGE_HOLDS := 2.6 # seconds of shoving
const WEDGE_AGAIN := 22.0

var id: String
var floor_index: int
var x: float
var open_left := 0.0
var swing := 1 # the way it opens: +1 to the right, -1 to the left
var wedged := false
var hold_left := 0.0
var cooldown := 0.0


func _init(spot: Dictionary) -> void:
	id = spot.id
	floor_index = int(spot.floor)
	x = spot.x


func is_shut() -> bool:
	return open_left <= 0.0


func stands_between(on_floor: int, x1: float, x2: float) -> bool:
	return on_floor == floor_index and minf(x1, x2) < x and x < maxf(x1, x2)


func is_reached_by(actor: Actor, distance: float) -> bool:
	return actor.link.is_empty() and actor.floor_index == floor_index and absf(actor.x - x) < distance


func let_go() -> void:
	wedged = false
	cooldown = WEDGE_AGAIN
