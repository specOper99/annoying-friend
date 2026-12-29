extends SceneTree
## Headless rule tests:
##   godot --headless --path . --script res://tests/run_tests.gd
## Add `-- word` to run only the tests whose name contains that word.

const Bot := preload("res://tests/bot.gd")
const LEVEL := "res://data/levels/couch_dweller.json"
const SEASIDE := "res://data/levels/seaside.json"
const CAMP := "res://data/levels/camp.json"
const GYM := "res://data/levels/gym.json"
const TRAIN := "res://data/levels/train.json"
const SAFARI := "res://data/levels/safari.json"
const SEASIDE_PLAN := Bot.SEASIDE_PLAN
const DT := 1.0 / 60.0

var failures := 0
var checks := 0


func _init() -> void:
	var args := OS.get_cmdline_user_args()
	var filter: String = args[0] if not args.is_empty() else ""
	for method: Dictionary in get_method_list():
		if method.name.begins_with("test_") and (filter == "" or filter in method.name):
			print("- ", method.name)
			call(method.name)
	print("%d checks, %d failed" % [checks, failures])
	quit(1 if failures > 0 else 0)


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		failures += 1
		print("  FAILED: ", what)


func new_sim() -> GameSim:
	return GameSim.new(LevelData.load_file(LEVEL))


func seaside() -> GameSim:
	return GameSim.new(LevelData.load_file(SEASIDE))


func run_for(sim: GameSim, seconds: float, input := {}) -> void:
	for i in roundi(seconds / DT):
		sim.step(DT, input)


## Puts the player safely out of the way.
func tuck_away(sim: GameSim) -> void:
	sim.player.place(1, 19.3)
	sim.hidden_in = "plant"


func rig(sim: GameSim, item: String, spot: String) -> void:
	sim.rigged[spot] = sim.level.find_prank(item, spot)


func run_until(sim: GameSim, done: Callable, limit := 200.0) -> bool:
	for i in roundi(limit / DT):
		if done.call():
			return true
		sim.step(DT, {})
	return false


func test_level_is_consistent() -> void:
	check(LevelData.load_file(LEVEL).validate().is_empty(), str(LevelData.load_file(LEVEL).validate()))


func test_baz_completes_his_routine_forever() -> void:
	var sim := new_sim()
	tuck_away(sim)
	var seen: Array = []
	sim.event.connect(func(kind: String, data: Dictionary) -> void:
		if kind == "use": seen.append(data.task.spot))
	run_for(sim, 200)
	var expected: Array = sim.level.raw.routine.map(func(t: Dictionary) -> String: return t.spot)
	check(seen.slice(0, 6) == expected, "visits every spot in order, got %s" % [seen])
	check(seen.size() > 6, "routine loops")


func test_search_rig_and_payoff() -> void:
	var sim := new_sim()
	sim.baz.place(1, 9.6)
	sim.player.place(0, 4.2)
	sim.step(DT, {"interact": true})
	run_for(sim, 1.0)
	check(sim.pockets == {"hot_sauce": 2, "flour": 2}, "cupboard gives both items")
	sim.player.place(0, 1.9)
	sim.step(DT, {"interact": true})
	run_for(sim, 1.6)
	check(sim.rigged.has("fridge") and sim.pockets.hot_sauce == 1, "fridge rigged, one use spent")
	tuck_away(sim)
	check(run_until(sim, func() -> bool: return sim.score > 0), "prank triggers")
	check(sim.score == 20, "worth its points")


func test_moving_cancels_an_action() -> void:
	var sim := new_sim()
	sim.baz.place(1, 9.6)
	sim.player.place(0, 4.2)
	sim.step(DT, {"interact": true})
	sim.step(DT, {"move": 1.0})
	run_for(sim, 1.0)
	check(sim.pockets.is_empty(), "nothing found")


func test_marbles_throw_him_into_the_basket() -> void:
	var sim := new_sim()
	tuck_away(sim)
	var settled := [true]
	sim.event.connect(func(kind: String, _data: Dictionary) -> void:
		if kind == "prank" and (sim.state == GameSim.Baz.THROWN) != sim.reaction.has("throw_to"):
			settled[0] = false)
	rig(sim, "marbles", "stair_top")
	rig(sim, "flour", "basket")
	check(run_until(sim, func() -> bool: return sim.landed.size() == 2), "both pranks land")
	check(settled[0], "state matches the prank when it is announced")
	check(sim.best_chain == 2, "counted as a chain")
	check(sim.score == 25 + roundi(25 * 1.5), "second is multiplied")
	check(sim.baz.floor_index == 0, "he ends up downstairs")


func test_he_learns_but_anger_blinds_him() -> void:
	var sim := new_sim()
	tuck_away(sim)
	sim.wary["spicy"] = true
	rig(sim, "hot_sauce", "fridge")
	run_until(sim, func() -> bool: return not sim.rigged.has("fridge"))
	check(sim.score == 0, "calm Baz disarms a known trick")
	sim = new_sim()
	tuck_away(sim)
	sim.wary["spicy"] = true
	rig(sim, "glue", "couch")
	rig(sim, "hot_sauce", "fridge")
	run_until(sim, func() -> bool: return sim.landed.size() == 2, 40.0)
	check(sim.landed.size() == 2, "fuming Baz falls for it")


func test_sight_hiding_and_capture() -> void:
	var sim := new_sim()
	sim.baz.place(0, 11.0)
	sim.player.place(0, 9.0)
	sim.step(DT, {})
	check(sim.state == GameSim.Baz.NOTICE, "seen in front of him")
	run_for(sim, 3.5)
	check(sim.lives == 3 and sim.times_caught == 1, "standing still gets you caught")
	sim = new_sim()
	sim.baz.place(0, 11.0)
	sim.player.place(0, 12.2)
	sim.step(DT, {"interact": true})
	run_for(sim, 4.0)
	check(sim.times_spotted == 0 and sim.hidden_in == "curtain", "hidden player is not seen")


func test_noise_matters() -> void:
	for sneak: bool in [true, false]:
		var sim := new_sim()
		sim.state = GameSim.Baz.USE
		sim.use_left = 9.0
		sim.baz.place(0, 10.3)
		sim.baz.facing = -1
		sim.player.place(0, 12.8)
		run_for(sim, 0.3, {"move": -1.0, "sneak": sneak})
		check((sim.state == GameSim.Baz.SUSPICIOUS) != sneak, "sneak=%s" % sneak)


func test_distraction_reorders_his_day() -> void:
	var sim := new_sim()
	sim.player.place(1, 14.9)
	sim.step(DT, {"interact": true})
	run_for(sim, 1.0)
	tuck_away(sim)
	run_for(sim, 8.5)
	var left_task := sim.task
	check(run_until(sim, func() -> bool: return sim.task.spot == "front_door", 12.0), "pizza lures him")
	check(run_until(sim, func() -> bool: return sim.detour.is_empty(), 40.0), "then he goes back")
	check(sim.task == left_task, "to the task he left, got " + sim.task.spot)


func test_cling_film_crafting_and_pockets() -> void:
	var sim := new_sim()
	sim.pockets = {"balloon": 1, "flour": 2}
	sim.step(DT, {"craft": true})
	check(sim.pockets == {"flour": 1, "flour_bomb": 1}, "balloon and flour combine")


func test_chase_can_be_escaped_by_ladder() -> void:
	var sim := new_sim()
	sim.baz.place(0, 5.0)
	sim.player.place(0, 1.5)
	for i in roundi(12.0 / DT):
		var input := {}
		if not sim.player.link.is_empty():
			input = {"climb": 1}
		elif sim.player.floor_index == 0:
			input = {"climb": 1} if sim.player.x < 0.7 else {"move": -1.0}
		sim.step(DT, input)
	check(sim.times_spotted == 1 and sim.times_caught == 0, "spotted but got away")
	check(run_until(sim, func() -> bool: return sim.state in [GameSim.Baz.WALK, GameSim.Baz.USE], 3.0), "he goes back to his day")


