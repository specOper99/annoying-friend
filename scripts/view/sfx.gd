class_name Sfx
extends Node
## Cartoon sound effects synthesised at start-up, so there are no audio files.

const RATE := 22050

var sounds: Dictionary = {}
var voices: Array[AudioStreamPlayer] = []


func _ready() -> void:
	sounds = {
		"step": _tone(110, 60, 0.05, 0.12, 0.5),
		"tick": _tone(520, 380, 0.03, 0.07, 0.35), # the menus
		"tap": _tone(240, 130, 0.07, 0.35, 0.3),
		"paper": _tone(900, 500, 0.2, 0.13, 0.95),
		"stamp": _tone(170, 45, 0.2, 0.8, 0.45),
		"pop": _tone(420, 900, 0.09, 0.4),
		"rig": _tone(300, 200, 0.12, 0.35, 0.4),
		"craft": _tone(250, 1100, 0.22, 0.35),
		"hide": _tone(500, 180, 0.15, 0.25, 0.6),
		"alert": _tone(900, 1350, 0.22, 0.45),
		"huh": _tone(190, 280, 0.22, 0.4, 0.0, 18.0),
		"caught": _tone(420, 70, 0.6, 0.5, 0.1, 9.0),
		"bell": _tone(1250, 1240, 0.7, 0.35),
		"burn": _tone(500, 1500, 0.7, 0.35, 0.3, 22.0),
		"stuck": _tone(130, 520, 0.6, 0.4, 0.1, 28.0),
		"splat": _tone(260, 50, 0.25, 0.6, 0.7),
		"blue": _tone(700, 300, 0.6, 0.4, 0.2, 14.0),
		"puff": _tone(180, 60, 0.45, 0.6, 0.95),
		"slip": _tone(1500, 220, 0.65, 0.4),
		"creak": _tone(230, 390, 0.42, 0.3, 0.12, 34.0),
		"latch": _tone(190, 90, 0.07, 0.3, 0.45),
		"moan": _tone(150, 95, 1.3, 0.55, 0.08, 5.0),
		"itch": _tone(620, 820, 0.7, 0.35, 0.35, 26.0),
		"yowl": _tone(520, 980, 0.55, 0.45, 0.12, 11.0),
		"nip": _tone(880, 1600, 0.45, 0.45, 0.05, 20.0),
		"net": _tone(420, 90, 0.5, 0.4, 0.45, 16.0),
		"freeze": _tone(1700, 1250, 0.8, 0.3, 0.1, 30.0),
		"feathers": _tone(480, 760, 0.7, 0.45, 0.2, 9.0),
		"kelp": _tone(150, 330, 0.55, 0.5, 0.4, 13.0),
		"soot": _tone(340, 70, 0.4, 0.45, 0.6),
		"slide": _tone(700, 160, 0.5, 0.35, 0.55),
		"squawk": _tone(1150, 720, 0.5, 0.45, 0.25, 15.0),
		"steam": _tone(1500, 2300, 1.2, 0.3, 0.5),
		"howl": _tone(300, 560, 1.5, 0.5, 0.03, 4.0),
		"chitter": _tone(760, 560, 0.5, 0.4, 0.3, 24.0),
		"snuff": _tone(420, 90, 0.35, 0.35, 0.85),
		"relit": _tone(200, 700, 0.3, 0.25, 0.5),
		"splash": _tone(420, 90, 0.7, 0.6, 0.9),
		"glow": _tone(300, 900, 0.9, 0.35, 0.05, 17.0),
		"rumble": _tone(68, 74, 0.55, 0.42, 0.22, 26.0),
		"power": _tone(70, 620, 0.7, 0.45, 0.15, 24.0),
		"calm": _tone(420, 60, 0.7, 0.3, 0.15, 18.0),
		"wobble": _tone(210, 260, 1.1, 0.45, 0.1, 19.0),
		"smoothie": _tone(620, 90, 0.6, 0.6, 0.65, 8.0),
		"float": _tone(260, 1050, 1.5, 0.35, 0.04, 6.0),
		"boing": _tone(170, 480, 0.45, 0.5, 0.05, 13.0),
		"roar": _tone(210, 120, 0.8, 0.65, 0.3, 21.0),
		"soup": _tone(180, 520, 0.6, 0.5, 0.35, 12.0),
		"cake": _tone(320, 60, 0.6, 0.65, 0.75, 7.0),
		"screech": _tone(2100, 760, 1.3, 0.5, 0.35, 31.0),
		"whistle": _whistle(),
		"clack": _tone(150, 70, 0.045, 0.22, 0.55),
		"thud": _tone(130, 40, 0.3, 0.8, 0.35),
	}
	for i in 8:
		var voice := AudioStreamPlayer.new()
		add_child(voice)
		voices.append(voice)


func play(sound: String, pitch := 1.0) -> void:
	for voice in voices:
		if not voice.playing:
			voice.stream = sounds[sound]
			voice.pitch_scale = pitch * randf_range(0.94, 1.06)
			voice.play()
			return


## A steam whistle: three pipes that never quite agree, twice.
func _whistle() -> AudioStreamWAV:
	var count := int(1.7 * RATE)
	var bytes := PackedByteArray()
	bytes.resize(count * 2)
	for i in count:
		var t := float(i) / RATE
		var blow := smoothstep(0.0, 0.07, t) * (1.0 - smoothstep(0.3, 0.42, t)) + smoothstep(0.55, 0.62, t) * (1.0 - smoothstep(1.2, 1.7, t))
		var wave := 0.0
		for pipe: float in [523.0, 622.0, 740.0]:
			wave += sin(TAU * pipe * (t + 0.0006 * sin(t * 19.0))) / 3.0
		wave = lerpf(wave, randf_range(-1.0, 1.0), 0.16)
		bytes.encode_s16(i * 2, int(clampf(wave * blow * 0.3, -1.0, 1.0) * 32767))
	var stream := AudioStreamWAV.new()
	stream.format = AudioStreamWAV.FORMAT_16_BITS
	stream.mix_rate = RATE
	stream.data = bytes
	return stream


## A pitch slide from `from` to `to` Hz, optionally noisy or wobbling.
func _tone(from: float, to: float, seconds: float, volume: float, noise := 0.0, wobble := 0.0) -> AudioStreamWAV:
	var count := int(seconds * RATE)
	var bytes := PackedByteArray()
	bytes.resize(count * 2)
	var phase := 0.0
	for i in count:
		var k := float(i) / count
		var pitch := lerpf(from, to, k)
		if wobble > 0.0:
			pitch *= 1.0 + 0.15 * sin(TAU * wobble * k * seconds)
		phase += TAU * pitch / RATE
		var wave := lerpf(sin(phase) + 0.3 * sin(phase * 2.0), randf_range(-1.0, 1.0), noise)
		var envelope := minf(1.0, k * 30.0) * pow(1.0 - k, 1.4)
		bytes.encode_s16(i * 2, int(clampf(wave * envelope * volume * 0.7, -1.0, 1.0) * 32767))
	var stream := AudioStreamWAV.new()
	stream.format = AudioStreamWAV.FORMAT_16_BITS
	stream.mix_rate = RATE
	stream.data = bytes
	return stream
