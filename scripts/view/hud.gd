class_name Hud
extends CanvasLayer
## Everything drawn over the 3D scene.

signal start_pressed
signal resume_pressed
signal restart_pressed
signal continue_pressed
signal book_pressed
signal title_pressed
signal highlights_pressed
signal lesson_pressed
signal skip_pressed
signal level_picked(id: String)

const INK := Color("2b1a10")
const CREAM := Color("fbeed3")
const PINK := Color("e2553a")
const GOLD := Color("f2b544")
const PAPER := Color("f3e2bf")
const BRASS := Color("b98a45")
const GLASS := Color(0.09, 0.055, 0.06, 0.8)
const EDGE := Color(1.0, 0.84, 0.6, 0.26)
const MOODS := ["calm", "seek", "shock", "cross", "smug", "asleep"] # across assets/faces.webp
const LOOKS := ["baz", "beachbaz", "campbaz", "gymbaz", "railbaz"] # down it
const FACE := 96
const MEDALS := {"bronze": Color("d08c4f"), "silver": Color("c3cfd9"), "gold": GOLD}

var levels: Array = [] # every LevelData there is
var level: LevelData
var packs: Dictionary = {} # level id -> LevelPack
var cards: Dictionary = {} # level id -> its button on the title screen
var on_title := false
var play: Control
var menu: Control
var meter: Meter
var fume_label: Label
var time_label: Label
var hearts: Array[Glyph] = []
var dial: Glyph
var portrait: AtlasTexture
var portrait_ring: Panel
var icons: Dictionary = {} # what data/icons.json says
var icon_sheet: Texture2D
var baz_now: Label
var baz_next: Label
var visitor: Label
var pockets: Array[Dictionary] = []
var pocket_panel: PanelContainer
var touch_layout := false
var craft_label: Label
var prompt: PanelContainer
var prompt_label: Label
var prompt_key: Label
var prompt_at := Vector2.INF # where on the screen the thing itself is
var progress: ProgressBar
var toast: Label
var toast_box: PanelContainer
var toast_left := 0.0
var pip: PanelContainer
var pip_view: SubViewport
var pip_title: Label
var pip_points: Label
var pip_plan: Label # what he does next, for the periscope
var hidden_shade: ColorRect
var vignette: ColorRect # darker corners, under everything else
var coach: PanelContainer # the tutorial's next step
var coach_label: Label
var coach_count: Label
var caption: Label # the prank on screen, in the highlights
var caption_points: Label
var subtitle: Label # what Baz is saying
var curtain: ColorRect # closed between two scenes
var touch: TouchPad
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


func _full() -> Control:
	var c := Control.new()
	c.set_anchors_preset(Control.PRESET_FULL_RECT)
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(c)
	return c


func _style(color: Color, radius := 16, pad := 14, border := Color.TRANSPARENT) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = color
	s.set_corner_radius_all(radius)
	s.set_content_margin_all(pad)
	if border.a > 0.0:
		s.border_color = border
		s.set_border_width_all(4)
	return s


## Smoked glass with a thin warm edge: it stays out of the picture's way.
func _board(radius := 14, pad := 10) -> StyleBoxFlat:
	var s := _style(GLASS, radius, pad, EDGE)
	s.set_border_width_all(1)
	s.shadow_color = Color(0, 0, 0, 0.28)
	s.shadow_size = 8
	s.shadow_offset = Vector2(0, 3)
	return s


func icon(item: String) -> AtlasTexture:
	var name: String = icons.swaps.get(level.raw.id + "/" + item, item)
	var i: int = icons.order.find(name)
	var one := AtlasTexture.new()
	one.atlas = icon_sheet
	one.region = Rect2(i % int(icons.columns) * icons.size, i / int(icons.columns) * icons.size, icons.size, icons.size)
	return one


func _panel(parent: Control, preset: Control.LayoutPreset, offset: Vector2) -> PanelContainer:
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", _board())
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	parent.add_child(p)
	p.set_anchors_and_offsets_preset(preset)
	p.grow_horizontal = [Control.GROW_DIRECTION_END, Control.GROW_DIRECTION_BOTH, Control.GROW_DIRECTION_BEGIN][int(p.anchor_left * 2)]
	p.grow_vertical = Control.GROW_DIRECTION_BEGIN if p.anchor_top == 1.0 else Control.GROW_DIRECTION_END
	p.position += offset
	return p


func _label(parent: Node, text: String, size := 20, color := CREAM) -> Label:
	var l := Label.new()
	l.text = text
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", color)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	parent.add_child(l)
	return l


