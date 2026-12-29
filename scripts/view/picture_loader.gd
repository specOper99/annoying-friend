class_name PictureLoader
extends ResourceFormatLoader
## In the browser version the pictures come as they are, straight from `art/`.
## What Godot would import them to is half as large again: it squeezes them a
## second time and puts smaller copies of each beside it. This loader makes
## those copies on arrival. Everywhere else the imported ones are used, because
## Godot asks this one last. tools/pack.gd decides what is packed how.


func _get_recognized_extensions() -> PackedStringArray:
	return ["webp"]


func _handles_type(type: StringName) -> bool:
	return type in [&"Texture2D", &"Texture", &"ImageTexture"]


func _get_resource_type(path: String) -> String:
	return "ImageTexture" if path.get_extension() == "webp" else ""


func _load(path: String, _original: String, _threaded: bool, _cache: int) -> Variant:
	var picture := Image.new()
	if picture.load_webp_from_buffer(FileAccess.get_file_as_bytes(path)) != OK:
		return ERR_FILE_CORRUPT
	if picture.detect_alpha() != Image.ALPHA_NONE:
		picture.fix_alpha_edges()
	if is_seen_from_afar(path):
		picture.generate_mipmaps()
	return ImageTexture.create_from_image(picture)


## What is on the stage is drawn at any size; what is on a menu only at its own.
static func is_seen_from_afar(path: String) -> bool:
	return path.trim_prefix("res://").count("/") > 1 and not path.contains("/menus/") and not path.contains("/cards/")
