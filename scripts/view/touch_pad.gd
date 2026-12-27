class_name TouchPad
extends Control
## On-screen buttons, shown only once a finger touches the screen.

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
	}


func _input(input_event: InputEvent) -> void:
	if not is_visible_in_tree():
		held.clear()
		return
	if input_event is InputEventScreenTouch:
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
	var names := {"left": "<", "right": ">", "up": "Up", "down": "Down", "act": "Act", "sneak": "Sneak", "mix": "Mix"}
	for id: String in buttons:
		var b: Vector3 = buttons[id]
		var lit := down(id) or (id == "sneak" and sneak_on)
		draw_circle(Vector2(b.x, b.y), b.z, Color(1, 0.8, 0.3, 0.75) if lit else Color(0.2, 0.12, 0.07, 0.6))
		draw_arc(Vector2(b.x, b.y), b.z, 0, TAU, 40, Color(0.85, 0.65, 0.35, 0.9), 3.0, true)
		draw_string(font, Vector2(b.x - b.z, b.y + 7), names[id], HORIZONTAL_ALIGNMENT_CENTER, b.z * 2, 22, Color.WHITE)
