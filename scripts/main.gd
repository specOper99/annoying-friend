extends Node3D
## Wires the simulation to the 3D view, the HUD and the player's input.

const LEVELS := ["res://data/levels/couch_dweller.json", "res://data/levels/seaside.json", "res://data/levels/camp.json", "res://data/levels/gym.json", "res://data/levels/train.json", "res://data/levels/safari.json"]
const BUCKET := 1.12 # how high they hang
const H := LevelData.FLOOR_HEIGHT
const VIEW := [5.0, 15.0] # how far the camera follows to either side

enum Mode { TITLE, PLAY, PAUSE, RESULT, REPLAY }

## Where the camera stands for each prank of the highlights, seen from Baz.
const SHOTS := [Vector3(-1.3, 0.4, 6.0), Vector3(1.4, 0.8, 5.8), Vector3(-0.6, -0.2, 6.1), Vector3(0.9, 1.1, 5.9)]

var mode := Mode.TITLE
var levels: Dictionary = {} # level id -> LevelData, in playing order
var packs: Dictionary = {} # level id -> LevelPack
var wanted := "" # the level to open once its art has arrived
var level: LevelData
var stage: Node3D # everything that belongs to the open level
var sim: GameSim
## What to give up, step by step, on a device that can't keep up: smooth edges
## first, then sharpness.
const EASIER := [[Viewport.MSAA_4X, 1.0], [Viewport.MSAA_2X, 1.0], [Viewport.MSAA_DISABLED, 0.85], [Viewport.MSAA_DISABLED, 0.7]]
const SMOOTH := 40.0 # frames a second

var easier := 0
var frames := 0
var timed := 0.0
var house: HouseView
var debris: Debris
var shake := 0.0 # a jolt that dies away
var lean := 0.0 # how far the camera leans in on a prank
var camera_at := Vector3(10, 4.2, 21)
var player_view: CharacterView
var baz_view: CharacterView
var hud: Hud
var sfx: Sfx
var foley: Foley
var camera: Camera3D
var close_up: Camera3D
var sight: MeshInstance3D
var environment: Environment
var baz_lift := 0.0 # standing in a bathtub, or sunk in a lake
var speech: Label3D
var speech_left := 0.0
var extras: Dictionary = {} # bystander id -> view
var extra_speech: Dictionary = {} # bystander id -> label
var gasp_left: Dictionary = {} # bystander id -> seconds of shock left
var extra_left: Dictionary = {} # bystander id -> seconds of speech left
var pip_left := 0.0
var wide_shot := false
var pressed: Dictionary = {}
var progress := Progress.new()
var save_in := Progress.EVERY # seconds until the day is saved again
var look_in := 0.0 # seconds until the next look for a copy from the account
var lesson: Lesson # only during the tutorial
var pointer: MeshInstance3D # the arrow over its next spot
var home := "" # the level to go back to afterwards
var mouse := Mouse.new()
var tape := Highlights.new() # today so far, for the highlights
var played: GameSim # the real day, while the highlights are on
var new_best := false
var film_scene := -1
var film_focus := Vector3.ZERO
var new_pranks: Array = [] # names of pranks landed today for the first time ever


func _ready() -> void:
	for path: String in LEVELS:
		var one := LevelData.load_file(path)
		levels[one.raw.id] = one
		packs[one.raw.id] = LevelPack.of(one)
	_build_stage()
	hud = Hud.new()
	add_child(hud)
	hud.setup(levels.values(), packs)
	hud.level_picked.connect(_pick)
	hud.start_pressed.connect(_start)
	hud.lesson_pressed.connect(_teach)
	hud.restart_pressed.connect(_begin)
	hud.continue_pressed.connect(_continue)
	hud.title_pressed.connect(_to_title)
	hud.highlights_pressed.connect(_watch)
	hud.skip_pressed.connect(_end_film)
	hud.book_pressed.connect(func() -> void: hud.show_book(progress))
	hud.touch.paused.connect(func() -> void: _press(KEY_ESCAPE))
	hud.sounded.connect(func(sound: String) -> void: sfx.play(sound))
	hud.sound_switched.connect(func() -> void:
		progress.quiet = not progress.quiet
		progress.save()
		_hush())
	hud.resume_pressed.connect(func() -> void:
		mode = Mode.PLAY
		hud.close_menu())
	close_up = Camera3D.new()
	close_up.fov = 38
	close_up.cull_mask = 1
	hud.pip_view.add_child(close_up)
	sfx = Sfx.new()
	add_child(sfx)
	foley = Foley.new(self, sfx)
	add_child(mouse)
	mouse.setup(self)
	progress.load_saved()
	_hush()
	var last := progress.last_level()
	_open_level(levels.keys()[0] if not levels.has(last) or packs[last].state != LevelPack.READY else last)
	_to_title()
	if levels.has(last) and last != level.raw.id:
		_pick(last)


func _hush() -> void:
	hud.quiet = progress.quiet
	AudioServer.set_bus_mute(0, progress.quiet)


func _build_stage() -> void:
	environment = Environment.new()
	environment.background_mode = Environment.BG_SKY
	var sky_material := ProceduralSkyMaterial.new()
	sky_material.sky_top_color = Color("4aa8e0")
	sky_material.sky_horizon_color = Color("fbe3c0")
	sky_material.ground_horizon_color = Color("fbe3c0")
	sky_material.ground_bottom_color = Color("7bc96f")
	environment.sky = Sky.new()
	environment.sky.sky_material = sky_material
	environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	environment.tonemap_mode = Environment.TONE_MAPPER_LINEAR # the pictures are finished
	var world := WorldEnvironment.new()
	world.environment = environment
	add_child(world)
	sight = MeshInstance3D.new()
	sight.mesh = PlaneMesh.new()
	sight.material_override = ShaderMaterial.new()
	sight.material_override.shader = preload("res://shaders/sight.gdshader")
	sight.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(sight)
	speech = _speech_label(self)
	pointer = MeshInstance3D.new()
	var tip := PrismMesh.new()
	tip.size = Vector3(0.42, 0.36, 0.12)
	pointer.mesh = tip
	pointer.rotation.z = PI
	pointer.material_override = Mk.fresh_mat(Hud.GOLD)
	pointer.material_override.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	pointer.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(pointer)
	camera = Camera3D.new()
	camera.fov = 35
	camera.position = Vector3(10, 4.2, 21)
	add_child(camera)
	camera.make_current()


