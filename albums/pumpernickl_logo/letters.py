"""The three hand-built alphabets of the Pumpernickl logos, drawn as signed distance fields.

Only the letters of the artist's name exist: P U M E R N I C K L (and lower case for the
rounded face). Add a letter by writing one more function; see setart.blocks.lettering.
All coordinates are glyph units with y up from the baseline.
"""

from __future__ import annotations

import numpy as np

from setart.blocks import shapes as S
from setart.blocks.lettering import Arc, Font, Glyph, Line, strokes

NAME = "PUMPERNICKL"  # misspelt on purpose: the artist's name has no second e


# -- heavy geometric capitals ---------------------------------------------------------


def bold_caps(
    stem: float = 0.24,
    contrast: float = 0.86,
    spacing: float = 0.085,
    monospace: float | None = None,
    name: str = "bakery-bold",
) -> Font:
    """Heavy geometric capitals with stadium-round bowls and flat terminals.

    ``stem`` is the vertical stroke weight (cap height = 1); horizontal strokes are
    ``stem * contrast`` so the letters look evenly heavy. ``monospace`` sets fixed cells
    and gives the I slab serifs so it fills its cell.
    """
    s = stem
    t = stem * contrast
    o = 0.012  # overshoot of round shapes past the baseline and cap height

    def bowl(x, y, w, yb):
        """A D-shaped bowl from height ``yb`` to the cap height, round on the right."""
        r = (1 - yb) / 2
        xr = w - r
        outer = S.union(S.box(x, y, 0, yb, xr, 1), S.circle(x, y, xr, yb + r, r))
        ic = xr - (s - t)
        counter = S.union(S.box(x, y, s, yb + t, ic, 1 - t), S.circle(x, y, ic, yb + r, r - t))
        return S.subtract(outer, counter)

    def stem_at(x, y, x0=0.0):
        return S.box(x, y, x0, 0, x0 + s, 1)

    def corner_bar(x, y, ax, ay, cx, cy, thick):
        """A bar from (ax, ay) that runs out flush to the corner (cx, cy) on the baseline or
        cap line: its outer edge passes through the corner and it is trimmed flat there."""
        bx = cx
        for _ in range(12):
            ang = np.arctan2(abs(cy - ay), abs(bx - ax))
            bx = cx - thick / (2 * np.sin(ang))
        dx, dy = bx - ax, cy - ay
        n = float(np.hypot(dx, dy))
        bar = S.oriented_box(x, y, ax, ay, bx + dx / n * thick, cy + dy / n * thick, thick)
        return S.intersect(bar, S.box(x, y, -1, 0, 2, 1)), (bx, cy)

    def P(x, y):
        return S.union(stem_at(x, y), bowl(x, y, 0.68, 0.40))

    def R(x, y):
        yb = 0.42
        lw = 0.26
        leg = S.polygon(
            x, y, [(0.27, yb + t / 2), (0.27 + lw, yb + t / 2), (0.72, 0), (0.72 - lw, 0)]
        )
        return S.union(stem_at(x, y), bowl(x, y, 0.67, yb), leg)

    def U(x, y):
        w = 0.70
        r = w / 2
        yo = r - o
        yi = -o + t + (r - s)
        outer = S.union(S.box(x, y, 0, yo, w, 1), S.circle(x, y, w / 2, yo, r))
        counter = S.union(S.box(x, y, s, yi, w - s, 2), S.circle(x, y, w / 2, yi, r - s))
        return S.subtract(outer, counter)

    def M(x, y):
        w, dh = 1.0, 0.245
        c = w / 2
        left = S.polygon(x, y, [(0, 1), (dh, 1), (c + dh / 2, 0), (c - dh / 2, 0)])
        right = S.polygon(x, y, [(w, 1), (w - dh, 1), (c - dh / 2, 0), (c + dh / 2, 0)])
        return S.union(stem_at(x, y), stem_at(x, y, w - s), left, right)

    def E(x, y):
        w = 0.58
        mid = 0.51
        return S.union(
            stem_at(x, y),
            S.box(x, y, 0, 1 - t, w, 1),
            S.box(x, y, 0, mid - t / 2, w - 0.035, mid + t / 2),
            S.box(x, y, 0, 0, w, t),
        )

    def N(x, y):
        w, dh = 0.76, 0.27
        diag = S.polygon(x, y, [(0, 1), (dh, 1), (w, 0), (w - dh, 0)])
        return S.union(stem_at(x, y), stem_at(x, y, w - s), diag)

    def I(x, y):  # noqa: E743 - the letter's own name
        bar = stem_at(x, y, serif)
        if not serif:
            return bar
        return S.union(
            bar, S.box(x, y, 0, 0, 2 * serif + s, t), S.box(x, y, 0, 1 - t, 2 * serif + s, 1)
        )

    def C(x, y):
        w = 0.70
        r = w / 2
        yb, yt = r - o, 1 + o - r
        outer = S.union(
            S.box(x, y, 0, yb, w, yt), S.circle(x, y, r, yb, r), S.circle(x, y, r, yt, r)
        )
        ri = r - s
        ybi, yti = -o + t + ri, 1 + o - t - ri
        counter = S.union(
            S.box(x, y, s, ybi, w - s, yti), S.circle(x, y, r, ybi, ri), S.circle(x, y, r, yti, ri)
        )
        aperture = S.box(x, y, r, 0.31, w + 1, 0.69)
        return S.subtract(S.subtract(outer, counter), aperture)

    def K(x, y):
        w = 0.72
        ax, ay = s / 2, 0.22
        arm, (tx, ty) = corner_bar(x, y, ax, ay, w, 1, s * 0.98)
        jx, jy = ax + 0.46 * (tx - ax), ay + 0.46 * (ty - ay)  # leg grows out of the arm
        leg, _ = corner_bar(x, y, jx, jy, w, 0, s * 1.02)
        return S.union(stem_at(x, y), arm, leg)

    def L(x, y):
        return S.union(stem_at(x, y), S.box(x, y, 0, 0, 0.56, t))

    serif = 0.13 if monospace else 0.0
    glyphs = {
        "P": Glyph(0.68, P),
        "U": Glyph(0.70, U, bottom=-o),
        "M": Glyph(1.0, M),
        "E": Glyph(0.58, E),
        "R": Glyph(0.72, R),
        "N": Glyph(0.76, N),
        "I": Glyph(s + 2 * serif, I),
        "C": Glyph(0.70, C, bottom=-o, top=1 + o, lsb=-0.01),
        "K": Glyph(0.72, K),
        "L": Glyph(0.56, L),
    }
    kerning = {"PE": -0.0, "LL": 0.0, "KL": -0.02, "CK": 0.0, "ER": 0.0}
    return Font(name, glyphs, spacing=spacing, kerning=kerning, monospace=monospace)


