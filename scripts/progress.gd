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
var day := "" # packed Snapshot, or "" when no day is in progress
var day_level := ""
var day_left := 0.0 # seconds on its clock
var day_score := 0
var day_at := 0.0 # when `day` last changed; the newer one wins a merge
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
	clear_day()
	return better


func keep_day(sim: GameSim) -> void:
	day = Snapshot.pack(Snapshot.take(sim))
	day_level = sim.level.raw.id
	day_left = sim.time_left
	day_score = sim.score
	day_at = Time.get_unix_time_from_system()


func clear_day() -> void:
	day = ""
	day_level = ""
	day_at = Time.get_unix_time_from_system()


## The day in progress, or null when there is none that still fits the level.
func open_day(level: LevelData) -> GameSim:
	if day == "" or day_level != level.raw.id:
		return null
	return Snapshot.restore(level, Snapshot.unpack(day))


# --- Reading and writing ---------------------------------------------------

func to_text() -> String:
	return JSON.stringify({
		"version": 1, "levels": levels, "pranks": pranks,
		"day": day, "day_level": day_level, "day_left": day_left, "day_score": day_score, "day_at": day_at,
	})


## Adds what another copy knows. Nothing earned is ever lost, whichever copy is
## older. Anything malformed is ignored.
func merge_text(text: String) -> void:
	var parser := JSON.new()
	if parser.parse(text) != OK or not parser.data is Dictionary:
		return
	var other: Dictionary = parser.data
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
	var at: Variant = other.get("day_at")
	if at is float and at > day_at and other.get("day") is String:
		day = other.day
		day_level = str(other.get("day_level", ""))
		day_left = _whole(other.get("day_left"))
		day_score = _whole(other.get("day_score"))
		day_at = at


func _whole(value: Variant) -> int:
	return maxi(0, int(value)) if value is float or value is int else 0


func load_saved() -> void:
	if OS.has_feature("web"):
		merge_text(str(JavaScriptBridge.eval("window.gameSave ? window.gameSave.read() : ''", true)))
	elif FileAccess.file_exists(file_path):
		merge_text(FileAccess.get_file_as_string(file_path))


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
