"""2 · Fachwerk: the name *is* the farmhouse.

PUMPER and NICKL are built from timber beams and fill the two storeys of a half-timbered
gable, with crossed horse-head boards on the ridge, a record in the owl hole and shrubs at
the corners, all on label orange.
"""

from __future__ import annotations

import numpy as np

from setart import Seeds
from setart.blocks import color, grid, lettering
from setart.blocks import shapes as S

from . import letters, motifs
from . import palette as pal
from .motifs import paint


def window(x, y, cx, cy, w, h, beam):
    """A four-pane window: frame, mullion and transom."""
    frame = S.shell(S.box(x, y, cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), beam * 0.55)
    bar = beam * 0.32
    cross = np.minimum(
        S.box(x, y, cx - bar / 2, cy - h / 2, cx + bar / 2, cy + h / 2),
        S.box(x, y, cx - w / 2, cy - h * 0.08 - bar / 2, cx + w / 2, cy - h * 0.08 + bar / 2),
    )
    return np.minimum(frame, cross)


def render(seeds: Seeds, w: int, h: int, p) -> np.ndarray:
    x, y = grid.centered(w, h)
    px = grid.pixel_size(w, h)
    img = color.solid(w, h, pal.ORANGE)

    half = 0.74  # facade half width
    eave, storey, ground = -0.09, 0.38, 0.85
    apex = -0.77
    over = 0.13  # roof overhang
    fb = 0.04  # frame beam
    cap = 0.27
    font = letters.beam_caps(beam=fb / cap, spacing=0.14)

    # Plaster and frame.
    paint(img, S.fill(S.box(x, y, -half, eave, half, ground), px), pal.WHITE)
    frame = S.union(
        S.box(x, y, -half, eave, -half + fb, ground),
        S.box(x, y, half - fb, eave, half, ground),
        S.box(x, y, -half, storey - fb / 2, half, storey + fb / 2),
        S.box(x, y, -half - 0.03, ground - fb, half + 0.03, ground),
    )

    # The two storeys of lettering; spare bays either side get a post and a window.
    rows = (("PUMPER", (eave + storey) / 2), ("NICKL", (storey + ground) / 2))
    beams = frame
    for text, mid in rows:
        placed = lettering.line(font, text, cap, y=mid + cap / 2)
        beams = np.minimum(beams, lettering.sdf(placed, x, y, margin=0.02))
        x0, _, x1, _ = lettering.bounds(placed, pad=0.0)
        bay = (-half + fb, x0 - 0.075)
        if bay[1] - bay[0] > 0.12:
            for sx in (-1, 1):
                bx0, bx1 = sorted((sx * bay[0], sx * bay[1]))
                cxw, ww, wh = (bx0 + bx1) / 2, (bx1 - bx0) * 0.62, (storey - eave) * 0.42
                beams = np.minimum(beams, window(x, y, cxw, mid, ww, wh, fb))
    paint(img, S.fill(beams, px), pal.BLACK)

    # Gable: plaster, half-timbering, a record in the owl hole, barge boards.
    gable = S.polygon(x, y, [(-half - over, eave), (0, apex), (half + over, eave)])
    paint(img, S.fill(gable, px), pal.WHITE)
    collar_y = eave - 0.27
    timber = S.union(
        S.box(x, y, -half - over, eave - fb, half + over, eave + fb / 2),
        S.box(x, y, -1, collar_y - fb / 2, 1, collar_y + fb / 2),
        *(
            S.box(x, y, sx * xp - fb / 2, apex, sx * xp + fb / 2, eave)
            for xp in (0.2, 0.47)
            for sx in (-1, 1)
        ),
        S.intersect(
            np.minimum(
                S.oriented_box(x, y, -0.2, eave, 0.2, collar_y, fb),
                S.oriented_box(x, y, -0.2, collar_y, 0.2, eave, fb),
            ),
            S.box(x, y, -0.2, collar_y, 0.2, eave),
        ),
    )
    paint(img, S.fill(S.intersect(timber, gable), px), pal.BLACK)
    hole_y, hole_r = (apex + collar_y) / 2 + 0.035, 0.085
    paint(img, S.fill(S.circle(x, y, 0, hole_y, hole_r + fb * 0.6), px), pal.BLACK)
    motifs.record(img, x, y, px, 0, hole_y, hole_r, hole_r * 0.38, pal.ORANGE, grooves=14)
    board = 0.055
    rx, ry = half + over, eave - apex
    n = float(np.hypot(rx, ry))
    ux, uy = rx / n, ry / n  # down the right slope
    reach = 0.15
    boards = np.minimum(
        S.oriented_box(
            x, y, -ux * reach, apex - uy * reach, half + over + ux * 0.02, eave + uy * 0.02, board
        ),
        S.oriented_box(
            x, y, ux * reach, apex - uy * reach, -half - over - ux * 0.02, eave + uy * 0.02, board
        ),
    )
    heads = np.minimum(
        S.circle(x, y, -ux * reach, apex - uy * reach, board * 0.75),
        S.circle(x, y, ux * reach, apex - uy * reach, board * 0.75),
    )
    paint(img, S.fill(np.minimum(boards, heads), px), pal.BLACK)

    # Ground line and shrubs at the corners.
    paint(img, S.fill(S.box(x, y, -0.97, ground - 0.004, 0.97, ground + 0.008), px), pal.BLACK)
    rng = seeds.rng("shrubs")
    motifs.shrub(img, rng, x, y, px, -0.99, -0.62, ground, 0.24, 0.011)
    motifs.shrub(img, rng, x, y, px, 0.62, 0.99, ground, 0.21, 0.011)
    return img
