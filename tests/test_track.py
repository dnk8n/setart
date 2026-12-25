"""Covers drawn from a track: the score they read, the album they become, what they show."""

import json
import subprocess
import sys

import numpy as np
import pytest

from setart.blocks import grid, lettering, paper, shapes
from setart.cli import main
from setart.core import loader
from setart.core.render import render
from setart.track import (
    Params,
    Section,
    Track,
    TrackCover,
    TrackError,
    Voice,
    album,
    cover,
    letters,
    palettes,
)

from .conftest import ROOT

CLAVE = "x..x..x...x.x..."
FOUR = "X...X...X...X..."

SONG = {
    "title": "Acid clave",
    "bpm": 128,
    "bars": 96,
    "key": "F minor",
    "sections": [{"name": "pulse", "bars": 32}, {"name": "hands", "bars": 64}],
    "voices": [
        {"name": "kick", "family": "kick", "bars": {"a": FOUR}, "order": "a*96"},
        {"name": "clave", "family": "hands", "bars": {"a": CLAVE}, "order": ".*32 a*64"},
        {"name": "pad", "family": "strings", "bars": {"a": "x---------------"}, "order": "a*96"},
    ],
    "about": "A test.",
    "link": "https://example.org/acid-clave",
}


def song(**changes) -> Track:
    return album.read(json.dumps({**SONG, **changes})).track


def described(tmp_path, **changes):
    path = tmp_path / "track.json"
    path.write_text(json.dumps({**SONG, **changes}), encoding="utf-8")
    return str(path)


# -- the score -------------------------------------------------------------------------


def test_an_order_says_which_bar_plays_when():
    voice = Voice("clave", "hands", {"a": CLAVE, "b": FOUR}, ".*2 a*2 b")
    assert voice.played() == ["", "", CLAVE, CLAVE, FOUR]


def test_levels_follow_the_arrangement():
    levels = song().levels()
    assert list(levels) == ["kick", "hands", "strings"]  # lowest and nearest first
    assert len(levels["hands"]) == 96
    assert not levels["hands"][:32].any() and (levels["hands"][32:] > 0.5).all()


def test_a_family_is_busier_with_two_voices_but_not_twice_as_busy():
    one = Track("One", 120, 64, (Voice("hat", "hats", {"a": FOUR}, "a*64"),))
    two = Track("Two", 120, 64, (*one.voices, Voice("shaker", "hats", {"a": FOUR}, "a*64")))
    assert one.levels()["hats"][0] < two.levels()["hats"][0] < 2 * one.levels()["hats"][0]


@pytest.mark.parametrize(("bars", "slices"), [(1, 16), (16, 16), (17, 4), (64, 4), (65, 1)])
def test_short_loops_are_cut_finer_than_tracks(bars, slices):
    track = Track("Loop", 120, bars, (Voice("kick", "kick", {"a": FOUR}, f"a*{bars}"),))
    assert track.per_bar == slices
    assert len(track.levels()["kick"]) == bars * slices


def test_the_rhythm_is_the_clave_and_not_the_kick():
    assert [h * 16 for h in song().rhythm()] == [0, 3, 6, 10, 12]


def test_a_track_with_no_figure_has_no_rhythm():
    track = Track("Pad", 90, 8, (Voice("pad", "strings", {"a": "x---------------"}, "a*8"),))
    assert track.rhythm() == ()
    assert cover.draw(track, Params(), 0, 60, 60).shape == (60, 60, 3)


