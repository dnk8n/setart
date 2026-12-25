# Contributing: humans and AI

This guide is written for anyone extending setart, including an AI agent that has been
handed a brief. Read it fully before writing code.

## The rules

1. **No static assets.** Never add image, texture, font or data files that end up in the
   picture. Everything visible must come from code. Calling out to C or another binary is
   fine if it is deterministic and documented.
2. **Deterministic.** Rendering must be a pure function of `(template version, params, seed)`.
   * Get randomness only from `ctx.seeds.rng("name")` or `ctx.seeds.child("name")`.
   * Never use `random`, `np.random.<function>`, `hash()`, time, the network, or
     environment variables while rendering.
   * Give each random element its own named stream, so adding one does not shift others.
3. **Resolution independent.** Work in normalised coordinates (`blocks.grid.centered` or
   `blocks.grid.uv`) and get the pixel size from `ctx.size(...)`, so `--scale 0.25`
   previews the same composition.
4. **Bump `version`** on a template when a change alters existing output for a seed.

## Where code goes

| You are writing... | Put it in |
| --- | --- |
| Something only this cover needs (its palette, motifs, composition) | `albums/<album>/` |
| A generic technique a second album could reuse (a noise type, a blend mode, an SDF) | `src/setart/blocks/` |
| A palette, a scene or a letter for covers drawn from a track (see [TRACKS.md](TRACKS.md)) | `src/setart/track/`, never the album: its `track.py` is written by `setart new --track` |
| A change to what a template is, how output is written, or the CLI | `src/setart/core/` or `cli.py` (rare, keep it small) |
| A named output size or platform constraint | `src/setart/core/targets.py` |

When unsure, start in the album. Promote code to `blocks/` when a second album wants it,
with a test in `tests/test_blocks.py`. Blocks must be pure functions on numpy arrays (or
small classes seeded with an explicit `np.random.Generator`).

Conventions: images are `(H, W, 3)` `float32` in `[0, 1]`; scalar fields are `(H, W)`.

## Turning a brief into an album

1. `uv run setart new <album-name>` to create a working starter.
2. Paste the brief into `brief.md`, then fill in the interpretation table: one row per
   tag or idea, saying what it looks like and which function or parameter implements it.
   This table is what lets the next person change one idea without breaking others.
3. Build the image as a stack of layers, one function per idea, in a `scene.py`.
   See `albums/kosi_bay_friends/` for the pattern.
4. Expose the knobs a person would want to tune as fields on `Params`, with defaults.
5. Preview with `--scale 0.25` across a few seeds; make sure seeds give variety, not noise.
6. Render full size and check the platform constraints (e.g. SoundCloud: 2MB JPEG).
7. Run `uv run pytest` and `uv run pre-commit run --all-files`. New albums are tested
   automatically.

## Text without font files

Fonts are assets, so setart has none. Draw letters as signed distance functions with
`blocks.shapes` (boxes, polygons, arcs, strokes) and set them with `blocks.lettering`
(`line` for straight text, `arc` for text round a circle, `sdf` to evaluate it). Only
draw the glyphs a design needs; `albums/pumpernickl_logo/letters.py` has three
alphabets to copy from. Pass `margin` to `lettering.sdf` unless an effect needs distances
far from the ink: it is much faster. Declare each glyph's `width`, `top` and `bottom` so
they contain all of its ink; the album tests check this.

## Hooks that keep the code tidy

CI refuses code that `ruff` would write differently. Two hooks put that right for you:

* **On your machine**, `uv run pre-commit install`, once per clone, runs them on every commit.
  When they change something the commit stops: look at it, `git add` it and commit again.
  `uv run pre-commit run --all-files` runs them on everything.
* **On a pull request**, [pre-commit.ci](https://pre-commit.ci) runs the same hooks and pushes
  what they fix as a commit. From a fork it can do so while "Allow edits by maintainers" is
  ticked. Run `git pull` before you go on.

What they can't fix they point out, and CI's own lint check has the last word. The hooks have
the `ruff` that is in `uv.lock`. After `uv lock --upgrade-package ruff`, put its number in
`.pre-commit-config.yaml` too: a test compares them.

## Checklist before opening a pull request

- [ ] `uv run pytest -q` passes, including the cross-process determinism test.
- [ ] `uv run pre-commit run --all-files` passes: the lint checks that CI runs.
- [ ] No binary or asset files added; `out/` is not committed.
- [ ] `brief.md` explains how each idea in the brief maps to code.
- [ ] Generic code added to `blocks/` has a test.
