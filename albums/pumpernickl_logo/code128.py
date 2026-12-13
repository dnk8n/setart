"""Code 128 barcodes (code set B), so the barcode in the logo really scans.

Each symbol is six alternating bar/space widths in modules (the stop symbol has seven).
The table is the published Code 128 symbology, not artwork.
"""

from __future__ import annotations

PATTERNS = (
    "212222 222122 222221 121223 121322 131222 122213 122312 132212 221213 "
    "221312 231212 112232 122132 122231 113222 123122 123221 223211 221132 "
    "221231 213212 223112 312131 311222 321122 321221 312212 322112 322211 "
    "212123 212321 232121 111323 131123 131321 112313 132113 132311 211313 "
    "231113 231311 112133 112331 132131 113123 113321 133121 313121 211331 "
    "231131 213113 213311 213131 311123 311321 331121 312113 312311 332111 "
    "314111 221411 431111 111224 111422 121124 121421 141122 141221 112214 "
    "112412 122114 122411 142112 142211 241211 221114 413111 241112 134111 "
    "111242 121142 121241 114212 124112 124211 411212 421112 421211 212141 "
    "214121 412121 111143 111341 131141 114113 114311 411113 411311 113141 "
    "114131 311141 411131 211412 211214 211232 2331112"
).split()
START_B = 104
STOP = 106
QUIET = 10  # modules of blank space required either side


def values(text: str) -> list[int]:
    """Symbol values: start B, one per character, checksum, stop."""
    data = []
    for ch in text:
        code = ord(ch) - 32
        if not 0 <= code <= 94:
            raise ValueError(f"{ch!r} is not encodable in Code 128 set B")
        data.append(code)
    check = (START_B + sum(i * v for i, v in enumerate(data, start=1))) % 103
    return [START_B, *data, check, STOP]


def modules(text: str) -> list[bool]:
    """The barcode as a run of modules, True for bar (dark), without quiet zones."""
    out: list[bool] = []
    for value in values(text):
        for i, width in enumerate(PATTERNS[value]):
            out.extend([i % 2 == 0] * int(width))
    return out


def bars(text: str) -> list[tuple[int, int]]:
    """Each bar as (first module, width in modules)."""
    runs = []
    mods = modules(text)
    i = 0
    while i < len(mods):
        if mods[i]:
            j = i
            while j < len(mods) and mods[j]:
                j += 1
            runs.append((i, j - i))
            i = j
        else:
            i += 1
    return runs
