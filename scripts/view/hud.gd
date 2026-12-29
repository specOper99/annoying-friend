class_name Hud
extends Menus
## Everything drawn over the 3D scene while you play.

const MOODS := ["calm", "seek", "shock", "cross", "smug", "asleep"] # across assets/faces.webp
const FACE := 128
const POCKET := 0.9 # how big the leather roll is, of its picture
## What reads well on paper instead of each color.
const INKS := {CREAM: INK, PINK: RED_INK, GOLD: Color("8f4f00")}
const MEDALS := {"bronze": Color("d08c4f"), "silver": Color("c3cfd9"), "gold": GOLD}

var meter: Meter
var time_label: Label
var hearts: Array[TextureRect] = []
var lost: Array[float] = [] # for each heart, 0 to 1
var heart_row: HBoxContainer
var dial: AlarmClock
var portrait: AtlasTexture
var portrait_back: Panel
var plan: Slip # what Baz is up to
var baz_now: Label
var baz_next: Label
var visitor: Label
var pockets: Array[Dictionary] = []
var pocket_panel: Control
var touch_layout := false
var craft: Slip
var craft_key: Control
var craft_label: Label
var prompt: Slip
var prompt_label: Label
var prompt_key: Control
var prompt_at := Vector2.INF # where on the screen the thing itself is
var spoken := Rect2() # where on the screen Baz's words are
var progress: ProgressBar
var toast: Label
var toast_box: Slip
var toast_new := 0.0 # it lands a little big
var toast_left := 0.0
var pip: Slip
var pip_on_left := false
var pip_view: SubViewport
var pip_title: Label
var pip_points: Label
var pip_plan: Label # what he does next, for the periscope
var hidden_shade: ColorRect
var vignette: ColorRect # darker corners, under everything else
var coach: Slip # the tutorial's next step
var coach_label: Label
var coach_count: Label
var mouse := false # the mouse is in use
var pointed: Dictionary = {} # what a click would do
var clock_panel: Control
var baz_panel: Control
var in_hand: TextureRect # an item on its way from pocket to prank
var held_item := ""


func setup(all_levels: Array, all_packs: Dictionary) -> void:
	levels = all_levels
	packs = all_packs
	level = levels[0]
	icons = JSON.parse_string(FileAccess.get_file_as_string("res://data/icons.json"))
	icon_sheet = load("res://assets/icons.webp")
	vignette = ColorRect.new()
	vignette.set_anchors_preset(Control.PRESET_FULL_RECT)
	vignette.mouse_filter = Control.MOUSE_FILTER_IGNORE
	vignette.material = ShaderMaterial.new()
	vignette.material.shader = preload("res://shaders/vignette.gdshader")
	add_child(vignette)
	play = _full()
	hidden_shade = ColorRect.new()
	hidden_shade.color = Color(0.08, 0.04, 0.02, 0.0)
	hidden_shade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hidden_shade.set_anchors_preset(Control.PRESET_FULL_RECT)
	play.add_child(hidden_shade)
	_build_annoyance()
	_build_clock()
	_build_baz()
	_build_pockets()
	_build_prompt()
	_build_pip()
	_build_coach()
	touch = TouchPad.new()
	play.add_child(touch)
	in_hand = TextureRect.new()
	in_hand.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	in_hand.size = Vector2(46, 46)
	in_hand.mouse_filter = Control.MOUSE_FILTER_IGNORE
	in_hand.visible = false
	play.add_child(in_hand)
	# Clicks go through to the game, which asks covers() and button_at().
	for part: Control in play.find_children("*", "Control", true, false):
		part.mouse_filter = Control.MOUSE_FILTER_IGNORE
	menu = _full()
	menu.mouse_filter = Control.MOUSE_FILTER_IGNORE


func use_level(level_data: LevelData) -> void:
	level = level_data
	meter.marks = level.raw.medals
	meter.top = _scale_max()
	_count_hearts()


