# Brief: Acid Clave

> Source: <https://github.com/dnk8n/music-production-harness/blob/6259b43/examples/projects/acid-clave/BM-ACL-05.toml>
>
> Made with [mph](https://github.com/dnk8n/music-production-harness).

## Interpretation

The cover is drawn from the track's arrangement (`track.py`) by `setart.track.cover`.

| In the track | On the cover | Where |
| --- | --- | --- |
| its 176 bars | Once round, clockwise from the bottom (`bloom`), or left to right (`hills`). | `_bloom`, `_hills` |
| who plays: kick, bass, drums, hands, hats, lead, mallets, keys, strings, winds, voices, places | One sheet of paper for each, the lowest nearest the light, thicker where it is busy. | `Track.levels`, `WEIGHTS` |
| what is struck | A scalloped edge, one bow for each bar. | `STRUCK`, `_scallops` |
| its own rhythm | The figure at the light: a hit on steps 1 4 7 11 13 of 16, on a clock that goes round once in a bar. | `Track.rhythm`, `_figure` |
| C minor | The night palettes come first. | `palettes.order` |

## Rendering

```bash
uv run setart render acid-clave --seed 3
```

Seed 3 was the pick. The other seeds walk through the palettes and both scenes;
`uv run setart info acid-clave` lists what can be set.
