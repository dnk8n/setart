"""Capitals for a track's title, drawn as strokes: one weight, round ends, open shapes."""

from __future__ import annotations

import unicodedata

import numpy as np

from setart.blocks.lettering import Arc, Font, Glyph, Line, strokes

HALF = np.pi


def _turn(degrees: float) -> float:
    return degrees * np.pi / 180


def capitals(weight: float = 0.17) -> Font:
    """Capitals, figures and the marks a title uses. Cap height is 1."""
    w = weight

    def glyph(width: float, *parts: Line | Arc, bottom: float = 0.0) -> Glyph:
        return Glyph(width, strokes(w, *parts), bottom=bottom - w / 2, top=1 + w / 2)

    r = 0.33
    over = Arc(r, 1 - r, r, _turn(25), _turn(180))
    under = Arc(r, r, r, _turn(180), _turn(335))
    side = Line(0, r, 0, 1 - r)
    ring = (
        Arc(r, 1 - r, r, 0, HALF),
        side,
        Arc(r, r, r, HALF, 2 * HALF),
        Line(2 * r, r, 2 * r, 1 - r),
    )
    stem = Line(0, 0, 0, 1)
    bowl = (
        stem,
        Line(0, 1, 0.3, 1),
        Arc(0.3, 0.74, 0.26, -HALF / 2, HALF / 2),
        Line(0, 0.48, 0.3, 0.48),
    )
    full = 2 * HALF - 1e-3
    glyphs = {
        "A": glyph(0.68, Line(0, 0, 0.34, 1), Line(0.34, 1, 0.68, 0), Line(0.12, 0.34, 0.56, 0.34)),
        "B": glyph(
            0.60,
            stem,
            Line(0, 1, 0.3, 1),
            Arc(0.3, 0.76, 0.24, -HALF / 2, HALF / 2),
            Line(0, 0.52, 0.34, 0.52),
            Arc(0.34, 0.26, 0.26, -HALF / 2, HALF / 2),
            Line(0, 0, 0.34, 0),
        ),
        "C": glyph(0.64, over, side, under),
        "D": glyph(
            0.64,
            stem,
            Line(0, 1, 0.28, 1),
            Arc(0.28, 0.64, 0.36, 0, HALF / 2),
            Line(0.64, 0.36, 0.64, 0.64),
            Arc(0.28, 0.36, 0.36, -HALF / 2, 0),
            Line(0, 0, 0.28, 0),
        ),
        "E": glyph(0.5, stem, Line(0, 1, 0.5, 1), Line(0, 0.52, 0.42, 0.52), Line(0, 0, 0.5, 0)),
        "F": glyph(0.5, stem, Line(0, 1, 0.5, 1), Line(0, 0.52, 0.42, 0.52)),
        "G": glyph(
            0.66,
            over,
            side,
            Arc(r, r, r, HALF, 2 * HALF),
            Line(2 * r, r, 2 * r, 0.46),
            Line(0.4, 0.46, 2 * r, 0.46),
        ),
        "H": glyph(0.62, stem, Line(0.62, 0, 0.62, 1), Line(0, 0.52, 0.62, 0.52)),
        "I": glyph(0.0, stem),
        "J": glyph(0.46, Line(0.46, 1, 0.46, 0.24), Arc(0.23, 0.24, 0.23, HALF, 2 * HALF)),
        "K": glyph(0.58, stem, Line(0, 0.38, 0.54, 1), Line(0.19, 0.6, 0.58, 0)),
        "L": glyph(0.48, stem, Line(0, 0, 0.48, 0)),
        "M": glyph(
            0.78, stem, Line(0, 1, 0.39, 0.36), Line(0.39, 0.36, 0.78, 1), Line(0.78, 1, 0.78, 0)
        ),
        "N": glyph(0.62, stem, Line(0, 1, 0.62, 0), Line(0.62, 0, 0.62, 1)),
        "O": glyph(0.66, *ring),
        "P": glyph(0.56, *bowl),
        "Q": glyph(0.70, *ring, Line(0.42, 0.24, 0.7, -0.05), bottom=-0.05),
        "R": glyph(0.58, *bowl, Line(0.28, 0.48, 0.58, 0)),
        "S": glyph(
            0.56,
            Arc(0.28, 0.75, 0.25, _turn(25), _turn(270)),
            Arc(0.28, 0.25, 0.25, _turn(-155), _turn(90)),
        ),
        "T": glyph(0.6, Line(0, 1, 0.6, 1), Line(0.3, 1, 0.3, 0)),
        "U": glyph(
            0.62,
            Line(0, 1, 0, 0.31),
            Arc(0.31, 0.31, 0.31, HALF, 2 * HALF),
            Line(0.62, 0.31, 0.62, 1),
        ),
        "V": glyph(0.64, Line(0, 1, 0.32, 0), Line(0.32, 0, 0.64, 1)),
        "W": glyph(
            0.92,
            Line(0, 1, 0.23, 0),
            Line(0.23, 0, 0.46, 0.72),
            Line(0.46, 0.72, 0.69, 0),
            Line(0.69, 0, 0.92, 1),
        ),
        "X": glyph(0.6, Line(0, 0, 0.6, 1), Line(0, 1, 0.6, 0)),
        "Y": glyph(
            0.62, Line(0, 1, 0.31, 0.48), Line(0.62, 1, 0.31, 0.48), Line(0.31, 0.48, 0.31, 0)
        ),
        "Z": glyph(0.56, Line(0, 1, 0.56, 1), Line(0.56, 1, 0, 0), Line(0, 0, 0.56, 0)),
        "0": glyph(
            0.6,
            Arc(0.3, 0.7, 0.3, 0, HALF),
            Line(0, 0.3, 0, 0.7),
            Arc(0.3, 0.3, 0.3, HALF, 2 * HALF),
            Line(0.6, 0.3, 0.6, 0.7),
        ),
        "1": glyph(0.22, Line(0, 0.8, 0.22, 1), Line(0.22, 1, 0.22, 0)),
        "2": glyph(
            0.56,
            Arc(0.28, 0.72, 0.28, _turn(-35), _turn(170)),
            Line(0.51, 0.56, 0, 0),
            Line(0, 0, 0.56, 0),
        ),
        "3": glyph(
            0.55,
            Arc(0.27, 0.75, 0.25, _turn(-90), _turn(150)),
            Arc(0.28, 0.26, 0.26, _turn(-155), _turn(90)),
        ),
        "4": glyph(0.6, Line(0.44, 0, 0.44, 1), Line(0.44, 1, 0, 0.3), Line(0, 0.3, 0.6, 0.3)),
        "5": glyph(
            0.57,
            Line(0.5, 1, 0.08, 1),
            Line(0.08, 1, 0.05, 0.55),
            Arc(0.26, 0.31, 0.31, _turn(-145), _turn(130)),
        ),
        "6": glyph(0.58, Arc(0.29, 0.29, 0.29, 0, full), Line(0.03, 0.4, 0.36, 1)),
        "7": glyph(0.54, Line(0, 1, 0.54, 1), Line(0.54, 1, 0.16, 0)),
        "8": glyph(0.56, Arc(0.28, 0.76, 0.24, 0, full), Arc(0.28, 0.26, 0.27, 0, full)),
        "9": glyph(0.58, Arc(0.29, 0.71, 0.29, 0, full), Line(0.55, 0.6, 0.22, 0)),
        " ": Glyph(0.30, _nothing, bottom=0.0, top=0.0),
        "-": glyph(0.32, Line(0, 0.45, 0.32, 0.45)),
        "+": glyph(0.40, Line(0, 0.45, 0.40, 0.45), Line(0.2, 0.25, 0.2, 0.65)),
        ".": glyph(0.0, Line(0, 0, 0, 0.001)),
        ",": glyph(0.06, Line(0.06, 0, 0, -0.18), bottom=-0.18),
        ":": glyph(0.0, Line(0, 0.1, 0, 0.101), Line(0, 0.6, 0, 0.601)),
        "'": glyph(0.0, Line(0, 1, 0, 0.8)),
        "!": glyph(0.0, Line(0, 1, 0, 0.34), Line(0, 0, 0, 0.001)),
        "?": glyph(
            0.5,
            Arc(0.25, 0.75, 0.25, _turn(-90), _turn(170)),
            Line(0.25, 0.5, 0.25, 0.32),
            Line(0.25, 0, 0.25, 0.001),
        ),
        "/": glyph(0.44, Line(0, 0, 0.44, 1)),
        "(": glyph(0.2, Arc(0.7, 0.5, 0.7, _turn(135), _turn(225))),
        ")": glyph(0.2, Arc(-0.5, 0.5, 0.7, _turn(-45), _turn(45))),
        "&": glyph(
            0.7,
            Arc(0.3, 0.77, 0.21, _turn(-40), _turn(220)),
            Line(0.14, 0.63, 0.66, 0),
            Arc(0.27, 0.25, 0.25, _turn(120), _turn(330)),
            Line(0.49, 0.13, 0.68, 0.42),
        ),
    }
    return Font("paper-capitals", glyphs, spacing=0.30)


def _nothing(x: np.ndarray, y: np.ndarray) -> np.ndarray:
    return np.full(np.broadcast(x, y).shape, 9.0, dtype=np.float32)


def spelled(title: str, font: Font) -> str:
    """The title in this alphabet: capitals, without accents. Empty when a letter is
    missing: a cover without its title is better than one that misspells it."""
    plain = unicodedata.normalize("NFKD", title.replace("\u2019", "'").replace("\u2013", "-"))
    text = "".join(c for c in plain if not unicodedata.combining(c)).upper()
    text = " ".join(text.split())
    return text if all(c in font.glyphs for c in text) else ""
