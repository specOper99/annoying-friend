class_name Menus
extends CanvasLayer
## Everything between the days: the title screen, the scrapbook of pranks, the
## clipboard for a break or the end of the day. Hud adds what is on the screen
## while you play.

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
signal sound_switched
signal sounded(sound: String)

const INK := Color("2b1a10")
const CREAM := Color("fbeed3")
const PINK := Color("e2553a")
const GOLD := Color("f2b544")
const RED_INK := Color("b8321c")
const FADED := Color("6d4c3a")
const LOOKS := ["baz", "beachbaz", "campbaz", "gymbaz", "railbaz", "safaribaz"] # down assets/faces.webp and snaps.webp
const ENDINGS := ["gold", "won", "lost"] # across assets/menus/snaps.webp
const SNAP := Vector2(248, 256)
const TAB_INKS := ["d9573a", "e0963a", "6f9a52", "4f86a0", "8a5f9c", "3c8f86"]
const ON_BOARD := Rect2(112, 100, 776, 470) # the clean part of the clipboard's sheet

var levels: Array = [] # every LevelData there is
var level: LevelData
var packs: Dictionary = {} # level id -> LevelPack
var cards: Dictionary = {} # level id -> its postcard on the title screen
var icons: Dictionary = {} # what data/icons.json says
var icon_sheet: Texture2D
var on_title := false
var quiet := false # the sound is off
var play: Control
var menu: Control
var touch: TouchPad
var caption: Label # the prank on screen, in the highlights
var caption_points: Label
var subtitle: Label # what Baz is saying
var curtain: ColorRect # closed between two scenes


func icon(item: String, of: LevelData = null) -> AtlasTexture:
	var name: String = icons.swaps.get((of if of != null else level).raw.id + "/" + item, item)
	var i: int = icons.order.find(name)
	var one := AtlasTexture.new()
	one.atlas = icon_sheet
	one.region = Rect2(i % int(icons.columns) * icons.size, i / int(icons.columns) * icons.size, icons.size, icons.size)
	return one


func close_menu() -> void:
	on_title = false
	for child in menu.get_children():
		child.queue_free()
	play.visible = true


# --- Parts ----------------------------------------------------------------

func _plate(parent: Node, text: String, pressed: Signal, color := "cream", size_of_text := 22, sure := "") -> Plate:
	var one := Plate.new(text, color, size_of_text, sure)
	parent.add_child(one)
	one.sounded.connect(sounded.emit)
	if not pressed.is_null():
		one.agreed.connect(func() -> void: pressed.emit())
	if color != "cream":
		one.grab_focus.call_deferred()
	return one


func _sound_plate(parent: Node, size_of_text: int) -> Plate:
	var label := func() -> String: return "Sound: off" if quiet else "Sound: on"
	var one := _plate(parent, label.call(), sound_switched, "cream", size_of_text)
	one.agreed.connect(func() -> void: one.text = label.call())
	return one


func _row(parent: Node, gap := 6) -> HBoxContainer:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", gap)
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	parent.add_child(row)
	return row


func _column(parent: Node, area: Rect2, gap := 6) -> VBoxContainer:
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", gap)
	box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	parent.add_child(box)
	box.position = area.position
	box.size = area.size
	return box


## Lays one of the big things in the middle of a darker scene.
func _lay(name: String, sharp: float, scale_by := 1.0) -> Control:
	close_menu()
	var dim := ColorRect.new()
	dim.color = Color(0.09, 0.03, 0.09, 0.58)
	dim.set_anchors_preset(Control.PRESET_FULL_RECT)
	menu.add_child(dim)
	var centre := CenterContainer.new()
	centre.set_anchors_preset(Control.PRESET_FULL_RECT)
	centre.mouse_filter = Control.MOUSE_FILTER_IGNORE
	menu.add_child(centre)
	var frame := Control.new() # a container would straighten what is inside it
	frame.mouse_filter = Control.MOUSE_FILTER_IGNORE
	centre.add_child(frame)
	var thing := Control.new()
	thing.mouse_filter = Control.MOUSE_FILTER_IGNORE
	frame.add_child(thing)
	var picture := Stationery.picture(thing, name, Vector2.ZERO, scale_by, sharp)
	thing.size = picture.size
	frame.custom_minimum_size = picture.size
	Stationery.land(thing)
	sounded.emit("paper")
	return thing


