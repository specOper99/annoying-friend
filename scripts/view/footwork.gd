class_name Footwork
extends RefCounted
## Keeps a figure's feet where they belong. A foot that carries weight stays
## put on the floor while the body travels over it, then peels off, swings and
## lands ahead. Standing still, a foot that ends up in the wrong place takes a
## small step. Knees and ankles follow from where the feet and the hips are.
## Everything here is measured on the stage, not on the figure.

## From the ankle forwards to the ball of the foot, and back to the heel.
const BALL := 0.085
const HEEL := 0.055
const LONGEST := 0.995 # a leg is never quite straight


class Foot:
	var side := 1.0
	var at := Vector3.ZERO # the spot on the floor under the ankle
	var yaw := 0.0
	var from := Vector3.ZERO
	var from_yaw := 0.0
	var step := 1.0 # how far into a step on the spot; 1 is standing
	var began := 0.0
	var air := 0.0
	var pitch := 0.0 # toes down is positive
	var down := true


var feet: Array[Foot] = []
## Through one stride, 0 to 1: the left foot lands at 0, the right one at 0.5.
var phase := 0.0
## Went down since last asked: for the sound of footsteps.
var landed := false
## Whether a gait is under way.
var walking := false
var still := 0.0 # how long he has been walking without getting anywhere
var last := Vector3.INF
var way := Vector3.RIGHT
## The heights between which he can put his feet, on the stairs.
var ground := Vector2(-INF, INF)
var size := 1.0


func _init(scale: float) -> void:
	size = scale
	for side: float in [1.0, -1.0]:
		var foot := Foot.new()
		foot.side = side
		feet.append(foot)


## Puts both feet down where they belong, without a step.
func reset(root: Vector3, yaw: float, half: float) -> void:
	for foot in feet:
		foot.at = root + _across(foot.side * half, 0.0, yaw)
		foot.yaw = yaw
		foot.step = 1.0
		foot.air = 0.0
		foot.pitch = 0.0
		foot.down = true
	last = root


func _across(x: float, z: float, yaw: float) -> Vector3:
	return Vector3(x, 0, z).rotated(Vector3.UP, yaw) * size


## One frame of walking. `gait` holds the length of a stride (two steps), how
## much of it each foot is `down`, how high it is lifted, how far the heel
## peels up and the toes point up on landing, and half the distance between
## the feet. Without getting anywhere, the floor runs back underneath instead.
func walk(gait: Dictionary, root: Vector3, yaw: float, facing: int, delta: float) -> void:
	if last == Vector3.INF:
		reset(root, yaw, gait.half)
	var moved := root - last
	last = root
	moved.z = 0.0
	if moved.length() > 0.5:
		reset(root, yaw, gait.half)
		moved = Vector3.ZERO
	still = 0.0 if moved.length() > 0.0005 else still + delta
	var belt := Vector3.ZERO
	if moved.length() > 0.0005:
		way = moved.normalized()
	elif gait.get("belt", false) or still > 0.1 or not walking:
		way = Vector3(facing, 0, 0)
		belt = way * gait.speed * delta if still > 0.1 or gait.get("belt", false) else Vector3.ZERO
	if not walking:
		# Whichever foot is behind goes first, as if it were halfway already:
		# the other one is still right under him.
		walking = true
		var behind := 0 if (feet[0].at - feet[1].at).dot(way) < 0.0 else 1
		phase = fposmod(gait.down * 0.5 + 0.5 - behind * 0.5, 1.0)
		for foot in feet:
			foot.down = true
	phase = fposmod(phase + (moved + belt).length() / gait.stride, 1.0)
	for foot in feet:
		var q := fposmod(phase + (0.0 if foot.side > 0.0 else 0.5), 1.0)
		foot.step = 1.0
		if q < gait.down:
			if not foot.down:
				foot.down = true
				landed = true
			foot.at -= belt
			# Coming out from a bed or a stove he shuffles: no foot stays behind.
			var line := root.z + foot.side * _across(gait.half, 0.0, yaw).z
			foot.at.z = clampf(foot.at.z, line - 0.12, line + 0.12)
			foot.air = 0.0
			var r: float = q / gait.down
			foot.pitch = lerpf(-gait.toes, 0.0, minf(1.0, r / 0.22)) + gait.heel * pow(clampf((r - 0.55) / 0.45, 0.0, 1.0), 1.5)
			continue
		if foot.down:
			foot.down = false
			foot.from = foot.at
			foot.from_yaw = foot.yaw
			foot.began = (q - gait.down) / (1.0 - gait.down)
		foot.from -= belt
		var u: float = clampf(((q - gait.down) / (1.0 - gait.down) - foot.began) / maxf(0.1, 1.0 - foot.began), 0.0, 1.0)
		var ahead: float = gait.stride * (gait.down * 0.5 + gait.get("ahead", 0.0))
		if belt == Vector3.ZERO:
			ahead += (1.0 - q) * gait.stride
		var goal := root + _across(foot.side * gait.half, 0.0, yaw) + way * ahead
		goal.y = clampf(goal.y, ground.x, ground.y)
		foot.at = foot.from.lerp(goal, smoothstep(0.0, 1.0, u))
		foot.air = sin(pow(u, 0.8) * PI) * gait.lift
		foot.pitch = lerpf(gait.heel, -gait.toes, smoothstep(0.1, 0.95, u))
		foot.yaw = lerp_angle(foot.from_yaw, yaw + foot.side * gait.get("splay", 0.1), u)