func _build_annoyance() -> void:
	var box := VBoxContainer.new()
	var p := _panel(play, Control.PRESET_CENTER_TOP, Vector2(0, 12))
	p.add_child(box)
	box.add_theme_constant_override("separation", 1)
	meter = Meter.new()
	box.add_child(meter)
	fume_label = _label(box, " ", 14, GOLD)
	fume_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER


func _scale_max() -> float:
	return level.raw.medals.gold * 1.04


func _build_clock() -> void:
	var row := HBoxContainer.new()
	clock_panel = _panel(play, Control.PRESET_TOP_LEFT, Vector2(16, 12))
	clock_panel.add_child(row)
	row.add_theme_constant_override("separation", 11)
	dial = Glyph.new("clock", 46)
	row.add_child(dial)
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 1)
	row.add_child(box)
	time_label = _label(box, "0:00", 26)
	time_label.custom_minimum_size.x = 68
	var lives := HBoxContainer.new()
	lives.add_theme_constant_override("separation", 5)
	box.add_child(lives)
	for i in int(level.raw.lives):
		var heart := Glyph.new("heart", 17)
		lives.add_child(heart)
		hearts.append(heart)


func _build_baz() -> void:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 12)
	baz_panel = _panel(play, Control.PRESET_TOP_RIGHT, Vector2(-16, 12))
	baz_panel.add_child(row)
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", -1)
	box.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_child(box)
	baz_now = _label(box, "Baz", 18)
	baz_next = _label(box, "Next", 14, Color(CREAM, 0.7))
	visitor = _label(box, "", 14, GOLD)
	for l: Label in [baz_now, baz_next, visitor]:
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	portrait_ring = Panel.new()
	portrait_ring.custom_minimum_size = Vector2(62, 62)
	portrait_ring.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	portrait_ring.clip_children = CanvasItem.CLIP_CHILDREN_AND_DRAW
	row.add_child(portrait_ring)
	portrait = AtlasTexture.new()
	portrait.atlas = load("res://assets/faces.webp")
	var face := TextureRect.new()
	face.texture = portrait
	face.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	face.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 3)
	face.mouse_filter = Control.MOUSE_FILTER_IGNORE
	portrait_ring.add_child(face)


func _build_pockets() -> void:
	var box := VBoxContainer.new()
	pocket_panel = _panel(play, Control.PRESET_BOTTOM_LEFT, Vector2(14, -10))
	pocket_panel.add_child(box)
	var row := HBoxContainer.new()
	box.add_child(row)
	row.add_theme_constant_override("separation", 6)
	for i in GameSim.POCKETS:
		var slot := Panel.new()
		slot.custom_minimum_size = Vector2(60, 60)
		row.add_child(slot)
		var picture := TextureRect.new()
		picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		picture.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 3)
		picture.mouse_filter = Control.MOUSE_FILTER_IGNORE
		picture.pivot_offset = Vector2(27, 27)
		slot.add_child(picture)
		var count := _label(slot, "", 16)
		count.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		count.offset_right = -6
		count.offset_bottom = -1
		count.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		count.vertical_alignment = VERTICAL_ALIGNMENT_BOTTOM
		count.add_theme_color_override("font_outline_color", INK)
		count.add_theme_constant_override("outline_size", 7)
		pockets.append({"slot": slot, "picture": picture, "count": count, "item": "", "had": 0})
	craft_label = _label(box, "", 17, GOLD)
	craft_label.visible = false


func _build_prompt() -> void:
	prompt = _panel(play, Control.PRESET_TOP_LEFT, Vector2.ZERO)
	prompt.add_theme_stylebox_override("panel", _board(13, 8))
	var box := VBoxContainer.new()
	prompt.add_child(box)
	var row := HBoxContainer.new()
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("separation", 12)
	box.add_child(row)
	prompt_key = _label(row, " E ", 19, INK)
	prompt_key.add_theme_stylebox_override("normal", _key_cap(GOLD, 8, 3))
	prompt_label = _label(row, "", 19)
	progress = ProgressBar.new()
	progress.show_percentage = false
	progress.max_value = 1.0
	progress.custom_minimum_size = Vector2(170, 8)
	progress.add_theme_stylebox_override("background", _style(Color(1, 1, 1, 0.15), 6, 0))
	progress.add_theme_stylebox_override("fill", _style(GOLD, 6, 0))
	box.add_child(progress)
	toast_box = PanelContainer.new()
	toast_box.add_theme_stylebox_override("panel", _style(Color(GLASS, 0.72), 18, 9))
	toast_box.get_theme_stylebox("panel").content_margin_left = 22
	toast_box.get_theme_stylebox("panel").content_margin_right = 22
	toast_box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	play.add_child(toast_box)
	toast = _label(toast_box, "", 21, CREAM)
	toast.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER


