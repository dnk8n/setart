"""8 · Scheunenfete (barn party): the wild one.

"Pumpern" is German for thumping, and here the farmhouse from the pack throws a party
after dark. A record rises over the horizon like an eclipsed sun, its bass rippling out
through the sky in Sauerteig's melting bands. Lasers fan out of the gable, the roofline
and hedges are traced in neon, the barn door stands open on dancers, the crowd in front
throws its hands up, and "Pumpernickl" hangs over it all as a neon sign.
"""

from __future__ import annotations

import numpy as np

from setart import Seeds
from setart.blocks import field, grid, lettering, noise
from setart.blocks import shapes as S

from . import letters, motifs, sauerteig, wear
from . import palette as pal
from .motifs import paint

NAME = "Pumpernickl"
NIGHT = (
    pal.BLACK,
    pal.ORANGE,
    pal.RYE_DARK,
    pal.GREEN,
    pal.BLACK,
    pal.ORANGE_DEEP,
    pal.RYE,
    pal.WHEAT,
    pal.BLACK,
    pal.GREEN_DARK,
)


def _rgb(c) -> np.ndarray:
    return np.asarray(c, dtype=np.float32)


def glow(img, d, rgb, *, near: float, far: float, strength: float = 1.0, mask=1.0):
    """Add light falling off outside the shape whose distance is ``d``: a tight bloom
    ``near`` wide and a wide halo ``far`` wide."""
    o = np.maximum(d, 0)
    g = (0.65 * np.exp(-o / near) + 0.35 * np.exp(-o / far)) * strength * mask
    img += g[..., None] * _rgb(rgb)
    return img


def neon(img, d, px, half: float, rgb, glow_rgb, *, near=0.01, far=0.07, strength=0.8, mask=1.0):
    """A lit neon tube along the shape ``d`` (negative inside, ``half`` its half width):
    a white-hot core fading to ``rgb`` at the glass, and its glow on everything around."""
    glow(img, d, glow_rgb, near=near, far=far, strength=strength, mask=mask)
    t = np.clip(-d / half, 0, 1)[..., None] ** 1.4
    tube = _rgb(rgb) * (1 - t) + _rgb(pal.WHITE) * t
    paint(img, S.fill(d, px) * mask, tube)
    return img


def lasers(img, rng, x, y, ox, oy, *, n: int, spread: float, colours, reach: float = 1.3, mask=1.0):
    """A fan of ``n`` laser beams from (ox, oy), centred on straight up. ``mask`` dims
    them, e.g. around lettering that must stay legible."""
    for i in range(n):
        th = -np.pi / 2 + (i - (n - 1) / 2) * spread / (n - 1) + rng.uniform(-0.04, 0.04)
        ux, uy = np.cos(th), np.sin(th)
        dx, dy = x - ox, y - oy
        along = dx * ux + dy * uy
        perp = np.abs(dy * ux - dx * uy)
        fade = np.exp(-np.maximum(along, 0) / reach) * np.clip(along / 0.06, 0, 1)
        core = np.exp(-((perp / (0.0015 + 0.0015 * along)) ** 2)) * 0.8
        haze = np.exp(-perp / (0.01 + 0.02 * np.maximum(along, 0))) * 0.16
        img += ((core + haze) * fade * mask)[..., None] * _rgb(colours[i % len(colours)])
    return img


def figure_sdf(x, y, fx, head_y, head_r, pose: str, lean: float):
    """A dancer seen from behind as an SDF: head, shoulders and arms per ``pose``."""
    r = head_r
    neck = head_y + r * 1.25
    # The torso runs on down out of the picture, so rows of dancers merge into a crowd.
    torso = S.rounded_box(x, y, fx, neck + 1.0, r * 3.0, 1.0, r * 1.7)
    d = np.minimum(S.circle(x, y, fx, head_y, r), torso)
    d = np.minimum(d, S.box(x, y, fx - r * 0.55, head_y, fx + r * 0.55, neck + r * 0.5))
    arms = {
        "v": ((-1, 3.3, 2.6), (1, 3.3, 2.6)),
        "up": ((-1, 1.7, 3.2), (1, 1.7, 3.2)),
        "one": ((1, 2.2, 3.3),),
        "point": ((-1, 3.6, 2.2),),
        "down": (),
    }[pose]
    for side, reach_x, reach_y in arms:
        sx, sy = fx + side * r * 1.75, neck + r * 0.75
        hx, hy = fx + side * r * reach_x + lean * r * 0.6, head_y - r * reach_y
        ex, ey = sx + side * r * 1.1, (sy + hy) / 2 + r * 0.2
        arm = np.minimum(S.segment(x, y, sx, sy, ex, ey), S.segment(x, y, ex, ey, hx, hy))
        d = np.minimum(d, arm - r * 0.4)
        d = np.minimum(d, S.circle(x, y, hx, hy, r * 0.5))
    return d


