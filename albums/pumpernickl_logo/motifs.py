"""Pictures shared by the logos: shrubs, the farmhouse, a record, wheat and crumpled foil.

Coordinates are the image's centred coordinates (``blocks.grid.centered``): x right,
y down, the square spanning [-1, 1]. ``px`` is the size of one pixel in those units.
"""

from __future__ import annotations

import numpy as np

from setart.blocks import shapes as S

from . import palette as pal


def paint(img: np.ndarray, alpha: np.ndarray | float, rgb) -> np.ndarray:
    """Lay ``rgb`` (a colour or an image) over ``img`` with coverage ``alpha``, in place."""
    a = np.asarray(alpha, dtype=np.float32)
    if a.ndim == 2:
        a = a[..., None]
    img += (np.asarray(rgb, dtype=np.float32) - img) * a
    return img


def inked(img, sdf, px, fill_rgb, line: float, line_rgb=pal.BLACK):
    """Fill a shape and draw a ``line``-wide outline centred on its edge, cartoon style."""
    if fill_rgb is not None:
        paint(img, S.fill(sdf, px), fill_rgb)
    if line > 0:
        paint(img, S.fill(S.outline(sdf, line), px), line_rgb)
    return img


# -- shrubs ----------------------------------------------------------------------------


def shrub_sdf(rng: np.random.Generator, x, y, x0: float, x1: float, ground: float, height: float):
    """A clumpy bush standing on ``ground`` between ``x0`` and ``x1``, about ``height`` tall."""
    width = x1 - x0
    lumps = max(3, int(round(width / height * 2.2)))
    d = S.box(x, y, x0 + width * 0.06, ground - height * 0.45, x1 - width * 0.06, ground + 1.0)
    for i in range(lumps):
        t = (i + 0.5) / lumps
        crown = np.sin(np.pi * t) ** 0.7
        r = height * rng.uniform(0.34, 0.48) * (0.75 + 0.45 * crown)
        cx = x0 + t * width + rng.uniform(-0.25, 0.25) * width / lumps
        top = ground - height * (0.45 + 0.55 * crown) * rng.uniform(0.85, 1.05)
        d = S.smooth_union(d, S.circle(x, y, cx, top + r, r), height * 0.08)
    return S.intersect(d, y - ground)


def shrub(img, rng, x, y, px, x0, x1, ground, height, line):
    """Paint a green bush with a black outline and foliage marks, like the pack's shrubs."""
    d = shrub_sdf(rng, x, y, x0, x1, ground, height)
    inside = S.fill(d, px)
    paint(img, inside, pal.GREEN)
    # Soft light from the upper left, then little cupped strokes for clumps of leaves.
    light = np.clip(0.5 - (y - (ground - height)) / height + 0.25 * (x0 - x) / (x1 - x0), 0, 1)
    paint(img, inside * light * 0.55, pal.GREEN_LIGHT)
    n = max(4, int(round((x1 - x0) * height / (height * height) * 7)))
    marks = np.full(x.shape, np.inf, dtype=np.float32)
    for _ in range(n):
        mx = rng.uniform(x0 + 0.1 * (x1 - x0), x1 - 0.1 * (x1 - x0))
        my = ground - rng.uniform(0.12, 0.75) * height
        mr = height * rng.uniform(0.09, 0.16)
        marks = np.minimum(marks, S.arc(x, y, mx, my - mr, mr, 0.35, np.pi - 0.35))
    paint(img, inside * S.fill(marks - line * 0.45, px), pal.GREEN_DARK)
    paint(img, S.fill(S.outline(d, line), px), pal.BLACK)
    return img


# -- the farmhouse ---------------------------------------------------------------------


