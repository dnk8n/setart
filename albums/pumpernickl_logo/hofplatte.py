"""1 · Hofplatte (farm record): a round badge for avatars.

A record rises like the sun behind the half-timbered farmhouse, between the pack's green
shrubs, over a ploughed rye field. The name arcs over the top in heavy capitals with the
pack's white edge, wheat ears close the bottom, and a ring of crumpled foil holds it all.
"""

from __future__ import annotations

import numpy as np

from setart import Seeds
from setart.blocks import color, grid, lettering
from setart.blocks import shapes as S

from . import letters, motifs
from . import palette as pal
from .motifs import paint


def render(seeds: Seeds, w: int, h: int, p) -> np.ndarray:
    x, y = grid.centered(w, h)
    px = grid.pixel_size(w, h)
    r = np.hypot(x, y)
    img = color.solid(w, h, pal.BLACK)

    # Rings: foil, black border, white hairline, orange label.
    fx, fy, _ = motifs.foil_slopes(seeds.rng("foil"), x, y, scale=2.6)
    foil = motifs.shade_metal(fx, fy)
    paint(img, S.fill(r - 0.95, px), foil)
    paint(img, S.fill(r - 0.888, px), pal.BLACK)
    paint(img, S.fill(r - 0.858, px), pal.WHITE)
    paint(img, S.fill(r - 0.843, px), pal.ORANGE)

    # The scene, clipped to the inner window.
    win_r, horizon = 0.54, 0.235
    scene = color.solid(w, h, pal.ORANGE)
    rec_y = -0.19
    rays = np.arctan2(y - rec_y, x)
    burst = (np.sin(rays * 14) > 0).astype(np.float32)
    paint(scene, burst * 0.22, pal.ORANGE_DEEP)
    motifs.record(scene, x, y, px, 0.0, rec_y, 0.335, 0.092, pal.ORANGE, grooves=60)

    ground = S.fill(horizon - y, px)
    paint(scene, ground, pal.RYE)
    vy = horizon - 0.22
    furrow_angle = np.arctan2(x, np.maximum(y - vy, 1e-3))
    furrows = np.abs(np.sin(furrow_angle * 18)) < 0.18 + 0.25 * np.clip((y - horizon) * 2, 0, 1)
    paint(scene, ground * furrows * 0.75, pal.ORANGE_DEEP)

    line = 0.008
    rng = seeds.rng("shrubs")
    motifs.shrub(scene, rng, x, y, px, -0.58, -0.205, horizon + 0.004, 0.115, line)
    motifs.shrub(scene, rng, x, y, px, 0.205, 0.58, horizon + 0.004, 0.10, line)
    motifs.farmhouse(scene, x, y, px, 0.0, horizon + 0.004, 0.36, line, halo=(pal.ORANGE, 0.012))
    paint(
        scene, S.fill(S.box(x, y, -1, horizon - line * 0.3, 1, horizon + line * 0.6), px), pal.BLACK
    )

    window = S.fill(r - win_r, px)
    paint(img, window, scene)
    paint(img, S.fill(S.outline(r - win_r, 0.018), px), pal.BLACK)

    # Name over the top: black capitals with the pack's white edge.
    font = letters.bold_caps(stem=0.25)
    name = lettering.arc(font, letters.NAME, 0.165, radius=0.60, tracking=0.01)
    d = lettering.sdf(name, x, y, margin=0.05)
    paint(img, S.fill(d - 0.017, px), pal.WHITE)
    paint(img, S.fill(d, px), pal.BLACK)

    # Wheat ears close the wreath at the bottom, around a little e after the pack's ℮ mark.
    ear_r, size = 0.695, 0.056
    left, left_awns = motifs.wheat_ear(
        x, y, 0, 0, ear_r, np.radians(97), np.radians(163), size=size
    )
    right, right_awns = motifs.wheat_ear(
        x, y, 0, 0, ear_r, np.radians(83), np.radians(17), size=size
    )
    awns = np.minimum(left_awns, right_awns) - 0.003
    paint(img, S.fill(np.minimum(np.minimum(left, right), awns), px), pal.BLACK)
    e_mark = lettering.line(letters.round_lower(weight=0.2), "e", 0.07, y=ear_r + 0.035)
    paint(img, S.fill(lettering.sdf(e_mark, x, y, margin=0.02), px), pal.BLACK)

    # Little dots between the name and the wheat.
    a = np.radians(13)
    for sx in (-1, 1):
        dot = S.circle(x, y, sx * 0.70 * np.cos(a), -0.70 * np.sin(a), 0.016)
        paint(img, S.fill(dot, px), pal.BLACK)
    return img
