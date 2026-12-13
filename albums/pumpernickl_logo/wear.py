"""Age for printed pictures: thin and mottled ink, worn flecks and scratches showing the
paper, a few creases, grime and grain. All of it comes from seeded noise, so it is
deterministic and stays put when the resolution changes."""

from __future__ import annotations

import numpy as np

from setart import Seeds
from setart.blocks import field, grid, noise

from . import palette as pal
from .motifs import paint


def weather(
    img: np.ndarray,
    seeds: Seeds,
    x: np.ndarray,
    y: np.ndarray,
    *,
    paper=pal.CREAM,
    mask: np.ndarray | float = 1.0,
    edge: np.ndarray | float = 0.0,
    amount: float = 1.0,
    creases: int = 2,
) -> np.ndarray:
    """Weather ``img`` in place. ``mask`` limits the effect (e.g. to a label), ``edge``
    (0..1) wears places harder, such as a label's rim, and ``amount`` scales it all."""
    h, w = img.shape[:2]
    mask = np.asarray(mask, dtype=np.float32) * amount
    edge = np.asarray(edge, dtype=np.float32)

    # Large, soft patches decide where the print has had the hardest life.
    lw, lh = max(32, w // 4), max(32, h // 4)
    lx, ly = grid.centered(lw, lh)
    patch = field.resize(noise.FBM(seeds.rng("patch"), octaves=4)(lx * 2.2, ly * 2.2), w, h)
    mottle = field.resize(
        noise.FBM(seeds.rng("mottle"), octaves=3)(lx * 6 + 11.3, ly * 6 - 7.1), w, h
    )

    def scale(factor):
        img[...] *= (1 + (factor - 1) * mask)[..., None]

    # Uneven ink: denser and thinner patches, thinner showing a little paper.
    scale(1 + 0.09 * mottle)
    paint(img, np.clip(patch, 0, 1) * 0.14 * mask, paper)

    # Flecks where the ink has lifted, more in worn patches and along edges.
    specks = noise.Perlin(seeds.rng("specks"))
    n = 0.55 * specks(x * 70, y * 70) + 0.45 * specks(x * 210 + 31.4, y * 210 - 17.2)
    level = 0.36 - 0.14 * np.clip(patch, 0, 1) - 0.1 * edge
    paint(img, np.clip((n - level) / 0.05, 0, 1) * 0.65 * mask, paper)

    # Scratches: long, thin streaks in a few directions.
    streaks = noise.Perlin(seeds.rng("scratches"))
    rng = seeds.rng("scratch-angles")
    scratch = np.zeros(x.shape, dtype=np.float32)
    for a in rng.uniform(0, np.pi, 3):
        u = x * np.cos(a) + y * np.sin(a)
        v = -x * np.sin(a) + y * np.cos(a)
        s = streaks(u * 2.0 + a * 10.0, v * 240.0)
        scratch = np.maximum(scratch, np.clip((s - 0.47) / 0.06, 0, 1))
    paint(img, scratch * np.clip(0.35 + patch, 0, 1) * 0.55 * mask, paper)

    # Creases: long folds, a pale cracked ridge with a soft shadow along one side.
    rng = seeds.rng("creases")
    wobble = noise.Perlin(seeds.rng("crease-wobble"))
    for _ in range(creases):
        a = rng.uniform(0, np.pi)
        nx, ny = -np.sin(a), np.cos(a)
        ox, oy = rng.uniform(-0.6, 0.6, 2)
        along = (x - ox) * np.cos(a) + (y - oy) * np.sin(a)
        d = (x - ox) * nx + (y - oy) * ny + 0.012 * wobble(along * 3.0, a * 5.0)
        ridge = np.exp(-((d / 0.0022) ** 2))
        shade = np.exp(-(((d - 0.006) / 0.006) ** 2))
        fade = np.clip(1.0 - np.abs(along) * rng.uniform(0.9, 1.6), 0, 1)
        scale(1 - 0.08 * shade * fade)
        paint(img, ridge * fade * 0.35 * mask, paper)

    # Grime in the low patches and at the edges, then a fine paper grain.
    scale(1 - 0.12 * np.clip(-patch, 0, 1) - 0.18 * edge)
    grain = noise.Perlin(seeds.rng("grain"))(x * 380, y * 380)
    scale(1 + 0.06 * grain)
    return img