@pytest.mark.parametrize(
    ("changes", "said"),
    [
        ({"title": " "}, "title"),
        ({"title": "two\nlines"}, "title"),
        ({"bpm": 0}, "tempo"),
        ({"bpm": float("nan")}, "tempo"),
        ({"bars": 95}, "95 bars"),
        ({"sections": [{"name": "all", "bars": 4}]}, "sections"),
        ({"voices": []}, "one voice"),
        ({"voices": [{**SONG["voices"][0], "family": "robot"}]}, "no family 'robot'"),
        ({"voices": [{**SONG["voices"][0], "bars": {"a": "X..!"}}]}, "steps of"),
        ({"voices": [{**SONG["voices"][0], "order": "b*96"}]}, "bar 'b'"),
        ({"voices": [{**SONG["voices"][0], "order": "a*many"}]}, "a\\*8"),
        ({"voices": [SONG["voices"][0], SONG["voices"][0]]}, "share a name"),
        ({"voices": [{**SONG["voices"][0], "order": ".*96"}]}, "nobody plays"),
        ({"voices": [{"name": "kick"}]}, "missing 'bars'"),
        ({"voices": 3}, "can't be read"),
        ({"link": "javascript:alert(1)"}, "https address"),
    ],
)
def test_a_track_that_cannot_be_drawn_says_why(changes, said):
    with pytest.raises(TrackError, match=said):
        album.read(json.dumps({**SONG, **changes}))


def test_text_that_is_not_json_says_so():
    with pytest.raises(TrackError, match="isn't JSON"):
        album.read("title = 'Acid clave'")


# -- the album -------------------------------------------------------------------------


def test_a_track_becomes_an_album_that_draws_it(tmp_path):
    albums = tmp_path / "albums"
    assert main(["--albums", str(albums), "new", "acid-clave", "--track", described(tmp_path)]) == 0
    template = loader.load("acid-clave", albums)
    assert issubclass(template, TrackCover)
    assert template.track == song()
    assert template.description == "3:00 at 128 BPM in F minor, cut out of paper."
    arts, manifest = render(template, 1, scale=0.02)
    assert [f"{a.name}.{a.format}" for a in arts] == ["cover.jpg"]
    assert manifest["template"] == "acid-clave"


def test_the_brief_says_what_is_what_and_which_seed_was_picked(tmp_path):
    folder = album.write(album.read(json.dumps(SONG)), "acid-clave", tmp_path, seed=4)
    brief = (folder / "brief.md").read_text(encoding="utf-8")
    assert "> A test." in brief and "<https://example.org/acid-clave>" in brief
    assert "steps 1 4 7 11 13 of 16" in brief
    assert "render acid-clave --seed 4" in brief


def assert_passes_the_lint_checks(folder):
    for args in (["check"], ["format", "--check"]):
        ran = subprocess.run(
            [sys.executable, "-m", "ruff", *args, "--config", str(ROOT / "pyproject.toml"), folder],
            capture_output=True,
            text=True,
            cwd=ROOT,
        )
        assert ran.returncode == 0, ran.stdout + ran.stderr


def test_an_album_is_code_that_passes_this_repository_s_own_checks(tmp_path):
    hard = {
        "title": 'He said "no" \\ then danced, and danced, and danced, and danced, until the last '
        "train had long gone and nobody knew the way home",
        "voices": [
            {**SONG["voices"][0], "bars": {"a": FOUR, "b": CLAVE}, "order": "a b " * 48},
            *SONG["voices"][1:],
        ],
    }
    folder = album.write(album.read(json.dumps({**SONG, **hard})), "9-lives", tmp_path)
    assert_passes_the_lint_checks(folder)
    template = loader.load("9-lives", tmp_path)
    assert template.track.title == hard["title"]
    assert template.track.voices[0].played() == [FOUR, CLAVE] * 48


