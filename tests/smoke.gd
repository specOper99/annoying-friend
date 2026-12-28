extends SceneTree
## Plays a whole game through the real scene, so view errors show up:
##   godot --headless --path . --fixed-fps 60 --script res://tests/smoke.gd

const Bot := preload("res://tests/bot.gd")


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var main: Node = load("res://scenes/main.tscn").instantiate()
	root.add_child(main)
	await process_frame
	main._begin()
	await process_frame
	if main.hud.touch.size.x < 100.0:
		print("FAIL: the touch controls have no room to show")
		quit(1)
		return
	main.set_physics_process(false) # the bot supplies the input instead
	var bot := Bot.new(main.sim, [
		["desk", "search"], ["cabinet", "search"], ["shower", "rig"], ["trunk", "search"], ["bath_door", "rig"],
		["cupboard", "search"], ["sink", "rig"], ["shelf", "search"], ["couch", "rig"],
		["basket", "rig"], ["stair_top", "rig"], ["toybox", "search"], ["craft"], ["bed", "rig"],
		["laptop", "distract"],
	])
	var seen := {}
	main.sim.event.connect(func(kind: String, data: Dictionary) -> void:
		if data.has("who"): seen[data.who.data.id] = true)
	while not main.sim.finished:
		main.sim.step(1.0 / 60.0, bot.input())
		await process_frame
	print("Bystanders involved: ", seen.keys())
	print("Smoke run finished: ", main.sim.result)
	var ok: bool = main.mode == main.Mode.RESULT and main.sim.result.medal == "gold"
	quit(0 if ok else 1)
