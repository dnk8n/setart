# A cover drawn from a track

A track cover is drawn from the music itself: who plays in which bars, and what. No picture,
no prompt and no model is involved, only the arrangement, a seed and `setart.track.cover`.

```bash
uv run setart new acid-clave --track acid-clave.json       # makes albums/acid_clave/
uv run setart render acid-clave --seed 0 --seed 1 --seed 2 --seed 3 --seed 4 --seed 5 --scale 0.25
uv run setart render acid-clave --seed 2                   # the one you like, full size
uv run setart new acid-clave --track acid-clave.json --seed 2 --replace   # note the pick
```

Six seeds in a row show six palettes, those that suit the track's key first, in two scenes:
`bloom`, where once round is the whole track, and `hills`, where it runs from left to right.
Choose for yourself with `--set scene=hills`, `--set palette=rye` or `--set lettering=false`.

## What the cover shows

* **Sheets.** Each family of instruments is a sheet of cut paper, the lowest and nearest
  first. A sheet is as thick as its family is busy, so a breakdown pinches the shape and a full
  section makes it swell. What is struck (kick, drums, hands, hats) has a scalloped edge.
* **The figure at the light** is the track's own rhythm: its hits on a clock that goes round
  once in a bar. `Track.rhythm` picks it: a bar with three to seven hits that is played
  often, starts on the beat and leans off it.
* **The title** is cut out of the front sheet. A title with a letter that
  `setart.track.letters` can't draw is left off, never misspelled.

## The JSON

Any program can describe a track. The file is only read once, to write the album as code.

```json
{
  "title": "Acid clave",
  "bpm": 128,
  "bars": 24,
  "key": "F minor",
  "sections": [{"name": "pulse", "bars": 8}, {"name": "hands", "bars": 16}],
  "voices": [
    {
      "name": "clave",
      "family": "hands",
      "bars": {"a": "x..x..x...x.x..."},
      "order": ".*8 a*16"
    }
  ],
  "about": "One sentence for the brief.",
  "link": "https://example.org/where-the-track-is-described",
  "made_with": "the tool that made it"
}
```

* `voices[].bars` holds each different bar once, 4, 8, 12 or 16 steps long: `X` a hard hit,
  `x` a hit, `o` a soft one, `-` a note still held, `.` nothing.
* `voices[].order` says which bar plays when: `a*16` is bar `a` sixteen times and `.*8` is
  eight silent bars. It adds up to `bars`.
* `voices[].family` is one of `kick`, `bass`, `drums` (snare, clap, toms, breaks), `hands`
  (congas, claves, rims), `hats` (hats, rides, shakers, tambourines), `lead`, `mallets`
  (bells, kalimbas), `keys` (keys, stabs, organs), `strings` (strings, pads), `winds` (sax,
  horns), `voices` and `places` (rain, birds, a street).
* `key`, `sections`, `about`, `link` and `made_with` may be left out.