func _shade(preset: Control.LayoutPreset, reach: float, alpha: float) -> void:
	var from_left := preset == Control.PRESET_LEFT_WIDE
	var fade := GradientTexture2D.new()
	fade.gradient = Gradient.new()
	fade.gradient.colors = PackedColorArray([Color(0.12, 0.04, 0.11, alpha), Color(0.12, 0.04, 0.11, alpha * 0.6), Color(0.12, 0.04, 0.11, 0)])
	fade.gradient.offsets = PackedFloat32Array([0.0, 0.5, 1.0])
	fade.fill_from = Vector2.ZERO if from_left else Vector2(0, 1)
	fade.fill_to = Vector2(1, 0) if from_left else Vector2.ZERO
	var rect := TextureRect.new()
	rect.texture = fade
	rect.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	menu.add_child(rect)
	rect.set_anchors_and_offsets_preset(preset)
	if from_left:
		rect.offset_right = reach
	else:
		rect.offset_top = -reach


# --- The title screen -----------------------------------------------------

## The place itself is the picture. In front of it the logo, a note about the
## place, and a postcard from every place he has moved into.
func show_title(progress: Progress, can_continue: bool) -> void:
	var fresh := not on_title
	close_menu()
	play.visible = false
	on_title = true
	_shade(Control.PRESET_LEFT_WIDE, 640, 0.6)
	_shade(Control.PRESET_BOTTOM_WIDE, 300, 0.62)
	var logo := Stationery.picture(menu, "logo", Vector2(24, 4), 0.65)
	var snore := Snore.new()
	snore.position = Vector2(172, 34) # by his face
	logo.add_child(snore)
	var note := Stationery.picture(menu, "note", Vector2(30, 243), 1.0)
	note.rotation = -0.014
	_write_note(note, progress)
	var buttons := _row(menu, -9)
	buttons.position = Vector2(34, 480)
	if can_continue:
		_plate(buttons, "Continue", continue_pressed, "red", 28)
		_plate(buttons, "New day", start_pressed, "cream", 19, "Sure?")
	elif progress.is_new():
		_plate(buttons, "Learn the ropes", lesson_pressed, "red", 28)
		_plate(buttons, "Just play", start_pressed, "cream", 19)
	else:
		_plate(buttons, "Play", start_pressed, "red", 28)
	if not progress.is_new():
		_plate(buttons, "Tutorial", lesson_pressed, "cream", 19)
	_plate(buttons, "Prank book", book_pressed, "cream", 19)
	for one: Control in buttons.get_children():
		one.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	var corner := _sound_plate(menu, 15)
	corner.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	corner.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	corner.position += Vector2(-20, 14)
	_warn(progress)
	_hang_postcards(progress)
	if fresh:
		Stationery.land(logo, -0.04)
		Stationery.land(note, 0.05, 0.08)


func _write_note(note: Control, progress: Progress) -> void:
	var id: String = level.raw.id
	var box := _column(note, Rect2(48, 34, 424, 196), 1)
	Stationery.text(box, level.raw.title, 27, RED_INK, "loud")
	Stationery.passage(box, level.raw.intro, 19, INK, 424)
	var tip: String = level.raw.get("tip", "Rig the house. Hide. Watch. Do it again while he's still fuming for a bigger score, then slip out the front door. Your hideout is at the very top of the red ladder.")
	Stationery.passage(box, tip.replace("\n", " "), 18, FADED, 424)
	var best := progress.best(id)
	var facts: Array[String] = []
	if progress.day_left(id) > 0:
		facts.append("%d:%02d left today" % [progress.day_left(id) / 60, progress.day_left(id) % 60])
	if best.medal != "":
		facts.append("Best: %d" % best.score)
	if best.days > 0 or progress.found(level) > 0:
		facts.append("Pranks: %d of %d" % [progress.found(level), level.raw.pranks.size()])
	if not facts.is_empty():
		Stationery.text(box, "   ".join(facts), 20, RED_INK)


