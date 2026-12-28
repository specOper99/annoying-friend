class_name Highlights
extends RefCounted
## Remembers how the day was played, and plays its best chain back. The
## simulation is deterministic, so a snapshot and the input that followed are
## enough to see it all again.

const MARK_EVERY := 180 # ticks between snapshots
const BEFORE := 85 # ticks shown ahead of a prank
const AFTER := 150 # and after it
const SKIP := 90 # ticks passed over per frame between scenes

var inputs: Array[Dictionary] = [] # one per tick; equal neighbours share a dictionary
var marks: Array[Dictionary] = [] # {tick, snap}, only as far back as may be needed
var beats: Array[Dictionary] = [] # {tick, name, points} of the chain going on
var opening: Dictionary = {} # the mark that chain is played back from
var best: Array[Dictionary] = []
var best_opening: Dictionary = {}

# While playing
var sim: GameSim
var tick := 0
var scene := 0 # index of the prank on screen
var carry := 0.0


## Call right before every step of the day.
func record(day: GameSim, input: Dictionary) -> void:
	if inputs.size() % MARK_EVERY == 0:
		marks.append({"tick": inputs.size(), "snap": Snapshot.take(day)})
		if marks.size() > 3:
			marks.pop_front()
	inputs.append(inputs[-1] if not inputs.is_empty() and inputs[-1] == input else input)


## Call on every prank he falls for.
func add_prank(data: Dictionary) -> void:
	if inputs.is_empty():
		return
	var now := inputs.size() - 1
	if data.chain == 1 or beats.is_empty():
		beats = []
		opening = marks[0]
		for mark in marks:
			if mark.tick <= now - BEFORE:
				opening = mark
	beats.append({"tick": now, "name": data.prank.name, "points": data.gained})
	if beats.size() > best.size() or (beats.size() == best.size() and _points(beats) > _points(best)):
		best = beats.duplicate()
		best_opening = opening


func _points(chain: Array[Dictionary]) -> int:
	return chain.reduce(func(sum: int, beat: Dictionary) -> int: return sum + beat.points, 0)


# --- Playing it back ------------------------------------------------------

func start(level: LevelData) -> bool:
	sim = Snapshot.restore(level, best_opening.snap) if not best.is_empty() else null
	tick = best_opening.get("tick", 0)
	scene = 0
	carry = 0.0
	return sim != null


## Between two scenes, when there is nothing worth showing.
func skipping() -> bool:
	return tick < best[scene].tick - BEFORE


func over() -> bool:
	return sim.finished or tick >= inputs.size() or (scene == best.size() - 1 and tick > best[scene].tick + AFTER)


## Ticks since the prank on screen went off; negative before that.
func since() -> int:
	return tick - best[scene].tick


## A moment of slow motion as it goes off.
func speed() -> float:
	return 0.45 if since() > -14 and since() < 26 else 1.0


## Call once per frame at 60 frames a second.
func advance(dt: float) -> void:
	if skipping():
		for i in SKIP:
			if skipping() and not over():
				_step(dt)
		return
	carry += speed()
	while carry >= 1.0 and not over():
		carry -= 1.0
		_step(dt)
	# Stay for the whole reaction, unless the next prank is already due.
	if scene < best.size() - 1 and tick >= clampi(best[scene + 1].tick - 40, best[scene].tick + 25, best[scene].tick + AFTER):
		scene += 1


func _step(dt: float) -> void:
	tick += 1 # first, so that an event sees the prank as just gone off
	sim.step(dt, inputs[tick - 1])
