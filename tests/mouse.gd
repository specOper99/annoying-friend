extends SceneTree
## Plays with nothing but mouse events, sent through the window like real ones:
## the tutorial, a chain at home, and a try at clicking everything there is.
##   godot --headless --path . --fixed-fps 60 --script res://tests/mouse.gd

var main: Node
var failed := 0
var checks := 0


func _initialize() -> void:
	_run.call_deferred()


func _check(good: bool, what: String) -> void:
	checks += 1
	if not good:
		failed += 1
		print("FAIL: ", what)


func _run() -> void:
	Progress.file_path = "user://mouse_progress.json"
	if FileAccess.file_exists(Progress.file_path):
		DirAccess.remove_absolute(Progress.file_path)
	main = load("res://scenes/main.tscn").instantiate()
	root.add_child(main)
	await process_frame
	await _lesson()
	await _home()
	await _menus()
	await _panels()
	for id: String in main.levels:
		await _everything(id)
	DirAccess.remove_absolute(Progress.file_path)
	print("%d mouse checks, %d failed" % [checks, failed])
	quit(1 if failed > 0 else 0)


func _move(at: Vector2) -> void:
	var event := InputEventMouseMotion.new()
	event.position = at
	event.global_position = at
	root.push_input(event, true)


func _click(at: Vector2, button := MOUSE_BUTTON_LEFT) -> void:
	_move(at)
	for down: bool in [true, false]:
		var event := InputEventMouseButton.new()
		event.position = at
		event.global_position = at
		event.button_index = button
		event.pressed = down
		root.push_input(event, true)


## Where to click for a spot: its twinkle, or the middle of the thing.
func _place(id: String) -> Vector2:
	var marker: Node3D = main.house.markers[id]
	if marker.visible:
		return main.camera.unproject_position(marker.position)
	return main.mouse._outline(main.level.spots[id]).get_center()


func _frames(n: int) -> void:
	for i in n:
		await process_frame


func _use(id: String, button := MOUSE_BUTTON_LEFT) -> void:
	_click(_place(id), button)
	await _until(func() -> bool: return main.mouse.errand == null and main.sim.action.is_empty(), 900)


func _until(ready: Callable, most: int) -> void:
	for i in most:
		await process_frame
		if ready.call():
			return


func _lesson() -> void:
	main.hud.lesson_pressed.emit()
	await _frames(70)
	_move(Vector2(640, 300))
	await _frames(2)
	_check(main.hud.coach_label.text.contains("Click"), "the tutorial talks about clicking")
	await _use("shelf")
	_check(main.sim.pockets.has("glue"), "a click searches the shelf")
	await _use("couch")
	_check(main.sim.rigged.has("couch"), "a click glues the couch")
	var stairs: Dictionary = main.level.raw.links[0]
	await _frames(60)
	_click(main.camera.unproject_position(Vector3(lerpf(stairs.a[1], stairs.b[1], 0.5), 1.7, HouseView.LINK_Z)))
	_check(main.mouse.errand != null and not main.mouse.errand.way.is_empty(), "the stairs can be clicked")
	await _until(func() -> bool: return main.mouse.errand == null, 600)
	_check(main.sim.player.floor_index == 1, "and lead up")
	_click(_place("stair_top"), MOUSE_BUTTON_RIGHT)
	await _frames(2)
	_check(main.sim.sneaking, "a right click sneaks")
	await _until(func() -> bool: return main.sim.rigged.has("stair_top"), 600)
	_check(main.sim.rigged.has("stair_top"), "marbles on the top step")
	await _frames(90)
	_click(main.camera.unproject_position(Vector3(12.8, 0.1, 0.0)))
	await _until(func() -> bool: return main.mouse.errand == null, 900)
	_check(main.sim.player.floor_index == 0, "a click on the floor below goes down")
	await _frames(60)
	await _use("curtain")
	_check(main.sim.hidden_in == "curtain", "a click hides")
	await _until(func() -> bool: return main.lesson.step() == "leave", 60 * 60)
	_check(main.lesson.step() == "leave", "both pranks land")
	await _use("front_door")
	await _frames(5)
	_check(main.sim.finished and main.progress.learned, "and out of the door")