## Opens a level on the title screen, fetching its art first if need be.
func _pick(id: String) -> void:
	if packs[id].state == LevelPack.READY:
		_open_level(id)
	else:
		wanted = id
		packs[id].start()
	_to_title()


func _follow_downloads() -> void:
	for id: String in packs:
		var pack: LevelPack = packs[id]
		if pack.state != LevelPack.LOADING:
			continue
		pack.poll()
		if not hud.on_title:
			continue
		if pack.state == LevelPack.LOADING:
			hud.show_loading(id, pack.done)
		else:
			_to_title() # to say that it failed, or that it is there
	if wanted != "" and hud.on_title and packs[wanted].state == LevelPack.READY:
		_open_level(wanted)
		_to_title()


## Builds a level's scene and makes it the one that Start and Continue play.
func _open_level(id: String) -> void:
	home = id
	_build_level(levels[id])


func _build_level(data: LevelData) -> void:
	wanted = ""
	lesson = null
	level = data
	if stage != null:
		stage.free()
	extras.clear()
	extra_speech.clear()
	gasp_left.clear()
	stage = Node3D.new()
	add_child(stage)
	house = HouseView.new()
	stage.add_child(house)
	house.setup(level)
	debris = Debris.new()
	stage.add_child(debris)
	debris.setup(level)
	environment.ambient_light_color = Color(str(house.mood.ambient))
	environment.ambient_light_energy = house.mood.ambient_energy
	hud.vignette.material.set_shader_parameter("strength", house.mood.vignette)
	player_view = CharacterView.new()
	stage.add_child(player_view)
	player_view.setup("player")
	baz_view = CharacterView.new()
	stage.add_child(baz_view)
	baz_view.setup("baz", level.raw.get("cast", {}).get("baz", "baz"))
	for info: Dictionary in level.raw.get("bystanders", []):
		var model: String = info.get("model", info.id)
		var view: Node3D = {"cat": CatView, "raccoon": CatView, "gull": GullView, "elephant": ElephantView, "meerkat": MeerkatView}.get(model, CharacterView).new()
		stage.add_child(view)
		view.setup(model)
		view.visible = false
		extras[info.id] = view
		extra_speech[info.id] = _speech_label(stage)
	hud.use_level(level)
	sfx.enter(level.raw.get("place", "house"))
	_use(GameSim.new(level))


func _speech_label(parent: Node3D) -> Label3D:
	var label := Label3D.new()
	label.font = Stationery.font("hand")
	label.font_size = 68
	label.line_spacing = -8
	label.outline_size = 18
	label.pixel_size = 0.0052
	label.outline_modulate = Hud.INK
	label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	label.no_depth_test = true
	label.width = 700
	label.layers = 2 # kept out of the close-up
	label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	label.vertical_alignment = VERTICAL_ALIGNMENT_BOTTOM
	parent.add_child(label)
	return label


func _use(new_sim: GameSim) -> void:
	sim = new_sim
	new_pranks = []
	tape = Highlights.new()
	sim.event.connect(_on_sim_event)
	_clean_up()


## Nothing from the scene before carries over into the next.
func _clean_up() -> void:
	sfx.quiet_down()
	mouse.reset()
	baz_view.tint_left = 0.0
	baz_view.take_off()
	debris.clear()
	shake = 0.0
	lean = 0.0
	speech_left = 0.0
	pip_left = 0.0
	extra_left.clear()
	gasp_left.clear()
	hud.hide_pip()
	hud.toast_left = 0.0


## From the title, or straight from the tutorial into the first real day.
func _start() -> void:
	if lesson != null:
		_open_level(levels.keys()[0])
	_begin()


func _teach() -> void:
	_build_level(LevelData.load_file(Lesson.FILE))
	_begin_lesson()


func _begin_lesson() -> void:
	_use(GameSim.new(level))
	lesson = Lesson.new(sim)
	_play()


func _begin() -> void:
	if lesson != null:
		_begin_lesson()
		return
	_use(GameSim.new(level))
	_play()
	hud.say("Twinkles mark useful things. Stay out of his sight.", Hud.CREAM, 5.0)


func _continue() -> void:
	var saved := progress.open_day(level)
	if saved == null:
		_begin()
		return
	_use(saved)
	_play()
	hud.say("Welcome back. Baz didn't even notice you were gone.", Hud.CREAM, 4.0)


func _play() -> void:
	wanted = "" # whatever is still on its way will not pull the player out
	mode = Mode.PLAY
	pressed.clear()
	hud.touch.tapped.clear()
	hud.close_menu()
	_save_day()


## The day so far has already been saved, so it waits on the title screen.
func _to_title() -> void:
	if lesson != null:
		_open_level(home)
	mode = Mode.TITLE
	hud.show_title(progress, progress.open_day(level) != null)


func _save_day() -> void:
	save_in = Progress.EVERY
	if lesson != null:
		return
	progress.keep_day(sim)
	progress.save()


func _unhandled_input(input_event: InputEvent) -> void:
	if input_event is InputEventKey and input_event.pressed and not input_event.echo:
		_press(input_event.physical_keycode)
	elif input_event is InputEventMouseButton and mode == Mode.PLAY:
		mouse.press(input_event)
	elif input_event is InputEventJoypadButton and input_event.pressed:
		_press({JOY_BUTTON_A: KEY_E, JOY_BUTTON_X: KEY_C, JOY_BUTTON_Y: KEY_TAB, JOY_BUTTON_START: KEY_ESCAPE}.get(input_event.button_index, KEY_NONE))


func _press(key: Key) -> void:
	match key:
		KEY_E, KEY_SPACE:
			pressed["interact"] = true
		KEY_C:
			pressed["craft"] = true
		KEY_TAB, KEY_Z:
			wide_shot = not wide_shot
		KEY_ESCAPE, KEY_P:
			if mode == Mode.PLAY:
				mode = Mode.PAUSE
				_save_day()
				hud.show_pause(lesson == null)
			elif mode == Mode.PAUSE:
				mode = Mode.PLAY
				hud.close_menu()
			elif mode == Mode.REPLAY:
				_end_film()
			elif not hud.on_title: # the scrapbook, or the end of a day
				_to_title()


func _any_key(keys: Array) -> bool:
	return keys.any(func(key: Key) -> bool: return Input.is_physical_key_pressed(key))


