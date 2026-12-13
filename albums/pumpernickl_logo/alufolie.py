"""4 · Alufolie (foil): the name pressed into crumpled aluminium foil.

The pack's foil wrapper fills the square. PUMPER / NICKL is embossed up out of it as a
justified block of heavy capitals, printed in label orange with a black keyline, so the
creases and highlights of the foil run right across the letters.
"""

from __future__ import annotations

import numpy as np

from setart import Seeds
from setart.blocks import field, grid, lettering
from setart.blocks import shapes as S

from . import letters, motifs
from . import palette as pal
from .motifs import paint


def block(width: float = 1.56, gap: float = 0.075):
    """PUMPER over NICKL, each line scaled to the same width (a justified block)."""
    font = letters.bold_caps(stem=0.25)
    lines = []
    for text in ("PUMPER", "NICKL"):
        _, natural = font.offsets(text)
        lines.append((text, width / natural))
    total = lines[0][1] + gap + lines[1][1]
    top = -total / 2
    placed = lettering.line(font, lines[0][0], lines[0][1], y=top + lines[0][1])
    placed += lettering.line(font, lines[1][0], lines[1][1], y=top + total)
    return placed


def render(seeds: Seeds, w: int, h: int, p) -> np.ndarray:
    x, y = grid.centered(w, h)
    px = grid.pixel_size(w, h)
    text = block()
    d = lettering.sdf(text, x, y, margin=0.12)

    # Crumpled foil, flattened where the letters are stamped up out of it. The letters
    # get a crisp 45 degree chamfer, so their edges catch the light like pressed metal.
    fx, fy, crease = motifs.foil_slopes(seeds.rng("foil"), x, y, scale=1.0)
    chamfer = 0.017
    inside = np.clip((-d - 0.004) / chamfer, 0, 1)
    gy, gx = np.gradient(inside * chamfer * 0.8, px)
    keep = 1 - 0.65 * np.clip(-d / chamfer, 0, 1)
    metal = motifs.shade_metal(fx * keep + gx, fy * keep + gy)
    metal *= (1 - 0.35 * crease * (1 - inside))[..., None]

    # Gentle falloff so the type stays the brightest thing in the square.
    r = np.hypot(x, y)
    metal *= (1 - 0.28 * field.smoothstep(0.5, 1.45, r))[..., None]
    img = metal.copy()

    # The raised letters cast a soft shadow down and to the right.
    lw, lh = max(32, w // 4), max(32, h // 4)
    lx, ly = grid.centered(lw, lh)
    shade = S.fill(lettering.sdf(text, lx - 0.016, ly - 0.022, margin=0.1), grid.pixel_size(lw, lh))
    shade = field.resize(field.box_blur(shade, max(1, lw // 90)), w, h)
    img *= (1 - 0.45 * np.clip(shade, 0, 1))[..., None]

    # Print: orange ink on the raised letters (the foil still shines through) and a keyline.
    ink = np.clip(metal * np.asarray(pal.ORANGE, dtype=np.float32) * 1.55, 0, 1)
    ink = ink * 0.85 + np.asarray(pal.ORANGE, dtype=np.float32) * 0.15
    paint(img, S.fill(d + 0.004, px), ink)
    paint(img, S.fill(S.outline(d + 0.004, 0.011), px), pal.BLACK)
    return img
