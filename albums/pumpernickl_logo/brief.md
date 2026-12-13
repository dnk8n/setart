# Brief: Pumpernickl artist logo

> Use this image as inspiration for a music artist logo, 1:1 aspect ratio, purposefully
> misspell the artist name though, as 'Pumpernickl'. Provide 5 distinct designs and we can
> iterate from there.

The image was a photo of a foil-wrapped pack of Westphalian pumpernickel: an orange label
with a black border and a white keyline, the name in heavy black type with a white edge,
a half-timbered farmhouse between green shrubs, wheat ears, a barcode, the "500 g ℮" mark,
all on crumpled silver foil. The logos borrow those ingredients, not the bakery's own
wordmark or label layout.

The name is **Pumpernickl**, with no second e, on purpose. `letters.NAME` holds it.

## The five designs

| # | Name | Idea | Where |
| --- | --- | --- | --- |
| 1 | Hofplatte (farm record) | Round badge for avatars: a record rises like the sun behind the farmhouse and shrubs over a ploughed rye field; the name arcs over the top in black capitals with the pack's white edge; wheat ears and a small ℮-style e close the bottom; a ring of crumpled foil holds it. | `hofplatte.py` |
| 2 | Fachwerk (half-timbering) | The name *is* the house: PUMPER and NICKL are built from timber beams and fill the two storeys of a half-timbered gable, with windows in the spare bays, a record in the owl hole and crossed horse-head boards (or drumsticks) on the ridge. | `fachwerk.py`, `letters.beam_caps` |
| 3 | Sauerteig (sourdough) | Psychedelic: doughy rounded lower case with the white edge sends contour lines across the square, melting more the further they travel, in the pack's orange, black, cream and green. | `sauerteig.py`, `letters.round_lower` |
| 4 | Alufolie (foil) | The wrapper itself: PUMPER / NICKL as a justified block, embossed up out of crumpled aluminium foil and printed in label orange with a black keyline, casting a soft shadow. | `alufolie.py`, `motifs.foil_slopes` |
| 5 | Strichcode (barcode) | Minimal and techno: a real Code 128 barcode that scans as PUMPERNICKL, its bars growing into the skyline of farmhouse and shrubs, with the name set underneath like a barcode's human-readable line. | `strichcode.py`, `code128.py` |

## Ingredients from the pack

| Pack | In the logos | Where |
| --- | --- | --- |
| Label orange, print black, white keyline | Every palette; the white edge around black type in 1 and 3 | `palette.py` |
| Heavy black type | Three alphabets drawn in code, no font files: heavy geometric capitals, timber-beam capitals, rounded lower case | `letters.py` |
| Half-timbered farmhouse | Small house in 1, the whole layout of 2, the barcode skyline in 5 | `motifs.farmhouse`, `fachwerk.py`, `strichcode.skyline` |
| Green shrubs with black outlines | Seeded clumpy bushes with leaf marks | `motifs.shrub` |
| Wheat ears | A wreath around the bottom of 1 | `motifs.wheat_ear` |
| Crumpled foil | The ring of 1 and all of 4: dozens of long creases and hundreds of small ones, shaded as polished metal | `motifs.foil_slopes`, `motifs.shade_metal` |
| Barcode | 5, which really scans | `code128.py` |
| "500 g ℮" | A small e at the foot of 1, after the pack's ℮ mark | `hofplatte.py` |
| A music artist | Records in 1 and 2, the barcode as an equaliser-like skyline in 5 | `motifs.record` |

## Outputs

* `1-hofplatte.png` … `5-strichcode.png`: 3000 x 3000 lossless PNG masters.
* `sheet.jpg`: all rendered logos on one contact sheet, for review.

## Rendering

```bash
uv run setart render pumpernickl-logo                      # all five, full size
uv run setart render pumpernickl-logo --scale 0.25         # quick previews
uv run setart render pumpernickl-logo --set designs=2,5    # only some of them
uv run setart render pumpernickl-logo --set size=1000      # e.g. avatar size
```

The seed only changes the hand-made details (shrubs, foil creases, how the sourdough
contours melt), never the lettering. Seed 0 was the first pick.