func _read_input() -> Dictionary:
	var pad := hud.touch
	var stick := Vector2(Input.get_joy_axis(0, JOY_AXIS_LEFT_X), Input.get_joy_axis(0, JOY_AXIS_LEFT_Y))
	var right := _any_key([KEY_D, KEY_RIGHT]) or pad.down("right") or stick.x > 0.4
	var left := _any_key([KEY_A, KEY_LEFT]) or pad.down("left") or stick.x < -0.4
	var up := _any_key([KEY_W, KEY_UP]) or pad.down("up") or stick.y < -0.6
	var down := _any_key([KEY_S, KEY_DOWN]) or pad.down("down") or stick.y > 0.6
	var tapped_act := pad.take_tap("act")
	var tapped_mix := pad.take_tap("mix")
	var input := {
		"move": float(right) - float(left),
		"climb": int(up) - int(down),
		"sneak": _any_key([KEY_SHIFT]) or pad.sneak_on or Input.is_joy_button_pressed(0, JOY_BUTTON_RIGHT_SHOULDER),
		"interact": pressed.has("interact") or tapped_act,
		"craft": pressed.has("craft") or tapped_mix,
	}
	pressed.clear()
	if input.move != 0.0 or input.climb != 0 or input.interact:
		mouse.drop_errand()
	elif mouse.errand != null:
		input.merge(mouse.input(), true)
	return input


func _physics_process(delta: float) -> void:
	if mode == Mode.PLAY:
		_advance(delta, _read_input())
		# Only between steps, when nothing is half done.
		save_in -= delta
		if save_in <= 0.0 and mode == Mode.PLAY:
			_save_day()
	elif mode == Mode.REPLAY:
		tape.advance(delta)
		if tape.over():
			_end_film()


func _advance(delta: float, input: Dictionary) -> void:
	if lesson != null:
		sim.step(delta, input)
		lesson.follow()
		return
	tape.record(sim, input)
	sim.step(delta, input)


# --- Highlights -----------------------------------------------------------

func _watch() -> void:
	if not tape.start(level):
		return
	played = sim
	sim = tape.sim
	sim.event.connect(func(kind: String, data: Dictionary) -> void:
		if not tape.skipping():
			_on_sim_event(kind, data))
	mode = Mode.REPLAY
	_clean_up()
	hud.show_film()


func _end_film() -> void:
	if mode != Mode.REPLAY:
		return
	sim = played
	mode = Mode.RESULT
	_clean_up()
	camera_at = _camera_goal()
	hud.show_result(sim.result, new_best, new_pranks, true)


## Follows Baz from a new side for every prank, drifting a little, and leans in
## as it goes off.
func _film_camera(delta: float) -> void:
	hud.curtain.visible = tape.skipping()
	var focus := Vector3(sim.baz_pos().x, sim.baz_pos().y + 0.98, baz_view.position.z)
	var since := tape.since() / 60.0
	var away: Vector3 = SHOTS[tape.scene % SHOTS.size()]
	away = away.rotated(Vector3.UP, since * 0.05) * lerpf(1.0, 0.84, smoothstep(-0.2, 0.35, since))
	if film_scene != tape.scene or tape.skipping():
		film_scene = tape.scene
		film_focus = focus
	film_focus = film_focus.lerp(focus, minf(1.0, delta * 7.0))
	shake = maxf(0.0, shake - delta * 2.2)
	camera.fov = 35.0
	camera.position = film_focus + away + Vector3(sin(house.clock * 61.0), sin(house.clock * 53.0), 0) * shake * shake * 0.05
	camera.look_at(film_focus)


## Counts frames while you play, and lowers the quality a step if it stutters.
func _keep_smooth(delta: float) -> void:
	if mode != Mode.PLAY or delta > 0.5: # a hidden tab, or something loading
		frames = 0
		timed = 0.0
		return
	frames += 1
	timed += delta
	if timed < 3.0:
		return
	if frames / timed < SMOOTH and easier < EASIER.size() - 1:
		easier += 1
		get_viewport().msaa_3d = EASIER[easier][0]
		get_viewport().scaling_3d_scale = EASIER[easier][1]
	frames = 0
	timed = 0.0


func _process(delta: float) -> void:
	_keep_smooth(delta)
	_follow_downloads()
	look_in -= delta
	if look_in <= 0.0:
		look_in = 1.0
		if progress.merge_late():
			progress.save()
			if mode == Mode.TITLE:
				_to_title()
	if mode != Mode.PAUSE:
		_animate(delta * (tape.speed() if mode == Mode.REPLAY else 1.0))
	if mode == Mode.REPLAY:
		_film_camera(delta)
	else:
		_move_camera(delta)
	sfx.ear = Vector3(film_focus.x if mode == Mode.REPLAY else camera_at.x, baz_view.position.y if mode == Mode.REPLAY else player_view.position.y, 0)
	sfx.softer = {Mode.TITLE: -5.0, Mode.PAUSE: -10.0, Mode.RESULT: -6.0}.get(mode, 0.0)
	sfx.tick(delta, mode != Mode.PAUSE)


func _animate(delta: float) -> void:
	house.refresh(sim, delta, mode == Mode.REPLAY)
	mouse.refresh(delta)
	house.pointed = mouse.choice
	hud.prompt_at = _prompt_point()
	hud.spoken = _spoken()
	hud.pointed = mouse.choice
	hud.mouse = mouse.used
	hud.refresh(sim, delta)
	hud.show_coach(lesson)
	_show_pointer()
	_show_player(delta)
	_show_baz(delta)
	_show_bystanders(delta)
	foley.watch(mode in [Mode.PLAY, Mode.REPLAY])
	debris.walk([player_view, baz_view] + extras.values())
	speech_left = maxf(0.0, speech_left - delta)
	speech.visible = speech_left > 0.0 and mode != Mode.REPLAY
	if mode == Mode.REPLAY:
		hud.subtitle.text = speech.text if speech_left > 0.0 else ""
	speech.position = baz_view.position + Vector3(0, 2.3, 0.4)
	if not wide_shot and mode != Mode.REPLAY:
		speech.position.x = clampf(speech.position.x, camera.position.x - 5.2, camera.position.x + 5.2)
	if sim.spying and pip_left <= 0.0 and mode != Mode.REPLAY:
		_show_periscope()
	if pip_left > 0.0:
		pip_left -= delta
		var focus := baz_view.position + Vector3(0, 0.95, 0)
		close_up.position = focus + Vector3(1.1 * sin(pip_left * 0.6), 0.5, 4.0)
		close_up.look_at(focus)
		if pip_left <= 0.0:
			hud.hide_pip()