def farmhouse(
    img, x, y, px, cx, ground, width, line, *, walls=pal.WHITE, beams=pal.BLACK, halo=None
):
    """A Low German hall house seen gable-on: half-timbered walls, a big barn door with a
    cross, a steep gable and crossed horse-head boards at the ridge. ``halo`` is an
    optional (colour, width) keyline around the whole house, to lift it off dark ground."""
    w2 = width / 2
    wall_h = width * 0.30
    roof_h = width * 0.42
    eave = ground - wall_h
    over = width * 0.07
    apex = eave - roof_h
    slope = np.array([w2 + over, -roof_h])
    slope = slope / np.hypot(*slope)
    reach = width * 0.16
    heads = []
    for sx in (-1, 1):
        ax, ay = cx - sx * slope[0] * width * 0.02, apex + slope[1] * -width * 0.02
        bx, by = cx + sx * slope[0] * reach, apex + slope[1] * reach
        heads.append(
            np.minimum(
                S.oriented_box(x, y, ax, ay, bx, by, line * 1.6),
                S.circle(x, y, bx, by, line * 1.5),
            )
        )
    if halo is not None:
        halo_rgb, halo_w = halo
        outline = S.union(
            S.box(x, y, cx - w2, eave, cx + w2, ground),
            S.polygon(x, y, [(cx - w2 - over, eave), (cx, apex), (cx + w2 + over, eave)]),
            *heads,
        )
        paint(img, S.fill(np.maximum(outline - halo_w, y - ground), px), halo_rgb)

    # Walls: a dark frame with light panels between the timbers.
    wall = S.box(x, y, cx - w2, eave, cx + w2, ground)
    paint(img, S.fill(wall, px), beams)
    cols, rows = 8, 3
    pw = width / cols
    ph = wall_h / rows
    gap = line * 1.1
    panels = np.full(x.shape, np.inf, dtype=np.float32)
    for i in range(cols):
        if i in (3, 4):  # the barn door takes the middle bays
            continue
        for j in range(rows):
            x0 = cx - w2 + i * pw + gap / 2
            y0 = eave + j * ph + gap / 2
            panels = np.minimum(panels, S.box(x, y, x0, y0, x0 + pw - gap, y0 + ph - gap))
    paint(img, S.fill(panels, px), walls)
    door = S.box(x, y, cx - pw + gap / 2, eave + ph * 0.55, cx + pw - gap / 2, ground - gap / 2)
    paint(img, S.fill(door, px), walls)
    cross = np.minimum(
        S.box(x, y, cx - line * 0.4, eave + ph * 0.75, cx + line * 0.4, ground - gap),
        S.box(x, y, cx - pw * 0.7, eave + ph * 1.35, cx + pw * 0.7, eave + ph * 1.35 + line * 0.8),
    )
    paint(img, S.fill(cross, px), beams)

    # Gable: light boards between dark rafters, inside thick barge boards.
    gable = S.polygon(x, y, [(cx - w2 - over, eave), (cx, apex), (cx + w2 + over, eave)])
    paint(img, S.fill(gable, px), walls)
    boards = np.full(x.shape, np.inf, dtype=np.float32)
    for k in range(-3, 4):
        boards = np.minimum(
            boards, S.box(x, y, cx + k * pw - gap / 2, apex, cx + k * pw + gap / 2, eave)
        )
    collar = S.box(
        x, y, cx - w2, eave - roof_h * 0.42 - gap / 2, cx + w2, eave - roof_h * 0.42 + gap / 2
    )
    paint(img, S.fill(S.intersect(np.minimum(boards, collar), gable), px), beams)
    paint(
        img,
        S.fill(S.box(x, y, cx - w2 - over, eave - gap, cx + w2 + over, eave + gap * 0.3), px),
        beams,
    )
    paint(img, S.fill(S.outline(gable, line * 1.6), px), beams)

    # Crossed horse heads: the barge boards run on past the ridge and cross.
    for head in heads:
        paint(img, S.fill(head, px), beams)
    paint(
        img,
        S.fill(
            S.box(
                x, y, cx - w2 - over * 1.4, ground - gap * 0.2, cx + w2 + over * 1.4, ground + line
            ),
            px,
        ),
        beams,
    )
    return img


