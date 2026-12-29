class_name WashingLine
extends Control
## The string along the title screen that the postcards hang from.

const SAG := 14.0
const HIGH := 34.0 # from the top of this control to the pegs at the ends

var cards: Array[Postcard] = []


func _ready() -> void:
	resized.connect(_hang)
	_hang.call_deferred()


func hang(card: Postcard) -> void:
	add_child(card)
	cards.append(card)


func _height(x: float) -> float:
	var k := x / maxf(1.0, size.x) * 2.0 - 1.0
	return HIGH + SAG * (1.0 - k * k)


## The cards share the width evenly, however many there are.
func _hang() -> void:
	var gap := minf(270.0, (size.x - 40.0) / maxi(1, cards.size()))
	for i in cards.size():
		var x := size.x / 2.0 + (i - (cards.size() - 1) / 2.0) * gap
		cards[i].position = Vector2(x - cards[i].size.x / 2.0, _height(x) - 4.0)
	queue_redraw()


func _draw() -> void:
	var line := PackedVector2Array()
	for i in 65:
		var x := size.x * i / 64.0
		line.append(Vector2(x, _height(x)))
	var under := line.duplicate()
	for i in under.size():
		under[i].y += 4.0
	draw_polyline(under, Color(Stationery.SHADOW, 0.35), 4.0, true)
	draw_polyline(line, Color("8a5a34"), 4.0, true)
	draw_polyline(line, Color("e8c48c"), 2.0, true)
