"""Count the codes of one reader, or compare two readers of the same sample.

A code file has one line per interview: the sample number, then its codes.
Keep code files in the ignored raw/ folder, never in the repo.

Usage: python3 tally.py CODES [SECOND_READER_CODES]
"""

import math
import sys
from collections import Counter


def read(path):
    with open(path) as file:
        rows = [line.split() for line in file if line.strip()]
    return {int(number): set(codes) for number, *codes in rows}


def wilson(hits, n, z=1.96):
    """Return the 95% interval of a share, in percent."""
    p, scale = hits / n, 1 + z * z / n
    middle = (p + z * z / (2 * n)) / scale
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / scale
    return 100 * (middle - half), 100 * (middle + half)


def main():
    first = read(sys.argv[1])
    counts = Counter(code for codes in first.values() for code in codes)
    if len(sys.argv) == 2:
        print("code  interviews  share  95% interval")
        for code, hits in counts.most_common():
            low, high = wilson(hits, len(first))
            print(f"{code:5} {hits:10} {100 * hits / len(first):5.0f}%  {low:.0f}-{high:.0f}%")
        return

    second = read(sys.argv[2])
    shared = first.keys() & second.keys()
    print(f"interviews coded by both: {len(shared)}")
    print("code  first  second  same answer  kappa")
    for code in sorted({c for n in shared for c in first[n] | second[n]}):
        a = sum(code in first[n] for n in shared) / len(shared)
        b = sum(code in second[n] for n in shared) / len(shared)
        same = sum((code in first[n]) == (code in second[n]) for n in shared) / len(shared)
        chance = a * b + (1 - a) * (1 - b)
        kappa = f"{(same - chance) / (1 - chance):.2f}" if chance < 1 else "n/a"
        print(f"{code:5} {100 * a:4.0f}%  {100 * b:5.0f}%  {100 * same:10.0f}%  {kappa}")


if __name__ == "__main__":
    main()
