class_name Mouse
extends Node
## Playing with the mouse alone: click a place to walk there, click a thing to
## walk up and use it, right-click to do the same on tiptoe. What you carry is
## picked up from the pockets with a click and used on whatever you click next.

const H := LevelData.FLOOR_HEIGHT
const EDGE := 26.0 # pixels along the sides that move the view
const PEEK_SPEED := 9.0
const SMALLEST := 38.0 # pixels; tiny things are easier to hit than they look

var main: Node3D
var used := false # the mouse was the last thing the player touched
var at := Vector2.INF
var over: Dictionary = {} # the thing under the pointer: {spot} or {way, up}
var choice: Dictionary = {} # and what a click on it would do
var item := "" # in hand, out of a pocket
var errand: Errand
var peek := 0.0 # how far the view has been moved aside
var goal: MeshInstance3D # where the last click sent you


func setup(owner: Node3D) -> void:
	main = owner
	goal = MeshInstance3D.new()
	goal.mesh = PlaneMesh.new()
	goal.mesh.size = Vector2(0.75, 0.6)
	goal.material_override = ShaderMaterial.new()
	goal.material_override.shader = preload("res://shaders/ring.gdshader")
	goal.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	goal.visible = false
	main.add_child(goal)


func reset() -> void:
	errand = null
	item = ""
	over = {}
	choice = {}
	peek = 0.0


## Keys and buttons take over from a click that is still being carried out.
func drop_errand() -> void:
	errand = null


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_MOUSE_EXIT:
		at = Vector2.INF


## Only notes which device is in use, so that menus see the event as well.
func _input(event: InputEvent) -> void:
	if event.device == InputEvent.DEVICE_ID_EMULATION:
		return # a finger, which has buttons of its own
	if event is InputEventMouse:
		used = true
		at = event.position
	elif event is InputEventKey or event is InputEventScreenTouch or event is InputEventJoypadButton:
		used = false


func press(event: InputEventMouseButton) -> void:
	if event.device == InputEvent.DEVICE_ID_EMULATION or not event.pressed:
		return
	at = event.position
	if event.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
		main.wide_shot = event.button_index == MOUSE_BUTTON_WHEEL_DOWN
		return
	if event.button_index not in [MOUSE_BUTTON_LEFT, MOUSE_BUTTON_RIGHT]:
		return
	if main.hud.covers(at):
		if event.button_index == MOUSE_BUTTON_LEFT:
			_press_hud()
		return
	_look()
	_send(event.button_index == MOUSE_BUTTON_RIGHT)


func _press_hud() -> void:
	var button: String = main.hud.button_at(at)
	if button == "pause":
		main._press(KEY_ESCAPE)
	elif button == "mix":
		item = ""
		main._press(KEY_C)
	elif button != "":
		var recipe: Dictionary = main.sim.craftable()
		if item == button:
			item = ""
		elif not recipe.is_empty() and item in [recipe.a, recipe.b] and button in [recipe.a, recipe.b]:
			item = ""
			main._press(KEY_C)
		else:
			item = button


func _send(sneak: bool) -> void:
	var sim: GameSim = main.sim
	var level: LevelData = main.level
	var next: Errand
	if choice.get("kind", "") == "no_use":
		main.hud.say("%s is no use there." % level.raw.items[item].name)
		return
	if over.has("way"):
		next = Errand.through(over.way, over.up)
	elif over.has("spot"):
		if sim.action.get("spot", "") == over.spot:
			return # already at it
		next = Errand.to_spot(level, over.spot, item if choice.get("kind", "") == "rig" else "")
		if choice.get("kind", "") == "rig":
			item = ""
	else:
		var place := _floor_at(at)
		if place.is_empty():
			return
		next = Errand.to_floor(level, place[0], place[1])
	next.sneak = sneak
	errand = next
	main.sfx.play("step")


## What the click asks for in this step of the day.
func input() -> Dictionary:
	if errand == null:
		return {}
	var wish := errand.input(main.sim)
	if errand.done:
		errand = null
	return wish


## Once a frame.
func refresh(delta: float) -> void:
	var playing: bool = main.mode == main.Mode.PLAY
	if item != "" and not main.sim.pockets.has(item):
		item = ""
	if playing and used:
		_look()
	else:
		over = {}
		choice = {}
	_peek(delta, playing)
	goal.visible = playing and errand != null
	if goal.visible:
		goal.position = Vector3(errand.x, errand.floor_index * H + 0.035, 0.25)
		goal.material_override.set_shader_parameter("tone", Color(0.62, 0.86, 1.0, 0.9) if errand.sneak else Color(1.0, 0.86, 0.5, 0.9))
	var shape := Input.CURSOR_ARROW
	if playing and used and at.is_finite():
		if main.hud.covers(at):
			if main.hud.button_at(at) != "":
				shape = Input.CURSOR_POINTING_HAND
		elif choice.get("kind", "") == "no_use":
			shape = Input.CURSOR_FORBIDDEN
		elif not over.is_empty():
			shape = Input.CURSOR_POINTING_HAND
	if Input.get_current_cursor_shape() != shape:
		Input.set_default_cursor_shape(shape)
	main.hud.show_in_hand(item if playing else "", at)


