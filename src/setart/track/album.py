"""Making an album from a track that another program describes, as JSON.

This is how a music tool asks for a cover without knowing anything about drawing one::

    setart new acid-clave --track acid-clave.json
    setart render acid-clave --seed 2

The album it writes is code like any other: the track as a Python module, a two-line
template and a brief. Nothing in the JSON is kept.
"""

from __future__ import annotations

import json
import re
import unicodedata
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .score import Section, Track, TrackError, Voice

LINE = 100  # columns of a line of code, as pyproject.toml has it
WIDTH = 76  # characters on each line of a text that is too long for one


@dataclass(frozen=True)
class Described:
    """A track, and what its brief says about it."""

    track: Track
    about: str = ""
    link: str = ""
    made_with: str = ""


def read(text: str) -> Described:
    """The track in a JSON text. Anything missing or misspelled is a :class:`TrackError`."""
    try:
        raw = json.loads(text)
        track = Track(
            title=str(raw["title"]),
            bpm=float(raw["bpm"]),
            bars=int(raw["bars"]),
            key=str(raw.get("key", "")),
            sections=tuple(
                Section(str(s["name"]), int(s["bars"])) for s in raw.get("sections", ())
            ),
            voices=tuple(_voice(v) for v in raw["voices"]),
        )
        words = {k: " ".join(str(raw.get(k, "")).split()) for k in ("about", "link", "made_with")}
    except json.JSONDecodeError as error:
        raise TrackError(f"this isn't JSON: {error}") from error
    except KeyError as error:
        raise TrackError(f"the track is missing {error}") from error
    except (AttributeError, TypeError, ValueError) as error:
        if isinstance(error, TrackError):
            raise
        raise TrackError(f"the track can't be read: {error}") from error
    if words["link"] and not re.fullmatch(r"https://[^\s<>()]+", words["link"]):
        raise TrackError(f"link should be an https address, not {words['link']!r}")
    return Described(track, **words)


def _voice(raw: dict[str, Any]) -> Voice:
    bars = {str(name): str(bar) for name, bar in raw["bars"].items()}
    return Voice(str(raw["name"]), str(raw["family"]), bars, str(raw["order"]))


# -- the album's files -----------------------------------------------------------------


def write(described: Described, slug: str, albums: Path, seed: int = 0) -> Path:
    """The album's folder, written whole. ``seed`` is the cover that was picked."""
    folder = albums / slug.replace("-", "_")
    folder.mkdir(parents=True, exist_ok=True)
    track = described.track
    (folder / "track.py").write_text(as_code(track), encoding="utf-8")
    (folder / "__init__.py").write_text(_template(track, slug), encoding="utf-8")
    (folder / "brief.md").write_text(_brief(described, slug, seed), encoding="utf-8")
    return folder


def is_from_track(folder: Path) -> bool:
    """Whether an album is one that ``write`` made, which it may write again."""
    return (folder / "track.py").is_file()


def as_code(track: Track) -> str:
    """A track as the module that makes it again, formatted as ``ruff format`` would."""
    lines = [
        '"""The track as its cover sees it: who plays, in which bars, and what.',
        "",
        "A hit is X, x or o (hard, plain, soft), - is a note still held and . is nothing. An",
        'order says which bar plays when, "." being a silent one: see setart.track.score.',
        '"""',
        "",
        f"from setart.track import {'Section, ' if track.sections else ''}Track, Voice",
        "",
        "TRACK = Track(",
        *_argument("title", track.title),
        f"    bpm={track.bpm!r},",
        f"    bars={track.bars!r},",
    ]
    if track.key:
        lines.append(f"    key={_text(track.key)},")
    sections = [f"Section({_text(s.name)}, {s.bars})," for s in track.sections]
    alone = f"    sections=({''.join(sections)}),"
    if len(sections) == 1 and _fits(alone):
        lines.append(alone)
    elif sections:
        lines += ["    sections=(", *(f"        {section}" for section in sections), "    ),"]
    lines.append("    voices=(")
    for voice in track.voices:
        lines += _voice_code(voice)
    lines += ["    ),", ")", ""]
    return "\n".join(lines)


def _argument(name: str, value: str) -> list[str]:
    """``name=value``, in brackets when it is too long for one line."""
    line = f"    {name}={_text(value)},"
    if _fits(line):
        return [line]
    return [f"    {name}=(", *_lines(value, " " * 8), "    ),"]


def _voice_code(voice: Voice) -> list[str]:
    bars = (f"{_text(name)}: {_text(bar)}," for name, bar in voice.patterns.items())
    return [
        "        Voice(",
        f"            {_text(voice.name)},",
        f"            {_text(voice.family)},",
        "            {",
        *(f"                {bar}" for bar in bars),
        "            },",
        *_lines(" ".join(voice.order.split()), " " * 12, ","),
        "        ),",
    ]


