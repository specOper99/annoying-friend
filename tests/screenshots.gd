extends SceneTree
## Renders a few staged moments to PNG, for checking the look by eye. Add
## `seaside`, `camp`, `gym`, `train` or `safari` after the folder for the other levels, `lesson` for the
## tutorial, or `film` and a level id for its highlights:
##   godot --path . --fixed-fps 60 --script res://tests/screenshots.gd -- /output/folder

const Bot := preload("res://tests/bot.gd")

var out: String
var main: Node


func _initialize() -> void:
	out = OS.get_cmdline_user_args()[0]
	# Each run starts with nothing saved, and two can run side by side.
	Progress.file_path = "user://screenshots_%d.json" % OS.get_process_id()
	main = load("res://scenes/main.tscn").instantiate()
	root.add_child(main)
	_run.call_deferred()


func _finalize() -> void:
	DirAccess.remove_absolute(Progress.file_path)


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
	if "lesson" in OS.get_cmdline_user_args():
		await _lesson()
		quit()
		return
	if "film" in OS.get_cmdline_user_args():
		await _film(OS.get_cmdline_user_args()[-1])
		quit()
		return
	if OS.get_cmdline_user_args().size() > 1:
		await call("_" + OS.get_cmdline_user_args()[1])
		quit()
		return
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


## Baz about his business at a stop of his routine.
func _busy(index: int, floor_index: int, x: float) -> void:
	main._begin()
	main.sim.safe_time = 60.0
	main.sim.player.place(floor_index, x)
	main.sim.routine_index = index
	main.sim.task = main.level.raw.routine[index]
	var at: Dictionary = main.level.spots[main.sim.task.spot]
	main.sim.baz.place(int(at.floor), main.sim.task.get("x", at.x))
	main.camera.position = Vector3(clampf(x, 5.0, 15.0), main.camera.position.y, main.camera.position.z)


func _caught_out(index: int, item: String, floor_index: int, x: float) -> void:
	_busy(index, floor_index, x)
	main.sim._arrive()
	main.sim._trigger(main.level.find_prank(item, main.sim.task.spot))


func _safari() -> void:
	main.hud.level_picked.emit("safari")
	await _snap("v01_title", 1.0)
	for at: Array in [["v02_stew", 0, 0, 10.0], ["v03_jeep", 1, 0, 5.0], ["v04_buffet", 2, 0, 15.0], ["v05_camera", 3, 1, 15.0], ["v06_chair", 4, 1, 14.5], ["v07_tub", 5, 1, 9.0], ["v08_bed", 6, 1, 5.0]]:
		_busy(at[1], at[2], at[3])
		await _snap(at[0], 1.7)
	main.wide_shot = true
	await _snap("v09_wide", 1.6)
	main.wide_shot = false
	_busy(6, 2, 6.0)
	await _snap("v10_lookout", 1.6)
	for shot: Array in [["v11_hose", "bucket_hatch", "trunk", 0, 1.5], ["v12_mud", "bucket_veranda", "mud", 2, 1.9], ["v13_fling", "bucket_bath", "peanut", 5, 1.6]]:
		var spot: Dictionary = main.level.spots[shot[1]]
		_busy(shot[3], int(spot.floor), clampf(spot.x + 2.5, 5.0, 15.0))
		var mabel: Bystander = main.sim.elephant()
		main.sim.rigged[shot[1]] = main.level.find_prank(shot[2], shot[1])
		main.sim._call_elephant(shot[1])
		mabel.actor.x = spot.x
		await _snap(shot[0] + "_reach", 0.7)
		main.sim._arrive()
		await _snap(shot[0], shot[4])
	for shot: Array in [["v14_shell", "turtle", 5, 1.4], ["v15_eject", "spring", 1, 0.5], ["v16_burn", "chilli", 0, 0.8], ["v17_bird", "plumage", 4, 1.6], ["v18_panda", "polish", 3, 1.6]]:
		var spot: String = main.level.raw.routine[shot[2]].spot
		_busy(shot[2], int(main.level.spots[spot].floor), clampf(main.level.spots[spot].x, 5.0, 15.0))
		main.sim._arrive()
		main.sim._trigger(main.level.find_prank(shot[1], spot))
		await _snap(shot[0], shot[3])


