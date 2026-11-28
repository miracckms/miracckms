"""Pixel art for the profile cards, as text grids. Colours are mapped per sprite in pixel.sprite()."""

HERO_COLORS = {"Y": "yellow", "O": "orange", "K": "ink", "E": "cyan", "P": "slate", "S": "white", "N": "navy"}

HEAD = [
    "....YYYYYY....",
    "...YYYYYYYY...",
    "..YYYYYYYYYY..",
    "..YYYKKKKKKK..",
    "..YYKKEKKKEK..",
    "..YYKKEKKKEK..",
    "..OYYKKKKKKK..",
    "..OOYYYYYYYY..",
    "...OOOYYYYY...",
]
HEAD_BLINK = HEAD[:4] + ["..YYKKKKKKKK..", "..YYKKEKKKEK.."] + HEAD[6:]

HERO = {
    "idle": HEAD + [
        "...OYYYYYYY...",
        "..YOYYYYYYOY..",
        "..Y.OYYYYY.Y..",
        "....OPPPPP....",
        "....PP..PP....",
        "....PP..PP....",
        "....SSS.SSS...",
    ],
    "blink": HEAD_BLINK + [
        "...OYYYYYYY...",
        "..YOYYYYYYOY..",
        "..Y.OYYYYY.Y..",
        "....OPPPPP....",
        "....PP..PP....",
        "....PP..PP....",
        "....SSS.SSS...",
    ],
    "run1": HEAD + [
        "...OYYYYYYY...",
        ".YYOYYYYYYOYY.",
        "....OYYYYY..Y.",
        "....OPPPPP....",
        "...PPP..PPP...",
        "..PP......PP..",
        "..SS......SSS.",
    ],
    "run2": [".............."] + HEAD + [
        "...OYYYYYYY...",
        "...YOYYYYOY...",
        "....YPPPPY....",
        "....PPPPP.....",
        ".....PPSSS....",
        ".....SSS......",
    ],
    "jump": HEAD + [
        ".Y.OYYYYYYY.Y.",
        ".YYOYYYYYYOYY.",
        "....OYYYYY....",
        "...PPPPPPPP...",
        "..PP.....PPS..",
        "..SS......SS..",
        "..............",
    ],
    "wave": HEAD + [
        "...OYYYYYYY.Y.",
        "..YOYYYYYYOYY.",
        "..Y.OYYYYY....",
        "....OPPPPP....",
        "....PP..PP....",
        "....PP..PP....",
        "....SSS.SSS...",
    ],
    "wave2": HEAD + [
        "...OYYYYYYY..Y",
        "..YOYYYYYYOYY.",
        "..Y.OYYYYY....",
        "....OPPPPP....",
        "....PP..PP....",
        "....PP..PP....",
        "....SSS.SSS...",
    ],
    # seated side on, laptop on the knees (G shell, C screen glow)
    "sit1": HEAD + [
        "...OYYYYYYY..CG",
        "...OYYYYYYYY.CG",
        "...OYYYYYY.YGGG",
        "...OPPPPPPPPP..",
        "..........PPP..",
        "..........PP...",
        "..........SSS..",
    ],
    "sit2": HEAD + [
        "...OYYYYYYY..CG",
        "...OYYYYYYY..CG",
        "...OYYYYYYYYGGG",
        "...OPPPPPPPPP..",
        "..........PPP..",
        "..........PP...",
        "..........SSS..",
    ],
    "sleep": [".............."] + HEAD[:4] + ["..YYKKKKKKKK..", "..YYKKEEKEEK.."] + HEAD[6:] + [
        "...OYYYYYYYYY.",
        "...OYYYYYYYY..",
        "...OPPPPPPPP..",
        "..........PP..",
        "..........PP..",
        "..........SSS.",
    ],
}

BUG_COLORS = {"R": "red", "K": "ink", "W": "white", "D": "plum"}
BUG = {
    "a": [
        "..K....K..",
        "...K..K...",
        "..RRRRRR..",
        ".RRWKRWKR.",
        ".RRRRRRRR.",
        ".DRRRRRRD.",
        "K.K.KK.K.K",
    ],
    "b": [
        ".K......K.",
        "..K....K..",
        "..RRRRRR..",
        ".RRWKRWKR.",
        ".RRRRRRRR.",
        ".DRRRRRRD.",
        ".K.K..K.K.",
    ],
}