func test_pets_and_visitors_set_off_floor_traps() -> void:
	var sim := new_sim()
	tuck_away(sim)
	sim.score = 100
	rig(sim, "soap", "kitchen_mat")
	var cat := sim.bystander("cat")
	cat.actor.place(0, 4.5)
	cat.step = 1
	cat.mood = Bystander.Mood.WALK
	check(run_until(sim, func() -> bool: return sim.lost_points > 0, 5.0), "the cat slips on the soap")
	check(sim.score >= 85 and not sim.rigged.has("kitchen_mat"), "it costs points and the trap")
	sim = new_sim()
	tuck_away(sim)
	sim.score = 10
	rig(sim, "soap", "doormat")
	run_until(sim, func() -> bool: return sim.lost_points > 0, 100.0)
	check(sim.lost_points == 10 and sim.bystander("landlady").mood == Bystander.Mood.HURT, "Mrs. Crumb slips; the score stops at zero")
	check(run_until(sim, func() -> bool: return not sim.bystander("landlady").present(), 30.0), "and storms out")


func test_visitors_witness_pranks() -> void:
	var sim := new_sim()
	tuck_away(sim)
	var crumb := sim.bystander("landlady")
	crumb.come()
	crumb.actor.place(0, 8.9)
	sim._trigger(sim.level.find_prank("glue", "couch"))
	check(sim.score == 25 + 15, "a witness in the room adds points, got %d" % sim.score)
	crumb.actor.place(1, 9.0)
	sim.chain = 0
	sim._trigger(sim.level.find_prank("glue", "couch"))
	check(sim.score == 25 + 15 + 25, "one upstairs does not")


func test_landlady_tours_chats_and_leaves() -> void:
	var sim := new_sim()
	tuck_away(sim)
	var seen: Array = []
	sim.event.connect(func(kind: String, _data: Dictionary) -> void: seen.append(kind))
	check(run_until(sim, func() -> bool: return "visit_over" in seen, 160.0), "she finishes her round")
	check(seen.find("visit_soon") < seen.find("visit") and "visit_soon" in seen, "she is announced first")
	check(seen.count("chat") <= 1, "she corners Baz at most once")
	check(run_until(sim, func() -> bool: return not sim.bystander("landlady").present(), 30.0), "she goes home")


func test_startled_cat_lures_baz() -> void:
	var sim := new_sim()
	sim.baz.place(1, 14.0)
	sim.player.place(0, 8.0)
	check(sim.available_action().get("kind", "") == "startle" or sim.stock.has("shelf"), "the cat can be startled")
	sim.stock.shelf = []
	sim.step(DT, {"interact": true})
	run_for(sim, 0.6)
	check(sim.bystander("cat").mood == Bystander.Mood.FLEE, "it bolts")
	sim.player.place(1, 1.0)
	check(run_until(sim, func() -> bool: return sim.detour.get("spot", "") in ["shelf", "tv"], 5.0), "Baz comes to look")


func test_pizza_is_delivered_or_walks_in() -> void:
	for late: bool in [false, true]:
		var sim := new_sim()
		tuck_away(sim)
		sim._complete_action({"kind": "distract", "spot": "laptop"})
		if late:
			run_for(sim, 8.0)
			sim.reaction = sim.level.find_prank("glue", "couch")
			sim._set_state(GameSim.Baz.REACT, 40.0)
		var pip := sim.bystander("driver")
		run_until(sim, func() -> bool: return pip.served or pip.called_in, 40.0)
		check(pip.called_in == late and pip.served != late, "late=%s" % late)
		check(run_until(sim, func() -> bool: return not pip.present(), 40.0), "then Pip leaves")


func test_floor_traps_can_be_taken_back() -> void:
	var sim := new_sim()
	sim.baz.place(1, 14.0)
	sim.player.place(0, 3.1)
	rig(sim, "soap", "kitchen_mat")
	sim.step(DT, {"interact": true})
	run_for(sim, 1.2)
	check(sim.rigged.is_empty() and sim.pockets == {"soap": 1}, "soap is back in the pocket")


func test_shut_doors_block_sight() -> void:
	for open: bool in [false, true]:
		var sim := new_sim()
		sim.baz.place(0, 12.0)
		sim.baz.facing = 1
		sim._set_state(GameSim.Baz.USE)
		sim.use_left = 9.0
		sim.player.place(0, 14.2)
		sim.door("hall_door").open_left = 1.0 if open else 0.0
		sim.step(DT, {})
		check((sim.state == GameSim.Baz.NOTICE) == open, "open=%s" % open)


func test_doors_creak_unless_you_sneak() -> void:
	for sneak: bool in [true, false]:
		var sim := new_sim()
		sim._set_state(GameSim.Baz.USE)
		sim.use_left = 9.0
		sim.baz.place(0, 10.3)
		sim.baz.facing = -1
		sim.player.place(0, 14.5)
		var heard := [false]
		sim.event.connect(func(kind: String, _d: Dictionary) -> void:
			if kind == "suspicious": heard[0] = true)
		run_for(sim, 0.6, {"move": -1.0, "sneak": sneak})
		check(heard[0] != sneak, "sneak=%s" % sneak)
	var sim := new_sim()
	sim.player.place(0, 14.5)
	sim.baz.place(1, 9.0)
	run_for(sim, 0.6, {"move": -1.0})
	check(not sim.door("hall_door").is_shut() and sim.player.x < 13.0, "it opens as you walk through")
	run_for(sim, 1.6, {"move": -1.0})
	check(sim.door("hall_door").is_shut(), "and shuts behind you")


func test_wedged_door_holds_baz_up() -> void:
	var sim := new_sim()
	sim.baz.place(0, 10.0)
	sim.player.place(0, 13.3)
	sim._set_state(GameSim.Baz.CHASE)
	sim.last_seen = {"floor": 0, "x": 14.5}
	check(sim.available_action().get("kind", "") == "wedge", "offered in a chase")
	sim.step(DT, {"interact": true})
	run_for(sim, 0.6)
	check(sim.door("hall_door").wedged, "wedged")
	run_for(sim, 1.5)
	check(sim.baz.x < 13.0 and sim.baz.held and sim.times_caught == 0, "he is stuck behind it, at %.2f" % sim.baz.x)
	tuck_away(sim)
	check(run_until(sim, func() -> bool: return sim.baz.x > 13.2, 4.0), "but forces it in the end")
	check(sim.door("hall_door").cooldown > 0.0, "no new wedge right away")


func test_wedge_never_traps_anyone_for_good() -> void:
	var sim := new_sim()
	tuck_away(sim)
	var used: Array = []
	var tours := [0]
	sim.event.connect(func(kind: String, data: Dictionary) -> void:
		if kind == "visit_over": tours[0] += 1
		if kind == "use": used.append(data.task.spot))
	for i in roundi(200.0 / DT):
		for one in sim.doors:
			if sim._can_wedge(one):
				sim._complete_action({"kind": "wedge", "spot": one.id})
		sim.step(DT, {})
	check(used.size() >= 6, "his day goes on, got %s" % [used])
	check(tours[0] >= 1, "Mrs. Crumb finishes a round")


func test_door_pranks() -> void:
	for pair: Array in [["glue", "hall_door"], ["flour", "kitchen_door"]]:
		var sim := new_sim()
		tuck_away(sim)
		rig(sim, pair[0], pair[1])
		check(run_until(sim, func() -> bool: return sim.score == 20, 60.0), pair[1])


func test_hideout_is_out_of_reach() -> void:
	var sim := new_sim()
	sim.baz.place(1, 3.0)
	sim.baz.facing = -1
	sim.player.place(1, 0.6)
	run_for(sim, 4.0, {"climb": 1})
	check(sim.player.floor_index == 2, "the ladder leads up there")
	check(sim.times_spotted >= 1 and sim.times_caught == 0, "he saw you go but cannot follow")
	run_for(sim, 10.0, {"move": 1.0})
	check(sim.player.x == 5.6 and sim.player.room_id() == "attic", "it has walls")
	run_for(sim, 5.0)
	check(sim.lives == 4 and sim.state in [GameSim.Baz.WALK, GameSim.Baz.USE], "he gets on with his day")


