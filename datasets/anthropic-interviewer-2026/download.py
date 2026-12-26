"""Download the Anthropic "Your thoughts on AI" dataset and check its SHA-256.

By downloading the data you agree not to try to identify or contact anyone in it.
See README.md in this folder for the license and the terms of use.

Usage: python3 download.py [parquet|jsonl|all]    (default: parquet)
"""

import argparse
import hashlib
import subprocess
import sys
from pathlib import Path

BASE_URL = "https://www.anthropic.com/institute/your-thoughts-on-ai/download/"
RAW_DIR = Path(__file__).resolve().parent / "raw"
# format: (file name, SHA-256 computed on 2026-12-26)
FILES = {
    "parquet": (
        "transcripts.parquet",
        "c6a4adeccad7c77bf381f6081ddfc36222e8c66aa836340e70b9acd4529a6e70",
    ),
    "jsonl": (
        "transcripts.jsonl.zip",
        "2718ccd6c9d3cb48b15e22f9b19ca7c68aa46b05144bb30dce9be6a4590042e2",
    ),
}


def check(path, expected):
    digest = hashlib.sha256()
    with path.open("rb") as file:
        while chunk := file.read(1024 * 1024):
            digest.update(chunk)
    actual = digest.hexdigest()
    if actual != expected:
        sys.exit(
            f"ERROR: SHA-256 mismatch for {path}\n"
            f"  expected {expected}\n"
            f"  actual   {actual}\n"
            "Do not use this file. It is damaged, or the provider has changed it."
        )


def fetch(url, path):
    # curl, because the site answers 403 to Python's urllib.
    command = ["curl", "--fail", "--location", "--output", str(path), url]
    try:
        subprocess.run(command, check=True)
    except FileNotFoundError:
        sys.exit("ERROR: curl is not installed")
    except subprocess.CalledProcessError as error:
        sys.exit(f"ERROR: download failed, curl exited with code {error.returncode}")


def ensure(file_format):
    """Return the path of a checked raw file, downloading it if it is missing."""
    name, expected = FILES[file_format]
    target = RAW_DIR / name
    if target.exists():
        print(f"{name} is already there, not downloading", flush=True)
        check(target, expected)
    else:
        # The file gets its final name only after the hash check, so an
        # interrupted or wrong download is never mistaken for the real one.
        partial = RAW_DIR / f"{name}.part"
        RAW_DIR.mkdir(exist_ok=True)
        print(f"Downloading {BASE_URL}{name}", flush=True)
        fetch(BASE_URL + name, partial)
        check(partial, expected)
        partial.replace(target)
    print(f"OK {name} SHA-256 {expected}", flush=True)
    return target


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("format", nargs="?", choices=[*FILES, "all"], default="parquet")
    choice = parser.parse_args().format
    for file_format in FILES if choice == "all" else [choice]:
        ensure(file_format)


if __name__ == "__main__":
    main()
