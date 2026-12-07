#!/usr/bin/env python3
"""Filter generated Quran chunk occurrences by family and/or surah.

Run after Stage 12:
    python modules/phrase_chunks/examples/select_chunks.py --family idafi --surah 2
"""
from __future__ import annotations

import argparse
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


def stream_chunks(path: Path, family: str | None = None, surah: int | None = None):
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            if family and row["chunk_family"] != family:
                continue
            if surah is not None and row["surah"] != str(surah):
                continue
            yield row


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Filter Quran chunk occurrences by family and/or surah."
    )
    parser.add_argument(
        "--family",
        help="Example: idafi, jarri, tawsifi, atfi, fa_il, maf_ul_bih",
    )
    parser.add_argument("--surah", type=int)
    parser.add_argument("--limit", type=int, default=20)
    parser.add_argument(
        "--csv-dir",
        type=Path,
        default=ROOT / "output" / "chunks" / "csv",
    )
    args = parser.parse_args()

    if args.limit < 1:
        parser.error("--limit must be at least 1")

    path = args.csv_dir / "quran_chunk_occurrences.csv"
    if not path.is_file():
        parser.error(
            f"{path} not found; run Stage 12 first or pass --csv-dir"
        )

    count = 0
    for row in stream_chunks(path, args.family, args.surah):
        print(
            f"{row['chunk_id']} | {row['chunk_family']} | "
            f"{row['surah']}:{row['ayahs']} | {row['span_text_indopak']} | "
            f"review={row['review_required']}"
        )
        count += 1
        if count >= args.limit:
            break
    print(f"\nDisplayed {count} row(s).")


if __name__ == "__main__":
    main()
