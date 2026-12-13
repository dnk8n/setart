"""5 · Strichcode (barcode): a minimal, scannable mark.

A real Code 128 barcode that scans as PUMPERNICKL. Its bars grow up into the skyline from
the pack: the gabled farmhouse with crossed horse heads in the middle, shrubs either side.
Below it the name is set in monospaced capitals like a barcode's human-readable line.
"""

from __future__ import annotations

import numpy as np

from setart import Seeds
from setart.blocks import color, grid, lettering
from setart.blocks import shapes as S

from . import code128, letters, motifs
from . import palette as pal
from .motifs import paint


def skyline(rng: np.random.Generator, x, y, left: float, right: float, scan_top: float):
    """SDFs of the silhouettes the bars are cut to: (farmhouse, shrubs, scan band)."""
    roof_y, eave_y, wall = -0.43, -0.05, 0.25
    house = S.union(
        S.box(x, y, -wall, eave_y - 0.01, wall, scan_top + 0.01),
        S.polygon(x, y, [(-wall - 0.06, eave_y), (0, roof_y), (wall + 0.06, eave_y)]),
    )
    slope = np.array([wall + 0.06, eave_y - roof_y])
    ux, uy = slope / np.hypot(*slope)
    for sx in (-1, 1):
        house = np.minimum(
            house,
            S.oriented_box(x, y, 0, roof_y + 0.03, -sx * ux * 0.12, roof_y - uy * 0.12, 0.035),
        )
    # Door and windows show through as gaps in the bars.
    holes = S.union(
        S.box(x, y, -0.055, 0.02, 0.055, scan_top + 0.02),
        *(S.box(x, y, cx - 0.04, -0.01, cx + 0.04, 0.085) for cx in (-0.17, 0.17)),
        S.circle(x, y, 0, roof_y + 0.17, 0.04),
    )
    house = S.subtract(house, holes)
    shrubs = np.minimum(
        motifs.shrub_sdf(rng, x, y, left - 0.03, -wall - 0.075, scan_top + 0.01, 0.2),
        motifs.shrub_sdf(rng, x, y, wall + 0.075, right + 0.03, scan_top + 0.01, 0.17),
    )
    scan = S.box(x, y, left, scan_top, right, 1.0)
    return house, S.intersect(shrubs, S.box(x, y, left, -1, right, 1)), scan


def render(seeds: Seeds, w: int, h: int, p) -> np.ndarray:
    x, y = grid.centered(w, h)
    px = grid.pixel_size(w, h)
    img = color.solid(w, h, pal.ORANGE)

    lift = -0.05  # nudges the whole lockup to sit optically centred
    mods = code128.modules(letters.NAME)
    width = 1.66
    m = width / len(mods)
    left = -width / 2
    base, scan_top = 0.38 + lift, 0.15 + lift

    # Bars as a 1D coverage profile across x (exact box filter per pixel column).
    edges = np.flatnonzero(np.diff(np.concatenate([[False], mods, [False]]).astype(np.int8)))
    starts, ends = edges[::2], edges[1::2]
    col = x[0]
    cover = np.zeros_like(col)
    for a, b in zip(starts, ends, strict=True):
        xa, xb = left + a * m, left + b * m
        cover += np.clip((np.minimum(col + px / 2, xb) - np.maximum(col - px / 2, xa)) / px, 0, 1)
    bars = np.broadcast_to(np.clip(cover, 0, 1)[None, :], x.shape)

    house, shrubs, scan = skyline(
        seeds.rng("skyline"), x, y - lift, left, left + width, scan_top - lift
    )
    below = y - base
    paint(img, bars * S.fill(np.maximum(S.union(house, scan), below), px), pal.BLACK)
    green = S.fill(S.subtract(np.maximum(shrubs, below), S.union(house, scan)), px)
    paint(img, bars * green, pal.GREEN_DARK)

    # Human-readable line, tracked out so its ink spans the bars exactly.
    font = letters.bold_caps(stem=0.17, monospace=0.86, spacing=0.0)
    size, name = 0.118, letters.NAME
    xs, _ = font.offsets(name)
    ink = xs[-1] + font.glyph(name[-1]).width - xs[0]
    tracking = (width / size - ink) / (len(name) - 1)
    text = lettering.line(
        font,
        name,
        size,
        x=left - xs[0] * size,
        y=base + 0.065 + size,
        align="left",
        tracking=tracking,
    )
    paint(img, S.fill(lettering.sdf(text, x, y, margin=0.02), px), pal.BLACK)
    return img