## A key you can press, with a darker lower edge.
func _key_cap(color: Color, radius: int, pad: int) -> StyleBoxFlat:
	var s := _style(color, radius, pad)
	s.border_color = color.darkened(0.3)
	s.border_width_bottom = 3
	return s


func _build_pip() -> void:
	pip = _panel(play, Control.PRESET_TOP_RIGHT, Vector2(-16, 108))
	pip.add_theme_stylebox_override("panel", _style(PAPER, 10, 9))
	var box := VBoxContainer.new()
	pip.add_child(box)
	var holder := SubViewportContainer.new()
	holder.mouse_filter = Control.MOUSE_FILTER_IGNORE
	box.add_child(holder)
	pip_view = SubViewport.new()
	pip_view.size = Vector2i(300, 210)
	pip_view.msaa_3d = Viewport.MSAA_2X
	pip_view.render_target_update_mode = SubViewport.UPDATE_DISABLED
	holder.add_child(pip_view)
	pip_title = _label(box, "", 20, INK)
	pip_points = _label(box, "", 22, PINK)
	pip_plan = _label(box, "", 16, INK)
	for l: Label in [pip_title, pip_points, pip_plan]:
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	pip.visible = false


func _build_coach() -> void:
	coach = _panel(play, Control.PRESET_CENTER_TOP, Vector2(0, 116))
	coach.add_theme_stylebox_override("panel", _style(PAPER, 14, 14))
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 16)
	coach.add_child(row)
	coach_count = _label(row, "", 20, PINK)
	coach_label = _label(row, "", 22, INK)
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
	coach.position = Vector2((play.size.x - coach.size.x) / 2.0, 440.0 if upstairs else 116.0)
	time_label.text = "No rush"
	time_label.add_theme_color_override("font_color", CREAM)
	toast_box.visible = toast_box.visible and not touch_layout # no room for both


func show_pip(title: String, points: String, on_left := false) -> void:
	pip.set_anchors_and_offsets_preset(Control.PRESET_TOP_LEFT if on_left else Control.PRESET_TOP_RIGHT)
	pip.grow_horizontal = Control.GROW_DIRECTION_END if on_left else Control.GROW_DIRECTION_BEGIN
	pip.position += Vector2(16 if on_left else -16, 108)
	pip_title.text = title
	pip_points.text = points
	pip_points.visible = points != ""
	pip_plan.visible = points == ""
	pip.visible = true
	pip_view.render_target_update_mode = SubViewport.UPDATE_ALWAYS


func hide_pip() -> void:
	pip.visible = false
	pip_view.render_target_update_mode = SubViewport.UPDATE_DISABLED


func say(text: String, color := CREAM, seconds := 2.4) -> void:
	# Long ones wrap, short ones get a box of their own length.
	var wide := toast.get_theme_font("font").get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, 21).x
	var most := 540.0 if touch_layout else 700.0
	toast.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART if wide > most else TextServer.AUTOWRAP_OFF
	toast.custom_minimum_size.x = most if wide > most else 0.0
	toast.text = text
	toast.add_theme_color_override("font_color", color)
	toast_left = seconds


## Thumbs cover the bottom corners, so what sits there moves to the middle.
func _use_touch_layout() -> void:
	touch_layout = true
	pocket_panel.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	pocket_panel.grow_horizontal = Control.GROW_DIRECTION_BOTH
	pocket_panel.grow_vertical = Control.GROW_DIRECTION_BEGIN
	pocket_panel.position.y -= 12


