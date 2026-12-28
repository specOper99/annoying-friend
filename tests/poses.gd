extends SceneTree
## Draws every pose of both characters side by side:
##   godot --path . --script res://tests/poses.gd -- <outdir> [faces]
## With `faces` it draws close-ups instead, each at a chosen moment of a pose.
const BAZ := ["idle", "walk", "run", "sit", "eat", "phone", "brush", "shower", "sleep", "look", "notice", "check", "gloat", "burn", "stuck_sit", "stuck_phone", "splat", "blue", "slip", "tumble"]
const PLAYER := ["idle", "walk", "sneak", "crouch", "climb", "work", "cheer"]

const MORE := [["landlady", "idle"], ["landlady", "walk"], ["landlady", "inspect"], ["landlady", "scold"], ["landlady", "gasp"], ["landlady", "slip"], ["driver", "idle"], ["driver", "walk"], ["driver", "gasp"],
	["cat", "idle"], ["cat", "walk"], ["cat", "loaf"], ["cat", "sit"], ["cat", "flee"], ["cat", "slip"], ["baz", "sheepish"]]

## who, pose, seconds into it, how angry he is, and what he wears if not the usual
const FACES := [["baz", "idle", 5.0, 0.0], ["baz", "sit", 3.0, 0.0], ["baz", "idle", 8.2, 0.0], ["baz", "gloat", 1.0, 0.0], ["baz", "look", 0.5, 0.0], ["baz", "notice", 0.9, 0.0],
	["baz", "soot", 0.2, 0.5], ["baz", "soot", 0.45, 0.5], ["baz", "soot", 1.2, 0.5], ["baz", "soot", 2.1, 0.5], ["baz", "soot", 2.9, 1.0], ["baz", "soot", 3.75, 1.0], ["baz", "walk", 1.0, 1.0],
	["player", "idle", 2.0, 0.0], ["player", "sneak", 1.2, 0.0], ["player", "cheer", 1.0, 0.0], ["landlady", "idle", 2.0, 0.0], ["landlady", "scold", 1.0, 0.0], ["landlady", "gasp", 0.8, 0.0],
	["driver", "idle", 2.0, 0.0], ["driver", "gasp", 0.8, 0.0], ["baz", "burn", 1.0, 1.0], ["baz", "stuck_sit", 1.1, 1.0], ["baz", "sleep", 1.0, 0.0],
	["baz", "idle", 5.0, 0.0, "campbaz"], ["baz", "glow", 1.2, 0.5, "campbaz"], ["baz", "fish", 1.0, 0.0, "campbaz"], ["ranger", "idle", 2.0, 0.0], ["ranger", "scold", 1.0, 0.0], ["ranger", "gasp", 0.8, 0.0],
	["baz", "curl", 1.2, 0.0, "gymbaz"], ["baz", "smoothie", 2.0, 0.6, "gymbaz"], ["tiny", "press", 1.0, 0.0], ["tiny", "gasp", 0.8, 0.0], ["pearl", "aerobics", 1.0, 0.0], ["coach", "idle", 2.0, 0.0]]


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var dir := OS.get_cmdline_user_args()[0]
	var world := WorldEnvironment.new()
	world.environment = Environment.new()
	world.environment.background_mode = Environment.BG_COLOR
	world.environment.background_color = Color("6b6157")
	world.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	world.environment.ambient_light_color = Color("cfd4ff")
	world.environment.ambient_light_energy = 0.42
	world.environment.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	root.add_child(world)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-42, 28, 0)
	sun.light_color = Color("ffe2bd")
	sun.light_energy = 1.0
	root.add_child(sun)
	if "faces" in OS.get_cmdline_user_args():
		await _faces(dir)
		quit()
		return
	var figures: Array = []
	var all := BAZ.map(func(p: String) -> Array: return ["baz", p]) + PLAYER.map(func(p: String) -> Array: return ["player", p]) + MORE
	for i in all.size():
		var view: Node3D = CatView.new() if all[i][0] == "cat" else CharacterView.new()
		root.add_child(view)
		view.setup(all[i][0])
		if all[i][0] == "driver":
			view.pizza.visible = all[i][1] == "walk"
		view.position = Vector3((i % 9) * 1.75, -(i / 9) * 2.4, 0)
		Mk.box(view, Vector3(1.5, 0.02, 0.5), Vector3(0, -0.01, 0), Color("4a3a2e"))
		figures.append([view, all[i][1]])
	var camera := Camera3D.new()
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	camera.size = 12.4
	camera.position = Vector3(7, -3.9, 10)
	root.add_child(camera)
	camera.make_current()
	for f in 40:
		for pair: Array in figures:
			pair[0].show_pose(pair[1], 1, 1.0 / 60.0)
		await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(dir + "/poses.png")
	quit()


func _faces(dir: String) -> void:
	for i in FACES.size():
		var row: Array = FACES[i]
		var view := CharacterView.new()
		root.add_child(view)
		view.setup.callv([row[0]] + row.slice(4))
		view.clock = 0.0
		view.position = Vector3((i % 6) * 2.0, -(i / 6) * 2.5, 0)
		Mk.box(view, Vector3(1.5, 0.02, 0.5), Vector3(0, -0.01, 0), Color("4a3a2e"))
		view.temper = row[3]
		for f in roundi(row[2] * 60.0):
			view.show_pose(row[1], 1, 1.0 / 60.0)
	var camera := Camera3D.new()
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	camera.size = 15.2
	camera.position = Vector3(5, -5.2, 10)
	root.add_child(camera)
	camera.make_current()
	for f in 30:
		await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(dir + "/faces.png")
