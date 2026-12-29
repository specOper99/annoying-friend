extends SceneTree
## Sorts what the export made into the parts that a browser fetches:
##   godot --headless --path . --script res://tools/pack.gd -- <folder>
## `index.pck` is what the title screen needs, `sounds.pck` follows while that is
## up, and `<level id>.pck` once someone picks that level. On the way, pictures
## go back to what they were before the import (see PictureLoader), and models
## lose the digits nobody can see. Nothing is squeezed here; xz does that better
## afterwards, all in one go. Fails if export_presets.cfg would put any of a
## level's art in the first download too.

const FINE := 8192.0 # steps in a metre, for where a corner is: 0.12 mm
const FINE_PICTURE := 16384.0 # steps across a picture: an eighth of a pixel

var good := true
var folder: String
var work: String


func _initialize() -> void:
	folder = OS.get_cmdline_user_args()[0]
	work = OS.get_temp_dir().path_join("annoying-friend-pack")
	DirAccess.make_dir_recursive_absolute(work)
	var paths: Array = (load("res://scripts/main.gd") as Script).get_script_constant_map().LEVELS
	var presets := ConfigFile.new()
	presets.load("res://export_presets.cfg")
	var left_out := Array(str(presets.get_value("preset.0", "exclude_filter")).replace(" ", "").split(","))
	var first := LevelData.load_file(paths[0])
	var shared := LevelPack.models(first)
	_first_download()
	for path: String in paths.slice(1):
		var level := LevelData.load_file(path)
		var files: Array[String] = []
		var place := "assets/%s/" % level.raw.place
		for file: String in DirAccess.get_files_at("res://" + place):
			if not file.ends_with(".import"):
				files.append(place + file)
		for model: String in LevelPack.models(level):
			if model not in shared:
				files.append_array(["assets/people/%s.glb" % model, "assets/people/%s.webp" % model, "assets/people/%s_relief.webp" % model])
		for file: String in files:
			if not left_out.any(func(filter: String) -> bool: return file.match(filter)):
				_fail("Add %s to exclude_filter in export_presets.cfg" % file)
		_pack(level.raw.id, files)
	quit(0 if good else 1)


func _fail(why: String) -> void:
	printerr(why)
	good = false


## Takes apart what Godot exported, and leaves the sounds and the imported
## pictures and models out of what goes back in.
func _first_download() -> void:
	var whole := "%s/index.pck" % folder
	var held := _contents(whole)
	var art: Array[String] = []
	var sounds: Array[String] = []
	for path: String in held.keys():
		if path.begins_with("assets/") and path.ends_with(".import"):
			var file := path.trim_suffix(".import")
			(sounds if file.begins_with("assets/sounds/") else art).append(file)
			held.erase(path)
			held.erase(_imported(file).trim_prefix("res://"))
	var from := FileAccess.open(whole, FileAccess.READ)
	var rest: Dictionary = {}
	for path: String in held:
		from.seek(held[path][0])
		rest["res://" + path] = _write("%d.part" % rest.size(), from.get_buffer(held[path][1]))
	from.close()
	_pack("index", art, rest)
	_pack("sounds", sounds)


func _pack(called: String, files: Array[String], more: Dictionary = {}) -> void:
	var pack := PCKPacker.new()
	good = pack.pck_start("%s/%s.pck" % [folder, called]) == OK and good
	for path: String in more:
		good = pack.add_file(path, more[path]) == OK and good
	for file: String in files:
		var path := "res://" + file
		match file.get_extension():
			"webp":
				_check_import(path)
				good = pack.add_file(path, path) == OK and good
			"glb":
				good = pack.add_file(path + ".import", path + ".import") == OK and good
				good = pack.add_file(_imported(file), _lighter(path)) == OK and good
			_:
				good = pack.add_file(path + ".import", path + ".import") == OK and good
				good = pack.add_file(_imported(file), _imported(file)) == OK and good
	good = pack.flush() == OK and good
	print("%s: %d files" % [called, files.size() + more.size()])


