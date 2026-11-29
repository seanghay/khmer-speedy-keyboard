"""Find NiDA+: NiDA with only a few keys moved.

Keys move whole (Base and Shift together), so pairs like ក/គ stay together.

    python scripts/nida_plus.py   ->  layouts/nida-plus.json
"""
import json
import os
from multiprocessing import Pool

import numpy as np

from model import NIDA, NIDA_PAIRS, NIDA_POS, ROOT, ROWS, TEXT, cost, slot, stats, to_json

KEYS_MOVED = 8
KEYS = [k for row in ROWS for k in row]
INDEX = {k: i for i, k in enumerate(KEYS)}
MOVABLE = np.array([INDEX[k] for k in KEYS if k not in "`1234567890"])

content = {k: {} for k in KEYS}
for layer, m in NIDA.items():
    for k, c in m.items():
        content[k][layer] = c
for (k, layer), c in NIDA_PAIRS.items():
    content[k][layer] = c
home = {c: (k, layer) for k in KEYS for layer, c in content[k].items()}

KEY_OF = np.array([INDEX[home[c][0]] if c in home else INDEX["="] for c in TEXT])
LAYER_OF = np.array([home[c][1] if c in home else 2 for c in TEXT])
SLOT_OF = np.array([[slot(k, l) for l in range(3)] for k in KEYS])


def positions(perm, flip):
    layer = np.where((LAYER_OF < 2) & (flip[KEY_OF] == 1), 1 - LAYER_OF, LAYER_OF)
    return SLOT_OF[perm[KEY_OF], layer]


def moved(perm, flip):
    return int(((perm != np.arange(len(KEYS))) | (flip == 1)).sum())


def search(args):
    budget, seed = args
    rng = np.random.default_rng(seed)
    perm, flip = np.arange(len(KEYS)), np.zeros(len(KEYS), int)
    cur = cost(positions(perm, flip))
    best = (cur, perm.copy(), flip.copy())
    steps, t0, t1 = 120000, 0.03, 1e-5
    for step in range(steps):
        t = t0 * (t1 / t0) ** (step / steps)
        p2, f2 = perm.copy(), flip.copy()
        if rng.random() < 0.8:  # swap two keys
            a, b = rng.choice(MOVABLE, 2, replace=False)
            ia, ib = np.where(p2 == a)[0][0], np.where(p2 == b)[0][0]
            p2[ia], p2[ib] = b, a
        else:  # swap a key's Base and Shift
            f2[rng.choice(MOVABLE)] ^= 1
        if moved(p2, f2) > budget:
            continue
        c = cost(positions(p2, f2))
        if c < cur or rng.random() < np.exp((cur - c) / t):
            perm, flip, cur = p2, f2, c
            if c < best[0]:
                best = (c, perm.copy(), flip.copy())
    return best


if __name__ == "__main__":
    with Pool(3) as p:
        results = p.map(search, [(KEYS_MOVED, s) for s in range(3)])
    best_cost, perm, flip = min(results, key=lambda r: r[0])

    layout = {}
    for i, k in enumerate(KEYS):
        dest = KEYS[perm[i]]
        for layer, c in content[k].items():
            layer = 1 - layer if layer < 2 and flip[i] else layer
            layout.setdefault(dest, {})[layer] = c
        if perm[i] != i:
            print(f"{content[k].get(0, '')} {content[k].get(1, '')}: {k} -> {dest}")

    s, n = stats(positions(perm, flip).tolist()), stats(NIDA_POS)
    print(f"effort {s['cost']:.3f} vs NiDA {n['cost']:.3f} ({1 - s['cost'] / n['cost']:.0%} less)")
    print(f"same finger {s['same_finger']:.1%} vs {n['same_finger']:.1%}")
    with open(os.path.join(ROOT, "layouts", "nida-plus.json"), "w") as f:
        json.dump(to_json(layout), f, ensure_ascii=False, indent=1)