def crowd(img, rng, x, y, px, x0, x1, top, n, head_r, rgb, *, rim=None, bottom=2.0):
    """Paint ``n`` dancers between ``x0`` and ``x1`` with their heads from ``top`` down,
    their bodies running on down to ``bottom``."""
    rows, cols = motifs.window(x, y, x0 - head_r * 6, top - head_r * 6, x1 + head_r * 6, bottom)
    X, Y, sub = x[rows, cols], y[rows, cols], img[rows, cols]
    d = np.full(X.shape, np.inf, dtype=np.float32)
    poses = ["v", "up", "one", "point", "down", "v", "one"]
    for i in range(n):
        fx = x0 + (i + rng.uniform(0.4, 0.6)) * (x1 - x0) / n
        r = head_r * rng.uniform(0.85, 1.15)
        hy = top + r + rng.uniform(0, 1.2) * head_r
        d = np.minimum(
            d, figure_sdf(X, Y, fx, hy, r, poses[rng.integers(len(poses))], rng.uniform(-1, 1))
        )
    d = np.maximum(d, Y - bottom)
    if rim is not None:  # light catching the edges of the silhouettes from behind
        rim_rgb, rim_w = rim
        edge = np.exp(-np.maximum(d, 0) / rim_w) * (d > 0)
        sub += (edge * 0.6)[..., None] * _rgb(rim_rgb)
    paint(sub, S.fill(d, px), rgb)
    return img