func _train() -> void:
	main.hud.level_picked.emit("train")
	await _snap("t01_title", 1.0)
	for at: Array in [["t02_supper", 0, 0, 9.5], ["t03_trolley", 1, 0, 9.5], ["t04_case", 2, 0, 16.6], ["t05_view", 3, 1, 17.0], ["t06_chair", 4, 1, 15.6], ["t07_basin", 5, 1, 10.0], ["t08_berth", 6, 1, 5.6]]:
		_busy(at[1], at[2], at[3])
		await _snap(at[0], 1.7)
	main.wide_shot = true
	await _snap("t09_wide", 1.6)
	main.wide_shot = false
	_busy(6, 2, 7.6)
	await _snap("t10_roof", 1.6)
	main.sim.time_left = main.level.raw.time_limit - main.level.raw.tunnels[0] + 0.5
	main.sim.safe_time = 0.0
	await _snap("t11_tunnel_roof", 3.0)
	_busy(1, 0, 9.0)
	await _snap("t12_tunnel", 1.6)
	main.sim.time_left = main.level.raw.time_limit - 80.0
	for shot: Array in [["t13_soup", "brake", 0, 1.4], ["t14_ride", "brake", 1, 0.35], ["t15_cake", "brake", 1, 2.6], ["t16_case", "brake", 2, 1.0], ["t17_linen", "brake", 6, 0.4], ["t18_soot", "polish", 3, 1.6],
			["t19_jam", "jam", 4, 1.2], ["t20_blue", "ink", 5, 1.2], ["t21_burn", "paprika", 0, 0.8], ["t22_snow", "snow", 6, 1.0]]:
		var spot: String = main.level.raw.routine[shot[2]].spot
		_busy(shot[2], main.level.spots[spot].floor, clampf(main.level.spots[spot].x + 2.0, 5.0, 15.0))
		main.sim._arrive()
		if shot[1] == "brake":
			main.sim._brake("cord_diner")
		else:
			main.sim._trigger(main.level.find_prank(shot[1], spot))
		await _snap(shot[0], shot[3])
	for shot: Array in [["t23_traps_down", 0, 0, 13.0], ["t24_traps_up", 4, 1, 10.0]]:
		_busy(shot[1], shot[2], shot[3])
		for trap: Array in [["butter", "diner_aisle"], ["butter", "lounge_rug"], ["cargo", "van_floor"], ["jam", "sleeper_door"], ["sugar", "lounge_door"]]:
			main.sim.rigged[trap[1]] = main.level.find_prank(trap[0], trap[1])
		await _snap(shot[0], 1.2)
	_busy(1, 0, 9.0)
	main.sim.rigged["wedcake"] = main.level.find_prank("sugar", "wedcake")
	main.sim._arrive()
	main.sim._brake("cord_diner")
	await _snap("t25_in_cake", 1.4)
	await _snap("t26_icing", 2.6)
	_busy(6, 1, 5.0)
	main.sim._arrive()
	main.sim._brake("cord_diner")
	await _snap("t27_linen", 1.3)
	await _snap("t28_linen", 1.0)


func _gym() -> void:
	main.hud.level_picked.emit("gym")
	await _snap("g01_title", 1.0)
	_busy(0, 1, 7.4)
	await _snap("g02_jog", 1.8)
	_busy(1, 1, 13.0)
	await _snap("g03_curl", 1.6)
	_busy(2, 1, 9.0)
	await _snap("g04_tan", 1.6)
	_busy(3, 0, 3.3)
	await _snap("g05_steam", 1.6)
	_busy(4, 0, 9.6)
	await _snap("g06_belt", 1.6)
	_busy(5, 0, 17.0)
	await _snap("g07_ball", 1.8)
	_busy(6, 1, 15.2)
	await _snap("g08_juice", 1.6)
	main.wide_shot = true
	main.sim.bystander("tiny").actor.place(0, 12.3)
	await _snap("g09_wide", 1.6)
	main.wide_shot = false
	for shot: Array in [["g10_power", "power", 0, 0, 0.45], ["g11_wobble", "power", 4, 1, 1.0], ["g12_smoothie", "power", 6, 0, 1.2],
			["g13_float", "gas", 5, 1, 2.4], ["g14_tan", "beet", 2, 0, 1.2], ["g15_stuck", "resin", 1, 0, 1.2], ["g16_steam", "power", 3, 1, 0.4], ["g17_volcano", "volcano", 6, 0, 1.2]]:
		var spot: String = main.level.raw.routine[shot[2]].spot
		_busy(shot[2], 1 - shot[3], clampf(main.level.spots[spot].x, 5.0, 15.0))
		if shot[1] == "power":
			for dial: Dictionary in main.level.raw.spots:
				if dial.get("dial", "") == spot:
					main.sim._complete_action({"kind": "crank", "spot": dial.id})
		else:
			main.sim._trigger(main.level.find_prank(shot[1], spot))
		await _snap(shot[0], shot[4])
	_busy(0, 1, 7.4)
	main.sim.rigged["ballbin"] = main.level.find_prank("itching", "ballbin")
	main.sim._complete_action({"kind": "crank", "spot": "treaddial"})
	await _snap("g18_bin", 2.2)
	_busy(3, 0, 3.3)
	main.sim.rigged["plunge"] = main.level.find_prank("ice", "plunge")
	main.sim._complete_action({"kind": "crank", "spot": "steamdial"})
	await _snap("g19_plunge", 2.4)
	_busy(4, 0, 13.0)
	main.sim.rigged["roof_tiles"] = main.level.find_prank("squash", "roof_tiles")
	main.sim.rigged["studio_floor"] = main.level.find_prank("oil", "studio_floor")
	main.sim.rigged["spa_door"] = main.level.find_prank("resin", "spa_door")
	main.sim.player.place(1, 12.5)
	await _snap("g20_traps", 0.6)
	_busy(1, 1, 13.0)
	var dee: Bystander = main.sim.bystander("coach")
	dee.come()
	dee.actor.place(0, 14.8)
	main.sim._startle("tiny")
	await _snap("g21_dee", 0.5)
	main.sim.player.place(1, 14.65)
	main.sim.player.enter_link(main.level.raw.links[2], false)
	await _snap("g22_wall", 0.5)
	main.sim.score = 700
	main.sim._finish("left")
	await _snap("g23_result", 0.3)
	main._to_title()
	main.hud.show_book(main.progress)
	await _snap("g24_book", 0.3)