func _full() -> Control:
	var c := Control.new()
	c.set_anchors_preset(Control.PRESET_FULL_RECT)
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(c)
	return c


func _place(what: Control, preset: Control.LayoutPreset, offset: Vector2) -> void:
	play.add_child(what)
	what.set_anchors_and_offsets_preset(preset, Control.PRESET_MODE_KEEP_SIZE)
	what.position += offset


func _build_annoyance() -> void:
	meter = Meter.new()
	_place(meter, Control.PRESET_CENTER_TOP, Vector2(0, 2))


func _scale_max() -> float:
	return level.raw.medals.gold * 1.04


func _build_clock() -> void:
	clock_panel = Control.new()
	clock_panel.size = Vector2(222, 104)
	_place(clock_panel, Control.PRESET_TOP_LEFT, Vector2(8, 4))
	var card := Slip.new("slip", Vector2(14, 5))
	clock_panel.add_child(card)
	card.position = Vector2(76, 22)
	card.rotation = 0.015
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 0)
	card.add_child(box)
	var line := HBoxContainer.new()
	line.add_theme_constant_override("separation", 0)
	box.add_child(line)
	_gap(line, 26.0) # the clock lies on this end
	time_label = Stationery.text(line, "0:00", 26, INK, "loud")
	time_label.custom_minimum_size.x = 78
	heart_row = HBoxContainer.new()
	heart_row.add_theme_constant_override("separation", 4)
	box.add_child(heart_row)
	_gap(heart_row, 22.0)
	_count_hearts()
	dial = AlarmClock.new()
	clock_panel.add_child(dial)


## As many as the level gives, which is not the same everywhere.
func _count_hearts() -> void:
	while hearts.size() > int(level.raw.lives):
		hearts.pop_back().free()
	while hearts.size() < int(level.raw.lives):
		var heart := Stationery.picture(heart_row, "heart")
		heart.custom_minimum_size = Vector2(22, 22)
		heart.pivot_offset = Vector2(11, 11)
		hearts.append(heart)
	lost.resize(hearts.size())


func _gap(parent: Control, wide: float) -> void:
	var gap := Control.new()
	gap.custom_minimum_size.x = wide
	parent.add_child(gap)


func _build_baz() -> void:
	baz_panel = Control.new()
	baz_panel.size = Vector2(280, 104)
	_place(baz_panel, Control.PRESET_TOP_RIGHT, Vector2(-10, 4))
	plan = Slip.new("memo", Vector2(14, 7))
	baz_panel.add_child(plan)
	plan.rotation = -0.012
	var line := HBoxContainer.new()
	line.add_theme_constant_override("separation", 0)
	plan.add_child(line)
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", -4)
	box.alignment = BoxContainer.ALIGNMENT_CENTER
	box.custom_minimum_size = Vector2(150, 66)
	line.add_child(box)
	_gap(line, 42.0) # the portrait lies on this end
	baz_now = Stationery.text(box, "Baz", 22, INK)
	baz_next = Stationery.text(box, "Next", 18, FADED)
	visitor = Stationery.text(box, "", 18, RED_INK)
	portrait_back = Panel.new()
	portrait_back.size = Vector2(74, 74)
	portrait_back.clip_children = CanvasItem.CLIP_CHILDREN_AND_DRAW
	var round := StyleBoxFlat.new()
	round.set_corner_radius_all(37)
	portrait_back.add_theme_stylebox_override("panel", round)
	baz_panel.add_child(portrait_back)
	portrait = AtlasTexture.new()
	portrait.atlas = load("res://assets/faces.webp")
	var face := TextureRect.new()
	face.texture = portrait
	face.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	face.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	portrait_back.add_child(face)
	var frame := Stationery.picture(portrait_back.get_parent(), "frame", Vector2.ZERO)
	frame.size = Vector2(108, 108)
	frame.name = "Frame"


