import importlib

import numpy as np
import pytest

from setart.blocks import grid
from setart.core import loader
from setart.core.render import render

from .conftest import ALBUMS

TEMPLATE = loader.load("pumpernickl_logo", ALBUMS)
code128 = importlib.import_module("setart_albums.pumpernickl_logo.code128")
letters = importlib.import_module("setart_albums.pumpernickl_logo.letters")


def test_renders_five_square_logos_and_a_sheet():
    arts, _ = render(TEMPLATE, 1, scale=0.04)
    names = [f"{a.name}.{a.format}" for a in arts]
    assert names == [
        "1-hofplatte.png",
        "2-fachwerk.png",
        "3-sauerteig.png",
        "4-alufolie.png",
        "5-strichcode.png",
        "sheet.jpg",
    ]
    for art in arts[:5]:
        assert art.size == (120, 120)


def test_one_design_at_a_time():
    arts, _ = render(TEMPLATE, 1, {"designs": "2"}, scale=0.04)
    assert [a.name for a in arts] == ["2-fachwerk"]


def test_name_is_spelt_without_the_second_e():
    assert letters.NAME == "PUMPERNICKL"


def test_code128_round_trip_and_checksum():
    table = {p: v for v, p in enumerate(code128.PATTERNS)}
    mods = code128.modules(letters.NAME)
    assert len(mods) == 11 * (len(letters.NAME) + 3) + 2
    runs, i = [], 0
    while i < len(mods):
        j = i
        while j < len(mods) and mods[j] == mods[i]:
            j += 1
        runs.append(j - i)
        i = j
    symbols = ["".join(map(str, runs[k : k + 6])) for k in range(0, len(runs) - 7, 6)]
    symbols.append("".join(map(str, runs[-7:])))
    values = [table[s] for s in symbols]
    assert values[0] == code128.START_B and values[-1] == code128.STOP
    text = "".join(chr(v + 32) for v in values[1:-2])
    assert text == letters.NAME
    weighted = values[0] + sum(i * v for i, v in enumerate(values[1:-2], start=1))
    assert weighted % 103 == values[-2] == 65


@pytest.mark.parametrize(
    "font",
    [
        letters.bold_caps(),
        letters.bold_caps(monospace=0.9),
        letters.beam_caps(),
        letters.round_lower(),
    ],
    ids=lambda f: f.name,
)
def test_glyph_ink_stays_inside_its_declared_bounds(font):
    """Text rendering skips pixels outside each glyph's bounds, so ink must stay inside."""
    gx, gy = grid.uv(240, 240)
    for char, glyph in font.glyphs.items():
        x0, y0, x1, y1 = glyph.bounds(pad=0.0)
        # Sample a box twice the size of the bounds; ink outside them is a bug.
        x = x0 - 0.5 + gx * (x1 - x0 + 1.0)
        y = y0 - 0.5 + gy * (y1 - y0 + 1.0)
        ink = glyph.shape(x, y) < 0
        outside = (x < x0 - 1e-3) | (x > x1 + 1e-3) | (y < y0 - 1e-3) | (y > y1 + 1e-3)
        assert ink.any(), char
        assert not np.any(ink & outside), f"{font.name} {char!r} draws outside its bounds"