## What went wrong, if anything did, on a slip in the corner.
func _warn(progress: Progress) -> void:
	var lines: Array[String] = []
	for one: LevelData in levels:
		if packs[one.raw.id].state == LevelPack.FAILED:
			lines.append("Couldn't fetch %s. Check the connection, then pick it again." % one.raw.title)
	if not progress.works:
		lines.append("This browser won't let the game save your progress.")
	if lines.is_empty():
		return
	var slip := PanelContainer.new()
	var paper := StyleBoxFlat.new()
	paper.bg_color = Color("f6d987")
	paper.set_content_margin_all(12)
	paper.shadow_color = Color(Stationery.SHADOW, 0.4)
	paper.shadow_size = 6
	slip.add_theme_stylebox_override("panel", paper)
	menu.add_child(slip)
	Stationery.passage(slip, "\n".join(lines), 19, INK, 330)
	slip.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	slip.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	slip.position += Vector2(-26, 78)
	slip.rotation = 0.012


func _hang_postcards(progress: Progress) -> void:
	var line := WashingLine.new()
	line.mouse_filter = Control.MOUSE_FILTER_IGNORE
	menu.add_child(line)
	line.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	line.offset_top = -202
	cards.clear()
	for i in levels.size():
		var id: String = levels[i].raw.id
		var card := Postcard.new(id, levels[i].raw.title, levels[i] == level, progress.best(id).medal, i)
		card.sounded.connect(sounded.emit)
		if levels[i] != level:
			card.pressed.connect(func() -> void: level_picked.emit(id))
		line.hang(card)
		cards[id] = card.caption
		if packs[id].state == LevelPack.LOADING:
			show_loading(id, packs[id].done)


## A level's art is on its way: say so on its postcard.
func show_loading(id: String, done: float) -> void:
	cards[id].text = "Packing bags… %d%%" % (done * 100)


# --- The scrapbook --------------------------------------------------------

## Every prank in a level. The ones never landed only tell you where.
func show_book(progress: Progress, of: LevelData = null) -> void:
	var data: LevelData = of if of != null else level
	var book := _lay("book", 1.4, 0.97)
	book.position.y += 14 # room for the tabs
	play.visible = false
	_book_tabs(book, progress, data)
	var found := progress.found(data)
	var pranks: Array = data.raw.pranks
	var head := Stationery.text(book, "Prank book", 34, RED_INK, "loud")
	head.position = Vector2(100, 58)
	var where := Stationery.text(book, data.raw.title, 28, INK)
	where.position = Vector2(634, 62)
	var count := Stationery.text(book, "All %d found!" % found if found == pranks.size() else "%d of %d found" % [found, pranks.size()], 26, RED_INK)
	count.position = Vector2(900, 63)
	count.size.x = 192
	count.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	for i in pranks.size():
		var on_right := i >= ceili(pranks.size() / 4.0) * 2
		var k := i - (ceili(pranks.size() / 4.0) * 2 if on_right else 0)
		_stick(book, progress, data, pranks[i], Vector2((620 if on_right else 88) + k % 2 * 240, 112 + k / 2 * 92), i)
	var back := _plate(book, "Back", title_pressed, "red", 22)
	back.position = Vector2(1020, 596)


