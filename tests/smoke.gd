extends SceneTree
## Plays a whole game through the real scene, so view errors show up:
##   godot --headless --path . --fixed-fps 60 --script res://tests/smoke.gd

const Bot := preload("res://tests/bot.gd")


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	Progress.file_path = "user://smoke_progress.json"
	if FileAccess.file_exists(Progress.file_path):
		DirAccess.remove_absolute(Progress.file_path)
	var main: Node = load("res://scenes/main.tscn").instantiate()
	root.add_child(main)
	await process_frame
	if not await _learn(main):
		print("FAIL: the tutorial")
		quit(1)
		return
	main._begin()
	await process_frame
	if main.hud.touch.size.x < 100.0:
		print("FAIL: the touch controls have no room to show")
		quit(1)
		return
	main.set_physics_process(false) # the bot supplies the input instead
	var bot := Bot.new(main.sim, Bot.HOME_PLAN.duplicate())
	var seen := {}
	main.sim.event.connect(func(kind: String, data: Dictionary) -> void:
		if data.has("who"): seen[data.who.data.id] = true)
	while not main.sim.finished:
		main._advance(1.0 / 60.0, bot.input())
		await process_frame
	print("Bystanders involved: ", seen.keys())
	print("Smoke run finished: ", main.sim.result)
	var ok: bool = main.mode == main.Mode.RESULT and main.sim.result.medal == "gold"
	ok = await _watch(main, 7) and ok
	# Come back later: the record is there, and so is a day left halfway.
	main.set_physics_process(true)
	main._begin()
	main.sim.pockets = {"glue": 2}
	for i in 90:
		await process_frame
	main._press(KEY_ESCAPE)
	main._to_title()
	var left: float = main.sim.time_left
	var score: int = main.progress.best("couch_dweller").score
	main.free()
	main = load("res://scenes/main.tscn").instantiate()
	root.add_child(main)
	await process_frame
	var kept: bool = main.progress.best("couch_dweller").score == score and score > 0 and main.progress.pranks.size() == 7
	kept = kept and main.level.raw.id == "couch_dweller"
	main._continue()
	kept = kept and main.sim.pockets == {"glue": 2} and is_equal_approx(main.sim.time_left, left)
	print("Progress kept: ", kept, ", save size ", main.progress.to_text().length())
	var clock := Time.get_ticks_usec()
	for i in 50:
		main._save_day()
	print("One save takes %.2f ms" % ((Time.get_ticks_usec() - clock) / 50000.0))
	# Now the seaside, without losing the half-finished day at home.
	main._to_title()
	main.hud.level_picked.emit("seaside")
	main._begin()
	await process_frame
	main.set_physics_process(false)
	bot = Bot.new(main.sim, Bot.SEASIDE_PLAN.duplicate())
	while not main.sim.finished:
		main._advance(1.0 / 60.0, bot.input())
		await process_frame
	print("Seaside finished: ", main.sim.result)
	ok = ok and main.mode == main.Mode.RESULT and main.sim.result.medal == "gold"
	ok = await _watch(main, 8) and ok
	kept = kept and main.progress.best("seaside").medal == "gold" and main.progress.open_day(main.levels.couch_dweller) != null
	# And a night in the woods.
	main._to_title()
	main.hud.level_picked.emit("camp")
	main._begin()
	await process_frame
	main.set_physics_process(false)
	bot = Bot.new(main.sim, Bot.CAMP_PLAN.duplicate())
	while not main.sim.finished:
		main._advance(1.0 / 60.0, bot.input())
		await process_frame
	print("Camp finished: ", main.sim.result)
	ok = ok and main.mode == main.Mode.RESULT and main.sim.result.won
	ok = await _watch(main, 8) and ok
	kept = kept and main.progress.best("camp").medal == main.sim.result.medal and main.progress.best("seaside").medal == "gold"
	# Then a day at the gym.
	main._to_title()
	main.hud.level_picked.emit("gym")
	main._begin()
	await process_frame
	main.set_physics_process(false)
	bot = Bot.new(main.sim, Bot.GYM_PLAN.duplicate())
	while not main.sim.finished:
		main._advance(1.0 / 60.0, bot.input())
		await process_frame
	print("Gym finished: ", main.sim.result)
	ok = ok and main.mode == main.Mode.RESULT and main.sim.result.medal == "gold"
	ok = await _watch(main, main.sim.result.best_chain) and ok
	kept = kept and main.progress.best("gym").medal == "gold" and main.progress.best("camp").medal != ""
	# And a night on the train.
	main._to_title()
	main.hud.level_picked.emit("train")
	main._begin()
	await process_frame
	main.set_physics_process(false)
	bot = Bot.new(main.sim, Bot.TRAIN_PLAN.duplicate())
	while not main.sim.finished:
		main._advance(1.0 / 60.0, bot.input())
		await process_frame
	print("Train finished: ", main.sim.result)
	ok = ok and main.mode == main.Mode.RESULT and main.sim.result.medal == "gold"
	ok = await _watch(main, main.sim.result.best_chain) and ok
	kept = kept and main.progress.best("train").medal == "gold" and main.progress.best("gym").medal == "gold"
	# And a week on safari.
	main._to_title()
	main.hud.level_picked.emit("safari")
	main._begin()
	await process_frame
	main.set_physics_process(false)
	bot = Bot.new(main.sim, Bot.SAFARI_PLAN.duplicate())
	while not main.sim.finished:
		main._advance(1.0 / 60.0, bot.input())
		await process_frame
	print("Safari finished: ", main.sim.result)
	ok = ok and main.mode == main.Mode.RESULT and main.sim.result.medal == "gold"
	ok = await _watch(main, main.sim.result.best_chain) and ok
	kept = kept and main.progress.best("safari").medal == "gold" and main.progress.best("train").medal == "gold"
	main.hud.show_book(main.progress)
	print("All levels kept: ", kept)
	DirAccess.remove_absolute(Progress.file_path)
	ok = ok and kept
	quit(0 if ok else 1)


