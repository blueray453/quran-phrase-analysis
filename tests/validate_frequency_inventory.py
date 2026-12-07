#!/usr/bin/env python3
"""Validate the complete generated Reproducible Analysis CSV inventory."""
from pathlib import Path
import argparse

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--csv-dir',type=Path,default=Path('output/frequency/csv')); a=ap.parse_args()
    expected_file=Path('tests/baselines/reproducible_csv_filenames.txt')
    expected={x.strip() for x in expected_file.read_text(encoding='utf-8').splitlines() if x.strip() and not x.startswith('#')}
    actual={p.name for p in a.csv_dir.glob('*.csv')}
    missing=sorted(expected-actual); extra=sorted(actual-expected)
    if missing or extra: raise SystemExit(f'Frequency CSV inventory mismatch. Missing={missing}; extra={extra}')
    print(f'Frequency CSV inventory PASS: all {len(expected)} tables generated exactly once.')
if __name__=='__main__': main()
