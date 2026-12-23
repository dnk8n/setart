"""The cover of a track: its whole arrangement cut out of paper, with a light behind it.

Two scenes share the same sheets, one for each family of instruments:

``bloom``
    Once round, clockwise from the bottom, is the whole track. A sheet is as thick as its
    family is busy, so breakdowns pinch the shape and full sections make it swell.
``hills``
    The track runs from left to right as ridges, lowest and nearest first.

At the light is the track's own rhythm: its hits on a clock whose circle is one bar.
"""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass, replace
from typing import ClassVar

import numpy as np

from setart.blocks import color, field, grid, lettering, noise, paper, post, shapes
from setart.core.artefact import Artefact
from setart.core.seed import Seeds
from setart.core.targets import BANDCAMP
from setart.core.template import RenderContext, Template

from . import letters, palettes
from .score import FAMILIES, Track

ROUND = 8192  # points round the shape: enough for a smooth edge at full size
TILE = 160  # pixels painted at a time: few sheets meet in one tile
AWAY = 0.25  # further from its edge than this, a sheet changes nothing
HEART = 0.19  # radius of the light
THINNEST = 0.010  # a silent family's sheet still shows, as a line
SCALLOP = 0.008
STRUCK = ("kick", "drums", "hands", "hats")  # their sheets have a scalloped edge

#: How thick a family's sheet is for the same playing: what leads takes the most room.
WEIGHTS = {
    "kick": 0.75,
    "bass": 0.95,
    "drums": 0.75,
    "hands": 0.70,
    "hats": 0.65,
    "lead": 1.30,
    "mallets": 0.75,
    "keys": 1.00,
    "strings": 0.95,
    "winds": 1.05,
    "voices": 0.90,
    "places": 0.70,
}


@dataclass
class Params:
    scene: str = "auto"  # bloom, hills, or auto: the seed picks
    palette: str = "auto"  # one of palettes.PAPERS, or auto: the seed walks through them
    lettering: bool = True  # cut the title out of the front sheet
    melt: float = 0.13  # how far the shape strays from a drawn circle or a level line
    ease: float = 0.045  # how gently one section turns into the next, as a part of the track
    surround: int = 5  # sheets between the shape and the edge of the cover
    grain: float = 0.014


@dataclass(frozen=True)
class Canvas:
    """The picture's coordinates, straight and melted."""

    width: int
    height: int
    pixel: float
    x: np.ndarray
    y: np.ndarray
    mx: np.ndarray
    my: np.ndarray
    fibre: np.ndarray


class TrackCover(Template):
    """Base for a track's own album: set ``track``, ``name`` and ``description``."""

    version = "1"
    Params = Params
    track: ClassVar[Track]

    def render(self, ctx: RenderContext) -> list[Artefact]:
        w, h = ctx.size(BANDCAMP.width, BANDCAMP.height)
        image = draw(self.track, ctx.params, ctx.seed, w, h)
        return [Artefact.still("cover", image, format="jpg", **BANDCAMP.options)]


def draw(track: Track, p: Params, seed: int, width: int, height: int) -> np.ndarray:
    seeds = Seeds(seed)
    colours = _colours(track, p.palette, seed)
    canvas = _canvas(seeds, width, height, p.melt)
    scenes = {"bloom": _bloom, "hills": _hills}
    scene = ("bloom", "hills", "bloom")[seed % 3] if p.scene == "auto" else p.scene
    if scene not in scenes:
        raise ValueError(f"no scene {p.scene!r}; choose from auto, {', '.join(scenes)}")
    image = scenes[scene](canvas, track, colours, p)
    if p.lettering:
        image = _title(image, canvas, track.title, colours)
    image = post.vignette(image, 0.28)
    return post.grain(image, seeds.rng("grain"), p.grain)


