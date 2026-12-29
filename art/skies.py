"""Pieces that the painted skies share: soft clouds that catch the light, a sun
or a moon, stars, mountains with a lit side, and water that holds it all."""
import numpy as np
from PIL import Image

W, H = 4096, 1536


def grid():
    return np.meshgrid(np.arange(W), np.arange(H))


def blend(stops):
    """Colours down the picture: (row, (r, g, b)), ..."""
    ys = np.arange(H)
    img = np.zeros((H, W, 3))
    for c in range(3):
        img[..., c] = np.interp(ys, [s[0] for s in stops], [s[1][c] for s in stops])[:, None]
    return img


def noise(g, wide, tall, octaves=6, fall=1.8):
    """Smooth noise around 0, about 1 either way."""
    from scipy.ndimage import zoom
    out = np.zeros((H, W))
    for k in range(octaves):
        a, b = tall * 2 ** k, wide * 2 ** k
        out += zoom(g.normal(size=(a + 1, b + 1)), (H / (a + 1), W / (b + 1)), order=3)[:H, :W] / fall ** k
    return out / out.std()


def mix(img, color, k):
    return img * (1 - k[..., None]) + np.asarray(color, float) * k[..., None]


def add(img, color, k):
    return img + np.asarray(color, float) * k[..., None]


def clouds(img, g, at, lit, dark, amount=0.0, band=(0, 900), wide=4, tall=9, thick=1.0, soft=3, warp=60, octaves=7):
    """Banks of cloud whose edges facing the light at (x, y) burn."""
    from scipy.ndimage import gaussian_filter, map_coordinates
    X, Y = grid()
    n = noise(g, wide, tall, octaves, 1.75)
    if warp:  # curls, instead of plain blots
        wx, wy = noise(g, 9, 12, 4), noise(g, 9, 12, 4)
        n = map_coordinates(n, [Y + wy * warp * 0.4, X + wx * warp], order=1, mode="reflect")
    n = gaussian_filter(n, soft)
    top, low = band
    shape = np.clip((Y - top) / 160.0, 0, 1) * np.clip((low - Y) / 200.0, 0, 1)
    k = np.clip((n + amount) * 0.75, 0, 1) ** 0.8 * shape * thick
    # Lit where the cloud gets thinner on the way to the light
    dx, dy = at[0] - X, at[1] - Y
    ln = np.hypot(dx, dy) + 1
    gy, gx = np.gradient(gaussian_filter(n, 4))
    edge = np.clip(0.42 - (gx * dx + gy * dy) / ln * (34 + soft * 3), 0, 1)
    near = np.exp(-ln / 1500)
    tone = np.clip(edge * (0.35 + 0.9 * near), 0, 1)[..., None]
    color = np.asarray(dark, float) * (1 - tone) + np.asarray(lit, float) * tone
    k = np.clip(k, 0, 0.97)[..., None]
    return img * (1 - k) + color * k, k[..., 0]


def shelf(img, g, at, low, colors, ragged=130, tilt=-0.03):
    """The underside of a storm: billows upon billows, dark where they are deep
    and glowing where they face the light at (x, y) below them. `colors` run
    from the dark to the lit side."""
    from scipy.ndimage import gaussian_filter, map_coordinates
    X, Y = grid()
    wx, wy = noise(g, 5, 7, 5), noise(g, 5, 7, 5)
    form = np.zeros((H, W))
    # Rounded lumps in several sizes, flatter towards the horizon
    for k, (a, b, w) in enumerate(((3, 6, 1.0), (7, 15, 0.55), (17, 38, 0.3), (40, 90, 0.11), (90, 190, 0.05))):
        n = np.abs(noise(g, a, b, 2))
        n = map_coordinates(n, [np.clip(Y + wy * 34, 0, H - 1), np.clip(X + wx * 60, 0, W - 1)], order=1)
        form += gaussian_filter(n, 5 / (k * 0.5 + 1)) * w
    form /= form.std()
    dx, dy = at[0] - X, at[1] - Y
    ln = np.hypot(dx, dy) + 1
    gy, gx = np.gradient(gaussian_filter(form, 3))
    slope = -(gx * dx * 0.7 + gy * dy) / ln * 26
    near = np.exp(-ln / 1500)
    tone = 0.3 + 0.24 * np.tanh(slope * 1.3) + 0.09 * (form - form.mean())
    tone += near * 0.62 + np.clip((Y - low * 0.35) / low, 0, 1) * 0.16
    tone = np.clip(tone, 0, 1)
    ramp = np.linspace(0, 1, len(colors))
    color = np.stack([np.interp(tone, ramp, [c[i] for c in colors]) for i in range(3)], -1)
    edge = low + (gaussian_filter(form - form.mean(), 6) * 0.6 + wx * 0.35) * ragged + (X - at[0]) * tilt
    k = np.clip((edge - Y) / 150, 0, 1)
    k = (k * k * (3 - 2 * k))[..., None] * 0.985
    return img * (1 - k) + color * k


