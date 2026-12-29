class_name Sfx
extends Node
## Plays the recordings that art/sounds.py makes. Sounds with a place on the
## stage come from the left or the right of whoever listens, and get fainter
## the further away they are. What goes on and on is a hum: ask for it every
## frame, and it fades away by itself once you stop asking.

const VOICES := 20
const HUSHED := -60.0
## Decibels below what the file holds. The files are all equally loud.
const USUAL := -7.0
const MIX := {
	"tick": -17.0, "tap": -11.0, "paper": -13.0, "stamp": -6.0, "pop": -13.0, "second": -15.0, "alarm": -11.0,
	"step_wood": -15.0, "step_carpet": -19.0, "step_tile": -17.0, "step_grass": -16.0, "step_snow": -16.0, "rung": -15.0,
	"rummage": -13.0, "found": -11.0, "craft": -9.0, "hide": -13.0, "unhide": -13.0, "slide": -9.0, "order": -11.0,
	"rig": -11.0, "rig_goo": -10.0, "rig_powder": -11.0, "rig_pour": -10.0, "rig_rattle": -11.0,
	"door": -10.0, "shut": -15.0, "wedge": -9.0, "jammed": -7.0, "burst": -5.0, "knock": -9.0, "doorbell": -11.0, "shopbell": -13.0, "handbell": -13.0,
	"snuff": -9.0, "relit": -13.0, "power": -10.0, "calm": -11.0, "screech": -7.0, "whistle": -6.0, "kettle": -13.0, "blare": -11.0, "howl": -9.0, "moan": -8.0, "gargle": -9.0, "quack": -11.0, "static": -11.0, "peanuts": -10.0, "trumpet": -9.0, "bark": -10.0,
	"thud": -3.0, "burn": -7.0, "stuck": -7.0, "splat": -5.0, "splash": -5.0, "hose": -6.0, "mud": -5.0, "straw": -6.0, "cake": -4.0, "puff": -6.0, "marbles": -13.0, "bucket": -12.0, "shards": -14.0, "balls": -14.0,
	"baz_short": -11.0, "baz_long": -11.0, "baz_hm": -9.0, "baz_rant": -8.0, "baz_hey": -6.0, "baz_yell": -6.0, "baz_whoa": -6.0, "baz_strain": -8.0,
	"man_short": -13.0, "man_long": -13.0, "woman_short": -13.0, "woman_long": -13.0,
	"cheer": -9.0, "medal": -8.0, "deflate": -8.0,
	# Hums
	"air": -21.0, "clock": -25.0, "fire": -21.0, "lap": -21.0, "machine": -15.0, "telly": -24.0, "phone": -15.0, "sleep": -13.0,
	"eat": -15.0, "brush": -19.0, "shower": -19.0, "rub": -19.0, "fish": -17.0, "jog": -19.0, "curl": -15.0, "steam": -21.0, "belt": -17.0,
	"drink": -14.0, "slurp": -14.0, "rummage_on": -15.0, "soak": -16.0, "drive": -14.0,
}

## What happens stands out from what is always there by this much more.
const FORWARD := 5.0

## Everything there is: name -> its takes.
var sounds: Dictionary = {}
## Where the listener stands on the stage.
var ear := Vector3.ZERO
## Turns everything that goes on and on down: behind a menu, say.
var softer := 0.0
var voices: Array[AudioStreamPlayer2D] = []
var hums: Dictionary = {} # name -> {player, db, asked}
var last_take: Dictionary = {}
var waiting: Array[Dictionary] = [] # sounds that come a moment later
var air: AudioStreamPlayer
var air_db := 0.0
var unheard: Array[AudioStream] = [] # not yet handed to the browser
var local: Array[String] = [] # names that belong to the level on stage
var tab_watcher: JavaScriptObject
## In a browser the sounds arrive while the title is already up.
var arriving := LevelPack.new("sounds", "res://assets/sounds/tap.wav")
var retry_in := 8.0


func _ready() -> void:
	if arriving.state == LevelPack.READY:
		_collect("res://assets/sounds")
	else:
		arriving.start()
	for i in VOICES:
		voices.append(_voice())
	air = AudioStreamPlayer.new()
	add_child(air)
	if OS.has_feature("web"):
		# Rain in a tab nobody looks at would be a nuisance.
		tab_watcher = JavaScriptBridge.create_callback(func(_event: Array) -> void:
			AudioServer.set_bus_volume_db(0, -80.0 if JavaScriptBridge.eval("document.hidden") else 0.0))
		JavaScriptBridge.get_interface("document").addEventListener("visibilitychange", tab_watcher)


func _voice() -> AudioStreamPlayer2D:
	var one := AudioStreamPlayer2D.new()
	one.max_distance = 100000.0 # how loud it is gets decided here
	one.attenuation = 0.0
	one.panning_strength = 1.4
	add_child(one)
	return one