func _build_pockets() -> void:
	pocket_panel = Control.new()
	pocket_panel.size = Vector2(470, 120) * POCKET
	_place(pocket_panel, Control.PRESET_BOTTOM_LEFT, Vector2(8, -2))
	Stationery.picture(pocket_panel, "pockets", Vector2.ZERO, POCKET)
	for i in GameSim.POCKETS:
		var slot := Panel.new()
		slot.size = Vector2(60, 62)
		slot.position = Vector2(60 + 70 * i, 61) * POCKET - slot.size / 2.0
		pocket_panel.add_child(slot)
		var shade := _item(slot, Color(0.12, 0.04, 0.05, 0.38), Vector2(3, 4))
		var picture := _item(slot, Color.WHITE, Vector2.ZERO)
		var count := Stationery.text(slot, "", 15, RED_INK, "loud")
		count.size = Vector2(24, 24)
		count.position = Vector2(40, 40)
		count.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		count.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		var sticker := StyleBoxFlat.new()
		sticker.bg_color = Color("fff3d6")
		sticker.set_corner_radius_all(12)
		sticker.shadow_color = Color(Stationery.SHADOW, 0.4)
		sticker.shadow_size = 2
		sticker.shadow_offset = Vector2(0, 1)
		count.add_theme_stylebox_override("normal", sticker)
		pockets.append({"slot": slot, "picture": picture, "shade": shade, "count": count, "item": "", "had": 0})
	craft = Slip.new("memo", Vector2(12, 3))
	play.add_child(craft)
	craft.rotation = -0.015
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 9)
	craft.add_child(row)
	craft_key = Stationery.key(row, "C", 36.0)
	craft_label = Stationery.text(row, "", 21, INK)
	craft.visible = false


func _item(slot: Control, tint: Color, aside: Vector2) -> TextureRect:
	var one := TextureRect.new()
	one.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	one.size = Vector2(56, 56)
	one.position = Vector2(2, 3) + aside
	one.pivot_offset = one.size / 2.0
	one.modulate = tint
	slot.add_child(one)
	return one


func _build_prompt() -> void:
	prompt = Slip.new("slip", Vector2(13, 5))
	play.add_child(prompt)
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 3)
	prompt.add_child(box)
	var row := HBoxContainer.new()
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("separation", 9)
	box.add_child(row)
	prompt_key = Stationery.key(row, "E", 38.0)
	prompt_label = Stationery.text(row, "", 23, INK)
	progress = ProgressBar.new()
	progress.show_percentage = false
	progress.max_value = 1.0
	progress.custom_minimum_size = Vector2(170, 10)
	for part: Array in [["background", Color(INK, 0.16)], ["fill", PINK]]:
		var bar := StyleBoxFlat.new()
		bar.bg_color = part[1]
		bar.set_corner_radius_all(5)
		progress.add_theme_stylebox_override(part[0], bar)
	box.add_child(progress)
	toast_box = Slip.new("slip", Vector2(22, 9))
	play.add_child(toast_box)
	toast = Stationery.text(toast_box, "", 24, INK)
	toast.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	toast.add_theme_constant_override("line_spacing", -3)


## An instant photograph of what he is up to.
func _build_pip() -> void:
	pip = Slip.new("slip", Vector2(12, 12))
	play.add_child(pip)
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 0)
	pip.add_child(box)
	var holder := SubViewportContainer.new()
	box.add_child(holder)
	pip_view = SubViewport.new()
	pip_view.size = Vector2i(300, 210)
	pip_view.msaa_3d = Viewport.MSAA_2X
	pip_view.render_target_update_mode = SubViewport.UPDATE_DISABLED
	holder.add_child(pip_view)
	pip_title = Stationery.text(box, "", 26, INK)
	pip_points = Stationery.text(box, "", 25, RED_INK, "loud")
	pip_plan = Stationery.text(box, "", 20, FADED)
	pip_plan.add_theme_constant_override("line_spacing", -4)
	for l: Label in [pip_title, pip_points, pip_plan]:
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	pip.stick("tape", Vector2(104, -30), 1.15)
	pip.visible = false


