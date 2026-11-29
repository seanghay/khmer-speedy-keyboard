"""Find the Khmer Speedy layout.

Start from a random layout, swap characters, keep swaps that make typing easier
(and, early on, a few that don't, to avoid getting stuck). Repeat 400,000 times,
14 times over, and keep the best.

    python scripts/optimize.py   ->  layouts/speedy.json
"""
import json
import os
from multiprocessing import Pool

import numpy as np

from model import CHARS, LETTERS, NIDA_POS, ROOT, SLOTS, TEXT, FREQ, cost, slot, stats, to_json

N_LETTERS = len(LETTERS)

# Letters this rare go to Option, so Shift has room for punctuation.
RARE = 0.0001
# Punctuation on the Shift slots left over.
PUNCT = {"`": "/", "-": "-", "=": "%", "y": ",", "[": "(", "]": ")", "\\": ":", "/": "?",
         ".": ".", "'": '"', "q": "!", "p": "*", "u": "&", "b": "+"}


def search(args):
    seed, digit_layer = args
    digit_slots = [slot(str(i), digit_layer) for i in range(10)]  # digits stay in order on the number row
    free = np.array([i for i, s in enumerate(SLOTS) if s[2] < 2 and i not in digit_slots])
    rng = np.random.default_rng(seed)
    perm = rng.permutation(len(free))

    def positions(p):
        return np.concatenate([free[p[:N_LETTERS]], digit_slots])

    cur = cost(positions(perm))
    best, best_perm = cur, perm.copy()
    steps, t0, t1 = 400000, 0.05, 1e-5
    for step in range(steps):
        t = t0 * (t1 / t0) ** (step / steps)
        i, j = rng.integers(N_LETTERS), rng.integers(len(free))
        if i == j:
            continue
        perm[i], perm[j] = perm[j], perm[i]
        c = cost(positions(perm))
        if c < cur or rng.random() < np.exp((cur - c) / t):
            cur = c
            if c < best:
                best, best_perm = c, perm.copy()
        else:
            perm[i], perm[j] = perm[j], perm[i]
    return best, positions(best_perm).tolist()


if __name__ == "__main__":
    with Pool(14) as p:
        results = p.map(search, [(s, d) for d in (0, 1) for s in range(7)])
    best_cost, pos = min(results, key=lambda r: r[0])

    layout = {}
    for i, p in enumerate(pos):
        k, _, layer, _, _ = SLOTS[p]
        if layer == 1 and FREQ[i] < RARE:
            layer = 2
            pos[i] = slot(k, 2)
        layout.setdefault(k, {})[layer] = TEXT[i]
    for k, c in PUNCT.items():
        assert 1 not in layout.get(k, {}), k
        layout.setdefault(k, {})[1] = c

    s, n = stats(pos), stats(NIDA_POS)
    print(f"effort {s['cost']:.3f} vs NiDA {n['cost']:.3f} ({1 - s['cost'] / n['cost']:.0%} less)")
    print(f"shift {s['shift']:.1%} vs {n['shift']:.1%}, same finger {s['same_finger']:.1%} vs {n['same_finger']:.1%}")
    with open(os.path.join(ROOT, "layouts", "speedy.json"), "w") as f:
        json.dump(to_json(layout), f, ensure_ascii=False, indent=1)