def _lines(text: str, indent: str, end: str = "") -> list[str]:
    """A text as one string where it fits on a line, because ``ruff format`` would join its
    pieces, and otherwise in pieces of a line each."""
    pieces = [text] if _fits(f"{indent}{_text(text)}{end}") else _wrapped(text)
    *others, last = (f"{indent}{_text(piece)}" for piece in pieces)
    return [*others, last + end]


def _fits(line: str) -> bool:
    return _columns(line) <= LINE


def _columns(text: str) -> int:
    """How wide a text is: 夜 takes two columns, and an accent that stands alone none."""
    wide = sum(unicodedata.east_asian_width(char) in ("W", "F") for char in text)
    unseen = sum(unicodedata.category(char) in ("Mn", "Me", "Cf") for char in text)
    return len(text) + wide - unseen


def _wrapped(text: str) -> list[str]:
    """The text in pieces short enough for a line each, broken after spaces."""
    pieces, line = [], ""
    for word in text.split(" "):
        if line and _columns(f"{line} {word}") > WIDTH:
            pieces.append(line + " ")
            line = word
        else:
            line = f"{line} {word}" if line else word
    return [*pieces, line]


def _text(value: str) -> str:
    """A string literal, in single quotes where that saves escaping double ones."""
    if value.count('"') > value.count("'"):
        return "'" + value.replace("\\", "\\\\").replace("'", "\\'") + "'"
    return json.dumps(value, ensure_ascii=False)


def _template(track: Track, slug: str) -> str:
    cls = "".join(part.capitalize() for part in slug.split("-"))
    if cls[0].isdigit():
        cls = f"Track{cls}"
    return f'''"""A cover drawn from a track's own arrangement. See brief.md."""

from __future__ import annotations

from setart.track import TrackCover

from .track import TRACK


class {cls}(TrackCover):
    name = {_text(slug)}
    description = {_text(describe(track))}
    track = TRACK


TEMPLATE = {cls}
'''


def describe(track: Track) -> str:
    """One line about the track: its length, its tempo and its key."""
    seconds = round(track.bars * 240 / track.bpm)
    key = f" in {track.key}" if track.key else ""
    return f"{seconds // 60}:{seconds % 60:02d} at {track.bpm:g} BPM{key}, cut out of paper."


def _brief(described: Described, slug: str, seed: int) -> str:
    track = described.track
    figure = " ".join(f"{h * 16 + 1:g}" for h in track.rhythm())
    families = list(track.levels())
    rows = [
        (
            f"its {track.bars} bars",
            "Once round, clockwise from the bottom (`bloom`), or left to right (`hills`).",
            "`_bloom`, `_hills`",
        ),
        (
            f"who plays: {', '.join(families)}",
            "One sheet of paper for each, the lowest nearest the light, thicker where it is busy.",
            "`Track.levels`, `WEIGHTS`",
        ),
        ("what is struck", "A scalloped edge, one bow for each bar.", "`STRUCK`, `_scallops`"),
    ]
    if figure:
        rows.append(
            (
                "its own rhythm",
                f"The figure at the light: a hit on steps {figure} of 16, on a clock that goes "
                "round once in a bar.",
                "`Track.rhythm`, `_figure`",
            )
        )
    if track.key:
        mood = "night" if track.minor else "day"
        rows.append((f"{track.key}", f"The {mood} palettes come first.", "`palettes.order`"))
    source = [f"> {described.about}"] if described.about else []
    if described.link:
        source.append(f"> Source: <{described.link}>")
    if described.made_with:
        source.append(f"> Made with {described.made_with}.")
    quoted = "\n>\n".join(source) or "> The track itself."
    table = "\n".join(f"| {a} | {b} | {c} |" for a, b, c in rows)
    return f"""# Brief: {track.title}

{quoted}

## Interpretation

The cover is drawn from the track's arrangement (`track.py`) by `setart.track.cover`.

| In the track | On the cover | Where |
| --- | --- | --- |
{table}

## Rendering

```bash
uv run setart render {slug} --seed {seed}
```

Seed {seed} was the pick. The other seeds walk through the palettes and both scenes;
`uv run setart info {slug}` lists what can be set.
"""


# -- the table in the README -----------------------------------------------------------


def listed(readme: str, slug: str, track: Track) -> str:
    """The README with a row for the album in its table, once, in place of an older one."""
    folder = slug.replace("-", "_")
    row = f"| [{folder}](albums/{folder}/brief.md) | {_cell(track.title)}: {describe(track)} |"
    lines = readme.split("\n")
    rows = [i for i, line in enumerate(lines) if line.startswith("| [") and "](albums/" in line]
    if not rows:
        return readme
    same = [i for i in rows if f"](albums/{folder}/" in lines[i]]
    if same:
        lines[same[0]] = row
    else:
        lines.insert(rows[-1] + 1, row)
    return "\n".join(lines)


def _cell(value: str) -> str:
    return value.replace("|", "/").replace("[", "(").replace("]", ")")
