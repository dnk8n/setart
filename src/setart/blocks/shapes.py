"""Signed distance functions (SDFs) and soft masks for resolution-independent shapes.

Every SDF here is negative inside, positive outside and zero on the edge, in the same
units as the coordinates passed in. Combine shapes with :func:`union`, :func:`intersect`
and :func:`subtract`, then turn them into anti-aliased masks with :func:`fill` (exact SDF on
a regular grid) or :func:`fill_aa` (any SDF, including ones on warped coordinates).
"""

from __future__ import annotations

from collections.abc import Sequence
from functools import reduce

import numpy as np

Point = tuple[float, float]


def _f32(a) -> np.ndarray:
    return np.asarray(a, dtype=np.float32)


# -- primitives ----------------------------------------------------------------


def circle(x: np.ndarray, y: np.ndarray, cx: float, cy: float, r: float) -> np.ndarray:
    """Signed distance to a circle: negative inside."""
    return (np.hypot(x - cx, y - cy) - r).astype(np.float32)


def box(x: np.ndarray, y: np.ndarray, x0: float, y0: float, x1: float, y1: float) -> np.ndarray:
    """Exact signed distance to the axis-aligned rectangle spanning (x0, y0) to (x1, y1)."""
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    hx, hy = abs(x1 - x0) / 2, abs(y1 - y0) / 2
    dx = np.abs(x - cx) - hx
    dy = np.abs(y - cy) - hy
    outside = np.hypot(np.maximum(dx, 0), np.maximum(dy, 0))
    inside = np.minimum(np.maximum(dx, dy), 0)
    return _f32(outside + inside)


def rounded_box(
    x: np.ndarray, y: np.ndarray, cx: float, cy: float, hx: float, hy: float, radius: float
) -> np.ndarray:
    """Exact signed distance to a rectangle centred on (cx, cy) with half sizes (hx, hy)
    and corners rounded to ``radius`` (clamped to fit)."""
    r = min(radius, hx, hy)
    dx = np.abs(x - cx) - (hx - r)
    dy = np.abs(y - cy) - (hy - r)
    outside = np.hypot(np.maximum(dx, 0), np.maximum(dy, 0))
    inside = np.minimum(np.maximum(dx, dy), 0)
    return _f32(outside + inside - r)


def oriented_box(
    x: np.ndarray, y: np.ndarray, ax: float, ay: float, bx: float, by: float, thickness: float
) -> np.ndarray:
    """Exact signed distance to a straight bar from A to B with flat ends (a beam or stroke)."""
    length = float(np.hypot(bx - ax, by - ay))
    if length == 0:
        return circle(x, y, ax, ay, thickness / 2)
    ux, uy = (bx - ax) / length, (by - ay) / length
    px, py = x - (ax + bx) / 2, y - (ay + by) / 2
    along = np.abs(px * ux + py * uy) - length / 2
    across = np.abs(-px * uy + py * ux) - thickness / 2
    outside = np.hypot(np.maximum(along, 0), np.maximum(across, 0))
    inside = np.minimum(np.maximum(along, across), 0)
    return _f32(outside + inside)


def segment(x: np.ndarray, y: np.ndarray, ax: float, ay: float, bx: float, by: float) -> np.ndarray:
    """Unsigned distance to the line segment A-B. Subtract a radius for a round-capped stroke."""
    ex, ey = bx - ax, by - ay
    px, py = x - ax, y - ay
    denom = ex * ex + ey * ey
    h = np.clip((px * ex + py * ey) / denom, 0.0, 1.0) if denom > 0 else 0.0
    return _f32(np.hypot(px - ex * h, py - ey * h))


def arc(
    x: np.ndarray, y: np.ndarray, cx: float, cy: float, r: float, start: float, end: float
) -> np.ndarray:
    """Unsigned distance to a circular arc running anticlockwise (in maths terms) from angle
    ``start`` to ``end`` in radians. Subtract a radius for a round-capped stroke."""
    span = (end - start) % (2 * np.pi)
    if span == 0 and end != start:
        span = 2 * np.pi
    dx, dy = x - cx, y - cy
    rel = np.mod(np.arctan2(dy, dx) - start, 2 * np.pi)
    ring = np.abs(np.hypot(dx, dy) - r)
    e0 = np.hypot(x - (cx + r * np.cos(start)), y - (cy + r * np.sin(start)))
    e1 = np.hypot(x - (cx + r * np.cos(end)), y - (cy + r * np.sin(end)))
    return _f32(np.where(rel <= span, ring, np.minimum(e0, e1)))