## Items by hand, mixing, pockets and the other ways to use the pointer.
func _home() -> void:
	main._to_title()
	main._open_level("couch_dweller")
	main._begin()
	await _frames(5)
	var sim: GameSim = main.sim
	sim.baz.place(1, 1.5)
	sim.state = GameSim.Baz.USE
	sim.use_left = 1000.0
	sim.pockets = {"glue": 1, "flour": 1, "balloon": 1}
	await _frames(3)
	var slot := func(i: int) -> Vector2: return main.hud.pockets[i].slot.get_global_rect().get_center()
	_click(slot.call(0))
	await _frames(2)
	_check(main.mouse.item == "glue" and main.hud.in_hand.visible, "an item comes along in the hand")
	main.sim.player.place(0, 13.0)
	await _frames(120)
	_click(_place("basket"))
	_check(main.mouse.errand == null and main.hud.toast.text.contains("no use"), "it says when an item is no use")
	_click(_place("couch"))
	await _until(func() -> bool: return sim.rigged.has("couch"), 600)
	_check(sim.rigged.has("couch") and main.mouse.item == "", "used up on the couch")
	await _frames(3)
	_click(slot.call(0))
	await _frames(1)
	_click(slot.call(1))
	await _frames(3)
	_check(sim.pockets.has("flour_bomb") and not sim.pockets.has("flour"), "one item on another mixes them")
	_click(Vector2(640, 400), MOUSE_BUTTON_WHEEL_DOWN)
	_check(main.wide_shot, "the wheel shows the whole house")
	_click(Vector2(640, 400), MOUSE_BUTTON_WHEEL_UP)
	_check(not main.wide_shot, "and comes back")
	await _frames(60)
	var from: float = main.camera.position.x
	_move(Vector2(5, 300))
	await _frames(60)
	_check(main.camera.position.x < from - 1.5, "the edge of the window moves the view")
	_move(Vector2(640, 300))
	# The keyboard always wins
	_click(main.camera.unproject_position(Vector3(main.camera.position.x - 3.0, 0.1, 0.0)))
	_check(main.mouse.errand != null, "walking to a click")
	var key := InputEventKey.new()
	key.physical_keycode = KEY_E
	key.pressed = true
	root.push_input(key)
	await _frames(2)
	_check(main.mouse.errand == null, "until a key is pressed")
	_click(main.hud.clock_panel.get_global_rect().get_center())
	_check(main.mode == main.Mode.PAUSE, "the clock pauses")


## Every spot must answer to a click on it, close by and from afar.
## The button that says this, wherever it is on the screen.
func _button(words: String) -> Button:
	for one: Button in main.hud.menu.find_children("*", "Button", true, false):
		if not one.is_queued_for_deletion() and (one.text == words or one.get("caption") != null and one.caption.text == words):
			return one
	return null


func _choose(words: String) -> void:
	var one := _button(words)
	_check(one != null, "there is a button '%s'" % words)
	if one != null:
		_click(one.get_global_transform_with_canvas() * (one.size / 2.0))
	await _frames(40)


func _tap(at: Vector2) -> void:
	for down: bool in [true, false]:
		var event := InputEventScreenTouch.new()
		event.position = at
		event.pressed = down
		root.push_input(event, true)


func _menus() -> void:
	main._to_title()
	await _frames(40)
	await _choose("Prank book")
	await _choose(main.levels.train.raw.title)
	_check(main.hud.menu.find_children("*", "Label", true, false).any(func(l: Label) -> bool: return l.text == "0 of 20 found"), "the tabs turn to another place")
	main._press(KEY_ESCAPE)
	await _frames(40)
	_check(main.hud.on_title, "Esc puts the book away")
	await _choose("Sound: on")
	_check(main.progress.quiet and AudioServer.is_bus_mute(0) and _button("Sound: off") != null, "the sound goes off")
	await _choose("Sound: off")
	_check(not main.progress.quiet and not AudioServer.is_bus_mute(0), "and on again")
	main._begin()
	await _frames(60)
	_tap(Vector2(300, 58))
	await _frames(40)
	_check(main.mode == main.Mode.PAUSE, "a finger can pause")
	var before: float = main.sim.time_left
	await _choose("Start over")
	_check(main.mode == main.Mode.PAUSE and _button("Sure?") != null, "starting over asks first")
	await _choose("Sure?")
	_check(main.mode == main.Mode.PLAY and main.sim.time_left > before, "and then does")
	main._press(KEY_ESCAPE)
	await _frames(40)
	await _choose("Save and leave")
	_check(_button("Continue") != null, "the day waits on the title screen")
	main.hud.show_result({"reason": "left", "won": true, "medal": "gold", "score": 428, "best_chain": 7, "spotted": 0, "caught": 0, "pranks": 7, "witnesses": 1, "lost": 0}, true, [])
	await _frames(60)
	await _choose("Next place")
	await _until(func() -> bool: return main.level.raw.id != main.home, 600)
	_check(main.hud.on_title and main.level.raw.id == "seaside", "the next place is the seaside")
	main.hud.touch.active = false


