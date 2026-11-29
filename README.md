# Khmer Speedy Keyboard

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/speedy-dark.png">
  <img alt="Khmer Speedy Keyboard layout" src="images/speedy-light.png">
</picture>

Yet another controversial keyboard layout for Khmer.

It was built from 2.65 billion characters of Khmer text. Common characters go on easy keys, and Shift is kept for rare ones.

|                        | NiDA  | NiDA+    | [Khmerism](https://mcdurdin.github.io/keymanweb-hello-world/) | Speedy   |
| ---------------------- | ----- | -------- | -------- | -------- |
| Effort                 | –     | 15% less | 20% less | 33% less |
| Keystrokes using Shift | 21.5% | 21.5%    | 7.7%     | 7.3%     |
| Home row               | 44.5% | 51.2%    | 38.4%    | 56.0%    |
| Same finger twice      | 13.4% | 6.6%     | 5.0%     | 1.9%     |

- **Speedy**: the full layout. Vowels and coeng sit under the left hand and consonants under the right.
- **NiDA+**: NiDA with 8 keys moved, for people who don't want to relearn everything.
- **Khmerism**: another layout by Lyheng, shown for comparison. It also uses little Shift, but puts common letters on the number row.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/nida-plus-dark.png">
  <img alt="NiDA+ layout" src="images/nida-plus-light.png">
</picture>

Open `index.html` to see the layouts and try typing.

## Install on macOS

1. Copy the files in `macos/` to `~/Library/Keyboard Layouts/`.
2. Log out and back in.
3. Go to System Settings → Keyboard → Input Sources, click +, and find **Khmer Speedy Keyboard** or **Khmer Speedy NiDA+**. They may be listed under Others.

Hold Shift for the second layer. Option is used only for six very rare letters: ឮ ឪ ឭ ៘ ឫ ឦ.

## Install on Windows

1. Install [Microsoft Keyboard Layout Creator 1.4](https://www.microsoft.com/en-us/download/details.aspx?id=102134).
2. Open a file from `windows/` in it.
3. Choose Project → Build DLL and Setup Package.
4. Run the `setup.exe` it makes.
5. Go to Settings → Time & language → Language & region → Khmer → Language options, and add the keyboard.

Hold Shift for the second layer. AltGr is used only for the six rare letters.

## Files

- `layouts/` — the layouts as JSON (`others/` holds layouts by other people)
- `images/` — the pictures in this README
- `macos/` — macOS keyboard files
- `windows/` — Windows keyboard files
- `data/counts.npz` — how often each character and character pair appears
- `scripts/count.py` — counts characters in a text file
- `scripts/model.py` — scores how hard a layout is to type
- `scripts/optimize.py` — finds the Speedy layout
- `scripts/nida_plus.py` — finds the NiDA+ layout
- `scripts/keylayout.py` — makes the macOS files
- `scripts/klc.py` — makes the Windows files
- `scripts/compare.py` — prints the comparison table

## Rebuild

```sh
pip install numpy
python scripts/count.py train.txt data/counts.npz   # optional, counts are included
python scripts/optimize.py
python scripts/nida_plus.py
python scripts/keylayout.py
python scripts/klc.py
python scripts/compare.py
```

## How it works

Each key has an effort score: home-row keys are easiest, and Shift adds extra. Typing two characters in a row with the same finger costs extra, and switching hands costs nothing. The search starts from a random layout and keeps swapping characters, keeping swaps that lower the total effort for the whole text.

The effort scores are educated guesses, not measured on real Khmer typists.
