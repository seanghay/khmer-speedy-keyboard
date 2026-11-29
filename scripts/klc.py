"""Make Windows keyboard files from layouts/*.json.

Open them in Microsoft Keyboard Layout Creator to build an installer.

    python scripts/klc.py   ->  windows/*.klc
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

LAYOUTS = [("speedy", "KHSPEED", "Khmer Speedy Keyboard"), ("nida-plus", "KHNIDAP", "Khmer Speedy NiDA+")]

# Scan code and virtual key for each key on a US keyboard.
KEYS = [("`", "29", "OEM_3"), ("1", "02", "1"), ("2", "03", "2"), ("3", "04", "3"), ("4", "05", "4"),
        ("5", "06", "5"), ("6", "07", "6"), ("7", "08", "7"), ("8", "09", "8"), ("9", "0a", "9"),
        ("0", "0b", "0"), ("-", "0c", "OEM_MINUS"), ("=", "0d", "OEM_PLUS"),
        ("q", "10", "Q"), ("w", "11", "W"), ("e", "12", "E"), ("r", "13", "R"), ("t", "14", "T"),
        ("y", "15", "Y"), ("u", "16", "U"), ("i", "17", "I"), ("o", "18", "O"), ("p", "19", "P"),
        ("[", "1a", "OEM_4"), ("]", "1b", "OEM_6"),
        ("a", "1e", "A"), ("s", "1f", "S"), ("d", "20", "D"), ("f", "21", "F"), ("g", "22", "G"),
        ("h", "23", "H"), ("j", "24", "J"), ("k", "25", "K"), ("l", "26", "L"), (";", "27", "OEM_1"),
        ("'", "28", "OEM_7"), ("\\", "2b", "OEM_5"),
        ("z", "2c", "Z"), ("x", "2d", "X"), ("c", "2e", "C"), ("v", "2f", "V"), ("b", "30", "B"),
        ("n", "31", "N"), ("m", "32", "M"), (",", "33", "OEM_COMMA"), (".", "34", "OEM_PERIOD"),
        ("/", "35", "OEM_2")]
# NiDA's number row and punctuation, which the NiDA+ layout file leaves out.
NIDA_EXTRA = {"base": {"`": "«"}, "shift": {"`": "»", "1": "!", "3": '"', "5": "%", "9": "(", "0": ")", "=": "="}}

KEYNAME = """KEYNAME

01\tEsc
0e\tBackspace
0f\tTab
1c\tEnter
1d\tCtrl
2a\tShift
36\t"Right Shift"
37\t"Num *"
38\tAlt
39\tSpace
3a\t"Caps Lock"
3b\tF1
3c\tF2
3d\tF3
3e\tF4
3f\tF5
40\tF6
41\tF7
42\tF8
43\tF9
44\tF10
45\tPause
46\t"Scroll Lock"
47\t"Num 7"
48\t"Num 8"
49\t"Num 9"
4a\t"Num -"
4b\t"Num 4"
4c\t"Num 5"
4d\t"Num 6"
4e\t"Num +"
4f\t"Num 1"
50\t"Num 2"
51\t"Num 3"
52\t"Num 0"
53\t"Num Del"
54\t"Sys Req"
57\tF11
58\tF12

KEYNAME_EXT

1c\t"Num Enter"
1d\t"Right Ctrl"
35\t"Num /"
37\t"Prnt Scrn"
38\t"Right Alt"
45\t"Num Lock"
46\tBreak
47\tHome
48\tUp
49\t"Page Up"
4b\tLeft
4d\tRight
4f\tEnd
50\tDown
51\t"Page Down"
52\tInsert
53\tDelete
54\t<00>
56\tHelp
5b\t"Left Windows"
5c\t"Right Windows"
5d\tApplication
"""


def build(layout, kbd, name, extra=None):
    ligatures = []
    rows = []
    for key, sc, vk in KEYS:
        chars = dict(layout.get(key, {}))
        for layer, m in (extra or {}).items():
            if key in m and not chars.get(layer):
                chars[layer] = m[key]
        cells = []
        for col, layer in enumerate(("base", "shift", "option")):
            c = chars.get(layer, "")
            if not c:
                cells.append("-1")
            elif len(c) == 1:
                cells.append(f"{ord(c):04x}")
            else:
                cells.append("%%")
                codes = "\t".join(f"{ord(x):04x}" for x in c)
                for mod in ([col] if col < 2 else [2, 3]):
                    ligatures.append(f"{vk}\t{mod}\t{codes}")
        # Columns: base, shift, AltGr (Ctrl+Alt), Shift+AltGr (same as AltGr).
        rows.append(f"{sc}\t{vk}\t\t0\t{cells[0]}\t{cells[1]}\t{cells[2]}\t{cells[2]}")
    rows.append("39\tSPACE\t\t0\t0020\t0020\t0020\t0020")
    rows.append("56\tOEM_102\t\t0\t-1\t-1\t-1\t-1")
    rows.append("53\tDECIMAL\t\t0\t002e\t002e\t-1\t-1")
    lig = ""
    if ligatures:
        lig = "LIGATURE\n\n//VK_\tMod#\tChar0\tChar1\n//----\t----\t----\t----\n" + "\n".join(ligatures) + "\n\n"
    return f"""KBD\t{kbd}\t"{name}"

COPYRIGHT\t"(c) Seanghay Yath"

COMPANY\t"Seanghay Yath"

LOCALENAME\t"km-KH"

LOCALEID\t"00000453"

VERSION\t1.0

SHIFTSTATE

0\t//Column 4
1\t//Column 5 : Shft
6\t//Column 6 :       Ctrl Alt
7\t//Column 7 : Shft  Ctrl Alt

LAYOUT\t\t;an extra '@' at the end is a dead key

//SC\tVK_\t\tCap\t0\t1\t6\t7
//--\t----\t\t----\t----\t----\t----\t----

{chr(10).join(rows)}

{lig}{KEYNAME}
DESCRIPTIONS

0409\t{name}

LANGUAGENAMES

0409\tKhmer (Cambodia)

ENDKBD
"""


if __name__ == "__main__":
    os.makedirs(os.path.join(ROOT, "windows"), exist_ok=True)
    for file, kbd, name in LAYOUTS:
        with open(os.path.join(ROOT, "layouts", f"{file}.json")) as f:
            layout = json.load(f)
        text = build(layout, kbd, name, NIDA_EXTRA if file == "nida-plus" else None)
        path = os.path.join(ROOT, "windows", f"{name}.klc")
        with open(path, "w", encoding="utf-16", newline="\r\n") as f:
            f.write(text)
        print("wrote", f"windows/{name}.klc")
