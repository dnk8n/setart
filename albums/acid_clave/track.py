"""The track as its cover sees it: who plays, in which bars, and what.

A hit is X, x or o (hard, plain, soft), - is a note still held and . is nothing. An
order says which bar plays when, "." being a silent one: see setart.track.score.
"""

from setart.track import Section, Track, Voice

TRACK = Track(
    title="Acid Clave",
    bpm=128.0,
    bars=176,
    key="C minor",
    sections=(
        Section("dusk", 8),
        Section("pulse", 8),
        Section("hands", 16),
        Section("acid", 16),
        Section("wonder", 16),
        Section("air", 16),
        Section("bloom", 16),
        Section("sax", 16),
        Section("turn", 8),
        Section("flight", 16),
        Section("fly", 16),
        Section("ebb", 16),
        Section("dawn", 8),
    ),
    voices=(
        Voice(
            "place",
            "places",
            {
                "a": "X---------------",
                "b": "----------------",
            },
            "a b*7 a b*7 a b*7 a b*7 a b*7 a b*7 .*16 a b*7 a b*7 .*72 a b*7 a b*7 a b*7",
        ),
        Voice(
            "far",
            "places",
            {
                "a": "X---------------",
                "b": "----------------",
            },
            "a b*7 .*168",
        ),
        Voice(
            "crackle",
            "places",
            {
                "a": "X---------------",
                "b": "----------------",
            },
            "a b*7 .*104 a b*7 .*48 a b*7",
        ),
        Voice(
            "hum",
            "voices",
            {
                "a": "X---------------",
                "b": "----------------",
            },
            ".*2 a b .*62 a b .*6 a b .*62 a b .*6 a b .*22 a b .*4",
        ),
        Voice(
            "cello",
            "strings",
            {
                "a": "X---------------",
                "b": "----------------",
                "c": "------------....",
                "d": "---------------.",
            },
            "a b*2 c a b*2 c .*56 a d a d a d a d a d a d a d a d a d a d a d a d a d a d "
            "a d a d a d a d a d a d a d a d a d a d a d a d a d a d .*16 a d a d a d a d "
            "a d a d a d a d .*16 a b*2 c a b*2 c",
        ),
        Voice(
            "vocal",
            "voices",
            {
                "a": "X---------------",
                "b": "----------------",
            },
            ".*6 a b .*30 a b .*6 a b .*4 a b .*6 a b .*52 a b .*58 a b",
        ),
        Voice(
            "kick",
            "kick",
            {
                "a": "X..x..x...X..x..",
            },
            ".*8 a*56 .*16 a*32 .*8 a*48 .*8",
        ),
        Voice(
            "snare",
            "drums",
            {
                "a": "....X.......X...",
            },
            ".*8 a*56 .*16 a*32 .*8 a*48 .*8",
        ),
        Voice(
            "shaker",
            "hats",
            {
                "a": "xxxxxxxxxxxxxxxx",
                "b": "XxxXxxXxxXxx",
            },
            ".*8 a*56 b*16 a*32 .*8 a*48 .*8",
        ),
        Voice(
            "conga",
            "hands",
            {
                "a": "..x--x-x--x---xx",
                "b": "--x--x-x--x---xx",
            },
            ".*16 a b*15 a b*15 a b*15 .*16 a b*15 .*24 a b*15 .*16 a b*15 .*8",
        ),
        Voice(
            "clave",
            "hands",
            {
                "a": "x..x..x...x.x...",
            },
            ".*16 a*48 .*16 a*32 .*8 a*48 .*8",
        ),
        Voice(
            "kalimba",
            "mallets",
            {
                "a": ".X------........",
                "b": ".X-.X---.X-X-X-X",
                "c": "....X-.X-X-X-X--",
            },
            ".*16 a b a c a b a c a b a c a b a c a b a c a b a c a b a c a b a c a b a c "
            "a b a c a b a c a b a c a b a c a b a c a b a c a b a c a b a c a b a c a b "
            "a c a b a c .*56 a b a c a b a c a b a c a b a c .*8",
        ),
        Voice(
            "congas",
            "hands",
            {
                "a": "X---------------",
            },
            ".*16 a*48 .*16 a*32 .*8 a*48 .*8",
        ),
        Voice(
            "sub",
            "bass",
            {
                "a": "X---.X-.X-.X-.X-",
                "b": "X-----..X-.X-.X-",
            },
            ".*16 a b a b a b a b a b a b a b a b a b a b a b a b a b a b a b a b a b a b "
            "a b a b a b a b a b a b .*16 a b a b a b a b a b a b a b a b a b a b a b a b "
            "a b a b a b a b .*8 a b a b a b a b a b a b a b a b a b a b a b a b a b a b "
            "a b a b a b a b a b a b a b a b a b a b .*8",
        ),
        Voice(
            "chh",
            "hats",
            {
                "a": "x.x.x.x.x.x.x.x.",
            },
            ".*32 a*32 .*16 a*32 .*8 a*48 .*8",
        ),
        Voice(
            "bass",
            "bass",
            {
                "a": "X---.X-.X-.X-.X-",
                "b": "X-----..X-.X-.X-",
            },
            ".*32 a b a b a b a b a b a b a b a b a b a b a b a b a b a b a b a b a b a b "
            "a b a b a b a b a b a b a b a b a b a b a b a b a b a b a b a b a b a b a b "
            "a b a b a b a b a b a b a b a b a b a b a b a b a b a b a b a b a b a b a b "
            "a b a b a b a b .*24",
        ),
        Voice(
            "acid",
            "lead",
            {
                "a": "..X-.X-.X-.XX.X-",
                "b": "-.X-.X.XX--.X.X-",
                "c": "-.X-.X-.X--.X.X-",
                "d": ".XX--.X.X--.X.XX",
                "e": "-.X-.X-.X-.XX.X-",
                "f": "-...............",
            },
            ".*32 a b c d e b c d e b c d e b c d e b c d e b c d e b c d e b c d e b c d "
            "e b c d e b c d e b c d e b c d e b c d e b c d e b c d e b c d e b c d e b "
            "c d e b c d f .*7 a b c d e b c d e b c d e b c d e b c d e b c d e b c d e "
            "b c d e b c d e b c d e b c d e b c d f .*7",
        ),
        Voice(
            "tom",
            "drums",
            {
                "a": "........x.x..X.x",
            },
            ".*39 a .*7 a .*7 a .*7 a .*23 a .*7 a .*31 a .*7 a .*40",
        ),
        Voice(
            "ohh",
            "hats",
            {
                "a": "..x...x...x...x.",
            },
            ".*48 a*16 .*16 a*32 .*8 a*32 .*24",
        ),
        Voice(
            "tamb",
            "hats",
            {
                "a": "X---------------",
                "b": "----------------",
            },
            ".*48 a b*3 a b*3 a b*3 a b*3 .*16 a b*3 a b*3 a b*3 a b*3 a b*3 a b*3 a b*3 "
            "a b*3 .*8 a b*3 a b*3 a b*3 a b*3 a b*3 a b*3 a b*3 a b*3 .*24",
        ),
        Voice(
            "strings",
            "strings",
            {
                "a": "X---------------",
                "b": "----------------",
                "c": "---------------.",
            },
            ".*48 a b*2 c a b*2 c a b*2 c a b*2 c a b*2 c a b*2 c a b*2 c a b*2 c a b*2 c "
            "a b*2 c a b*2 c a b*2 c a b*2 c a b*2 c a b*2 c a b*2 c .*24 a b*2 c a b*2 c "
            "a b*2 c a b*2 c a b*2 c a b*2 c a b*2 c a b*2 c .*8",
        ),
        Voice(
            "bell",
            "mallets",
            {
                "a": "X.x.xx.x.x.x",
            },
            ".*64 a*16 .*96",
        ),
        Voice(
            "violin",
            "strings",
            {
                "a": "X-----X---------",
                "b": "X---------X-----",
                "c": "X--------------.",
            },
            ".*64 a b a c a b a c a b a c a b a c .*56 a b a c a b a c a b a c a b a c "
            ".*24",
        ),
        Voice(
            "keys",
            "keys",
            {
                "a": "..X..x.....x....",
                "b": "..x..X..x.....x.",
            },
            ".*80 a b a b a b a b a b a b a b a b a b a b a b a b a b a b a b a b a b a b "
            "a b a b .*16 a b a b a b a b a b a b a b a b .*24",
        ),
        Voice(
            "sax",
            "winds",
            {
                "a": ".............X--",
                "b": "----------------",
                "c": "-------------X--",
                "d": "-------------...",
            },
            ".*97 a b c b d .*3 a b c b d .*27 a b c b d .*3 a b c b d .*26",
        ),
        Voice(
            "break",
            "drums",
            {
                "a": "x-x-x-x-x-x-x-x-",
            },
            ".*96 a*56 .*24",
        ),
        Voice(
            "ride",
            "hats",
            {
                "a": "x...X.x.x...X.x.",
            },
            ".*120 a*32 .*24",
        ),
        Voice(
            "hey",
            "voices",
            {
                "a": "..............X-",
                "b": "----------------",
                "c": "------X-----X---",
                "d": "------------..X-",
            },
            ".*121 a b c b d b c b d b c b d b c .*40",
        ),
    ),
)