func _stick(book: Control, progress: Progress, data: LevelData, prank: Dictionary, at: Vector2, i: int) -> void:
	var times := int(progress.pranks.get(Progress.key(prank), 0))
	var place: String = data.spots[prank.spot].name
	var sticker := Panel.new()
	var paper := StyleBoxFlat.new()
	paper.bg_color = Color("fdf3dc") if times > 0 else Color(INK, 0.06)
	paper.set_corner_radius_all(3)
	if times > 0:
		paper.shadow_color = Color(Stationery.SHADOW, 0.35)
		paper.shadow_size = 4
		paper.shadow_offset = Vector2(1, 3)
	else:
		paper.border_color = Color(INK, 0.28)
		paper.set_border_width_all(2)
	sticker.add_theme_stylebox_override("panel", paper)
	sticker.mouse_filter = Control.MOUSE_FILTER_IGNORE
	book.add_child(sticker)
	sticker.position = at + Vector2(0, 4)
	sticker.size = Vector2(68, 68)
	sticker.pivot_offset = sticker.size / 2.0
	sticker.rotation = [-0.05, 0.035, 0.06, -0.03, 0.02][i % 5] if times > 0 else 0.0
	if times > 0:
		var item := TextureRect.new()
		item.texture = icon(prank.item, data)
		item.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		item.mouse_filter = Control.MOUSE_FILTER_IGNORE
		item.position = Vector2(6, 6)
		item.size = Vector2(56, 56)
		sticker.add_child(item)
		Stationery.picture(sticker, "tape", Vector2(14, -9), 0.33).rotation = 0.06
	else:
		var unknown := Stationery.text(sticker, "?", 30, Color(INK, 0.35), "loud")
		unknown.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		unknown.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		unknown.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	var lines := _column(book, Rect2(at.x + 80, at.y, 156, 78), -3)
	lines.alignment = BoxContainer.ALIGNMENT_CENTER
	if times > 0:
		Stationery.passage(lines, prank.name, 20, RED_INK, 156)
		Stationery.passage(lines, "%s + %s%s" % [data.raw.items[prank.item].name, place, " x%d" % times if times > 1 else ""], 16, INK, 156)
	else:
		Stationery.passage(lines, place, 19, Color(INK, 0.6), 156)


## A coloured tab for each place, sticking out of the top of the book.
func _book_tabs(book: Control, progress: Progress, data: LevelData) -> void:
	for i in levels.size():
		var one: LevelData = levels[i]
		var tab := Button.new()
		tab.text = one.raw.title
		tab.add_theme_font_override("font", Stationery.font("hand"))
		tab.add_theme_font_size_override("font_size", 18)
		tab.clip_text = true
		for state: String in ["normal", "hover", "pressed", "focus", "hover_pressed"]:
			var paper := StyleBoxFlat.new()
			paper.bg_color = Color(TAB_INKS[i % TAB_INKS.size()])
			if state != "normal" or one == data:
				paper.bg_color = paper.bg_color.lightened(0.12)
			paper.corner_radius_top_left = 9
			paper.corner_radius_top_right = 9
			paper.content_margin_left = 8
			paper.content_margin_right = 8
			paper.content_margin_bottom = 8
			tab.add_theme_stylebox_override(state, paper)
		for state: String in ["font_color", "font_hover_color", "font_pressed_color", "font_focus_color"]:
			tab.add_theme_color_override(state, Color("fff6e0"))
		tab.show_behind_parent = true
		book.add_child(tab)
		var up := 12.0 if one == data else 0.0
		var wide := 1030.0 / levels.size()
		tab.position = Vector2(84 + i * wide, -16 - up)
		tab.size = Vector2(wide - 10, 48 + up)
		tab.mouse_entered.connect(func() -> void: sounded.emit("tick"))
		if one != data:
			tab.pressed.connect(func() -> void: show_book(progress, one))


# --- The clipboard --------------------------------------------------------