func refresh(sim: GameSim, delta: float) -> void:
	if touch.active and not touch_layout:
		_use_touch_layout()
	toast_left = maxf(0.0, toast_left - delta)
	toast_box.visible = toast_left > 0.0
	toast_box.modulate.a = minf(1.0, toast_left * 3.0)
	toast_box.reset_size()
	var middle := (play.size.x - toast_box.size.x) / 2.0
	# On a phone it goes to whichever end the prompt is not at.
	var high := 112.0 if prompt.position.y > 190.0 or not prompt.visible else pocket_panel.position.y - toast_box.size.y - 10.0
	toast_box.position = Vector2(middle, high) if touch_layout else Vector2(maxf(middle, pocket_panel.position.x + pocket_panel.size.x + 16.0), play.size.y - 26.0 - toast_box.size.y)
	time_label.text = "%d:%02d" % [int(sim.time_left) / 60, int(sim.time_left) % 60]
	time_label.add_theme_color_override("font_color", PINK if sim.time_left < 30.0 else CREAM)
	dial.show_value(sim.time_left / float(level.raw.time_limit), PINK if sim.time_left < 30.0 else GOLD)
	for i in hearts.size():
		hearts[i].show_value(1.0 if i < sim.lives else 0.0, PINK)
	meter.follow(sim.score, sim.fuming / GameSim.FUME_TIME, delta)
	if sim.fuming > 0.0:
		fume_label.text = "Fuming! Next prank scores x%s" % str(minf(GameSim.MAX_MULTIPLIER, 1.0 + 0.5 * sim.chain))
	elif not sim.wary.is_empty():
		fume_label.text = "Wary of: " + ", ".join(sim.wary.keys())
	else:
		fume_label.text = "Calm"
	fume_label.add_theme_color_override("font_color", GOLD if sim.fuming > 0.0 else Color(CREAM, 0.6))
	baz_now.text = "Baz: " + _baz_status(sim)
	baz_next.text = "Next: " + sim.next_label()
	visitor.text = _visitor_status(sim)
	visitor.visible = visitor.text != ""
	_show_portrait(sim)
	_show_pockets(sim, delta)
	var recipe := sim.craftable()
	craft_label.visible = not recipe.is_empty()
	if craft_label.visible:
		craft_label.text = "%s  Mix into: %s" % ["[Mix]" if touch.active else "[Click]" if mouse else "[C]", level.raw.items[recipe.result].name]
	_refresh_prompt(sim)
	hidden_shade.color.a = lerpf(hidden_shade.color.a, 0.35 if sim.hidden_in != "" else 0.0, minf(1.0, delta * 8.0))


## Whether a panel is in the way of the house here.
func covers(point: Vector2) -> bool:
	var boxes: Array = [clock_panel, baz_panel, pocket_panel, meter.get_parent().get_parent(), coach, pip]
	return boxes.any(func(box: Control) -> bool: return box.is_visible_in_tree() and box.get_global_rect().has_point(point))


## What a click on a panel is for: "pause", "mix", an item, or "".
func button_at(point: Vector2) -> String:
	if clock_panel.get_global_rect().has_point(point):
		return "pause"
	if craft_label.is_visible_in_tree() and craft_label.get_global_rect().has_point(point):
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


func _show_portrait(sim: GameSim) -> void:
	var mood := "calm"
	var ring := BRASS
	match sim.state:
		GameSim.Baz.NOTICE, GameSim.Baz.CHASE:
			mood = "cross"
			ring = PINK
		GameSim.Baz.SEARCH, GameSim.Baz.SUSPICIOUS, GameSim.Baz.CHECK:
			mood = "seek"
			ring = GOLD
		GameSim.Baz.REACT, GameSim.Baz.THROWN:
			mood = "shock"
		GameSim.Baz.GLOAT:
			mood = "smug"
		_:
			if sim.state == GameSim.Baz.USE and sim._task_flag("blind"):
				mood = "asleep"
			elif sim.fuming > 0.0:
				mood = "cross"
	portrait.region = Rect2(MOODS.find(mood) * FACE, LOOKS.find(level.raw.get("cast", {}).get("baz", "baz")) * FACE, FACE, FACE)
	var frame := _style(Color("6d5a78") if mood != "cross" else Color("a8402c"), 31, 0, ring)
	frame.set_border_width_all(3)
	portrait_ring.add_theme_stylebox_override("panel", frame)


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
		if item != "" and (item != pocket.item or had > pocket.had):
			pocket.picture.scale = Vector2.ONE * 1.45 # hops in
		pocket.item = item
		pocket.had = had
		pocket.picture.scale = pocket.picture.scale.lerp(Vector2.ONE, minf(1.0, delta * 9.0))
		pocket.count.text = str(had) if had > 1 else ""
		var used := item != "" and item == wanted
		var frame := _style(Color(1, 0.88, 0.7, 0.16 if used else 0.1 if item != "" else 0.045), 11, 0, GOLD if used else Color(1, 0.88, 0.7, 0.1))
		frame.set_border_width_all(2 if used else 1)
		pocket.slot.add_theme_stylebox_override("panel", frame)