func _build_coach() -> void:
	coach = Slip.new("memo", Vector2(18, 11))
	play.add_child(coach)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 14)
	coach.add_child(row)
	coach_count = Stationery.text(row, "", 20, RED_INK, "loud")
	coach_label = Stationery.text(row, "", 26, INK)
	coach.stick("tack", Vector2(-24, -32), 0.8)
	coach.visible = false


## Shows the tutorial's next step, or nothing outside it.
func show_coach(lesson: Lesson) -> void:
	coach.visible = lesson != null and not lesson.sim.finished
	if not coach.visible:
		return
	coach_label.text = lesson.text(touch.active, mouse)
	coach_count.text = "%d/%d" % [Lesson.STEPS.find(lesson.step()) + 1, Lesson.STEPS.size()]
	coach.reset_size()
	# Always on the other floor, so that it never covers you.
	var upstairs := lesson.sim.player.pos().y > LevelData.FLOOR_HEIGHT * 0.5
	coach.position = Vector2((play.size.x - coach.size.x) / 2.0, 440.0 if upstairs else 122.0)
	_step_aside(coach)
	time_label.text = "Relax"
	time_label.add_theme_color_override("font_color", INK)
	toast_box.visible = toast_box.visible and not touch_layout # no room for both


func show_pip(title: String, points: String, on_left := false) -> void:
	pip_title.text = title
	pip_points.text = points
	pip_points.visible = points != ""
	pip_plan.visible = points == ""
	pip.reset_size()
	if not pip.visible:
		pip.rotation = 0.022 if on_left else -0.022
		Stationery.land(pip, 0.06)
	pip_on_left = on_left
	pip.visible = true
	pip_view.render_target_update_mode = SubViewport.UPDATE_ALWAYS


func hide_pip() -> void:
	pip.visible = false
	pip_view.render_target_update_mode = SubViewport.UPDATE_DISABLED


func say(text: String, color := CREAM, seconds := 2.4) -> void:
	# Long ones wrap, short ones get a box of their own length.
	var wide := toast.get_theme_font("font").get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, 24).x
	var most := 540.0 if touch_layout else 700.0
	toast.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART if wide > most else TextServer.AUTOWRAP_OFF
	toast.custom_minimum_size.x = most if wide > most else 0.0
	if text != toast.text or toast_left <= 0.0:
		toast_new = 1.0
	toast.text = text
	toast.add_theme_color_override("font_color", INKS.get(color, color.darkened(0.6)))
	toast_left = seconds


## Thumbs cover the bottom corners, so what sits there moves to the middle. And
## a phone is small, so the panels along the top grow.
func _use_touch_layout() -> void:
	touch_layout = true
	pocket_panel.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM, Control.PRESET_MODE_KEEP_SIZE)
	pocket_panel.position.y -= 2.0
	for panel: Control in [clock_panel, meter, baz_panel]:
		panel.pivot_offset = Vector2(panel.size.x * panel.anchor_left, 0)
		panel.scale = Vector2.ONE * 1.12