def _colours(track: Track, name: str, seed: int) -> palettes.Paper:
    """The palette asked for. On auto, six seeds in a row show six palettes, those that suit
    the key first, and the next six pair them with other scenes."""
    if name != "auto":
        return palettes.named(name)
    papers = palettes.order(track.minor)
    return papers[(seed + seed // len(papers)) % len(papers)]


def _canvas(seeds: Seeds, w: int, h: int, melt: float) -> Canvas:
    x, y = grid.centered(w, h)
    small = max(48, w // 3), max(48, h // 3)  # both fields are smooth, so a third will do
    sx, sy = grid.centered(*small)
    _, (wx, wy) = noise.domain_warp(
        seeds.rng("melt"), sx, sy, scale=0.9, strength=0.3, iterations=1, octaves=2
    )
    fibre = noise.FBM(seeds.rng("fibre"), 4)(sx * 70, sy * 70)
    amount = field.smoothstep(0.1, 1.0, np.hypot(x, y)) * melt
    return Canvas(
        w,
        h,
        grid.pixel_size(w, h),
        x,
        y,
        x + field.resize(wx, w, h) * amount,
        y + field.resize(wy, w, h) * amount,
        0.06 * field.resize(fibre, w, h),
    )


# -- the shape of the track ------------------------------------------------------------


def _smooth(level: np.ndarray, width: int, cyclic: bool = True) -> np.ndarray:
    """A moving average with soft shoulders, round the circle or up to both ends."""
    kernel = np.hanning(max(3, width) | 1)
    kernel /= kernel.sum()
    pad = len(kernel)
    ends = "wrap" if cyclic else "edge"
    return np.convolve(np.pad(level, pad, mode=ends), kernel, "same")[pad:-pad]


def _thickness(track: Track, ease: float, cyclic: bool) -> dict[str, np.ndarray]:
    """How thick each family's sheet is along the track, at ``ROUND`` points."""
    at = (np.arange(ROUND) + 0.5) / ROUND
    out = {}
    for family, levels in track.levels().items():
        middle = (np.arange(len(levels)) + 0.5) / len(levels)
        along = np.interp(at, middle, levels * WEIGHTS[family], period=1.0 if cyclic else None)
        out[family] = _smooth(along, int(ROUND * ease), cyclic)
    return out


def _edges(track: Track, p: Params, room: float, cyclic: bool) -> np.ndarray:
    """Where each family's sheet begins and the last one ends, from 0 to about ``room``."""
    thick = _thickness(track, p.ease, cyclic)
    total = np.percentile(np.sum(list(thick.values()), axis=0), 98)
    sheets = [t * room / total + THINNEST for t in thick.values()]
    edges = np.concatenate([np.zeros((1, ROUND)), np.cumsum(sheets, axis=0)])
    for i, family in enumerate(thick):
        if family in STRUCK:
            played = np.minimum(1.0, thick[family] / (0.5 * thick[family].max()))
            edges[i + 1] += SCALLOP * _scallops(track) * played
    return edges


def _scallops(track: Track) -> np.ndarray:
    """One small bow for each bar, or for each beat when the track is only a few bars."""
    bows = track.bars * (1 if track.bars >= 48 else 4)
    return np.abs(np.sin(np.pi * (np.arange(ROUND) + 0.5) / ROUND * bows))


# -- scenes ----------------------------------------------------------------------------


def _bloom(c: Canvas, track: Track, colours: palettes.Paper, p: Params) -> np.ndarray:
    middle = -0.05 if p.lettering else 0.0  # leave the title some room
    edges = [HEART + e for e in _edges(track, p, 0.88 - HEART, cyclic=True)]
    families = len(edges) - 1
    shape = edges[-1]
    for k in range(p.surround):
        calm = _smooth(shape, int(ROUND * (0.06 + 0.10 * k)))
        edges.append(np.maximum(calm + 0.07 + 0.10 * k + 0.012 * k * k, edges[-1] + 0.035))
    tints = [*colours.sheet_colours(families), *colours.night_colours(p.surround + 1)]
    turn = np.mod(np.arctan2(c.my - middle, c.mx) / (2 * np.pi) - 0.25, 1.0)
    away = np.hypot(c.mx, c.my - middle)
    light = color.solid(c.width, c.height, color.hex_rgb(colours.heart))
    image = _figure(c, light, track.rhythm(), colours.ink, 0.0, middle, HEART)
    return _stack(c, image, turn, away, _closed(np.array(edges), cyclic=True), tints)


def _hills(c: Canvas, track: Track, colours: palettes.Paper, p: Params) -> np.ndarray:
    floor = 0.66 if p.lettering else 0.86  # the front sheet, with the title in it
    rolling = replace(p, ease=2.2 * p.ease)  # hills, rather than cliffs
    ridges = floor - _edges(track, rolling, 0.98, cyclic=False)
    tints = colours.sheet_colours(len(ridges) - 1)
    night = colours.night_colours(p.surround + 1)
    image = _sky(c, colours, night)
    image = _disc(c, image, track, colours, 0.0, -0.60, 0.20)
    along = np.clip((c.mx + 1.0) / 2.0, 0.0, 1.0)
    edges = _closed(ridges[::-1], cyclic=False)
    return _stack(c, image, along, c.my, edges, [*tints[::-1], night[1]])


def _closed(edges: np.ndarray, cyclic: bool) -> np.ndarray:
    """The edges with one more point: the first again round a circle, else the last."""
    return np.concatenate([edges, edges[:, :1] if cyclic else edges[:, -1:]], axis=1).astype(
        np.float32
    )


def _stack(
    c: Canvas,
    image: np.ndarray,
    along: np.ndarray,
    away: np.ndarray,
    edges: np.ndarray,
    tints: list[np.ndarray],
) -> np.ndarray:
    """Lay one sheet for each edge, a tile at a time, leaving out the sheets that don't
    reach a tile and those that others cover there."""
    at = along * ROUND
    low = np.minimum(at.astype(np.int64), ROUND - 1)
    part = (at - low).astype(np.float32)
    out = image.copy()
    for tile in _tiles(c.width, c.height):
        a, here, f = low[tile], away[tile], part[tile]
        reach = edges[:, a.min() : a.max() + 2]
        covering = np.flatnonzero(here.min() - reach.max(axis=1) > AWAY)
        first = covering[-1] if len(covering) else 0
        for i in range(first, len(edges)):
            if here.max() - reach[i].min() < -AWAY:
                continue
            cut = paper.Cut(rim=0.40 * (1 - i / (len(edges) + 1)))
            d = here - (edges[i][a] + (edges[i][a + 1] - edges[i][a]) * f)
            out[tile] = paper.lay(out[tile], d, tints[i], c.pixel, cut, c.fibre[tile])
    return out


def _tiles(width: int, height: int) -> Iterator[tuple[slice, slice]]:
    for top in range(0, height, TILE):
        for left in range(0, width, TILE):
            yield slice(top, top + TILE), slice(left, left + TILE)


# -- the light, and the rhythm on it ---------------------------------------------------


def _sky(c: Canvas, colours: palettes.Paper, night: np.ndarray) -> np.ndarray:
    """Sheets of sky, darkest at the top, each lower than the one behind it."""
    image = color.solid(c.width, c.height, night[-1])
    for i, tint in enumerate(night[::-1][1:]):
        d = c.my - (-1.0 + 0.30 * (i + 1) + 0.05 * np.sin(3 * c.mx + 2.1 * i))
        image = paper.lay(image, d, tint, c.pixel, paper.Cut(rim=0.12), c.fibre)
    return image


def _disc(
    c: Canvas,
    image: np.ndarray,
    track: Track,
    colours: palettes.Paper,
    x: float,
    y: float,
    r: float,
) -> np.ndarray:
    d = shapes.circle(c.x, c.y, x, y, r)
    light = np.asarray(color.hex_rgb(colours.heart), dtype=np.float32)
    halo = 0.5 * np.exp(-np.maximum(d, 0.0) / 0.16)
    image = color.mix(image, light * np.ones_like(image), halo)
    disc = _figure(c, light * np.ones_like(image), track.rhythm(), colours.ink, x, y, r)
    return color.mix(image, disc, shapes.fill(d, c.pixel))


def _figure(
    c: Canvas,
    image: np.ndarray,
    rhythm: tuple[float, ...],
    ink: str,
    x: float,
    y: float,
    r: float,
) -> np.ndarray:
    """The bar as a clock: a small dot for each step, a large one for each hit, joined up."""
    if not rhythm:
        return image
    ring = r * 0.74

    def on(turn: float) -> tuple[float, float]:
        return x + ring * np.sin(2 * np.pi * turn), y - ring * np.cos(2 * np.pi * turn)

    hits = [on(t) for t in rhythm]
    box = _around(c, x, y, r)
    px, py = c.x[box], c.y[box]
    parts = [shapes.circle(px, py, *on(i / 16), r * 0.026) for i in range(16)]
    parts += [shapes.circle(px, py, *hit, r * 0.085) for hit in hits]
    parts += [
        shapes.segment(px, py, *a, *b) - r * 0.024
        for a, b in zip(hits, hits[1:] + hits[:1], strict=True)
    ]
    mask = shapes.fill(shapes.union(*parts), c.pixel)
    out = image.copy()
    tint = np.asarray(color.hex_rgb(ink), dtype=np.float32)
    out[box] = color.mix(image[box], tint * np.ones_like(image[box]), mask)
    return out


def _around(c: Canvas, x: float, y: float, r: float) -> tuple[slice, slice]:
    """The pixels of the square round a circle."""
    columns = np.searchsorted(c.x[0], (x - r, x + r))
    rows = np.searchsorted(c.y[:, 0], (y - r, y + r))
    return slice(*map(int, rows)), slice(*map(int, columns))


# -- the title -------------------------------------------------------------------------


def _title(image: np.ndarray, c: Canvas, title: str, colours: palettes.Paper) -> np.ndarray:
    font = letters.capitals()
    text = letters.spelled(title, font)
    if not text:
        return image
    lines = _lines(font, text)
    size = _size(font, lines)
    placed = []
    for i, line in enumerate(reversed(lines)):
        placed += lettering.line(font, line, size, y=0.89 - 1.55 * size * i, tracking=TRACKING)
    ink = lettering.sdf(placed, c.x, c.y, margin=0.05)
    light = np.asarray(color.hex_rgb(colours.letters), dtype=np.float32)
    halo = np.exp(-np.maximum(ink, 0.0) / 0.022) * 0.16 * (ink > 0)
    image = color.mix(image, light * np.ones_like(image), halo)
    depth = 1.0 - 0.38 * np.exp(np.minimum(ink, 0.0) / 0.006)
    return color.mix(image, light * depth[..., None], shapes.fill(ink, c.pixel))


TRACKING = 0.06
WIDEST = 1.62  # of a cover that is 2 wide


def _size(font: lettering.Font, lines: list[str]) -> float:
    widest = max(font.offsets(line, TRACKING)[1] for line in lines)
    return min(0.105 if len(lines) == 1 else 0.085, WIDEST / max(widest, 1.0))


def _lines(font: lettering.Font, text: str) -> list[str]:
    """One line, or two when one would be small: broken where both come out most alike."""
    words = text.split(" ")
    if len(words) == 1 or font.offsets(text, TRACKING)[1] * 0.075 <= WIDEST:
        return [text]
    breaks = [(" ".join(words[:i]), " ".join(words[i:])) for i in range(1, len(words))]
    return list(min(breaks, key=lambda b: max(font.offsets(line, TRACKING)[1] for line in b)))


assert set(WEIGHTS) == set(FAMILIES)