## Right above the thing it is about, but never off the screen or behind the
## panels along the top.
func _place_prompt() -> void:
	prompt.reset_size()
	var at := prompt_at if prompt_at.is_finite() else play.size * Vector2(0.5, 0.8)
	at -= Vector2(prompt.size.x / 2.0, prompt.size.y + 6.0)
	var low := play.size.y - (160.0 if touch_layout else 100.0) - prompt.size.y
	prompt.position = Vector2(clampf(at.x, 16.0, play.size.x - prompt.size.x - 16.0), clampf(at.y, 118.0, low)).round()
	# Make way for the close-up of a prank
	if pip.visible and Rect2(prompt.position, prompt.size).intersects(pip.get_rect().grow(10.0)):
		var on_right := pip.get_rect().get_center().x > play.size.x / 2.0
		prompt.position.x = pip.position.x - prompt.size.x - 12.0 if on_right else pip.get_rect().end.x + 12.0


func _refresh_prompt(sim: GameSim) -> void:
	progress.visible = not sim.action.is_empty()
	if progress.visible:
		progress.value = 1.0 - sim.action.left / sim.action.total
		prompt.visible = true
		prompt_key.visible = false
		prompt_label.text = {"search": "Searching...", "rig": "Rigging...", "unrig": "Taking it back...", "wedge": "Wedging...", "startle": "Boo!", "distract": "Setting up...", "snuff": "Puffing...", "crank": "All the way up..."}.get(sim.action.kind, "")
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
	prompt_key.text = " %s " % ("Act" if touch.active else "Click" if not pointed.is_empty() else "E")
	if option.kind == "climb" and pointed.is_empty():
		prompt_key.visible = up != down
		prompt_key.text = " %s " % ("Up" if up else "Down") if touch.active else (" W " if up else " S ")
	prompt_label.text = option.text
	var quiet: bool = option.kind in ["hint", "no_use"]
	prompt_label.add_theme_font_size_override("font_size", 16 if quiet else 19)
	prompt_label.add_theme_color_override("font_color", Color(CREAM, 0.8) if quiet else CREAM)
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


# --- Menus ----------------------------------------------------------------

func close_menu() -> void:
	on_title = false
	for child in menu.get_children():
		child.queue_free()
	play.visible = true


func _note() -> StyleBoxFlat:
	var s := _style(PAPER, 20, 34, Color("fffaf0"))
	s.set_border_width_all(2)
	s.shadow_color = Color(0, 0, 0, 0.45)
	s.shadow_size = 26
	s.shadow_offset = Vector2(0, 10)
	return s


func _open_menu(preset: Control.LayoutPreset, offset: Vector2) -> VBoxContainer:
	close_menu()
	var dim := ColorRect.new()
	dim.color = Color(0.04, 0.02, 0.05, 0.42)
	dim.set_anchors_preset(Control.PRESET_FULL_RECT)
	menu.add_child(dim)
	var p := _panel(menu, preset, offset)
	p.add_theme_stylebox_override("panel", _note())
	if preset == Control.PRESET_CENTER_LEFT or preset == Control.PRESET_CENTER:
		p.grow_vertical = Control.GROW_DIRECTION_BOTH
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 12)
	p.add_child(box)
	return box


## The main button is gold and has the focus; the others are quieter.
func _button(parent: Node, text: String, pressed: Signal, main := true) -> Button:
	var b := Button.new()
	b.text = text
	var base := GOLD if main else Color("dcc08c")
	b.add_theme_font_size_override("font_size", 24)
	for state: String in ["normal", "hover", "pressed", "focus"]:
		var cap := _key_cap(base if state == "normal" else base.lightened(0.3), 14, 11)
		cap.content_margin_left = 22
		cap.content_margin_right = 22
		if state == "pressed":
			cap.border_width_bottom = 0
		b.add_theme_stylebox_override(state, cap)
	for state: String in ["font_color", "font_hover_color", "font_pressed_color", "font_focus_color"]:
		b.add_theme_color_override(state, INK)
	parent.add_child(b)
	b.pressed.connect(func() -> void: pressed.emit())
	if main:
		b.grab_focus.call_deferred()
	return b


