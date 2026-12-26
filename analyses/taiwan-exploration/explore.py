"""Compare the tags of Taiwan's interviews with those of other places.

Reads tags and counts only, never transcript text. Writes aggregate tables to
results/ and leaves out every tag with fewer than 10 Taiwan interviews.

Usage: python3 explore.py    (after datasets/anthropic-interviewer-2026/download.py)
"""

import csv
import math
from collections import Counter, defaultdict
from pathlib import Path

import pyarrow.parquet as pq

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[1] / "datasets/anthropic-interviewer-2026/raw/transcripts.parquet"
COLUMNS = ["country", "language", "tags"]
NEIGHBOURS = ["JP", "KR", "SG"]
MIN_COUNTRY = 300  # interviews a country needs to be ranked
MIN_CELL = 10  # smallest Taiwan count that is published
FDR = 0.05
GROUP_CODES = {"", "XD", "XE", "XG", "XI", "XZ"}
SOFTWARE = ("The last thing they used AI for", "What they used AI for", "Software and automation")


def load():
    """Count interviews per (country, language, last used AI for software)."""
    interviews, answered, tagged = Counter(), defaultdict(Counter), defaultdict(Counter)
    for batch in pq.ParquetFile(SOURCE).iter_batches(batch_size=2000, columns=COLUMNS):
        for row in batch.to_pylist():
            tags = {(t["question"], t["list"], " > ".join(t["path"])) for t in row["tags"]}
            group = (row["country"], row["language"], SOFTWARE in tags)
            interviews[group] += 1
            for taxonomy in {tag[:2] for tag in tags}:
                answered[taxonomy][group] += 1
            for tag in tags:
                tagged[tag][group] += 1
    return interviews, answered, tagged


def total(counter, keep):
    return sum(n for group, n in counter.items() if keep(*group))


def compare(hits_a, n_a, hits_b, n_b):
    """Return the difference of two shares and its standard error."""
    a, b = hits_a / n_a, hits_b / n_b
    return a - b, math.sqrt(a * (1 - a) / n_a + b * (1 - b) / n_b)


def stratified(tag_counts, base_counts, strata):
    """Taiwan minus elsewhere, averaged over strata weighted by Taiwan's size."""
    parts = []
    for keep in strata:
        cells = [
            total(counts, lambda c, l, s: (c == "TW") == taiwan and keep(l, s))
            for taiwan in (True, False)
            for counts in (tag_counts, base_counts)
        ]
        if cells[1]:
            parts.append((*compare(*cells), cells[1]))
    weight = sum(n for _, _, n in parts)
    mean = sum(d * n for d, _, n in parts) / weight
    return mean, math.sqrt(sum((e * n / weight) ** 2 for _, e, n in parts))


ZH = [lambda l, s: l == "zh"]
EN = [lambda l, s: l == "en"]
BY_SOFTWARE = [
    lambda l, s, language=language, software=software: l == language and s == software
    for language in ("zh", "en")
    for software in (True, False)
]


def benjamini_hochberg(p_values):
    order = sorted(range(len(p_values)), key=p_values.__getitem__)
    adjusted, lowest = [0.0] * len(p_values), 1.0
    for rank in range(len(order), 0, -1):
        index = order[rank - 1]
        lowest = min(lowest, p_values[index] * len(order) / rank)
        adjusted[index] = lowest
    return adjusted


def main():
    interviews, answered, tagged = load()
    sizes = Counter()
    for (country, _, _), n in interviews.items():
        sizes[country] += n
    ranked = [c for c, n in sizes.items() if n >= MIN_COUNTRY and c not in GROUP_CODES]

    rows = []
    for (question, taxonomy, path), counts in tagged.items():
        base = answered[(question, taxonomy)]
        hits = total(counts, lambda c, l, s: c == "TW")
        if hits < MIN_CELL:
            continue
        share = {
            c: total(counts, lambda x, l, s: x == c) / total(base, lambda x, l, s: x == c)
            for c in ranked
        }
        zh, zh_error = stratified(counts, base, ZH)
        en, en_error = stratified(counts, base, EN)
        mean, error = stratified(counts, base, ZH + EN)
        # Meaningless for the question that defines the software group.
        by_software = question != SOFTWARE[0]
        soft, soft_error = stratified(counts, base, BY_SOFTWARE) if by_software else ("", "")
        others = [share[c] for c in ranked if c != "TW"]
        z = abs(mean) / error if error else 0.0
        rows.append({
            "question": question,
            "taxonomy": taxonomy,
            "tag": path,
            "level": path.count(" > ") + 1,
            "tw_interviews": hits,
            "tw_answered": total(base, lambda c, l, s: c == "TW"),
            "tw_pct": 100 * share["TW"],
            "country_mean_pct": 100 * sum(others) / len(others),
            **{f"{c.lower()}_pct": 100 * share[c] for c in NEIGHBOURS},
            "tw_rank": 1 + sum(s > share["TW"] for s in others),
            "countries_ranked": len(ranked),
            "diff_within_zh_pp": 100 * zh,
            "diff_within_zh_ci95": 196 * zh_error,
            "diff_within_en_pp": 100 * en,
            "diff_within_en_ci95": 196 * en_error,
            "diff_adjusted_pp": 100 * mean,
            "diff_adjusted_ci95": 196 * error,
            "diff_software_adjusted_pp": 100 * soft if by_software else "",
            "diff_software_adjusted_ci95": 196 * soft_error if by_software else "",
            "p": math.erfc(z / math.sqrt(2)),
        })
    for row, q in zip(rows, benjamini_hochberg([r["p"] for r in rows])):
        row["q"] = q
        # Significant after language adjustment, and same direction in both languages.
        row["consistent"] = q < FDR and row["diff_within_zh_pp"] * row["diff_within_en_pp"] > 0

    rows.sort(key=lambda r: (r["question"], r["taxonomy"], r["level"], -r["tw_pct"], r["tag"]))
    out = HERE / "results"
    out.mkdir(exist_ok=True)
    with (out / "tags.csv").open("w", newline="") as file:
        writer = csv.DictWriter(file, rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({
                k: (f"{v:.2g}" if k in "pq" else f"{v:.1f}") if isinstance(v, float) else v
                for k, v in row.items()
            })
    print(f"Taiwan interviews: {sizes['TW']}, countries ranked: {len(ranked)}")
    print(f"tags compared: {len(rows)}, consistent differences: {sum(r['consistent'] for r in rows)}")


if __name__ == "__main__":
    main()
