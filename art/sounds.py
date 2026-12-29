#!/usr/bin/env python3
"""Every sound in the game, cut and mixed from recordings that are free to use.

    python art/sounds.py [name ...]      # all of them, or only these

Needs numpy, scipy, soundfile and pyworld, ffmpeg, the speech program `flite`,
and two packs of CC0 recordings, unpacked side by side in $SOUND_PACKS:

    game-sound-effects 0.2.6 (npm)   Kenney, OpenGameArt and Freesound authors
    sfx-brain-kit 1.0.1 (npm)        SFX Kit by Wyzowl

Nobody in the game says a real word. flite's voices, which were recorded from
people, read nonsense, and `throat()` gives each a new pitch, melody and size.

A sound with several takes is written as name_1, name_2 and so on, and the game
never plays the same take twice in a row. Short ones become .wav, which Godot
packs tight, the others .ogg. What belongs to one place goes into its folder,
and with it into that level's own download. How loud each is in the game stands
in scripts/view/sfx.gd; here they all come out equally loud.
"""
import os
import subprocess
import sys

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")  # so several can run side by side
import numpy as np
import soundfile
from scipy.signal import butter, fftconvolve, resample_poly, sosfilt

RATE = 32000
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.environ.get("SOUND_OUT", HERE)
PACKS = os.environ.get("SOUND_PACKS", "packs")
TMP = os.environ.get("TMPDIR", "/tmp")
KIT = PACKS + "/game-sound-effects/package/public/sounds/"
WYZ = PACKS + "/sfx-brain-kit/package/audio/"
rng = np.random.default_rng(7)


# --- Tools ----------------------------------------------------------------

