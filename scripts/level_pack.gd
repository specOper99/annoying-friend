class_name LevelPack
extends RefCounted
## A part of the game that the first download leaves out: the art of a level, or
## the sounds. In a browser web/shell.html fetches it on request; everywhere else
## it is already there.

enum { MISSING, LOADING, READY, FAILED }

var called: String # the name of its file
var state := MISSING
var done := 0.0 # how much has arrived, 0 to 1


## `proof` is a file that is there once the part is.
func _init(its_name: String, proof: String) -> void:
	called = its_name
	if ResourceLoader.exists(proof):
		state = READY


static func of(level: LevelData) -> LevelPack:
	return LevelPack.new(level.raw.id, "res://assets/%s/backdrop.webp" % level.raw.get("place", "house"))


## Everyone in a level, by the name of their model.
static func models(of_level: LevelData) -> Array:
	var all: Array = ["player", of_level.raw.get("cast", {}).get("baz", "baz")]
	for info: Dictionary in of_level.raw.get("bystanders", []):
		all.append(info.get("model", info.id))
	return all


func start() -> void:
	if state == READY or state == LOADING:
		return
	state = LOADING
	done = 0.0
	if not _ask("start"):
		state = FAILED


## Call every frame while LOADING.
func poll() -> void:
	var news: Variant = _ask("state")
	if news is float or news is int:
		done = news
	elif news == "ready":
		state = READY if _mount() else FAILED
	else:
		state = FAILED


func _mount() -> bool:
	var parts := JavaScriptBridge.get_interface("gameParts")
	var bytes := JavaScriptBridge.js_buffer_to_packed_byte_array(parts.take(called))
	# In memory only: the browser's own cache keeps the download.
	var path := OS.get_temp_dir().path_join(called + ".pck")
	var file := FileAccess.open(path, FileAccess.WRITE)
	if file == null or not file.store_buffer(bytes):
		return false
	file.close()
	return ProjectSettings.load_resource_pack(path, false)


func _ask(what: String) -> Variant:
	if not OS.has_feature("web"):
		return null
	return JavaScriptBridge.eval("window.gameParts ? window.gameParts.%s(%s) : null" % [what, JSON.stringify(called)], true)