func _camp() -> void:
	main.hud.level_picked.emit("camp")
	await _snap("c01_title", 1.0)
	_busy(0, 0, 8.6)
	await _snap("c02_bed", 1.8)
	_busy(1, 0, 11.6)
	await _snap("c03_chair", 1.6)
	_busy(2, 0, 11.0)
	await _snap("c04_smores", 1.6)
	_busy(3, 1, 7.2)
	await _snap("c05_cream", 1.6)
	_busy(4, 1, 13.4)
	await _snap("c06_owls", 1.6)
	_busy(5, 0, 15.0)
	await _snap("c07_fish", 1.8)
	main.wide_shot = true
	await _snap("c08_wide", 1.6)
	main.wide_shot = false
	_busy(4, 1, 10.6)
	main.sim.cooldowns["decklamp"] = GameSim.LANTERN_OUT + GameSim.LANTERN_REST
	main.sim.baz.place(1, 12.6)
	main.sim.baz.facing = -1
	main.sim.state = GameSim.Baz.WALK
	await _snap("c09_dark", 0.8)
	_caught_out(3, "goo", 1, 4.6)
	await _snap("c10_glow", 1.2)
	_caught_out(5, "line", 0, 15.2)
	main.sim.rigged["lake"] = main.level.find_prank("ice", "lake")
	await _snap("c11_lake", 2.0)
	_busy(4, 1, 13.0)
	main.sim.rigged["lake"] = main.level.find_prank("ice", "lake")
	main.sim.baz.place(1, 16.15)
	main.sim._trigger(main.level.find_prank("soap", "lookout_floor"))
	await _snap("c12_over", 0.5)
	_busy(3, 1, 9.6)
	main.sim.baz.place(1, 6.8)
	main.sim.rigged["canopy_floor"] = main.level.find_prank("pinecones", "canopy_floor")
	main.sim._trigger(main.level.find_prank("syrup", "tree_door"))
	await _snap("c13_door", 1.0)
	_busy(0, 0, 15.2)
	main.sim.rigged["jetty_boards"] = main.level.find_prank("net", "jetty_boards")
	var fern: Bystander = main.sim.bystander("ranger")
	fern.come()
	fern.actor.place(0, 17.6)
	main.sim.bystander("raccoon").actor.place(0, 13.0)
	await _snap("c14_fern", 1.4)
	main.sim._startle("raccoon")
	await _snap("c15_raccoon", 0.5)
	main.sim.player.place(1, 14.5)
	main.sim.player.enter_link(main.level.raw.links[2], false)
	await _snap("c16_pole", 0.12)
	main.sim.score = 500
	main.sim._finish("left")
	await _snap("c17_result", 0.3)
	main._to_title()
	main.hud.show_book(main.progress)
	await _snap("c18_book", 0.3)