## Goes through the tutorial and on into the first day.
func _learn(main: Node) -> bool:
	var fresh: bool = main.progress.is_new()
	main.hud.lesson_pressed.emit()
	main.set_physics_process(false)
	var bot := Bot.new(main.sim, [["shelf", "search"], ["couch", "rig"], ["stair_top", "rig"]])
	var told := {}
	for i in 60 * 120:
		var input: Dictionary = bot.input()
		if bot.index == 3 and main.lesson.step() == "hide":
			input = bot._steer(0, 12.2) if main.sim.player.floor_index > 0 or absf(main.sim.player.x - 12.2) > 0.08 or not main.sim.player.link.is_empty() else {"interact": true}
		elif main.lesson.step() in ["watch", "chain"]:
			input = {}
		main._advance(1.0 / 60.0, input)
		await process_frame
		told[main.hud.coach_label.text] = true
		if main.sim.finished:
			break
	print("Tutorial: %d messages, learned %s" % [told.size(), main.progress.learned])
	var clean: bool = main.progress.pranks.is_empty() and main.progress.levels.is_empty() and main.progress.days.is_empty()
	main.hud.start_pressed.emit()
	await process_frame
	return fresh and clean and main.progress.learned and told.size() >= 9 and main.lesson == null and main.level.raw.id == "couch_dweller" and main.mode == main.Mode.PLAY


## Watches the highlights from the results, which must change nothing.
func _watch(main: Node, pranks: int) -> bool:
	var day: GameSim = main.sim
	var before: String = main.progress.to_text()
	main.hud.highlights_pressed.emit()
	var shown := {}
	var frames := 0
	main.set_physics_process(true)
	while main.mode == main.Mode.REPLAY and frames < 6000:
		await process_frame
		if main.mode == main.Mode.REPLAY:
			shown[main.hud.caption.text] = true
		frames += 1
	main.set_physics_process(false)
	shown.erase("")
	print("Highlights: %d pranks in %d s" % [shown.size(), frames / 60])
	return shown.size() == pranks and main.mode == main.Mode.RESULT and main.sim == day and main.progress.to_text() == before