## A snapshot of Baz: what he made of it.
func _snapshot(parent: Control, ending: String, words: String, at: Vector2, scale_by: float) -> Control:
	var frame := Stationery.picture(parent, "snap", at, scale_by)
	var shot := AtlasTexture.new()
	shot.atlas = load("res://assets/menus/snaps.webp")
	shot.region = Rect2(Vector2(ENDINGS.find(ending), maxi(0, LOOKS.find(level.raw.get("cast", {}).get("baz", "baz")))) * SNAP, SNAP)
	var photo := TextureRect.new()
	photo.texture = shot
	photo.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	photo.mouse_filter = Control.MOUSE_FILTER_IGNORE
	photo.position = Vector2(28, 28) * scale_by
	photo.size = Vector2(164, 169) * scale_by
	frame.add_child(photo)
	var line := Stationery.text(frame, words, int(20 * scale_by), INK)
	line.position = Vector2(20, 198) * scale_by
	line.size = Vector2(180, 32) * scale_by
	line.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	line.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	Stationery.picture(frame, "tape", Vector2(48, -10) * scale_by, scale_by).rotation = -0.04
	frame.rotation = -0.055
	return frame


func show_pause(can_save := true) -> void:
	var board := _lay("board", 1.4)
	var left := _column(board, Rect2(ON_BOARD.position + Vector2(0, 0), Vector2(280, 460)), -4)
	Stationery.text(left, "Paused", 46, RED_INK, "loud")
	Stationery.passage(left, "He hasn't noticed a thing. Take your time.", 21, FADED, 260)
	var gap := Control.new()
	gap.custom_minimum_size.y = 8
	left.add_child(gap)
	_plate(left, "Keep going", resume_pressed, "red", 27)
	_plate(left, "Start over", restart_pressed, "cream", 20, "Sure?")
	_plate(left, "Save and leave" if can_save else "Leave", title_pressed, "cream", 20)
	_sound_plate(left, 20)
	_controls(board, Rect2(ON_BOARD.position + Vector2(318, 4), Vector2(460, 460)))


func _controls(parent: Control, area: Rect2) -> void:
	var list := _column(parent, area, 2)
	var rows := [[["#mouse_left"], "Walk there, and use what you clicked"], [["#mouse_right"], "The same on tiptoe"], [["#wheel"], "The whole place, and back"],
			[["A", "D"], "Walk"], [["W", "S"], "Stairs and ladder"], [["Shift"], "Sneak (he hears steps and doors)"],
			[["E"], "Search, rig, hide, wedge a door"], [["C"], "Mix two items"], [["Tab"], "See the whole place"], [["Esc"], "Pause"]]
	if touch.active:
		rows = [[["<", ">"], "Walk"], [["Up", "Down"], "Stairs and ladder"], [["Act"], "Search, rig, hide, wedge a door"], [["Sneak"], "On tiptoe (he hears steps and doors)"], [["Mix"], "Mix two items"], [["II"], "Pause"]]
	for one: Array in rows:
		var row := _row(list, 14)
		row.custom_minimum_size.y = 44
		var keys := _row(row, 4)
		keys.custom_minimum_size.x = 96 if not touch.active else 140
		keys.alignment = BoxContainer.ALIGNMENT_CENTER
		for name: String in one[0]:
			if name.begins_with("#"):
				var drawn := Glyph.new(name.substr(1), 38)
				keys.add_child(drawn)
			else:
				Stationery.key(keys, name)
		Stationery.text(row, one[1], 21, INK).size_flags_vertical = Control.SIZE_SHRINK_CENTER


func show_lesson_done(next: LevelData) -> void:
	var board := _lay("board", 1.4)
	play.visible = false
	_snapshot(board, "gold", "Your first victim", ON_BOARD.position + Vector2(-14, 10), 1.25)
	var box := _column(board, Rect2(ON_BOARD.position + Vector2(292, 10), Vector2(484, 340)), 8)
	Stationery.text(box, "You're a natural", 42, RED_INK, "loud")
	Stationery.text(box, "Search, rig, hide, watch. That's the whole job.", 24, INK)
	for tip: String in ["From here on he's awake, he follows a routine, and the clock is running.", "Watch what he does next, top right, and be there first.", "Once he has fallen for a trick he looks out for that kind, unless he's fuming."]:
		var row := _row(box, 10)
		var star := Glyph.new("star", 22)
		star.show_value(1.0, GOLD)
		star.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
		row.add_child(star)
		Stationery.passage(row, tip, 21, FADED, 440)
	var buttons := _row(board, -9)
	buttons.position = ON_BOARD.position + Vector2(-18, 392)
	_plate(buttons, "Play " + next.raw.title, start_pressed, "red", 24)
	_plate(buttons, "Again", restart_pressed)
	_plate(buttons, "Title screen", title_pressed)