def test_an_album_passes_them_whatever_the_length_of_its_texts(tmp_path):
    """``ruff format`` joins a text in pieces that fits on one line. Acid Clave had one: an
    order of 78 characters, so the pull request with its cover failed its checks."""
    for length in range(60, 110):
        times = 16 if length % 2 == 0 else 1
        order = "a " * ((length - 3) // 2) + f"a*{times}"
        bars = (length - 3) // 2 + times
        voices = [{**SONG["voices"][0], "order": order}]
        for script, word in (("latin", "la "), ("kanji", "夜 ")):
            title = (word * length)[: length - 1] + "x"
            assert len(title) == len(order) == length
            alone = [{"name": "all of it", "bars": bars}]
            changes = {"title": title, "bars": bars, "sections": alone, "voices": voices}
            described = album.read(json.dumps({**SONG, **changes}))
            album.write(described, f"{script}-{length}", tmp_path)
    assert_passes_the_lint_checks(tmp_path)


def test_an_album_is_not_written_over_unless_asked(tmp_path):
    albums, track = tmp_path / "albums", described(tmp_path)
    new = ["--albums", str(albums), "new", "acid-clave", "--track"]
    assert main([*new, track]) == 0
    with pytest.raises(SystemExit, match="already exists"):
        main([*new, track])
    assert main([*new, described(tmp_path, bpm=130), "--replace"]) == 0
    assert "bpm=130.0" in (albums / "acid_clave" / "track.py").read_text(encoding="utf-8")


def test_an_album_made_by_hand_is_never_replaced(tmp_path):
    albums = tmp_path / "albums"
    assert main(["--albums", str(albums), "new", "night-bus"]) == 0
    before = (albums / "night_bus" / "__init__.py").read_text()
    with pytest.raises(SystemExit, match="wasn't made from a track"):
        main(
            [
                "--albums",
                str(albums),
                "new",
                "night-bus",
                "--track",
                described(tmp_path),
                "--replace",
            ]
        )
    assert (albums / "night_bus" / "__init__.py").read_text() == before


def test_a_track_that_cannot_be_drawn_leaves_no_album(tmp_path):
    with pytest.raises(SystemExit, match="tempo"):
        main(
            [
                "--albums",
                str(tmp_path / "albums"),
                "new",
                "x",
                "--track",
                described(tmp_path, bpm=1),
            ]
        )
    assert not (tmp_path / "albums").exists()


def test_the_readme_lists_each_album_once(tmp_path):
    readme = tmp_path / "README.md"
    readme.write_text(
        "| Album | Description |\n| --- | --- |\n| [a](albums/a/brief.md) | A |\n\nEnd\n"
    )
    new = ["--albums", str(tmp_path / "albums"), "new", "acid-clave", "--track"]
    main([*new, described(tmp_path)])
    main([*new, described(tmp_path, bpm=130), "--replace"])
    lines = readme.read_text(encoding="utf-8").splitlines()
    assert lines[2].startswith("| [a]")
    assert lines[3].startswith(
        "| [acid_clave](albums/acid_clave/brief.md) | Acid clave: 2:57 at 130"
    )
    assert lines[4:] == ["", "End"]


def test_several_seeds_render_in_one_go(tmp_path, capsys):
    albums, out = str(tmp_path / "albums"), str(tmp_path / "out")
    main(["--albums", albums, "new", "acid-clave", "--track", described(tmp_path)])
    capsys.readouterr()
    args = ["render", "acid-clave", "--seed", "0", "--seed", "3", "--scale", "0.02", "--out", out]
    assert main(["--albums", albums, *args]) == 0
    assert capsys.readouterr().out.split() == [
        f"{out}/acid_clave/seed-0-x0.02/cover.jpg",
        f"{out}/acid_clave/seed-3-x0.02/cover.jpg",
    ]


# -- the cover -------------------------------------------------------------------------


def test_six_seeds_in_a_row_show_six_palettes_and_both_scenes():
    papers = [cover._colours(song(), "auto", seed).name for seed in range(6)]
    assert sorted(papers) == sorted(p.name for p in palettes.PAPERS)
    assert papers != [cover._colours(song(), "auto", seed).name for seed in range(6, 12)]


def test_the_key_decides_which_palettes_come_first():
    assert "major" in palettes.order(minor=False)[0].moods
    assert "minor" in palettes.order(minor=True)[0].moods


@pytest.mark.parametrize("name", [p.name for p in palettes.PAPERS])
def test_the_title_stands_out_from_the_paper_it_is_cut_in(name):
    colours = palettes.named(name)
    weights = np.array([0.2126, 0.7152, 0.0722])
    letters_, night = (
        float(np.asarray(c) @ weights)
        for c in (palettes._stops([colours.letters])[0], colours.night_colours(6)[2])
    )
    assert abs(letters_ - night) > 0.25


def test_unknown_scenes_and_palettes_are_refused():
    with pytest.raises(ValueError, match="no scene"):
        cover.draw(song(), Params(scene="disco"), 0, 60, 60)
    with pytest.raises(ValueError, match="no palette"):
        cover.draw(song(), Params(palette="beige"), 0, 60, 60)


@pytest.mark.parametrize("scene", ["bloom", "hills"])
def test_a_cover_changes_with_the_arrangement(scene):
    plain = cover.draw(song(), Params(scene=scene), 1, 90, 90)
    order = {"voices": [*SONG["voices"][:1], {**SONG["voices"][1], "order": "a*96"}]}
    assert np.abs(plain - cover.draw(song(**order), Params(scene=scene), 1, 90, 90)).max() > 0.1
    assert plain.min() >= 0 and plain.max() <= 1


def test_a_preview_is_the_same_picture_smaller():
    small, large = (cover.draw(song(), Params(grain=0), 0, n, n) for n in (100, 300))
    averaged = large.reshape(100, 3, 100, 3, 3).mean(axis=(1, 3))
    assert np.abs(averaged - small).mean() < 0.03


# -- letters and paper -----------------------------------------------------------------


def test_every_letter_stays_in_the_box_it_declares():
    x, y = np.meshgrid(np.linspace(-0.5, 1.5, 401), np.linspace(-0.6, 1.6, 441))
    for char, glyph in letters.capitals().glyphs.items():
        ink = glyph.shape(x.astype(np.float32), y.astype(np.float32)) < 0
        half = 0.17 / 2 + 0.006
        assert char == " " or ink.any(), char
        if ink.any():
            assert x[ink].min() >= -half and x[ink].max() <= glyph.width + half, char
            assert y[ink].min() >= glyph.bottom - 0.03 and y[ink].max() <= glyph.top + 0.03, char


@pytest.mark.parametrize(
    ("title", "drawn"),
    [
        ("Acid clave", "ACID CLAVE"),
        ("Café  Ol\u00e9!", "CAFE OLE!"),
        ("It\u2019s 5", "IT'S 5"),
        ("夜", ""),
    ],
)
def test_a_title_is_spelled_right_or_left_off(title, drawn):
    assert letters.spelled(title, letters.capitals()) == drawn


def test_a_long_title_takes_two_lines():
    font = letters.capitals()
    assert cover._lines(font, "ACID CLAVE") == ["ACID CLAVE"]
    assert cover._lines(font, "THE LAST TRAIN HOME BEFORE THE SUN IS UP") == [
        "THE LAST TRAIN HOME",
        "BEFORE THE SUN IS UP",
    ]


def test_a_sheet_covers_what_is_under_it_and_shades_what_it_leaves_open():
    x, y = grid.centered(200, 200)
    hole = shapes.circle(x, y, 0, 0, 0.5)
    white = np.ones((200, 200, 3), dtype=np.float32)
    out = paper.lay(white, hole, (0.2, 0.1, 0.5), grid.pixel_size(200, 200))
    assert np.allclose(out[0, 0], (0.2, 0.1, 0.5), atol=0.02)  # paper, far from the cut
    assert np.allclose(out[100, 100], 1.0, atol=0.02)  # the open middle
    assert out[100, 100 + 48, 0] < 0.8  # the shadow just inside the cut
    assert out.dtype == np.float32


def test_lettering_fits_the_cover():
    font = letters.capitals()
    for title in ("I", "ACID CLAVE", "THE LAST TRAIN HOME BEFORE THE SUN IS UP"):
        lines = cover._lines(font, title)
        size = cover._size(font, lines)
        x0, _, x1, _ = lettering.bounds(lettering.line(font, lines[0], size, y=0.8))
        assert -0.95 < x0 <= x1 < 0.95


def test_the_sections_are_kept():
    assert song().sections == (Section("pulse", 32), Section("hands", 64))