# -- a record --------------------------------------------------------------------------


def record(img, x, y, px, cx, cy, r, label_r, label_rgb, *, sheen_angle=-0.8, grooves=90):
    """A black vinyl record with grooves, track gaps, a soft sheen and a centre label."""
    dx, dy = x - cx, y - cy
    rad = np.hypot(dx, dy)
    disc = S.fill(rad - r, px)
    rr = rad / r
    groove = 0.5 + 0.5 * np.sin(2 * np.pi * rr * grooves)
    tone = 0.055 + 0.03 * groove
    for gap_r in (0.58, 0.7, 0.82):  # quieter rings between tracks
        tone = tone + 0.05 * np.exp(-(((rr - gap_r) / 0.006) ** 2))
    ang = np.arctan2(dy, dx)
    wedge = np.exp(-((np.angle(np.exp(1j * 2 * (ang - sheen_angle))) / 0.35) ** 2))
    tone = tone + 0.35 * wedge * np.clip((rr - label_r / r) * 3, 0, 1) * (0.6 + 0.4 * groove)
    rim = np.exp(-(((rr - 0.985) / 0.01) ** 2)) * 0.25
    vinyl = np.clip(tone + rim, 0, 1)[..., None] * np.ones(3, dtype=np.float32)
    paint(img, disc, vinyl.astype(np.float32))
    paint(img, S.fill(rad - label_r, px), label_rgb)
    paint(img, S.fill(S.outline(rad - label_r * 0.82, px * 1.5), px), pal.BLACK)
    paint(img, S.fill(rad - label_r * 0.12, px), pal.BLACK)
    return img


# -- wheat -----------------------------------------------------------------------------


def wheat_ear(x, y, cx, cy, radius, start, end, *, kernels=10, size=0.05, ear=0.72):
    """A wheat ear whose stalk follows a circular arc from angle ``start`` to ``end``
    (image coordinates); the grain fills the last ``ear`` of it. Returns
    (body_sdf, awn_distance): fill the body, stroke the awns as thin lines."""
    lo, hi = min(start, end), max(start, end)
    body = S.arc(x, y, cx, cy, radius, lo, hi) - size * 0.13
    awns = np.full(x.shape, np.inf, dtype=np.float32)
    span = end - start
    sgn = 1.0 if span > 0 else -1.0
    for i in range(kernels + 1):
        f = i / kernels
        a = start + span * ((1 - ear) + ear * f * 0.94)
        ox, oy = cx + radius * np.cos(a), cy + radius * np.sin(a)
        tx, ty = -np.sin(a) * sgn, np.cos(a) * sgn  # along the stalk, towards the tip
        k = size * (1.0 - 0.45 * f**1.6)
        if i == kernels:  # a single grain at the tip, in line with the stalk
            body = np.minimum(
                body, S.segment(x, y, ox, oy, ox + tx * k * 0.9, oy + ty * k * 0.9) - k * 0.3
            )
            awns = np.minimum(awns, S.segment(x, y, ox, oy, ox + tx * k * 2.2, oy + ty * k * 2.2))
            break
        for side in (-1.0, 1.0):
            nx, ny = np.cos(a) * side, np.sin(a) * side
            dx, dy = tx * 0.80 + nx * 0.60, ty * 0.80 + ny * 0.60
            n = float(np.hypot(dx, dy))
            dx, dy = dx / n, dy / n
            k0x, k0y = ox + nx * k * 0.06, oy + ny * k * 0.06
            k1x, k1y = k0x + dx * k * 0.85, k0y + dy * k * 0.85
            body = np.minimum(body, S.segment(x, y, k0x, k0y, k1x, k1y) - k * 0.36)
            ax_, ay_ = tx * 0.9 + nx * 0.42, ty * 0.9 + ny * 0.42
            an = float(np.hypot(ax_, ay_))
            reach = k * 1.1
            awns = np.minimum(
                awns, S.segment(x, y, k1x, k1y, k1x + ax_ / an * reach, k1y + ay_ / an * reach)
            )
    return body, awns


