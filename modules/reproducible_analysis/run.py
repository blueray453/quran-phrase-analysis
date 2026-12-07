#!/usr/bin/env python3
"""Run the QAC + MASAQ + QUL source-population frequency/report subsystem."""
from __future__ import annotations
import argparse, subprocess, sys, hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
SCRIPTS=ROOT/'modules'/'reproducible_analysis'/'scripts'
DATA=ROOT/'data'
OUT=ROOT/'output'/'frequency'/'csv'
REF=DATA/'reference'/'reproducible-analysis'

def run(args):
    print('\n$ '+' '.join(map(str,args)),flush=True)
    subprocess.run([str(x) for x in args],cwd=ROOT,check=True)

def verify_legacy_tables(out: Path):
    expected={
      'sarf_verb_mood_frequency.csv':'322840b44d45069d83261df9700d293b542f4b6a92b964e4fe4ae71245464e4c',
      'vocabulary_lemma_frequency_qac.csv':'a5e5741405eaf840235a62a932b2dfe2aa327fab071a3945b8f498fab9c8b839',
      'vocabulary_root_frequency_qac.csv':'d426b54b2747d333644f7ad7d91f88904d3aa141accee1bf793db4a4e4f0bc97',
    }
    for name,want in expected.items():
        p=out/name
        got=hashlib.sha256(p.read_bytes()).hexdigest()
        if got!=want:
            raise SystemExit(f'Legacy CSV baseline mismatch: {name}: {got} != {want}')
        print(f'PASS legacy baseline SHA-256: {name}')

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--skip-validation',action='store_true')
    ap.add_argument('--skip-reports',action='store_true')
    ap.add_argument('--output-dir',type=Path,default=OUT)
    args=ap.parse_args(); out=args.output_dir.resolve(); reports=ROOT/'output'/'reports'
    out.mkdir(parents=True,exist_ok=True); reports.mkdir(parents=True,exist_ok=True)
    py=sys.executable
    run([py,SCRIPTS/'build_frequency_csvs.py','--grammar-dir',DATA/'Quranic','--wbw-json',DATA/'quran-script'/'wbw'/'uthmani-wbw.json','--output-dir',out,'--reference-dir',REF])
    run([py,SCRIPTS/'build_ism_csvs.py','--grammar-dir',DATA/'Quranic','--output-dir',out])
    run([py,SCRIPTS/'build_compatibility_csvs.py','--csv-dir',out,'--data-dir',DATA/'Quranic'])
    run([py,SCRIPTS/'build_legacy_qac_tables.py','--grammar-dir',DATA/'Quranic','--output-dir',out])
    verify_legacy_tables(out)
    if not args.skip_validation:
        run([py,SCRIPTS/'validate_outputs.py','--csv-dir',out])
    if not args.skip_reports:
        run([py,SCRIPTS/'build_reports_from_csvs.py','--csv-dir',out,'--output-dir',reports])
    print(f'Frequency CSV outputs: {out}')

if __name__=='__main__': main()