func _seaside() -> void:
	main.hud.level_picked.emit("seaside")
	await _snap("s1_title", 1.0)
	_busy(0, 0, 10.4)
	await _snap("s2_armchair", 1.6)
	_busy(1, 0, 6.0)
	await _snap("s3_tin", 1.6)
	_busy(2, 1, 4.2)
	await _snap("s4_suncream", 1.6)
	_busy(3, 1, 14.6)
	await _snap("s5_tub", 1.6)
	_busy(4, 1, 15.8)
	await _snap("s6_scope", 1.6)
	_busy(5, 0, 14.8)
	await _snap("s7_hammock", 1.8)
	main.wide_shot = true
	await _snap("s8_wide", 1.6)
	main.wide_shot = false
	_caught_out(0, "crab", 0, 10.6)
	await _snap("s9_crab", 0.9)
	_caught_out(2, "plumage", 1, 4.6)
	await _snap("s10_feathers", 1.2)
	_caught_out(3, "ice", 1, 14.4)
	await _snap("s11_ice", 1.2)
	_caught_out(3, "kelp", 1, 14.4)
	await _snap("s12_kelp", 1.2)
	_caught_out(4, "soot", 1, 15.8)
	await _snap("s13_soot", 1.0)
	_caught_out(5, "bungee", 0, 14.8)
	main.sim.rigged["pool"] = main.level.find_prank("ice", "pool")
	await _snap("s14_pool", 2.0)
	_busy(1, 0, 12.4)
	main.sim.rigged["deck_door"] = main.level.find_prank("honey", "deck_door")
	main.sim.baz.place(0, 11.0)
	main.sim._trigger(main.level.find_prank("net", "den_floor"))
	await _snap("s15_net", 1.0)
	_busy(1, 1, 3.8)
	main.sim.baz.place(1, 2.95)
	main.sim.rigged["bin"] = main.level.find_prank("kelp", "bin")
	main.sim._trigger(main.level.find_prank("soap", "wash_floor"))
	await _snap("s16_chute", 0.35)
	main.sim.player.place(0, 3.4)
	await _snap("s17_bin", 1.6)
	_busy(0, 0, 14.6)
	main.sim.rigged["den_floor"] = main.level.find_prank("net", "den_floor")
	var kai: Bystander = main.sim.bystander("lifeguard")
	kai.come()
	kai.actor.place(0, 17.3)
	main.sim.bystander("gull").actor.place(0, 15.6)
	await _snap("s18_kai", 1.4)
	main.sim._startle("gull")
	await _snap("s19_gull", 0.5)
	main.sim.score = 430
	main.sim._finish("left")
	await _snap("s20_result", 0.3)
	main._to_title()
	main.hud.show_book(main.progress)
	await _snap("s21_book", 0.3)


## A whole day by the bot, then every prank of the highlights as it goes off.
func _film(id: String) -> void:
	main.hud.level_picked.emit(id)
	main._begin()
	main.set_physics_process(false)
	RenderingServer.render_loop_enabled = false
	var bot := Bot.new(main.sim, {"seaside": Bot.SEASIDE_PLAN, "camp": Bot.CAMP_PLAN, "gym": Bot.GYM_PLAN, "train": Bot.TRAIN_PLAN, "safari": Bot.SAFARI_PLAN}.get(id, Bot.HOME_PLAN).duplicate())
	while not main.sim.finished:
		main._advance(1.0 / 60.0, bot.input())
	await _snap("f0_result", 0.3)
	main.hud.highlights_pressed.emit()
	main.set_physics_process(true)
	RenderingServer.render_loop_enabled = false
	for i in main.tape.best.size():
		while main.mode == main.Mode.REPLAY and (main.tape.scene < i or main.tape.since() < 38):
			await process_frame
		await _snap("f%d" % (i + 1), 0.0)
		RenderingServer.render_loop_enabled = false
	while main.mode == main.Mode.REPLAY:
		await process_frame
	await _snap("f9_back", 0.3)


func _lesson() -> void:
	await _snap("l0_title", 1.0)
	main.hud.lesson_pressed.emit()
	var sim: GameSim = main.sim
	await _snap("l1_walk", 1.0)
	sim.player.place(0, 8.5)
	await _snap("l2_search", 1.2)
	sim._complete_action({"kind": "search", "spot": "shelf"})
	await _snap("l3_glue", 0.6)
	sim._complete_action({"kind": "rig", "spot": "couch", "item": "glue"})
	sim.player.place(0, 13.6)
	await _snap("l4_stairs", 1.0)
	sim.player.place(1, 18.2)
	await _snap("l5_marbles", 1.0)
	sim._complete_action({"kind": "rig", "spot": "stair_top", "item": "marbles"})
	await _snap("l6_down", 0.5)
	sim.player.place(0, 12.2)
	await _snap("l7_hide", 1.0)
	sim.hidden_in = "curtain"
	await _snap("l8_watch", 3.0)
	while sim.landed.is_empty():
		await process_frame
	await _snap("l9_chain", 1.6)
	while main.lesson.step() != "leave":
		await process_frame
	sim.hidden_in = ""
	await _snap("m1_leave", 1.0)
	sim._finish("left")
	await _snap("m2_done", 0.4)