# -- foil ------------------------------------------------------------------------------


def foil_slopes(
    rng: np.random.Generator, x, y, scale: float = 1.0, folds: int = 48, wrinkles: int = 400
):
    """Surface slopes (d height/dx, d height/dy) of crumpled aluminium foil, plus a crease
    strength map. ``x`` and ``y`` must be a regular grid (``blocks.grid.centered``).

    Crushed foil is a patchwork of flat facets between long, straight creases. Each fold
    is a crease line with a random length and sharpness: on either side of it the surface
    tilts the opposite way, fading out along and away from the line. Dozens of long folds
    give the wrapper's big creases; hundreds of short, shallow ones its fine crinkle.
    """
    sx = np.zeros(x.shape, dtype=np.float32)
    sy = np.zeros(x.shape, dtype=np.float32)
    crease = np.zeros(x.shape, dtype=np.float32)
    cols, rows = x[0], y[:, 0]
    for k in range(folds + wrinkles):
        if k < folds:
            big = 1.0 / (1.0 + 0.06 * k)
            length = rng.uniform(0.25, 0.9) * big / scale
            amp = float(rng.normal(0, 0.5)) * big
        else:
            length = rng.uniform(0.03, 0.12) / scale
            amp = float(rng.normal(0, 0.16))
        cx, cy = rng.uniform(-1.15, 1.15, 2)
        theta = rng.uniform(0, np.pi)
        sharp = 0.0012 + 0.002 * rng.random()
        ax, ay = np.cos(theta), np.sin(theta)
        nx, ny = -ay, ax
        hx = 2.3 * length * abs(ax) + 1.6 * length * abs(nx)
        hy = 2.3 * length * abs(ay) + 1.6 * length * abs(ny)
        c0, c1 = np.searchsorted(cols, [cx - hx, cx + hx])
        r0, r1 = np.searchsorted(rows, [cy - hy, cy + hy])
        if c1 <= c0 or r1 <= r0:
            continue
        win = (slice(r0, r1), slice(c0, c1))
        wx, wy = x[win], y[win]
        along = (wx - cx) * ax + (wy - cy) * ay
        across = (wx - cx) * nx + (wy - cy) * ny
        fade = np.exp(-((along / length) ** 2) - (across / (0.7 * length)) ** 2)
        step = np.tanh(across / sharp) * amp * fade
        sx[win] += step * nx
        sy[win] += step * ny
        line = np.exp(-((across / 0.004) ** 2)) * fade * min(1.0, abs(amp) * 2)
        crease[win] = np.maximum(crease[win], line)
    return sx, sy, crease


def shade_metal(sx: np.ndarray, sy: np.ndarray, tint=(1.0, 1.0, 1.0)) -> np.ndarray:
    """Shade surface slopes as polished metal lit by a big soft window at the upper left."""
    nx, ny, nz = -sx, -sy, np.ones_like(sx)
    inv = 1.0 / np.sqrt(nx * nx + ny * ny + nz * nz)
    nx, ny, nz = nx * inv, ny * inv, nz * inv
    # Mirror the view ray (straight down the z axis) about the normal.
    rx, ry, rz = 2 * nz * nx, 2 * nz * ny, 2 * nz * nz - 1
    window = np.exp(-(((rx + 0.25) / 0.5) ** 2 + ((ry + 0.35) / 0.42) ** 2))
    fill = np.exp(-(((rx - 0.55) / 0.4) ** 2 + ((ry - 0.35) / 0.45) ** 2)) * 0.45
    room = np.clip(0.3 + 0.45 * rz - 0.3 * ry + 0.1 * rx, 0, 1)
    # A directional key from the upper left models the facets (emboss light and shade).
    lx, ly, lz = -0.5, -0.6, 0.62
    key = (nx * lx + ny * ly + nz * lz) / np.sqrt(lx * lx + ly * ly + lz * lz) - lz / np.sqrt(
        lx * lx + ly * ly + lz * lz
    )
    v = np.clip(0.06 + 0.6 * room + 1.0 * window + fill + 0.55 * key, 0, 1.35)
    v = v / (1 + 0.22 * v)
    out = v[..., None] * np.asarray(tint, dtype=np.float32)
    cool = np.asarray((0.96, 0.98, 1.02), dtype=np.float32)
    return np.clip(out * cool, 0, 1).astype(np.float32)