func test_periscope_pipe_and_trunk() -> void:
	var sim := new_sim()
	sim.player.place(2, 1.95)
	sim.step(DT, {"interact": true})
	run_for(sim, 1.0)
	check(sim.pockets == {"itch": 2}, "itching powder in the trunk")
	sim.player.place(2, 4.0)
	sim.step(DT, {"interact": true})
	check(sim.spying, "watching")
	check(sim.next_labels(2) == ["your leftovers", "calling Mum"], str(sim.next_labels(2)))
	sim.step(DT, {"move": 1.0})
	check(not sim.spying, "walking off stops it")
	sim.player.place(2, 2.98)
	sim.step(DT, {"interact": true})
	check(run_until(sim, func() -> bool: return sim.detour.get("spot", "") == "sink", 12.0), "the moaning lures him")


func test_attic_footsteps_are_heard_below() -> void:
	for sneak: bool in [true, false]:
		var sim := new_sim()
		sim.baz.place(1, 3.5)
		sim._set_state(GameSim.Baz.USE)
		sim.use_left = 9.0
		sim.player.place(2, 3.0)
		run_for(sim, 0.2, {"move": 1.0, "sneak": sneak})
		check((sim.state == GameSim.Baz.SUSPICIOUS) != sneak, "sneak=%s" % sneak)
		check(sim.times_spotted == 0, "but not seen")


func test_itching_powder() -> void:
	for spot: String in ["couch", "bed"]:
		var sim := new_sim()
		tuck_away(sim)
		rig(sim, "itch", spot)
		check(run_until(sim, func() -> bool: return sim.score == 25, 90.0), spot)
	var sim := new_sim()
	sim.pockets = {"glue": 1, "itch": 1}
	check(sim._best_item_for("couch") == "glue", "first item by default")
	sim.wary["sticky"] = true
	check(sim._best_item_for("couch") == "itch", "but not a trick he knows")


## Freezing and thawing a day at any moment must not change what follows.
func test_a_saved_day_carries_on_exactly() -> void:
	var errands := [["desk", "search"], ["cabinet", "search"], ["shower", "rig"], ["trunk", "search"], ["bath_door", "rig"],
		["cupboard", "search"], ["sink", "rig"], ["shelf", "search"], ["couch", "rig"], ["laptop", "distract"]]
	var sim := new_sim()
	var bot := Bot.new(sim, errands.duplicate())
	var inputs := []
	var saves := {}
	for i in 60 * 170:
		if i % 611 == 0:
			saves[i] = Snapshot.pack(Snapshot.take(sim))
		inputs.append(bot.input())
		sim.step(DT, inputs[-1])
	check(sim.landed.size() >= 3, "a busy day: %s" % str(sim.landed))
	var final := Snapshot.take(sim)
	for start: int in saves:
		var again := Snapshot.restore(sim.level, Snapshot.unpack(saves[start]))
		check(again != null, "restored at %d" % start)
		if again == null:
			continue
		for i in range(start, inputs.size()):
			again.step(DT, inputs[i])
		check(Snapshot.take(again) == final, "same ending from tick %d" % start)


func test_damaged_or_outdated_days_are_refused() -> void:
	var sim := new_sim()
	var saved := Snapshot.take(sim)
	check(Snapshot.restore(sim.level, saved) != null, "a good one opens")
	for text: String in ["", "nonsense", "H4sIAAAAAAAAA2NgYGBgAAAAAP//", Marshalls.raw_to_base64("x".repeat(40).to_utf8_buffer())]:
		check(Snapshot.restore(sim.level, Snapshot.unpack(text)) == null, "refuses '%s'" % text)
	var broken := saved.duplicate(true)
	broken.sim.score = "lots"
	check(Snapshot.restore(sim.level, broken) == null, "wrong type")
	broken = saved.duplicate(true)
	broken.doors.pop_back()
	check(Snapshot.restore(sim.level, broken) == null, "missing door")
	var changed := LevelData.load_file(LEVEL)
	changed.raw.time_limit = 100
	check(Snapshot.restore(changed, saved) == null, "another version of the level")


func test_progress_keeps_the_best_and_merges() -> void:
	var sim := new_sim()
	var a := Progress.new()
	check(a.add_result("x", {"won": true, "medal": "silver", "score": 200, "best_chain": 3}), "a first best")
	check(not a.add_result("x", {"won": false, "medal": "", "score": 390, "best_chain": 9}), "lost days set no record")
	check(a.best("x") == {"score": 200, "medal": "silver", "chain": 3, "days": 2}, str(a.best("x")))
	check(a.add_prank(sim.level.raw.pranks[0]), "new prank")
	check(not a.add_prank(sim.level.raw.pranks[0]), "known prank")
	var b := Progress.new()
	b.add_result("x", {"won": true, "medal": "gold", "score": 380, "best_chain": 2})
	b.add_prank(sim.level.raw.pranks[1])
	run_for(sim, 5.0)
	b.keep_day(sim)
	b.days[sim.level.raw.id].at = a.days.x.at + 5.0
	a.merge_text(b.to_text())
	check(a.best("x") == {"score": 380, "medal": "gold", "chain": 3, "days": 2}, str(a.best("x")))
	check(a.found(sim.level) == 2, "pranks from both")
	var day := a.open_day(sim.level)
	check(day != null and day.time_left == sim.time_left, "the newer day comes along")
	# Finishing that day later must not be undone by an old copy.
	check(a.last_level() == sim.level.raw.id, "and is the one to go back to")
	a.clear_day(sim.level.raw.id)
	a.days[sim.level.raw.id].at += 10.0
	a.merge_text(b.to_text())
	check(a.open_day(sim.level) == null, "a finished day stays finished")
	# A save from before there were two levels
	var old := Progress.new()
	old.merge_text(JSON.stringify({"version": 1, "levels": {"couch_dweller": {"score": 9, "medal": "", "chain": 1, "days": 1}}, "pranks": {}, "day": b.days[sim.level.raw.id].day, "day_level": "couch_dweller", "day_left": 325.0, "day_score": 0, "day_at": 5.0}))
	check(old.best("couch_dweller").score == 9 and old.open_day(sim.level) != null and old.day_left("couch_dweller") == 325, "an old save still opens")
	var before := a.to_text()
	for text: String in ["", "[]", "{", '{"levels":{"x":4},"pranks":[1],"days":{"x":{"day":4,"at":"now"},"y":7}}', '{"levels":{"x":{"score":"9","medal":"platinum"}}}']:
		a.merge_text(text)
	check(a.to_text() == before, "junk changes nothing")
	# The sound stays off on this device, whatever another one says.
	var usual := Progress.file_path
	Progress.file_path = "user://test_quiet.json"
	a.quiet = true
	a.save()
	var again := Progress.new()
	again.load_saved()
	check(again.quiet, "the sound stays off")
	again.quiet = false
	again.merge_text(a.to_text())
	check(not again.quiet, "another device does not switch it")
	DirAccess.remove_absolute(Progress.file_path)
	Progress.file_path = usual


func test_time_runs_out() -> void:
	var sim := new_sim()
	tuck_away(sim)
	run_for(sim, 331)
	check(sim.finished and not sim.result.won, "no pranks means no medal")


func test_level_can_be_won_with_gold() -> void:
	var sim := new_sim()
	sim.event.connect(func(kind: String, data: Dictionary) -> void:
		if kind in ["prank", "disarmed", "spotted", "caught", "rigged"]:
			print("    %5.1f %s %s" % [330.0 - sim.time_left, kind, data.get("prank", {}).get("name", "")]))
	var bot := Bot.new(sim, [
		["desk", "search"], ["cabinet", "search"], ["shower", "rig"], ["bath_door", "rig"],
		["cupboard", "search"], ["sink", "rig"], ["fridge", "rig"], ["kitchen_mat", "rig"],
		["shelf", "search"], ["couch", "rig"], ["phone", "rig"], ["basket", "rig"],
		["stair_top", "rig"], ["toybox", "search"], ["craft"], ["bed", "rig"],
	])
	for i in roundi(331.0 / DT):
		sim.step(DT, bot.input())
	print("    ", sim.result, " errands done: ", bot.index)
	check(sim.result.get("medal", "") == "gold", "bot earns gold")


# --- The second level ------------------------------------------------------

func test_seaside_is_consistent() -> void:
	var level := LevelData.load_file(SEASIDE)
	check(level.validate().is_empty(), str(level.validate()))
	check(level.entrance == "boardwalk", "the boardwalk is the way out")
	var keys := {}
	for path: String in [LEVEL, SEASIDE, CAMP]:
		for prank: Dictionary in LevelData.load_file(path).raw.pranks:
			check(not keys.has(Progress.key(prank)), "the prank book tells %s apart" % prank.name)
			keys[Progress.key(prank)] = true


