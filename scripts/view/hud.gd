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
const MEDALS := {"bronze": Color("d08c4f"), "silver": Color("c3cfd9"), "gold": GOLD}

var levels: Array = [] # every LevelData there is
var level: LevelData
var packs: Dictionary = {} # level id -> LevelPack
var cards: Dictionary = {} # level id -> its button on the title screen
var on_title := false
var ticks: Dictionary = {} # medal -> its mark on the annoyance bar
var play: Control
var menu: Control
var annoy_fill: ColorRect
var annoy_width := 340.0
var annoy_label: Label
var fume_fill: ColorRect
var fume_label: Label
var time_label: Label
var hearts: Array[Panel] = []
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
var progress: ProgressBar
var toast: Label
var toast_left := 0.0
var pip: PanelContainer
var pip_view: SubViewport
var pip_title: Label
var pip_points: Label
var pip_plan: Label # what he does next, for the periscope
var hidden_shade: ColorRect
var coach: PanelContainer # the tutorial's next step
var coach_label: Label
var coach_count: Label
var caption: Label # the prank on screen, in the highlights
var caption_points: Label
var subtitle: Label # what Baz is saying
var curtain: ColorRect # closed between two scenes
var touch: TouchPad


func setup(all_levels: Array, all_packs: Dictionary) -> void:
	levels = all_levels
	packs = all_packs
	level = levels[0]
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
	menu = _full()
	menu.mouse_filter = Control.MOUSE_FILTER_IGNORE


func use_level(level_data: LevelData) -> void:
	level = level_data
	for medal: String in ticks:
		ticks[medal].position.x = annoy_width * level.raw.medals[medal] / _scale_max() - 12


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


## A walnut board with a brass edge.
func _board(radius := 12, pad := 9) -> StyleBoxFlat:
	var s := _style(Color("3a2416", 0.94), radius, pad, BRASS)
	s.set_border_width_all(2)
	s.shadow_color = Color(0.05, 0.02, 0.0, 0.35)
	s.shadow_size = 5
	s.shadow_offset = Vector2(0, 3)
	return s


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


func _bar(parent: Control, height: float, color: Color) -> ColorRect:
	var back := ColorRect.new()
	back.color = Color(1, 1, 1, 0.15)
	back.custom_minimum_size = Vector2(annoy_width, height)
	parent.add_child(back)
	var fill := ColorRect.new()
	fill.color = color
	fill.size = Vector2(0, height)
	back.add_child(fill)
	return fill


func _build_annoyance() -> void:
	var box := VBoxContainer.new()
	_panel(play, Control.PRESET_CENTER_TOP, Vector2(0, 10)).add_child(box)
	box.add_theme_constant_override("separation", 3)
	annoy_label = _label(box, "Annoyance", 18)
	annoy_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	annoy_fill = _bar(box, 18, PINK)
	for medal: String in MEDALS:
		var tick := Panel.new()
		tick.add_theme_stylebox_override("panel", _style(MEDALS[medal], 12, 0, INK))
		tick.size = Vector2(24, 24)
		tick.position.y = -3
		ticks[medal] = tick
		annoy_fill.get_parent().add_child(tick)
	fume_fill = _bar(box, 5, GOLD)
	fume_label = _label(box, " ", 15, GOLD)
	fume_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER


func _scale_max() -> float:
	return level.raw.medals.gold * 1.04


func _build_clock() -> void:
	var box := VBoxContainer.new()
	_panel(play, Control.PRESET_TOP_LEFT, Vector2(14, 10)).add_child(box)
	box.add_theme_constant_override("separation", 0)
	time_label = _label(box, "0:00", 28)
	var row := HBoxContainer.new()
	box.add_child(row)
	_label(row, "Chances", 15)
	for i in int(level.raw.lives):
		var heart := Panel.new()
		heart.custom_minimum_size = Vector2(15, 15)
		row.add_child(heart)
		heart.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		hearts.append(heart)


func _build_baz() -> void:
	var box := VBoxContainer.new()
	_panel(play, Control.PRESET_TOP_RIGHT, Vector2(-14, 10)).add_child(box)
	box.add_theme_constant_override("separation", 0)
	baz_now = _label(box, "Baz", 18)
	baz_next = _label(box, "Next", 15, Color(CREAM, 0.75))
	visitor = _label(box, "", 15, GOLD)