## The close-up, for as long as you look through the periscope.
func _show_periscope() -> void:
	var focus := baz_view.position + Vector3(0, 0.95, 0)
	close_up.position = focus + Vector3(0, 0.4, 5.0)
	close_up.look_at(focus)
	hud.show_pip("Baz: " + hud._baz_status(sim), "", _baz_on_right())
	hud.pip_plan.text = "Then: " + "\n".join(sim.next_labels(3))


## The close-up goes on the side where it does not cover him.
func _baz_on_right() -> bool:
	var goal: Vector2 = level.spots[sim.reaction.throw_to].x * Vector2.RIGHT if sim.state == GameSim.Baz.THROWN else sim.baz_pos()
	return camera.unproject_position(Vector3(goal.x, 0, 0)).x > get_viewport().get_visible_rect().size.x * 0.6


## What Baz's words cover on the screen.
func _spoken() -> Rect2:
	if not speech.visible or speech.text == "":
		return Rect2()
	var box := speech.get_aabb()
	var foot := camera.unproject_position(speech.position + Vector3(0, box.position.y, 0))
	var a_metre := foot.distance_to(camera.unproject_position(speech.position + Vector3(0, box.position.y - 1.0, 0)))
	var span := Vector2(box.size.x, box.size.y) * a_metre
	return Rect2(foot - Vector2(span.x / 2.0, span.y), span)


## Just above whatever the action button is about.
func _prompt_point() -> Vector2:
	var id: String = sim.action.get("spot", "") if not sim.action.is_empty() else sim.available_action().get("spot", "")
	if sim.action.is_empty() and mouse.over.has("way"):
		return mouse.at - Vector2(0, 14)
	if sim.action.is_empty() and mouse.over.has("spot"):
		id = mouse.over.spot
		if level.spots.has(id):
			var spot: Dictionary = level.spots[id]
			return camera.unproject_position(Vector3(spot.x, maxf(house.markers[id].get_meta("home"), spot.floor * H + 1.2) + 0.22, 0.1))
	var at := Vector3(sim.player.pos().x, sim.player.pos().y + 1.95, 0.0)
	if house.markers.has(id):
		var marker: Node3D = house.markers[id]
		at = marker.position + Vector3(0, 0.22 if marker.visible else 0.0, 0)
		at.y = maxf(at.y, sim.player.pos().y + 1.95) # not over your own face
	elif extras.has(id):
		at = extras[id].position + Vector3(0, 0.9, 0)
	return camera.unproject_position(at)


func _show_pointer() -> void:
	var at: Array = lesson.arrow() if lesson != null and mode == Mode.PLAY else []
	pointer.visible = not at.is_empty()
	if pointer.visible:
		pointer.position = Vector3(at[1], at[0] * H + 2.0 + absf(sin(house.clock * 3.5)) * 0.18, 0.5)


func _show_player(delta: float) -> void:
	var p := sim.player
	var at := p.pos()
	var depth := 0.0
	var pose := "crouch" if sim.sneaking else "idle"
	if not p.link.is_empty():
		depth = HouseView.LINK_Z
		pose = "climb" if p.link.kind == "ladder" else "slide" if p.link.kind == "pole" else "walk" if p.moving else "idle"
	elif sim.spying:
		pose = "look"
		depth = -0.75
	elif p.floor_index == 2 and sim.in_tunnel():
		pose = "flat"
		depth = -0.45
	elif p.floor_index == 2 and sim.action.is_empty():
		# Under the slope there is less headroom towards the front.
		depth = -0.45
		pose = ("sneak" if sim.sneaking else "walk") if p.moving else pose
	elif not sim.action.is_empty():
		pose = "work"
		depth = clampf(level.spots.get(sim.action.spot, {"z": -1.0}).z + 1.0, -0.9, 0.0)
	elif p.moving:
		pose = "sneak" if sim.sneaking else "walk"
	if mode == Mode.RESULT and sim.result.won:
		pose = "cheer"
	var sliding: bool = p.link.get("kind", "") == "chute"
	sliding = sliding or p.link.get("closed", false) # or in a cupboard on a rope
	player_view.visible = sim.hidden_in == "" and not sliding
	# Blink while Baz cannot catch you.
	if sim.safe_time > 0.0 and mode == Mode.PLAY and not sliding:
		player_view.visible = fmod(sim.safe_time, 0.24) > 0.08
	_place(player_view, p, at, depth, delta)
	player_view.show_pose(pose, p.facing, delta)


func _place(view: Node3D, who: Actor, at: Vector2, depth: float, delta: float) -> void:
	var z := lerpf(view.position.z, depth, minf(1.0, delta * 9.0))
	view.position = Vector3(at.x, at.y, z)
	if view is CharacterView:
		# On the stairs no foot goes below the bottom step or above the top one.
		var link := who.link
		view.feet.ground = Vector2(-INF, INF) if link.is_empty() else Vector2(minf(link.a[0], link.b[0]), maxf(link.a[0], link.b[0])) * H
	HouseView.light_up(view, clampi(int((at.y + 0.6) / H), 0, house.suns.size() - 1))


