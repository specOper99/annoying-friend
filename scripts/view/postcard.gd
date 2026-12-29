class_name Postcard
extends Button
## A photograph of a level, pegged to the string along the title screen.

signal sounded(sound: String)

const FRAME := Vector2(240, 190) # the picture of the frame, on the screen
const PHOTO := Rect2(22, 24, 196, 110)
const SIZE := 0.81

var caption: Label
var photo: TextureRect
var open := false
var lift := 0.0
var clock := 0.0
var slant := 0.0


func _init(id: String, title: String, is_open: bool, medal: String, order: int) -> void:
	open = is_open
	clock = order * 1.7
	slant = [-0.022, 0.018, -0.012, 0.026, -0.02, 0.014][order % 6]
	size = FRAME * SIZE
	pivot_offset = Vector2(size.x / 2.0, 8)
	for state: String in ["normal", "hover", "pressed", "focus", "hover_pressed", "disabled"]:
		add_theme_stylebox_override(state, StyleBoxEmpty.new())
	Stationery.picture(self, "card", Vector2.ZERO, SIZE)
	photo = TextureRect.new()
	photo.texture = load("res://assets/cards/%s.webp" % id)
	photo.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	photo.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	photo.mouse_filter = MOUSE_FILTER_IGNORE
	photo.position = PHOTO.position * SIZE
	photo.size = PHOTO.size * SIZE
	add_child(photo)
	caption = Stationery.text(self, title, 18, Color("a8301c") if open else Hud.INK)
	caption.position = Vector2(PHOTO.position.x, PHOTO.end.y) * SIZE
	caption.size = Vector2(PHOTO.size.x, 34) * SIZE
	caption.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	caption.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	var peg := Stationery.picture(self, "peg", Vector2.ZERO, 0.75)
	peg.position = Vector2(size.x / 2.0 - peg.size.x / 2.0, -22)
	if medal != "":
		Stationery.picture(self, medal, Vector2(size.x - 56, -6), 0.36).rotation = 0.08
	mouse_entered.connect(func() -> void: sounded.emit("tick"))
	pressed.connect(func() -> void: sounded.emit("paper"))


func _process(delta: float) -> void:
	clock += delta
	var up := is_hovered() or has_focus()
	lift = move_toward(lift, 1.0 if up else 0.0, delta * 7.0)
	var k := smoothstep(0.0, 1.0, lift)
	rotation = lerpf(slant, 0.0, k) + sin(clock * 1.3) * 0.009 + sin(clock * 2.9) * 0.004
	scale = Vector2.ONE * ((1.1 if open else 1.0) + 0.07 * k)
	z_index = 1 if up or open else 0
	modulate = Color.WHITE if open else Color(0.84, 0.81, 0.88).lerp(Color.WHITE, k)