# -- round 2: the pack's farmhouse, round hedges, a cartoon record, a barcode wave -----


def window(x, y, x0: float, y0: float, x1: float, y1: float) -> tuple[slice, slice]:
    """Row and column slices of the regular grid (x, y) that cover the box (x0, y0)-(x1, y1),
    so a small motif can be computed on its own patch rather than the whole image."""
    xs, ys = x[0], y[:, 0]
    c0 = max(int(np.searchsorted(xs, x0)) - 1, 0)
    c1 = int(np.searchsorted(xs, x1, side="right")) + 1
    r0 = max(int(np.searchsorted(ys, y0)) - 1, 0)
    r1 = int(np.searchsorted(ys, y1, side="right")) + 1
    return slice(r0, r1), slice(c0, c1)


def hallenhaus(
    img, x, y, px, cx, ground, width, *, walls=pal.CREAM, beams=pal.BLACK, halo=None, door=None
):
    """The farmhouse on the pack, more faithfully: a Low German hall house seen gable-on,
    its wide, low roof reaching nearly to the ground, the whole gable a grid of
    half-timbered panels clipped by the roof, a big barn door with a shallow arch and a
    cross, four-pane windows either side and a post on the ridge. ``width`` is the span
    of the roof; the house is 0.4 of that tall. ``halo`` is an optional (colour, width)
    keyline around it. ``walls`` and ``door`` may be colours or whole images (e.g. light
    falling off); with ``door`` set the barn door stands open, filled with it.

    Returns the door opening as (x0, top, x1, ground), for drawing what is inside."""
    W = width
    H, eave, over = 0.40 * W, 0.095 * W, 0.055 * W
    timber = 0.0135 * W
    slope = (H - eave) / (W / 2)
    roof_v = 0.034 * W * float(np.hypot(1.0, slope))  # the roof band, measured vertically
    apex = ground - H
    wx0, wx1 = cx - W / 2 + over, cx + W / 2 - over
    post_w, post_h = 0.012 * W, 0.036 * W
    pad = 0.05 * W
    rows, cols = window(x, y, cx - W / 2 - pad, apex - post_h - pad, cx + W / 2 + pad, ground + pad)
    X, Y, sub = x[rows, cols], y[rows, cols], img[rows, cols]
    if np.ndim(walls) == 3:
        walls = walls[rows, cols]
    if door is not None and np.ndim(door) == 3:
        door = door[rows, cols]

    silhouette = S.union(
        S.polygon(X, Y, [(cx - W / 2, ground - eave), (cx, apex), (cx + W / 2, ground - eave)]),
        S.box(X, Y, wx0, ground - eave - timber, wx1, ground),
        S.box(X, Y, cx - post_w, apex - post_h, cx + post_w, apex + 0.02 * W),
    )
    if halo is not None:
        halo_rgb, halo_w = halo
        paint(sub, S.fill(np.maximum(silhouette - halo_w, Y - ground), px), halo_rgb)
    paint(sub, S.fill(silhouette, px), beams)

    # Panels on a grid, clipped under the roof band, the barn door left dark.
    inner_apex = apex + roof_v
    xl, xr = wx0 + timber, wx1 - timber

    def under_roof(u, v):
        return (v >= inner_apex + np.abs(u - cx) * slope) & (u >= xl) & (u <= xr)

    inner = S.polygon(
        X,
        Y,
        [
            (xl, ground - timber),
            (xl, inner_apex + (cx - xl) * slope),
            (cx, inner_apex),
            (xr, inner_apex + (xr - cx) * slope),
            (xr, ground - timber),
        ],
    )
    ncols = 10
    pitch_x = (wx1 - wx0) / ncols
    pitch_y = 0.071 * W
    nrows = int(np.ceil((H - roof_v) / pitch_y))
    door_cols = (ncols // 2 - 1, ncols // 2)
    door_x0 = wx0 + door_cols[0] * pitch_x + timber / 2
    door_x1 = wx0 + (door_cols[1] + 1) * pitch_x - timber / 2
    door_top = ground - 2 * pitch_y + timber / 2
    chord = (door_x1 - door_x0) / 2
    sag = 0.4 * pitch_y
    arch_r = (chord * chord + sag * sag) / (2 * sag)
    opening = S.union(
        S.box(X, Y, door_x0, door_top, door_x1, ground),
        S.intersect(S.circle(X, Y, cx, door_top - sag + arch_r, arch_r), Y - door_top),
    )
    windows = {(2, 1), (ncols - 3, 1)}
    panels = np.full(X.shape, np.inf, dtype=np.float32)
    for j in range(nrows):
        y1 = ground - j * pitch_y - timber / 2
        y0 = y1 - pitch_y + timber
        for i in range(ncols):
            if j < 2 and i in door_cols:
                continue
            x0 = wx0 + i * pitch_x + timber / 2
            x1 = x0 + pitch_x - timber
            u, v = np.meshgrid(np.linspace(x0, x1, 9), np.linspace(y0, y1, 9))
            if under_roof(u, v).mean() < 0.3:
                continue  # leave slivers under the roof dark
            if (i, j) in windows:
                mx, my, g = (x0 + x1) / 2, (y0 + y1) / 2, timber * 0.4
                for a0, a1 in ((x0, mx - g), (mx + g, x1)):
                    for b0, b1 in ((y0, my - g), (my + g, y1)):
                        panels = np.minimum(panels, S.box(X, Y, a0, b0, a1, b1))
                continue
            panels = np.minimum(panels, S.box(X, Y, x0, y0, x1, y1))
    paint(sub, S.fill(S.intersect(panels, inner, timber - opening), px), walls)
    if door is not None:
        paint(sub, S.fill(opening + timber * 0.2, px), door)
        return door_x0, door_top - sag, door_x1, ground

    # The cross of the barn door's leaves.
    bar = 0.0085 * W
    cross_y = door_top + 0.3 * pitch_y
    cross = S.union(
        S.box(X, Y, cx - bar / 2, door_top - sag * 0.7, cx + bar / 2, ground - timber * 0.6),
        S.box(
            X,
            Y,
            door_x0 + chord * 0.12,
            cross_y - bar / 2,
            door_x1 - chord * 0.12,
            cross_y + bar / 2,
        ),
    )
    paint(sub, S.fill(cross, px), walls)
    return door_x0, door_top - sag, door_x1, ground


def cloud_sdf(rng, x, y, cx, ground, width, height, bump):
    """SDF of a clump of foliage on ``ground``: a dome ``width`` by ``height`` whose rim is
    a string of round bumps about ``bump`` in radius."""
    a, b = width / 2, height
    n = max(4, int(round(np.pi * (a + b) / 2 / (bump * 1.45))))
    # The core: a half ellipse just inside the ring of bump centres, so that every point
    # inside the clump is deep inside something and the inset green has no holes.
    ca, cb = max(a - bump * 1.05, a * 0.3), max(b - bump * 1.05, b * 0.3)
    th = np.linspace(0, np.pi, 25)
    core = [(cx - ca * np.cos(t), ground - cb * np.sin(t)) for t in th]
    d = S.polygon(x, y, [*core, (cx + ca, ground + bump), (cx - ca, ground + bump)])
    for i in range(n):
        th = np.pi * (i + rng.uniform(0.3, 0.7)) / n
        r = bump * rng.uniform(0.75, 1.3) * (0.8 + 0.3 * np.sin(th))
        bx = cx - np.cos(th) * (a - r)
        by = ground - np.sin(th) * (b - r)
        d = np.minimum(d, S.circle(x, y, bx, by, r))
    return d


def hedge(
    img,
    rng,
    x,
    y,
    px,
    x0,
    x1,
    ground,
    height,
    *,
    line,
    fill_rgb=pal.LEAF,
    line_rgb=pal.BLACK,
    glow=None,
):
    """A hedge on ``ground`` between ``x0`` and ``x1``, after the printed cartoon bushes
    Dean liked: overlapping clumps with bumpy rims inside one heavy black silhouette, the
    green inset from it and parted between clumps by thin dark creases."""
    width = x1 - x0
    pad = height * 0.1 if glow is None else max(height * 0.1, glow[1] * 5)
    rows, cols = window(x, y, x0 - pad, ground - height - pad, x1 + pad, ground + line)
    X, Y, sub = x[rows, cols], y[rows, cols], img[rows, cols]
    # A tall clump behind, lower ones in front of it at either end.
    t = rng.uniform(0.42, 0.58)
    clumps = [
        (x0 + t * width, width * 0.7, height),
        (x0 + width * 0.24, width * 0.48, height * rng.uniform(0.55, 0.7)),
        (x0 + width * 0.78, width * 0.44, height * rng.uniform(0.5, 0.65)),
    ]
    bump = height * 0.15
    sdfs = [cloud_sdf(rng, X, Y, cx, ground, cw, ch, bump) for cx, cw, ch in clumps]
    below = Y - ground
    # The black spreads a little beyond the bumps and the green shrinks inside each one,
    # so the outline is smooth outside and notched inside.
    outline_sdf = np.maximum(S.union(*sdfs) - line * 0.35, below)
    if glow is not None:  # (colour, radius, strength): light spilling round the outline
        glow_rgb, radius, strength = glow
        o = np.maximum(outline_sdf, 0)
        halo = np.exp(-o / radius) * np.clip(1 - o / (radius * 5), 0, 1) * strength * (Y < ground)
        sub += halo[..., None] * np.asarray(glow_rgb, dtype=np.float32)
    paint(sub, S.fill(outline_sdf, px), line_rgb)
    crease_w = line * 0.6
    earlier = None
    for d, (_, _, ch) in zip(sdfs, clumps, strict=True):
        g = np.maximum(d + line * 0.65, below + line * 0.5)
        paint(sub, S.fill(g, px), fill_rgb)
        if earlier is not None:
            # Only the top of a front clump shows as a crease over the clump behind it,
            # tapering away down its sides.
            taper = np.clip((ground - ch * 0.42 - Y) / (ch * 0.3), 0, 1)
            crease = np.maximum(np.abs(g) - crease_w / 2 * taper, earlier)
            paint(sub, S.fill(crease, px) * (taper > 0), line_rgb)
        earlier = g if earlier is None else np.minimum(earlier, g)
    return img


def vinyl(
    img,
    rng,
    x,
    y,
    px,
    cx,
    cy,
    r,
    *,
    label_r,
    label_rgb=pal.CREAM,
    shine_rgb=pal.CREAM,
    rings=8,
    above=None,
):
    """A cartoon record: a black disc whose grooves catch the light as cream arcs in two
    sectors either side of the top, tapering away at their ends, a big label and a
    spindle hole. With ``above`` set only the part above that y is drawn, so the record
    can rise from behind something."""
    rows, cols = window(x, y, cx - r, cy - r, cx + r, cy + r)
    X, Y, sub = x[rows, cols], y[rows, cols], img[rows, cols]
    show = 1.0 if above is None else S.fill(Y - above, px)
    dx, dy = X - cx, Y - cy
    rad = np.hypot(dx, dy)
    ang = np.arctan2(dy, dx)  # image coordinates: -pi/2 is straight up
    paint(sub, S.fill(rad - r, px) * show, pal.BLACK)

    r0, r1 = label_r * 1.2, r * 0.92
    pitch = (r1 - r0) / max(rings - 1, 1)
    k = np.clip(np.round((rad - r0) / pitch), 0, rings - 1).astype(np.int64)
    dist = np.abs(rad - (r0 + k * pitch))
    centre = rng.uniform(0.5, 0.8, rings)  # each groove's bright spot, radians from the top
    spread = rng.uniform(0.32, 0.55, rings) * np.linspace(0.8, 1.15, rings)
    widths = r * rng.uniform(0.012, 0.022, rings)
    taper = np.zeros_like(rad)
    for side in (-1, 1):
        off = np.mod(ang - (-np.pi / 2 + side * centre[k]) + np.pi, 2 * np.pi) - np.pi
        taper = np.maximum(taper, np.clip(1 - (off / spread[k]) ** 2, 0, 1))
    on_disc = S.fill(rad - r * 0.97, px) * S.fill(label_r * 1.06 - rad, px)
    # Faint grooves all round, then the highlights, fading out where they get thinner
    # than a pixel so no hairline is left behind.
    fine = np.abs(np.mod(rad - r0 + pitch / 4, pitch / 2) - pitch / 4)
    paint(sub, S.fill(fine - r * 0.0018, px) * on_disc * show * 0.16, shine_rgb)
    half = widths[k] * 0.5 * np.sqrt(taper)
    shine = np.clip((half - dist) / px + 0.5, 0, 1) * np.clip(half / px * 2, 0, 1)
    paint(sub, shine * on_disc * show, shine_rgb)
    paint(sub, S.fill(rad - label_r, px) * show, label_rgb)
    paint(sub, S.fill(rad - label_r * 0.13, px) * show, pal.BLACK)
    return img


def barcode_wave(rng, x, y, px, text, cx, cy, width, height, scan):
    """Coverage mask of a Code 128 barcode of ``text`` whose round-ended bars swell above
    and below a band like an audio waveform. Every bar covers the middle ``scan`` band,
    so a scanner reading across it still decodes the text."""
    from . import code128

    runs = code128.bars(text)
    total = len(code128.modules(text))
    m = width / total
    left = cx - width / 2
    rows, cols = window(x, y, left - m, cy - height / 2 - m, left + width + m, cy + height / 2 + m)
    X, Y = x[rows, cols], y[rows, cols]
    f1, f2 = rng.uniform(2.2, 3.2), rng.uniform(6.0, 9.0)
    p1, p2 = rng.uniform(0, 2 * np.pi, 2)
    d = np.full(X.shape, np.inf, dtype=np.float32)
    for a, wmod in runs:
        t = (a + wmod / 2) / total
        env = np.sin(np.pi * t) ** 0.7
        env *= 0.55 + 0.45 * abs(np.sin(2 * np.pi * f1 * t + p1))
        env *= (0.8 + 0.2 * np.sin(2 * np.pi * f2 * t + p2)) * rng.uniform(0.85, 1.0)
        half = scan / 2 + (height / 2 - scan / 2) * float(np.clip(env, 0, 1))
        bx, rr = left + (a + wmod / 2) * m, wmod * m / 2
        d = np.minimum(d, S.segment(X, Y, bx, cy - half + rr, bx, cy + half - rr) - rr)
    out = np.zeros(x.shape, dtype=np.float32)
    out[rows, cols] = S.fill(d, px)
    return out
