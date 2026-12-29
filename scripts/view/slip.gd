class_name Slip
extends PanelContainer
## A slip of paper as big as what is written on it.

const PADS := 14.0

var paper: StyleBoxTexture


func _init(kind := "slip", pad := Vector2(16, 9)) -> void:
	mouse_filter = MOUSE_FILTER_IGNORE
	var room := StyleBoxEmpty.new()
	room.content_margin_left = pad.x
	room.content_margin_right = pad.x
	room.content_margin_top = pad.y
	room.content_margin_bottom = pad.y
	add_theme_stylebox_override("panel", room)
	paper = StyleBoxTexture.new()
	paper.texture = load(Stationery.ART % kind)
	paper.set_texture_margin_all(40)


## The picture has a clear edge for its shadow, which lies outside the slip.
func _draw() -> void:
	draw_set_transform(Vector2(-PADS, -PADS), 0.0, Vector2.ONE / Stationery.SHARP)
	draw_style_box(paper, Rect2(Vector2.ZERO, (size + Vector2.ONE * PADS * 2.0) * Stationery.SHARP))


## Something stuck on it, out of the way of the words.
func stick(picture: String, at: Vector2, scale_by := 1.0) -> TextureRect:
	var layer := Control.new()
	layer.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(layer)
	return Stationery.picture(layer, picture, at, scale_by)
