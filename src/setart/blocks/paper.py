"""Cut paper: sheets laid on one another, each with an edge cut in it, lit from below.

A sheet is one flat colour and a field ``d``: how far each pixel is from the cut edge,
positive where there is paper and negative where it is cut away. :func:`lay` puts a sheet
on top of an image. The cut edge catches the light, and the sheet throws a soft shadow on
whatever lies under it, just inside the cut. Lay the lowest sheet first.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class Cut:
    """How a cut edge looks. Lengths are in the units of ``d``, strengths from 0 to 1."""

    rim: float = 0.40  # how brightly the edge catches the light
    rim_width: float = 0.005
    shadow: float = 0.55  # how dark the shadow is at the edge
    reach: float = 0.022  # how far the shadow falls
    light: tuple[float, float, float] = (1.0, 0.95, 0.80)


def _falloff(distance: np.ndarray, width: float) -> np.ndarray:
    return np.exp(-np.maximum(distance, 0.0) / max(width, 1e-6))


def lay(
    under: np.ndarray,
    d: np.ndarray,
    colour: Sequence[float],
    softness: float,
    cut: Cut = Cut(),  # noqa: B008 - frozen, so sharing one default is safe
    texture: np.ndarray | None = None,
) -> np.ndarray:
    """``under`` with one more sheet on it. ``softness`` is the width of the anti-aliased
    edge (one pixel, usually) and ``texture`` a field that lightens and darkens the paper."""
    tint = np.asarray(colour, dtype=np.float32)
    sheet = tint * np.ones_like(under)
    if texture is not None:
        sheet = sheet * (1.0 + texture)[..., None]
    rim = cut.rim * _falloff(d, cut.rim_width)
    sheet = sheet + (np.asarray(cut.light, dtype=np.float32) - sheet) * rim[..., None]
    shade = 1.0 - cut.shadow * _falloff(-d, cut.reach) * (d < 0)
    below = under * shade[..., None]
    paper = np.clip(d / max(softness, 1e-6) + 0.5, 0.0, 1.0)
    return np.clip(below + (sheet - below) * paper[..., None], 0.0, 1.0).astype(np.float32)
