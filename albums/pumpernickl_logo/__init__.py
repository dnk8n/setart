"""Pumpernickl: square logos for the artist, after a pack of Westphalian rye bread.

Designs 1-5 are round 1, 6 and 7 the round-2 drafts and 8 the wild one; the finals,
rendered by default, are 3, 6 and 8. See brief.md. The name is misspelt on purpose.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from PIL import Image

from setart import TARGETS, Artefact, RenderContext, Template
from setart.core.export import to_uint8

from . import (
    alufolie,
    etikett,
    fachwerk,
    hofplatte,
    sauerteig,
    scheunenfete,
    strichcode,
    teigplatte,
)

DESIGNS = {
    1: ("hofplatte", hofplatte.render),
    2: ("fachwerk", fachwerk.render),
    3: ("sauerteig", sauerteig.render),
    4: ("alufolie", alufolie.render),
    5: ("strichcode", strichcode.render),
    6: ("etikett", etikett.render),
    7: ("teigplatte", teigplatte.render),
    8: ("scheunenfete", scheunenfete.render),
}


@dataclass
class Params:
    designs: tuple = (3, 6, 8)  # the finals; any of 1-8, e.g. --set designs=1,2,3,4,5
    size: int = 3000  # side of each square logo in pixels
    transparent: bool = True  # also an RGBA cut-out of logos with a shape, e.g. the label
    sheet: bool = True  # also a contact sheet when rendering more than one logo
    sheet_tile: int = 640  # side of each logo on the sheet
    target: str = ""  # a platform from setart's TARGETS, e.g. bandcamp; sets size and format


def contact_sheet(tiles: list[np.ndarray], tile: int, gap: int) -> np.ndarray:
    cols = min(3, len(tiles))
    rows = -(-len(tiles) // cols)
    sheet = Image.new(
        "RGB", (cols * tile + (cols + 1) * gap, rows * tile + (rows + 1) * gap), (34, 30, 28)
    )
    for i, img in enumerate(tiles):
        thumb = Image.fromarray(to_uint8(img)).resize((tile, tile), Image.Resampling.LANCZOS)
        r, c = divmod(i, cols)
        sheet.paste(thumb, (gap + c * (tile + gap), gap + r * (tile + gap)))
    return np.asarray(sheet, dtype=np.float32) / 255.0


class PumpernicklLogo(Template):
    name = "pumpernickl-logo"
    version = "3"
    description = "1:1 logos for Pumpernickl, after a pack of Westphalian pumpernickel."
    Params = Params

    def render(self, ctx: RenderContext) -> list[Artefact]:
        p = ctx.params
        side, fmt, opts = p.size, "png", {}
        if p.target:
            if p.target not in TARGETS:
                raise ValueError(f"no target {p.target!r}; choose from {sorted(TARGETS)}")
            target = TARGETS[p.target]
            if target.width != target.height:
                raise ValueError(f"target {target.name} is not square")
            side, fmt, opts = target.width, target.format, target.options
        w, h = ctx.size(side, side)
        out, tiles = [], []
        for n in p.designs:
            if n not in DESIGNS:
                raise ValueError(f"no design {n}; choose from {sorted(DESIGNS)}")
            slug, draw = DESIGNS[n]
            result = draw(ctx.seeds.child(slug), w, h, p)
            img, alpha = result if isinstance(result, tuple) else (result, None)
            img = np.clip(img, 0.0, 1.0)
            out.append(Artefact.still(f"{n}-{slug}", img, format=fmt, **opts))
            if alpha is not None and p.transparent and fmt == "png":
                cut = np.dstack([img, np.clip(alpha, 0.0, 1.0)])
                out.append(Artefact.still(f"{n}-{slug}-transparent", cut, format="png"))
            tiles.append(img)
        if p.sheet and len(tiles) > 1:
            tile, _ = ctx.size(p.sheet_tile, p.sheet_tile)
            gap = max(1, tile // 20)
            out.append(
                Artefact.still("sheet", contact_sheet(tiles, tile, gap), format="jpg", quality=92)
            )
        return out


TEMPLATE = PumpernicklLogo
