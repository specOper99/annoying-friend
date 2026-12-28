class_name Meter
extends Control
## How annoyed Baz is, with the medals along the way. While he fumes the end of
## the bar burns down to show how long that will last.

const WIDE := 380.0
const TALL := 46.0
const LINE := 31.0 # how far down the bar runs
const THICK := 13.0

var marks: Dictionary = {}
var top := 100.0
var score := 0
var shown := 0.0
var fume := 0.0
var bump := 0.0
var clock := 0.0


func _init() -> void:
	custom_minimum_size = Vector2(WIDE, TALL)
	mouse_filter = MOUSE_FILTER_IGNORE


func follow(new_score: int, fuming: float, delta: float) -> void:
	if new_score > score:
		bump = 1.0
	score = new_score
	fume = fuming
	clock += delta
	bump = maxf(0.0, bump - delta * 2.0)
	shown = lerpf(shown, minf(1.0, score / top), minf(1.0, delta * 5.0))
	queue_redraw()


func _bar(from: float, to: float, thick: float, color: Color) -> void:
	var r := thick / 2.0
	draw_circle(Vector2(from + r, LINE), r, color, true, -1.0, true)
	if to - from > thick:
		draw_circle(Vector2(to - r, LINE), r, color, true, -1.0, true)
		draw_rect(Rect2(from + r, LINE - r, to - from - thick, thick), color)


func _draw() -> void:
	var font := get_theme_default_font()
	draw_string(font, Vector2(0, 15), "Annoyance", HORIZONTAL_ALIGNMENT_LEFT, -1, 15, Color(Hud.CREAM, 0.75))
	draw_string(font, Vector2(0, 17), str(score), HORIZONTAL_ALIGNMENT_RIGHT, WIDE, 20 + int(bump * 5.0), Hud.CREAM.lerp(Hud.GOLD, bump))
	_bar(0, WIDE, THICK, Color(1, 0.9, 0.8, 0.13))
	var long := WIDE * shown
	if long > 1.0:
		long = maxf(long, THICK)
		var hot := Hud.PINK.lerp(Color("ff9a3c"), 0.5 + 0.5 * sin(clock * 9.0)) if fume > 0.0 else Hud.PINK
		_bar(0, long, THICK, hot.lerp(Color.WHITE, bump * 0.5))
		_bar(4, maxf(long - 4, 8), 3.0, Color(1, 1, 1, 0.28))
	if fume > 0.0:
		draw_rect(Rect2(WIDE / 2 * (1.0 - fume), TALL - 3, WIDE * fume, 3), Hud.GOLD)
	for medal: String in marks:
		Glyph.draw_medal(self, Vector2(WIDE * marks[medal] / top, LINE), 11.0, Hud.MEDALS[medal], score >= marks[medal])
