extends SceneTree
## The browser version loads its pictures through PictureLoader. They have to
## look like the imported ones that every other version uses:
##   godot --headless --path . --script res://tests/pictures.gd


func _initialize() -> void:
	var loader := PictureLoader.new()
	var checks := 0
	var failed := 0
	for folder in ["", "cards", "menus", "people", "house", "cabin", "camp", "gym", "train", "safari"]:
		var at := "res://assets/".path_join(folder)
		for file in DirAccess.get_files_at(at):
			if file.get_extension() != "webp":
				continue
			var path := at.path_join(file)
			var usual: Image = (load(path) as Texture2D).get_image()
			var ours: Image = (loader._load(path, path, false, 0) as Texture2D).get_image()
			var wrong := ""
			if ours.get_size() != usual.get_size() or ours.has_mipmaps() != usual.has_mipmaps():
				wrong = "another size, or smaller copies where there were none"
			else:
				# The colour of what is see-through does not count, nor, because of
				# the shrinking, the little noise that the import adds.
				for picture: Image in [usual, ours]:
					picture.clear_mipmaps()
					picture.convert(Image.FORMAT_RGBA8)
					picture.premultiply_alpha()
					picture.resize(48, 48, Image.INTERPOLATE_TRILINEAR)
				var off: float = usual.compute_image_metrics(ours, false).mean
				if off > 2.0:
					wrong = "%.2f of 255 off" % off
			checks += 1
			if wrong != "":
				failed += 1
				print("FAIL: ", path, ": ", wrong)
	print("%d picture checks, %d failed" % [checks, failed])
	quit(0 if checks > 0 and failed == 0 else 1)
