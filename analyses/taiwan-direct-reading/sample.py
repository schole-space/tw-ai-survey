"""Print a fixed random sample of one country's interviews for direct reading.

Interviews get a sample number (1, 2, ...) and never show their ID. The output
is transcript text: read it, do not save it in the repo or quote it.

Usage: python3 sample.py FIRST LAST [COUNTRY]    (default country: TW)
"""

import random
import sys
from collections import Counter
from pathlib import Path

import pyarrow.parquet as pq

SOURCE = (
    Path(__file__).resolve().parents[2]
    / "datasets/anthropic-interviewer-2026/raw/transcripts.parquet"
)
SEED = 20261226
SIZE = 100
QUESTION_CHARS = 45  # how much of the end of each interviewer turn to show


def sample(country="TW"):
    """Return the sample, with each language in proportion to its size."""
    table = pq.read_table(
        SOURCE, columns=["id", "language", "turns"], filters=[("country", "=", country)]
    )
    rows = sorted(table.to_pylist(), key=lambda row: row["id"])
    # The two most used languages are drawn separately, the rest together.
    top = [name for name, _ in Counter(row["language"] for row in rows).most_common(2)]
    groups = {name: [] for name in [*top, "other"]}
    for row in rows:
        groups[row["language"] if row["language"] in top else "other"].append(row)
    rng = random.Random(SEED)
    chosen = []
    for group in groups.values():
        chosen += rng.sample(group, round(SIZE * len(group) / len(rows)))
    rng.shuffle(chosen)
    return chosen


def main():
    first, last = int(sys.argv[1]), int(sys.argv[2])
    for number, row in enumerate(sample(*sys.argv[3:4]), 1):
        if first <= number <= last:
            print(f"\n=== {number} [{row['language']}]")
            for turn in row["turns"]:
                text = " ".join(turn["text"].split())
                if turn["role"] == "user":
                    print(f"A: {text}")
                else:
                    print(f"Q: {text[-QUESTION_CHARS:]}")


if __name__ == "__main__":
    main()