func _collect(folder: String) -> Array[String]:
	var names: Array[String] = []
	for file in ResourceLoader.list_directory(folder):
		if file.get_extension() not in ["ogg", "wav"]:
			continue
		var stream: AudioStream = load(folder.path_join(file))
		var called := file.get_basename()
		if called.get_slice("_", called.get_slice_count("_") - 1).is_valid_int():
			called = called.left(called.rfind("_"))
		if not sounds.has(called):
			sounds[called] = []
			names.append(called)
		sounds[called].append(stream)
		unheard.append(stream)
	return names


## A new stage: its own sounds in place of those of the last one.
func enter(place: String) -> void:
	for called in local:
		sounds.erase(called)
	quiet_down()
	local = []
	if place != "house":
		local = _collect("res://assets/" + place)
	_start_air()


func _start_air() -> void:
	var here: Array = sounds.get("air", sounds.get("air_house", []))
	if here.is_empty():
		return # still on its way
	air.stream = here[0]
	air.stream.loop = true
	air.volume_db = HUSHED
	air.play()


## Stops everything that belongs to what was going on.
func quiet_down() -> void:
	waiting.clear()
	for voice in voices:
		voice.stop()
	for called: String in hums:
		hums[called].player.queue_free()
	hums.clear()


## `at` is on the stage; without it the sound is right in front of you.
func play(called: String, pitch := 1.0, at := Vector3.INF, db := 0.0, spread := 0.05) -> void:
	if not sounds.has(called):
		return
	var how_loud: float = MIX.get(called, USUAL) + FORWARD + db + _loss(at)
	if how_loud < -46.0:
		return
	var voice := voices[0]
	for one in voices:
		if not one.playing:
			voice = one
			break
		if one.get_meta("since", 0) < voice.get_meta("since", 0):
			voice = one # nobody free: the oldest gives way
	voice.stream = _take(called)
	voice.pitch_scale = pitch * randf_range(1.0 - spread, 1.0 + spread)
	voice.volume_db = how_loud
	voice.position = _side(at)
	voice.set_meta("since", Time.get_ticks_msec())
	voice.set_meta("called", called)
	voice.play()


func later(wait: float, called: String, pitch := 1.0, at := Vector3.INF, db := 0.0) -> void:
	waiting.append({"left": wait, "called": called, "pitch": pitch, "at": at, "db": db})


func hum(called: String, at := Vector3.INF, db := 0.0, pitch := 1.0) -> void:
	if not sounds.has(called):
		return
	if not hums.has(called):
		var player := _voice()
		player.stream = sounds[called][0]
		player.stream.loop = true
		player.volume_db = HUSHED
		player.pitch_scale = pitch
		player.position = _side(at)
		player.play()
		hums[called] = {"player": player, "level": 0.0}
	hums[called].asked = true
	hums[called].db = MIX.get(called, USUAL) + db + _loss(at)
	hums[called].player.position = _side(at)


## Once a frame. `running` is off while the game is paused.
func tick(delta: float, running: bool) -> void:
	if arriving.state == LevelPack.LOADING:
		arriving.poll()
		if arriving.state == LevelPack.READY:
			_collect("res://assets/sounds")
			if not air.playing:
				_start_air()
	elif arriving.state == LevelPack.FAILED:
		retry_in -= delta
		if retry_in <= 0.0:
			retry_in = 8.0
			arriving.start()
	if running:
		for i in range(waiting.size() - 1, -1, -1):
			var one := waiting[i]
			one.left -= delta
			if one.left <= 0.0:
				waiting.remove_at(i)
				play(one.called, one.pitch, one.at, one.db)
	air.volume_db = lerpf(air.volume_db, MIX.air + air_db + softer, 1.0 - exp(-2.2 * delta))
	for called: String in hums.keys():
		var one: Dictionary = hums[called]
		one.level = move_toward(one.level, 1.0 if one.get("asked", false) else 0.0, delta * 5.0)
		one.asked = false
		one.player.volume_db = one.db + softer + linear_to_db(maxf(0.001, one.level))
		if one.level <= 0.0:
			one.player.queue_free()
			hums.erase(called)
	# A browser has to unpack each sound once. Doing that ahead of time, one a
	# frame, keeps the first prank from stuttering.
	if not unheard.is_empty():
		var stream: AudioStream = unheard.pop_back()
		if OS.has_feature("web") and not AudioServer.is_stream_registered_as_sample(stream):
			AudioServer.register_stream_as_sample(stream)


## Never the same take twice running.
func _take(called: String) -> AudioStream:
	var takes: Array = sounds[called]
	var pick := randi() % takes.size()
	if takes.size() > 1 and pick == last_take.get(called, -1):
		pick = (pick + 1) % takes.size()
	last_take[called] = pick
	return takes[pick]


func _loss(at: Vector3) -> float:
	if at == Vector3.INF:
		return 0.0
	var away := Vector2(at.x - ear.x, (at.y - ear.y) * 1.3).length()
	return -1.7 * maxf(0.0, away - 3.0)


func _side(at: Vector3) -> Vector2:
	var screen := get_viewport().get_visible_rect().size
	var turn := 0.0 if at == Vector3.INF else clampf((at.x - ear.x) / 9.0, -1.0, 1.0)
	return screen * Vector2(0.5 + 0.5 * turn, 0.5)