## The view moves while the pointer rests against a side of the window, and
## returns to you once you walk.
func _peek(delta: float, playing: bool) -> void:
	var wide: float = main.hud.play.size.x
	if playing and used and at.is_finite() and not main.wide_shot and (at.x < EDGE or at.x > wide - EDGE):
		var from: float = main.camera_middle()
		peek = clampf(from + peek + (-1.0 if at.x < EDGE else 1.0) * PEEK_SPEED * delta, main.VIEW[0], main.VIEW[1]) - from
	elif main.sim.player.moving or not playing:
		peek = lerpf(peek, 0.0, 1.0 - exp(-2.5 * delta))


# --- What is under the pointer ---------------------------------------------

func _look() -> void:
	over = {}
	choice = {}
	if not at.is_finite() or main.hud.covers(at):
		return
	var sim: GameSim = main.sim
	var best := INF
	for spot: Dictionary in main.level.raw.spots:
		var size := _hit(_outline(spot))
		if size >= best:
			continue
		var option := sim.option_at(spot.id, item)
		if option.is_empty():
			continue
		best = size
		over = {"spot": spot.id}
		choice = option
	for id: String in main.extras:
		var view: Node3D = main.extras[id]
		if not view.visible:
			continue
		var tall := 1.75 if view is CharacterView else 0.75
		var size := _hit(_box(AABB(view.position + Vector3(-0.4, 0, 0), Vector3(0.8, tall, 0.1))))
		var option := sim.option_at(id) if size < best and item == "" else {}
		if not option.is_empty():
			best = size
			over = {"spot": id}
			choice = option
	if over.is_empty():
		_look_for_way()


## How well the pointer picks a box out, less being better: small things come
## before large ones behind them, but not when only their edge is touched.
func _hit(box: Rect2) -> float:
	if not box.has_point(at):
		return INF
	var off := ((at - box.get_center()) / (box.size / 2.0)).abs()
	return box.get_area() * (0.2 + maxf(off.x, off.y))


## Where a spot is on the screen: the thing itself, or its patch of floor.
func _outline(spot: Dictionary) -> Rect2:
	var prop: MeshInstance3D = main.house._prop(spot.id)
	var box: Rect2
	if prop:
		box = _box(prop.global_transform * prop.get_aabb())
	else:
		box = _box(AABB(Vector3(spot.x - 0.5, spot.floor * H, -0.4), Vector3(1.0, 0.12, 1.1)))
	var marker: Node3D = main.house.markers[spot.id]
	if marker.visible: # the twinkle over it counts as well
		var star: Vector2 = main.camera.unproject_position(marker.position)
		if star.distance_to(at) < SMALLEST * 0.6:
			return Rect2(star - Vector2.ONE * SMALLEST / 2.0, Vector2.ONE * SMALLEST).expand(at)
	return box


func _box(space: AABB) -> Rect2:
	var box := Rect2(main.camera.unproject_position(space.get_endpoint(0)), Vector2.ZERO)
	for i in range(1, 8):
		box = box.expand(main.camera.unproject_position(space.get_endpoint(i)))
	var short := Vector2(maxf(0.0, SMALLEST - box.size.x), maxf(0.0, SMALLEST - box.size.y)) / 2.0
	return box.grow_individual(short.x, short.y, short.x, short.y)


func _look_for_way() -> void:
	var player: Actor = main.sim.player
	var place := _on_plane(HouseView.LINK_Z)
	for link: Dictionary in main.level.raw.links:
		var a := Vector2(link.a[1], link.a[0] * H)
		var b := Vector2(link.b[1], link.b[0] * H)
		if place.y < a.y + 0.15 or place.y > b.y + 0.05:
			continue # that is the floor in front of it
		var near := Geometry2D.get_closest_point_to_segment(place, a, b)
		if near.distance_to(place) > (0.55 if link.kind == "stairs" else 0.4):
			continue
		var up: bool = player.floor_index <= int(link.a[0])
		if player.link.get("id", "") == link.id: # on it already: to the end you point at
			up = near.distance_to(b) < player.pos().distance_to(b)
		if up and link.get("down_only", false):
			continue
		over = {"way": link, "up": up}
		choice = {"kind": "climb", "spot": "", "text": "%s the %s" % ["Up" if up else "Down", link.name]}
		return


## Where the line of sight through the pointer meets a plane facing you.
func _on_plane(z: float) -> Vector2:
	var from: Vector3 = main.camera.project_ray_origin(at)
	var way: Vector3 = main.camera.project_ray_normal(at)
	var hit := from + way * ((z - from.z) / way.z)
	return Vector2(hit.x, hit.y)


## The floor that was clicked and the place on it, or nothing: [floor, x].
func _floor_at(point: Vector2) -> Array:
	at = point
	var place := _on_plane(0.0)
	var top := 0
	for room: Dictionary in main.level.raw.rooms:
		top = maxi(top, int(room.floor))
	var on_floor := clampi(floori(place.y / H), 0, top)
	# Over the roof of a lower part, the floor below it is meant.
	while on_floor > 0 and main.level.room_at(on_floor, place.x).is_empty():
		on_floor -= 1
	return [on_floor, place.x]