func _controls_help(box: Node) -> void:
	var grid := GridContainer.new()
	grid.columns = 2
	grid.add_theme_constant_override("h_separation", 22)
	box.add_child(grid)
	for row: Array in [["Click", "Walk there, and use what you clicked"], ["Right-click", "The same on tiptoe"],
			["Click a pocket", "Take that item, then click where to use it"], ["Wheel", "The whole house, and back"],
			["A / D", "Walk"], ["W / S", "Stairs and ladder"], ["Shift", "Sneak (he hears steps and doors)"],
			["E or Space", "Search, rig, hide, wedge a door"], ["C", "Mix two items"], ["Tab", "See the whole house"], ["Esc", "Pause"]]:
		_label(grid, row[0], 18, PINK)
		_label(grid, row[1], 18, INK)


func _button_row(box: Node) -> HBoxContainer:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 12)
	box.add_child(row)
	return row


func _shade(preset: Control.LayoutPreset, from: Vector2, reach: float, alpha: float) -> void:
	var fade := GradientTexture2D.new()
	fade.gradient = Gradient.new()
	fade.gradient.colors = PackedColorArray([Color(0.05, 0.03, 0.06, alpha), Color(0.05, 0.03, 0.06, alpha * 0.8), Color(0.05, 0.03, 0.06, 0)])
	fade.gradient.offsets = PackedFloat32Array([0.0, 0.45, 1.0])
	fade.fill_from = from
	fade.fill_to = Vector2(1, 0) if from == Vector2.ZERO else Vector2.ZERO
	var rect := TextureRect.new()
	rect.texture = fade
	rect.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	menu.add_child(rect)
	rect.set_anchors_and_offsets_preset(preset)
	if from == Vector2.ZERO:
		rect.offset_right = reach
	else:
		rect.offset_top = -reach


func _lit(parent: Node, text: String, size: int, color := CREAM) -> Label:
	var l := _label(parent, text, size, color)
	l.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.55))
	l.add_theme_constant_override("shadow_offset_y", maxi(1, size / 16))
	l.add_theme_constant_override("shadow_outline_size", maxi(2, size / 9))
	return l


## The place itself is the picture; words down the side, postcards along the
## bottom.
func show_title(progress: Progress, can_continue: bool) -> void:
	close_menu()
	play.visible = false
	on_title = true
	_shade(Control.PRESET_LEFT_WIDE, Vector2.ZERO, 860, 0.86)
	_shade(Control.PRESET_BOTTOM_WIDE, Vector2(0, 1), 300, 0.8)
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 9)
	menu.add_child(box)
	box.position = Vector2(56, 30)
	var logo := VBoxContainer.new()
	logo.add_theme_constant_override("separation", -34)
	box.add_child(logo)
	_lit(logo, "Annoying", 58, GOLD)
	_lit(logo, "Friend", 92, CREAM)
	_lit(box, level.raw.title, 27, GOLD)
	_lit(box, level.raw.intro, 18)
	_lit(box, level.raw.get("tip", "Rig the house. Hide. Watch. Do it again while he's still\nfuming for a bigger score, then slip out the front door.\nYour hideout is at the very top of the red ladder."), 16, Color(CREAM, 0.72))
	var best := progress.best(level.raw.id)
	var row := _button_row(box)
	row.custom_minimum_size.y = 30
	if best.medal != "":
		row.add_child(Glyph.medal(best.medal, 30))
		_lit(row, "Best day: %d" % best.score, 18)
	if best.days > 0 or progress.found(level) > 0:
		_lit(row, "Pranks found: %d of %d" % [progress.found(level), level.raw.pranks.size()], 18)
	var buttons := _button_row(box)
	if can_continue:
		_button(buttons, "Continue  (%d:%02d left)" % [progress.day_left(level.raw.id) / 60, progress.day_left(level.raw.id) % 60], continue_pressed)
		_button(buttons, "New day", start_pressed, false)
	elif progress.is_new():
		_button(buttons, "Tutorial", lesson_pressed)
		_button(buttons, "Start", start_pressed, false)
	else:
		_button(buttons, "Start", start_pressed)
	if not progress.is_new():
		_button(buttons, "Tutorial", lesson_pressed, false)
	_button(buttons, "Prank book", book_pressed, false)
	if not touch.active:
		_lit(box, "Click  walk and use     Right-click  sneak     Wheel  whole house", 14, Color(CREAM, 0.85))
		_lit(box, "or  A D  walk     W S  stairs     Shift  sneak     E  use     C  mix     Tab  whole house", 14, Color(CREAM, 0.6))
	for one: LevelData in levels:
		if packs[one.raw.id].state == LevelPack.FAILED:
			_lit(box, "Couldn't fetch %s. Check the connection, then pick it again." % one.raw.title, 16, PINK.lightened(0.3))
	if not progress.works:
		_lit(box, "This browser won't let the game save your progress.", 16, PINK.lightened(0.3))
	_level_cards(progress)