func refresh(sim: GameSim, delta: float) -> void:
	if touch.active and not touch_layout:
		_use_touch_layout()
	toast_left = maxf(0.0, toast_left - delta)
	toast_box.visible = toast_left > 0.0
	toast_box.modulate.a = minf(1.0, toast_left * 3.0)
	toast_box.reset_size()
	toast_new = maxf(0.0, toast_new - delta * 5.0)
	toast_box.pivot_offset = toast_box.size / 2.0
	toast_box.scale = Vector2.ONE * (1.0 + 0.12 * toast_new * toast_new)
	pip.reset_size()
	pip.position = Vector2(22.0 if pip_on_left else play.size.x - pip.size.x - 22.0, 128.0)
	var middle := (play.size.x - toast_box.size.x) / 2.0
	# On a phone it goes to whichever end the prompt is not at.
	var high := 128.0 if prompt.position.y > 200.0 or not prompt.visible else (craft if craft.visible else pocket_panel).position.y - toast_box.size.y - 10.0
	toast_box.position = Vector2(middle, high) if touch_layout else Vector2(maxf(middle, pocket_panel.position.x + pocket_panel.size.x + 14.0), play.size.y - 24.0 - toast_box.size.y)
	var late := sim.time_left < 30.0
	time_label.text = "%d:%02d" % [int(sim.time_left) / 60, int(sim.time_left) % 60]
	time_label.add_theme_color_override("font_color", RED_INK if late else INK)
	dial.follow(sim.time_left / float(level.raw.time_limit), late and not sim.finished, delta)
	_show_hearts(sim.lives, delta)
	var words := ""
	if sim.fuming > 0.0:
		words = "Fuming! Next prank scores x%s" % str(minf(GameSim.MAX_MULTIPLIER, 1.0 + 0.5 * sim.chain))
	elif not sim.wary.is_empty():
		words = "Wary of: " + ", ".join(sim.wary.keys())
	meter.follow(sim.score, sim.fuming / sim.nerve("fume"), words, delta)
	baz_now.text = "Baz: " + _baz_status(sim)
	baz_next.text = "Next: " + sim.next_label()
	visitor.text = _visitor_status(sim)
	visitor.visible = visitor.text != ""
	plan.reset_size()
	var frame: Control = baz_panel.get_node("Frame")
	frame.position = Vector2(baz_panel.size.x - frame.size.x, 0)
	portrait_back.position = frame.position + frame.size * Vector2(0.5, 0.482) - portrait_back.size / 2.0
	plan.position = Vector2(frame.position.x + 48.0 - plan.size.x, 52.0 - plan.size.y / 2.0)
	_show_portrait(sim, delta)
	_show_pockets(sim, delta)
	var recipe := sim.craftable()
	craft.visible = not recipe.is_empty()
	if craft.visible:
		Stationery.rename_key(craft_key, "Mix" if touch.active else "Click" if mouse else "C")
		craft_label.text = "Mix into: " + level.raw.items[recipe.result].name
		craft.reset_size()
		craft.position = pocket_panel.position + Vector2(14.0, 6.0 - craft.size.y)
	_refresh_prompt(sim)
	hidden_shade.color.a = lerpf(hidden_shade.color.a, 0.35 if sim.hidden_in != "" else 0.0, minf(1.0, delta * 8.0))


## A lost one swells and fades.
func _show_hearts(lives: int, delta: float) -> void:
	for i in hearts.size():
		lost[i] = 0.0 if i < lives else minf(1.0, lost[i] + delta * 2.0)
		hearts[i].modulate = Color.WHITE.lerp(Color(0.3, 0.18, 0.18, 0.28), lost[i])
		hearts[i].scale = Vector2.ONE * (1.0 - 0.15 * lost[i] + 0.9 * sin(lost[i] * PI))


## Whether a panel is in the way of the house here.
func covers(point: Vector2) -> bool:
	var boxes: Array = [clock_panel, plan, portrait_back, pocket_panel, meter, coach, pip, craft]
	return boxes.any(func(box: Control) -> bool: return box.is_visible_in_tree() and box.get_global_rect().has_point(point))


## What a click on a panel is for: "pause", "mix", an item, or "".
func button_at(point: Vector2) -> String:
	if clock_panel.get_global_rect().has_point(point):
		return "pause"
	if craft.is_visible_in_tree() and craft.get_global_rect().has_point(point):
		return "mix"
	for pocket in pockets:
		if pocket.item != "" and pocket.slot.get_global_rect().has_point(point):
			return pocket.item
	return ""


