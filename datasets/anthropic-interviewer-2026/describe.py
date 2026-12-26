"""Print the basic shape of the dataset: sizes, languages, lengths and tags.

Prints counts only, never an interview ID or transcript text.

Usage: python3 describe.py    (after download.py)
"""

from collections import Counter, defaultdict
from pathlib import Path
from statistics import median

import pyarrow.parquet as pq

SOURCE = Path(__file__).resolve().parent / "raw" / "transcripts.parquet"


def main():
    groups = {"all": lambda country: True, "Taiwan": lambda country: country == "TW"}
    size, languages, warnings = Counter(), defaultdict(Counter), Counter()
    turns, answered, countries = defaultdict(list), defaultdict(Counter), Counter()
    tag_names = defaultdict(set)
    for batch in pq.ParquetFile(SOURCE).iter_batches(batch_size=1000):
        for row in batch.to_pylist():
            countries[row["country"]] += 1
            taxonomies = set()
            for tag in row["tags"]:
                taxonomies.add((tag["question"], tag["list"]))
                tag_names[tag["question"], tag["list"]].add(tuple(tag["path"]))
            for name, keep in groups.items():
                if keep(row["country"]):
                    size[name] += 1
                    languages[name][row["language"]] += 1
                    warnings[name] += bool(row["content_warnings"])
                    turns[name].append(sum(t["role"] == "user" for t in row["turns"]))
                    answered[name].update(taxonomies)

    print("country codes:", len(countries), "| largest:", countries.most_common(5))
    print("no country recorded:", countries[""])
    for name in groups:
        print(f"\n{name}: {size[name]} interviews")
        print("  languages:", len(languages[name]), languages[name].most_common(6))
        print("  median participant turns:", median(turns[name]))
        print(f"  with a content warning: {100 * warnings[name] / size[name]:.1f}%")
    print("\nquestion | tag list | different tags | % tagged, all | % tagged, Taiwan")
    for key in sorted(tag_names):
        shares = [f"{100 * answered[name][key] / size[name]:.0f}" for name in groups]
        print(" | ".join([*key, str(len(tag_names[key])), *shares]))


if __name__ == "__main__":
    main()
