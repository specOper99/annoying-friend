class_name Progress
extends RefCounted
## What is remembered between visits: best results, pranks found, and the day
## in progress. Kept as JSON in the browser (see web/shell.html, which also
## copies it to the player's account where it can) or in user:// elsewhere.

const RANKS := ["", "bronze", "silver", "gold"]
const EVERY := 4.0 # seconds between saves of a day in progress

static var file_path := "user://progress.json" # tests use another

var levels: Dictionary = {} # level id -> {score, medal, chain, days}
var pranks: Dictionary = {} # "spot:item" -> times landed
var days: Dictionary = {} # level id -> {day, left, score, at}; see keep_day()
var learned := false # finished the tutorial
var quiet := false # the sound is off, on this device
var works := true # false once a save has failed


static func key(prank: Dictionary) -> String:
	return "%s:%s" % [prank.spot, prank.item]


func best(level_id: String) -> Dictionary:
	return levels.get(level_id, {"score": 0, "medal": "", "chain": 0, "days": 0})


func found(level: LevelData) -> int:
	return level.raw.pranks.filter(func(prank: Dictionary) -> bool: return pranks.has(key(prank))).size()


## Returns true the first time this prank ever lands.
func add_prank(prank: Dictionary) -> bool:
	var id := key(prank)
	pranks[id] = int(pranks.get(id, 0)) + 1
	return pranks[id] == 1


## Returns true for a new best score. Only days you won count.
func add_result(level_id: String, result: Dictionary) -> bool:
	var record := best(level_id).duplicate()
	var better: bool = result.won and result.score > record.score
	record.days += 1
	if result.won:
		record.score = maxi(record.score, result.score)
		record.chain = maxi(record.chain, result.best_chain)
		if RANKS.find(result.medal) > RANKS.find(record.medal):
			record.medal = result.medal
	levels[level_id] = record
	clear_day(level_id)
	return better


## Each level has its own day in progress: `day` is a packed Snapshot, or "" once
## that day is over. `at` is when it last changed; the newer one wins a merge.
func keep_day(sim: GameSim) -> void:
	days[sim.level.raw.id] = {"day": Snapshot.pack(Snapshot.take(sim)), "left": int(sim.time_left), "score": sim.score, "at": Time.get_unix_time_from_system()}


func clear_day(level_id: String) -> void:
	days[level_id] = {"day": "", "left": 0, "score": 0, "at": Time.get_unix_time_from_system()}


## The day in progress, or null when there is none that still fits the level.
func open_day(level: LevelData) -> GameSim:
	var kept: String = days.get(level.raw.id, {}).get("day", "")
	return null if kept == "" else Snapshot.restore(level, Snapshot.unpack(kept))


func day_left(level_id: String) -> int:
	return days.get(level_id, {}).get("left", 0)


## Nobody has played here yet.
func is_new() -> bool:
	return not learned and levels.is_empty() and last_level() == ""


## The level played most recently, or "".
func last_level() -> String:
	var last := ""
	for id: String in days:
		if last == "" or days[id].at > days[last].at:
			last = id
	return last


# --- Reading and writing ---------------------------------------------------

func to_text() -> String:
	return JSON.stringify({"version": 2, "levels": levels, "pranks": pranks, "days": days, "learned": learned, "quiet": quiet})


## Adds what another copy knows. Nothing earned is ever lost, whichever copy is
## older. Anything malformed is ignored.
func merge_text(text: String) -> void:
	var parser := JSON.new()
	if parser.parse(text) != OK or not parser.data is Dictionary:
		return
	var other: Dictionary = parser.data
	learned = learned or other.get("learned") == true
	var their_levels: Variant = other.get("levels")
	if their_levels is Dictionary:
		for id: String in their_levels:
			var theirs: Variant = their_levels[id]
			if not theirs is Dictionary:
				continue
			var mine := best(id).duplicate()
			for field: String in ["score", "chain", "days"]:
				mine[field] = maxi(mine[field], _whole(theirs.get(field)))
			mine.medal = RANKS[maxi(RANKS.find(mine.medal), RANKS.find(str(theirs.get("medal"))))]
			levels[id] = mine
	var their_pranks: Variant = other.get("pranks")
	if their_pranks is Dictionary:
		for id: String in their_pranks:
			var times := maxi(int(pranks.get(id, 0)), _whole(their_pranks[id]))
			if times > 0:
				pranks[id] = times
	var their_days: Variant = other.get("days")
	if their_days is Dictionary:
		for id: String in their_days:
			_merge_day(id, their_days[id])
	# Version 1 kept a single day for the only level there was.
	if other.get("day_level") is String and other.day_level != "":
		_merge_day(other.day_level, {"day": other.get("day"), "left": other.get("day_left"), "score": other.get("day_score"), "at": other.get("day_at")})


func _merge_day(id: String, theirs: Variant) -> void:
	if not theirs is Dictionary or not theirs.get("day") is String or not theirs.get("at") is float:
		return
	if theirs.at > days.get(id, {"at": 0.0}).at:
		days[id] = {"day": theirs.day, "left": _whole(theirs.get("left")), "score": _whole(theirs.get("score")), "at": theirs.at}


func _whole(value: Variant) -> int:
	return maxi(0, int(value)) if value is float or value is int else 0


func load_saved() -> void:
	var text := ""
	if OS.has_feature("web"):
		text = str(JavaScriptBridge.eval("window.gameSave ? window.gameSave.read() : ''", true))
	elif FileAccess.file_exists(file_path):
		text = FileAccess.get_file_as_string(file_path)
	merge_text(text)
	var parser := JSON.new() # only what this device saved says whether it is quiet
	quiet = parser.parse(text) == OK and parser.data is Dictionary and parser.data.get("quiet") == true


## A copy from the player's account may turn up late. True when one was merged.
func merge_late() -> bool:
	if not OS.has_feature("web"):
		return false
	var text: Variant = JavaScriptBridge.eval("window.gameSave ? window.gameSave.late() : ''", true)
	if not text is String or text == "":
		return false
	merge_text(text)
	return true


func save() -> void:
	if OS.has_feature("web"):
		# Quoted twice: the JSON text becomes a JavaScript string.
		works = JavaScriptBridge.eval("window.gameSave && window.gameSave.write(%s) ? 'saved' : 'failed'" % JSON.stringify(to_text()), true) == "saved"
		return
	# Write beside the old file first, so a crash cannot leave half a save.
	var file := FileAccess.open(file_path + ".new", FileAccess.WRITE)
	works = file != null and file.store_string(to_text())
	if file != null:
		file.close()
	works = works and DirAccess.rename_absolute(file_path + ".new", file_path) == OK