def orb(img, at, size, color, halo, reach, power=0.7, veil=None):
    """The sun or the moon, and the air around it."""
    X, Y = grid()
    d = np.hypot(X - at[0], Y - at[1])
    open_ = 1 if veil is None else (1 - veil * 0.75)
    img = mix(img, halo, np.clip((np.exp(-d / reach) * power + np.exp(-d / (reach * 3.4)) * power * 0.35) * open_, 0, 1))
    return mix(img, color, np.clip((size - d) / 2.5, 0, 1) * (1 if veil is None else np.clip(1.15 - veil, 0, 1)))


def rays(img, at, color, seed, power=0.2, reach=1700, fan=(0, 3.14)):
    """Shafts of light through gaps in the cloud."""
    X, Y = grid()
    a, d = np.arctan2(Y - at[1], X - at[0]), np.hypot(X - at[0], Y - at[1])
    g = np.random.default_rng(seed)
    beam = sum(np.sin(a * f + g.uniform(0, 6.3)) / (i + 1.6) for i, f in enumerate((17, 29, 47, 71)))
    k = np.clip(beam * 0.9 + 0.1, 0, 1) * np.exp(-d / reach) * np.clip(d / 260, 0, 1) * power
    k *= np.clip((a - fan[0]) / 0.25, 0, 1) * np.clip((fan[1] - a) / 0.25, 0, 1)
    return mix(img, color, k)


def stars(img, seed, low, n=1700, power=1.0):
    from scipy.ndimage import gaussian_filter
    g = np.random.default_rng(seed)
    s = np.zeros((H, W))
    s[(g.beta(1, 1.9, n) * low).astype(int) + 2, g.integers(2, W - 2, n)] = g.pareto(3.0, n).clip(0.1, 3.2)
    k = np.clip(gaussian_filter(s, 0.8) * 5 + gaussian_filter(np.where(s > 1.8, s, 0), 3) * 13, 0, 1)
    return add(img, (228, 230, 255), k * np.clip((low - np.arange(H)) / (low * 0.7), 0, 1)[:, None] * power)


def range_(seed, foot, high, sun, shade, rock, haze, air, nx=4, octaves=8, gain=0.53, snow=0.0, deep=50):
    """Mountains right across the picture, sunlit from the right."""
    from railway import _ridges
    from scipy.ndimage import gaussian_filter
    g = np.random.default_rng(seed)
    d = 900
    land = _ridges(g, W, d, nx, 3, octaves, gain)
    land = (land - land.min()) / (land.max() - land.min())
    fade = np.sin(np.linspace(0.12, 1, d) * np.pi / 2)[::-1]
    land = land ** 1.5 * (0.25 + 0.75 * fade[:, None])
    dx = (np.roll(land, -1, 1) - np.roll(land, 1, 1)) * W / nx * 0.055
    dz = np.gradient(land, axis=0) * d / 3 * 0.12
    light = np.clip((0.55 - dx - dz * 0.35) / np.sqrt(1 + dx * dx + dz * dz), 0, 1)
    light = np.clip((light - 0.26) / 0.5, 0, 1)
    bare = np.clip(1.0 - (land - snow) * 3.2, 0, 1) if snow else np.zeros_like(land)
    out = np.zeros((H, W, 4), np.float32)
    rows = np.arange(H)[:, None]
    for i in range(d):
        t = i / (d - 1)
        y = foot - land[i] * high + deep * t
        c = np.asarray(shade, float) * (1 - light[i][:, None]) + np.asarray(sun, float) * light[i][:, None]
        if snow:
            c = c * (1 - bare[i][:, None]) + np.asarray(rock, float) * (0.6 + 0.7 * light[i][:, None]) * bare[i][:, None]
        a, b = max(0, int(y.min()) - 1), min(H, int(y.max()) + 24)
        cover = np.clip(rows[a:b] - y[None] + 0.5, 0, 1)[..., None]
        # Air gathers in the valleys
        k = (haze * np.clip(0.55 + (rows[a:b] - (foot - high)) / high * 0.65, 0, 1))[..., None]
        out[a:b, :, :3] = out[a:b, :, :3] * (1 - cover) + (c[None] * (1 - k) + np.asarray(air, float) * k) * cover
        out[a:b, :, 3:] = np.maximum(out[a:b, :, 3:], cover)
    return out