func _import_of(path: String) -> ConfigFile:
	var info := ConfigFile.new()
	if info.load(path + ".import") != OK:
		_fail("%s was never imported" % path)
	return info


func _imported(file: String) -> String:
	return _import_of("res://" + file).get_value("remap", "path", "")


## PictureLoader has to end up with what the import settings ask for.
func _check_import(path: String) -> void:
	var info := _import_of(path)
	if info.get_value("params", "mipmaps/generate") != PictureLoader.is_seen_from_afar(path) or info.get_value("params", "process/size_limit") != 0:
		_fail("%s: PictureLoader does not know these import settings" % path)


## The model without what is finer than anybody can see, not yet squeezed.
func _lighter(path: String) -> String:
	var scene: PackedScene = load(path)
	for part: Variant in scene._bundled.variants:
		if part is ArrayMesh:
			var surfaces: Array = part.get("_surfaces")
			for one: Dictionary in surfaces:
				var corners: int = one.vertex_count * 12
				var shape: PackedByteArray = one.vertex_data
				_round(shape, 0, corners, FINE)
				# Which way it faces, in 2048 steps
				for at in range(corners, shape.size(), 2):
					shape.encode_u16(at, mini(65535, roundi(shape.decode_u16(at) / 32.0) * 32))
				one.vertex_data = shape
				var picture: PackedByteArray = one.attribute_data
				if picture.size() != one.vertex_count * 8:
					_fail("%s: expected one place on the picture for each corner, and nothing else" % path)
				_round(picture, 0, picture.size(), FINE_PICTURE)
				one.attribute_data = picture
				if one.has("skin_data"):
					var skin: PackedByteArray = one.skin_data
					if skin.size() != one.vertex_count * 16:
						_fail("%s: expected four bones for each corner" % path)
					_round_weights(skin)
					one.skin_data = skin
			part.set("_surfaces", surfaces)
	var to := work.path_join(path.get_file() + ".scn")
	if ResourceSaver.save(scene, to) != OK:
		_fail("Could not write %s" % to)
	return to


func _round(bytes: PackedByteArray, from: int, to: int, steps: float) -> void:
	for at in range(from, to, 4):
		bytes.encode_float(at, roundf(bytes.decode_float(at) * steps) / steps)


## How much each of four bones pulls, in 256 steps; the strongest takes up what
## that leaves, because together they have to make one.
func _round_weights(bytes: PackedByteArray) -> void:
	for corner in range(0, bytes.size(), 16):
		var at := corner + 8
		var strongest := at
		for one in range(at, at + 8, 2):
			if bytes.decode_u16(one) > bytes.decode_u16(strongest):
				strongest = one
		var left := 65535
		for one in range(at, at + 8, 2):
			if one != strongest:
				var pull := roundi(bytes.decode_u16(one) / 256.0) * 256
				bytes.encode_u16(one, pull)
				left -= pull
		bytes.encode_u16(strongest, left)


func _write(called: String, bytes: PackedByteArray) -> String:
	var path := work.path_join(called)
	FileAccess.open(path, FileAccess.WRITE).store_buffer(bytes)
	return path


## Every file in a .pck: its path -> [where it starts, how long it is].
func _contents(path: String) -> Dictionary:
	var pack := FileAccess.open(path, FileAccess.READ)
	pack.seek(4)
	if pack.get_32() != 3:
		_fail("This version of Godot packs differently; see core/io/file_access_pack.cpp")
		return {}
	pack.seek(24)
	var base := pack.get_64()
	pack.seek(pack.get_64())
	var all: Dictionary = {}
	for i in pack.get_32():
		var file := pack.get_buffer(pack.get_32()).get_string_from_utf8()
		var at := pack.get_64()
		all[file] = [base + at, pack.get_64()]
		pack.get_buffer(20) # md5 and flags
	return all