func show_result(r: Dictionary, new_best: bool, new_pranks: Array, film := false) -> void:
	var board := _lay("board", 1.4)
	play.visible = false
	var ending: String = "gold" if r.medal == "gold" else "won" if r.won else "lost"
	var words: Dictionary = level.raw.get("results", {"gold": "Baz is packing a bag!", "won": "Baz is having second thoughts", "lost": "Baz is staying another month"})
	_snapshot(board, ending, {"gold": "Had enough", "won": "Getting nervous", "lost": "Making himself at home"}[ending], ON_BOARD.position + Vector2(-20, -4), 1.18)
	if r.won:
		var medal := Stationery.picture(board, r.medal, ON_BOARD.position + Vector2(166, 158), 0.86)
		medal.rotation = 0.1
		_pin_on(medal)
	var box := _column(board, Rect2(ON_BOARD.position + Vector2(302, 0), Vector2(476, 330)), 4)
	var heading := Stationery.passage(box, words[ending], 33, RED_INK, 476)
	heading.add_theme_font_override("font", Stationery.font("loud"))
	Stationery.passage(box, _verdict(r), 21, FADED, 476)
	var stats := GridContainer.new()
	stats.columns = 2
	stats.add_theme_constant_override("h_separation", 34)
	stats.add_theme_constant_override("v_separation", 5)
	box.add_child(stats)
	for row: Array in [["Annoyance", r.score], ["Pranks landed", r.pranks], ["Best chain", r.best_chain], ["Times spotted", r.spotted], ["Pranks witnessed", r.witnesses], ["Lost on bystanders", r.lost]]:
		var line := _row(stats, 8)
		line.custom_minimum_size.x = 218
		Stationery.text(line, row[0], 22, INK).size_flags_horizontal = Control.SIZE_EXPAND_FILL
		_count_up(Stationery.text(line, "0", 23, RED_INK, "loud"), row[1])
	if new_best:
		_stamp(board, "New best!", ON_BOARD.position + Vector2(612, 286))
	if not new_pranks.is_empty():
		_new_finds(board, new_pranks)
	elif not r.won:
		var advice := "hide before he walks in. Top right it says where he goes next." if r.reason == "caught" else "land the next prank while he's still fuming. It counts for far more."
		Stationery.passage(board, "Next time: " + advice, 21, RED_INK, 476).position = ON_BOARD.position + Vector2(302, 286)
	_result_plates(board, r, film)


func _verdict(r: Dictionary) -> String:
	if not r.won:
		return "He caught you three times. Now he's telling you about his podcast." if r.reason == "caught" else "You ran out of time before he was annoyed enough."
	for medal: String in ["silver", "gold"]:
		if r.score < level.raw.medals[medal]:
			return "A %s medal. %d more would have been %s." % [r.medal, level.raw.medals[medal] - r.score, medal]
	return "A gold medal. It doesn't get any worse for him than this."


## The next place first, if you have earned it and there is one.
func _result_plates(board: Control, r: Dictionary, film: bool) -> void:
	var buttons := _row(board, -9)
	buttons.position = ON_BOARD.position + Vector2(-18, 396)
	var next := levels.find(level) + 1
	if r.won and next < levels.size():
		var id: String = levels[next].raw.id
		_plate(buttons, "Next place", Signal(), "red", 23).agreed.connect(func() -> void:
			title_pressed.emit()
			level_picked.emit(id))
		_plate(buttons, "Play again", restart_pressed, "cream", 19)
	else:
		_plate(buttons, "Play again", restart_pressed, "red", 23)
	if film:
		_plate(buttons, "Highlights", highlights_pressed, "cream", 19)
	_plate(buttons, "Title screen", title_pressed, "cream", 19)
	for one: Control in buttons.get_children():
		one.size_flags_vertical = Control.SIZE_SHRINK_CENTER