func _show_baz(delta: float) -> void:
	var depth := 0.0
	var pose := "idle"
	match sim.state:
		GameSim.Baz.WALK:
			# Behind the menu nothing has begun yet.
			pose = "idle" if mode == Mode.TITLE else "walk"
		GameSim.Baz.CHASE:
			pose = "run"
		GameSim.Baz.USE:
			pose = sim.task.pose
			depth = sim.task.z
		GameSim.Baz.SUSPICIOUS, GameSim.Baz.SEARCH:
			pose = "look"
		GameSim.Baz.NOTICE:
			pose = "notice"
		GameSim.Baz.CHECK:
			pose = "check"
		GameSim.Baz.GLOAT:
			pose = "gloat"
		GameSim.Baz.CHAT:
			pose = "sheepish"
		GameSim.Baz.THROWN:
			pose = "ride" if sim.reaction.has("ride") else "skid" if sim.reaction.has("lane") else "tumble"
		GameSim.Baz.REACT:
			pose = sim.reaction.react
			if pose == "slip" and sim.reaction.get("throw_to", "") == "linen":
				pose = "dunk"
			if sim.reaction.trigger == "use":
				depth = sim.task.z
			if sim.reaction.trigger == "land":
				depth = -0.5
			if sim.reaction.trigger == "use" and sim.task.pose == "sleep":
				depth = 0.0 # he leaps out of it
			if pose in ["itch", "nip"]:
				depth = 0.0
			depth = sim.reaction.get("depth", depth)
			if pose == "dunk":
				depth = level.spots.linen.z - 0.05
			if pose == "stuck" and sim.reaction.trigger == "use":
				pose = {"sit": "stuck_sit", "phone": "stuck_phone", "curl": "stuck_curl"}.get(sim.task.pose, pose)
	if sim.baz.held:
		pose = "shove"
	if not sim.baz.link.is_empty() or sim.state == GameSim.Baz.THROWN:
		depth = sim.reaction.get("lane", HouseView.LINK_Z) if sim.state == GameSim.Baz.THROWN else HouseView.LINK_Z
	var pip := sim.bystander("driver")
	# Over the edge of a deck he stays in full view.
	baz_view.visible = not sim.baz_in_chute() or not level.raw.links.any(func(link: Dictionary) -> bool: return link.kind == "chute")
	baz_view.pizza.visible = pip != null and pip.served and sim.state == GameSim.Baz.USE and sim.task.spot == level.entrance
	# Standing in the bathtub, not through it.
	var using: bool = sim.state == GameSim.Baz.USE or (sim.state == GameSim.Baz.REACT and sim.reaction.trigger == "use")
	var lift: float = {"shower": 0.24, "jog": 0.24, "belt": 0.09}.get(sim.task.pose, float(sim.task.get("lift", 0.0))) if using else 0.0
	if sim.state == GameSim.Baz.REACT and level.spots.values().any(func(spot: Dictionary) -> bool: return pose != "dunk" and spot.get("wet", false) and not spot.get("cake", false) and int(spot.floor) == sim.baz.floor_index and absf(spot.x - sim.baz.x) < 0.1):
		lift = -0.7 + baz_view.drop * CharacterView.SIZE # up to his waist
	baz_lift = lerpf(baz_lift, lift, minf(1.0, delta * 9.0))
	_place(baz_view, sim.baz, sim.baz_pos() + Vector2(0, baz_lift), depth, delta)
	baz_view.temper = sim.fuming / GameSim.FUME_TIME
	baz_view.show_pose(pose, sim.baz.facing, delta)
	_show_sight()


func _show_bystanders(delta: float) -> void:
	var door_open := false
	for who in sim.bystanders:
		var id: String = who.data.id
		var view: Node3D = extras[id]
		var label: Label3D = extra_speech[id]
		view.visible = who.present()
		extra_left[id] = maxf(0.0, extra_left.get(id, 0.0) - delta)
		label.visible = extra_left[id] > 0.0 and mode != Mode.REPLAY
		if not who.present():
			view.position.x = who.actor.pos().x
			label.position = Vector3(minf(who.actor.pos().x, 20.5), 2.2, 0.5)
			continue
		if view is ElephantView:
			_show_elephant(view, who, delta)
			label.position = Vector3(view.position.x, 2.6, 0.5)
			continue
		var resident: bool = who.data.get("resident", false)
		var person: bool = not resident or who.data.get("person", false)
		var depth := 0.55 if resident else 0.3
		if not who.actor.link.is_empty():
			depth = HouseView.LINK_Z
		elif who.actor.x > 18.8:
			depth = -0.1 # in line with the front door
		_place(view, who.actor, who.actor.pos(), depth, delta)
		var pose := "idle"
		match who.mood:
			Bystander.Mood.WALK:
				pose = "walk"
			Bystander.Mood.FLEE:
				pose = "run" if person else "flee"
			Bystander.Mood.STAY:
				pose = who.stop().pose
			Bystander.Mood.CHAT:
				pose = "scold"
			Bystander.Mood.HURT:
				pose = "slip"
		if who.actor.held:
			pose = "shove"
		if resident and sim.doors.any(func(d: Door) -> bool: return d.is_reached_by(who.actor, 1.0)):
			depth = 0.3 # lined up with the flap
			view.position.z = lerpf(view.position.z, depth, minf(1.0, delta * 9.0))
		if gasp_left.get(id, 0.0) > 0.0 and who.mood != Bystander.Mood.HURT:
			gasp_left[id] -= delta
			pose = "gasp"
		if id == "driver":
			view.pizza.visible = not who.served and who.mood != Bystander.Mood.HURT
			if pose == "carry":
				pose = "idle"
		view.show_pose(pose, who.actor.facing, delta)
		label.position = view.position + Vector3(0, 2.05 if person else 0.95, 0.5)
		if speech_left > 0.0 and absf(label.position.y - speech.position.y) < 0.6 and absf(label.position.x - speech.position.x) < 3.4:
			# One above the other, or neither can be read
			label.position.y = speech.position.y + 0.42 * (1 + speech.text.length() / 26)
		door_open = door_open or (who.actor.link.is_empty() and who.actor.floor_index == 0 and who.actor.x > 18.7 and who.actor.x < 21.3)
	house.swing_door(door_open, delta)


## She has the whole savannah to walk in, but only behind the lodge.
func _show_elephant(view: ElephantView, who: Bystander, delta: float) -> void:
	var inside: Dictionary = level.spots.get(who.stop().get("window", ""), {})
	if not inside.is_empty():
		view.reach_for(Vector3(inside.x, inside.floor * H + BUCKET, inside.z), int(inside.floor) > 0)
	view.position = Vector3(who.actor.pos().x, 0, ElephantView.LANE)
	view.show_pose({Bystander.Mood.WALK: "walk", Bystander.Mood.FLEE: "flee"}.get(who.mood, who.stop().pose), who.actor.facing, delta)
	HouseView.light_up(view, 0)


## What comes out of the trunk, and where it ends up.
func _spray(data: Dictionary) -> void:
	var view: ElephantView = extras[data.who.data.id]
	var at: Vector3 = Vector3(data.target.pos().x, data.target.pos().y + 1.15, 0.1)
	var item: String = data.prank.item
	view.spray(at, Color(str(level.raw.items[item].color)) if item != "trunk" else Color("bfe6f0"), data.prank.has("throw_to"))
	house.bump(data.spot)
	if data.missed:
		Mk.puff(self, at + Vector3(0.7, -0.5, 0), Color("cfe8f3"), 24)


