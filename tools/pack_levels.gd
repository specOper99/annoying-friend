extends SceneTree
## Packs the art of every level but the first into build/web/<level id>.pck, so
## that the browser fetches it only once someone picks that level:
##   godot --headless --path . --script res://tools/pack_levels.gd -- <folder>
## Fails if export_presets.cfg would put any of it in the first download too.

const LevelPack := preload("res://scripts/level_pack.gd")


func _initialize() -> void:
	var main: Script = load("res://scripts/main.gd")
	var paths: Array = main.get_script_constant_map().LEVELS
	var presets := ConfigFile.new()
	presets.load("res://export_presets.cfg")
	var left_out: PackedStringArray = str(presets.get_value("preset.0", "exclude_filter")).replace(" ", "").split(",")
	var first := LevelData.load_file(paths[0])
	var shared := LevelPack.models(first)
	var good := true
	for path: String in paths.slice(1):
		var level := LevelData.load_file(path)
		var files: Array[String] = []
		var folder := "assets/%s/" % level.raw.place
		for file: String in DirAccess.get_files_at("res://" + folder):
			if not file.ends_with(".import"):
				files.append(folder + file)
		for model: String in LevelPack.models(level):
			if model not in shared:
				files.append_array(["assets/people/%s.glb" % model, "assets/people/%s.webp" % model, "assets/people/%s_relief.webp" % model])
		var pack := PCKPacker.new()
		good = pack.pck_start("%s/%s.pck" % [OS.get_cmdline_user_args()[0], level.raw.id]) == OK and good
		for file: String in files:
			if not Array(left_out).any(func(filter: String) -> bool: return file.match(filter)):
				printerr("Add %s to exclude_filter in export_presets.cfg" % file)
				good = false
			var info := ConfigFile.new()
			good = info.load("res://%s.import" % file) == OK and good
			var made: String = info.get_value("remap", "path")
			for one: String in ["res://%s.import" % file, made]:
				good = pack.add_file(one, one) == OK and good
		good = pack.flush() == OK and good
		print("%s: %d files" % [level.raw.id, files.size()])
	quit(0 if good else 1)
