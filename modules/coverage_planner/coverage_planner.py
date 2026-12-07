#!/usr/bin/env python3
"""Quran coverage planner reimplemented from the merged platform specification.

The original coverage-planner app/engine source was not present in the uploaded
archive. This implementation restores the documented CLI outputs and default
settings using the canonical grammar JSON layers plus the supplied QAC export.
It is deliberately explicit about missing/unmarked feature values.
"""
from __future__ import annotations
import argparse, csv, json, re, html
from collections import defaultdict
from pathlib import Path

SARF_FIELDS = ["verb_form", "verb_aspect", "derived_nouns", "verb_voice", "prefix", "suffix",
               "nominal_state", "person", "gender", "number"]
NAHW_FIELDS = ["rel_label", "constituent_label", "special_group", "nominal_case", "verb_mood"]
MISSING = {"", "_", "-", "—", "UNMARKED", "UNMARKED_OR_DEFAULT", "None", "null"}


def parse_location(value: str):
    m = re.fullmatch(r"\(?([0-9]+):([0-9]+):([0-9]+):([0-9]+)\)?", (value or "").strip())
    return tuple(map(int, m.groups())) if m else None


def load_raw_qac(path: Path):
    by_loc = {}
    with path.open("r", encoding="utf-16", newline="") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            loc = parse_location(row.get("location", ""))
            if loc:
                by_loc[": ".join(map(str, loc))] = row
    return by_loc


def vals(*items):
    out=[]
    for item in items:
        if item is None:
            continue
        if isinstance(item, (list, tuple, set)):
            candidates=item
        else:
            candidates=[item]
        for value in candidates:
            s=str(value).strip()
            if s not in MISSING and s not in out:
                out.append(s)
    return out


def sort_loc(key):
    try: return tuple(int(x) for x in key.split(":"))
    except Exception: return (999999,999999,999999)


def load_word_tokens(word_layer: Path, sentence_layer: Path, qac_csv: Path):
    word_doc=json.loads(word_layer.read_text(encoding="utf-8"))
    sent_doc=json.loads(sentence_layer.read_text(encoding="utf-8"))
    raw=load_raw_qac(qac_csv)
    sentences=sent_doc["sentences"]
    result=[]
    for key,w in sorted(word_doc["words"].items(),key=lambda kv:sort_loc(kv[0])):
        segs=w.get("segments",[])
        rows=[]
        nodes=[]
        for seg in segs:
            loc=parse_location(seg.get("location", ""))
            if loc:
                raw_row=raw.get(": ".join(map(str,loc)))
                if raw_row: rows.append(raw_row)
            sr=seg.get("syntax_ref") or {}
            if sr.get("sentence_id") is not None and sr.get("token_id") is not None:
                sent=sentences.get(str(sr["sentence_id"]),{})
                ns=sent.get("nodes",[])
                ti=int(sr["token_id"])
                if 0 <= ti < len(ns): nodes.append(ns[ti])
        derived=w.get("derived",{})
        lemma_vals=[]; lemma_labels=[]; root_vals=[]; root_labels=[]
        for seg in segs:
            if seg.get("lemma",{}).get("bw"):
                lemma_vals.append(seg["lemma"]["bw"]); lemma_labels.append(seg["lemma"].get("ar",seg["lemma"]["bw"]))
            if seg.get("root",{}).get("bw"):
                root_vals.append(seg["root"]["bw"]); root_labels.append(seg["root"].get("ar",seg["root"]["bw"]))
        raw_values={field: vals(*(r.get(field) for r in rows)) for field in SARF_FIELDS+NAHW_FIELDS}
        # Segment-derived values provide a stable fallback where the convenience export is blank.
        raw_values["verb_form"] = vals(raw_values["verb_form"], [x.get("value") for x in derived.get("verb_forms",[])])
        raw_values["verb_aspect"] = vals(raw_values["verb_aspect"], [s.get("aspect") for s in segs])
        raw_values["derived_nouns"] = vals(raw_values["derived_nouns"], [x.get("type") for x in derived.get("derived_nouns",[])])
        raw_values["verb_voice"] = vals(raw_values["verb_voice"], [s.get("voice") for s in segs])
        raw_values["prefix"] = vals(raw_values["prefix"], derived.get("prefix_tags",[]), [s.get("prefix") for s in segs])
        raw_values["suffix"] = vals(raw_values["suffix"], derived.get("suffix_tags",[]), [s.get("suffix") for s in segs])
        raw_values["nominal_state"] = vals(raw_values["nominal_state"], [s.get("state") for s in segs])
        raw_values["person"] = vals(raw_values["person"], [s.get("person") for s in segs])
        raw_values["gender"] = vals(raw_values["gender"], [s.get("gender") for s in segs])
        raw_values["number"] = vals(raw_values["number"], [s.get("number") for s in segs])
        raw_values["nominal_case"] = vals(raw_values["nominal_case"], [s.get("case") for s in segs])
        raw_values["verb_mood"] = vals(raw_values["verb_mood"], [s.get("mood") for s in segs])
        raw_values["rel_label"] = vals(raw_values["rel_label"], [n.get("rel") for n in nodes])
        raw_values["constituent_label"] = vals(raw_values["constituent_label"], [n.get("constituent_label") for n in nodes])
        # Store stable, per-written-word data. One word may legitimately carry multiple
        # prefix/suffix/relation values; a word counts only once for any individual item.
        result.append({
            "word_id": key,
            "surah": int(w.get("surah") or key.split(":")[0]),
            "ayah": int(w.get("ayah") or key.split(":")[1]),
            "word_number": int(w.get("word") or key.split(":")[2]),
            "text_indopak": w.get("text_indopak", ""),
            "text_normalized": w.get("text_normalized", ""),
            "lemma": vals(lemma_vals),
            "lemma_label": vals(lemma_labels),
            "root": vals(root_vals),
            "root_label": vals(root_labels),
            "features": raw_values,
            "has_treebank_segments": bool(segs),
            "segment_count": len(segs),
        })
    return result