func show_in_hand(item: String, at: Vector2) -> void:
	if item != held_item and item != "":
		in_hand.texture = icon(item)
	held_item = item
	in_hand.visible = item != "" and at.is_finite()
	if in_hand.visible:
		in_hand.position = at + Vector2(12, 10)


## The colour behind him says how much trouble you are in.
func _show_portrait(sim: GameSim, delta: float) -> void:
	var mood := "calm"
	var back := Color("5d8f8b")
	match sim.state:
		GameSim.Baz.NOTICE, GameSim.Baz.CHASE:
			mood = "cross"
			back = Color("c23a24")
		GameSim.Baz.SEARCH, GameSim.Baz.SUSPICIOUS, GameSim.Baz.CHECK:
			mood = "seek"
			back = Color("e0a038")
		GameSim.Baz.REACT, GameSim.Baz.THROWN:
			mood = "shock"
		GameSim.Baz.GLOAT:
			mood = "smug"
		_:
			if sim.state == GameSim.Baz.USE and sim._task_flag("blind"):
				mood = "asleep"
			elif sim.fuming > 0.0:
				mood = "cross"
				back = Color("d2662f")
	portrait.region = Rect2(MOODS.find(mood) * FACE, LOOKS.find(level.raw.get("cast", {}).get("baz", "baz")) * FACE, FACE, FACE)
	var paint: StyleBoxFlat = portrait_back.get_theme_stylebox("panel")
	paint.bg_color = paint.bg_color.lerp(back, minf(1.0, delta * 8.0))


func _show_pockets(sim: GameSim, delta: float) -> void:
	var ids := sim.pockets.keys()
	var wanted: String = held_item if held_item != "" else (pointed if not pointed.is_empty() else sim.available_action()).get("item", "")
	for i in pockets.size():
		var pocket := pockets[i]
		var item: String = ids[i] if i < ids.size() else ""
		var had: int = sim.pockets.get(item, 0)
		pocket.picture.visible = item != ""
		if item != pocket.item and item != "":
			pocket.picture.texture = icon(item)
			pocket.shade.texture = pocket.picture.texture
		if item != "" and (item != pocket.item or had > pocket.had):
			pocket.picture.scale = Vector2.ONE * 1.45 # hops in
		pocket.item = item
		pocket.had = had
		pocket.picture.scale = pocket.picture.scale.lerp(Vector2.ONE, minf(1.0, delta * 9.0))
		pocket.shade.visible = item != ""
		pocket.shade.scale = pocket.picture.scale
		pocket.count.text = str(had)
		pocket.count.visible = had > 1
		var used := item != "" and item == wanted
		var glow := StyleBoxFlat.new()
		glow.bg_color = Color(1.0, 0.86, 0.45, 0.45 if used else 0.0)
		glow.border_color = Color("ffcf5a") if used else Color.TRANSPARENT
		glow.set_border_width_all(3)
		glow.set_corner_radius_all(11)
		glow.shadow_color = Color(1.0, 0.75, 0.25, 0.5 if used else 0.0)
		glow.shadow_size = 7
		pocket.slot.add_theme_stylebox_override("panel", glow)


## Right above the thing it is about, but never off the screen or behind the
## panels along the top.
func _place_prompt() -> void:
	prompt.reset_size()
	var at := prompt_at if prompt_at.is_finite() else play.size * Vector2(0.5, 0.8)
	at -= Vector2(prompt.size.x / 2.0, prompt.size.y + 6.0)
	var low := play.size.y - (170.0 if touch_layout else 116.0) - prompt.size.y
	prompt.position = Vector2(clampf(at.x, 16.0, play.size.x - prompt.size.x - 16.0), clampf(at.y, 122.0, low)).round()
	_step_aside(prompt)
	# Make way for the close-up of a prank
	if pip.visible and Rect2(prompt.position, prompt.size).intersects(pip.get_rect().grow(10.0)):
		var on_right := pip.get_rect().get_center().x > play.size.x / 2.0
		prompt.position.x = pip.position.x - prompt.size.x - 12.0 if on_right else pip.get_rect().end.x + 12.0