TOKEN_COLORS = {"Y": "yellow", "O": "orange", "W": "white"}
TOKEN = {
    "a": [
        "..YYYY..",
        ".YWWYYO.",
        "YWYYYYYO",
        "YWYYYYYO",
        "YYYYYYYO",
        "YYYYYYOO",
        ".YYYYOO.",
        "..OOOO..",
    ],
    "b": [
        "...YY...",
        "..YWYO..",
        "..YWYO..",
        "..YYYO..",
        "..YYYO..",
        "..YYYO..",
        "..YYOO..",
        "...OO...",
    ],
}

CLOUD_COLORS = {"W": "white", "S": "silver"}
CLOUD = [
    "......WWWW........",
    "....WWWWWWW..WW...",
    "..WWWWWWWWWWWWWW..",
    ".WWWWWWWWWWWWWWWW.",
    "WWWWWWWWWWWWWWWWWW",
    ".SSWWWWWWWWWWWSSS.",
]
CLOUD_SMALL = [
    "...WWW....",
    ".WWWWWWW..",
    "WWWWWWWWWW",
    ".SSWWWWSS.",
]

MUG_COLORS = {"W": "white", "S": "silver", "B": "plum", "C": "orange", "K": "ink"}
MUG = [
    ".WWWWWWW...",
    "WBBBBBBBW..",
    "WWWWWWWWWWW",
    "WWWWWWWW..W",
    "WWWWWWWW..W",
    "SWWWWWWWWW.",
    "SWWWWWWW...",
    ".SSSSSS....",
]
# ince belli glass on a saucer
TEA_COLORS = {"G": "white", "T": "red", "H": "orange", "S": "silver", "L": "cyan"}
TEA = [
    ".GTTTTG.",
    ".GTHTTG.",
    ".GTHTTG.",
    "..GTTG..",
    "..GTTG..",
    ".GTTTTG.",
    ".GTTTTG.",
    "..GGGG..",
    "SSSSSSSS",
]
STEAM = {
    "a": ["..S..", ".S...", "..S..", "...S."],
    "b": [".S...", "..S..", "...S.", "..S.."],
}

HEART = ["RR.RR", "RWRRR", "RRRRR", ".RRR.", "..R.."]
SPARK = ["..W..", "..W..", "WWYWW", "..W..", "..W.."]
SPARK_SMALL = [".W.", "WYW", ".W."]

ICONS = {
    # hourglass
    "years": (["KKKKKKKK", ".KYYYYK.", "..KYYK..", "...KK...", "..K..K..", ".K.YY.K.", "KKKKKKKK"],
              {"K": "white", "Y": "yellow"}),
    # three heads
    "party": ([".CC..YY..LL.", ".CC..YY..LL.", "CCCCYYYYLLLL", "CCCCYYYYLLLL"],
              {"C": "cyan", "Y": "yellow", "L": "lime"}),
    # backpack
    "items": (["..KKKK..", ".KOOOOK.", "KOOOOOOK", "KOYYYYOK", "KOYOOYOK", "KOOOOOOK", ".KKKKKK."],
              {"K": "white", "O": "orange", "Y": "yellow"}),
    # globe
    "worlds": (["..BBBB..", ".BGGBBB.", "BGGGBBGB", "BBGBBGGB", "BBBBGGGB", ".BBBBGB.", "..BBBB.."],
               {"B": "sky", "G": "lime"}),
}

LAPTOP_COLORS = {"S": "silver", "K": "ink", "C": "cyan", "G": "gray", "L": "lime"}
LAPTOP = [
    "SSSSSSSSS..",
    "SKKKKKKKS..",
    "SKCCKLLKS..",
    "SKKKKKKKS..",
    "SKLLLKCKS..",
    "SKKKKKKKS..",
    "SSSSSSSSS..",
    "GGGGGGGGGGG",
]

FLAG_POLE = ["K"] * 22

FLAME_COLORS = {"O": "orange", "Y": "yellow", "W": "white", "R": "red"}
FLAME = {
    "a": ["..O...", ".OO...", ".OYO..", "OYYOR.", "OYWYO.", ".OYYO."],
    "b": ["...O..", "..OO..", ".OYO..", ".OYYO.", "OYWYOR", ".OYYO."],
}
