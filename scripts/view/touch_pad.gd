class_name TouchPad
extends Control
## On-screen buttons, shown only once a finger touches the screen.

signal paused

var held: Dictionary = {} # touch index -> button name
var tapped: Dictionary = {} # buttons pressed since last read
var sneak_on := false
var active := false


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_IGNORE


func _buttons() -> Dictionary:
	var h := size.y
	var w := size.x
	return {
		"left": Vector3(85, h - 175, 52), "right": Vector3(305, h - 175, 52),
		"up": Vector3(195, h - 230, 46), "down": Vector3(195, h - 120, 46),
		"act": Vector3(w - 105, h - 145, 66), "sneak": Vector3(w - 245, h - 105, 46),
		"mix": Vector3(w - 225, h - 215, 40),
		"pause": Vector3(205, 44, 32), # beside the clock
	}


func _input(input_event: InputEvent) -> void:
	if not is_visible_in_tree():
		held.clear()
		return
	if input_event is InputEventScreenTouch:
		if input_event.pressed and _at(input_event.position) == "pause":
			active = true
			held.clear()
			get_viewport().set_input_as_handled()
			paused.emit()
			return
		active = true
		queue_redraw()
		held.erase(input_event.index)
		if input_event.pressed:
			var button := _at(input_event.position)
			if button != "":
				held[input_event.index] = button
				tapped[button] = true
				if button == "sneak":
					sneak_on = not sneak_on
	elif input_event is InputEventScreenDrag:
		var button := _at(input_event.position)
		if button in ["left", "right", "up", "down"]:
			held[input_event.index] = button
			queue_redraw()


func _at(point: Vector2) -> String:
	var buttons := _buttons()
	for id: String in buttons:
		var b: Vector3 = buttons[id]
		if point.distance_to(Vector2(b.x, b.y)) < b.z * 1.15:
			return id
	return ""


func down(button: String) -> bool:
	return button in held.values()


func take_tap(button: String) -> bool:
	return tapped.erase(button)


func _draw() -> void:
	if not active:
		return
	var font := get_theme_default_font()
	var buttons := _buttons()
	var names := {"act": "Act", "sneak": "Sneak", "mix": "Mix"}
	var ways := {"left": PI, "right": 0.0, "up": -PI / 2, "down": PI / 2}
	for id: String in buttons:
		var b: Vector3 = buttons[id]
		var at := Vector2(b.x, b.y)
		var lit := down(id) or (id == "sneak" and sneak_on)
		var ink := Hud.INK if lit else Hud.CREAM
		draw_circle(at + Vector2(0, 3), b.z, Color(0, 0, 0, 0.25), true, -1.0, true)
		draw_circle(at, b.z, Color(Hud.GOLD, 0.9) if lit else Color(Hud.GLASS, 0.6), true, -1.0, true)
		draw_arc(at, b.z - 1, 0, TAU, 48, Color(1, 0.86, 0.62, 0.5 if id != "act" else 0.95), 2.0 if id != "act" else 3.0, true)
		if ways.has(id):
			var tip := PackedVector2Array()
			for point: Vector2 in [Vector2(0.4, 0), Vector2(-0.22, -0.36), Vector2(-0.22, 0.36)]:
				tip.append(at + point.rotated(ways[id]) * b.z)
			draw_colored_polygon(tip, ink)
		elif id == "pause":
			for side: float in [-1.0, 1.0]:
				draw_rect(Rect2(at + Vector2(side * 7.0 - 3.5, -11), Vector2(7, 22)), ink)
		else:
			draw_string(font, at + Vector2(-b.z, 7), names[id], HORIZONTAL_ALIGNMENT_CENTER, b.z * 2, 24 if id == "act" else 18, ink)
