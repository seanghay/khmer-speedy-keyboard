"""Score layouts against each other.

    python scripts/compare.py
"""
import json
import os

from model import NIDA_POS, ROOT, ROWS, TEXT, slot, stats

LAYERS = {"base": 0, "shift": 1, "option": 2}
KEYS = {k for row in ROWS for k in row}


def positions(path):
    with open(os.path.join(ROOT, path)) as f:
        layout = json.load(f)
    where = {}
    for k, layers in layout.items():
        for layer, c in layers.items():
            if k in KEYS and layer in LAYERS:
                where.setdefault(c, slot(k, LAYERS[layer]))
    # Characters a layout doesn't have are scored as the hardest key.
    return [where.get(c, slot("=", 2)) for c in TEXT]


if __name__ == "__main__":
    rows = [("NiDA", NIDA_POS), ("NiDA+", positions("layouts/nida-plus.json")),
            ("Khmerism", positions("layouts/others/khmerism.json")), ("Speedy", positions("layouts/speedy.json"))]
    base = stats(NIDA_POS)["cost"]
    print(f"{'':10}{'effort':>10}{'shift':>8}{'home row':>10}{'same finger':>13}")
    for name, pos in rows:
        s = stats(pos)
        print(f"{name:10}{1 - s['cost'] / base:>9.0%} {s['shift']:>7.1%}{s['home_row']:>10.1%}{s['same_finger']:>13.1%}")