def lay(img, top):
    k = top[..., 3:]
    return img * (1 - k) + top[..., :3] * k


def firs(img, seed, foot, tall, color, air, n=900, spread=0.4):
    """A far shore of firs, each with its own ragged outline."""
    g = np.random.default_rng(seed)
    line = np.full(W, float(foot))
    xs = np.arange(W)
    clump = np.sin(xs * 0.0031 + seed) * 0.5 + np.sin(xs * 0.0083 + 2 * seed) * 0.3
    line[:] = foot - tall * (0.3 + 0.08 * clump)
    for _ in range(n):
        c = g.uniform(0, W)
        t = tall * g.uniform(1 - spread, 1) * (0.8 + 0.3 * clump[int(c) % W])
        half = t * g.uniform(0.16, 0.23)
        i0, i1 = max(0, int(c - half)), min(W, int(c + half) + 1)
        q = np.abs(np.arange(i0, i1) - c) / half
        steps = np.ceil((1 - q) * 9) / 9  # tier upon tier
        shape = 0.72 * (1 - q) + 0.28 * steps
        line[i0:i1] = np.minimum(line[i0:i1], foot + 4 - t * np.clip(shape + g.normal(0, 0.02, i1 - i0), 0, 1))
    Y = np.arange(H)[:, None]
    k = np.clip(Y - line[None], 0, 1) * (Y < foot + 6)
    down = np.clip((Y - (foot - tall)) / tall, 0, 1)[..., None]
    c = np.asarray(color, float) * (1 - down * 0.55) + np.asarray(air, float) * down * 0.55
    return img * (1 - k[..., None]) + c * k[..., None]


def water(img, shore, tint, keep=0.72, seed=1, rough=1.0):
    """Everything above the shore again, upside down and rippled."""
    from scipy.ndimage import gaussian_filter, zoom
    g = np.random.default_rng(seed)
    n = H - shore
    deep = np.arange(n)
    ripple = np.zeros((n, W))
    for tall, wide, amp in ((3, 40, 1.0), (7, 110, 1.2), (17, 260, 1.4)):  # finer far away
        a = zoom(g.normal(size=(n // tall + 2, W // wide + 2)), (tall, wide), order=1)[:n, :W]
        ripple += a * amp * (np.clip(deep / (tall * 14), 0.15, 1) * np.clip(2.2 - tall * 0.06 * 40 / (deep + 40), 0, 1))[:, None]
    ripple = gaussian_filter(ripple, (0.7, 3))
    X = np.arange(W)[None]
    src = np.clip(shore - 1 - deep * 1.2 + ripple.T.T.mean(1) * 0, 0, H - 1)[:, None] + ripple * (1.5 + deep[:, None] * 0.06) * rough
    src = np.clip(src, 0, shore - 1).astype(int)
    x = np.clip(X + ripple * 1.5, 0, W - 1).astype(int)
    low = gaussian_filter(img[src, x], (0.8, 2.5, 0))
    fade = np.clip(keep - deep / n * 0.25, 0, 1)[:, None, None]
    img = img.copy()
    img[shore:] = low * fade + np.asarray(tint, float) * (1 - fade)
    return img, ripple


def glitter(img, shore, at, color, ripple, width=60, power=0.9):
    """The path of light on the water, below the sun or the moon."""
    n = H - shore
    deep = np.arange(n)[:, None]
    near = np.exp(-((np.arange(W)[None] - at) / (width + deep * 0.55)) ** 2)
    k = np.clip(ripple * 0.55 + near * 1.15 - 0.55, 0, 1) * near * power
    img[shore:] = mix(img[shore:], color, k)
    return img


def mist(img, row, color, power, tall, seed=3):
    from scipy.ndimage import gaussian_filter1d
    g = np.random.default_rng(seed)
    wave = gaussian_filter1d(g.normal(size=W), 130, mode="wrap")
    wave = wave / np.abs(wave).max()
    Y = np.arange(H)[:, None]
    k = np.exp(-np.abs(Y - row - wave[None] * tall * 0.35) / (tall * (0.7 + 0.4 * wave[None]))) * power * (0.85 + 0.3 * wave[None])
    return mix(img, color, np.clip(k, 0, 1))


def save(img, path, quality=88, grain=1.1):
    """A little grain keeps the smooth parts from showing steps."""
    img = img + np.random.default_rng(0).normal(0, grain, img.shape[:2])[..., None]
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(path, quality=quality, method=6)