# -- half-timbered (Fachwerk) capitals ------------------------------------------------


def beam_caps(beam: float = 0.15, chamfer: float = 0.2, spacing: float = 0.16) -> Font:
    """Capitals built only from straight timber beams of one thickness, with braces
    (chamfers) where a normal letter would be round, like a half-timbered wall."""
    b = beam
    c = chamfer

    def post(x, y, x0=0.0, y0=0.0, y1=1.0):
        return S.box(x, y, x0, y0, x0 + b, y1)

    def brace(x, y, ax, ay, bx, by, w, trim_a=True, trim_b=True):
        """A diagonal beam. Ends marked ``trim`` run past the letter's box and are sawn off
        flush with it; the others stop square (hidden inside another beam)."""
        dx, dy = bx - ax, by - ay
        n = float(np.hypot(dx, dy))
        ex, ey = dx / n * b * 2, dy / n * b * 2
        a = (ax - ex, ay - ey) if trim_a else (ax, ay)
        z = (bx + ex, by + ey) if trim_b else (bx, by)
        beam_sdf = S.oriented_box(x, y, *a, *z, b)
        return S.intersect(beam_sdf, S.box(x, y, 0, 0, w, 1))

    def P(x, y, w=0.62, yb=0.40):
        frame = S.polygon(x, y, [(0, yb), (0, 1), (w - c, 1), (w, 1 - c), (w, yb + c), (w - c, yb)])
        return S.union(post(x, y), S.shell(frame, b))

    def R(x, y):
        w = 0.66
        yb = 0.42
        leg = brace(x, y, 0.30, yb + b / 2, w - b / 2, 0, w, trim_a=False)
        return S.union(P(x, y, w=0.62, yb=yb), leg)

    def U(x, y):
        w = 0.64
        frame = S.polygon(x, y, [(0, 1), (0, c), (c, 0), (w - c, 0), (w, c), (w, 1)])
        return S.subtract(S.shell(frame, b), S.box(x, y, b, 1 - b - 0.01, w - b, 1.1))

    def M(x, y):
        w = 0.86
        yv = 0.28
        # The two braces run past the vertex and are cut on the centre line: a mitred V.
        left = brace(x, y, b / 2, 1, w / 2 + b, yv - 2 * b * (1 - yv) / w, w)
        right = brace(x, y, w - b / 2, 1, w / 2 - b, yv - 2 * b * (1 - yv) / w, w)
        return S.union(
            post(x, y),
            post(x, y, w - b),
            S.intersect(left, x - w / 2),
            S.intersect(right, w / 2 - x),
        )

    def E(x, y):
        w = 0.54
        mid = 0.5 - b / 2
        return S.union(
            post(x, y),
            S.box(x, y, 0, 1 - b, w, 1),
            S.box(x, y, 0, mid, w - 0.04, mid + b),
            S.box(x, y, 0, 0, w, b),
        )

    def N(x, y):
        w = 0.70
        return S.union(post(x, y), post(x, y, w - b), brace(x, y, b / 2, 1, w - b / 2, 0, w))

    def I(x, y):  # noqa: E743 - the letter's own name
        return post(x, y)

    def C(x, y):
        w = 0.60
        frame = S.polygon(x, y, [(w, 1), (c, 1), (0, 1 - c), (0, c), (c, 0), (w, 0)])
        return S.subtract(S.shell(frame, b), S.box(x, y, w - b - 0.01, b, w + 1, 1 - b))

    def K(x, y):
        w = 0.66
        ax, ay, tx, ty = b / 2, 0.36, w - b / 2, 1.0
        jx, jy = ax + 0.42 * (tx - ax), ay + 0.42 * (ty - ay)  # the leg grows out of the arm
        return S.union(
            post(x, y),
            brace(x, y, ax, ay, tx, ty, w, trim_a=False),
            brace(x, y, jx, jy, w - b / 2, 0, w, trim_a=False),
        )

    def L(x, y):
        return S.union(post(x, y), S.box(x, y, 0, 0, 0.52, b))

    glyphs = {
        "P": Glyph(0.62, P),
        "U": Glyph(0.64, U),
        "M": Glyph(0.86, M),
        "E": Glyph(0.54, E),
        "R": Glyph(0.66, R),
        "N": Glyph(0.70, N),
        "I": Glyph(b, I),
        "C": Glyph(0.60, C),
        "K": Glyph(0.66, K),
        "L": Glyph(0.52, L),
    }
    return Font("fachwerk", glyphs, spacing=spacing)