func test_seaside_routine_repeats() -> void:
	var sim := seaside()
	sim.player.place(1, 17.95)
	sim.hidden_in = "screen"
	var visits := {}
	sim.event.connect(func(kind: String, data: Dictionary) -> void:
		if kind == "use":
			visits[data.task.spot] = visits.get(data.task.spot, 0) + 1)
	run_for(sim, 320)
	print("    ", visits)
	check(visits.size() == 6 and visits.values().min() >= 2, "every stop, more than once")


func test_chute_only_goes_down() -> void:
	var sim := seaside()
	sim.safe_time = 100.0
	sim.player.place(0, 0.8)
	check(sim.link_here(1).is_empty(), "no climbing up it")
	check(sim.level.best_link(0, 0.8, 1, 0.8, true).link.id != "chute", "no route up it either")
	check(sim.level.best_link(1, 1.0, 0, 1.0, true).link.id == "chute", "but the quick way down")
	sim.player.place(1, 0.8)
	var heard := []
	sim.event.connect(func(kind: String, _data: Dictionary) -> void: heard.append(kind))
	sim.step(DT, {"climb": -1})
	run_for(sim, 0.7)
	check(sim.player.floor_index == 0 and sim.player.link.is_empty(), "slides all the way without help")
	check("slide" in heard and "slid" in heard, "and says so")


func test_soap_sends_him_down_the_chute() -> void:
	var sim := seaside()
	sim.player.place(1, 17.95)
	sim.hidden_in = "screen"
	rig(sim, "soap", "wash_floor")
	rig(sim, "kelp", "bin")
	sim.baz.place(1, 4.5)
	sim.task = sim.level.raw.routine[2]
	check(run_until(sim, func() -> bool: return sim.state == GameSim.Baz.THROWN, 5.0), "he slips")
	run_for(sim, GameSim.THROW_TIME * 0.4)
	check(absf(sim.baz_pos().y - LevelData.FLOOR_HEIGHT) < 0.01 and not sim.baz_in_chute(), "first across the floor")
	run_for(sim, GameSim.THROW_TIME * 0.3)
	check(absf(sim.baz_pos().x - 0.8) < 0.01 and sim.baz_in_chute(), "then down the chute")
	run_for(sim, 0.6)
	check(sim.baz.floor_index == 0 and sim.landed == ["Laundry day", "Dirty laundry"], str(sim.landed))


func test_hammock_launches_him_into_the_pool() -> void:
	var sim := seaside()
	sim.player.place(1, 17.95)
	sim.hidden_in = "screen"
	rig(sim, "bungee", "hammock")
	rig(sim, "ice", "pool")
	sim.baz.place(0, 15.0)
	sim.task = sim.level.raw.routine[5]
	sim.routine_index = 5
	check(run_until(sim, func() -> bool: return sim.landed.size() == 2, 8.0), str(sim.landed))
	check(run_until(sim, func() -> bool: return sim.state == GameSim.Baz.WALK, 8.0), "and he gets over it")


func test_ice_cream_bell_and_lifeguard() -> void:
	var sim := seaside()
	sim.player.place(1, 18.72)
	sim.safe_time = 400.0
	sim._complete_action({"kind": "distract", "spot": "icebell"})
	check(run_until(sim, func() -> bool: return sim.state == GameSim.Baz.USE and sim.task.spot == "boardwalk", 40.0), "he runs for ice cream")
	check(sim.baz.facing == 1, "looking down the beach")
	var seen := {}
	sim.event.connect(func(kind: String, data: Dictionary) -> void:
		if data.has("who") and data.who.data.id == "lifeguard":
			seen[kind] = true)
	run_for(sim, 130)
	check(seen.has("visit") and seen.has("visit_over") and seen.has("stop"), "Kai does the rounds: %s" % str(seen.keys()))


func test_seaside_can_be_won_with_gold() -> void:
	var sim := seaside()
	sim.event.connect(func(kind: String, data: Dictionary) -> void:
		if kind in ["prank", "disarmed", "spotted", "caught", "rigged", "bystander_hit", "witness", "finished"]:
			print("    %5.1f %s %s %d" % [330.0 - sim.time_left, kind, data.get("prank", {}).get("name", ""), sim.score]))
	var bot := Bot.new(sim, SEASIDE_PLAN.duplicate())
	for i in roundi(331.0 / DT):
		sim.step(DT, bot.input())
	print("    ", sim.result, " errands done: ", bot.index)
	check(sim.result.get("medal", "") == "gold", "bot earns gold")


# --- The third level -------------------------------------------------------

func camp() -> GameSim:
	return GameSim.new(LevelData.load_file(CAMP))


func test_camp_is_consistent() -> void:
	var level := LevelData.load_file(CAMP)
	check(level.validate().is_empty(), str(level.validate()))
	check(level.entrance == "trail", "the trail is the way out")


func test_camp_routine_repeats() -> void:
	var sim := camp()
	sim.player.place(1, 3.85)
	sim.hidden_in = "bags"
	var visits := {}
	sim.event.connect(func(kind: String, data: Dictionary) -> void:
		if kind == "use":
			visits[data.task.spot] = visits.get(data.task.spot, 0) + 1)
	run_for(sim, 320)
	print("    ", visits)
	check(visits.size() == 6 and visits.values().min() >= 2, "every stop, more than once")


func test_dark_hides_you_until_the_lantern_is_back() -> void:
	var sim := camp()
	sim.player.place(1, 9.4)
	sim.baz.place(1, 13.5)
	sim.baz.facing = -1
	check(sim.can_see_player(), "seen in the light")
	check(sim.available_action().kind == "snuff", "the lantern can be blown out")
	sim._complete_action({"kind": "snuff", "spot": "decklamp"})
	check(sim.is_dark("canopy") and not sim.is_dark("lookout"), "only this room goes dark")
	check(not sim.can_see_player(), "and he cannot see you")
	check(sim.available_action().kind == "hint", "not twice")
	sim.baz.place(1, 10.3)
	check(sim.can_see_player(), "unless he is right next to you")
	sim.player.place(0, 15.0)
	sim.hidden_in = "canoe"
	var heard := []
	sim.event.connect(func(kind: String, _data: Dictionary) -> void: heard.append(kind))
	run_for(sim, GameSim.LANTERN_OUT + 0.1)
	check(not sim.is_dark("canopy") and heard.count("relit") == 1, "it flickers back on")
	run_for(sim, GameSim.LANTERN_REST)
	check(sim.cooldowns.decklamp == 0.0, "and is ready again")


func test_dark_hides_traps_he_knows() -> void:
	var sim := camp()
	var prank := sim.level.find_prank("pinecones", "canopy_floor")
	sim.wary["slip"] = true
	sim.baz.place(1, 9.0)
	check(sim.would_notice(prank), "spots it in the light")
	sim._complete_action({"kind": "snuff", "spot": "decklamp"})
	check(not sim.would_notice(prank), "but not in the dark")
	var again := Snapshot.restore(sim.level, Snapshot.unpack(Snapshot.pack(Snapshot.take(sim))))
	check(again != null and again.is_dark("canopy"), "a saved day remembers the dark")


func test_soap_sends_him_into_the_lake() -> void:
	var sim := camp()
	sim.player.place(1, 3.85)
	sim.hidden_in = "bags"
	rig(sim, "soap", "lookout_floor")
	rig(sim, "ice", "lake")
	sim.baz.place(1, 15.0)
	sim.task = sim.level.raw.routine[4]
	check(run_until(sim, func() -> bool: return sim.landed.size() == 2, 5.0), str(sim.landed))
	check(sim.baz.floor_index == 0 and absf(sim.baz.x - 18.6) < 0.01, "he ends up in the water")
	check(run_until(sim, func() -> bool: return sim.state == GameSim.Baz.WALK, 8.0), "and climbs out")