## The medal comes down hard.
func _pin_on(medal: Control) -> void:
	medal.pivot_offset = medal.size / 2.0
	medal.modulate.a = 0.0
	medal.scale = Vector2.ONE * 2.4
	var move := medal.create_tween()
	move.tween_interval(0.55)
	move.tween_property(medal, "modulate:a", 1.0, 0.08)
	move.parallel().tween_property(medal, "scale", Vector2.ONE, 0.2).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	move.tween_callback(func() -> void: sounded.emit("stamp"))
	move.tween_property(medal, "scale", Vector2(1.08, 0.93), 0.06)
	move.tween_property(medal, "scale", Vector2.ONE, 0.16)


## Red ink from a rubber stamp.
func _stamp(board: Control, words: String, at: Vector2) -> void:
	var box := PanelContainer.new()
	var edge := StyleBoxFlat.new()
	edge.draw_center = false
	edge.border_color = Color(RED_INK, 0.85)
	edge.set_border_width_all(4)
	edge.set_corner_radius_all(8)
	edge.content_margin_left = 12
	edge.content_margin_right = 12
	box.add_theme_stylebox_override("panel", edge)
	board.add_child(box)
	Stationery.text(box, words, 24, Color(RED_INK, 0.85), "loud")
	box.position = at
	box.rotation = -0.13
	box.pivot_offset = Vector2(75, 18)
	box.modulate.a = 0.0
	var move := box.create_tween()
	move.tween_interval(1.15)
	move.tween_callback(func() -> void: sounded.emit("stamp"))
	move.tween_property(box, "modulate:a", 1.0, 0.05)


func _count_up(number: Label, to: int) -> void:
	if to > 0:
		number.create_tween().tween_method(func(k: float) -> void: number.text = str(roundi(k * to)), 0.0, 1.0, 0.8).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)


func _new_finds(board: Control, new_pranks: Array) -> void:
	var words := Stationery.text(board, "New in your prank book:", 21, FADED)
	words.position = ON_BOARD.position + Vector2(302, 262)
	var row := _row(board, 8)
	row.position = ON_BOARD.position + Vector2(302, 294)
	for prank: Dictionary in level.raw.pranks:
		if not prank.name in new_pranks:
			continue
		if row.get_child_count() == 4:
			Stationery.text(row, "+%d" % (new_pranks.size() - 4), 22, RED_INK, "loud")
			break
		var item := TextureRect.new()
		item.texture = icon(prank.item)
		item.tooltip_text = prank.name
		item.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		item.custom_minimum_size = Vector2(58, 58)
		row.add_child(item)


# --- The highlights -------------------------------------------------------

## Black bars, the name of the prank, and a way out.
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
	Stationery.text(menu, "Highlights of the day", 26, GOLD, "loud").position = Vector2(28, 14)
	var words := _column(menu, Rect2(), -6)
	words.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT)
	words.offset_left = 28
	words.offset_top = -92
	caption = Stationery.text(words, "", 34, CREAM, "loud")
	caption_points = Stationery.text(words, "", 25, PINK)
	subtitle = Stationery.text(menu, "", 28, CREAM)
	subtitle.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	subtitle.offset_left = 440
	subtitle.offset_right = -170
	subtitle.offset_top = -100
	subtitle.offset_bottom = 0
	subtitle.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	subtitle.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	subtitle.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	var skip := _plate(menu, "Skip", skip_pressed, "red", 22)
	skip.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT)
	skip.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	skip.grow_vertical = Control.GROW_DIRECTION_BEGIN
	skip.position -= Vector2(28, 18)
