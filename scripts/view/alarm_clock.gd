class_name AlarmClock
extends TextureRect
## What is left of the day, on the face of an alarm clock. It rings at the end.

const WIDE := 104.0
const MIDDLE := Vector2(0.5, 0.558) # of its face, in parts of the picture
const FACE := 0.262

var left := 1.0
var hurry := false
var ringing := 0.0


func _init() -> void:
	texture = load(Stationery.ART % "clock")
	expand_mode = EXPAND_IGNORE_SIZE
	size = Vector2(WIDE, WIDE)
	pivot_offset = size * MIDDLE
	mouse_filter = MOUSE_FILTER_IGNORE


func follow(new_left: float, late: bool, delta: float) -> void:
	hurry = late
	ringing = ringing + delta if late else 0.0
	# A short rattle every second
	rotation = sin(ringing * 70.0) * 0.07 * maxf(0.0, 1.0 - fmod(ringing, 1.0) * 2.5) if late else 0.0
	if absf(new_left - left) > 0.0005:
		left = new_left
		queue_redraw()


func _draw() -> void:
	var c := size * MIDDLE
	var r := WIDE * FACE
	var tone := Hud.PINK if hurry else Color("3f8f8a")
	if left > 0.01:
		var wedge := PackedVector2Array([c])
		for i in 49:
			wedge.append(c + Vector2.UP.rotated(-TAU * left * i / 48.0) * (r - 6.0))
		draw_colored_polygon(wedge, Color(tone, 0.55))
	var tip := c + Vector2.UP.rotated(-TAU * left) * (r - 3.0)
	draw_line(c + Vector2(1, 2), tip + Vector2(1, 2), Color(Hud.INK, 0.25), 4.0, true)
	draw_line(c, tip, Hud.INK, 4.0, true)
	draw_circle(c, 4.5, Hud.INK, true, -1.0, true)
	draw_circle(c, 2.0, Hud.GOLD, true, -1.0, true)
