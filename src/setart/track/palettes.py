"""Palettes for track covers: the light at the heart, the sheets round it, the night outside.

``sheets`` run from the lowest family to the highest; a cover with fewer or more sheets
than colours blends along the run. ``night`` colours the sheets that carry the shape out
to the edge of the cover, nearest first.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np

from setart.blocks import color


@dataclass(frozen=True)
class Paper:
    name: str
    heart: str
    ink: str
    sheets: tuple[str, ...]
    night: tuple[str, ...]
    letters: str
    moods: str = "minor major"  # the keys it suits
    banded: bool = False  # take the colours in turn, flat, rather than blending along them

    def sheet_colours(self, count: int) -> np.ndarray:
        if self.banded:
            return _stops([self.sheets[i % len(self.sheets)] for i in range(count)])
        return _along(self.sheets[: count + 3], count)  # a few sheets stay clear of the night

    def night_colours(self, count: int) -> np.ndarray:
        return _along(self.night, count)


def _stops(codes: Sequence[str]) -> np.ndarray:
    return np.array([color.hex_rgb(c) for c in codes], dtype=np.float32)


def _along(codes: tuple[str, ...], count: int) -> np.ndarray:
    """``count`` colours evenly along a run of them, the first and the last always there."""
    stops = _stops(codes)
    at = np.linspace(0.0, len(stops) - 1, count) if count > 1 else np.zeros(1)
    low = np.minimum(np.floor(at).astype(int), len(stops) - 1)
    high = np.minimum(low + 1, len(stops) - 1)
    return stops[low] + (stops[high] - stops[low]) * (at - low)[:, None].astype(np.float32)


PAPERS = (
    Paper(
        "dusk",
        heart="#fff3c4",
        ink="#d8285f",
        sheets=(
            "#ffe08a",
            "#ffc24a",
            "#ff9a24",
            "#ff7446",
            "#f8486a",
            "#d3207a",
            "#96188a",
            "#5d1a7c",
        ),
        night=("#33196a", "#24175a", "#191447", "#110f36", "#0b0b28"),
        letters="#ffc24a",
        moods="minor",
    ),
    Paper(
        "lagoon",
        heart="#fdf3d0",
        ink="#e0523f",
        sheets=(
            "#f9dc8c",
            "#f6b25e",
            "#ee7f54",
            "#d2495f",
            "#8f3a78",
            "#4b3f8c",
            "#2f5fa0",
            "#1f86a0",
        ),
        night=("#17706e", "#115a5c", "#0d474c", "#0a363d", "#07272e"),
        letters="#f6b25e",
    ),
    Paper(
        "rye",
        heart="#f6ecd4",
        ink="#1b1a17",
        sheets=(
            "#f08a1d",
            "#1d1b18",
            "#f3e4bf",
            "#2f6b4f",
            "#e8641b",
            "#171512",
            "#efd9a4",
            "#3f7d5a",
        ),
        night=("#1f1c18", "#d9571a", "#181613", "#2a5c45", "#12110f"),
        letters="#f6ecd4",
        banded=True,
    ),
    Paper(
        "acid",
        heart="#fdffd6",
        ink="#6a1fc2",
        sheets=(
            "#f3ff4d",
            "#cdf02b",
            "#8fe03a",
            "#2fc46a",
            "#0fa08c",
            "#1573a8",
            "#3b45b8",
            "#5f22b0",
        ),
        night=("#431584", "#321169", "#240e50", "#190b3a", "#100826"),
        letters="#d8f531",
        moods="minor",
    ),
    Paper(
        "noon",
        heart="#1d2a5b",
        ink="#ffd166",
        sheets=(
            "#2b3f8f",
            "#3f63c4",
            "#5a93e6",
            "#8fc3ee",
            "#ffd98a",
            "#ffb56b",
            "#ff8f73",
            "#f46f7b",
        ),
        night=("#f7a58c", "#f9bf9f", "#fbd4b4", "#fde5c9", "#fff2de"),
        letters="#1d2a5b",
        moods="major",
    ),
    Paper(
        "ember",
        heart="#fff6da",
        ink="#a3121f",
        sheets=(
            "#ffe27a",
            "#ffb930",
            "#ff8412",
            "#f4511e",
            "#d42a24",
            "#a3172b",
            "#74122f",
            "#4c0f2c",
        ),
        night=("#330c25", "#270a1e", "#1d0818", "#150612", "#0e040c"),
        letters="#ffb930",
    ),
)


def order(minor: bool) -> tuple[Paper, ...]:
    """The palettes as the seeds walk through them: those that suit the key come first."""
    mood = "minor" if minor else "major"
    return tuple(sorted(PAPERS, key=lambda p: mood not in p.moods))


def named(name: str) -> Paper:
    for paper in PAPERS:
        if paper.name == name:
            return paper
    known = ", ".join(p.name for p in PAPERS)
    raise ValueError(f"no palette {name!r}; choose from auto, {known}")
