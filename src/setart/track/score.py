"""A track as a cover sees it: who plays, in which bars, and what.

This is the only thing a track cover is drawn from, so it is written as code, like
everything else in setart: a :class:`Track` of :class:`Voice` objects. A voice's bars are
short texts, one character for each step::

    X  a hard hit        o  a soft one        .  nothing
    x  a hit             -  the note before it, still held

and ``order`` says which bar plays when: ``"a*16 .*8 b*2"`` is sixteen times bar ``a``,
eight silent bars, then bar ``b`` twice.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Mapping
from dataclasses import dataclass, field

import numpy as np

#: What a voice can be, from the lowest and nearest to the highest and furthest away.
FAMILIES = (
    "kick",
    "bass",
    "drums",
    "hands",
    "hats",
    "lead",
    "mallets",
    "keys",
    "strings",
    "winds",
    "voices",
    "places",
)
HITS = "Xxo"
HELD = "-"
REST = "."
SILENT = "."  # in an order: a bar in which the voice doesn't play
SLOWEST, FASTEST = 20, 400  # beats a minute
MOST_SLICES = 256  # the finest a track is cut into, once round
FEWEST, MOST = 3, 7  # hits of a figure that reads as a shape
#: Whose rhythm speaks for the track first.
SPEAKS = {"hands": 1.0, "drums": 0.8, "mallets": 0.7, "keys": 0.7, "lead": 0.6, "bass": 0.6}


class TrackError(ValueError):
    """A track that can't be drawn, and why."""


@dataclass(frozen=True)
class Section:
    name: str
    bars: int


@dataclass(frozen=True)
class Voice:
    name: str
    family: str
    patterns: Mapping[str, str]
    order: str

    def played(self) -> list[str]:
        """The voice's bars in the order they sound, an empty text for a silent one."""
        out: list[str] = []
        for word in self.order.split():
            name, _, times = word.partition("*")
            if name != SILENT and name not in self.patterns:
                raise TrackError(f"{self.name}: its order plays bar {name!r}, which it hasn't got")
            if times and not times.isdigit():
                raise TrackError(f"{self.name}: {word!r} should be a bar and a number, like a*8")
            out += [self.patterns.get(name, "")] * int(times or 1)
        return out


@dataclass(frozen=True)
class Track:
    title: str
    bpm: float
    bars: int
    voices: tuple[Voice, ...]
    sections: tuple[Section, ...] = ()
    key: str = ""
    _played: dict[str, list[str]] = field(default_factory=dict, repr=False, compare=False)

    def __post_init__(self) -> None:
        if not self.title.strip() or not self.title.isprintable():
            raise TrackError("a track needs a title, on one line")
        if not SLOWEST <= self.bpm <= FASTEST:
            raise TrackError(f"{self.title}: {self.bpm} beats a minute isn't a tempo")
        if self.bars < 1 or not self.voices:
            raise TrackError(f"{self.title}: a track needs at least one bar and one voice")
        if self.sections and sum(s.bars for s in self.sections) != self.bars:
            raise TrackError(f"{self.title}: its sections don't add up to {self.bars} bars")
        for voice in self.voices:
            self._check(voice)
            self._played[voice.name] = voice.played()
            if len(self._played[voice.name]) != self.bars:
                raise TrackError(f"{voice.name}: its order isn't {self.bars} bars long")
        if len(self._played) != len(self.voices):
            raise TrackError(f"{self.title}: two voices share a name")
        if not self.levels():
            raise TrackError(f"{self.title}: nobody plays")

    def _check(self, voice: Voice) -> None:
        if voice.family not in FAMILIES:
            known = ", ".join(FAMILIES)
            raise TrackError(f"{voice.name}: no family {voice.family!r}. Known: {known}")
        for name, bar in voice.patterns.items():
            if not bar or len(bar) % 4 or set(bar) - set(HITS + HELD + REST):
                raise TrackError(
                    f"{voice.name}: bar {name} is {bar!r}; write 4, 8, 12 or 16 steps of X x o - ."
                )

    @property
    def minor(self) -> bool:
        return self.key.strip().lower().endswith(("minor", "m"))

    @property
    def per_bar(self) -> int:
        """Slices of a bar: steps for a short loop, beats for a longer one, whole bars for
        a track, so the shape always has detail and never dust."""
        return next((n for n in (16, 4, 1) if n * self.bars <= MOST_SLICES), 1)

    def levels(self) -> dict[str, np.ndarray]:
        """How much each family plays, slice by slice: 0 is silence, 1 one busy voice.

        Voices of one family add up, but four shakers aren't four times one."""
        out: dict[str, np.ndarray] = {}
        for voice in self.voices:
            bars = self._played[voice.name]
            slices = np.array([level for bar in bars for level in _levels(bar, self.per_bar)])
            out[voice.family] = out.get(voice.family, 0.0) + slices
        return {f: np.sqrt(out[f]) for f in FAMILIES if f in out and out[f].any()}

    def rhythm(self) -> tuple[float, ...]:
        """The figure that makes the track itself, as places in the bar from 0 to 1.

        It is a bar with three to seven hits that is played often, starts on the beat and
        then leans off it: a clave rather than a four-on-the-floor kick."""
        found: list[tuple[float, tuple[float, ...]]] = []
        for voice in self.voices:
            common = Counter(b for b in self._played[voice.name] if b).most_common(1)
            if not common:
                continue
            bar, times = common[0]
            hits = tuple(i / len(bar) for i, c in enumerate(bar) if c in HITS)
            if FEWEST <= len(hits) <= MOST:
                off = sum(1 for h in hits if (h * 4) % 1) / len(hits)
                figure = min(off, 0.6) + (0.4 if hits[0] == 0 else 0.0) - 0.05 * abs(len(hits) - 5)
                often = (times / self.bars) ** 0.5
                found.append((SPEAKS.get(voice.family, 0.5) * figure * often, hits))
        return max(found, default=(0.0, ()), key=lambda f: f[0])[1]


def _levels(bar: str, slices: int) -> list[float]:
    if not bar:
        return [0.0] * slices
    if slices == 16:  # step by step
        steps = [bar[int(i * len(bar) / 16)] for i in range(16)]
        return [1.0 if c in "Xx" else 0.6 if c in "o-" else 0.0 for c in steps]
    size = len(bar) // slices
    return [_busy(bar[i * size : (i + 1) * size]) for i in range(slices)]


def _busy(steps: str) -> float:
    """How much of these steps is filled: 0 for none, 1 for a run of hits or a held note."""
    sounding = sum(c in HITS for c in steps) + 0.5 * steps.count(HELD)
    return min(1.0, 0.5 + sounding / len(steps)) if sounding else 0.0