func test_camp_can_be_won_with_gold() -> void:
	var sim := camp()
	sim.event.connect(func(kind: String, data: Dictionary) -> void:
		if kind in ["prank", "disarmed", "spotted", "caught", "rigged", "bystander_hit", "witness", "finished"]:
			print("    %5.1f %s %s %d" % [330.0 - sim.time_left, kind, data.get("prank", {}).get("name", ""), sim.score]))
	var bot := Bot.new(sim, Bot.CAMP_PLAN.duplicate())
	for i in roundi(331.0 / DT):
		sim.step(DT, bot.input())
	print("    ", sim.result, " errands done: ", bot.index)
	check(sim.result.get("medal", "") == "gold", "bot earns gold")


# --- The gym ---------------------------------------------------------------

func gym() -> GameSim:
	var sim := GameSim.new(LevelData.load_file(GYM))
	sim.player.place(0, 18.85)
	sim.hidden_in = "palm"
	return sim


func test_gym_is_consistent() -> void:
	var level := LevelData.load_file(GYM)
	check(level.validate().is_empty(), str(level.validate()))
	check(level.route_cost(0, 18.0, 1, 3.0, false) < INF, "Baz can reach the spa")


func test_gym_routine_repeats() -> void:
	var sim := gym()
	var seen: Array = []
	sim.event.connect(func(kind: String, data: Dictionary) -> void:
		if kind == "use": seen.append(data.task.spot))
	run_for(sim, 200)
	var expected: Array = sim.level.raw.routine.map(func(t: Dictionary) -> String: return t.spot)
	check(seen.slice(0, 7) == expected and seen.size() > 9, "round and round: %s" % [seen])


func test_full_power_is_a_prank_for_twenty_seconds() -> void:
	var sim := gym()
	sim.baz.place(1, 3.0)
	sim.task = sim.level.raw.routine[3]
	var heard := []
	sim.event.connect(func(kind: String, _data: Dictionary) -> void: heard.append(kind))
	sim._complete_action({"kind": "crank", "spot": "beltdial"})
	check(sim.is_running("belt") and sim.rigged.belt.name == "Shake it off", "the belt is a trap now")
	check(sim.is_loud("studio") and not sim.is_loud("spa"), "and drowns out the studio only")
	var again := Snapshot.restore(sim.level, Snapshot.unpack(Snapshot.pack(Snapshot.take(sim))))
	check(again != null and again.is_running("belt"), "a saved day remembers it")
	sim.baz.place(0, 3.0)
	run_for(sim, GameSim.POWER_TIME + 0.1)
	check(not sim.is_running("belt") and not sim.rigged.has("belt") and "unpowered" in heard, "then it calms down")
	run_for(sim, GameSim.POWER_REST)
	check(sim.cooldowns.beltdial == 0.0, "and can be turned up again")


func test_full_power_flings_him_into_the_bin() -> void:
	var sim := gym()
	rig(sim, "itching", "ballbin")
	sim.baz.place(0, 8.9)
	sim.task = sim.level.raw.routine[0]
	run_for(sim, 0.5)
	check(sim.state == GameSim.Baz.USE, "strolling along")
	sim._complete_action({"kind": "crank", "spot": "treaddial"})
	check(sim.state == GameSim.Baz.THROWN, "at once, since he is on it")
	run_for(sim, 1.5)
	check(sim.landed == ["Top gear", "Ball-ergic"] and absf(sim.baz.x - 6.45) < 0.01, str(sim.landed))


func test_full_power_makes_other_pranks_worse() -> void:
	var sim := gym()
	rig(sim, "chilli", "blender")
	sim.task = sim.level.raw.routine[6]
	sim.baz.place(0, 16.5)
	for who in sim.bystanders:
		who.actor.place(1, 7.0)
	sim._complete_action({"kind": "crank", "spot": "blenddial"})
	check(sim.rigged.blender.name == "Extra kick", "keeps what is in there")
	run_for(sim, 1.0)
	check(sim.score == roundi(25 * GameSim.POWER_BONUS), "worth half as much again: %d" % sim.score)
	run_for(sim, GameSim.POWER_TIME)
	check(not sim.is_running("blender"), "still calms down")


func test_roaring_machines_cover_footsteps() -> void:
	for roaring: bool in [false, true]:
		var sim := gym()
		sim.hidden_in = ""
		sim.task = sim.level.raw.routine[1]
		sim.baz.place(0, 11.1)
		sim.baz.facing = 1
		sim.player.place(0, 9.6)
		if roaring:
			sim._complete_action({"kind": "crank", "spot": "treaddial"})
		sim.state = GameSim.Baz.USE
		sim.use_left = 9.0
		run_for(sim, 0.3, {"move": -1.0})
		check((sim.state == GameSim.Baz.SUSPICIOUS) != roaring, "roaring %s: state %d" % [roaring, sim.state])


func test_a_crowd_makes_it_better() -> void:
	var sim := gym()
	sim.baz.place(0, 10.0)
	sim._trigger(sim.level.find_prank("resin", "dumbbells"))
	check(sim.score == 35 and sim.witnesses == 1, "Tiny saw it: %d" % sim.score)
	rig(sim, "oil", "studio_floor")
	var pearl := sim.bystander("pearl")
	pearl.actor.place(1, 9.0)
	pearl.step = 1
	pearl.mood = Bystander.Mood.WALK
	run_for(sim, 1.0)
	check(pearl.mood == Bystander.Mood.HURT and sim.score == 10, "but tripping Pearl costs dearly")
	run_for(sim, 4.0)
	check(pearl.present(), "she is back on her feet")


func test_gym_can_be_won_with_gold() -> void:
	var sim := GameSim.new(LevelData.load_file(GYM))
	sim.event.connect(func(kind: String, data: Dictionary) -> void:
		if kind in ["prank", "disarmed", "spotted", "caught", "rigged", "powered", "bystander_hit", "witness", "finished"]:
			print("    %5.1f %s %s %d" % [330.0 - sim.time_left, kind, data.get("prank", {}).get("name", data.get("machine", "")), sim.score]))
	var bot := Bot.new(sim, Bot.GYM_PLAN.duplicate())
	for i in roundi(331.0 / DT):
		sim.step(DT, bot.input())
	print("    ", sim.result, " errands done: ", bot.index)
	check(sim.result.get("medal", "") == "gold", "bot earns gold")


# --- The train -------------------------------------------------------------

func train() -> GameSim:
	var sim := GameSim.new(LevelData.load_file(TRAIN))
	sim.player.place(0, 15.6)
	sim.hidden_in = "mailbags"
	return sim


## Has him busy with one of his errands.
func at_task(sim: GameSim, spot: String) -> void:
	sim.routine_index = sim.level.raw.routine.find_custom(func(t: Dictionary) -> bool: return t.spot == spot)
	sim.task = sim.level.raw.routine[sim.routine_index]
	sim.detour = {}
	sim.baz.place(int(sim.level.spots[spot].floor), sim.task.get("x", sim.level.spots[spot].x))
	run_for(sim, 0.3)
	check(sim.state == GameSim.Baz.USE, "busy with %s" % spot)


func at_time(sim: GameSim, seconds: float) -> void:
	sim.time_left = sim.level.raw.time_limit - seconds


func test_train_is_consistent() -> void:
	var level := LevelData.load_file(TRAIN)
	check(level.validate().is_empty(), str(level.validate()))
	check(level.route_cost(0, 9.0, 1, 3.75, false) < INF, "Baz can reach the bunks")
	check(level.route_cost(1, 1.0, 2, 9.2, false) == INF and level.route_cost(1, 1.0, 2, 9.2, true) < INF, "but not the roof, as you can")
	for spot: Dictionary in level.raw.spots:
		if spot.get("brake", false):
			check(level.room_at(int(spot.floor), spot.x) != {}, "cord in a room")


func test_train_routine_repeats() -> void:
	var sim := train()
	var seen: Array = []
	sim.event.connect(func(kind: String, data: Dictionary) -> void:
		if kind == "use": seen.append(data.task.spot))
	run_for(sim, 200)
	var expected: Array = sim.level.raw.routine.map(func(t: Dictionary) -> String: return t.spot)
	check(seen.slice(0, 7) == expected and seen.size() > 9, "round and round: %s" % [seen])


