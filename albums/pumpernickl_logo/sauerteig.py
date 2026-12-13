"""3 · Sauerteig (sourdough): psychedelic, rising type.

Doughy rounded lower case, with the pack's white edge, sends contour lines out across the
square like a rising sourdough or a 60s poster. The contours melt more the further they
travel, in the pack's orange, black, cream and shrub green.
"""

from __future__ import annotations

import numpy as np

from setart import Seeds
from setart.blocks import field, grid, lettering, noise
from setart.blocks import shapes as S

from . import letters
from . import palette as pal
from .motifs import paint

BANDS = (
    pal.ORANGE,
    pal.CREAM,
    pal.GREEN,
    pal.RYE,
    pal.ORANGE_LIGHT,
    pal.BLACK,
    pal.CREAM,
    pal.ORANGE_DEEP,
    pal.GREEN_DARK,
    pal.BLACK,
)


def wordmark(top_size: float = 0.225, bottom_size: float = 0.30):
    """The two-line lockup: 'pumper' over a bigger 'nickl', centred as a block."""
    font = letters.round_lower()
    top = lettering.line(font, "pumper", top_size, y=0.0)
    # Clear the p descenders above with the k and l ascenders below.
    gap = 0.42 * top_size + 1.42 * bottom_size + 0.035
    bottom = lettering.line(font, "nickl", bottom_size, y=gap)
    placed = top + bottom
    _, y0, _, y1 = lettering.bounds(placed)
    dy = -(y0 + y1) / 2
    return [lettering.Placed(g.glyph, g.x, g.y + dy, g.size, g.angle, g.slant) for g in placed]


def contours(d: np.ndarray, pitch: float = 0.034, bands=BANDS) -> np.ndarray:
    """Colour bands outside the shape whose distance is ``d``, cycling through ``bands``
    and getting wider as they travel out, like dough proving."""
    t = np.where(d > 0, (np.maximum(d, 0) / pitch) ** 0.8, 0.0).astype(np.float32)
    k = np.floor(t).astype(np.int64)
    f = t - k
    gy, gx = np.gradient(t)
    aa = np.clip(np.hypot(gx, gy), 1e-4, 1.0)
    edge = np.clip((f - (1 - aa)) / aa, 0, 1)
    pal_arr = np.asarray(bands, dtype=np.float32)
    n = len(pal_arr)
    img = pal_arr[k % n] * (1 - edge[..., None]) + pal_arr[(k + 1) % n] * edge[..., None]
    return img.astype(np.float32)


def melt_warp(seeds: Seeds, w: int, h: int, distance, strength: float = 0.22):
    """Offsets (wx, wy) that melt the contours more the further they are from the shapes.
    ``distance(x, y)`` is the unwarped distance; it is sampled at low resolution."""
    lw, lh = max(48, w // 4), max(48, h // 4)
    lx, ly = grid.centered(lw, lh)
    melt = field.smoothstep(0.03, 0.9, distance(lx, ly)) * strength
    warp = noise.FBM(seeds.rng("melt"), octaves=4)
    wx = warp(lx * 1.6, ly * 1.6) * melt
    wy = warp(ly * 1.6 + 31.7, lx * 1.6 - 11.3) * melt
    return field.resize(wx, w, h), field.resize(wy, w, h)


def render(seeds: Seeds, w: int, h: int, p) -> np.ndarray:
    x, y = grid.centered(w, h)
    text = wordmark()

    # Unwarped distance at low resolution decides how much each place melts.
    wx, wy = melt_warp(seeds, w, h, lambda lx, ly: lettering.sdf(text, lx, ly))

    d = lettering.sdf(text, x + wx, y + wy)
    img = contours(d)

    # The letters themselves, with the pack's white edge.
    paint(img, S.fill_aa(d - 0.018), pal.WHITE)
    paint(img, S.fill_aa(d), pal.BLACK)
    # A soft rye grain over everything, like flour on a board.
    speck = noise.Perlin(seeds.rng("flour"))(x * 90, y * 90)
    paint(img, np.clip((speck - 0.42) * 6, 0, 1) * 0.35, pal.CREAM)
    return img
