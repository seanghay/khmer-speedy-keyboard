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

## How it was made

1. **Count.** Every character and every pair of characters in 2.65 billion characters of Khmer text was counted. Coeng ្ is the most common character (8.8%), then ា (8.4%).
2. **Score.** A layout gets a score for how much effort the whole text takes to type on it:
   - Each key has a cost. The home row under the index fingers is cheapest (1.0), and the far corners cost the most (up to 5.5).
   - Shift adds 3. Option adds 5.
   - Typing two keys in a row with the same finger adds 3, more if the finger jumps rows.
   - Two keys with the same hand add 0.5. Switching hands adds nothing.
3. **Search.** Start from a random layout. Swap two characters and score it again. Keep the swap if the score goes down. Early on, also keep some swaps that make it worse, so the search doesn't get stuck. Accept fewer of those over time. This is called simulated annealing. Each run makes 400,000 swaps, and 14 runs were made. The best one won.
4. **Tidy.** The six rarest letters moved to Option, and the free Shift keys got common punctuation.

**NiDA+** uses the same score, but starts from NiDA and may only swap whole keys, with at most 8 keys moved.

The key costs are reasonable guesses, not measured on real Khmer typists.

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