func _build_pockets() -> void:
	var box := VBoxContainer.new()
	pocket_panel = _panel(play, Control.PRESET_BOTTOM_LEFT, Vector2(14, -10))
	pocket_panel.add_child(box)
	var row := HBoxContainer.new()
	box.add_child(row)
	for i in GameSim.POCKETS:
		var slot := PanelContainer.new()
		slot.custom_minimum_size = Vector2(76, 52)
		slot.add_theme_stylebox_override("panel", _style(Color(PAPER, 0.13), 8, 4))
		row.add_child(slot)
		var stack := VBoxContainer.new()
		stack.add_theme_constant_override("separation", 0)
		slot.add_child(stack)
		var dot := Panel.new()
		dot.custom_minimum_size = Vector2(20, 20)
		dot.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		stack.add_child(dot)
		var text := _label(stack, "", 13)
		text.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		pockets.append({"dot": dot, "text": text})
	craft_label = _label(box, "", 17, GOLD)
	craft_label.visible = false


func _build_prompt() -> void:
	prompt = _panel(play, Control.PRESET_CENTER_BOTTOM, Vector2(230, -10))
	var box := VBoxContainer.new()
	prompt.add_child(box)
	var row := HBoxContainer.new()
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("separation", 12)
	box.add_child(row)
	prompt_key = _label(row, " E ", 22, INK)
	prompt_key.add_theme_stylebox_override("normal", _style(GOLD, 8, 4))
	prompt_label = _label(row, "", 22)
	progress = ProgressBar.new()
	progress.show_percentage = false
	progress.max_value = 1.0
	progress.custom_minimum_size = Vector2(260, 12)
	progress.add_theme_stylebox_override("background", _style(Color(1, 1, 1, 0.15), 6, 0))
	progress.add_theme_stylebox_override("fill", _style(PINK, 6, 0))
	box.add_child(progress)
	toast = _label(play, "", 25, CREAM)
	toast.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	toast.custom_minimum_size.x = 760
	_place_toast(Control.PRESET_CENTER_BOTTOM, -116)
	toast.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	toast.add_theme_color_override("font_outline_color", INK)
	toast.add_theme_constant_override("outline_size", 12)


func _place_toast(preset: Control.LayoutPreset, away: float) -> void:
	toast.set_anchors_and_offsets_preset(preset)
	toast.grow_horizontal = Control.GROW_DIRECTION_BOTH
	toast.grow_vertical = Control.GROW_DIRECTION_BEGIN if away < 0 else Control.GROW_DIRECTION_END
	toast.offset_left = -380
	toast.offset_right = 380
	toast.position.y += away


func _build_pip() -> void:
	pip = _panel(play, Control.PRESET_TOP_RIGHT, Vector2(-14, 98))
	pip.add_theme_stylebox_override("panel", _style(PAPER, 6, 10, BRASS))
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
	coach.add_theme_stylebox_override("panel", _style(PAPER, 10, 14, BRASS))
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
	coach_label.text = lesson.text(touch.active)
	coach_count.text = "%d/%d" % [Lesson.STEPS.find(lesson.step()) + 1, Lesson.STEPS.size()]
	coach.reset_size()
	# Always on the other floor, so that it never covers you.
	var upstairs := lesson.sim.player.pos().y > LevelData.FLOOR_HEIGHT * 0.5
	coach.position = Vector2((play.size.x - coach.size.x) / 2.0, 440.0 if upstairs else 116.0)
	time_label.text = "No rush"
	time_label.add_theme_color_override("font_color", CREAM)
	toast.visible = not touch_layout # no room for both


func show_pip(title: String, points: String, on_left := false) -> void:
	pip.set_anchors_and_offsets_preset(Control.PRESET_TOP_LEFT if on_left else Control.PRESET_TOP_RIGHT)
	pip.grow_horizontal = Control.GROW_DIRECTION_END if on_left else Control.GROW_DIRECTION_BEGIN
	pip.position += Vector2(14 if on_left else -14, 98)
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
	toast.text = text
	toast.add_theme_color_override("font_color", color)
	toast_left = seconds


## Thumbs cover the bottom corners, so move what sits there to the middle.
func _use_touch_layout() -> void:
	touch_layout = true
	for p: PanelContainer in [pocket_panel, prompt]:
		p.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
		p.grow_horizontal = Control.GROW_DIRECTION_BOTH
		p.grow_vertical = Control.GROW_DIRECTION_BEGIN
	pocket_panel.position.y -= 12
	_place_toast(Control.PRESET_CENTER_TOP, 104)
	prompt.position.y -= 94