func test_braking_spoils_what_he_is_doing() -> void:
	var sim := train()
	at_task(sim, "supper")
	sim._complete_action({"kind": "pull", "spot": "cord_van"})
	check(sim.landed == ["Soup of the lap"] and sim.state == GameSim.Baz.REACT, str(sim.landed))
	check(sim.option_at("cord_wash").kind == "hint" and sim.cooldowns.cord_diner > 40.0, "one brake, whichever cord it was")
	var again := Snapshot.restore(sim.level, Snapshot.unpack(Snapshot.pack(Snapshot.take(sim))))
	check(again != null and again.cooldowns.cord_diner > 40.0, "a saved day remembers it")
	run_for(sim, GameSim.BRAKE_REST + 0.1)
	sim.hidden_in = ""
	check(sim.option_at("cord_van").get("kind", "") == "pull", "and it can be pulled again")


func test_the_trolley_runs_into_the_cake() -> void:
	var sim := train()
	rig(sim, "sugar", "wedcake")
	at_task(sim, "trolley")
	sim._complete_action({"kind": "pull", "spot": "cord_van"})
	check(sim.state == GameSim.Baz.THROWN, "off he rolls")
	run_for(sim, 1.5)
	check(sim.landed == ["Runaway pudding", "The icing on the Baz"] and absf(sim.baz.x - 6.95) < 0.01, str(sim.landed))


func test_braking_slides_him_on_to_the_nearest_trap() -> void:
	var sim := train()
	rig(sim, "butter", "diner_aisle")
	sim.state = GameSim.Baz.WALK
	sim.baz.place(0, 12.5)
	sim._complete_action({"kind": "pull", "spot": "cord_van"})
	check(sim.state == GameSim.Baz.THROWN, "he cannot stop")
	run_for(sim, 1.3)
	check(sim.landed == ["All change, please", "Butter feet"], str(sim.landed))
	# Only towards the engine, only so far, and not through a shut door
	for case: Array in [[0, 8.0], [0, 13.8], [1, 10.0]]:
		var other := train()
		rig(other, "butter", "diner_aisle")
		other.state = GameSim.Baz.WALK
		other.baz.place(case[0], case[1])
		other._complete_action({"kind": "pull", "spot": "cord_van"})
		check(other.state == GameSim.Baz.REACT and other.rigged.has("diner_aisle"), "from %s he only stumbles" % [case])


func test_braking_topples_whoever_is_walking() -> void:
	var sim := train()
	sim.score = 100
	at_task(sim, "berth")
	var chef := sim.bystander("chef")
	check(sim.option_at("cord_van").text == "Pull the emergency cord", "all are safe: " + sim.option_at("cord_van").text)
	chef.mood = Bystander.Mood.WALK
	check("Chef Babette will fall" in sim.option_at("cord_van").text, "a word of warning")
	sim._complete_action({"kind": "pull", "spot": "cord_van"})
	check(chef.mood == Bystander.Mood.HURT and sim.bystander("duchess").mood != Bystander.Mood.HURT, "only who was on their feet")
	check(sim.score == 100 - 30 + 30, "and it costs you: %d" % sim.score)
	run_for(sim, 4.0)
	check(chef.mood != Bystander.Mood.HURT, "up again")


func test_tunnels_are_dark_and_loud() -> void:
	var sim := train()
	var heard := []
	sim.event.connect(func(kind: String, _data: Dictionary) -> void: heard.append(kind))
	at_time(sim, 41.0)
	run_for(sim, 6.5)
	check("tunnel_soon" in heard and not sim.in_tunnel() and sim.next_tunnel() < 1.0, "the engine whistles first")
	run_for(sim, 1.0)
	check(heard.count("tunnel") == 1 and sim.is_dark("lounge") and sim.is_loud("galley"), "then the whole train is dark")
	run_for(sim, GameSim.TUNNEL)
	check(heard.count("daylight") == 1 and not sim.is_dark("lounge"), "until the other side")
	for dark: bool in [false, true]:
		var other := train()
		other.hidden_in = ""
		at_time(other, 50.0 if dark else 80.0)
		other.state = GameSim.Baz.WALK
		other.baz.place(0, 12.0)
		other.baz.facing = -1
		other.player.place(0, 7.5)
		check(other.can_see_player() != dark, "he sees you across the room, dark %s" % dark)
		rig(other, "butter", "diner_aisle")
		other.wary["slip"] = true
		check(other.would_notice(other.rigged.diner_aisle) != dark, "and a trap he knows")


func test_lie_flat_on_the_roof_in_a_tunnel() -> void:
	var sim := train()
	sim.hidden_in = ""
	sim.player.place(2, 8.0)
	at_time(sim, 47.5)
	run_for(sim, 0.4, {"move": 1.0})
	var before := sim.player.x
	check(before > 8.5, "off along the roof")
	run_for(sim, 5.0, {"move": 1.0})
	var flat := sim.player.x
	check(flat - before < 0.5, "then flat on his face")
	run_for(sim, 9.0, {"move": 1.0})
	check(sim.player.x > flat + 2.0, "and up again")


func test_the_dumbwaiter_hides_whoever_is_in_it() -> void:
	var sim := train()
	sim.hidden_in = ""
	sim.state = GameSim.Baz.WALK
	sim.baz.place(0, 2.0)
	sim.baz.facing = -1
	sim.player.place(0, 0.6)
	check(sim.can_see_player(), "standing in front of it")
	sim.player.enter_link(sim.level.raw.links[1], true)
	check(not sim.can_see_player(), "but not inside")


func test_train_can_be_won_with_gold() -> void:
	var sim := GameSim.new(LevelData.load_file(TRAIN))
	sim.event.connect(func(kind: String, data: Dictionary) -> void:
		if kind in ["prank", "disarmed", "spotted", "caught", "rigged", "braked", "tunnel", "bystander_hit", "witness", "finished"]:
			print("    %5.1f %s %s %d" % [330.0 - sim.time_left, kind, data.get("prank", {}).get("name", data.get("spot", "")), sim.score]))
	var bot := Bot.new(sim, Bot.TRAIN_PLAN.duplicate())
	for i in roundi(331.0 / DT):
		sim.step(DT, bot.input())
	print("    ", sim.result, " errands done: ", bot.index)
	check(sim.result.get("medal", "") == "gold", "bot earns gold")


# --- The lodge --------------------------------------------------------------

func safari() -> GameSim:
	var sim := GameSim.new(LevelData.load_file(SAFARI))
	sim.hidden_in = "canvasrail"
	return sim


func test_safari_is_consistent() -> void:
	var level := LevelData.load_file(SAFARI)
	check(level.validate().is_empty(), str(level.validate()))
	check(level.route_cost(0, 9.0, 1, 3.3, false) < INF, "Baz can reach your bed")
	check(level.route_cost(1, 1.0, 2, 5.0, false) == INF and level.route_cost(1, 1.0, 2, 5.0, true) < INF, "but not the lookout, as you can")
	for spot: Dictionary in level.raw.spots:
		if spot.has("trunk"):
			check(level.raw.pranks.filter(func(p: Dictionary) -> bool: return p.spot == spot.id).size() >= 3, "something to put in %s" % spot.id)


func test_safari_routine_repeats() -> void:
	var sim := safari()
	var seen: Array = []
	sim.event.connect(func(kind: String, data: Dictionary) -> void:
		if kind == "use": seen.append(data.task.spot))
	run_for(sim, 200)
	var expected: Array = sim.level.raw.routine.map(func(t: Dictionary) -> String: return t.spot)
	check(seen.slice(0, 7) == expected and seen.size() > 9, "round and round: %s" % [seen])


func test_the_elephant_keeps_to_herself() -> void:
	var sim := safari()
	var mabel := sim.elephant()
	var far := [INF, -INF]
	for i in 100:
		run_for(sim, 1.0)
		far = [minf(far[0], mabel.actor.x), maxf(far[1], mabel.actor.x)]
		if sim.trunk_at() != "":
			check(false, "nobody called her")
	check(far[0] < -2.0 and far[1] > 21.0, "she walks past behind the whole lodge: %s" % [far])
	check(sim.landed.is_empty() and sim.score == 0, "and does nobody any harm")


