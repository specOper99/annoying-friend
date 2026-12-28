extends SceneTree
## Draws every pose of both characters side by side:
##   godot --path . --script res://tests/poses.gd -- <outdir>
const BAZ := ["idle", "walk", "run", "sit", "eat", "phone", "brush", "shower", "sleep", "look", "notice", "check", "gloat", "burn", "stuck_sit", "stuck_phone", "splat", "blue", "slip", "tumble"]
const PLAYER := ["idle", "walk", "sneak", "crouch", "climb", "work", "cheer"]

const MORE := [["landlady", "idle"], ["landlady", "walk"], ["landlady", "inspect"], ["landlady", "scold"], ["landlady", "gasp"], ["landlady", "slip"], ["driver", "idle"], ["driver", "walk"], ["driver", "gasp"],
	["cat", "idle"], ["cat", "walk"], ["cat", "loaf"], ["cat", "sit"], ["cat", "flee"], ["cat", "slip"], ["baz", "sheepish"]]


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
