#!/usr/bin/env python3
"""Validate outputs unique to the earlier phrase-analysis branch."""
from pathlib import Path
import argparse, csv, json

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--audit-dir',type=Path,default=Path('output/phrase-audit')); a=ap.parse_args()
    comparison=a.audit_dir/'representation-comparison.csv'; audit=a.audit_dir/'db-audit.json'
    if not comparison.is_file() or not audit.is_file(): raise SystemExit('Phrase audit outputs missing')
    with comparison.open('r',encoding='utf-8-sig',newline='') as f: rows=list(csv.DictReader(f))
    report=json.loads(audit.read_text(encoding='utf-8'))
    expected={'normalized spelling (before restoring the 2 glyph words)','normalized spelling (main analysis)','exact spelling with diacritics','stem (database; spelling fallback)','lemma (database; spelling fallback)','root (database; spelling fallback for rootless words)'}
    if len(rows)!=6 or {r['representation'] for r in rows}!=expected: raise SystemExit('Representation table must contain exactly the six documented comparison methods')
    if {int(r['tokens']) for r in rows}!={77430,77432}: raise SystemExit('Unexpected token counts in representation comparison')
    if report.get('tokens')!=77432 or not all(x in report.get('labelled_tokens',{}) for x in ['lemma','stem','root']): raise SystemExit('DB audit token/label summary incomplete')
    if 'ayah_vs_word_database_consistency' not in report or 'real_words_missing_from_db' not in report: raise SystemExit('DB audit consistency details missing')
    print('Phrase representation/database audit PASS: six representations, 77,432 main-analysis tokens.')
if __name__=='__main__': main()