func _bystander_says(who: Bystander, text: String, seconds := 2.4, aloud := true) -> void:
	if aloud:
		foley.someone_says(who, text)
	var id: String = who.data.id
	extra_speech[id].text = text
	extra_left[id] = seconds
	extras[id].talking = seconds


## A strip on the floor marking how far he can see.
func _show_sight() -> void:
	var b := sim.baz
	var angry := sim.state in [GameSim.Baz.NOTICE, GameSim.Baz.CHASE]
	sight.visible = b.link.is_empty() and mode == Mode.PLAY and not sim._task_flag("blind") \
		and sim.state not in [GameSim.Baz.REACT, GameSim.Baz.THROWN, GameSim.Baz.GLOAT]
	if not sight.visible:
		return
	var room := level.room_at(b.floor_index, b.x)
	var reach: float = (room.x[1] - b.x) if b.facing > 0 else (b.x - room.x[0])
	# He sees a little way into the next room, but only through an open door.
	var beyond := maxf(reach, GameSim.DOORWAY_SIGHT)
	if not sim.shut_door_between(b.floor_index, b.x, b.x + beyond * b.facing):
		reach = beyond
	# In the dark, only what is right in front of him.
	if sim.is_dark(room.id):
		reach = minf(reach, GameSim.DARK_SIGHT)
	else:
		var edge: float = (room.x[1] - b.x) if b.facing > 0 else (b.x - room.x[0])
		if sim.is_dark(level.room_at(b.floor_index, b.x + (edge + 0.1) * b.facing).get("id", "")):
			reach = minf(reach, maxf(edge, GameSim.DARK_SIGHT))
	var end := clampf(b.x + reach * b.facing, 0.05, 19.95)
	if level.room_at(b.floor_index, end).is_empty(): # not out over the lake
		end = room.x[1] if b.facing > 0 else room.x[0]
	var long := maxf(0.05, absf(end - b.x))
	sight.mesh.size = Vector2(long, 0.95)
	sight.scale.x = float(b.facing)
	sight.position = Vector3((end + b.x) / 2, b.floor_index * H + 0.025, 0.55)
	sight.material_override.set_shader_parameter("long", long)
	sight.material_override.set_shader_parameter("tone", Color("ff4433") if angry else Color("ffdc78"))


## Where the camera looks when it follows you.
func camera_middle() -> float:
	return clampf(sim.player.pos().x + sim.player.facing * 0.7, VIEW[0], VIEW[1])


func _camera_goal() -> Vector3:
	var goal := Vector3(10, 4.3, 21.5)
	if mode == Mode.TITLE:
		goal = Vector3(4.6 + 0.35 * sin(house.clock * 0.13), 2.5, 19.0 + 0.4 * sin(house.clock * 0.09))
	elif not wide_shot:
		goal = Vector3(camera_middle() + mouse.peek, 3.7, 13.0)
		# Rise with you to the hideout, keeping some of the house in view.
		var climbed := clampf(sim.player.pos().y / H - 1.0, 0.0, 1.0)
		goal += Vector3(0, 3.2, 3.0) * climbed
	return goal


func _move_camera(delta: float) -> void:
	camera_at = camera_at.lerp(_camera_goal(), 1.0 - exp(-3.4 * delta))
	if mode != Mode.PAUSE:
		shake = maxf(0.0, shake - delta * 2.2)
		lean = maxf(0.0, lean - delta * 1.1)
	var jolt := shake * shake * 0.16
	var t := house.clock
	camera.position = camera_at + Vector3(sin(t * 61.0) + sin(t * 37.0), sin(t * 53.0 + 1.0) + sin(t * 41.0), 0) * jolt
	camera.rotation = Vector3(-0.055, 0, sin(t * 47.0) * jolt * 0.05)
	camera.fov = 35.0 - 2.4 * smoothstep(0.0, 1.0, lean)


## Things that hit the floor are felt, most of all when they are in view.
func _jolt(at: Vector3, strength: float) -> void:
	var near := 1.0 - clampf((absf(at.x - camera_at.x) - 6.0) / 5.0, 0.0, 0.8)
	shake = maxf(shake, strength * near)


## `voice` is how it sounds, if it is more than talk; "none" if something else does.
func _speak(text: String, seconds := 2.6, voice := "") -> void:
	if voice != "none":
		foley.baz_says(text, voice)
	speech.text = text
	speech_left = seconds
	baz_view.talking = minf(seconds, 0.4 + text.length() * 0.05)