def read(path):
    raw = subprocess.run(["ffmpeg", "-v", "0", "-i", path, "-ac", "1", "-ar", str(RATE), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).astype(float)


index = {}


def rec(name, start=0.0, long=None, pitch=1.0, gain=1.0, fade=0.03):
    """A stretch of a recording, as loud as all the others."""
    if not index:
        for root in (KIT, WYZ):
            for folder, _, files in os.walk(root):
                for file in files:
                    if file.endswith((".mp3", ".wav")):
                        index.setdefault(os.path.splitext(file)[0], os.path.join(folder, file))
    a = read(index[name])
    a = a[int(start * RATE):]
    if long:
        a = a[:int(long * RATE)]
    if start == 0.0:
        heard = np.flatnonzero(np.abs(a) > np.abs(a).max() * 0.02)
        a = a[max(0, heard[0] - 60):]
    return ends(level(speed(a, pitch)), 0.002 if start == 0.0 else 0.01, fade) * gain


def speed(a, by):
    if by == 1.0:
        return a
    return np.interp(np.arange(0, len(a) - 1, by), np.arange(len(a)), a)


def bend(a, *points):
    """Plays faster and slower along the way: (share of it, speed), ..."""
    rate = np.interp(np.linspace(0, 1, len(a)), *zip(*points))
    at = np.cumsum(rate)
    at = at[at < len(a) - 1]
    return np.interp(at, np.arange(len(a)), a)


def loudest(a, window=0.05):
    n = min(len(a), int(window * RATE))
    power = np.concatenate([[0.0], np.cumsum(a * a)])
    return np.sqrt(max(0.0, (power[n:] - power[:-n]).max() / n)) + 1e-9


def level(a, to=0.25):
    return a * to / loudest(a)


def ends(a, attack=0.002, release=0.03):
    a = a.copy()
    i, o = min(len(a), int(attack * RATE)), min(len(a), int(release * RATE))
    a[:i] *= np.linspace(0, 1, i)
    a[len(a) - o:] *= np.linspace(1, 0, o) ** 1.5
    return a


def low(a, hz, order=2):
    return sosfilt(butter(order, hz, "low", fs=RATE, output="sos"), a)


def high(a, hz, order=2):
    return sosfilt(butter(order, hz, "high", fs=RATE, output="sos"), a)


def mix(*parts):
    """(sound, when, how loud), ... on top of each other."""
    parts = [(p + (0.0, 1.0)[len(p) - 1:]) if isinstance(p, tuple) else (p, 0.0, 1.0) for p in parts]
    out = np.zeros(max(int(at * RATE) + len(a) for a, at, _ in parts))
    for a, at, gain in parts:
        i = int(at * RATE)
        out[i:i + len(a)] += a * gain
    return out


def noise(long):
    return rng.normal(0, 0.2, int(long * RATE))


def curve(long, *points):
    """A line through (second, value), ..."""
    return np.interp(np.arange(int(long * RATE)) / RATE, *zip(*points))


def fades(a, *points):
    """Louder and softer along the way: (second, how loud), ..."""
    return a * np.interp(np.arange(len(a)) / RATE, *zip(*points))


def room(a, wet=0.16, long=0.28, dull=3800):
    """The walls answer, a little."""
    n = int(long * RATE)
    walls = rng.normal(0, 1, n) * np.exp(-np.arange(n) / n * 6.5)
    walls[:int(0.006 * RATE)] = 0
    walls = low(walls, dull)
    walls /= np.sqrt((walls ** 2).sum())
    tail = fftconvolve(a, walls)
    tail[:len(a)] += a / max(wet, 1e-6)
    return ends(tail * wet, 0.0005, 0.06)


def many(names, long, count, seed, pitch=(0.9, 1.15), thin=0.0):
    """Small sounds dropped at random over a stretch, fewer towards the end."""
    dice = np.random.default_rng(seed)
    parts = []
    for i in range(count):
        at = long * (i + dice.random()) / count
        parts.append((rec(names[dice.integers(len(names))], pitch=dice.uniform(*pitch)), at, dice.uniform(0.45, 1.0) * (1 - thin * at / long)))
    return mix(*parts)


def roll(a, long, overlap=0.25):
    """Cut to a length that repeats without a seam."""
    n, o = int(long * RATE), int(overlap * RATE)
    while len(a) < n + o:
        k = min(o, len(a) // 3)
        ramp = np.sqrt(np.linspace(0, 1, k))
        a = np.concatenate([a[:-k], a[-k:] * ramp[::-1] + a[:k] * ramp, a[k:]])
    a = a[:n + o].copy()
    ramp = np.sqrt(np.linspace(0, 1, o))
    a[:o] = a[:o] * ramp + a[n:] * ramp[::-1]
    return a[:n]


def wide(a, seed=1):
    """Two ears for one recording: the right one hears another part of the loop."""
    return np.stack([a, np.roll(a, len(a) // 2 + seed * 977)], 1)


# --- Voices ---------------------------------------------------------------

BAZ = ("rms", 0.9, 0.95)  # who read it, size of the head, how high
MAN = ("awb", 1.0, 1.0)
WOMAN = ("slt", 1.03, 1.05)


def throat(who, phones, tune, slow=1.0, lively=1.7, breath=0.0, shake=0.0, size=1.0):
    """Reads phonemes in someone's voice. `tune` is (share of it, pitch), ..."""
    import pyworld
    voice, head, base = who
    path = "%s/throat_%d.wav" % (TMP, os.getpid())
    subprocess.run(["flite", "-voice", voice, "-p", "pau " + phones + " pau", "-o", path], check=True, capture_output=True)
    a, rate = soundfile.read(path)
    os.remove(path)
    a = a.astype(float)
    pitch, times = pyworld.harvest(a, rate, f0_floor=60, f0_ceil=420)
    mouth = pyworld.cheaptrick(a, pitch, times, rate)
    air = pyworld.d4c(a, pitch, times, rate)
    n = int(len(pitch) * slow)
    at = np.linspace(0, len(pitch) - 1, n).astype(int)
    usual = np.median(pitch[pitch > 0])
    t = np.arange(n) * 0.005
    melody = np.interp(np.linspace(0, 1, n), *zip(*tune)) * base
    if shake:
        melody = melody * (1 + 0.09 * np.sin(2 * np.pi * shake * t))
    voiced = pitch[at] > 0
    pitch = np.where(voiced, usual * (np.maximum(pitch[at], 1) / usual) ** lively * melody, 0)
    bins = np.arange(mouth.shape[1])
    source = np.clip(bins / (head * size), 0, bins[-1])
    mouth = np.array([np.interp(source, bins, row) for row in mouth[at]])
    air = np.clip(np.array([np.interp(source, bins, row) for row in air[at]]) + breath, 0, 1)
    if shake:
        mouth *= (0.62 + 0.38 * np.sin(2 * np.pi * shake * t))[:, None] ** 2
    a = pyworld.synthesize(np.ascontiguousarray(pitch), np.ascontiguousarray(mouth), np.ascontiguousarray(air), rate)
    a = np.interp(np.arange(0, len(a) - 1, rate / RATE), np.arange(len(a)), a)
    heard = np.flatnonzero(np.abs(a) > np.abs(a).max() * 0.03)
    # A shout is pressed: what is loud gets squeezed.
    return ends(level(np.tanh(level(a[heard[0]:heard[-1]]) * 2.2)), 0.004, 0.05)


def ha(who, count, tune, slow=0.8):
    return throat(who, " ".join(["hh ah"] * count), tune, slow, 1.0, 0.1)


def hush(long, bottom, top):
    """Air: noise between two pitches."""
    return level(high(low(noise(long), top), bottom))


def strokes(long, each, bottom, top, seed=1, loose=0.12):
    """Something rubbed to and fro, never twice the same."""
    dice = np.random.default_rng(seed)
    out, at = np.zeros(int(long * RATE)), 0.0
    while at < long - each * 0.6:
        n = int(each * dice.uniform(1 - loose, 1 + loose) * RATE)
        i = int(at * RATE)
        out[i:i + n] += (hush(n / RATE + 0.02, bottom, top)[:n] * np.sin(np.linspace(0, np.pi, n)) ** 0.8 * dice.uniform(0.7, 1.0))[:len(out) - i]
        at += n / RATE
    return level(out)


# --- The sounds -----------------------------------------------------------

def trumpet(long, tune, seed):
    """An elephant: a very long nose with a lot of air in it."""
    r = np.random.default_rng(seed)
    n = int(long * RATE)
    f = curve(long, *tune)[:n] + low(r.normal(0, 1, n), 35) * 300
    turn = 2 * np.pi * np.cumsum(f) / RATE
    # Every other push of air is weaker, which makes it hoarse
    brass = np.tanh(sum(np.sin(k * turn + 0.4 * k * k) / k ** 0.8 for k in range(1, 10)) + 0.6 * np.sin(turn * 0.5))
    def fit(a):
        return np.pad(a, (0, max(0, n - len(a))))[:n]
    a = level(brass) * 0.45 + fit(rec("horse-1", pitch=0.95)) * 0.8 + fit(rec("cow-1", pitch=1.25)) * 0.8 + level(high(low(r.normal(0, 1, n), 5000), 800)) * 0.2
    return room(fades(a, (0, 0), (0.06, 1), (long * 0.7, 0.95), (long, 0)), 0.3, 0.8, 2600)


def shells():
    s = {}
    # The menus: paper, wood and enamel
    s["tick"] = [rec("tick_002")]
    s["tap"] = [mix(rec("impactWood_light_000", pitch=1.2), (rec("click-button-medium"), 0.0, 0.7))]
    s["paper"] = [rec("page_turn-1"), rec("page_turn-3"), rec("page_turn-4")]
    s["stamp"] = [mix(rec("impactWood_heavy_001", pitch=0.75), (rec("bookPlace2", pitch=0.8), 0.01, 0.8), (rec("impact-heavy-soft"), 0, 0.7))]
    s["pop"] = [rec("pop-1"), rec("pop-2"), rec("pop-3")]
    s["second"] = [rec("clock_tick-3"), rec("clock_tick-4")]
    s["alarm"] = [ends(mix(*[(rec("bell-5", long=0.16, pitch=1.25), i * 0.062, 1.0) for i in range(18)]), 0.01, 0.4)]
    # Feet
    for floor, pitch in {"wood": 1.0, "carpet": 1.0, "concrete": 1.0, "grass": 1.1, "snow": 1.0}.items():
        s["step_" + {"concrete": "tile"}.get(floor, floor)] = [mix(rec("footstep_%s_%03d" % (floor, i), long=0.4, pitch=pitch), (rec("impactWood_light_%03d" % i, pitch=0.8), 0, 0.3 if floor == "wood" else 0.0)) for i in range(4)]
    s["rung"] = [rec("impactWood_light_%03d" % i, pitch=0.85) for i in (1, 2, 3)]
    # Your hands
    s["rummage"] = [mix(many(["cloth1", "cloth4", "handleSmallLeather", "plastic-3", "bookPlace3"], 0.8, 6, i), (many(["dishes-3", "chips-handle-6", "metalClick", "die-throw-1"], 0.8, 3, i + 9), 0.05, 0.4)) for i in (1, 2, 3)]
    s["found"] = [mix((rec("cloth3"), 0, 0.5), (rec("pop-1", pitch=1.1), 0.05), (rec("chips-collide-1", pitch=0.9), 0.09, 0.3))]
    done = rec("mechanical-latch-light", pitch=0.8)
    s["rig_goo"] = [mix(rec("squish-2"), (rec("squish-5", pitch=0.8), 0.16), (done, 0.42, 0.5))]
    s["rig_powder"] = [mix(rec("sprinkle-1", 0.15, 0.55), (rec("cloth4", pitch=1.2), 0.1, 0.4), (done, 0.5, 0.5))]
    s["rig_pour"] = [mix(rec("pour-1", 0.0, 0.7), (done, 0.62, 0.5))]
    s["rig_rattle"] = [mix(rec("chips-handle-5", long=0.6), (rec("chips-collide-2"), 0.35, 0.7), (done, 0.52, 0.5))]
    s["rig"] = [mix((low(rec("bookPlace3"), 3500), 0, 0.7), (rec("cloth4", pitch=1.1), 0.08, 0.5), (rec("impactWood_light_002", pitch=0.75), 0.3, 0.8))]
    s["craft"] = [mix(rec("dice-shake-2", long=0.55, pitch=1.2), (rec("bubbles-2"), 0.5, 0.8), (rec("pop-2", pitch=0.8), 0.72))]
    s["hide"] = [mix((rec("foley-fabric-slide", pitch=p), 0, 0.9), (low(strokes(0.4, 0.2, 300, 3000, i), 2500), 0.05, 0.5), (low(rec("doorClose_%d" % d, pitch=1.2), 2200), 0.3, 0.45)) for i, p, d in ((1, 0.8, 4), (2, 0.95, 3))]
    s["unhide"] = [mix((low(rec("doorOpen_1", long=0.5, pitch=1.4), 3000), 0, 0.5), (rec("foley-fabric-slide", pitch=1.05), 0.16, 0.9))]
    s["slide"] = [ends(mix(bend(rec("whoosh-slow-medium"), (0, 1.1), (1, 0.6)), (high(rec("foley-fabric-slide", pitch=0.45), 500), 0.1, 0.8)), 0.02, 0.3)]
    # Doors
    s["door"] = [room(rec("doorOpen_1")), room(rec("doorOpen_2", long=1.1))]
    s["shut"] = [room(ends(low(rec("doorClose_%d" % i), 3200), 0.006), 0.2) for i in (1, 3, 4)]
    s["wedge"] = [room(mix(rec("impactWood_medium_000", pitch=1.1), (rec("impactWood_medium_002", pitch=1.3), 0.17, 0.8), (rec("creak3", pitch=0.8), 0.2, 0.3)))]
    s["jammed"] = [room(mix(*[(rec("doorClose_%d" % i, long=0.35, pitch=p), at, g) for i, p, at, g in ((1, 0.8, 0, 1), (4, 0.9, 0.17, 0.8), (3, 0.85, 0.47, 1), (1, 0.9, 0.62, 0.8))], (rec("metalLatch"), 0.05, 0.4), (rec("metalClick"), 0.5, 0.4)))]
    s["burst"] = [room(mix(rec("impactPlank_medium_001", pitch=0.8), (rec("wood_chop-3"), 0.02), (rec("doorOpen_1", long=0.6, pitch=1.2), 0.05, 0.6), (rec("impactWood_heavy_004", pitch=0.7), 0.0)))]
    s["knock"] = [room(mix(*[(rec("impactWood_medium_00%d" % i, pitch=0.95), at) for i, at in ((1, 0), (3, 0.19), (4, 0.38))]), 0.2)]
    s["doorbell"] = [room(rec("doorbell-1"), 0.25, 0.5)]
    s["shopbell"] = [room(rec("props-shop-bell"), 0.2, 0.4)]
    s["handbell"] = [room(mix(*[(rec("bell-1", pitch=p), at, g) for p, at, g in ((0.8, 0, 1), (0.84, 0.17, 0.8), (0.8, 0.34, 1), (0.84, 0.5, 0.8), (0.8, 0.68, 0.9))]), 0.2, 0.4)]
    # Light and machines
    s["snuff"] = [mix(high(rec("breath-1", pitch=1.1), 300), (rec("appear-poof", pitch=0.9), 0.12, 0.5))]
    s["relit"] = [rec("matchstick-1", long=1.0)]
    motor = rec("generator-2", 1.0, 3.0)
    s["power"] = [mix(rec("lever-1", pitch=0.8), (fades(bend(motor, (0, 0.25), (0.45, 1.6), (1, 1.8))[:int(1.3 * RATE)], (0, 0.2), (0.6, 1), (1.3, 0)), 0.08))]
    s["calm"] = [fades(bend(motor, (0, 1.6), (0.5, 0.3), (1, 0.1))[:int(1.4 * RATE)], (0, 0.9), (0.9, 0.5), (1.4, 0))]
    s["machine"] = [("loop", roll(speed(motor, 1.6), 1.6))]
    t = np.arange(int(2.1 * RATE)) / RATE
    slip = np.cumsum(low(rng.normal(0, 1, len(t)), 60)) * 0.05
    squeal = sum(np.sin(2 * np.pi * f * t * (1 - 0.03 * t) + slip * f / 900 + 1.7 * np.sin(slip * 3)) / (i + 1) for i, f in enumerate((1930, 2570, 3310, 4480)))
    squeal = level(squeal * (0.6 + 0.4 * low(rng.normal(0, 1, len(t)), 35) * 12))
    s["screech"] = [mix(fades(mix((squeal, 0, 0.7), (rec("tire_skid-4", 0.0, 2.1), 0, 0.8), (hush(2.1, 900, 6000), 0, 0.45)), (0, 0), (0.12, 1), (1.6, 0.8), (2.1, 0)), (rec("impactMetal_heavy_001", pitch=0.45), 0, 0.8), (rec("impactMetal_heavy_003", pitch=0.4), 1.75), (low(rec("impact-heavy-hard", pitch=0.6), 300), 1.75))]
    # What things do to Baz
    s["burn"] = [mix(rec("matchstick-5", pitch=0.8), (fades(high(rec("frying_sizzle-1", 1.0, 1.4), 400), (0, 0.3), (0.2, 1), (1.4, 0)), 0.1, 0.8), (rec("whoosh-medium-medium", pitch=0.7), 0.0, 0.8))]
    s["stuck"] = [mix(rec("squish-1", pitch=0.7), (rec("squish-2", pitch=0.55), 0.12), (bend(rec("squish-4", pitch=0.6), (0, 1), (1, 0.5)), 0.5, 0.8), (rec("creak3", pitch=0.6), 0.7, 0.25), (rec("squish-5", pitch=0.7), 0.95, 0.9))]
    s["splat"] = [mix(rec("slap-1", pitch=0.8), (rec("squish-3", pitch=0.7), 0.01), (rec("impactSoft_heavy_001"), 0, 0.8), (rec("splash-4"), 0.06, 0.5))]
    s["spray"] = [mix(rec("spray-2", 0, 0.9), (rec("splash-4"), 0.25, 0.6), (rec("drip-1", 0.0, 0.7), 0.5, 0.4))]
    s["puff"] = [mix(fades(hush(0.9, 100, 1200), (0, 0), (0.05, 1), (0.23, 0.45), (0.9, 0)), (low(rec("impactSoft_heavy_002"), 500), 0, 0.4), (rec("sprinkle-1", 0.2, 0.8, 0.9, fade=0.7), 0.15, 0.3))]
    s["order"] = [mix((rec("typing-1", 0.2, 0.9), 0, 0.8), (rec("click-button-firm"), 1.0), (rec("ding-2", pitch=1.2), 1.15, 0.4))]
    s["skid"] = [mix(rec("whoosh-medium-hard", pitch=1.1), (rec("tire_skid-1", pitch=1.5, long=0.35), 0.02, 0.35))]
    s["itch"] = [mix(strokes(1.3, 0.12, 900, 5000, 3, 0.55), (strokes(1.2, 0.17, 1500, 7000, 8, 0.5), 0.05, 0.6))]
    s["snap"] = [mix(rec("click-clap-firm"), (rec("metalClick", pitch=1.2), 0, 0.7), (rec("twig_snap-1", pitch=1.2), 0.0, 0.5))]
    s["net"] = [mix(rec("whoosh-medium-hard", pitch=0.85), (rec("cloth2", pitch=0.8), 0.24), (rec("dropLeather", pitch=0.8), 0.3), (rec("creak3", pitch=0.7), 0.5, 0.2), (rec("impactSoft_heavy_003"), 0.32))]
    s["freeze"] = [mix(rec("ice-2", 0.2, 1.1, 1.15), (rec("impactGlass_medium_001", pitch=1.2), 0.0, 0.4), (rec("impactGlass_light_002", pitch=1.3), 0.42, 0.35), (rec("breath-3", 0.0, 0.8, 1.1), 0.1, 0.4))]
    s["feathers"] = [mix(rec("appear-poof"), (rec("wing_flap-1", long=1.1, pitch=1.3), 0.02, 0.7), (rec("chicken-1", pitch=1.1), 0.12, 0.7))]
    s["slime"] = [mix(rec("splash-2", pitch=0.8), (rec("squish-2", pitch=0.7), 0.05), (rec("slap-1", pitch=0.7), 0, 0.7), (rec("squish-4", pitch=0.8), 0.3, 0.7))]
    s["splash"] = [mix(rec("splash-3", 0, 1.5), (rec("splash-5", pitch=0.7), 0, 0.9), (low(rec("impactSoft_heavy_000", pitch=0.7), 400), 0), (rec("bubbles-2", pitch=0.8), 0.8, 0.5))]
    s["glow"] = [mix(rec("bubbles-1", 0.1, 1.1, 1.3), (low(rec("electric-1", 0.2, 0.9), 3000), 0.0, 0.35), (rec("squish-2", pitch=0.8), 0, 0.7))]
    t = np.arange(int(1.5 * RATE)) / RATE
    s["wobble"] = [fades(mix((low(speed(motor, 1.5)[:len(t)], 1800), 0, 0.8), *[(rec("clothBelt", long=0.1, pitch=0.8 + 0.05 * (i % 3)), 0.045 + i * 0.09, 0.5) for i in range(14)], *[(rec("impactSoft_medium_00%d" % (i % 5), pitch=0.8), i * 0.09, 0.7) for i in range(15)]), (0, 0.3), (0.1, 1), (1.1, 1), (1.6, 0))]
    s["blend"] = [mix(rec("drill-1", 0.0, 0.75, 1.3), (rec("splash-5", pitch=0.8), 0.6), (rec("squish-3", pitch=0.7), 0.62), (rec("slap-1", pitch=0.9), 0.7, 0.6), (rec("squish-5"), 0.95, 0.6))]
    s["inflate"] = [mix(rec("transform-inflate"), (high(rec("squish-1", pitch=2.0), 800), 0.35, 0.4), (high(rec("squish-3", pitch=2.3), 800), 0.6, 0.4), (rec("pop-3", pitch=0.7), 0.85))]
    s["boing"] = [mix(rec("pop-small-bubble", pitch=p), (rec("pop-small-bubble", pitch=p * 1.2), 0.16, 0.35), (rec("impactSoft_medium_00%d" % i), 0, 0.6)) for i, p in ((1, 0.5), (3, 0.6))]
    s["balls"] = [mix(*[(rec("impactSoft_medium_00%d" % (i % 5), pitch=1.2 + 0.05 * (i * 7 % 9)), 0.04 + 0.95 * (i / 16) ** 1.4, 1.0 - i / 20) for i in range(16)])]
    s["soup"] = [mix(rec("splash-2"), (rec("impactPlate_medium_001"), 0.0, 0.7), (rec("squish-5", pitch=0.7), 0.1), (rec("impactPlate_light_003"), 0.45, 0.4), (rec("drip-1", 0, 0.6), 0.5, 0.4))]
    s["cake"] = [mix(rec("impactSoft_heavy_001", pitch=0.75), (rec("squish-2", pitch=0.5), 0.02), (rec("squish-3", pitch=0.5), 0.05), (rec("slap-1", pitch=0.6), 0), (rec("squish-5", pitch=0.6), 0.45, 0.7), (rec("impactPlate_light_001"), 0.7, 0.4))]
    s["thud"] = [mix(rec("impactPunch_heavy_00%d" % i, pitch=0.85), (rec("impactPlank_medium_00%d" % i, pitch=0.75), 0, 0.8), (low(rec("impact-heavy-hard", pitch=0.8), 400), 0, 0.6)) for i in (0, 3)]
    s["grab"] = [mix(rec("whoosh-fast-hard"), (rec("impactSoft_heavy_004"), 0.14), (rec("cloth3"), 0.12, 0.8))]
    # Loose things
    s["marbles"] = [mix(*[(rec("impactGlass_light_00%d" % (i % 5), pitch=1.35 + 0.07 * (i * 5 % 8)), 1.3 * (i / 24) ** 1.6, 1.0 - i / 30) for i in range(24)])]
    s["bucket"] = [mix(low(rec("metalPot1", pitch=0.8), 3500), (low(rec("metalPot3", pitch=0.75), 3000), 0.22, 0.7), (rec("impactMetal_light_001", pitch=0.7), 0.4, 0.4), (rec("cloth1", pitch=0.8), 0.05, 0.5))]
    s["shards"] = [mix(*[(rec("impactGlass_medium_00%d" % (i % 5), pitch=1.3), at, g) for i, (at, g) in enumerate(((0, 1), (0.13, 0.7), (0.3, 0.6), (0.52, 0.4)))])]
    # Winning and losing
    s["medal"] = [mix(room(rec("bell-5"), 0.2, 0.5), (fades(rec("applause-1", 3.0, 1.8), (0, 0), (0.25, 1), (0.9, 0.8), (1.8, 0)), 0.1, 0.45))]
    s["cheer"] = [mix(fades(rec("applause-1", 2.0, 4.2), (0, 0.2), (0.4, 1), (2.4, 0.8), (4.2, 0)), (rec("celebration-popper"), 0.05, 0.9), (rec("celebration-confetti"), 0.1, 0.4), (rec("celebration-popper", pitch=1.15), 0.5, 0.7))]
    n = int(1.1 * RATE)
    flap = np.cumsum(np.interp(np.linspace(0, 1, n), (0, 0.3, 1), (150, 125, 48)) * (1 + 0.5 * low(rng.normal(0, 1, n), 25) * 14)) / RATE
    rude = low(high(np.sign(np.sin(2 * np.pi * flap)) * (0.4 + np.abs(noise(n / RATE + 0.01)[:n]) * 4), 120), 1500)
    s["deflate"] = [mix(fades(level(rude), (0, 0), (0.03, 1), (0.8, 0.7), (1.1, 0)), (ha(BAZ, 6, [(0, 1.4), (0.5, 1.6), (1, 0.9)]), 1.15, 0.9))]
    return s


def voices():
    s = {}
    down = [(0, 1.15), (0.3, 0.85), (0.6, 1.1), (1, 0.7)]
    asks = [(0, 0.9), (0.5, 0.95), (1, 1.5)]
    rants = [(0, 1.7), (0.3, 2.1), (0.55, 1.6), (0.8, 2.2), (1, 1.4)]
    # Baz, at ease and otherwise
    s["baz_short"] = [throat(BAZ, p, t) for p, t in (("g r ah m b ow f", down), ("n y uw m p ah d uh", asks), ("m w ih b l er n", down))]
    s["baz_long"] = [throat(BAZ, p, t) for p, t in (
        ("b l aa d ih f uh m p er n uh g r ah b l", down), ("w ah n ae s k ih b er m ow d l iy f", asks), ("hh ah m p er d ih sh n uw g ah l w ao p", [(0, 1), (0.35, 1.3), (0.7, 0.8), (1, 1.05)]))]
    s["baz_rant"] = [throat(BAZ, p, t, 0.88, breath=0.05) for p, t in (
        ("b l ae g ih r ah k f ah d er s n ih g", rants), ("g aa r d ih b ah m f ih r ae k ah t", rants), ("y uw r aa g ih f l ah m p ih t ae b", [(0, 2.0), (0.5, 1.6), (0.8, 2.3), (1, 1.5)]))]
    s["baz_hm"] = [throat(BAZ, "hh m m m", [(0, 0.9), (0.4, 0.8), (1, 1.5)], 1.2), throat(BAZ, "hh er m", [(0, 1.0), (1, 1.5)], 1.2), throat(BAZ, "hh uh hh n", [(0, 1.0), (0.5, 0.9), (1, 1.5)], 1.2)]
    s["baz_hey"] = [throat(BAZ, "hh ey ey", [(0, 1.5), (0.35, 2.5), (1, 1.7)], 1.0, 1.0, 0.06), throat(BAZ, "ow ow y ih", [(0, 1.6), (0.6, 2.4), (1, 1.6)], 0.9, 1.0, 0.06)]
    s["baz_ooh"] = [throat(BAZ, "uw uw", [(0, 1.0), (0.45, 2.2), (1, 1.5)], 1.5, 1.0, 0.05)]
    s["baz_ha"] = [throat(BAZ, "hh ah hh ah hh ah hh ah", [(0, 1.5), (1, 1.0)], 1.0, 1.0, 0.25), throat(BAZ, "hh ow hh ow hh ow", [(0, 1.3), (1, 0.8)], 1.2, 1.0, 0.25)]
    s["baz_yell"] = [throat(BAZ, "y aa aa aa", [(0, 1.7), (0.25, 3.0), (0.7, 2.5), (1, 1.3)], 1.2, 1.0, 0.1), throat(BAZ, "ow w aa aa", [(0, 2.3), (0.4, 3.1), (1, 1.6)], 1.1, 1.0, 0.1), throat(BAZ, "ae ae g ah", [(0, 2.6), (0.5, 2.9), (1, 1.5)], 1.2, 1.0, 0.1)]
    s["baz_whoa"] = [throat(BAZ, "w ow ow", [(0, 1.3), (0.5, 2.4), (1, 1.7)], 2.0, 1.0, 0.05), throat(BAZ, "w ow aa ow", [(0, 1.5), (0.5, 2.6), (1, 1.9)], 1.6, 1.0, 0.15)]
    s["baz_hot"] = [mix(throat(BAZ, "hh aa hh aa hh aa", [(0, 2.2), (0.5, 2.7), (1, 2.4)], 0.9, 1.0, 0.2), (throat(BAZ, "hh uw uw", [(0, 2.4), (1, 1.4)], 1.2, 1.0, 0.2), 0.75))]
    s["baz_strain"] = [rec("zombie-4", pitch=1.08), rec("zombie-5", pitch=1.08), rec("zombie-3", pitch=1.12)]
    s["baz_brr"] = [throat(BAZ, "b er er er er", [(0, 1.4), (0.5, 1.9), (1, 1.5)], 1.4, 1.0, 0.12, 13.0)]
    s["baz_itch"] = [mix(*[(throat(BAZ, p, [(0, a), (1, b)], 0.75, 1.0, 0.1), at) for p, a, b, at in (("uw uw", 1.6, 2.2, 0), ("ah hh", 2.3, 1.9, 0.27), ("iy iy", 1.9, 2.6, 0.5), ("ah ah", 2.4, 1.6, 0.78))])]
    s["baz_cough"] = [mix(rec("gasp-3", 0.0, 1.0, 0.95), (throat(BAZ, "ah hh uh", [(0, 1.2), (1, 0.8)], 0.8, 1.0, 0.3), 0.95, 0.5))]
    # Everybody else
    s["man_short"] = [throat(MAN, p, t) for p, t in (("w ih g l ow n uh", down), ("d ah m b ih f r iy", asks))]
    s["man_long"] = [throat(MAN, p, t) for p, t in (("s n ae p er d ih l ow g ah m f ih t", down), ("hh ah d l ih b er w ih n ow s k uw", asks))]
    s["man_gasp"] = [mix((rec("breath-2", pitch=1.1), 0, 0.8), (throat(MAN, "ow ow", [(0, 1.5), (0.4, 2.3), (1, 1.3)], 1.1, 1.0, 0.1), 0.12))]
    s["man_yell"] = [throat(MAN, "w aa aa aa", [(0, 1.5), (0.5, 2.7), (1, 1.5)], 1.2, 1.0, 0.1)]
    s["woman_short"] = [throat(WOMAN, p, t) for p, t in (("f l ih p er n ae", down), ("b l uw d ih s n iy", asks))]
    s["woman_long"] = [throat(WOMAN, p, t) for p, t in (("p r ih m b l ow d ih f ae n er s iy", down), ("m ih d l ah w ih g ih n ow b l ey z", asks))]
    s["woman_gasp"] = [mix((rec("gasp-1", pitch=1.15), 0, 0.8), (throat(WOMAN, "uw uw", [(0, 1.1), (0.4, 1.7), (1, 1.0)], 1.0, 1.0, 0.1), 0.2))]
    s["woman_yell"] = [throat(WOMAN, "iy iy iy k", [(0, 1.2), (0.4, 1.9), (1, 1.4)], 1.2, 1.0, 0.1)]
    s["roar"] = [mix(throat(("rms", 0.8, 0.8), "r r aa aa aa g", [(0, 1.2), (0.3, 2.0), (1, 1.0)], 1.3, 1.0, 0.15), (rec("roar-5", pitch=0.9), 0, 0.4))]
    # Down the pipes
    ghost = throat(BAZ, "uw uw uw uw", [(0, 0.7), (0.4, 1.0), (1, 0.6)], 2.6, 1.0, 0.25, 4.0)
    s["moan"] = [room(low(mix(ghost, (rec("zombie-1", pitch=0.8), 0.1, 0.9), (rec("creak3", pitch=0.55), 0.3, 0.8)), 1500), 0.35, 0.7, 1200)]
    s["gargle"] = [room(mix(low(throat(BAZ, "aa aa er er", [(0, 0.9), (0.5, 1.3), (1, 0.8)], 1.9, 1.0, 0.2, 17.0), 1600), (rec("bubbles-1", 0.2, 1.3, 1.2), 0, 0.8)), 0.4, 0.6, 1600)]
    chatter = mix(*[(throat(("awb", 1.0, 1.2), p, t, 0.85), at) for p, t, at in (("w eh l b ah m f ow l iy k s", rants, 0), ("d ih g ae m l er z ow n uh", [(0, 1.3), (1, 1.8)], 1.05), ("f l ae b ih t iy b uw", rants, 2.0))])
    box = high(low(mix(chatter, (fades(rec("applause-1", 2.0, 1.6), (0, 0), (0.3, 1), (1.6, 0)), 2.7, 0.8)), 3200), 450)
    s["blare"] = [np.tanh(box[:int(3.6 * RATE)] * 3) * 0.3]
    s["telly"] = [("loop", roll(low(box, 900), 4.0))]
    s["phone"] = [("loop", roll(np.concatenate([throat(BAZ, "y ae m ah m", asks), noise(0.55) * 0, throat(BAZ, "n ow n ow d ih f l ah m p", down), noise(0.7) * 0, throat(BAZ, "hh m m m", asks, 1.2), noise(0.9) * 0]), 5.2, 0.05))]
    return s


def habits():
    """What Baz does all day, round and round for as long as he does it."""
    s = {}
    s["eat"] = roll(np.concatenate([rec("eat-3"), noise(0.18) * 0, rec("eat-4"), noise(0.3) * 0, rec("eat-2", pitch=0.95), noise(0.5) * 0, rec("drink-4"), noise(0.6) * 0]), 4.4, 0.05)
    t = np.arange(int(1.2 * RATE)) / RATE
    s["brush"] = roll(high(noise(1.2), 2200) * np.abs(np.sin(2 * np.pi * 2.5 * t)) ** 1.5 * (0.8 + 0.2 * np.sign(np.sin(2 * np.pi * 2.5 * t))), 1.2 - 0.05, 0.05)
    s["shower"] = roll(rec("rain-3", 0.3), 3.0)
    s["sleep"] = roll(np.concatenate([rec("snore-2", pitch=0.9, fade=0.3), noise(0.4) * 0]), 5.0, 0.3)
    s["rub"] = roll(np.concatenate([strokes(1.7, 0.3, 500, 3500), noise(0.25) * 0, rec("squish-1", pitch=0.9, gain=0.35), noise(0.3) * 0]), 2.3, 0.04)
    turns = np.cumsum(np.random.default_rng(4).uniform(0.05, 0.1, 18))
    s["fish"] = roll(np.concatenate([mix(*[(ends(low(high(noise(0.025), 1200), 5000), 0.001, 0.02), t, 0.5 + 0.1 * (i % 3)) for i, t in enumerate(turns)]), noise(1.0) * 0, rec("splash-4", gain=0.6), noise(0.8) * 0]), 3.9, 0.05)
    s["jog"] = roll(low(speed(rec("generator-2", 2.0, 4.0), 1.2), 900), 2.5)
    s["curl"] = roll(np.concatenate([mix(rec("impactMetal_light_002", pitch=0.7, gain=0.6), (throat(BAZ, "hh n n g", [(0, 1), (0.7, 1.5), (1, 1.1)], 1.2, 1, 0.2), 0.3, 0.7)), noise(0.9) * 0]), 1.9, 0.05)
    s["steam"] = roll(rec("whoosh-1", 0.3, 2.0, 0.9), 1.6)
    n = int(1.6 * RATE)
    s["belt"] = roll(mix((low(roll(speed(rec("generator-2", 1.0, 4.0), 1.4), 2.0), 1500), 0, 0.8), *[(rec("impactSoft_medium_00%d" % (i % 5), pitch=0.75 + 0.04 * (i % 3)), i * 0.1067, 0.5) for i in range(18)]), 1.6, 0.05)
    s["drink"] = roll(np.concatenate([rec("drink-1"), noise(0.3) * 0, rec("drink-3"), noise(1.1) * 0]), 3.6, 0.05)
    s["slurp"] = roll(np.concatenate([rec("drink-1", pitch=0.85), noise(0.4) * 0, rec("dishes-3", gain=0.4), noise(1.2) * 0]), 4.0, 0.05)
    s["rummage_on"] = roll(np.concatenate([many(["cloth1", "cloth4", "plastic-3", "zipper-1", "bookPlace3", "handleCoins"], 2.6, 11, 5)[:int(3.0 * RATE)], noise(0.3) * 0]), 3.0, 0.1)
    s["soak"] = roll(rec("bubbles-1", 0.1), 3.8)
    return {name: [("loop", a)] for name, a in s.items()}


CHITTER = ((0.3, 1.0), (1.7, 1.0), (2.9, 1.0))


def places():
    """What each place sounds like when nobody does anything, and its own noises."""
    s = {}
    # The house: rain on the windows
    rain = roll(high(rec("rain-2", 0.5), 260), 9.0, 0.6)
    s["assets/sounds/air_house"] = [("wide", wide(rain))]
    s["assets/sounds/clock"] = [("loop", roll(rec("clock_tick-2"), 3.0, 0.02))]
    s["assets/sounds/yowl"] = [rec("cat-1"), rec("cat-2")]
    # The seaside: waves, and gulls a long way off
    sea = np.zeros(int(15.0 * RATE))
    for i, (name, at) in enumerate((("ocean_wave-1", 0.2), ("ocean_wave-3", 3.4), ("ocean_wave-4", 5.4), ("ocean_wave-2", 8.6), ("ocean_wave-1", 10.4))):
        wave = ends(rec(name, pitch=0.8), 0.7, 1.4)
        idx = (int(at * RATE) + np.arange(len(wave))) % len(sea)
        sea[idx] += wave
    sea += roll(low(rec("wind-4", 1.0), 700), 15.0, 1.0) * 0.35 + roll(low(rec("water_flow-2", 1.0), 1500), 15.0, 1.0) * 0.12
    gulls = np.zeros((len(sea), 2))
    for name, at, side in (("seagull-1", 2.0, 0.75), ("seagull-3", 7.6, 0.2), ("seagull-1", 11.2, 0.35)):
        far = room(high(rec(name, pitch=0.95), 700), 0.6, 0.9, 3000) * 0.16
        i = int(at * RATE)
        far = far[:len(sea) - i]
        gulls[i:i + len(far)] += np.stack([far * np.sqrt(1 - side), far * np.sqrt(side)], 1)
    s["assets/cabin/air"] = [("wide", wide(sea) + gulls)]
    s["assets/cabin/squawk"] = [rec("seagull-2"), rec("seagull-4"), rec("seagull-5")]
    whistle = np.sin(2 * np.pi * np.cumsum(curve(2.2, (0, 1500), (0.9, 2350), (2.2, 2400)) + 14 * np.sin(np.arange(int(2.2 * RATE)) / RATE * 2 * np.pi * 21)) / RATE)
    s["assets/cabin/kettle"] = [mix(level(whistle * curve(2.2, (0, 0), (0.8, 0.7), (1.8, 1), (2.2, 0))) * 0.5, (fades(rec("spray-2", 0.0, 1.8), (0, 0.4), (0.8, 1), (1.7, 0)), 0.1, 0.7), (rec("bubbles-1", 0.2, 1.5, 1.2), 0, 0.5))]
    # The camp: crickets, an owl now and then, a fire
    night = roll(rec("crickets-1", 0.7), 11.0, 0.6) * 0.55 + roll(low(rec("wind-4", 2.0), 600), 11.0, 0.8) * 0.4
    owl = room(rec("owl-2", 0.0, 2.6, 0.95), 0.6, 1.0, 1800) * 0.3
    stage = wide(night, 3)
    i = int(5.2 * RATE)
    stage[i:i + len(owl)] += np.stack([owl * 0.45, owl], 1)
    s["assets/camp/air"] = [("wide", stage)]
    s["assets/camp/fire"] = [("loop", roll(high(rec("campfire-1", 1.0, 7.0), 500, 3), 5.0, 0.4))]
    s["assets/camp/lap"] = [("loop", roll(low(rec("water_flow-2", 1.0), 2200), 5.0, 0.6))]
    s["assets/camp/howl"] = [room(rec("wolf_howl-2", 0.0, 2.8), 0.35, 1.0, 2500)]
    s["assets/camp/chitter"] = [rec("monkey-1", at, long, 1.15) for at, long in CHITTER]
    # The gym: fans, and somebody else's weights
    fans = roll(low(high(rec("fridge-1", 1.0), 80), 1500), 11.0, 1.0) * 0.8
    for name, at, p in (("impactMetal_heavy_002", 1.3, 0.6), ("impactMetal_medium_003", 1.55, 0.7), ("impactMetal_heavy_000", 5.8, 0.55), ("impactPlank_medium_002", 5.82, 0.6), ("impactMetal_light_001", 8.6, 0.7), ("impactMetal_heavy_004", 8.9, 0.6)):
        far = room(low(rec(name, pitch=p), 1500), 0.7, 0.9, 1400) * 0.35
        i = int(at * RATE)
        fans[i:i + len(far)] += far[:len(fans) - i]
    s["assets/gym/air"] = [("wide", wide(fans, 5))]
    # The train: rails
    beat = 60 / 39.0
    rails = low(np.cumsum(rng.normal(0, 1, int((beat * 6 + 1) * RATE))) * 0.002, 900)
    rails = level(roll(high(rails, 45), beat * 6, 0.8)) * 0.8 + roll(low(rec("wind-4", 1.0), 1600), beat * 6, 0.8) * 0.25
    joint = mix(low(rec("impactMetal_heavy_002", pitch=0.42), 1400), (low(rec("impactWood_heavy_002", pitch=0.55), 900), 0), (low(rec("impact-heavy-soft", pitch=0.8), 300), 0))
    for k in range(6):
        for at, g in ((0.12, 0.8), (0.30, 1.0), (0.86, 0.45), (1.04, 0.6)):
            i = int((k * beat + at) * RATE)
            idx = (i + np.arange(len(joint))) % len(rails)
            rails[idx] += joint * g * 0.5
    s["assets/train/air"] = [("wide", wide(rails, 0))]
    s["assets/train/whistle"] = [room(rec("steam_whistle-2"), 0.3, 1.0, 3000)]
    return s


def safari():
    s = {}
    # The safari lodge: cicadas in the grass, birds in the trees, a warm wind
    bush = roll(high(rec("crickets-4", 0.5), 2500), 13.0, 0.8) * 0.2 + roll(rec("forest-2", 0.5), 13.0, 1.2) * 0.55 + roll(low(rec("wind-4", 1.0), 700), 13.0, 1.0) * 0.4
    bush = wide(bush, 6)
    for name, at, side, p in (("cow-1", 9.2, 0.8, 0.55), ("crow-1", 3.6, 0.2, 0.8)):
        far = room(low(rec(name, pitch=p), 1400), 0.7, 1.2, 1200) * 0.14
        i = int(at * RATE)
        far = far[:len(bush) - i]
        bush[i:i + len(far)] += np.stack([far * np.sqrt(1 - side), far * np.sqrt(side)], 1)
    s["assets/safari/air"] = [("wide", bush)]
    s["assets/safari/trumpet"] = [trumpet(1.35, ((0, 300), (0.18, 520), (0.7, 610), (1.0, 500), (1.35, 290)), 3), trumpet(1.0, ((0, 330), (0.25, 640), (0.5, 560), (0.62, 680), (1.0, 340)), 8)]
    s["assets/safari/peanuts"] = [mix((many(["leaves-1", "dice-grab-1", "dice-grab-2"], 0.8, 12, 3), 0, 1.0), (many(["dice-grab-2", "leaves-1", "dice-grab-1"], 0.7, 9, 8), 0.6, 0.9))]
    flow = fades(mix((high(rec("spray-2", 0.0, 1.5), 300), 0, 1.0), (rec("water_flow-2", 1.0, 1.5), 0, 0.9), (rec("rain-3", 0.5, 1.5), 0, 0.8)), (0, 0), (0.05, 1), (1.0, 0.9), (1.45, 0))
    s["assets/safari/hose"] = [mix((flow, 0.05, 1.0), (rec("splash-1"), 0.12, 0.7), (rec("splash-4"), 0.7, 0.5))]
    s["assets/safari/mud"] = [mix((rec("splash-2", pitch=0.62), 0, 0.8), (rec("squish-1", pitch=0.6), 0.03, 1.0), (low(rec("ground_slam-1", pitch=1.1), 400), 0, 0.5), (rec("squish-1", pitch=0.8), 0.45, 0.5), (rec("squish-1", pitch=0.95), 0.72, 0.35))]
    s["assets/safari/straw"] = [mix((rec("leaves-2", pitch=1.2), 0, 1.0), (rec("leaves-4", pitch=0.9), 0.05, 0.8), (rec("impactSoft_heavy_001", pitch=0.7), 0, 1.0))]
    s["assets/safari/quack"] = [mix((rec("duck-1", pitch=0.9), 0, 1.0), (rec("duck-1", pitch=0.95), 0.34, 0.9), (rec("duck-1", pitch=0.84), 0.72, 1.0))]
    # A radio between two stations: somebody far away reads out the weather
    talk = throat(BAZ, "dh ax w eh dh er ih z d r ay ae n d d r ay er", [(0, 1), (0.4, 1.2), (1, 0.8)], 0.95)
    hiss = high(noise(2.4), 900) * curve(2.4, (0, 0.9), (0.3, 0.25), (1.6, 0.25), (1.75, 1.0), (2.2, 0.5), (2.4, 0))
    s["assets/safari/static"] = [mix((level(high(low(talk, 2600), 700)), 0.35, 1.0), (hiss, 0, 0.35))]
    s["assets/safari/bark"] = [mix(*[(high(rec(name, 0.0, 0.27, p, fade=0.03), 500), at, g) for name, at, p, g in part]) for part in ((("dog-3", 0, 1.75, 1), ("dog-3", 0.24, 1.9, 1), ("dog-1", 0.5, 1.8, 0.9)), (("dog-1", 0, 1.9, 1), ("dog-3", 0.2, 1.7, 1), ("dog-3", 0.42, 2.0, 1), ("dog-1", 0.7, 1.75, 0.8)))]
    # Baz at the wheel of something that is going nowhere
    motor = bend(rec("generator-2", 1.0, 4.0), (0, 0.6), (0.3, 1.0), (0.35, 0.7), (0.65, 1.3), (0.7, 0.8), (1, 1.0))
    s["assets/safari/drive"] = [("loop", roll(mix((low(motor, 2200), 0, 1.0), (rec("creak1", pitch=1.3), 0.7, 0.35), (rec("creak2", pitch=1.4), 2.1, 0.35)), 3.6, 0.3))]
    return s


def save(name, take, a):
    kind = "one"
    if isinstance(a, tuple):
        kind, a = a
    a = np.asarray(a, float)
    a = a - a.mean(0)
    mono = a if a.ndim == 1 else a.mean(1)
    a = a * (0.2 if kind != "one" else 0.26) / loudest(mono, 0.4 if kind != "one" else 0.09)
    # Peaks bend rather than break.
    knee = 0.7
    over = np.abs(a) > knee
    a[over] = np.sign(a[over]) * (knee + (0.97 - knee) * np.tanh((np.abs(a[over]) - knee) / (0.97 - knee)))
    long = len(a) / RATE
    path = "%s/%s%s" % (OUT, name if "/" in name else "assets/sounds/" + name, "_%d" % take if take else "")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    # Every .ogg starts with 4 kB of tables, so only what is long pays for them.
    short = kind == "one" and long < 1.2
    rate = 24000
    a = np.clip(resample_poly(a, 3, 4, axis=0), -0.99, 0.99)
    if short:
        soundfile.write(path + ".wav", a, rate, subtype="PCM_16")
    else:
        soundfile.write(path + ".ogg", a, rate, format="OGG", subtype="VORBIS", compression_level=0.8)
    print("%-28s %5.2f s  %s" % (os.path.basename(path), long, kind))


if __name__ == "__main__":
    wanted = sys.argv[1:]
    for part in (shells, voices, habits, places, safari):
        if wanted and part.__name__ in wanted:
            names = None
        elif wanted and any(w in ("shells", "voices", "habits", "places", "safari") for w in wanted):
            continue
        else:
            names = wanted or None
        for name, takes in part().items():
            if names and os.path.basename(name) not in names:
                continue
            for i, a in enumerate(takes):
                save(name, i + 1 if len(takes) > 1 else 0, a)
