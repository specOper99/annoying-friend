class_name Actor
extends RefCounted
## Someone who walks along floors and takes stairs or ladders between them.
## While on a link, `t` runs from 0 at end A to 1 at end B.

var level: LevelData
var is_player: bool
var floor_index: int
var x: float
var facing := -1
var link: Dictionary = {}
var t := 0.0
var moving := false
var held := false # pushing against a wedged door
var bounds: Array = [] # overrides the walkable stretch of each floor


func _init(level_data: LevelData, player: bool, start: Array) -> void:
	level = level_data
	is_player = player
	place(int(start[0]), start[1])


func place(new_floor: int, new_x: float) -> void:
	floor_index = new_floor
	x = new_x
	link = {}


func pos() -> Vector2:
	if link.is_empty():
		return Vector2(x, floor_index * LevelData.FLOOR_HEIGHT)
	return _end(true).lerp(_end(false), t)


func _end(a: bool) -> Vector2:
	var end: Array = link.a if a else link.b
	return Vector2(end[1], end[0] * LevelData.FLOOR_HEIGHT)


func room_id() -> String:
	return "" if not link.is_empty() else str(level.room_at(floor_index, x).get("id", ""))


func enter_link(new_link: Dictionary, from_a: bool) -> void:
	link = new_link
	t = 0.0 if from_a else 1.0


func move_x(amount: float) -> void:
	if amount == 0.0:
		return
	facing = 1 if amount > 0 else -1
	var limits := bounds if not bounds.is_empty() else level.bounds_on(floor_index)
	var before := x
	x = clampf(x + amount, limits[0], limits[1])
	moving = x != before # leaning on a wall makes no footsteps


## dir +1 heads to end B, -1 to end A. Steps off the link on reaching an end.
func move_link(dir: int, distance: float) -> void:
	moving = true
	t = clampf(t + dir * distance / level.link_length(link), 0.0, 1.0)
	var slope: float = (link.b[1] - link.a[1]) * dir
	if absf(slope) > 0.1:
		facing = 1 if slope > 0 else -1
	if t <= 0.0 or t >= 1.0:
		var end: Array = link.a if t <= 0.0 else link.b
		place(int(end[0]), end[1])


## Moves towards a destination on any floor. Returns true once there.
func travel(dest_floor: int, dest_x: float, distance: float) -> bool:
	if not link.is_empty():
		var length := level.link_length(link)
		var via_a: float = t * length + level.route_cost(int(link.a[0]), link.a[1], dest_floor, dest_x, is_player)
		var via_b: float = (1.0 - t) * length + level.route_cost(int(link.b[0]), link.b[1], dest_floor, dest_x, is_player)
		var to_a := via_a < via_b
		if absf(via_a - via_b) < 0.01:
			# Just stepped on: both ways cost the same, so carry on across.
			to_a = t > 0.5
		move_link(-1 if to_a else 1, distance)
		return false
	if floor_index == dest_floor:
		return _walk_to(dest_x, distance)
	var hop := level.best_link(floor_index, x, dest_floor, dest_x, is_player)
	if hop.link.is_empty():
		return true
	var near: Array = hop.link.a if hop.from_a else hop.link.b
	if _walk_to(near[1], distance):
		enter_link(hop.link, hop.from_a)
	return false


func _walk_to(dest_x: float, distance: float) -> bool:
	var gap := dest_x - x
	if absf(gap) > 0.001:
		move_x(clampf(gap, -distance, distance))
	return absf(dest_x - x) <= 0.02