func _on_sim_event(kind: String, data: Dictionary) -> void:
	foley.hear(kind, data)
	match kind:
		"found":
			hud.say("Found: " + level.raw.items[data.item].name)
			house.bump(data.spot)
		"rigged":
			hud.say("Rigged: " + data.prank.name, Hud.PINK)
			house.bump(data.spot)
		"crafted":
			hud.say("Mixed: " + level.raw.items[data.item].name, Hud.GOLD)
		"distract":
			hud.say("Set. He'll hear it soon.")
			house.bump(data.spot)
		"snuffed":
			hud.say("Lights out! He can't see you in here, or your traps.")
			house.bump(data.spot)
			var lantern: Dictionary = level.spots[data.spot]
			Mk.puff(self, Vector3(lantern.x + 0.2, lantern.floor * H + 1.7, lantern.z + 0.2), Color("8d93a8"), 10)
		"relit":
			house.bump(data.spot)
		"powered":
			hud.say("FULL POWER! Nobody can hear you in here now.", Hud.GOLD, 3.0)
			house.bump(data.machine)
		"unpowered":
			house.bump(data.machine)
		"lured":
			_speak(data.line, 2.6, "none")
		"braked":
			hud.say("SCREEEECH! Everybody hold on to something!", Hud.GOLD, 2.6)
			house.bump(data.spot)
			shake = 1.0
			for id: String in ["trolley", "supper", "yourcase", "knitting"]:
				house.bump(id)
		"called":
			hud.say("Mabel heard that! Stand back and let the bucket do the work.", Hud.GOLD, 3.2)
			house.bump(data.spot)
		"trunk_in":
			house.bump(data.spot)
		"sprayed":
			_spray(data)
		"tunnel_soon":
			hud.say("Tunnel! On the roof? Lie flat. Anywhere else: nobody sees or hears a thing.", Hud.CREAM, 4.5)
		"tunnel":
			_jolt(Vector3(camera_at.x, 0, 0), 0.35)
		"wedged":
			hud.say("Wedged. That will hold him up for a bit.")
		"door_stuck":
			if data.actor == sim.baz:
				_speak("Oi! Since when does this STICK?", 2.2, "baz_rant")
			else:
				for who in sim.bystanders:
					if who.actor == data.actor:
						_bystander_says(who, "This door needs fixing!")
		"unspy":
			if pip_left <= 0.0:
				hud.hide_pip()
		"slid":
			Mk.puff(self, Vector3(sim.player.pos().x, 0.7, -0.6), Color("e8dcc0"), 14)
		"use":
			if data.task.has("line"):
				_speak(data.task.line)
		"suspicious":
			_speak(level.say("overhead", "Squirrels in the roof. AGAIN.") if data.overhead else "Hm? Who's there?", 1.8, "baz_hm")
		"checking":
			_speak("Wait... I know this one.", 1.8, "baz_hm")
		"disarmed":
			_speak("Ha! Not again!", 2.6, "baz_ha")
			hud.say("He spotted it. Try a new kind of trick, or get him fuming first.", Hud.CREAM, 3.5)
		"spotted":
			_speak("HEY! What are you doing?!", 1.6, "baz_hey")
		"gave_up":
			_speak(level.say("gave_up", "Must've been the pipes."))
		"caught":
			_speak(level.say("gotcha", "Gotcha! Let me tell you about my dream..."), 3.0, "baz_ha")
			mouse.reset()
			hud.say("Caught!", Hud.PINK)
		"prank":
			_play_prank(data)
			if mode == Mode.PLAY and lesson == null:
				tape.add_prank(data)
				if progress.add_prank(data.prank):
					new_pranks.append(data.prank.name)
				save_in = 0.0
		"unrigged":
			hud.say("Took back: " + level.raw.items[data.item].name)
		"visit_soon":
			hud.say(data.who.data.get("coming", "%s is on her way to inspect. Clear the floors, or give her a show!" % data.who.data.name), Hud.GOLD, 4.5)
		"visit":
			_bystander_says(data.who, data.who.data.bell_line, 3.0, false)
		"stop":
			if data.stop.has("line"):
				_bystander_says(data.who, data.stop.line)
		"served":
			_bystander_says(data.who, data.who.data.served_line)
		"visit_over":
			_bystander_says(data.who, data.who.data.leave_line)
		"chat":
			_bystander_says(data.who, data.who.data.chat_line, 2.2)
			var reply := create_tween()
			reply.tween_interval(2.2)
			reply.tween_callback(func() -> void:
				if sim.state == GameSim.Baz.CHAT:
					_speak(level.say("alibi", "I'm... the plumber."), 1.9))
		"startled":
			_bystander_says(data.who, data.who.data.get("yell", "MRROWWW!"), 1.4, false)
		"witness":
			gasp_left[data.who.data.id] = 2.6
			_bystander_says(data.who, data.who.data.witness_line, 2.4, false)
			hud.say("%s saw that! +%d" % [data.who.data.name, data.points], Hud.GOLD, 3.0)
		"bystander_hit":
			_bystander_says(data.who, data.who.data.hit_line, 2.4, false)
			var cost := "  -%d" % data.lost if data.lost > 0 else ""
			hud.say("Oh no, not %s!%s" % [data.who.data.name, cost], Hud.PINK, 3.5)
			Mk.puff(self, Vector3(data.who.actor.pos().x, data.who.actor.pos().y + 0.2, 0.3), Color("fff3b0"), 14)
		"landed":
			var wet: bool = level.spots[data.spot].get("wet", false)
			if level.spots[data.spot].get("cake", false):
				house.bump(data.spot)
				_jolt(_at_baz(0.0), 1.0)
				return
			if level.spots[data.spot].get("soft", false):
				# A bin of foam balls: they go everywhere
				house.bump(data.spot)
				if level.raw.place == "safari":
					debris.burst("straw", _at_baz(0.75) + Vector3(0, 0, -0.7), 46, ["e2b95a", "c99a3e", "f0d48a"], 3.2)
					Mk.puff(self, _at_baz(0.6), Color("ecd59a"), 40)
					_jolt(_at_baz(0.0), 0.8)
					return
				var clean: bool = level.raw.place == "train" # sheets, not balls
				debris.burst("sheet" if clean else "foam", _at_baz(0.75) + Vector3(0, 0, -0.9), 24 if clean else 46, ["fbf6ec", "e9dfce", "f4e4d2"] if clean else ["b8402c", "3f8083", "d9a036", "e9dfc6"], 3.4)
				_jolt(_at_baz(0.0), 0.8)
				return
			house.bump(data.spot)
			_jolt(_at_baz(0.0), 0.7 if wet else 1.0)
			if wet:
				debris.burst("blob", _at_baz(0.4) + Vector3(0, 0, -0.9), 22, ["9fd0e6", "c9e8f3"], 3.0)
			Mk.puff(self, _at_baz(0.4) + (Vector3(0, 0, -1.2) if wet else Vector3.ZERO), Color("bfe0ee") if wet else Color("ddb892"), 60 if wet else 16)
		"medal" when lesson == null:
			var leave: Dictionary = level.raw.get("leave", {"early": "Leave by the front door, or push for more.", "gold": "Slip out the front door!"})
			var text := "%s reached! " % str(data.medal).capitalize()
			hud.say(text + leave["gold" if data.medal == "gold" else "early"], Hud.MEDALS[data.medal], 4.5)
		"finished" when mode == Mode.PLAY:
			mode = Mode.RESULT
			hud.hide_pip()
			if lesson != null:
				progress.learned = true
				progress.save()
				hud.show_lesson_done(levels.values()[0])
				return
			new_best = progress.add_result(level.raw.id, data)
			progress.save()
			hud.show_result(data, new_best, new_pranks, not tape.best.is_empty())


func _at_baz(height: float) -> Vector3:
	var at := sim.baz_pos()
	return Vector3(at.x, at.y + height, 0.2)


