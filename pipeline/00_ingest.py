#!/usr/bin/env python3
"""Stage 00: verify all canonical source data before running any generator."""
from __future__ import annotations
import argparse, csv, hashlib, json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]

def sha256(path:Path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''): h.update(block)
    return h.hexdigest()

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--data-dir',type=Path,default=ROOT/'data')
    ap.add_argument('--out-dir',type=Path,default=ROOT/'output')
    args=ap.parse_args(); data=args.data_dir.resolve(); manifest=data/'SOURCE_MANIFEST.csv'
    if not manifest.is_file(): raise SystemExit(f'Missing canonical source manifest: {manifest}')
    checked=[]; errors=[]
    with manifest.open('r',encoding='utf-8-sig',newline='') as f:
        for row in csv.DictReader(f):
            rel=row['relative_path']; p=(data/rel).resolve()
            if data not in p.parents:
                errors.append(f'Unsafe manifest path: {rel}'); continue
            if not p.is_file():
                errors.append(f'Missing source: {rel}'); continue
            size=p.stat().st_size; digest=sha256(p)
            if size!=int(row['size_bytes']) or digest!=row['sha256']:
                errors.append(f'Size/hash mismatch: {rel}'); continue
            checked.append({'path':rel,'size_bytes':size,'sha256':digest,'role':row.get('role','input')})
    if errors:
        raise SystemExit('Source integrity failed:\n'+'\n'.join(errors))
    quranic=data/'Quranic'/'Quranic.csv'
    if not quranic.is_file(): raise SystemExit(f'Missing required Treebank export: {quranic}')
    with quranic.open('r',encoding='utf-16',newline='') as f:
        reader=csv.reader(f,delimiter='\t'); header=next(reader); rows=sum(1 for _ in reader)
    if len(header)!=43 or rows!=139376:
        raise SystemExit(f'Unexpected Quranic.csv profile: {rows} rows x {len(header)} columns (expected 139,376 x 43)')
    required=[
      'indopak-nastaleeq.json','indopak-nastaleeq-wbw.json',
      'quranic-corpus-morphology-0.4.txt','word-lemma.db','word-root.db','word-stem.db',
      'ayah-lemma.db','ayah-root.db','ayah-stem.db','Quranic/MASAQ.csv',
      'quran-script/wbw/uthmani-wbw.json'
    ]
    missing=[x for x in required if not (data/x).is_file()]
    if missing: raise SystemExit('Missing required canonical inputs: '+', '.join(missing))
    report={'status':'PASS','manifest_file_count':len(checked),'verified_bytes':sum(x['size_bytes'] for x in checked),
            'treebank_rows':rows,'treebank_columns':len(header),'required_inputs_present':len(required),
            'sources':checked}
    args.out_dir.mkdir(parents=True,exist_ok=True)
    (args.out_dir/'integrity_report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print(f"Source integrity PASS: {len(checked)} files verified; Quranic.csv={rows:,} rows x {len(header)} columns.")

if __name__=='__main__': main()
