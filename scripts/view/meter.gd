class_name Meter
extends Control
## How annoyed Baz is, on a thermometer with the medals along the way. While he
## fumes it boils, and the line below the tube burns down to show how long that will last.

const SCALE := 0.92
const ART := Vector2(490, 100) # the picture, which art/menus.py calls thermo
const FROM := 62.0 # the tube in it
const TO := 440.0
const LINE := 57.0
const THICK := 13.0
const HOT := Color("e8432a")

var marks: Dictionary = {}
var top := 100.0
var words := ""
var score := 0
var shown := 0.0
var fume := 0.0
var bump := 0.0
var clock := 0.0
var won := {} # medal -> how long ago it was reached
var plate: Texture2D = load(Stationery.ART % "thermo")
var medals: Dictionary = {}


func _init() -> void:
	size = ART * SCALE
	custom_minimum_size = size
	mouse_filter = MOUSE_FILTER_IGNORE
	for medal: String in ["bronze", "silver", "gold"]:
		medals[medal] = load(Stationery.ART % medal)


func follow(new_score: int, fuming: float, new_words: String, delta: float) -> void:
	if new_score > score:
		bump = 1.0
	score = new_score
	fume = fuming
	words = new_words
	clock += delta
	bump = maxf(0.0, bump - delta * 2.0)
	shown = lerpf(shown, minf(1.0, score / top), minf(1.0, delta * 5.0))
	for medal: String in marks:
		if shown * top < marks[medal] - 1.0:
			won.erase(medal)
		else:
			won[medal] = won.get(medal, 0.0 if score > 0 and delta < 1.0 else 1.0) + delta
	queue_redraw()


func _draw() -> void:
	var shake := Vector2(sin(clock * 47.0), cos(clock * 39.0)) * (0.8 if fume > 0.0 else 0.0) + Vector2(0, -4.0 * bump * sin(bump * PI))
	draw_set_transform(shake, 0.0, Vector2.ONE * SCALE)
	draw_texture_rect(plate, Rect2(Vector2.ZERO, ART), false)
	var loud := Stationery.font("loud")
	if words == "":
		draw_string(loud, Vector2(80, 36), "Annoyance", HORIZONTAL_ALIGNMENT_LEFT, -1, 18, Hud.RED_INK)
	else:
		var hand := Stationery.font("hand")
		var tall := 23
		while tall > 14 and hand.get_string_size(words, HORIZONTAL_ALIGNMENT_LEFT, -1, tall).x > 296.0:
			tall -= 1
		draw_string(hand, Vector2(80, 36), words, HORIZONTAL_ALIGNMENT_LEFT, -1, tall, Hud.RED_INK if fume > 0.0 else Hud.FADED)
	draw_string(loud, Vector2(300, 37), str(score), HORIZONTAL_ALIGNMENT_RIGHT, 146, 22 + int(bump * 7.0), Hud.INK.lerp(HOT, bump))
	_draw_tube()
	for medal: String in marks:
		_draw_medal(medal)


func _bar(from: float, to: float, y: float, thick: float, color: Color) -> void:
	var r := thick / 2.0
	draw_circle(Vector2(from + r, y), r, color, true, -1.0, true)
	if to - from > thick:
		draw_circle(Vector2(to - r, y), r, color, true, -1.0, true)
		draw_rect(Rect2(from + r, y - r, to - from - thick, thick), color)


func _draw_tube() -> void:
	var end := lerpf(FROM + 6.0, TO, shown)
	var hot := HOT.lerp(Color("ff8a2c"), 0.5 + 0.5 * sin(clock * 9.0)) if fume > 0.0 else HOT
	hot = hot.lerp(Color.WHITE, bump * 0.45)
	_bar(FROM - 8.0, end, LINE, THICK, hot.darkened(0.28))
	_bar(FROM - 8.0, end - 1.0, LINE - 1.5, THICK - 4.0, hot)
	if fume > 0.0: # it boils
		for i in 14:
			var k := fposmod(clock * (0.5 + 0.13 * (i % 5)) + i * 0.37, 1.0)
			var x := lerpf(FROM + 4.0, end - 6.0, fposmod(i * 0.618, 1.0))
			draw_circle(Vector2(x, LINE + 5.0 - 10.0 * k), 1.2 + 1.5 * k, Color(1, 0.9, 0.7, 0.75 * (1.0 - k * k)), true, -1.0, true)
	_bar(FROM + 8.0, TO - 4.0, LINE - 4.0, 2.5, Color(1, 1, 1, 0.34)) # the glass
	if fume > 0.0:
		var half := (TO - FROM) / 2.0 * fume
		_bar((TO + FROM) / 2.0 - half, (TO + FROM) / 2.0 + half + 3.0, 81.5, 3.0, HOT)


func _draw_medal(medal: String) -> void:
	var got: bool = won.has(medal)
	var pop := 1.0 + 0.9 * maxf(0.0, 1.0 - won.get(medal, 1.0) * 2.5) if got else 1.0
	var tall := 34.0 * pop
	var box := Vector2(tall * 160.0 / 215.0, tall)
	var at := Vector2(lerpf(FROM, TO, marks[medal] / top), LINE)
	draw_texture_rect(medals[medal], Rect2(at - box * Vector2(0.5, 0.38), box), false, Color.WHITE if got else Color(0.5, 0.4, 0.4))