## The panels stay on the screen, whatever they say, and clear of Baz's words.
func _panels() -> void:
	main._open_level(main.levels.keys()[0])
	main._begin()
	var hud: Hud = main.hud
	var sim: GameSim = main.sim
	var screen := Rect2(Vector2(-12, -12), hud.play.size + Vector2(24, 24))
	sim.safe_time = 60.0
	sim.player.place(1, 4.0)
	sim.baz.place(0, sim.level.spots.couch.x)
	sim.pockets = {"glue": 2, "flour": 1, "balloon": 1}
	await _frames(5)
	_check(hud.craft.visible, "it offers to mix")
	sim._trigger(sim.level.find_prank("glue", "couch"))
	await _frames(30)
	for panel: Control in [hud.clock_panel, hud.meter, hud.plan, hud.pocket_panel, hud.craft, hud.toast_box, hud.pip]:
		_check(panel.is_visible_in_tree() and screen.encloses(panel.get_global_rect()), "%s is on the screen" % panel)
	_check(hud.pockets[0].count.visible and not hud.pockets[1].count.visible, "only two or more are counted")
	sim.lives = 3
	await _frames(60)
	_check(hud.lost == [0.0, 0.0, 0.0, 1.0], "a heart is lost")
	main._begin()
	await _frames(3)
	_check(hud.lost == [0.0, 0.0, 0.0, 0.0], "and back the next day")
	hud.spoken = hud.prompt.get_rect().grow(5.0)
	hud._step_aside(hud.prompt)
	_check(not hud.prompt.get_rect().intersects(hud.spoken), "the prompt lets him finish")


func _everything(id: String) -> void:
	main._to_title()
	main._open_level(id)
	main._begin()
	await _frames(2)
	_check(main.hud.hearts.size() == main.sim.lives and main.hud.lost.max() == 0.0, "%s: as many hearts as lives" % id)
	main.set_physics_process(false)
	for wide: bool in [false, true]:
		main.wide_shot = wide
		for spot: Dictionary in main.level.raw.spots:
			main.sim.player.place(int(spot.floor), spot.x)
			main.camera_at = main._camera_goal()
			await process_frame
			await process_frame
			if main.sim.option_at(spot.id).is_empty():
				continue
			var got := ""
			# From afar a twinkle can hang right in front of something else.
			for aside: Vector2 in [Vector2.ZERO, Vector2(12, 0), Vector2(-12, 0), Vector2(0, 12)] if wide else [Vector2.ZERO]:
				_move(_place(spot.id) + aside)
				main.mouse._look()
				got = main.mouse.over.get("spot", "")
				if got == spot.id:
					break
			_check(got == spot.id, "%s: a click on %s gets %s (%s)" % [id, spot.id, got if got != "" else "nothing", "wide" if wide else "near"])
	main.wide_shot = false
	for link: Dictionary in main.level.raw.links:
		for up: bool in [true, false]:
			if up and link.get("down_only", false):
				continue
			var from: Array = link.a if up else link.b
			main.sim.player.place(int(from[0]), from[1])
			main.camera_at = main._camera_goal()
			await process_frame
			await process_frame
			# Something in front of it may be meant instead, but not all the way.
			var found := false
			for part: float in [0.3, 0.45, 0.6, 0.75, 0.9]:
				var on := Vector2(lerpf(link.a[1], link.b[1], part), lerpf(link.a[0], link.b[0], part) * LevelData.FLOOR_HEIGHT)
				_move(main.camera.unproject_position(Vector3(on.x, on.y, HouseView.LINK_Z)))
				main.mouse._look()
				found = found or (main.mouse.over.get("way", {}).get("id", "") == link.id and main.mouse.over.up == up)
			_check(found, "%s: cannot click %s %s" % [id, link.id, "up" if up else "down"])
	# From the way in, every spot can be walked to and every floor reached.
	for spot: Dictionary in main.level.raw.spots:
		var sim := GameSim.new(main.level)
		for who in sim.bystanders:
			who.mood = Bystander.Mood.AWAY
		var errand := Errand.to_spot(main.level, spot.id)
		for i in 60 * 40:
			sim.state = GameSim.Baz.GLOAT
			sim.state_time = 9.0
			sim.step(1.0 / 60.0, errand.input(sim))
			if errand.done:
				break
		_check(errand.done and sim.player.floor_index == int(spot.floor) and absf(sim.player.x - spot.x) < 0.1, "%s: cannot walk to %s" % [id, spot.id])
	main.set_physics_process(true)
