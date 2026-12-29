extends SceneTree
## How hard is each level? Lets a crowd of different people play it, see
## tests/person.gd. Run with:
##   godot --headless --path . --script res://tools/balance.gd -- <level> [days each] [who] [chase=3.1 gold=500 ...]

const Person := preload("res://tests/person.gd")
const DT := 1.0 / 20.0


func _init() -> void:
	var args := OS.get_cmdline_user_args()
	var level := LevelData.load_file("res://data/levels/%s.json" % args[0])
	var days := int(args[1]) if args.size() > 1 else 40
	for change: String in args.slice(3):
		var part := change.split("=")
		if part[0] == "lives":
			level.raw.lives = int(part[1])
		elif level.raw.medals.has(part[0]):
			level.raw.medals[part[0]] = float(part[1])
		else:
			level.raw.nerves[part[0]] = float(part[1])
	for who: String in Person.SKILLS if args.size() < 3 else [args[2]]:
		var scores := []
		var sum := {"caught": 0.0, "spotted": 0.0, "pranks": 0.0, "best_chain": 0.0, "witnesses": 0.0, "lost": 0.0, "time_left": 0.0}
		var out := {"gold": 0, "silver": 0, "bronze": 0, "": 0}
		var thrown_out := 0
		for i in days:
			var sim := GameSim.new(level)
			var person := Person.new(sim, who, 1000 + i)
			while not sim.finished:
				sim.step(DT, person.play(DT))
			scores.append(sim.score)
			out[sim.result.medal] += 1
			thrown_out += int(sim.result.reason == "caught")
			for key: String in sum:
				sum[key] += float(sim.result[key]) / days
		scores.sort()
		var at := func(q: float) -> int: return scores[int(q * (days - 1))]
		print("%-14s %-9s %-10s score %3d %3d %3d %3d %3d | gold %3d%% silver+ %3d%% any %3d%% out %3d%% | pranks %4.1f chain %3.1f spotted %3.1f caught %3.1f lost %3.0f left %3.0f" % [
			args[0], who, " ".join(args.slice(3)), at.call(0.1), at.call(0.25), at.call(0.5), at.call(0.75), at.call(0.9),
			100 * out.gold / days, 100 * (out.gold + out.silver) / days, 100 - 100 * out[""] / days, 100 * thrown_out / days,
			sum.pranks, sum.best_chain, sum.spotted, sum.caught, sum.lost, sum.time_left])
	quit()