## A postcard from every place he has moved into; the open one stands out.
func _level_cards(progress: Progress) -> void:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 14)
	menu.add_child(row)
	row.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT)
	row.grow_vertical = Control.GROW_DIRECTION_BEGIN
	row.position += Vector2(56, -26)
	# As many as there are share the width of the screen.
	var wide := minf(280, (1280 - 2 * 56 + 14) / float(levels.size()) - 14)
	for one: LevelData in levels:
		var id: String = one.raw.id
		var open := one == level
		var card := Button.new()
		card.custom_minimum_size = Vector2(wide, wide * 0.5643)
		card.clip_children = CanvasItem.CLIP_CHILDREN_AND_DRAW
		for state: String in ["normal", "hover", "pressed", "focus"]:
			card.add_theme_stylebox_override(state, _style(GOLD if open else CREAM if state != "normal" else Color("cbb48c"), 14, 0))
		row.add_child(card)
		if not open:
			card.pressed.connect(func() -> void: level_picked.emit(id))
		var picture := TextureRect.new()
		picture.texture = load("res://assets/cards/%s.webp" % id)
		picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		picture.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
		picture.mouse_filter = Control.MOUSE_FILTER_IGNORE
		picture.modulate = Color.WHITE if open else Color(0.72, 0.7, 0.76)
		card.add_child(picture)
		picture.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 5 if open else 3)
		var strip := Panel.new()
		strip.add_theme_stylebox_override("panel", _style(Color(0.07, 0.04, 0.05, 0.78), 0, 0))
		strip.mouse_filter = Control.MOUSE_FILTER_IGNORE
		card.add_child(strip)
		strip.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE, Control.PRESET_MODE_MINSIZE, 5 if open else 3)
		strip.offset_top = -36
		var name := _label(strip, one.raw.title, 17 if wide > 240 else 16, GOLD if open else CREAM)
		name.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		name.offset_left = 12
		name.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		cards[id] = name
		if packs[id].state == LevelPack.LOADING:
			show_loading(id, packs[id].done)
			continue
		var medal: String = progress.best(id).medal
		if medal != "":
			var disc := Glyph.medal(medal, 30)
			card.add_child(disc)
			disc.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
			disc.position += Vector2(-12, 11)


## A level's art is on its way: say so on its card.
func show_loading(id: String, done: float) -> void:
	cards[id].text = "Packing bags… %d%%" % (done * 100)


## Every prank in the level. The ones never landed only tell you where.
func show_book(progress: Progress) -> void:
	var box := _open_menu(Control.PRESET_CENTER, Vector2.ZERO)
	play.visible = false
	_label(box, "Prank book", 42, PINK)
	_label(box, "%s: %d of %d found" % [level.raw.title, progress.found(level), level.raw.pranks.size()], 20, INK)
	var grid := GridContainer.new()
	grid.columns = 3
	grid.add_theme_constant_override("h_separation", 10)
	grid.add_theme_constant_override("v_separation", 10)
	box.add_child(grid)
	for prank: Dictionary in level.raw.pranks:
		var times := int(progress.pranks.get(Progress.key(prank), 0))
		var card := PanelContainer.new()
		card.custom_minimum_size = Vector2(330, 0)
		card.add_theme_stylebox_override("panel", _style(Color("fffaf0") if times > 0 else Color(INK, 0.08), 10, 8))
		grid.add_child(card)
		var pair := HBoxContainer.new()
		pair.add_theme_constant_override("separation", 10)
		card.add_child(pair)
		var picture := TextureRect.new()
		picture.texture = icon(prank.item)
		picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		picture.custom_minimum_size = Vector2(44, 44)
		if times == 0:
			picture.modulate = Color(0, 0, 0, 0.0)
		pair.add_child(picture)
		var lines := VBoxContainer.new()
		lines.add_theme_constant_override("separation", 0)
		pair.add_child(lines)
		var place: String = level.spots[prank.spot].name
		_label(lines, prank.name if times > 0 else "???", 19, PINK if times > 0 else Color(INK, 0.6))
		_label(lines, "%s + %s, %s" % [level.raw.items[prank.item].name, place, "once" if times == 1 else "%d times" % times] if times > 0 else place, 15, Color(INK, 0.8))
	_button(_button_row(box), "Back", title_pressed)