## Leaves Baz's words free: to the side that is nearer, if there is room.
func _step_aside(what: Control) -> void:
	if not what.get_rect().grow(4.0).intersects(spoken):
		return
	var to_left := spoken.position.x - what.size.x - 12.0
	var to_right := spoken.end.x + 12.0
	var x := to_left if what.position.x - to_left < to_right - what.position.x else to_right
	if x < 16.0:
		x = to_right
	elif x + what.size.x > play.size.x - 16.0:
		x = to_left
	what.position.x = maxf(16.0, x)


func _refresh_prompt(sim: GameSim) -> void:
	progress.visible = not sim.action.is_empty()
	if progress.visible:
		progress.value = 1.0 - sim.action.left / sim.action.total
		prompt.visible = true
		prompt_key.visible = false
		prompt_label.text = {"search": "Searching...", "rig": "Rigging...", "unrig": "Taking it back...", "wedge": "Wedging...", "startle": "Boo!", "distract": "Setting up...", "snuff": "Puffing...", "crank": "All the way up...", "pull": "Pulling...", "call": "Rattling the peanuts..."}.get(sim.action.kind, "")
		_place_prompt()
		return
	var option := sim.available_action() if pointed.is_empty() else pointed
	var up := not sim.link_here(1).is_empty()
	var down := not sim.link_here(-1).is_empty()
	if pointed.is_empty() and (up or down) and option.get("kind", "hint") == "hint" and sim.hidden_in == "":
		var way: Dictionary = sim.link_here(1 if up else -1)
		option = {"kind": "climb", "text": "%s the %s" % ["Up" if up else "Down", way.name]}
		if up and down:
			option.text = "Up to your hideout, down to the kitchen"
	prompt.visible = not option.is_empty()
	if option.is_empty():
		return
	prompt_key.visible = option.kind not in ["hint", "no_use"]
	Stationery.rename_key(prompt_key, "Act" if touch.active else "Click" if not pointed.is_empty() else "E")
	if option.kind == "climb" and pointed.is_empty():
		prompt_key.visible = up != down
		Stationery.rename_key(prompt_key, ("Up" if up else "Down") if touch.active else "W" if up else "S")
	prompt_label.text = option.text
	var quiet: bool = option.kind in ["hint", "no_use"]
	prompt_label.add_theme_font_size_override("font_size", 19 if quiet else 23)
	prompt_label.add_theme_color_override("font_color", FADED if quiet else INK)
	_place_prompt()


func _visitor_status(sim: GameSim) -> String:
	for who in sim.bystanders:
		if who.data.has("arrives") and who.present():
			return who.data.name + " " + ("is leaving" if who.leaving else str(who.data.get("busy", "is inspecting")))
	var next := sim.next_visit()
	return "" if next.is_empty() else "%s in %d:%02d" % [next.name, int(next.left) / 60, int(next.left) % 60]


func _baz_status(sim: GameSim) -> String:
	match sim.state:
		GameSim.Baz.NOTICE, GameSim.Baz.CHASE:
			return "chasing you!"
		GameSim.Baz.SEARCH:
			return "looking for you"
		GameSim.Baz.SUSPICIOUS:
			return "heard something"
		GameSim.Baz.CHECK:
			return "smells a trick"
		GameSim.Baz.REACT, GameSim.Baz.THROWN:
			return "having a moment"
		GameSim.Baz.GLOAT:
			return "feeling smug"
		GameSim.Baz.CHAT:
			return "being polite"
		GameSim.Baz.WALK:
			return "off to " + sim.task.label if sim.detour.is_empty() else sim.task.label
	return sim.task.label

