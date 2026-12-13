import numpy as np

from setart import Seeds
from setart.blocks import color, composite, field, grid, noise


def test_perlin_deterministic_and_bounded():
    x, y = grid.uv(64, 64)
    a = noise.Perlin(Seeds(3).rng("n"))(x * 8, y * 8)
    b = noise.Perlin(Seeds(3).rng("n"))(x * 8, y * 8)
    assert np.array_equal(a, b)
    assert np.abs(a).max() < 1.0


def test_domain_warp_shape():
    x, y = grid.centered(32, 48)
    value, (wx, wy) = noise.domain_warp(Seeds(1).rng("w"), x, y)
    assert value.shape == wx.shape == wy.shape == (48, 32)


def test_palette_ramp_endpoints_and_cycle():
    p = color.Palette.from_hex("bw", "#000000", "#ffffff")
    out = p.ramp(np.array([[0.0, 1.0]]))
    assert np.allclose(out[0, 0], 0) and np.allclose(out[0, 1], 1)
    cyc = p.ramp(np.array([[0.0, 1.0]]), cyclic=True)
    assert np.allclose(cyc[0, 0], cyc[0, 1])


def test_blend_modes_stay_in_range():
    base = np.random.default_rng(0).random((4, 4, 3)).astype(np.float32)
    layer = np.random.default_rng(1).random((4, 4, 3)).astype(np.float32)
    for mode in composite.MODES:
        out = composite.blend(base, layer, 0.5, mode)
        assert out.min() >= 0 and out.max() <= 1


def test_box_blur_preserves_constant():
    img = np.full((20, 30, 3), 0.25, dtype=np.float32)
    assert np.allclose(field.box_blur(img, 3), 0.25, atol=1e-5)


def test_box_and_polygon_agree_and_are_exact():
    from setart.blocks import shapes

    x = np.array([0.5, 2.0, 0.5, 2.0, 0.1], dtype=np.float32)
    y = np.array([0.5, 0.5, 3.0, 3.0, 0.5], dtype=np.float32)
    b = shapes.box(x, y, 0, 0, 1, 1)
    assert np.allclose(b, [-0.5, 1.0, 2.0, np.hypot(1, 2), -0.1], atol=1e-6)
    p = shapes.polygon(x, y, [(0, 0), (1, 0), (1, 1), (0, 1)])
    assert np.allclose(b, p, atol=1e-6)
    p_rev = shapes.polygon(x, y, [(0, 1), (1, 1), (1, 0), (0, 0)])
    assert np.allclose(p, p_rev, atol=1e-6)


def test_rounded_box_is_exact():
    from setart.blocks import shapes

    x = np.array([0.0, 2.0, 0.0, 1.0 + 0.5 / np.sqrt(2) + 0.1 / np.sqrt(2)], dtype=np.float32)
    y = np.array([0.0, 0.0, 1.5, 1.0 + 0.5 / np.sqrt(2) + 0.1 / np.sqrt(2)], dtype=np.float32)
    # Half sizes 1.5 x 1.5 with corners of radius 0.5: corner centres at (1, 1).
    d = shapes.rounded_box(x, y, 0, 0, 1.5, 1.5, 0.5)
    assert np.allclose(d, [-1.5, 0.5, 0.0, 0.1], atol=1e-6)
    assert np.allclose(
        shapes.rounded_box(x, y, 0, 0, 1.5, 1.5, 0.0), shapes.box(x, y, -1.5, -1.5, 1.5, 1.5)
    )


def test_segment_arc_and_oriented_box():
    from setart.blocks import shapes

    x = np.array([0.5, 2.0, 0.0], dtype=np.float32)
    y = np.array([1.0, 0.0, 0.0], dtype=np.float32)
    assert np.allclose(shapes.segment(x, y, 0, 0, 1, 0), [1.0, 1.0, 0.0])
    # Upper half circle of radius 1: the point below the centre is nearest an end point.
    d = shapes.arc(np.array([0.0, 0.0]), np.array([2.0, -1.0]), 0, 0, 1, 0, np.pi)
    assert np.allclose(d, [1.0, np.sqrt(2)], atol=1e-6)
    ob = shapes.oriented_box(np.array([0.5, 0.5]), np.array([0.0, 0.3]), 0, 0, 1, 0, 0.2)
    assert np.allclose(ob, [-0.1, 0.2], atol=1e-6)