## One frame of standing about. `goals` says for the left and the right foot
## how far aside, up and ahead of the figure it should be.
func stand(goals: Array, root: Vector3, yaw: float, delta: float, hurry := 1.0) -> void:
	if last.distance_to(root) > 0.5:
		reset(root, yaw, absf(goals[0].x))
	last = root
	walking = false
	for i in 2:
		var foot := feet[i]
		var goal := root + _across(goals[i].x, goals[i].z, yaw)
		var turned := yaw + foot.side * 0.14
		if goals[i].y > 0.012:
			# Off the floor on purpose: hopping, kicking, stamping.
			var k := minf(1.0, delta * 16.0)
			foot.at = foot.at.lerp(goal, k)
			foot.yaw = lerp_angle(foot.yaw, turned, k)
			foot.air = lerpf(foot.air, goals[i].y * size, minf(1.0, delta * 26.0))
			foot.pitch = lerpf(foot.pitch, minf(0.5, goals[i].y * 2.0), k)
			foot.down = false
			foot.step = 1.0
			continue
		var off := foot.at.distance_to(goal)
		if foot.step >= 1.0:
			var other := feet[1 - i]
			if not foot.down or ((off > 0.07 * size or absf(angle_difference(foot.yaw, turned)) > 0.45) and (other.step > 0.75 or off > 0.35)):
				foot.began = 0.0 if foot.down else 0.35
				foot.step = foot.began
				foot.from = foot.at
				foot.from_yaw = foot.yaw
				foot.down = false
		if foot.step < 1.0:
			foot.step = minf(1.0, foot.step + delta * 5.0 * hurry)
			var s := smoothstep(foot.began, 1.0, foot.step)
			foot.at = foot.from.lerp(goal, s)
			foot.yaw = lerp_angle(foot.from_yaw, turned, s)
			foot.air = lerpf(foot.air, sin(foot.step * PI) * minf(0.09, 0.03 + foot.from.distance_to(goal) * 0.3), minf(1.0, delta * 30.0))
			if foot.step >= 1.0:
				foot.down = true
				landed = true
		else:
			foot.air = lerpf(foot.air, 0.0, minf(1.0, delta * 30.0))
		foot.pitch = lerpf(foot.pitch, 0.0, minf(1.0, delta * 14.0))


## Where the ankle is on the stage, and how the foot lies there.
func ankle(foot: Foot, height: float) -> Transform3D:
	var lie := Basis(Vector3.UP, foot.yaw) * Basis(Vector3.RIGHT, foot.pitch)
	# It rolls over the ball of the foot, or over the heel.
	var pivot := Vector3(0, 0, BALL if foot.pitch > 0.0 else -HEEL)
	var up := Basis(Vector3.UP, foot.yaw) * pivot + lie * (Vector3(0, height, 0) - pivot)
	return Transform3D(lie, foot.at + Vector3(0, foot.air, 0) + up * size)


## Turns thigh and shin so that the ankle gets to `aim`, seen from the hip.
## Returns the two turns.
static func bend(aim: Vector3, thigh: float, shin: float) -> Array[Quaternion]:
	var reach := clampf(aim.length(), absf(thigh - shin) + 0.02, (thigh + shin) * LONGEST)
	aim = aim.normalized() * reach
	var knee := PI - acos(clampf((thigh * thigh + shin * shin - reach * reach) / (2.0 * thigh * shin), -1.0, 1.0))
	var along := thigh + shin * cos(knee)
	var back := shin * sin(knee)
	var out := asin(clampf(aim.x / along, -0.95, 0.95))
	var swing := atan2(aim.z, aim.y) - atan2(-back, -along * cos(out))
	var upper := Basis(Vector3.RIGHT, swing) * Basis(Vector3(0, 0, 1), out)
	return [upper.get_rotation_quaternion(), Quaternion(Vector3.RIGHT, knee)]


## For animals, whose legs are too short to bend: how far ahead of the hip a
## paw is, 1 to -1, and how high it is lifted, 0 to 1. `q` is 0 when it lands.
static func paw(q: float, share: float) -> Vector2:
	q = fposmod(q, 1.0)
	if q < share:
		return Vector2(1.0 - 2.0 * q / share, 0.0)
	var u := (q - share) / (1.0 - share)
	return Vector2(-1.0 + 2.0 * smoothstep(0.0, 1.0, u), sin(u * PI))
