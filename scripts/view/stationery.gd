class_name Stationery
## The menus and panels are things you could pick up: enamel, paper, postcards.
## Their pictures come from art/menus.py; here they are put together.

const ART := "res://assets/menus/%s.webp"
const SHARP := 1.5 # the pictures have this many pixels to one on the screen
const SHADOW := Color(0.12, 0.04, 0.1)

static var _fonts: Dictionary = {}


## "loud" is the lettering of the logo, "hand" somebody's handwriting.
static func font(name: String) -> Font:
	if not _fonts.has(name):
		var one := FontVariation.new()
		one.base_font = load({"loud": "res://fonts/TitanOne.woff2", "hand": "res://fonts/CaveatBrush.woff2"}[name])
		one.fallbacks = [load("res://fonts/fredoka_medium.tres")]
		_fonts[name] = one
	return _fonts[name]


static func text(parent: Node, words: String, size: int, color: Color, face := "hand") -> Label:
	var l := Label.new()
	l.text = words
	l.add_theme_font_override("font", font(face))
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", color)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	parent.add_child(l)
	return l


## Text that fills several lines of a given width.
static func passage(parent: Node, words: String, size: int, color: Color, wide: float) -> Label:
	var l := text(parent, words, size, color)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.custom_minimum_size.x = wide
	l.add_theme_constant_override("line_spacing", -3)
	return l


## One of the pictures at its own size, or at `scale` times that.
static func picture(parent: Node, name: String, at := Vector2.ZERO, scale := 1.0, sharp := SHARP) -> TextureRect:
	var one := TextureRect.new()
	one.texture = load(ART % name)
	one.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	one.size = one.texture.get_size() / sharp * scale
	one.custom_minimum_size = one.size
	one.position = at
	one.mouse_filter = Control.MOUSE_FILTER_IGNORE
	parent.add_child(one)
	return one


## A plate or a key that can be any width: its ends keep their shape.
static func stretched(name: String, margin: int) -> NinePatchRect:
	var one := NinePatchRect.new()
	one.texture = load(ART % name)
	one.patch_margin_left = margin
	one.patch_margin_right = margin
	one.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return one


static func stretch(one: NinePatchRect, to: Vector2) -> void:
	var tall := one.texture.get_height()
	one.scale = Vector2.ONE * to.y / tall
	one.size = Vector2(to.x / one.scale.x, tall)


## A key from a keyboard, with its name on it.
static func key(parent: Node, name: String, tall := 46.0) -> Control:
	var cap := Control.new()
	cap.mouse_filter = Control.MOUSE_FILTER_IGNORE
	cap.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	cap.custom_minimum_size.y = tall
	parent.add_child(cap)
	cap.add_child(stretched("cap", 30))
	var letter := text(cap, "", 1, Color("5a3426"), "loud")
	letter.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	letter.offset_bottom = -tall * 0.09
	letter.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	letter.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	rename_key(cap, name)
	return cap


static func rename_key(cap: Control, name: String) -> void:
	var letter: Label = cap.get_child(1)
	if letter.text == name:
		return
	letter.text = name
	var tall := cap.custom_minimum_size.y
	var big := int(tall * (0.46 if name.length() == 1 else 0.38))
	letter.add_theme_font_size_override("font_size", big)
	var wide := maxf(tall, font("loud").get_string_size(name, HORIZONTAL_ALIGNMENT_LEFT, -1, big).x + tall * 0.6)
	cap.custom_minimum_size.x = wide
	stretch(cap.get_child(0), Vector2(wide, tall))


## Puts something down on the screen: it comes in a little big and crooked.
static func land(what: Control, crooked := 0.03, wait := 0.0) -> void:
	what.pivot_offset = what.size / 2.0
	var rest := what.rotation
	what.rotation = rest + crooked
	what.scale = Vector2.ONE * 1.07
	what.modulate.a = 0.0
	var move := what.create_tween().set_parallel()
	move.tween_property(what, "modulate:a", 1.0, 0.12).set_delay(wait)
	move.tween_property(what, "scale", Vector2.ONE, 0.32).set_delay(wait).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	move.tween_property(what, "rotation", rest, 0.32).set_delay(wait).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
