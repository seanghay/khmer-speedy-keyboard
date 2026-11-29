"""Make macOS keyboard files from layouts/*.json.

    python scripts/keylayout.py   ->  macos/*.keylayout
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

LAYOUTS = [("speedy", "Khmer Speedy Keyboard", -24711), ("nida-plus", "Khmer Speedy NiDA+", -24712)]

# macOS key codes for a US keyboard.
CODES = {"a": 0, "s": 1, "d": 2, "f": 3, "h": 4, "g": 5, "z": 6, "x": 7, "c": 8, "v": 9, "b": 11,
         "q": 12, "w": 13, "e": 14, "r": 15, "y": 16, "t": 17, "1": 18, "2": 19, "3": 20, "4": 21,
         "6": 22, "5": 23, "=": 24, "9": 25, "7": 26, "-": 27, "8": 28, "0": 29, "]": 30, "o": 31,
         "u": 32, "[": 33, "i": 34, "p": 35, "l": 37, "j": 38, "'": 39, "k": 40, ";": 41, "\\": 42,
         ",": 43, "/": 44, "n": 45, "m": 46, ".": 47, "`": 50}
# Keys that do the same thing in every layer.
FIXED = {36: "\r", 48: "\t", 49: " ", 51: "\b", 53: "\x1b", 76: "\x03", 115: "\x01", 116: "\x0b",
         117: "\x7f", 119: "\x04", 121: "\x0c", 123: "\x1c", 124: "\x1d", 125: "\x1f", 126: "\x1e"}
# NiDA's number row and punctuation, which the NiDA+ layout file leaves out.
NIDA_EXTRA = {"base": {"`": "«"}, "shift": {"`": "»", "1": "!", "3": '"', "5": "%", "9": "(", "0": ")", "=": "="}}


def esc(text):
    return "".join(f"&#x{ord(c):04X};" for c in text)


def keymap(index, chars):
    rows = [f'      <key code="{CODES[k]}" output="{esc(c)}"/>' for k, c in chars.items() if c]
    rows += [f'      <key code="{code}" output="{esc(c)}"/>' for code, c in FIXED.items()]
    return f'    <keyMap index="{index}">\n' + "\n".join(rows) + "\n    </keyMap>"


def build(layout, name, kid, extra=None):
    layers = {}
    for layer in ("base", "shift", "option"):
        layers[layer] = {k: v.get(layer, "") for k, v in layout.items()}
        for k, c in (extra or {}).get(layer, {}).items():
            if not layers[layer].get(k):
                layers[layer][k] = c
    qwerty = {k: k for k in CODES}
    maps = [keymap(0, layers["base"]), keymap(1, layers["shift"]), keymap(2, layers["option"]),
            keymap(3, layers["option"]), keymap(4, qwerty)]
    longest = max(len(c) for layer in layers.values() for c in layer.values())
    return f"""<?xml version="1.1" encoding="UTF-8"?>
<!DOCTYPE keyboard SYSTEM "file://localhost/System/Library/DTDs/KeyboardLayout.dtd">
<keyboard group="126" id="{kid}" name="{name}" maxout="{longest}">
  <layouts>
    <layout first="0" last="255" mapSet="ANSI" modifiers="Modifiers"/>
  </layouts>
  <modifierMap id="Modifiers" defaultIndex="0">
    <keyMapSelect mapIndex="0"><modifier keys="caps?"/></keyMapSelect>
    <keyMapSelect mapIndex="1"><modifier keys="anyShift caps?"/></keyMapSelect>
    <keyMapSelect mapIndex="2"><modifier keys="anyOption caps?"/></keyMapSelect>
    <keyMapSelect mapIndex="3"><modifier keys="anyShift anyOption caps?"/></keyMapSelect>
    <keyMapSelect mapIndex="4"><modifier keys="command anyShift? anyOption? caps?"/><modifier keys="anyControl anyShift? anyOption? command? caps?"/></keyMapSelect>
  </modifierMap>
  <keyMapSet id="ANSI">
{chr(10).join(maps)}
  </keyMapSet>
</keyboard>
"""


if __name__ == "__main__":
    for file, name, kid in LAYOUTS:
        with open(os.path.join(ROOT, "layouts", f"{file}.json")) as f:
            layout = json.load(f)
        extra = NIDA_EXTRA if file == "nida-plus" else None
        with open(os.path.join(ROOT, "macos", f"{name}.keylayout"), "w") as f:
            f.write(build(layout, name, kid, extra))
        print("wrote", f"macos/{name}.keylayout")
