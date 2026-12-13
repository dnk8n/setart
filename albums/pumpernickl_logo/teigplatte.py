"""7 · Teigplatte (dough record): Sauerteig carried forward for round 2.

Design 3's melting contour lines, which Dean liked, now ripple out from the name and from
a record half risen over the bottom edge, as if its grooves had turned to dough. The
whole print is aged like an old poster.
"""

from __future__ import annotations

import numpy as np

from setart import Seeds
from setart.blocks import grid, lettering
from setart.blocks import shapes as S

from . import motifs, sauerteig, wear
from . import palette as pal
from .motifs import paint


def render(seeds: Seeds, w: int, h: int, p) -> np.ndarray:
    x, y = grid.centered(w, h)
    px = grid.pixel_size(w, h)

    # The name sits high; a record rises from the bottom edge beneath it.
    text = sauerteig.wordmark(top_size=0.235, bottom_size=0.315)
    _, y0, _, y1 = lettering.bounds(text)
    lift = -0.86 - y0 + 0.08  # top of the lockup 0.08 below the top band
    text = [lettering.Placed(g.glyph, g.x, g.y + lift, g.size, g.angle, g.slant) for g in text]
    rec_x, rec_y, rec_r = 0.0, 1.04, 0.6

    def shapes_sdf(sx, sy):
        return np.minimum(lettering.sdf(text, sx, sy), np.hypot(sx - rec_x, sy - rec_y) - rec_r)

    wx, wy = sauerteig.melt_warp(seeds, w, h, shapes_sdf)
    d = shapes_sdf(x + wx, y + wy)
    img = sauerteig.contours(d)

    # The record, crisp, with the same white edge as the letters.
    rad = np.hypot(x - rec_x, y - rec_y)
    paint(img, S.fill(rad - rec_r - 0.018, px), pal.WHITE)
    motifs.vinyl(
        img,
        seeds.rng("vinyl"),
        x,
        y,
        px,
        rec_x,
        rec_y,
        rec_r,
        label_r=0.26,
        label_rgb=pal.ORANGE,
        rings=9,
    )

    dt = lettering.sdf(text, x + wx, y + wy)
    paint(img, S.fill_aa(dt - 0.018), pal.WHITE)
    paint(img, S.fill_aa(dt), pal.BLACK)

    wear.weather(img, seeds.child("wear"), x, y, amount=0.8)
    return img
