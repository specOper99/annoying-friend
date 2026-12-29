class_name Plate
extends Button
## A button of enamel. It grows a little under the pointer and sinks when
## pressed. One with `sure` text wants to be pressed twice.

signal sounded(sound: String)
signal agreed

const LIFT := 1.05
const PATIENCE := 3.0
const SINK := 3.0

var plate: NinePatchRect
var sure := ""
var words := ""
var asking := 0.0
var lift := 0.0
var red := false


func _init(new_words: String, color: String, size_of_text: int, new_sure := "") -> void:
	words = new_words
	text = words
	sure = new_sure
	red = color == "red"
	plate = Stationery.stretched("%s_plate" % color, 100)
	plate.show_behind_parent = true
	add_child(plate)
	add_theme_font_override("font", Stationery.font("loud"))
	add_theme_font_size_override("font_size", size_of_text)
	# The picture has clear edges, and the enamel sits a little above its middle.
	var tall := size_of_text * 3.3
	for state: String in ["normal", "hover", "pressed", "focus", "hover_pressed", "disabled"]:
		var none := StyleBoxEmpty.new()
		none.content_margin_left = tall * 0.2 + size_of_text * 0.7
		none.content_margin_right = none.content_margin_left
		none.content_margin_top = SINK if state.contains("pressed") else 0.0
		none.content_margin_bottom = tall * 0.14 - none.content_margin_top
		add_theme_stylebox_override(state, none)
	custom_minimum_size.y = tall
	var ink := Color("fff3d8") if red else Color("4a2418")
	for state: String in ["font_color", "font_hover_color", "font_pressed_color", "font_focus_color", "font_hover_pressed_color"]:
		add_theme_color_override(state, ink)
	add_theme_color_override("font_shadow_color", Color(0.25, 0.04, 0.05, 0.6) if red else Color(1, 1, 0.92, 0.55))
	add_theme_constant_override("shadow_offset_x", 0)
	add_theme_constant_override("shadow_offset_y", 2 if not red else -1)
	resized.connect(_fit)
	mouse_entered.connect(func() -> void: sounded.emit("tick"))
	pressed.connect(_pressed_once)


func _fit() -> void:
	Stationery.stretch(plate, size)
	pivot_offset = size / 2.0


func _pressed_once() -> void:
	sounded.emit("tap")
	if sure != "" and asking <= 0.0:
		custom_minimum_size = size # so that nothing jumps
		text = sure
		asking = PATIENCE
		return
	agreed.emit()


func _process(delta: float) -> void:
	var up := is_hovered() or has_focus()
	lift = move_toward(lift, 1.0 if up else 0.0, delta * 9.0)
	scale = Vector2.ONE * lerpf(1.0, LIFT, smoothstep(0.0, 1.0, lift))
	plate.position.y = SINK if button_pressed or get_draw_mode() == DRAW_PRESSED else 0.0
	plate.modulate = Color.WHITE.lerp(Color(1.13, 1.12, 1.1), lift)
	if asking > 0.0:
		asking -= delta
		rotation = sin(asking * 40.0) * 0.012 * smoothstep(PATIENCE - 0.5, PATIENCE, asking)
		if asking <= 0.0:
			text = words