func show_lesson_done(next: LevelData) -> void:
	var box := _open_menu(Control.PRESET_CENTER, Vector2.ZERO)
	play.visible = false
	_label(box, "You're a natural", 42, PINK)
	_label(box, "Search, rig, hide, watch. That's the whole job.", 22, INK)
	_label(box, "From here on he's awake, he follows a routine, and the clock is running.\nWatch what he does next, top right, and be there first.\nOnce he has fallen for a trick he looks out for that kind, unless he's fuming.", 18, Color(INK, 0.8))
	var buttons := _button_row(box)
	_button(buttons, "Play " + next.raw.title, start_pressed)
	_button(buttons, "Again", restart_pressed, false)
	_button(buttons, "Title screen", title_pressed, false)


func show_pause(can_save := true) -> void:
	var box := _open_menu(Control.PRESET_CENTER, Vector2.ZERO)
	_label(box, "Paused", 42, PINK)
	_controls_help(box)
	var buttons := _button_row(box)
	_button(buttons, "Keep going", resume_pressed)
	_button(buttons, "Save and leave" if can_save else "Leave", title_pressed, false)
	_button(buttons, "Start over", restart_pressed, false)


## The highlights: black bars, the name of the prank, and a way out.
func show_film() -> void:
	close_menu()
	play.visible = false
	curtain = ColorRect.new()
	curtain.color = INK
	curtain.set_anchors_preset(Control.PRESET_FULL_RECT)
	menu.add_child(curtain)
	for top: bool in [true, false]:
		var bar := ColorRect.new()
		bar.color = Color("0d090b")
		bar.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE if top else Control.PRESET_BOTTOM_WIDE)
		bar.offset_bottom = 64.0 if top else 0.0
		bar.offset_top = 0.0 if top else -100.0
		menu.add_child(bar)
	var title := _label(menu, "Highlights of the day", 26, GOLD)
	title.position = Vector2(28, 14)
	var words := VBoxContainer.new()
	words.add_theme_constant_override("separation", -4)
	menu.add_child(words)
	words.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT)
	words.offset_left = 28
	words.offset_top = -92
	caption = _label(words, "", 36, CREAM)
	caption_points = _label(words, "", 24, PINK)
	subtitle = _label(menu, "", 26, CREAM)
	subtitle.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	subtitle.offset_left = 420
	subtitle.offset_right = -160
	subtitle.offset_top = -100
	subtitle.offset_bottom = 0
	subtitle.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	subtitle.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	subtitle.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	var skip := _button(menu, "Skip", skip_pressed)
	skip.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT)
	skip.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	skip.grow_vertical = Control.GROW_DIRECTION_BEGIN
	skip.position -= Vector2(28, 22)


func show_result(r: Dictionary, new_best: bool, new_pranks: Array, film := false) -> void:
	var box := _open_menu(Control.PRESET_CENTER, Vector2.ZERO)
	play.visible = false
	var words: Dictionary = level.raw.get("results", {"gold": "Baz is packing a bag!", "won": "Baz is having second thoughts", "lost": "Baz is staying another month"})
	var heading: String = words["gold" if r.medal == "gold" else ("won" if r.won else "lost")]
	_label(box, heading, 40, INK if r.won else PINK)
	if r.won:
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 14)
		box.add_child(row)
		row.add_child(Glyph.medal(r.medal, 64))
		_label(row, str(r.medal).capitalize() + " medal", 30, INK)
		if new_best:
			_label(row, "New best!", 30, PINK)
	elif r.reason == "caught":
		_label(box, "He caught you three times. Now he's telling you about his podcast.", 20, INK)
	else:
		_label(box, "You ran out of time before he was annoyed enough.", 20, INK)
	var grid := GridContainer.new()
	grid.columns = 2
	grid.add_theme_constant_override("h_separation", 40)
	box.add_child(grid)
	for row: Array in [["Annoyance", r.score], ["Pranks landed", r.pranks], ["Best chain", r.best_chain], ["Times spotted", r.spotted], ["Pranks witnessed", r.witnesses], ["Lost on bystanders", r.lost]]:
		_label(grid, row[0], 22, INK)
		_label(grid, str(row[1]), 22, PINK)
	if not new_pranks.is_empty():
		var found := _label(box, "New in your prank book: " + ", ".join(new_pranks), 18, INK)
		found.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		found.custom_minimum_size.x = 520
	var buttons := _button_row(box)
	_button(buttons, "Play again", restart_pressed)
	if film:
		_button(buttons, "Watch highlights", highlights_pressed, false)
	_button(buttons, "Title screen", title_pressed, false)
