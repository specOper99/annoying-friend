extends SceneTree
## Every trap, trick, habit and person has a sound, and sounds stop when asked:
##   godot --headless --path . --fixed-fps 60 --script res://tests/sounds.gd

var checks := 0
var failed := 0


func _initialize() -> void:
	_run.call_deferred()


func _check(good: bool, what: String) -> void:
	checks += 1
	if not good:
		failed += 1
		print("FAIL: ", what)


func _run() -> void:
	Progress.file_path = "user://sounds_progress.json"
	var main: Node = load("res://scenes/main.tscn").instantiate()
	root.add_child(main)
	await process_frame
	var sfx: Sfx = main.sfx
	var has := func(called: String, why: String) -> void: _check(sfx.sounds.has(called), "%s for %s" % [called, why])
	for id: String in main.levels:
		main._open_level(id)
		var level: LevelData = main.level
		for prank: Dictionary in level.raw.pranks:
			_check(Foley.REACT.has(prank.react), "%s: %s" % [id, prank.name])
		for spot: Dictionary in level.raw.spots:
			if spot.has("distraction"):
				has.call(Foley.LURES.get(spot.id, "nothing"), "%s in %s" % [spot.id, id])
		for task: Dictionary in level.raw.routine:
			if task.pose not in ["sit", "bounce", "peer"]:
				has.call(Foley.HABITS.get(task.pose, "nothing"), task.label)
		for who: Dictionary in level.raw.bystanders:
			var model: String = who.get("model", who.id)
			if Foley.ANIMALS.has(model):
				has.call(Foley.ANIMALS[model], who.name)
			else:
				_check(Foley.PEOPLE.has(model), "%s has a voice" % who.name)
		_check(sfx.air.playing, id + " is not silent")
	for react: Array in Foley.REACT.values():
		has.call(react[0], "a trap")
		has.call(react[1], "a trap")
	for called: String in Foley.RIG.values() + Foley.BELLS.values() + Sfx.MIX.keys():
		if called not in ["air", "fire", "lap", "howl", "kettle", "whistle"]:
			has.call(called, "the mix")
	for floors: Dictionary in Foley.FLOORS.values():
		for under: String in floors.values():
			has.call("step_" + under, "a floor")
	for voice: String in ["man", "woman"]:
		for how: String in ["_short", "_long", "_gasp", "_yell"]:
			has.call(voice + how, "somebody")

	# Hums last as long as somebody asks for them.
	main._open_level(main.levels.keys()[0])
	sfx.hum("eat")
	_check(sfx.hums.has("eat"), "eating is heard")
	for i in 30:
		await process_frame
	_check(not sfx.hums.has("eat"), "and then it is not")
	# Sounds in the dozens do not run out of voices, and all stop together.
	for i in 40:
		sfx.play("pop")
	sfx.later(0.2, "thud")
	sfx.quiet_down()
	_check(sfx.waiting.is_empty() and not sfx.voices.any(func(one: AudioStreamPlayer2D) -> bool: return one.playing), "silence")
	# Left is left, and far is faint.
	sfx.ear = Vector3(10, 0, 0)
	_check(sfx._side(Vector3(2, 0, 0)).x < sfx._side(Vector3(18, 0, 0)).x, "left is left")
	_check(sfx._loss(Vector3(18, 0, 0)) < sfx._loss(Vector3(12, 0, 0)), "far is faint")
	_check(sfx._loss(main.foley._carried(Vector3(18, 0, 0))) > -5.0, "a prank is heard everywhere")
	print("%d sound checks, %d failed" % [checks, failed])
	quit(0 if failed == 0 else 1)
