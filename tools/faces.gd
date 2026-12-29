extends SceneTree
## Takes the portraits of Baz for the corner of the screen, one row for each of
## his outfits and one column for each mood, into assets/faces.webp:
##   godot --path . --script res://tools/faces.gd
## With `-- cards` it takes the postcards for the title screen instead.

## pose, seconds into it, how angry
const TAKES := {"calm": ["idle", 5.0, 0.0], "seek": ["look", 0.5, 0.0], "shock": ["soot", 0.45, 0.5], "cross": ["notice", 0.9, 1.0], "smug": ["gloat", 1.0, 0.0], "asleep": ["sit", 1.0, 0.0]}


func _initialize() -> void:
	(_cards if "cards" in OS.get_cmdline_user_args() else _run).call_deferred()


func _cards() -> void:
	root.size = Vector2i(1280, 720)
	var main: Node3D = load("res://scripts/main.gd").new()
	root.add_child(main)
	for id: String in main.levels:
		main._open_level(id)
		main._begin()
		main.hud.visible = false
		main.speech.visible = false
		main.house.markers.values().map(func(marker: Node3D) -> void: marker.scale = Vector3.ONE * 0.001)
		for i in 40:
			main.speech_left = 0.0
			await process_frame
		main.set_process(false)
		main.camera.position = {"couch_dweller": Vector3(9.7, 3.9, 17.5), "seaside": Vector3(12.0, 3.6, 16.5), "camp": Vector3(11.5, 3.3, 16.0), "gym": Vector3(10.0, 3.9, 17.5), "train": Vector3(9.6, 3.7, 17.0)}[id]
		for i in 3:
			await process_frame
		await RenderingServer.frame_post_draw
		var shot := root.get_texture().get_image()
		shot.convert(Image.FORMAT_RGB8)
		shot.resize(560, 315, Image.INTERPOLATE_LANCZOS)
		shot.save_webp("res://assets/cards/%s.webp" % id, true, 0.82)
		if id == main.levels.keys()[0]: # the page shows this, blurred, while it loads
			shot.resize(192, 108, Image.INTERPOLATE_LANCZOS)
			shot.save_webp("res://web/loading.webp", true, 0.7)
		main.set_process(true)
	quit()


func _run() -> void:
	var hud: Dictionary = load("res://scripts/view/hud.gd").get_script_constant_map()
	var wide: int = hud.FACE
	var sheet := Image.create_empty(wide * hud.MOODS.size(), wide * hud.LOOKS.size(), false, Image.FORMAT_RGBA8)
	var stage := SubViewport.new()
	stage.size = Vector2i(wide, wide) * 3
	stage.transparent_bg = true
	stage.own_world_3d = true
	stage.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(stage)
	var world := WorldEnvironment.new()
	world.environment = Environment.new()
	world.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	world.environment.ambient_light_color = Color("aab4f0")
	world.environment.ambient_light_energy = 0.55
	stage.add_child(world)
	for way: Array in [[Vector3(-38, -32, 0), "ffdcb4", 1.0], [Vector3(-20, 150, 0), "8fa8ff", 0.9]]:
		var sun := DirectionalLight3D.new()
		sun.rotation_degrees = way[0]
		sun.light_color = Color(way[1])
		sun.light_energy = way[2]
		stage.add_child(sun)
	var camera := Camera3D.new()
	camera.fov = 21.5
	stage.add_child(camera)
	camera.make_current()
	for row in hud.LOOKS.size():
		for column in hud.MOODS.size():
			var take: Array = TAKES[hud.MOODS[column]]
			var view := CharacterView.new()
			stage.add_child(view)
			view.setup("baz", hud.LOOKS[row])
			view.clock = 0.0
			view.temper = take[2]
			view.rotation.y = -0.35
			for i in roundi(take[1] * 60.0):
				view.show_pose(take[0], 1, 1.0 / 60.0)
			view.blob.visible = false
			await process_frame
			var head := view.skeleton.global_transform * view.skeleton.get_bone_global_pose(view.skeleton.find_bone("head")).origin
			camera.position = head + Vector3(0.05, 0.2, 2.9)
			camera.look_at(head + Vector3(0.05, 0.16, 0))
			for i in 3:
				await process_frame
			await RenderingServer.frame_post_draw
			var shot := stage.get_texture().get_image()
			shot.convert(Image.FORMAT_RGBA8)
			shot.resize(wide, wide, Image.INTERPOLATE_LANCZOS)
			sheet.blit_rect(shot, Rect2i(0, 0, wide, wide), Vector2i(column, row) * wide)
			view.free()
	sheet.save_webp("res://assets/faces.webp", true, 0.9)
	quit()
