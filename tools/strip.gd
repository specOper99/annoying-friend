extends SceneTree
## Draws movement as strips of film, one row for each request, and measures how
## far the feet skate over the floor while they carry weight:
##   godot --path . --script res://tools/strip.gd -- <out.png> <row>...
## A row is who[+outfit]:pose*seconds[@speed][/facing],pose*seconds...[:every[:from]]
##   baz:idle*0.5,walk*1.5@1.7,sit*1.5:0.15
## `every` is the time between pictures and `from` when the first one is taken.
## With - for a file name it only measures.
const FPS := 60.0
const COLUMNS := 14


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var args := OS.get_cmdline_user_args()
	var rows := args.slice(1)
	var drawn := args[0] != "-"
	var stage := Node3D.new()
	root.add_child(stage)
	for r in rows.size():
		var bits := rows[r].split(":")
		var who := bits[0].split("+")
		var every := float(bits[2]) if bits.size() > 2 else 0.12
		var from := float(bits[3]) if bits.size() > 3 else 0.0
		for i in COLUMNS if drawn else 1:
			seed(3)
			var view: Node3D = CatView.new() if who[0] in ["cat", "raccoon"] else GullView.new() if who[0] == "gull" else CharacterView.new()
			stage.add_child(view)
			if view is GullView or view is CatView:
				view.setup(who[0])
			else:
				view.setup(who[0], who[1] if who.size() > 1 else "")
			var film := _film(bits[1], from + i * every if drawn else INF)
			_play(view, film, rows[r] if not drawn else "")
			view.position = Vector3(view.position.x - film.at + i * 1.5, view.position.y - r * 2.5, 0)
			if drawn:
				Mk.box(stage, Vector3(1.4, 0.02, 0.8), Vector3(i * 1.5, -r * 2.5 - 0.01, 0), Color("4a3a2e"))
	if not drawn:
		quit()
		return
	_light()
	var camera := Camera3D.new()
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	camera.keep_aspect = Camera3D.KEEP_WIDTH
	camera.size = COLUMNS * 1.5
	camera.position = Vector3((COLUMNS - 1) * 0.75, 0.95 - (rows.size() - 1) * 1.25 + 3.0, 14)
	camera.rotation.x = -0.21
	root.add_child(camera)
	camera.make_current()
	for f in 4:
		await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(args[0])
	quit()


## Turns the text into [pose, speed, facing] for every frame up to `until`.
func _film(text: String, until: float) -> Dictionary:
	var frames: Array = []
	var facing := 1
	for scene in text.split(","):
		var parts := scene.split("*")
		if parts[1].contains("/"):
			facing = int(parts[1].get_slice("/", 1))
		var time := parts[1].get_slice("/", 0)
		for f in roundi(float(time.get_slice("@", 0)) * FPS):
			frames.append([parts[0], float(time.get_slice("@", 1)) if time.contains("@") else 0.0, facing])
	return {"frames": frames.slice(0, maxi(1, mini(frames.size(), int(minf(until, 1000.0) * FPS) + 1))), "at": 0.0}


func _play(view: Node3D, film: Dictionary, name: String) -> void:
	var feet: Array = ["foot.L", "foot.R"] if view is CharacterView else []
	var before: Dictionary = {}
	var low := {"foot.L": INF, "foot.R": INF}
	var seen: Array = []
	var walked := 0.0
	for frame: Array in film.frames:
		view.position.x += frame[1] * frame[2] / FPS
		film.at += frame[1] * frame[2] / FPS
		walked += frame[1] / FPS
		view.show_pose(frame[0], frame[2], 1.0 / FPS)
		if name == "":
			continue
		for foot: String in feet:
			# The ball of the foot, where the weight rests
			var at: Vector3 = view.skeleton.global_transform * view.skeleton.get_bone_global_pose(view.skeleton.find_bone(foot)) * Vector3(0, -0.06, 0.08)
			low[foot] = minf(low[foot], at.y)
			if before.has(foot):
				seen.append([foot, at.y, Vector2(at.x - before[foot].x, at.z - before[foot].z).length()])
			before[foot] = at
	if name != "":
		var skated := 0.0
		var most := 0.0
		for s: Array in seen:
			if s[1] < low[s[0]] + 0.012:
				skated += s[2]
				most = maxf(most, s[2] * FPS)
		print("%-60s walked %.2f, feet skated %.2f, at most %.2f a second" % [name, walked, skated, most])


func _light() -> void:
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
	root.add_child(sun)
