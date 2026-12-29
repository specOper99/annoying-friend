class_name Glyph
extends Control
## Small drawn symbols: a star, and the parts of a mouse.

var kind: String
var value := 1.0
var tone := Color.WHITE


func _init(what: String, wide: float) -> void:
	kind = what
	custom_minimum_size = Vector2(wide, wide)
	size_flags_vertical = SIZE_SHRINK_CENTER
	mouse_filter = MOUSE_FILTER_IGNORE


func show_value(new_value: float, color: Color) -> void:
	if absf(new_value - value) > 0.001 or color != tone:
		value = new_value
		tone = color
		queue_redraw()


func _draw() -> void:
	var c := size / 2
	var r := custom_minimum_size.x / 2
	match kind:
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