func test_calling_the_elephant() -> void:
	var sim := safari()
	check(sim.option_at("bucket_veranda").kind == "call", str(sim.option_at("bucket_veranda")))
	sim._complete_action({"kind": "call", "spot": "bucket_veranda"})
	check(sim.option_at("bucket_hatch").kind == "hint", "she cannot be everywhere")
	run_for(sim, 4.0)
	check(sim.trunk_at() == "bucket_veranda", "there she is")
	at_bucket(sim, "buffet")
	check(sim.landed == ["Trunk call"] and sim.state == GameSim.Baz.REACT and sim.trunk_at() == "", str(sim.landed))
	var again := Snapshot.restore(sim.level, Snapshot.unpack(Snapshot.pack(Snapshot.take(sim))))
	check(again != null and again.cooldowns.bucket_bath > 20.0, "a saved day remembers it")
	run_for(sim, 3.7)
	check(sim.task.spot == "tripod", "he has had enough of that buffet: " + sim.task.spot)
	run_for(sim, GameSim.CALL_REST)
	sim.hidden_in = ""
	check(sim.option_at("bucket_bath").kind == "call", "and she comes again")


func test_what_is_in_the_bucket_counts() -> void:
	var sim := safari()
	rig(sim, "mud", "bucket_veranda")
	check(sim.option_at("bucket_veranda").text == "Call Mabel (Mud pack)", str(sim.option_at("bucket_veranda")))
	sim._complete_action({"kind": "call", "spot": "bucket_veranda"})
	run_for(sim, 4.0)
	at_bucket(sim, "buffet")
	check(sim.landed == ["Mud pack"] and sim.rigged.is_empty(), str(sim.landed))


func test_mabel_carries_him_to_the_pond() -> void:
	var sim := safari()
	rig(sim, "peanut", "bucket_bath")
	rig(sim, "turtle", "lilypond")
	sim._complete_action({"kind": "call", "spot": "bucket_bath"})
	run_for(sim, 4.0)
	at_bucket(sim, "coppertub")
	check(sim.state == GameSim.Baz.THROWN or sim.baz.floor_index == 0, "up he goes")
	run_for(sim, 1.5)
	check(sim.landed == ["Excess baggage", "Snap happy"] and sim.baz.floor_index == 0 and absf(sim.baz.x - 12.95) < 0.01, str(sim.landed))


func test_out_of_the_jeep_into_the_hay() -> void:
	var sim := safari()
	rig(sim, "ants", "haybale")
	rig(sim, "spring", "jeep")
	sim.routine_index = 1
	sim.task = sim.level.raw.routine[1]
	sim.baz.place(0, 3.6)
	run_for(sim, 2.0)
	check(sim.landed == ["Ejector seat", "Ants in his pants"], str(sim.landed))


func test_a_wise_baz_sees_the_trunk_coming() -> void:
	var sim := safari()
	sim.wary["soaked"] = true
	sim._complete_action({"kind": "call", "spot": "bucket_veranda"})
	run_for(sim, 4.0)
	at_bucket(sim, "buffet")
	check(sim.state == GameSim.Baz.CHECK and sim.landed.is_empty(), "he steps aside")
	run_for(sim, 2.0)
	check(sim.landed.is_empty() and sim.trunk_at() == "", "and she is off")


func at_bucket(sim: GameSim, spot: String) -> void:
	sim.routine_index = sim.level.raw.routine.find_custom(func(t: Dictionary) -> bool: return t.spot == spot)
	sim.task = sim.level.raw.routine[sim.routine_index]
	sim.baz.place(int(sim.level.spots[spot].floor), sim.task.get("x", sim.level.spots[spot].x))
	run_for(sim, 0.3)


func test_she_soaks_whoever_comes_first() -> void:
	var sim := safari()
	sim.score = 100
	var manager := sim.bystander("manager")
	manager.actor.place(0, 14.8)
	manager.mood = Bystander.Mood.STAY
	manager.left = 20.0
	check("Mind Mr. Marula" in sim.option_at("bucket_veranda").text, "a word of warning: " + sim.option_at("bucket_veranda").text)
	sim._complete_action({"kind": "call", "spot": "bucket_veranda"})
	run_for(sim, 4.0)
	check(manager.mood == Bystander.Mood.HURT and sim.score == 65, "wrong man, %d" % sim.score)
	sim.hidden_in = ""
	var other := safari()
	other.hidden_in = ""
	other.baz.place(1, 3.0)
	other.state = GameSim.Baz.USE
	other.use_left = 60.0
	other.player.place(0, 14.95)
	other._complete_action({"kind": "call", "spot": "bucket_veranda"})
	run_for(other, 8.0)
	check(other.trunk_at() == "bucket_veranda" and other.score == 0, "but never you")


## Days begun before the levels were balanced: only numbers changed since, so
## people can finish them.
func test_older_days_go_on() -> void:
	var days: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://tests/old_days.json"))
	check(days.size() == 6, "one for every level")
	for id: String in days:
		var level := LevelData.load_file("res://data/levels/%s.json" % id)
		var sim := Snapshot.restore(level, Snapshot.unpack(days[id].day))
		check(sim != null and sim.score == int(days[id].score), "%s opens" % id)
		if sim == null:
			continue
		check(sim.lives <= int(level.raw.lives) and (id != "seaside" or sim.lives == 4), "%s has its hearts" % id)
		sim.player.place(0, sim.level.raw.player_start[1])
		run_for(sim, 20.0)
		check(sim.time_left < 212.0 and Snapshot.restore(level, Snapshot.take(sim)) != null, "%s goes on" % id)
		for rules: int in level.raw.was: # every version since counts, not just the first
			var day := Snapshot.take(sim)
			day.rules = rules
			check(Snapshot.restore(level, day) != null, "%s from %d" % [id, rules])
	var other := LevelData.load_file(LEVEL)
	check(Snapshot.restore(other, Snapshot.unpack(days.camp.day)) == null, "but not in another house")


## See tools/balance.gd for how hard the levels really are. On the
## safari Baz gives people a little more time than on the train, but not as much
## as in the gym: with the same nerves he caught nearly everyone he saw.
func test_every_level_asks_more_than_the_last() -> void:
	var before: Dictionary = {}
	var gym_nerves: Dictionary = {}
	for path: String in [LEVEL, SEASIDE, CAMP, GYM, TRAIN, SAFARI]:
		var sim := GameSim.new(LevelData.load_file(path))
		var now := {"lives": -sim.lives, "bronze": sim.level.raw.medals.bronze}
		for what: String in GameSim.NERVES:
			now[what] = sim.nerve(what) * (-1.0 if what in ["notice", "fume"] else 1.0)
		for what: String in before:
			var least: Dictionary = gym_nerves if path == SAFARI and what in ["chase", "notice"] else before
			check(now[what] >= least[what], "%s: %s" % [path.get_file(), what])
		if path == GYM:
			gym_nerves = now
		before = now


func test_safari_can_be_won_with_gold() -> void:
	var sim := GameSim.new(LevelData.load_file(SAFARI))
	sim.event.connect(func(kind: String, data: Dictionary) -> void:
		if kind in ["prank", "disarmed", "spotted", "caught", "rigged", "called", "bystander_hit", "witness", "finished"]:
			print("    %5.1f %s %s %d" % [330.0 - sim.time_left, kind, data.get("prank", {}).get("name", data.get("spot", "")), sim.score]))
	var bot := Bot.new(sim, Bot.SAFARI_PLAN.duplicate())
	for i in roundi(331.0 / DT):
		sim.step(DT, bot.input())
	print("    ", sim.result, " errands done: ", bot.index)
	check(sim.result.get("medal", "") == "gold", "bot earns gold")


# --- Clicks ---------------------------------------------------------------

## Carries out one click after another, as main.gd does. Returns the inputs.
func _click_through(sim: GameSim, errands: Array, tape: Highlights = null) -> Array:
	var inputs := []
	for errand: Errand in errands:
		for i in 60 * 60:
			var input := errand.input(sim)
			inputs.append(input)
			if tape:
				tape.record(sim, input)
			sim.step(DT, input)
			if errand.done and sim.action.is_empty():
				break
	return inputs


