"""6 · Etikett (label): a weathered vintage label, one of the finals.

Built from Dean's notes on round 1 and the two reference images he liked: a worn, printed
label (black rim, cream keyline, orange field), a record half risen behind the name, the
farmhouse drawn closer to the pack's own, round-lobed hedges, and a small barcode that
swells like a waveform and still scans as PUMPERNICKL. Returns the label's coverage as
well, for a cut-out on a transparent background.
"""

from __future__ import annotations

import numpy as np

from setart import Seeds
from setart.blocks import color, grid, lettering
from setart.blocks import shapes as S

from . import letters, motifs, wear
from . import palette as pal
from .motifs import paint

NAME = "Pumpernickl"


def render(seeds: Seeds, w: int, h: int, p) -> np.ndarray:
    x, y = grid.centered(w, h)
    px = grid.pixel_size(w, h)
    img = color.solid(w, h, pal.RYE_DARK)

    # The label: black rim, cream keyline, a black hairline, then the orange field.
    half, corner = 0.955, 0.30
    rim, keyline, hairline = 0.068, 0.03, 0.013
    outer = S.rounded_box(x, y, 0, 0, half, half, corner)
    paint(img, S.fill(outer, px), pal.BLACK)
    inset = 0.0
    for width, rgb in ((rim, pal.CREAM), (keyline, pal.BLACK), (hairline, pal.ORANGE)):
        inset += width
        paint(
            img,
            S.fill(S.rounded_box(x, y, 0, 0, half - inset, half - inset, corner - inset), px),
            rgb,
        )
    field_sdf = S.rounded_box(x, y, 0, 0, half - inset, half - inset, corner - inset)

    # Everything in the field is drawn on its own layer, then clipped to the field.
    layer = img.copy()
    font = letters.round_lower(weight=0.3)
    size = 0.138
    _, adv = font.offsets(NAME)
    base = 0.095
    name = lettering.line(font, NAME, size, y=base)

    # A record rises behind the name; only its upper half shows.
    rec_r = 0.55
    rec_y = -0.2
    motifs.vinyl(
        layer,
        seeds.rng("vinyl"),
        x,
        y,
        px,
        0.0,
        rec_y,
        rec_r,
        label_r=0.25,
        above=base - size * 0.5,
    )

    # The farmhouse and hedges stand on a ground line below the name.
    ground = 0.575
    motifs.hallenhaus(layer, x, y, px, 0.0, ground, 0.92)
    line = 0.014
    rng = seeds.rng("hedges")
    for sx in (-1, 1):
        a, b = sorted((sx * 0.495, sx * 0.83))
        motifs.hedge(layer, rng, x, y, px, a, b, ground, 0.27, line=line)
    paint(layer, S.fill(S.box(x, y, -1, ground - line / 2, 1, ground + line), px), pal.BLACK)

    # The name: cream letters, a heavy black outline and a drop shadow, like a print.
    d = lettering.sdf(name, x, y, margin=0.1)
    shadow = lettering.sdf(name, x - 0.012, y - 0.016, margin=0.1)
    paint(layer, S.fill(np.minimum(d, shadow) - 0.026, px), pal.BLACK)
    paint(layer, S.fill(d, px), pal.CREAM)

    # A barcode that swells like a waveform, between two rules.
    bars_y, bars_w = 0.715, 0.8
    wave = motifs.barcode_wave(
        seeds.rng("barcode"), x, y, px, letters.NAME, 0.0, bars_y, bars_w, 0.17, 0.045
    )
    paint(layer, wave, pal.BLACK)
    for sx in (-1, 1):
        a, b = sx * (bars_w / 2 + 0.07), sx * (bars_w / 2 + 0.25)
        paint(layer, S.fill(S.segment(x, y, a, bars_y, b, bars_y) - 0.008, px), pal.BLACK)

    paint(img, S.fill(field_sdf, px), layer)

    # Age the whole label, hardest along its rim.
    label = S.fill(outer, px)
    edge = np.clip(1 - np.abs(outer + 0.03) / 0.05, 0, 1)
    wear.weather(img, seeds.child("wear"), x, y, mask=label, edge=edge)
    return img, label
