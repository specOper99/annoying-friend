class_name Snapshot
extends RefCounted
## Freezes a day in progress and thaws it again. Everything in the simulation
## that changes is plain data, so its script variables are the whole story.

## What a new GameSim rebuilds from the level file by itself.
const REBUILT := ["level", "data", "doors", "bystanders", "actor", "player", "baz"]


static func take(sim: GameSim) -> Dictionary:
	return {
		"rules": _fingerprint(sim),
		"sim": _read(sim),
		"player": _read(sim.player),
		"baz": _read(sim.baz),
		"doors": sim.doors.map(_read),
		"bystanders": sim.bystanders.map(_read),
		"actors": sim.bystanders.map(func(who: Bystander) -> Dictionary: return _read(who.actor)),
	}


## A new simulation carrying on from the snapshot, or null when it is damaged
## or was taken under other rules (an older version of the level, say).
static func restore(level: LevelData, saved: Dictionary) -> GameSim:
	var sim := GameSim.new(level)
	var older: bool = saved.get("rules") != _fingerprint(sim)
	if older and not _is_kin(level, saved.get("rules")):
		return null
	var parts: Array = [[sim, saved.get("sim")], [sim.player, saved.get("player")], [sim.baz, saved.get("baz")]]
	for group: Array in [["doors", sim.doors], ["bystanders", sim.bystanders], ["actors", sim.bystanders.map(func(who: Bystander) -> Actor: return who.actor)]]:
		var list: Variant = saved.get(group[0])
		if not list is Array or list.size() != group[1].size():
			return null
		for i in list.size():
			parts.append([group[1][i], list[i]])
	for part: Array in parts:
		if not _write(part[0], part[1]):
			return null
	if older:
		sim.lives += int(level.raw.lives) - 3 # every level had three then
	return sim


## A level that was only re-balanced lists what it used to be under "was", so
## that a day somebody began before that can go on.
static func _is_kin(level: LevelData, rules: Variant) -> bool:
	return rules is int and level.raw.get("was", []).any(func(old: float) -> bool: return int(old) == rules)


## As text, for a JSON file.
static func pack(saved: Dictionary) -> String:
	return Marshalls.raw_to_base64(var_to_bytes(saved).compress(FileAccess.COMPRESSION_GZIP))


static func unpack(text: String) -> Dictionary:
	var bytes := Marshalls.base64_to_raw(text)
	if bytes.size() < 20 or bytes[0] != 0x1f or bytes[1] != 0x8b:
		return {}
	bytes = bytes.decompress_dynamic(1 << 20, FileAccess.COMPRESSION_GZIP)
	# bytes_to_var never creates objects, so a doctored save cannot run code.
	var saved: Variant = bytes_to_var(bytes) if bytes.size() >= 4 else null
	return saved if saved is Dictionary else {}


## Changes whenever the level or the set of variables does.
static func _fingerprint(sim: GameSim) -> int:
	var shape: Array = [sim.level.raw]
	for thing: Object in [sim, sim.player, sim.doors[0] if not sim.doors.is_empty() else null, sim.bystanders[0] if not sim.bystanders.is_empty() else null]:
		if thing != null:
			shape.append(_names(thing))
	return hash(var_to_str(shape))


static func _names(thing: Object) -> Array:
	var names := []
	for property: Dictionary in thing.get_property_list():
		if property.usage & PROPERTY_USAGE_SCRIPT_VARIABLE and not property.name in REBUILT:
			names.append(property.name)
	return names


static func _read(thing: Object) -> Dictionary:
	var values := {}
	for name: String in _names(thing):
		values[name] = thing.get(name)
	return values.duplicate(true)


static func _write(thing: Object, values: Variant) -> bool:
	if not values is Dictionary:
		return false
	for name: String in _names(thing):
		if typeof(values.get(name)) != typeof(thing.get(name)):
			return false
		thing.set(name, values[name])
	return true