def polygon(x: np.ndarray, y: np.ndarray, points: Sequence[Point]) -> np.ndarray:
    """Exact signed distance to a simple polygon (either winding), after Inigo Quilez."""
    pts = np.asarray(points, dtype=np.float64)
    x = _f32(x)
    y = _f32(y)
    d = (x - pts[0, 0]) ** 2 + (y - pts[0, 1]) ** 2
    sign = np.ones_like(x)
    n = len(pts)
    for i in range(n):
        vix, viy = pts[i]
        vjx, vjy = pts[i - 1]
        ex, ey = vjx - vix, vjy - viy
        wx, wy = x - vix, y - viy
        denom = ex * ex + ey * ey
        h = np.clip((wx * ex + wy * ey) / denom, 0.0, 1.0) if denom > 0 else 0.0
        bx, by = wx - ex * h, wy - ey * h
        d = np.minimum(d, bx * bx + by * by)
        c1 = y >= viy
        c2 = y < vjy
        c3 = ex * wy > ey * wx
        flip = (c1 & c2 & c3) | (~c1 & ~c2 & ~c3)
        sign = np.where(flip, -sign, sign)
    return _f32(sign * np.sqrt(d))


def halfplane(x: np.ndarray, y: np.ndarray, px: float, py: float, nx: float, ny: float):
    """Signed distance to the half-plane through (px, py) whose outward normal is (nx, ny)."""
    norm = float(np.hypot(nx, ny))
    return _f32(((x - px) * nx + (y - py) * ny) / norm)


# -- combining -----------------------------------------------------------------


def union(*sdfs: np.ndarray) -> np.ndarray:
    return reduce(np.minimum, sdfs)


def intersect(*sdfs: np.ndarray) -> np.ndarray:
    return reduce(np.maximum, sdfs)


def subtract(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """``a`` with ``b`` cut out of it."""
    return np.maximum(a, -b)


def smooth_union(a: np.ndarray, b: np.ndarray, k: float) -> np.ndarray:
    """Union that blends the two shapes with a fillet about ``k`` wide."""
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0.0, 1.0)
    return _f32(b + (a - b) * h - k * h * (1.0 - h))


def outline(sdf: np.ndarray, width: float) -> np.ndarray:
    """A line of ``width`` centred on the shape's edge."""
    return _f32(np.abs(sdf) - width / 2)


def shell(sdf: np.ndarray, width: float) -> np.ndarray:
    """The band ``width`` wide just inside the shape's edge (a frame with mitred corners)."""
    return np.maximum(sdf, -(sdf + width))


# -- masks ---------------------------------------------------------------------


def fill(sdf: np.ndarray, softness: float) -> np.ndarray:
    """Anti-aliased mask from an SDF: 1 inside, 0 outside, ``softness`` wide edge."""
    return np.clip(0.5 - sdf / max(softness, 1e-6), 0.0, 1.0).astype(np.float32)


def fill_aa(sdf: np.ndarray, width_px: float = 1.0) -> np.ndarray:
    """Anti-aliased mask with an edge ``width_px`` pixels wide, whatever the SDF's units.

    The SDF is divided by its own gradient per pixel, so this also works for distances
    measured in warped or rotated coordinates, where :func:`fill` would blur or alias.
    """
    gy, gx = np.gradient(sdf)
    grad = np.maximum(np.hypot(gx, gy), 1e-6)
    return np.clip(0.5 - sdf / (grad * width_px), 0.0, 1.0).astype(np.float32)


def glow(sdf: np.ndarray, radius: float, power: float = 2.0) -> np.ndarray:
    """Falloff outside a shape, 1 at the edge fading to 0 at ``radius``."""
    d = np.maximum(sdf, 0.0) / max(radius, 1e-6)
    return (1.0 / (1.0 + d**power)).astype(np.float32)