func test_a_click_finds_the_way_and_uses_the_thing() -> void:
	var sim := new_sim()
	sim.baz.place(1, 1.5)
	sim.state = GameSim.Baz.USE
	sim.use_left = 1000.0
	sim.pockets = {"glue": 1}
	var level := sim.level
	_click_through(sim, [Errand.to_spot(level, "couch", "glue")])
	check(sim.rigged.has("couch") and not sim.pockets.has("glue"), "the glue is on the couch")
	_click_through(sim, [Errand.to_spot(level, "curtain")])
	check(sim.hidden_in == "curtain", "hidden")
	_click_through(sim, [Errand.to_floor(level, 0, 3.0)])
	check(sim.hidden_in == "" and absf(sim.player.x - 3.0) < 0.1, "comes out before walking")
	var stairs: Dictionary = level.raw.links[0]
	_click_through(sim, [Errand.through(stairs, true)])
	check(sim.player.floor_index == 1 and sim.player.link.is_empty(), "up the stairs")
	_click_through(sim, [Errand.through(stairs, false)])
	check(sim.player.floor_index == 0 and sim.player.link.is_empty(), "and down")
	_click_through(sim, [Errand.to_floor(level, 0, 500.0)])
	check(sim.player.x <= level.bounds_on(0)[1], "never out of the building")


func test_an_item_out_of_place_does_nothing() -> void:
	var sim := new_sim()
	sim.pockets = {"glue": 1}
	sim.player.place(0, sim.level.spots.basket.x)
	check(sim.option_at("basket", "glue").kind == "no_use", "no use")
	sim.step(DT, {"interact": true, "spot": "basket", "item": "glue"})
	check(sim.action.is_empty() and sim.pockets.has("glue"), "and none used up")
	sim.step(DT, {"interact": true, "spot": "couch", "item": "glue"})
	check(sim.action.is_empty(), "nothing works from out of reach")


func test_a_right_click_sneaks() -> void:
	var sim := new_sim()
	var errand := Errand.to_floor(sim.level, 0, 9.0)
	errand.sneak = true
	sim.step(DT, errand.input(sim))
	check(sim.sneaking, "on tiptoe")


func test_clicks_play_back_the_same() -> void:
	var sim := new_sim()
	sim.pockets = {"glue": 1}
	var saved := Snapshot.take(sim)
	var inputs := _click_through(sim, [Errand.to_spot(sim.level, "shelf"), Errand.to_spot(sim.level, "couch", "glue"), Errand.to_spot(sim.level, "curtain")])
	var again := Snapshot.restore(sim.level, saved)
	for input: Dictionary in inputs:
		again.step(DT, input)
	check(Snapshot.pack(Snapshot.take(sim)) == Snapshot.pack(Snapshot.take(again)), "the same day from the same input")


# --- Highlights ------------------------------------------------------------

func test_highlights_show_the_best_chain_again() -> void:
	for path: String in [LEVEL, SEASIDE]:
		var level := LevelData.load_file(path)
		var sim := GameSim.new(level)
		var tape := Highlights.new()
		var chains := [[]]
		sim.event.connect(func(kind: String, data: Dictionary) -> void:
			if kind == "prank":
				tape.add_prank(data)
				if data.chain == 1:
					chains.append([])
				chains[-1].append([data.prank.name, data.gained]))
		var bot := Bot.new(sim, (SEASIDE_PLAN if path == SEASIDE else Bot.HOME_PLAN).duplicate())
		while not sim.finished:
			var input: Dictionary = bot.input()
			tape.record(sim, input)
			sim.step(DT, input)
		var longest: int = chains.map(func(c: Array) -> int: return c.size()).max()
		check(tape.best.size() == longest and longest > 3, "keeps the longest chain")
		check(tape.start(level), "the film opens")
		var again := []
		var on_screen := []
		tape.sim.event.connect(func(kind: String, data: Dictionary) -> void:
			if kind == "prank":
				again.append([data.prank.name, data.gained])
				on_screen.append(not tape.skipping()))
		var frames := 0
		while not tape.over() and frames < 10000:
			tape.advance(DT)
			frames += 1
		check(again in chains, "the same pranks for the same points: %s" % str(again))
		check(again.size() == longest and false not in on_screen, "every one of them on screen")
		check(frames < longest * 60 * 7, "without dawdling: %d s" % (frames / 60))


func test_highlights_need_a_prank() -> void:
	var sim := new_sim()
	var tape := Highlights.new()
	for i in 1000:
		tape.record(sim, {})
		sim.step(DT, {})
	check(not tape.start(sim.level), "nothing to show")
	check(tape.marks.size() <= 3, "and little kept")


# --- Tutorial --------------------------------------------------------------

func _pupil() -> Lesson:
	return Lesson.new(GameSim.new(LevelData.load_file(Lesson.FILE)))


## Does what the tutorial says, the way a careful beginner would.
func _obey(lesson: Lesson, seconds: float, until := "") -> Array:
	var sim := lesson.sim
	var bot := Bot.new(sim, [])
	var steps := []
	for i in roundi(seconds / DT):
		var now := lesson.step()
		if steps.is_empty() or steps[-1] != now:
			steps.append(now)
		if sim.finished or now == until:
			break
		var input := {}
		var id := lesson.target()
		if id != "" and (sim.hidden_in == "" or now == "leave") and sim.action.is_empty():
			var spot: Dictionary = sim.level.spots[id]
			if sim.hidden_in != "":
				input = {"interact": true}
			elif sim.player.link.is_empty() and sim.player.floor_index == int(spot.floor) and absf(sim.player.x - spot.x) < 0.08:
				input = {"interact": i % 20 == 0}
			else:
				input = bot._steer(int(spot.floor), spot.x)
		sim.step(DT, input)
		lesson.follow()
	return steps


func test_tutorial_works_by_doing_as_told() -> void:
	var lesson := _pupil()
	check(lesson.sim.level.validate().is_empty(), str(lesson.sim.level.validate()))
	var steps := _obey(lesson, 150.0)
	check(steps == Lesson.STEPS, "every step once, in order: %s" % str(steps))
	check(lesson.sim.finished and lesson.sim.result.reason == "left", "and out of the door")
	check(lesson.sim.best_chain == 2 and lesson.sim.times_spotted == 0, "with a chain and unseen")
	print("    took %d s" % (3600.0 - lesson.sim.time_left))


func test_tutorial_waits_for_slow_players() -> void:
	var lesson := _pupil()
	for i in 60 * 200:
		lesson.sim.step(DT, {"move": sin(i * 0.004)})
		lesson.follow()
	check(lesson.sim.baz.floor_index == 1 and lesson.step() in ["walk", "search"], "he sleeps on")


func test_tutorial_survives_mistakes() -> void:
	# Takes the marbles back
	var lesson := _pupil()
	_obey(lesson, 90.0, "hide")
	lesson.sim._complete_action({"kind": "unrig", "spot": "stair_top"})
	check(lesson.step() in ["stairs", "marbles"], "asks for them again")
	check(_obey(lesson, 90.0)[-1] == "leave" and lesson.sim.finished, "and still ends well")
	# Runs out in front of him
	lesson = _pupil()
	_obey(lesson, 90.0, "watch")
	lesson.sim.step(DT, {})
	lesson.sim.hidden_in = ""
	lesson.sim.player.place(1, 16.5)
	lesson.sim.baz.place(1, 14.5)
	lesson.sim.baz.facing = 1
	lesson.sim.step(DT, {})
	check(lesson.in_trouble() and lesson.arrow().is_empty(), "says so when he sees you")
	for i in 60 * 15:
		lesson.sim.step(DT, {})
		lesson.follow()
	check(lesson.sim.times_caught >= 1 and not lesson.sim.finished, "being caught does not end it")
	check(_obey(lesson, 120.0)[-1] == "leave" and lesson.sim.finished, "it can still be finished")


func test_every_level_has_its_pictures() -> void:
	var icons: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/icons.json"))
	var moods: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/moods.json"))
	for path: String in [LEVEL, SEASIDE, CAMP, GYM, TRAIN, SAFARI, Lesson.FILE]:
		var level := LevelData.load_file(path)
		for item: String in level.raw.items:
			check(icons.swaps.get(level.raw.id + "/" + item, item) in icons.order, "%s has an icon" % item)
		var mood: Dictionary = moods.get(level.raw.get("place", "house"), {})
		check(mood.has_all(["key", "energy", "rim", "ambient", "shadow", "pendants", "glows", "live", "weather", "vignette"]), "%s has a mood" % path)
		check(str(level.raw.get("cast", {}).get("baz", "baz")) in Hud.LOOKS, "Baz has portraits in %s" % path)
		if path != Lesson.FILE:
			check(FileAccess.file_exists("res://assets/cards/%s.webp" % level.raw.id), "%s has a postcard" % path)
