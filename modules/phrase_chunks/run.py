#!/usr/bin/env python3
"""Build the phrase/chunk dataset directly from canonical pipeline outputs."""
from __future__ import annotations
import argparse, subprocess, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
SCRIPTS=ROOT/'modules'/'phrase_chunks'/'scripts'
OUT=ROOT/'output'/'chunks'/'csv'

def run(args):
    print('\n$ '+' '.join(map(str,args)),flush=True)
    subprocess.run([str(x) for x in args],cwd=ROOT,check=True)

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--output-dir',type=Path,default=OUT)
    args=ap.parse_args(); out=args.output_dir.resolve(); out.mkdir(parents=True,exist_ok=True)
    word=ROOT/'output'/'indopak-nastaleeq-wbw-grammar-normalized.json'
    sent=ROOT/'output'/'indopak-nastaleeq-sentence-grammar-normalized.json'
    phrase=ROOT/'output'/'phrases'/'quran-phrases-annotation.json'
    exact=ROOT/'output'/'phrases'/'exact-diacritics'/'quran-phrases-annotation.json'
    py=sys.executable
    run([py,SCRIPTS/'build_phrase_chunk_dataset.py','--word-layer',word,'--sentence-layer',sent,
         '--phrase-json',phrase,'--exact-phrase-json',exact,'--out-dir',out])
    run([py,SCRIPTS/'validate_outputs.py','--word-layer',word,'--sentence-layer',sent,
         '--phrase-json',phrase,'--exact-phrase-json',exact,'--csv-dir',out])
    report=ROOT/'output'/'reports'/'curriculum_alignment_and_chunk_dataset.docx'
    run([py,SCRIPTS/'build_curriculum_audit_report.py','--csv-dir',out,'--output',report])
    print(f'Chunk CSV outputs: {out}')

if __name__=='__main__': main()