def rank_field(tokens, field, item_values, denominator_mode, target_pct, slowdown_window, slowdown_threshold):
    item_words=defaultdict(set)
    annotated=set()
    for i,t in enumerate(tokens):
        for item in set(item_values(t)):
            if item and item not in MISSING:
                item_words[item].add(i); annotated.add(i)
    all_count=len(tokens); tagged_count=len(annotated)
    denominator=all_count if denominator_mode=="all" else tagged_count
    ordered=sorted(item_words.items(),key=lambda kv:(-len(kv[1]),kv[0]))
    covered=set(); rows=[]; target_rank=None; gains=[]
    for rank,(item,ids) in enumerate(ordered,1):
        count=len(ids); covered |= ids
        cum_cov=len(covered)
        pct_all=(cum_cov/all_count*100) if all_count else 0
        pct_tagged=(cum_cov/tagged_count*100) if tagged_count else 0
        pct_selected=(cum_cov/denominator*100) if denominator else 0
        share=(count/denominator*100) if denominator else 0
        if target_rank is None and pct_selected >= target_pct:
            target_rank=rank
        label=item
        rows.append([rank,item,label,count,round(share,6),cum_cov,round(pct_selected,6),round(pct_all,6),round(pct_tagged,6)])
        gains.append(cum_cov)
    elbow=None
    if len(gains)>=3 and gains[-1]>0:
        # Maximum distance from the first-to-last normalized coverage chord (Kneedle-style).
        last=len(gains)-1; y0=gains[0]; y1=gains[-1]
        best=(-1,None)
        for i,y in enumerate(gains):
            x_norm=i/last; y_norm=(y-y0)/(y1-y0) if y1!=y0 else 0
            distance=x_norm-y_norm
            if distance>best[0]: best=(distance,i+1)
        elbow=best[1]
    slowdown=None
    w=max(1,slowdown_window)
    for i in range(0,len(gains)):
        j=min(len(gains)-1,i+w)
        if j==i: break
        delta=gains[j]-gains[i]
        denominator_for_pct=denominator or 1
        if (delta/denominator_for_pct*100) <= slowdown_threshold:
            slowdown=i+1; break
    summary={
        "field":field,"distinct_items":len(ordered),"all_words":all_count,"annotated_words":tagged_count,
        "missing_words":all_count-tagged_count,"availability_pct":round(tagged_count/all_count*100,4) if all_count else 0,
        "denominator_mode":denominator_mode,"denominator":denominator,"coverage_at_all_items_pct":round((len(covered)/denominator*100) if denominator else 0,4),
        "target_coverage_pct":target_pct,"items_to_target":target_rank,"elbow_rank":elbow,
        "slowdown_rank":slowdown,"slowdown_window_items":w,"slowdown_threshold_percentage_points":slowdown_threshold,
    }
    return rows,summary,item_words