def render(seeds: Seeds, w: int, h: int, p) -> np.ndarray:
    x, y = grid.centered(w, h)
    px = grid.pixel_size(w, h)
    horizon, rec_r = 0.5, 0.98

    # The sky: the record's bass ripples out in melting bands.
    def rec_sdf(sx, sy):
        return np.hypot(sx, sy - horizon) - rec_r

    wx, wy = sauerteig.melt_warp(seeds, w, h, rec_sdf, strength=0.16)
    img = sauerteig.contours(rec_sdf(x + wx, y + wy), pitch=0.04, bands=NIGHT)

    # The record, risen to the horizon like an eclipsed sun with a white-hot rim.
    motifs.vinyl(
        img,
        seeds.rng("vinyl"),
        x,
        y,
        px,
        0.0,
        horizon,
        rec_r,
        label_r=0.2,
        label_rgb=pal.ORANGE_DEEP,
        shine_rgb=(0.5, 0.28, 0.12),
        rings=12,
        above=horizon,
    )
    rad = np.hypot(x, y - horizon)
    above = S.fill(y - horizon, px)
    neon(
        img,
        np.abs(rad - rec_r) - 0.0045,
        px,
        0.0045,
        pal.WHEAT,
        pal.ORANGE,
        near=0.012,
        far=0.08,
        strength=0.55,
        mask=above,
    )

    # The neon sign, measured first so the lasers can dim around it.
    weight = 0.25
    font = letters.round_lower(weight=weight)
    size, base = 0.145, 0.03
    name = lettering.line(font, NAME, size, y=base)
    d = lettering.sdf(name, x, y, margin=0.35)

    # Lasers fan out of the gable.
    barn_w = 0.84
    apex = horizon - 0.4 * barn_w
    lasers(
        img,
        seeds.rng("lasers"),
        x,
        y,
        0.0,
        apex + 0.02,
        n=9,
        spread=2.5,
        colours=((0.35, 0.95, 0.45), (1.0, 0.62, 0.25), (0.35, 0.95, 0.45), (1.0, 0.9, 0.6)),
        mask=1 - 0.75 * np.exp(-np.maximum(d, 0) / 0.035),
    )
    tube_rgb = (1.0, 0.56, 0.2)
    neon(img, d, px, weight * size / 2, tube_rgb, pal.ORANGE, near=0.016, far=0.1, strength=0.95)

    # Ground: a dark field, furrows running to the door, light pouring out, low haze.
    below = 1 - above
    depth = np.clip((y - horizon) / (1 - horizon), 0, 1)
    ground = _rgb(pal.RYE_DARK) * (1 - depth[..., None] * 0.6)
    paint(img, below, ground)
    spill = S.polygon(x, y, [(-0.07, horizon), (0.07, horizon), (0.75, 1.05), (-0.75, 1.05)])
    light = np.clip(0.5 - spill / 0.12, 0, 1) * (1 - depth) ** 1.3 * below
    furrows = 0.5 + 0.5 * np.cos(2 * np.pi * 5 * x / np.maximum(y - horizon, 0.02))
    near = np.clip((y - horizon - 0.04) / 0.15, 0, 1)  # too fine to draw near the horizon
    light = light * (1 - 0.45 * near + 0.45 * near * furrows)
    img += (light * 0.55)[..., None] * _rgb(pal.ORANGE_LIGHT)
    haze_n = noise.FBM(seeds.rng("haze"), octaves=3)
    lw, lh = max(32, w // 4), max(32, h // 4)
    lx, ly = grid.centered(lw, lh)
    haze = field.resize(haze_n(lx * 2.5, ly * 7.0), w, h)
    fog = np.exp(-(((y - horizon - 0.03) / 0.08) ** 2)) * np.clip(0.55 + 0.6 * haze, 0, 1)
    img += (fog * 0.35)[..., None] * _rgb(pal.ORANGE)

    # Hedges traced in green neon either side of the barn.
    rng = seeds.rng("hedges")
    for sx in (-1, 1):
        a, b = sorted((sx * 0.47, sx * 0.86))
        motifs.hedge(
            img,
            rng,
            x,
            y,
            px,
            a,
            b,
            horizon,
            0.26,
            line=0.01,
            fill_rgb=(0.03, 0.07, 0.04),
            line_rgb=(0.55, 1.0, 0.6),
            glow=((0.2, 0.75, 0.3), 0.025, 0.5),
        )

    # The barn, lit from inside, its door open on the dancers, its roof in neon.
    cx, cy = 0.0, horizon - 0.06
    falloff = np.exp(-((np.hypot(x - cx, (y - cy) * 1.6) / 0.35) ** 2))
    inside = _rgb(pal.ORANGE) * (1 - falloff[..., None]) + _rgb(pal.WHEAT) * falloff[..., None]
    door_light = _rgb(pal.WHITE) * 0.8 + _rgb(pal.WHEAT) * 0.2
    dx0, dtop, dx1, _ = motifs.hallenhaus(
        img, x, y, px, cx, horizon, barn_w, walls=inside, door=door_light
    )
    crowd(
        img,
        seeds.rng("dancers"),
        x,
        y,
        px,
        dx0 + 0.01,
        dx1 - 0.01,
        dtop + 0.035,
        4,
        0.0085,
        pal.RYE_DARK,
        bottom=horizon,
    )
    eave = 0.095 * barn_w
    roof = S.polygon(x, y, [(-barn_w / 2, horizon - eave), (0, apex), (barn_w / 2, horizon - eave)])
    tube = np.abs(roof - 0.009) - 0.0035
    neon(
        img,
        tube,
        px,
        0.0035,
        (0.55, 1.0, 0.6),
        (0.2, 0.8, 0.3),
        near=0.01,
        far=0.06,
        strength=0.55,
        mask=S.fill(y - (horizon - eave - 0.01), px),
    )

    # The crowd: a row further back in the light from the door, then the front row,
    # hands in the air, backlit by the barn.
    crowd(
        img,
        seeds.rng("crowd-back"),
        x,
        y,
        px,
        -1.1,
        1.1,
        0.63,
        26,
        0.02,
        (0.06, 0.035, 0.025),
        rim=(pal.ORANGE_LIGHT, 0.006),
    )
    crowd(
        img,
        seeds.rng("crowd"),
        x,
        y,
        px,
        -1.1,
        1.1,
        0.8,
        11,
        0.043,
        (0.02, 0.015, 0.012),
        rim=(pal.ORANGE, 0.01),
    )

    # An old gig poster's print.
    wear.weather(img, seeds.child("wear"), x, y, amount=0.4, creases=0)
    return img