func refresh(sim: GameSim, delta: float) -> void:
	if touch.active and not touch_layout:
		_use_touch_layout()
	toast_left = maxf(0.0, toast_left - delta)
	toast.visible = true
	toast.modulate.a = minf(1.0, toast_left * 3.0)
	time_label.text = "%d:%02d" % [int(sim.time_left) / 60, int(sim.time_left) % 60]
	time_label.add_theme_color_override("font_color", PINK if sim.time_left < 30.0 else CREAM)
	for i in hearts.size():
		hearts[i].add_theme_stylebox_override("panel", _style(PINK if i < sim.lives else Color(1, 1, 1, 0.15), 8, 0))
	annoy_label.text = "Annoyance  %d" % sim.score
	annoy_fill.size.x = lerpf(annoy_fill.size.x, annoy_width * minf(1.0, sim.score / _scale_max()), minf(1.0, delta * 6.0))
	fume_fill.size.x = annoy_width * sim.fuming / GameSim.FUME_TIME
	if sim.fuming > 0.0:
		fume_label.text = "Fuming! Next prank scores x%s" % str(minf(GameSim.MAX_MULTIPLIER, 1.0 + 0.5 * sim.chain))
	elif not sim.wary.is_empty():
		fume_label.text = "Calm, and wary of: " + ", ".join(sim.wary.keys())
	else:
		fume_label.text = "Calm"
	baz_now.text = "Baz: " + _baz_status(sim)
	baz_next.text = "Next: " + sim.next_label()
	visitor.text = _visitor_status(sim)
	visitor.visible = visitor.text != ""
	var ids := sim.pockets.keys()
	for i in pockets.size():
		var filled := i < ids.size()
		pockets[i].dot.visible = filled
		pockets[i].text.text = ""
		if filled:
			var item: Dictionary = level.raw.items[ids[i]]
			pockets[i].dot.add_theme_stylebox_override("panel", _style(Color(str(item.color)), 11, 0))
			pockets[i].text.text = "%s x%d" % [item.name, sim.pockets[ids[i]]]
	var recipe := sim.craftable()
	craft_label.visible = not recipe.is_empty()
	if craft_label.visible:
		craft_label.text = "%s  Mix into: %s" % ["[Mix]" if touch.active else "[C]", level.raw.items[recipe.result].name]
	_refresh_prompt(sim)
	hidden_shade.color.a = lerpf(hidden_shade.color.a, 0.35 if sim.hidden_in != "" else 0.0, minf(1.0, delta * 8.0))


func _refresh_prompt(sim: GameSim) -> void:
	progress.visible = not sim.action.is_empty()
	if progress.visible:
		progress.value = 1.0 - sim.action.left / sim.action.total
		prompt.visible = true
		prompt_key.visible = false
		prompt_label.text = {"search": "Searching...", "rig": "Rigging...", "unrig": "Taking it back...", "wedge": "Wedging...", "startle": "Boo!", "distract": "Setting up...", "snuff": "Puffing...", "crank": "All the way up..."}.get(sim.action.kind, "")
		return
	var option := sim.available_action()
	var up := not sim.link_here(1).is_empty()
	var down := not sim.link_here(-1).is_empty()
	if (up or down) and option.get("kind", "hint") == "hint" and sim.hidden_in == "":
		var way: Dictionary = sim.link_here(1 if up else -1)
		option = {"kind": "climb", "text": "%s the %s" % ["Up" if up else "Down", way.name]}
		if up and down:
			option.text = "Up to your hideout, down to the kitchen"
	prompt.visible = not option.is_empty()
	if option.is_empty():
		return
	prompt_key.visible = option.kind != "hint"
	prompt_key.text = " %s " % ("Act" if touch.active else "E")
	if option.kind == "climb":
		prompt_key.visible = up != down
		prompt_key.text = " %s " % ("Up" if up else "Down") if touch.active else (" W " if up else " S ")
	prompt_label.text = option.text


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
	var s := _style(PAPER, 10, 32, BRASS)
	s.set_border_width_all(3)
	s.shadow_color = Color(0.05, 0.02, 0.0, 0.5)
	s.shadow_size = 18
	s.shadow_offset = Vector2(0, 8)
	return s


