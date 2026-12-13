"""Lettering drawn entirely by code.

setart has no font files. A glyph is a signed distance function written in Python, so
text can be filled, outlined, glowed, embossed or warped like any other shape (see
:mod:`setart.blocks.shapes`).

Glyph units: x runs right from the glyph's left edge and y runs *up* from the baseline.
The font decides what 1.0 means (cap height for capitals, x-height for lower case).
Layout functions place glyphs into image coordinates (``blocks.grid.centered``, y down)::

    tall = Glyph(0.2, lambda x, y: shapes.box(x, y, 0, 0, 0.2, 1))
    font = Font("bars", {"I": tall})
    text = line(font, "III", size=0.4)               # cap height 0.4, centred on (0, 0)
    mask = shapes.fill(sdf(text, x, y, margin=0.05), grid.pixel_size(w, h))

Monoline letters are quickest to define with :func:`strokes`, a union of round-capped
:class:`Line` and :class:`Arc` strokes.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from functools import reduce

import numpy as np

from . import shapes

Shape = Callable[[np.ndarray, np.ndarray], np.ndarray]


@dataclass(frozen=True)
class Glyph:
    """One character: the ``width`` of its ink, its SDF ``shape`` and its vertical extent."""

    width: float
    shape: Shape
    bottom: float = 0.0  # lowest ink, e.g. a descender or overshoot below the baseline
    top: float = 1.0  # highest ink, e.g. an ascender or a dot
    lsb: float = 0.0  # extra space before the glyph (negative tucks it in)
    rsb: float = 0.0  # extra space after the glyph

    def bounds(self, pad: float = 0.03) -> tuple[float, float, float, float]:
        """Box (x0, y0, x1, y1) in glyph units that contains all of the ink."""
        return (-pad, self.bottom - pad, self.width + pad, self.top + pad)


@dataclass(frozen=True)
class Font:
    """A set of glyphs plus spacing rules. ``kerning`` maps pairs such as ``"AV"`` to an
    adjustment of the gap between them, in glyph units."""

    name: str
    glyphs: Mapping[str, Glyph]
    spacing: float = 0.1
    kerning: Mapping[str, float] = field(default_factory=dict)
    monospace: float | None = None  # if set, each glyph is centred in a cell this wide

    def glyph(self, char: str) -> Glyph:
        try:
            return self.glyphs[char]
        except KeyError:
            have = "".join(sorted(self.glyphs))
            raise KeyError(f"font {self.name!r} has no {char!r}; it has {have!r}") from None

    def offsets(self, text: str, tracking: float = 0.0) -> tuple[list[float], float]:
        """Left edge of each glyph and the total width of ``text``, in glyph units."""
        xs: list[float] = []
        cursor = 0.0
        prev = ""
        for ch in text:
            g = self.glyph(ch)
            if self.monospace is not None:
                if xs:
                    cursor += tracking
                xs.append(cursor + (self.monospace - g.width) / 2)
                cursor += self.monospace
                continue
            if prev:
                cursor += self.spacing + tracking + self.kerning.get(prev + ch, 0.0)
            cursor += g.lsb
            xs.append(cursor)
            cursor += g.width + g.rsb
            prev = ch
        return xs, cursor


@dataclass(frozen=True)
class Placed:
    """A glyph positioned in the image. (x, y) is its baseline-left point, ``size`` the
    image units per glyph unit, ``angle`` the direction of its baseline (radians, image
    coordinates with y down) and ``slant`` an italic shear."""

    glyph: Glyph
    x: float
    y: float
    size: float
    angle: float = 0.0
    slant: float = 0.0

    def to_glyph(self, x: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        dx, dy = x - self.x, y - self.y
        c, s = np.cos(self.angle), np.sin(self.angle)
        u = (dx * c + dy * s) / self.size
        v = (dx * s - dy * c) / self.size
        if self.slant:
            u = u - self.slant * v
        return u, v

    def to_image(self, gx: float, gy: float) -> tuple[float, float]:
        u = gx + self.slant * gy
        c, s = np.cos(self.angle), np.sin(self.angle)
        return (
            float(self.x + self.size * (u * c + gy * s)),
            float(self.y + self.size * (u * s - gy * c)),
        )

    def image_bounds(self, pad: float = 0.03) -> tuple[float, float, float, float]:
        x0, y0, x1, y1 = self.glyph.bounds(pad)
        pts = [self.to_image(gx, gy) for gx in (x0, x1) for gy in (y0, y1)]
        xs, ys = zip(*pts, strict=True)
        return min(xs), min(ys), max(xs), max(ys)


def line(
    font: Font,
    text: str,
    size: float,
    x: float = 0.0,
    y: float | None = None,
    align: str = "center",
    tracking: float = 0.0,
    slant: float = 0.0,
) -> list[Placed]:
    """Set ``text`` on a straight baseline. ``x`` is the left, centre or right point
    depending on ``align``; ``y`` is the baseline, defaulting to vertically centring a
    one-unit-high line (caps or x-height) on 0."""
    xs, width = font.offsets(text, tracking)
    start = {"left": x, "center": x - width * size / 2, "right": x - width * size}[align]
    base = size / 2 if y is None else y
    return [
        Placed(font.glyph(ch), start + gx * size, base, size, 0.0, slant)
        for ch, gx in zip(text, xs, strict=True)
    ]


def arc(
    font: Font,
    text: str,
    size: float,
    radius: float,
    cx: float = 0.0,
    cy: float = 0.0,
    angle: float = -np.pi / 2,
    tracking: float = 0.0,
) -> list[Placed]:
    """Set ``text`` on a circle of ``radius`` (the baseline), centred on ``angle``
    (image coordinates, so -pi/2 is the top), reading clockwise with letters upright
    away from the centre. Each glyph is rotated rigidly, not bent."""
    xs, width = font.offsets(text, tracking)
    out = []
    for ch, gx in zip(text, xs, strict=True):
        g = font.glyph(ch)
        mid = angle + ((gx + g.width / 2) - width / 2) * size / radius
        theta = mid + np.pi / 2
        px, py = cx + radius * np.cos(mid), cy + radius * np.sin(mid)
        half = g.width * size / 2
        out.append(Placed(g, px - half * np.cos(theta), py - half * np.sin(theta), size, theta))
    return out


def bounds(placed: Sequence[Placed], pad: float = 0.0) -> tuple[float, float, float, float]:
    """Image-space box around all placed glyphs (from their declared extents)."""
    boxes = [p.image_bounds(pad) for p in placed]
    return (
        min(b[0] for b in boxes),
        min(b[1] for b in boxes),
        max(b[2] for b in boxes),
        max(b[3] for b in boxes),
    )


def _is_regular_grid(x: np.ndarray, y: np.ndarray) -> bool:
    return (
        x.ndim == 2
        and x.shape == y.shape
        and x.size > 0
        and bool(np.array_equal(x[0], x[-1]))
        and bool(np.array_equal(y[:, 0], y[:, -1]))
        and bool(np.all(np.diff(x[0]) > 0))
        and bool(np.all(np.diff(y[:, 0]) > 0))
    )


def sdf(
    placed: Sequence[Placed], x: np.ndarray, y: np.ndarray, margin: float | None = None
) -> np.ndarray:
    """Signed distance to the union of placed glyphs, in image units.

    With ``margin`` set, each glyph is only evaluated near its box and the result is capped
    at ``margin``: much faster, and exact for anything that looks no further than
    ``margin`` from the ink (fills, outlines, short glows). Leave it ``None`` for effects
    that need true distances everywhere.
    """
    x = np.asarray(x, dtype=np.float32)
    y = np.asarray(y, dtype=np.float32)
    out = np.full(x.shape, np.inf if margin is None else margin, dtype=np.float32)
    regular = margin is not None and _is_regular_grid(x, y)
    for p in placed:
        region: tuple[slice, ...] | np.ndarray | tuple[()]
        if margin is None:
            region = ()
        else:
            x0, y0, x1, y1 = p.image_bounds()
            x0, y0, x1, y1 = x0 - margin, y0 - margin, x1 + margin, y1 + margin
            if regular:
                cols = np.nonzero((x[0] >= x0) & (x[0] <= x1))[0]
                rows = np.nonzero((y[:, 0] >= y0) & (y[:, 0] <= y1))[0]
                if cols.size == 0 or rows.size == 0:
                    continue
                region = (slice(rows[0], rows[-1] + 1), slice(cols[0], cols[-1] + 1))
            else:
                region = (x >= x0) & (x <= x1) & (y >= y0) & (y <= y1)
                if not region.any():
                    continue
        u, v = p.to_glyph(x[region], y[region])
        d = p.glyph.shape(u, v) * (p.size / np.sqrt(1.0 + p.slant * p.slant))
        out[region] = np.minimum(out[region], d)
    if margin is not None:
        np.minimum(out, margin, out=out)
    return out


# -- monoline helpers ------------------------------------------------------------


@dataclass(frozen=True)
class Line:
    """A straight stroke from (ax, ay) to (bx, by), in glyph units."""

    ax: float
    ay: float
    bx: float
    by: float

    def distance(self, x: np.ndarray, y: np.ndarray) -> np.ndarray:
        return shapes.segment(x, y, self.ax, self.ay, self.bx, self.by)


@dataclass(frozen=True)
class Arc:
    """A circular stroke around (cx, cy), anticlockwise from ``start`` to ``end`` radians
    (glyph units, y up, so 0 is right and pi/2 is up)."""

    cx: float
    cy: float
    r: float
    start: float
    end: float

    def distance(self, x: np.ndarray, y: np.ndarray) -> np.ndarray:
        return shapes.arc(x, y, self.cx, self.cy, self.r, self.start, self.end)


def strokes(weight: float, *parts: Line | Arc) -> Shape:
    """A monoline shape: round-capped strokes ``weight`` wide along ``parts``."""

    def shape(x: np.ndarray, y: np.ndarray) -> np.ndarray:
        return reduce(np.minimum, (p.distance(x, y) for p in parts)) - np.float32(weight / 2)

    return shape
