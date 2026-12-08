#!/usr/bin/env python3
"""Single entry point for the unified Quran Annotation Platform pipeline."""
from __future__ import annotations
import argparse, os, subprocess, sys, time
from pathlib import Path

ROOT=Path(__file__).resolve().parent
PY=sys.executable
STAGES={
 '00': ('Ingest and verify canonical source data', [PY,'pipeline/00_ingest.py']),
 '01': ('Normalize IndoPak word text', [PY,'pipeline/01_normalize.py','--data-dir','data','--out-dir','build']),
 '02': ('Build word and sentence grammar layers', [PY,'pipeline/02_build_json.py']),
 '03': ('Validate grammar JSON layers', [PY,'pipeline/03_validate_json.py','--data-dir','data','--out-dir','output','--normalized','build/indopak-nastaleeq-wbw-normalized.json']),
 '04': ('Repeated words and phrases; normalized and exact-diacritics', [PY,'pipeline/04_phrase_analysis.py']),
 '05': ('Representation comparison and word/ayah database audit', [PY,'pipeline/05_representation_audit.py','--data-dir','data','--normalized','build/indopak-nastaleeq-wbw-normalized.json','--out-dir','output/phrase-audit']),
 '06': ('POS and function sequence analysis', [PY,'pipeline/06_sequences.py']),
 '07': ('Morphology and frequency analysis', [PY,'pipeline/07_analysis.py']),
 '08': ('Lexicon tables', [PY,'pipeline/08_lexicon_tables.py']),
 '09': ('Syntax tables', [PY,'pipeline/09_syntax_tables.py']),
 '10': ('Reading profiles and memorization orders', [PY,'pipeline/10_reading_tables.py']),
 '11': ('QAC, MASAQ and QUL source-population frequency reports', [PY,'pipeline/11_source_frequency.py']),
 '12': ('Phrase chunk dataset and curriculum audit', [PY,'pipeline/12_phrase_chunks.py']),
 '13': ('Coverage rankings, curves and study plan', [PY,'pipeline/13_coverage.py','--word-layer','output/indopak-nastaleeq-wbw-grammar-normalized.json','--sentence-layer','output/indopak-nastaleeq-sentence-grammar-normalized.json','--quranic-csv','data/Quranic/Quranic.csv','--out-dir','output/coverage']),
 '14': ('Validate all analytical outputs', None),
 '15': ('Generate documentation plus DOCX/XLSX/PDF publishing deliverables', None),
 '16': ('Run all 23 query self-tests', [PY,'queries/_self_test.py']),
}

def run(cmd):
    print('\n$ '+' '.join(map(str,cmd)),flush=True)
    subprocess.run([str(x) for x in cmd],cwd=ROOT,check=True)

def stage14():
    run([PY,'pipeline/14_validate_tables.py','--out-dir','output'])
    run([PY,'tests/validate_phrase_audit.py','--audit-dir','output/phrase-audit'])
    run([PY,'tests/validate_frequency_inventory.py','--csv-dir','output/frequency/csv'])
    run([PY,'tests/validate_legacy_hashes.py','--csv-dir','output/frequency/csv'])
    run([PY,'modules/reproducible_analysis/scripts/validate_outputs.py','--csv-dir','output/frequency/csv'])
    run([PY,'modules/phrase_chunks/scripts/validate_outputs.py',
         '--word-layer','output/indopak-nastaleeq-wbw-grammar-normalized.json',
         '--sentence-layer','output/indopak-nastaleeq-sentence-grammar-normalized.json',
         '--phrase-json','output/phrases/quran-phrases-annotation.json',
         '--exact-phrase-json','output/phrases/exact-diacritics/quran-phrases-annotation.json',
         '--csv-dir','output/chunks/csv'])
    run([PY,'tests/validate_coverage.py','--out-dir','output/coverage'])

def stage15():
    run([PY,'pipeline/15_docs.py'])
    run([PY,'publishing/build_all.py'])

def main():
    ap=argparse.ArgumentParser(description='Build all Quran Annotation Platform deliverables in dependency order.')
    ap.add_argument('stages',nargs='*',help='Optional stage IDs, e.g. 00 01 02 03 or 11 12 13. Default: 00-16.')
    ap.add_argument('--list',action='store_true',help='List pipeline stages and exit.')
    a=ap.parse_args()
    if a.list:
        for k,(name,_) in STAGES.items(): print(f'{k}  {name}')
        return
    selected=a.stages or list(STAGES)
    unknown=[s for s in selected if s not in STAGES]
    if unknown: ap.error('Unknown stage IDs: '+', '.join(unknown))
    os.chdir(ROOT)
    start=time.time()
    for s in selected:
        name,cmd=STAGES[s]
        print(f'\n========== STAGE {s}: {name} ==========',flush=True)
        if s=='14': stage14()
        elif s=='15': stage15()
        else: run(cmd)
        if s=='11':
            run([PY,'tools/deduplicate_output_references.py'])
    run([PY,'tools/build_output_manifest.py'])
    print(f'\nCompleted {len(selected)} stage(s) in {time.time()-start:,.1f}s.',flush=True)
if __name__=='__main__': main()