func _open_menu(preset: Control.LayoutPreset, offset: Vector2) -> VBoxContainer:
	close_menu()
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
	b.add_theme_font_size_override("font_size", 26)
	for state: String in ["normal", "hover", "pressed", "focus"]:
		b.add_theme_stylebox_override(state, _style(base if state == "normal" else base.lightened(0.3), 14, 12))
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
	for row: Array in [["A / D", "Walk"], ["W / S", "Stairs and ladder"], ["Shift", "Sneak (he hears steps and doors)"],
			["E or Space", "Search, rig, hide, wedge a door"], ["C", "Mix two items"], ["Tab", "See the whole house"], ["Esc", "Pause"]]:
		_label(grid, row[0], 18, PINK)
		_label(grid, row[1], 18, INK)


func _button_row(box: Node) -> HBoxContainer:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 12)
	box.add_child(row)
	return row


func _disc(parent: Node, medal: String, size: int) -> void:
	var disc := Panel.new()
	disc.custom_minimum_size = Vector2(size, size)
	disc.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	disc.add_theme_stylebox_override("panel", _style(MEDALS[medal], size / 2, 0, INK))
	parent.add_child(disc)


func show_title(progress: Progress, can_continue: bool) -> void:
	var box := _open_menu(Control.PRESET_CENTER_LEFT, Vector2(50, 0))
	play.visible = false
	_label(box, "Annoying Friend", 54, PINK)
	on_title = true
	_level_cards(box, progress)
	_label(box, level.raw.intro, 20, INK)
	_label(box, level.raw.get("tip", "Rig the house. Hide. Watch. Do it again while he's still\nfuming for a bigger score, then slip out the front door.\nYour hideout is at the very top of the red ladder."), 18, Color(INK, 0.8))
	_controls_help(box)
	var best := progress.best(level.raw.id)
	if best.days > 0 or progress.found(level) > 0:
		var row := _button_row(box)
		if best.medal != "":
			_disc(row, best.medal, 30)
			_label(row, "Best day: %d" % best.score, 20, INK)
		_label(row, "Pranks found: %d of %d" % [progress.found(level), level.raw.pranks.size()], 20, INK)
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
	for one: LevelData in levels:
		if packs[one.raw.id].state == LevelPack.FAILED:
			_label(box, "Couldn't fetch %s. Check the connection, then pick it again." % one.raw.title, 16, PINK)
	if not progress.works:
		_label(box, "This browser won't let the game save your progress.", 16, PINK)


## One card per place he has moved into; the open one is lit.
func _level_cards(box: Node, progress: Progress) -> void:
	var row := _button_row(box)
	var tight := levels.size() > 2
	var many := levels.size() > 3
	for one: LevelData in levels:
		var id: String = one.raw.id
		var open := one == level
		var card := _button(row, one.raw.title, start_pressed, false)
		card.pressed.disconnect(card.pressed.get_connections()[0].callable)
		card.add_theme_font_size_override("font_size", 16 if many else 18 if tight else 21)
		card.custom_minimum_size.x = 176 if many else 222 if tight else 270
		if open:
			for state: String in ["normal", "hover", "pressed", "focus"]:
				card.add_theme_stylebox_override(state, _style(Color("fff3d2"), 14, 12, PINK))
		else:
			card.pressed.connect(func() -> void: level_picked.emit(id))
		cards[id] = card
		if packs[id].state == LevelPack.LOADING:
			show_loading(id, packs[id].done)
			continue
		var medal: String = progress.best(id).medal
		if medal != "":
			card.alignment = HORIZONTAL_ALIGNMENT_LEFT # makes room for the medal
			_disc(card, medal, 24)
			var disc: Control = card.get_child(-1)
			disc.set_anchors_preset(Control.PRESET_CENTER_RIGHT)
			disc.offset_left = -36
			disc.offset_right = -12
			disc.offset_top = -12
			disc.offset_bottom = 12
			disc.mouse_filter = Control.MOUSE_FILTER_IGNORE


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
		card.add_theme_stylebox_override("panel", _style(Color("fff6e0") if times > 0 else Color(INK, 0.1), 8, 10))
		grid.add_child(card)
		var lines := VBoxContainer.new()
		lines.add_theme_constant_override("separation", 0)
		card.add_child(lines)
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
		bar.color = INK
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
		_disc(row, r.medal, 52)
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
