#!/usr/bin/env python3
"""Check the three legacy Frequency CSV Pack-only tables against recorded hashes."""
from pathlib import Path
import argparse, hashlib
EXPECTED={
 'sarf_verb_mood_frequency.csv':'322840b44d45069d83261df9700d293b542f4b6a92b964e4fe4ae71245464e4c',
 'vocabulary_lemma_frequency_qac.csv':'a5e5741405eaf840235a62a932b2dfe2aa327fab071a3945b8f498fab9c8b839',
 'vocabulary_root_frequency_qac.csv':'d426b54b2747d333644f7ad7d91f88904d3aa141accee1bf793db4a4e4f0bc97',
}
def main():
 ap=argparse.ArgumentParser(); ap.add_argument('--csv-dir',type=Path,default=Path('output/frequency/csv')); a=ap.parse_args()
 for name,want in EXPECTED.items():
  p=a.csv_dir/name
  if not p.is_file(): raise SystemExit(f'Missing legacy CSV: {name}')
  got=hashlib.sha256(p.read_bytes()).hexdigest()
  if got!=want: raise SystemExit(f'Legacy CSV hash mismatch: {name}: {got} != {want}')
 print(f'Legacy Frequency Pack baselines PASS: {len(EXPECTED)} byte-exact CSVs.')
if __name__=='__main__': main()