# -- rounded, doughy lower case -------------------------------------------------------


def round_lower(weight: float = 0.28, spacing: float = 0.14) -> Font:
    """Monoline geometric lower case with round ends, soft as dough.

    x-height = 1. Ascenders reach 1.42 and the p descends to -0.42.
    """
    w = weight
    h = w / 2  # stroke centre inset from the ink edge
    o = 0.02
    asc, desc = 1.42, -0.42
    r_round = 0.5 + o - h  # centre-line radius of the round letters (o, p bowl, c, e)
    pi = np.pi

    def g(width, *parts, bottom=0.0, top=1.0, extra=None, lsb=0.0, rsb=0.0):
        shape = strokes(w, *parts)
        if extra is not None:
            base = shape

            def shape(x, y, base=base):
                return np.minimum(base(x, y), extra(x, y))

        return Glyph(width, shape, bottom=bottom, top=top, lsb=lsb, rsb=rsb)

    def n_like(width):
        r = (width - w) / 2
        cy = 1 - h + o - r
        return [Line(h, h, h, 1 - h), Arc(h + r, cy, r, 0, pi), Line(width - h, cy, width - h, h)]

    p_w = w + 2 * r_round
    u_w = 0.92
    u_r = (u_w - w) / 2
    u_cy = h - o + u_r
    m_w = 1.46
    m_r = (m_w - w) / 4
    m_cy = 1 - h + o - m_r
    k_w = 0.84
    dot = 0.62 * w
    cap_w = 0.9
    cap_r = (asc - h - 0.52) / 2  # bowl from the cap line down to 0.52
    cap_cy = asc - h - cap_r
    cap_bx = cap_w - h - cap_r

    glyphs = {
        "p": g(
            p_w,
            Line(h, desc + h, h, 1 - h),
            Arc(h + r_round, 0.5, r_round, 0, 2 * pi),
            bottom=desc,
            top=1 + o,
        ),
        "u": g(
            u_w,
            Line(h, 1 - h, h, u_cy),
            Arc(h + u_r, u_cy, u_r, pi, 2 * pi),
            Line(u_w - h, 1 - h, u_w - h, h),
            bottom=-o,
        ),
        "m": g(
            m_w,
            Line(h, h, h, 1 - h),
            Arc(h + m_r, m_cy, m_r, 0, pi),
            Line(h + 2 * m_r, m_cy, h + 2 * m_r, h),
            Arc(h + 3 * m_r, m_cy, m_r, 0, pi),
            Line(m_w - h, m_cy, m_w - h, h),
            top=1 + o,
        ),
        "n": g(0.92, *n_like(0.92), top=1 + o),
        "e": g(
            p_w,
            Arc(p_w / 2, 0.5, r_round, 0, 2 * pi - 0.9),
            bottom=-o,
            top=1 + o,
            extra=lambda x, y: (
                S.segment(x, y, p_w / 2 - r_round, 0.5, p_w / 2 + r_round, 0.5) - 0.34 * w
            ),
        ),
        "r": g(
            h + 0.28 + 0.28 * np.cos(0.9) + h,
            Line(h, h, h, 1 - h),
            Arc(h + 0.28, 1 - h + o - 0.28, 0.28, 0.9, pi),
            top=1 + o,
            rsb=-0.02,
        ),
        # The dot is wider than the stem: widen the box, keep the stem's spacing.
        "i": g(
            2 * dot,
            Line(dot, h, dot, 1 - h),
            top=1.32 + dot,
            extra=lambda x, y: S.circle(x, y, dot, 1.32, dot),
            lsb=h - dot,
            rsb=h - dot,
        ),
        "c": g(
            p_w - 0.04,
            Arc(p_w / 2, 0.5, r_round, 0.85, 2 * pi - 0.85),
            bottom=-o,
            top=1 + o,
            rsb=-0.02,
        ),
        "k": g(
            k_w,
            Line(h, h, h, asc - h),
            Line(h + 0.02, 0.34, k_w - h, 1 - h),
            Line(0.40, 0.58, k_w - h, h),
            top=asc,
        ),
        "l": g(w, Line(h, h, h, asc - h), top=asc),
        # A capital for "Pumpernickl": ascender height, bowl down to just above the middle.
        "P": g(
            cap_w,
            Line(h, h, h, asc - h),
            Line(h, asc - h, cap_bx, asc - h),
            Arc(cap_bx, cap_cy, cap_r, -pi / 2, pi / 2),
            Line(cap_bx, cap_cy - cap_r, h, cap_cy - cap_r),
            top=asc,
        ),
    }
    return Font("dough", glyphs, spacing=spacing, kerning={"Pu": -0.06})
