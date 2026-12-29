class_name Glyph
extends Control
## Small drawn symbols: a clock that empties, a heart, a medal, a star, and the
## parts of a mouse.

var kind: String
var value := 1.0
var tone := Color.WHITE


func _init(what: String, wide: float) -> void:
	kind = what
	custom_minimum_size = Vector2(wide, wide)
	size_flags_vertical = SIZE_SHRINK_CENTER
	mouse_filter = MOUSE_FILTER_IGNORE


static func medal(name: String, wide: float) -> Glyph:
	var one := Glyph.new("medal", wide)
	one.show_value(1.0, Hud.MEDALS[name])
	return one


func show_value(new_value: float, color: Color) -> void:
	if absf(new_value - value) > 0.001 or color != tone:
		value = new_value
		tone = color
		queue_redraw()


static func draw_medal(on: CanvasItem, at: Vector2, r: float, color: Color, won: bool) -> void:
	on.draw_circle(at, r, Color("22141099") if not won else color.darkened(0.45), true, -1.0, true)
	on.draw_circle(at, r * 0.8, color if won else color.darkened(0.35), true, -1.0, true)
	on.draw_circle(at, r * 0.58, color.lightened(0.25) if won else color.darkened(0.2), true, -1.0, true)
	var star := PackedVector2Array()
	for i in 10:
		var a := -PI / 2 + i * TAU / 10
		star.append(at + Vector2(cos(a), sin(a)) * r * (0.5 if i % 2 == 0 else 0.22))
	on.draw_colored_polygon(star, color.darkened(0.45) if won else color.darkened(0.55))


func _draw() -> void:
	var c := size / 2
	var r := custom_minimum_size.x / 2
	match kind:
		"medal":
			draw_medal(self, c, r, tone, true)
		"clock":
			draw_circle(c, r, Color(1, 0.9, 0.8, 0.12), true, -1.0, true)
			var wedge := PackedVector2Array([c])
			for i in 41:
				var a := -PI / 2 - TAU * value * i / 40.0
				wedge.append(c + Vector2(cos(a), sin(a)) * (r - 4))
			if value > 0.01:
				draw_colored_polygon(wedge, Color(tone, 0.85))
			draw_arc(c, r - 1, 0, TAU, 40, Color(Hud.CREAM, 0.8), 2.0, true)
			draw_circle(c, 3.0, Hud.INK, true, -1.0, true)
		"heart":
			var shape := PackedVector2Array()
			for i in 28:
				var t := TAU * i / 28.0
				shape.append(c + Vector2(16 * pow(sin(t), 3), -(13 * cos(t) - 5 * cos(2 * t) - 2 * cos(3 * t) - cos(4 * t))) * r / 16.0)
			draw_colored_polygon(shape, tone if value > 0.5 else Color(1, 0.9, 0.8, 0.14))
		"star":
			var points := PackedVector2Array()
			for i in 10:
				var a := -PI / 2 + i * TAU / 10
				points.append(c + Vector2(cos(a), sin(a)) * r * (1.0 if i % 2 == 0 else 0.48))
			draw_colored_polygon(points, tone)
		"mouse_left", "mouse_right", "wheel":
			_draw_mouse(c, r)


func _draw_mouse(c: Vector2, r: float) -> void:
	var body := StyleBoxFlat.new()
	body.bg_color = Color("fff8e6")
	body.border_color = Color("5a3426")
	body.set_border_width_all(2)
	body.set_corner_radius_all(int(r * 0.62))
	var wide := r * 1.3
	var tall := r * 1.86
	var corner := c - Vector2(wide, tall) / 2.0
	draw_style_box(body, Rect2(corner, Vector2(wide, tall)))
	if kind != "wheel":
		var lit := StyleBoxFlat.new()
		lit.bg_color = Hud.PINK
		if kind == "mouse_left":
			lit.corner_radius_top_left = int(r * 0.5)
		else:
			lit.corner_radius_top_right = int(r * 0.5)
		draw_style_box(lit, Rect2(corner + Vector2(2 if kind == "mouse_left" else wide / 2.0, 2), Vector2(wide / 2.0 - 2, tall * 0.42 - 2)))
	draw_line(corner + Vector2(2, tall * 0.42), corner + Vector2(wide - 2, tall * 0.42), Color("5a3426"), 2.0)
	draw_line(corner + Vector2(wide / 2.0, 2), corner + Vector2(wide / 2.0, tall * 0.42), Color("5a3426"), 2.0)
	var wheel := StyleBoxFlat.new()
	wheel.bg_color = Hud.PINK if kind == "wheel" else Color("5a3426")
	wheel.set_corner_radius_all(3)
	var half := Vector2(3.5, 6.5) if kind == "wheel" else Vector2(2, 4)
	draw_style_box(wheel, Rect2(c + Vector2(0, -tall * 0.27) - half, half * 2.0))
