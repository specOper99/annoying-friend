extends SceneTree
## Renders a few staged moments to PNG, for checking the look by eye:
##   godot --path . --fixed-fps 60 --script res://tests/screenshots.gd -- /output/folder

var out: String
var main: Node


func _initialize() -> void:
	out = OS.get_cmdline_user_args()[0]
	Progress.file_path = "user://screenshot_progress.json"
	main = load("res://scenes/main.tscn").instantiate()
	root.add_child(main)
	_run.call_deferred()


func _snap(name: String, seconds := 0.6) -> void:
	# Skip drawing while waiting: far faster on a software renderer. Relies on
	# --fixed-fps 60, and must go if the game ever uses GPU particles.
	RenderingServer.render_loop_enabled = false
	for i in roundi(seconds * 60.0):
		await process_frame
	RenderingServer.render_loop_enabled = true
	for i in 5:
		await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(out + "/" + name + ".png")


func _prank(item: String, spot: String, floor_index: int, task := -1) -> void:
	main._begin()
	var sim: GameSim = main.sim
	sim.player.place(1 - floor_index, 10.0)
	sim.safe_time = 60.0
	if task >= 0:
		sim.task = sim.level.raw.routine[task]
		sim.routine_index = task
	sim.baz.place(floor_index, sim.level.spots[spot].x)
	sim._trigger(sim.level.find_prank(item, spot))


func rigged(item: String, spot: String) -> void:
	var prank: Dictionary = main.sim.level.find_prank(item, spot)
	main.sim.rigged[spot] = prank if not prank.is_empty() else {"item": item, "spot": spot, "name": "", "trigger": "use", "category": ""}


func _run() -> void:
	await _snap("1_title", 1.0)
	for i in [0, 2, 4, 5, 9, 10]:
		main.progress.add_prank(main.level.raw.pranks[i])
	main.progress.add_result("couch_dweller", {"won": true, "medal": "gold", "score": 398, "best_chain": 7})
	main._begin()
	main._press(KEY_ESCAPE)
	await _snap("17_pause", 0.3)
	main._to_title()
	await _snap("18_title_back", 0.3)
	main.hud.show_book(main.progress)
	await _snap("19_book", 0.3)
	main.hud.show_result({"reason": "left", "won": true, "medal": "gold", "score": 428, "best_chain": 7, "spotted": 0, "caught": 0, "pranks": 7, "witnesses": 1, "lost": 0}, true, ["Feeling blue", "Pillow surprise", "Ants in his pants", "Invisible wall", "The express route"])
	await _snap("20_result", 0.3)
	main._begin()
	main.sim.pockets = {"glue": 2, "flour": 1, "balloon": 1}
	main.sim.player.place(0, 13.8)
	main.sim.safe_time = 0.0
	main.sim.baz.facing = -1
	await _snap("2_play", 0.9)
	main.wide_shot = true
	main.sim.player.place(1, 14.9)
	await _snap("3_wide", 1.2)
	main.wide_shot = false
	_prank("glue", "couch", 0, 0)
	await _snap("4_couch")
	_prank("dye", "shower", 1, 4)
	await _snap("5_shower")
	_prank("flour_bomb", "bed", 1, 5)
	await _snap("6_bed")
	_prank("marbles", "stair_top", 1)
	await _snap("7_tumble", 0.7)
	main._begin()
	var crumb: Bystander = main.sim.bystander("landlady")
	crumb.come()
	crumb.actor.place(0, 8.6)
	crumb.actor.facing = 1
	crumb.mood = Bystander.Mood.STAY
	crumb.left = 9.0
	crumb.step = 1
	main.sim.player.place(1, 9.0)
	main.sim.hidden_in = "wardrobe"
	main.sim._trigger(main.sim.level.find_prank("glue", "couch"))
	await _snap("9_witness", 0.7)
	main._begin()
	main.sim.player.place(1, 14.9)
	main.sim.baz.place(0, 17.6)
	main.sim._complete_action({"kind": "distract", "spot": "laptop"})
	main.sim.pending[0].left = 2.1
	main.sim.safe_time = 20.0
	main.sim.bystander("cat").actor.place(0, 16.0)
	main.sim.bystander("cat").step = 1
	await _snap("10_pizza", 3.4)
	main._begin()
	main.sim.player.place(0, 14.4)
	main.sim.baz.place(0, 11.4)
	main.sim.last_seen = {"floor": 0, "x": 14.4}
	main.sim._complete_action({"kind": "wedge", "spot": "hall_door"})
	main.sim._set_state(GameSim.Baz.CHASE)
	rigged("flour", "kitchen_door")
	await _snap("11_wedge", 1.4)
	main._begin()
	main.sim.safe_time = 60.0
	main.sim.player.place(1, 5.2)
	main.sim.player.facing = 1
	main.sim.baz.place(0, 13.7)
	main.sim.baz.facing = -1
	rigged("glue", "kitchen_door")
	rigged("film", "bath_door")
	main.sim.bystander("cat").actor.place(0, 6.6)
	main.sim.bystander("cat").step = 1
	main.sim.bystander("cat").mood = Bystander.Mood.WALK
	await _snap("12_doors", 0.42)
	main._begin()
	main.sim.player.place(2, 3.2)
	main.sim.player.facing = 1
	await _snap("13_hideout", 1.5)
	main.sim.player.place(2, 4.0)
	main.sim.spying = true
	await _snap("14_periscope", 1.0)
	_prank("itch", "couch", 0, 0)
	await _snap("15_itch", 0.8)
	main._begin()
	main.sim.player.place(1, 0.6)
	main.sim.safe_time = 0.0
	await _snap("16_ladder", 1.2)
	main._begin()
	main.sim.score = 200
	main.sim._finish("left")
	await _snap("8_result")
	quit()
