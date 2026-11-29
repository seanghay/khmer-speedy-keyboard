"""Count characters and character pairs in a Khmer text file.

    python scripts/count.py train.txt data/counts.npz
"""
import os
import sys
from multiprocessing import Pool

import numpy as np

# Index map: Khmer block U+1780-17FF -> 0..127, Khmer symbols U+19E0-19FF -> 128..159,
# 160 space, 161 zero-width space, 162 newline, 163 ASCII digit, 164 Latin letter, 165 other.
N = 166
LUT = np.full(0x10000, 165, dtype=np.int32)
LUT[0x1780:0x1800] = np.arange(128)
LUT[0x19E0:0x1A00] = 128 + np.arange(32)
LUT[0x20], LUT[0x200B], LUT[0x0A] = 160, 161, 162
LUT[0x30:0x3A] = 163
LUT[0x41:0x5B] = 164
LUT[0x61:0x7B] = 164
CHUNK = 64 << 20


def count(args):
    path, start, end = args
    uni = np.zeros(N, np.int64)
    bi = np.zeros(N * N, np.int64)
    asc = np.zeros(128, np.int64)
    with open(path, "rb") as f:
        f.seek(start)
        if start:
            f.readline()
        pos = f.tell()
        while pos < end:
            buf = f.read(CHUNK)
            if not buf:
                break
            nl = buf.rfind(b"\n")
            if nl >= 0 and len(buf) == CHUNK:
                f.seek(pos + nl + 1)
                buf = buf[: nl + 1]
            pos = f.tell()
            cp = np.frombuffer(buf.decode("utf-8", "ignore").encode("utf-32-le"), dtype=np.uint32)
            cp = cp[cp < 0x10000]
            asc += np.bincount(cp[cp < 128], minlength=128)
            idx = LUT[cp]
            uni += np.bincount(idx, minlength=N)
            bi += np.bincount(idx[:-1] * N + idx[1:], minlength=N * N)
    return uni, bi, asc


if __name__ == "__main__":
    path, out = sys.argv[1], sys.argv[2]
    size = os.path.getsize(path)
    parts = 56
    jobs = [(path, i * size // parts, (i + 1) * size // parts) for i in range(parts)]
    uni = np.zeros(N, np.int64)
    bi = np.zeros(N * N, np.int64)
    asc = np.zeros(128, np.int64)
    with Pool() as p:
        for u, b, a in p.imap_unordered(count, jobs):
            uni += u
            bi += b
            asc += a
    np.savez(out, uni=uni, bi=bi.reshape(N, N), asc=asc)
    print("characters:", uni.sum())