def write_csv(path:Path,header,rows):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.writer(f);w.writerow(header);w.writerows(rows)


def chart_html(curves:dict, title:str):
    payload=json.dumps(curves,ensure_ascii=False)
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{html.escape(title)}</title>
<style>body{{font:14px system-ui,sans-serif;margin:24px;color:#202124}}select{{padding:6px;margin:8px 0 16px}}svg{{width:100%;max-width:1000px;height:420px;border:1px solid #ddd;background:#fff}}.axis{{stroke:#777;stroke-width:1}}.line{{fill:none;stroke:#225ea8;stroke-width:2.5}}.grid{{stroke:#ddd;stroke-width:1;stroke-dasharray:3 4}}.label{{font-size:12px;fill:#444}}.note{{color:#555;max-width:900px}}</style></head><body>
<h1>{html.escape(title)}</h1><p class="note">Cumulative coverage is based on the union of written-word positions covered by ranked items. This avoids double-counting a word that has multiple annotations.</p>
<label for="field">Feature dimension: </label><select id="field"></select><div id="meta"></div>
<svg id="chart" viewBox="0 0 1000 420" role="img" aria-label="Cumulative coverage curve"></svg>
<script>const curves={payload};const sel=document.getElementById('field');Object.keys(curves).forEach(k=>{{let o=document.createElement('option');o.value=k;o.textContent=k;sel.appendChild(o)}});
function draw(){{let k=sel.value,d=curves[k],svg=document.getElementById('chart');svg.innerHTML='';if(!d||!d.rows.length){{document.getElementById('meta').textContent='No annotated values';return;}}
let W=1000,H=420,L=70,R=30,T=25,B=55,iw=W-L-R,ih=H-T-B;const mk=(tag,attrs,text)=>{{let e=document.createElementNS('http://www.w3.org/2000/svg',tag);Object.entries(attrs||{{}}).forEach(([a,v])=>e.setAttribute(a,v));if(text!==undefined)e.textContent=text;svg.appendChild(e);return e}};
[0,20,40,60,80,100].forEach(v=>{{let y=T+ih-(v/100)*ih;mk('line',{{x1:L,y1:y,x2:W-R,y2:y,class:'grid'}});mk('text',{{x:L-12,y:y+4,'text-anchor':'end',class:'label'}},v+'%')}});
let maxX=d.rows.length;[1,Math.round(maxX/4),Math.round(maxX/2),Math.round(maxX*3/4),maxX].filter((v,i,a)=>v>0&&a.indexOf(v)===i).forEach(v=>{{let x=L+(v-1)/Math.max(1,maxX-1)*iw;mk('text',{{x,y:H-20,'text-anchor':'middle',class:'label'}},String(v))}});
let pts=d.rows.map((r,i)=>{{let x=L+(i/Math.max(1,maxX-1))*iw,y=T+ih-(Math.min(100,Number(r[6]))/100)*ih;return x+','+y}}).join(' ');mk('polyline',{{points:pts,class:'line'}});
mk('line',{{x1:L,y1:T+ih,x2:W-R,y2:T+ih,class:'axis'}});mk('line',{{x1:L,y1:T,x2:L,y2:T+ih,class:'axis'}});
mk('text',{{x:L+iw/2,y:H-2,'text-anchor':'middle',class:'label'}},'Ranked items');mk('text',{{x:18,y:T+ih/2,transform:`rotate(-90 18 ${{T+ih/2}})`,'text-anchor':'middle',class:'label'}},'Cumulative coverage');
document.getElementById('meta').textContent=`${{d.summary.annotated_words}} annotated words of ${{d.summary.all_words}}; availability ${{d.summary.availability_pct}}%; target rank ${{d.summary.items_to_target??'unreachable'}}; elbow ${{d.summary.elbow_rank??'n/a'}}; slowdown ${{d.summary.slowdown_rank??'n/a'}}`;
}}sel.addEventListener('change',draw);if(sel.options.length)draw();</script></body></html>'''


def main():
    ap=argparse.ArgumentParser(description="Rank Quran vocabulary/Sarf/Nahw items and generate coverage curves and study plan.")
    ap.add_argument('--word-layer',type=Path,default=Path('output/indopak-nastaleeq-wbw-grammar-normalized.json'))
    ap.add_argument('--sentence-layer',type=Path,default=Path('output/indopak-nastaleeq-sentence-grammar-normalized.json'))
    ap.add_argument('--quranic-csv',type=Path,default=Path('data/Quranic/Quranic.csv'))
    ap.add_argument('--out-dir',type=Path,default=Path('output/coverage'))
    ap.add_argument('--target-coverage',type=float,default=80.0)
    ap.add_argument('--denominator',choices=['all','annotated'],default='all')
    ap.add_argument('--slowdown-window',type=int,default=25)
    ap.add_argument('--slowdown-threshold',type=float,default=0.5)
    ap.add_argument('--sarf-field',choices=SARF_FIELDS,default='verb_form')
    ap.add_argument('--nahw-field',choices=NAHW_FIELDS,default='rel_label')
    ap.add_argument('--study-size-lemma',type=int,default=50)
    ap.add_argument('--study-size-root',type=int,default=50)
    ap.add_argument('--study-size-sarf',type=int,default=20)
    ap.add_argument('--study-size-nahw',type=int,default=20)
    args=ap.parse_args()
    if not 0 < args.target_coverage <= 100: ap.error('--target-coverage must be >0 and <=100')
    args.out_dir.mkdir(parents=True,exist_ok=True)
    tokens=load_word_tokens(args.word_layer,args.sentence_layer,args.quranic_csv)
    all_specs={
        'vocabulary_lemmas':('lemma',lambda t:t['lemma']),
        'roots':('root',lambda t:t['root']),
    }
    for f in SARF_FIELDS: all_specs[f'sarf_{f}']=(f,lambda t,f=f:t['features'].get(f,[]))
    for f in NAHW_FIELDS: all_specs[f'nahw_{f}']=(f,lambda t,f=f:t['features'].get(f,[]))
    summaries={}; chart={}; rankings={}; data_quality=[]
    header=['rank','item','label','count','share_pct','cumulative_word_count','cum_pct','cum_all_words_pct','cum_tagged_pct']
    for name,(field,fn) in all_specs.items():
        rows,summary,item_words=rank_field(tokens,field,fn,args.denominator,args.target_coverage,args.slowdown_window,args.slowdown_threshold)
        summaries[name]=summary; rankings[name]=rows; chart[name]={'summary':summary,'rows':rows}
        write_csv(args.out_dir/f'{name}.csv',header,rows)
        data_quality.append([name,summary['all_words'],summary['annotated_words'],summary['missing_words'],summary['availability_pct'],summary['distinct_items']])
    # One normalized row per IndoPak written word, with all field values preserved as JSON arrays.
    token_header=['word_id','surah','ayah','word_number','text_indopak','text_normalized','lemma','lemma_label','root','root_label']+SARF_FIELDS+NAHW_FIELDS+['has_treebank_segments','segment_count']
    token_rows=[]
    for t in tokens:
        token_rows.append([t['word_id'],t['surah'],t['ayah'],t['word_number'],t['text_indopak'],t['text_normalized'],
            json.dumps(t['lemma'],ensure_ascii=False),json.dumps(t['lemma_label'],ensure_ascii=False),json.dumps(t['root'],ensure_ascii=False),json.dumps(t['root_label'],ensure_ascii=False)]+
            [json.dumps(t['features'].get(f,[]),ensure_ascii=False) for f in SARF_FIELDS+NAHW_FIELDS]+[int(t['has_treebank_segments']),t['segment_count']])
    write_csv(args.out_dir/'normalized_word_tokens.csv',token_header,token_rows)
    write_csv(args.out_dir/'coverage_data_quality.csv',['dimension','all_words','annotated_words','missing_words','availability_pct','distinct_items'],data_quality)
    # Per-dimension selected lists feed the study plan.
    sizes={'vocabulary_lemmas':args.study_size_lemma,'roots':args.study_size_root}
    sizes.update({f'sarf_{x}':args.study_size_sarf for x in SARF_FIELDS})
    sizes.update({f'nahw_{x}':args.study_size_nahw for x in NAHW_FIELDS})
    study=[]; selected_by_dimension={}
    for name,rows in rankings.items():
        n=max(0,sizes.get(name,0)); chosen=rows[:n]; selected_by_dimension[name]={r[1] for r in chosen}
        for r in chosen:
            study.append([name,r[0],r[1],r[2],r[3],r[4],r[6],n])
    write_csv(args.out_dir/'my_quran_study_plan.csv',['dimension','rank','item','label','word_count','share_pct','cumulative_coverage_pct','study_list_size'],study)
    # Strict combined coverage: a word must have a known lemma, one chosen Sarf field and one chosen Nahw field.
    chosen_sarf=f'sarf_{args.sarf_field}'; chosen_nahw=f'nahw_{args.nahw_field}'
    strict_known=[]; strict_selected=[]
    for i,t in enumerate(tokens):
        lemma=set(t['lemma']); sarf=set(t['features'].get(args.sarf_field,[])); nahw=set(t['features'].get(args.nahw_field,[]))
        has_all=bool(lemma and sarf and nahw)
        if has_all: strict_known.append(i)
        if has_all and lemma & selected_by_dimension['vocabulary_lemmas'] and sarf & selected_by_dimension[chosen_sarf] and nahw & selected_by_dimension[chosen_nahw]:
            strict_selected.append(i)
    all_n=len(tokens)
    combined={
        'selected_sarf_field':args.sarf_field,'selected_nahw_field':args.nahw_field,
        'words_total':all_n,'words_with_all_three_dimensions':len(strict_known),
        'strict_known_coverage_pct':round(len(strict_known)/all_n*100,4) if all_n else 0,
        'words_covered_by_selected_study_lists':len(strict_selected),
        'strict_selected_coverage_pct':round(len(strict_selected)/all_n*100,4) if all_n else 0,
        'interpretation':'A word counts only when it has a lemma, a value for the selected Sarf field, and a value for the selected Nahw field; selected-list coverage additionally requires each value to be in its dimension study list.'
    }
    write_csv(args.out_dir/'combined_coverage_summary.csv',['metric','value'],[[k,v] for k,v in combined.items()])
    summary_doc={
        'build':{'word_layer':str(args.word_layer),'sentence_layer':str(args.sentence_layer),'quranic_csv':str(args.quranic_csv),'written_word_tokens':all_n},
        'settings':{'target_coverage_pct':args.target_coverage,'denominator':args.denominator,'slowdown_window':args.slowdown_window,'slowdown_threshold_percentage_points':args.slowdown_threshold,'sarf_field':args.sarf_field,'nahw_field':args.nahw_field,'study_sizes':sizes},
        'dimensions':summaries,'combined_strict_coverage':combined,
        'quality':{'dimensions':len(data_quality),'word_tokens':all_n,'tokens_with_treebank_segments':sum(t['has_treebank_segments'] for t in tokens)}
    }
    (args.out_dir/'coverage_summary.json').write_text(json.dumps(summary_doc,ensure_ascii=False,indent=2),encoding='utf-8')
    (args.out_dir/'coverage_curves.html').write_text(chart_html(chart,'Quran vocabulary, Sarf and Nahw coverage curves'),encoding='utf-8')
    print(json.dumps({'words':all_n,'dimensions':len(summaries),'target_pct':args.target_coverage,'combined':combined,'quality_rows':len(data_quality)},ensure_ascii=False,indent=2))

if __name__=='__main__': main()
