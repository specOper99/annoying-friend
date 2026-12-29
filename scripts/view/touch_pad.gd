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
		"pause": Vector3(300, 58, 34), # beside the clock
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
	var font := Stationery.font("loud")
	var buttons := _buttons()
	var names := {"act": "Act", "sneak": "Sneak", "mix": "Mix"}
	var ways := {"left": PI, "right": 0.0, "up": -PI / 2, "down": PI / 2}
	for id: String in buttons:
		var b: Vector3 = buttons[id]
		var lit := down(id) or (id == "sneak" and sneak_on)
		# The picture is 1.4 wide and the button in it 1.24.
		var wide := b.z * 2.0 * 1.4 / 1.24 * (0.95 if lit else 1.0)
		var at := Vector2(b.x, b.y + (3.0 if lit else 0.0))
		var tint := Color(1.0, 0.82, 0.45) if lit and id != "act" else Color(1.12, 1.1, 1.05) if lit else Color.WHITE
		draw_texture_rect(preload("res://assets/menus/red_knob.webp") if id == "act" else preload("res://assets/menus/knob.webp"), Rect2(at - Vector2(wide, wide) * Vector2(0.5, 0.465), Vector2(wide, wide)), false, Color(tint, 1.0 if lit else 0.86))
		var ink := Color("fff0cc") if id == "act" else Color("5a3426")
		if ways.has(id):
			var tip := PackedVector2Array()
			for point: Vector2 in [Vector2(0.4, 0), Vector2(-0.22, -0.36), Vector2(-0.22, 0.36)]:
				tip.append(at + point.rotated(ways[id]) * b.z)
			draw_colored_polygon(tip, ink)
		elif id == "pause":
			for side: float in [-1.0, 1.0]:
				draw_rect(Rect2(at + Vector2(side * 7.0 - 3.5, -11), Vector2(7, 22)), ink)
		else:
			draw_string(font, at + Vector2(-b.z, 8), names[id], HORIZONTAL_ALIGNMENT_CENTER, b.z * 2, 28 if id == "act" else 20, ink)
