class_name Snore
extends Control
## Baz asleep on the logo: letters drift up from him and fade.

const LASTS := 3.6

var clock := 0.0


func _init() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE


func _process(delta: float) -> void:
	clock += delta
	queue_redraw()


func _draw() -> void:
	for i in 3:
		var k := fposmod(clock / LASTS + i / 3.0, 1.0)
		var at := Vector2(-10.0 - 34.0 * k + 7.0 * sin(k * 9.0 + i), -46.0 * k)
		var fade := smoothstep(0.0, 0.15, k) * (1.0 - smoothstep(0.65, 1.0, k))
		var tall := int(lerpf(15.0, 30.0, k))
		draw_set_transform(at, -0.25 + 0.2 * sin(k * 7.0))
		draw_string_outline(Stationery.font("loud"), Vector2.ZERO, "z", HORIZONTAL_ALIGNMENT_LEFT, -1, tall, 8, Color(Color("3a2030"), fade))
		draw_string(Stationery.font("loud"), Vector2.ZERO, "z", HORIZONTAL_ALIGNMENT_LEFT, -1, tall, Color(Color("fff0cc"), fade))
