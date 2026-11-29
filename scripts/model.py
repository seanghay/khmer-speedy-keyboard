"""How hard a layout is to type, based on character counts."""
import os

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_d = np.load(os.path.join(ROOT, "data", "counts.npz"))
U, B = _d["uni"], _d["bi"]

ROWS = [list("`1234567890-="), list("qwertyuiop[]\\"), list("asdfghjkl;'"), list("zxcvbnm,./")]
ROW_NAMES = [-1, 0, 1, 2]  # number, top, home, bottom

# Effort for each key. Home row index finger = 1.0.
EFFORT = [
    [4.5, 4.0, 3.6, 3.4, 3.4, 3.8, 4.0, 3.4, 3.2, 3.4, 3.8, 4.2, 4.8],
    [4.0, 2.5, 2.1, 2.3, 2.6, 3.4, 2.2, 2.0, 2.3, 2.7, 3.7, 4.5, 5.5],
    [1.6, 1.3, 1.1, 1.0, 1.9, 1.9, 1.0, 1.1, 1.3, 1.6, 3.0],
    [2.9, 2.6, 2.3, 1.6, 3.0, 2.0, 1.6, 2.3, 2.6, 3.2],
]
# Fingers: 0-3 left pinky to left index, 4-7 right index to right pinky.
FINGER = [
    [0, 0, 1, 2, 3, 3, 4, 4, 5, 6, 7, 7, 7],
    [0, 1, 2, 3, 3, 4, 4, 5, 6, 7, 7, 7, 7],
    [0, 1, 2, 3, 3, 4, 4, 5, 6, 7, 7],
    [0, 1, 2, 3, 3, 4, 4, 5, 6, 7],
]
SHIFT = 3.0   # extra effort for Shift
OPTION = 5.0  # extra effort for Option / AltGr

# Every place a character can go: (key, row, layer, effort, finger). Layer 0 base, 1 shift, 2 option.
SLOTS = []
for layer, extra in ((0, 0), (1, SHIFT), (2, OPTION)):
    for r, row in enumerate(ROWS):
        for c, k in enumerate(row):
            SLOTS.append((k, ROW_NAMES[r], layer, EFFORT[r][c] + extra, FINGER[r][c]))


def slot(key, layer):
    return next(i for i, s in enumerate(SLOTS) if s[0] == key and s[2] == layer)


def pair_cost(a, b):
    ka, ra, _, _, fa = a
    kb, rb, _, _, fb = b
    if ka == kb:
        return 0.0
    if fa == fb:  # same finger, different key: slowest
        return 3.0 * (1 + 0.5 * abs(ra - rb))
    if (fa >= 4) == (fb >= 4):  # same hand
        return 0.5 + (1.0 if abs(ra - rb) >= 2 else 0.0)
    return 0.0  # other hand


PAIR = np.array([[pair_cost(a, b) for b in SLOTS] for a in SLOTS])
EFF = np.array([s[3] for s in SLOTS])

# Characters to place: Khmer letters, vowels and signs seen at least 10,000 times, then the 10 digits.
DIGITS = [0x17E0 - 0x1780 + i for i in range(10)]
LETTERS = sorted((i for i in range(128) if U[i] >= 10000 and i not in DIGITS), key=lambda i: -U[i])
CHARS = LETTERS + DIGITS
_ci = np.array(CHARS)
FREQ = U[_ci].astype(float)
PAIRS = B[np.ix_(_ci, _ci)].astype(float)
_total = FREQ.sum()
FREQ /= _total
PAIRS /= _total
TEXT = [chr(0x1780 + i) for i in CHARS]


def cost(pos):
    """Average effort per character. pos[i] = slot index of CHARS[i]."""
    return FREQ @ EFF[pos] + (PAIRS * PAIR[np.ix_(pos, pos)]).sum()


def stats(pos):
    pos = np.array(pos)
    layer = np.array([SLOTS[p][2] for p in pos])
    row = np.array([SLOTS[p][1] for p in pos])
    fing = np.array([SLOTS[p][4] for p in pos])
    key = [SLOTS[p][0] for p in pos]
    same = other = 0.0
    n = len(pos)
    for a in range(n):
        for b in range(n):
            if PAIRS[a, b] == 0 or key[a] == key[b]:
                continue
            if fing[a] == fing[b]:
                same += PAIRS[a, b]
            elif (fing[a] >= 4) != (fing[b] >= 4):
                other += PAIRS[a, b]
    return dict(
        cost=float(cost(pos)),
        home_row=float(FREQ[row == 1].sum()),
        shift=float(FREQ[layer == 1].sum()),
        option=float(FREQ[layer == 2].sum()),
        same_finger=float(same / PAIRS.sum()),
        switch_hands=float(other / PAIRS.sum()),
    )


# The standard NiDA layout. Keys that type two characters are listed separately.
NIDA = {
    0: dict(zip("qwertyuiop[]\\", "ឆឹេរតយុិោផៀឪឮ")) | dict(zip("asdfghjkl;'", "ាសដថងហ្កលើ់"))
    | dict(zip("zxcvbnm./", "ឋខចវបនម។៊")) | {"-": "ឥ", "=": "ឲ"} | {str(i): chr(0x17E0 + i) for i in range(10)},
    1: dict(zip("qwertyuiop[]\\", "ឈឺែឬទួូីៅភឿឧឭ")) | dict(zip("sdfghjkl;'", "ៃឌធអះញគឡៈ៉"))
    | dict(zip("zxcbnm.", "ឍឃជពណំ៕")) | {"2": "ៗ", "4": "៛", "6": "៍", "7": "័", "8": "៏", "-": "៌"},
    2: {"e": "ឯ", "o": "ឱ", ";": "៖", "r": "ឫ", "p": "ឰ", "]": "ឳ", "'": "៘", "y": "ឦ", "t": "ឨ", "[": "ឩ", "q": "ៜ", "w": "៝"},
}
NIDA_PAIRS = {(",", 0): "ុំ", (",", 1): "ុះ", ("a", 1): "ាំ", ("v", 1): "េះ"}
_where = {c: slot(k, l) for l, m in NIDA.items() for k, c in m.items()}
NIDA_POS = [_where.get(c, slot("=", 2)) for c in TEXT]

LAYER_NAMES = ["base", "shift", "option"]


def to_json(layout):
    """{key: {layer: char}} -> ordered {key: {"base":..,"shift":..,"option":..}}"""
    out = {}
    for row in ROWS:
        for k in row:
            if k in layout:
                out[k] = {LAYER_NAMES[l]: layout[k][l] for l in sorted(layout[k])}
    return out
