"""Check that the Parquet and JSON Lines files hold the same interviews.

Compares every value of every field, matching interviews by ID. Prints counts
only, never an interview ID or transcript text. Exits with 1 on any difference.
Downloads the files first if they are missing.

Usage: python3 compare_formats.py
"""

import hashlib
import json
import sys
import zipfile
from collections import Counter

import pyarrow.parquet as pq

from download import ensure


def parquet_rows(path):
    for batch in pq.ParquetFile(path).iter_batches(batch_size=1000):
        yield from batch.to_pylist()


def jsonl_rows(path):
    with zipfile.ZipFile(path) as archive, archive.open("transcripts.jsonl") as lines:
        for line in lines:
            yield json.loads(line)


def summarize(rows):
    """Return the row count, the fields seen, and {id: {field: digest}} in file order."""
    count, fields, digests = 0, set(), {}
    for row in rows:
        count += 1
        fields.update(row)
        digests[row["id"]] = {
            field: hashlib.sha256(json.dumps(value, sort_keys=True).encode()).digest()
            for field, value in row.items()
        }
    return count, fields, digests


def main():
    parquet_count, parquet_fields, parquet = summarize(parquet_rows(ensure("parquet")))
    jsonl_count, jsonl_fields, jsonl = summarize(jsonl_rows(ensure("jsonl")))

    shared = parquet.keys() & jsonl.keys()
    differing = Counter(
        field
        for key in shared
        for field in parquet_fields | jsonl_fields
        if parquet[key].get(field) != jsonl[key].get(field)
    )

    print(f"rows: parquet {parquet_count}, jsonl {jsonl_count}")
    print(f"unique IDs: parquet {len(parquet)}, jsonl {len(jsonl)}, in both {len(shared)}")
    print(f"fields: parquet {sorted(parquet_fields)}, jsonl {sorted(jsonl_fields)}")
    print(f"same row order: {list(parquet) == list(jsonl)}")
    for field in sorted(parquet_fields | jsonl_fields):
        print(f"interviews where {field} differs: {differing[field]}")

    same = (
        parquet_count == jsonl_count == len(parquet) == len(jsonl) == len(shared)
        and parquet_fields == jsonl_fields
        and not differing
    )
    print("RESULT: same content" if same else "RESULT: the files differ")
    sys.exit(0 if same else 1)


if __name__ == "__main__":
    main()