def test_fill_aa_matches_fill_on_exact_sdf():
    from setart.blocks import shapes

    x, y = grid.centered(64, 64)
    d = shapes.circle(x, y, 0, 0, 0.5)
    px = grid.pixel_size(64, 64)
    assert np.abs(shapes.fill_aa(d) - shapes.fill(d, px)).max() < 0.06


def test_cellular_noise():
    x, y = grid.uv(40, 30)
    a = noise.Cellular(Seeds(4).rng("c"))(x * 5, y * 5)
    b = noise.Cellular(Seeds(4).rng("c"))(x * 5, y * 5)
    for u, v in zip(a, b, strict=True):
        assert np.array_equal(u, v)
    f1, f2, cell = a
    assert np.all(f1 <= f2) and f1.max() < 1.5
    assert cell.min() >= 0 and cell.max() < 256


def _bar_font():
    from setart.blocks import lettering, shapes

    bar = lettering.Glyph(0.2, lambda x, y: shapes.box(x, y, 0, 0, 0.2, 1))
    wide = lettering.Glyph(0.6, lambda x, y: shapes.box(x, y, 0, 0, 0.6, 1))
    return lettering.Font("bars", {"I": bar, "W": wide}, spacing=0.1, kerning={"WI": -0.05})


def test_font_offsets_spacing_kerning_and_monospace():
    from setart.blocks import lettering

    font = _bar_font()
    xs, width = font.offsets("IWI")
    assert np.allclose(xs, [0.0, 0.3, 0.95]) and np.isclose(width, 1.15)
    mono = lettering.Font("m", font.glyphs, monospace=1.0)
    xs, width = mono.offsets("IW", tracking=0.5)
    assert np.allclose(xs, [0.4, 1.7]) and np.isclose(width, 2.5)


def test_line_is_centred_and_sdf_is_signed():
    from setart.blocks import lettering

    placed = lettering.line(_bar_font(), "WW", size=0.5)
    x0, y0, x1, y1 = lettering.bounds(placed)
    assert np.isclose(x0, -x1) and np.isclose(y0, -y1)
    pts_x = np.array([-0.2, 0.0, 0.9], dtype=np.float32)
    pts_y = np.zeros(3, dtype=np.float32)
    d = lettering.sdf(placed, pts_x, pts_y)
    assert d[0] < 0 and d[1] > 0 and d[2] > 0  # inside, in the gap, outside


def test_sdf_margin_is_a_capped_copy_of_the_exact_field():
    from setart.blocks import lettering

    x, y = grid.centered(120, 80)
    placed = lettering.arc(_bar_font(), "WIW", size=0.3, radius=0.6)
    exact = lettering.sdf(placed, x, y)
    fast = lettering.sdf(placed, x, y, margin=0.1)
    assert np.allclose(fast, np.minimum(exact, 0.1), atol=1e-6)
    # Irregular (warped) coordinates take the masked path and agree too.
    wx, wy = x + 0.01 * np.sin(y * 7), y
    assert np.allclose(
        lettering.sdf(placed, wx, wy, margin=0.1),
        np.minimum(lettering.sdf(placed, wx, wy), 0.1),
        atol=1e-6,
    )


def test_arc_places_glyph_centres_on_the_circle():
    from setart.blocks import lettering

    placed = lettering.arc(_bar_font(), "WIW", size=0.2, radius=0.7, cx=0.1, cy=-0.2)
    for p in placed:
        mx, my = p.to_image(p.glyph.width / 2, 0.0)
        assert np.isclose(np.hypot(mx - 0.1, my + 0.2), 0.7)
    assert placed[1].to_image(0.1, 0.0)[1] < -0.2  # centred on the top of the circle