func _play_prank(data: Dictionary) -> void:
	var prank: Dictionary = data.prank
	_speak(prank.line, 3.0, "none")
	baz_view.wear(prank.item if baz_view.worn.has(prank.item) else prank.react, prank.time + {"nip": -0.2, "net": -0.2}.get(prank.react, 9.0))
	var points := "+%d" % data.gained
	if data.get("boosted", false):
		points += "   FULL POWER!"
	if data.chain > 1:
		points += "   chain of %d!" % data.chain
	if mode == Mode.REPLAY:
		hud.caption.text = prank.name
		hud.caption_points.text = points
	else:
		pip_left = maxf(3.2, prank.time)
		hud.show_pip(prank.name, points, _baz_on_right())
	lean = 1.0
	_jolt(_at_baz(0.0), {"slip": 0.95, "splat": 0.8, "puff": 0.6, "wobble": 0.6}.get(prank.react, 0.4))
	_scatter(prank.item, data.get("spot", prank.spot))
	match prank.react:
		"burn":
			baz_view.stain(Color("ff3b1f"), 4.0)
			Mk.puff(self, _at_baz(1.7), Color("ff7b00"))
		"soup":
			baz_view.stain(Color("ff9a4a"), 14.0)
			Mk.puff(self, _at_baz(1.5), Color("f0862c"), 30)
			debris.burst("blob", _at_baz(1.3), 26, ["f0862c", "d9641e", "f2cf74"], 2.4)
		"hosed":
			baz_view.stain(Color("bfe6f0"), 6.0)
			Mk.puff(self, _at_baz(1.1), Color("d8f0f6"), 90)
			debris.burst("blob", _at_baz(1.1), 24, ["9fd0e6", "c9e8f3"], 2.8)
		"mud":
			baz_view.stain(Color("6b4526"), 16.0, true)
			Mk.puff(self, _at_baz(1.1), Color("7a5230"), 60)
			debris.burst("mud", _at_baz(1.2), 40, ["8a5a34", "9c6a40", "74492a"], 2.8)
		"cake":
			baz_view.stain(Color("fff0e2"), 14.0)
			Mk.puff(self, _at_baz(0.9), Color("fdf3e6"), 70)
			debris.burst("blob", _at_baz(1.0), 44, ["fdf3e6", "f0a3b4", "fbe0cf", "c8203a"], 3.4)
		"blue":
			var dye := Color(prank.get("color", "2f6bff"))
			baz_view.stain(dye, 40.0)
			Mk.puff(self, _at_baz(1.6), dye.lightened(0.25))
		"smoothie":
			baz_view.stain(Color("c94f7c"), 14.0, true)
			Mk.puff(self, _at_baz(1.4), Color("d77f9c"), 90)
		"wobble":
			Mk.puff(self, _at_baz(0.9), Color("e8e4da"), 24)
		"float":
			Mk.puff(self, _at_baz(1.0), Color("ffb3cc"), 24)
		"puff":
			baz_view.stain(Color("fffdf7"), 15.0, true)
			Mk.puff(self, _at_baz(1.0), Color("fffdf7"), 90)
		"itch":
			Mk.puff(self, _at_baz(1.0), Color("a7c957"), 30)
		"nip":
			Mk.puff(self, _at_baz(0.8), Color("ff8a6b"), 14)
		"net":
			Mk.puff(self, _at_baz(1.0), Color("7fb3a5"), 18)
		"freeze":
			baz_view.stain(Color("7fc4ff"), 9.0)
			Mk.puff(self, _at_baz(1.0), Color("dff4fa"), 60)
		"glow":
			baz_view.stain(Color("6dff2e"), 16.0, true)
			Mk.puff(self, _at_baz(1.4), Color("9dff63"), 40)
		"kelp":
			baz_view.stain(Color("7fae4a"), 14.0)
			Mk.puff(self, _at_baz(1.1), Color("6d8f3a"), 40)
		"soot":
			Mk.puff(self, _at_baz(1.6), Color("35343a"), 26)
		"feathers":
			Mk.puff(self, _at_baz(1.2), Color("fffaf0"), 110)
		"splat":
			Mk.puff(self, _at_baz(1.3), Color("cfe8f3"), 14)
		"slip":
			Mk.puff(self, _at_baz(0.2), Color("fff3b0"), 14)
		"stuck":
			Mk.puff(self, _at_baz(0.6), Color("ffd60a"), 14)


## What the trap itself does once it has gone off.
func _scatter(item: String, spot: String) -> void:
	var at := _at_baz(0.15)
	match item:
		"marbles":
			debris.burst("marble", at, 26, ["2f63a8", "b0382e", "d9a637", "3f8a5a", "e8e0cc"], 2.6)
		"squash":
			debris.burst("squash", at, 18, ["27405a", "33506b"], 3.4)
		"pinecones":
			debris.burst("cone", at, 14, ["8a5a35", "75492a", "9a6a40"], 2.4)
		"cargo":
			debris.burst("foam", at + Vector3(0, 0.8, 0), 16, ["8a5a35", "b8402c", "2f7f86", "d9a036"], 2.6)
		"snow":
			debris.burst("foam", at + Vector3(0, 1.5, 0), 40, ["fbf9ff", "e8ebfb"], 2.2)
		"ice":
			debris.burst("ice", at + Vector3(0, 0.6, 0), 10, ["bfe6f2", "d8f1f8"], 1.8)
		"spring":
			debris.drop("coil", at + Vector3(0, 0.9, 0), "b9bec2", Vector3(6, 3, 9), Vector3(0.6, 4.6, 1.2))
		"mango":
			debris.burst("mango", at + Vector3(0, 1.0, 0), 9, ["f2a03a", "e8693a", "f6c04f"], 2.4)
		"soap":
			debris.drop("soap", at, "b7d1b0", Vector3(2, 9, 1), Vector3(sim.baz.facing * 3.2, 2.2, 0.9))
		"flour", "mix", "chalk", "sugar":
			if level.spots.get(spot, {}).get("door", false) or spot.ends_with("door"):
				debris.drop("bucket", at + Vector3(0, 1.75, 0.3), "8f9a9c", Vector3(2.5, 0.4, 3.0), Vector3(0.3, 0.4, 0.6))
		"beet", "protein", "volcano", "honey", "syrup", "batter", "jam", "butter":
			var goo: Color = Color(str(level.raw.items[item].color))
			debris.burst("blob", at + Vector3(0, 0.8, 0), 12, [goo.to_html(false), goo.lightened(0.2).to_html(false)], 1.9)
