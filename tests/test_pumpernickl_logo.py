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
motifs = importlib.import_module("setart_albums.pumpernickl_logo.motifs")


def test_renders_the_finals_and_a_sheet():
    arts, _ = render(TEMPLATE, 1, scale=0.04)
    names = [f"{a.name}.{a.format}" for a in arts]
    assert names == [
        "3-sauerteig.png",
        "6-etikett.png",
        "6-etikett-transparent.png",
        "8-scheunenfete.png",
        "sheet.jpg",
    ]
    for art in arts[:4]:
        assert art.size == (120, 120)
    cut = arts[2].frames[0]
    assert cut.shape == (120, 120, 4)
    assert cut[0, 0, 3] == 0 and cut[60, 60, 3] == 1  # clear corners, solid label


def test_renders_round_one():
    arts, _ = render(TEMPLATE, 1, {"designs": "1,2,3,4,5", "sheet": "false"}, scale=0.04)
    assert [a.name for a in arts] == [
        "1-hofplatte",
        "2-fachwerk",
        "3-sauerteig",
        "4-alufolie",
        "5-strichcode",
    ]


def test_one_design_at_a_time():
    arts, _ = render(TEMPLATE, 1, {"designs": "2"}, scale=0.04)
    assert [a.name for a in arts] == ["2-fachwerk"]


def test_round_two_drafts():
    arts, _ = render(TEMPLATE, 1, {"designs": "6,7", "transparent": "false"}, scale=0.04)
    assert [f"{a.name}.{a.format}" for a in arts] == [
        "6-etikett.png",
        "7-teigplatte.png",
        "sheet.jpg",
    ]


def test_bandcamp_target_gives_jpegs_under_its_limit():
    arts, _ = render(TEMPLATE, 1, {"target": "bandcamp"}, scale=0.04)
    assert [f"{a.name}.{a.format}" for a in arts] == [
        "3-sauerteig.jpg",
        "6-etikett.jpg",
        "8-scheunenfete.jpg",
        "sheet.jpg",
    ]  # no cut-out: a JPEG has no transparency
    for art in arts[:3]:
        assert art.size == (120, 120)
        assert art.options["max_bytes"] == 5 * 1000 * 1000


def test_unknown_target_is_refused():
    with pytest.raises(ValueError, match="no target"):
        render(TEMPLATE, 1, {"target": "myspace", "designs": "3"}, scale=0.04)


def test_barcode_wave_keeps_every_bar_across_the_scan_band():
    """The waveform barcode must still read as the plain code along its middle line."""
    xs = np.linspace(-0.5, 0.5, 4001, dtype=np.float32)
    ys = np.linspace(-0.12, 0.12, 241, dtype=np.float32)
    x, y = np.meshgrid(xs, ys)
    px = float(xs[1] - xs[0])
    rng = np.random.default_rng(0)
    width = 0.8
    mask = motifs.barcode_wave(rng, x, y, px, letters.NAME, 0.0, 0.0, width, 0.2, 0.04)
    mods = code128.modules(letters.NAME)
    m = width / len(mods)
    for band_y in (-0.015, 0.0, 0.015):
        row = mask[int(np.argmin(np.abs(ys - band_y)))]
        centres = -width / 2 + (np.arange(len(mods)) + 0.5) * m
        sampled = row[np.searchsorted(xs, centres)] > 0.5
        assert sampled.tolist() == mods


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
