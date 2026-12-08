#!/usr/bin/env python3
"""Rebuild all four legacy Excel deliverables with artifact_tool from canonical data."""
from __future__ import annotations
import argparse, csv, json, re, os, subprocess, sys, time
from collections import Counter, defaultdict
from pathlib import Path
from artifact_tool import Workbook, SpreadsheetFile
from workbook_fingerprint import write_manifest

ROOT=Path(__file__).resolve().parents[1]
FREQ=ROOT/"output"/"frequency"/"csv"
STATIC=ROOT/"publishing"/"blueprints"/"workbook_static_sheets.json"
OUT=ROOT/"output"/"publishing"/"xlsx"
OUT.mkdir(parents=True, exist_ok=True)
static=json.loads(STATIC.read_text(encoding="utf-8"))

def csv_rows(name):
    with (FREQ/name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def num(v):
    if v is None or v=="":
        return None
    try:
        f=float(v)
        return int(f) if f.is_integer() else f
    except Exception:
        return v

def clean_rows(headers, rows):
    result=[headers]
    for row in rows:
        result.append([num(x) if isinstance(x,str) and x.strip()!="" else x for x in row])
    return result

def read_rows(name):
    with (FREQ/name).open(encoding="utf-8-sig", newline="") as f:
        dr=csv.DictReader(f)
        return list(dr)

def sum_freq(rs, field="frequency"):
    return sum(int(float(r.get(field,0) or 0)) for r in rs)

def bundle_rows():
    p=ROOT/"output"/"analysis"/"quran-verb-form-occurrences.csv"
    groups=defaultdict(lambda: {"count":0,"ayahs":set(),"surahs":set()})
    with p.open(encoding="utf-8-sig",newline="") as f:
        for r in csv.DictReader(f):
            vals=[r.get(k,"") or "-" for k in ("form","aspect","voice","person","gender","number","mood")]
            key=tuple(vals)
            g=groups[key]
            g["count"]+=1
            word=r.get("word","")
            bits=word.split(":")
            if len(bits)>=2:
                g["ayahs"].add(":".join(bits[:2]))
                g["surahs"].add(bits[0])
    total=sum(g["count"] for g in groups.values())
    data=[]
    for key,g in groups.items():
        label=" | ".join(key)
        data.append((g["count"],label,key,g))
    data.sort(key=lambda x:(-x[0],x[1]))
    cum=0
    out=[]
    for rank,(count,label,key,g) in enumerate(data,1):
        cum+=count
        out.append([rank,label,count,count/total*100,cum,cum/total*100,count,len(g["ayahs"]),len(g["surahs"])])
    return ["rank","feature_bundle","frequency","percentage","cumulative_frequency","cumulative_percentage","unique_word_positions","unique_ayahs","unique_surahs"],out

def csv_sheet_rows(filename, headers=None, aliases=None, transforms=None, limit=None):
    rs=read_rows(filename)
    if limit is not None: rs=rs[:limit]
    aliases=aliases or {}
    transforms=transforms or {}
    if headers is None:
        headers=list(rs[0].keys()) if rs else []
    data=[]
    for r in rs:
        row=[]
        for h in headers:
            src=aliases.get(h,h)
            value=r.get(src,"")
            if h in transforms: value=transforms[h](r,value)
            row.append(num(value) if isinstance(value,str) and value.strip()!="" else value)
        data.append(row)
    return [headers]+data

def add_sheet(wb,name,matrix,table_name=None, widths=None):
    sh=wb.worksheets.add(name)
    if not matrix:
        matrix=[["No data"]]
    # Chunk writes keep Arabic/UTF-8 payloads below the RPC transport limit
    # while still using artifact_tool for all workbook cell authoring.
    write_block=1000
    for start in range(0,len(matrix),write_block):
        part=matrix[start:start+write_block]
        sh.get_range_by_indexes(start,0,len(part),len(matrix[0])).values=part
    sh.freeze_panes.freeze_rows(1)
    header_end=col_letter(len(matrix[0]))
    # Keep all formatting requests off very large Arabic sheets: range-style calls
    # cause an artifact_tool engine crash at this scale. The complete data remain.
    if len(matrix) <= 5000:
        sh.get_range(f"A1:{header_end}1").format={
            "fill":"#164E63",
            "font":{"bold":True,"color":"#FFFFFF","size":10},
            "horizontal_alignment":"center",
            "vertical_alignment":"center",
            "wrap_text":True,
            "row_height":30
        }
        if len(matrix)>1:
            sh.get_range(f"A2:{header_end}{len(matrix)}").format.wrap_text=True
        if widths:
            for col,width in widths.items():
                sh.get_range(f"{col}:{col}").format.column_width=width
        else:
            for i,h in enumerate(matrix[0],1):
                col=col_letter(i)
                width=min(max(12,len(str(h))+2),28)
                if any(k in str(h).lower() for k in ("arabic","surface","lemma","root","definition","interpretation","meaning","example","label","topic","rule")):
                    width=min(max(width,22),34)
                sh.get_range(f"{col}:{col}").format.column_width=width
        # Percentage fields are represented as percentage points, e.g. 63.78 means 63.78%.
        for ci,h in enumerate(matrix[0],1):
            if any(k in str(h).lower() for k in ("percentage","pct","cumulative_pct")):
                col=col_letter(ci)
                sh.get_range(f"{col}2:{col}{len(matrix)}").format.number_format='0.00"%"'
    if False and table_name and 1 < len(matrix) <= 2000:
        sh.tables.add(f"A1:{header_end}{len(matrix)}",True,table_name)
    return sh

def col_letter(n):
    s=""
    while n:
        n,rem=divmod(n-1,26)
        s=chr(65+rem)+s
    return s

def feature_metrics_sheet():
    # Recompute metrics from current pipeline rather than retaining stale workbook numbers.
    rows=static["Quranic_Arabic_Data_Analysis.xlsx"]["Metrics"]
    surface=read_rows("vocabulary_surface_frequency.csv")
    lemma=read_rows("vocabulary_lemma_frequency.csv")
    root=read_rows("vocabulary_root_frequency.csv")
    forms=read_rows("sarf_verb_form_frequency.csv")
    relations=read_rows("nahw_relationship_complete_qac.csv")
    roles=read_rows("nahw_all_masaq_roles.csv")
    thresholds=read_rows("18_vocabulary_surface_coverage_thresholds.csv")
    vals={
      "QUL WBW word entries":sum_freq(surface),
      "Distinct surface types":len(surface),
      "Surface forms for 50%":next((r["distinct_surface_forms_required"] for r in thresholds if r["target_coverage_pct"]=="50"),""),
      "Surface forms for 60%":next((r["distinct_surface_forms_required"] for r in thresholds if r["target_coverage_pct"]=="60"),""),
      "Surface forms for 70%":next((r["distinct_surface_forms_required"] for r in thresholds if r["target_coverage_pct"]=="70"),""),
      "Surface forms for 80%":next((r["distinct_surface_forms_required"] for r in thresholds if r["target_coverage_pct"]=="80"),""),
      "Surface forms for 85%":next((r["distinct_surface_forms_required"] for r in thresholds if r["target_coverage_pct"]=="85"),""),
      "Surface forms for 90%":next((r["distinct_surface_forms_required"] for r in thresholds if r["target_coverage_pct"]=="90"),""),
      "Surface forms for 95%":next((r["distinct_surface_forms_required"] for r in thresholds if r["target_coverage_pct"]=="95"),""),
      "QUL lemma mappings":sum_freq(lemma),
      "QUL root mappings":sum_freq(root),
      "QAC verb stems":sum_freq(forms),
      "QAC Nahw relations":sum_freq(relations),
      "MASAQ role annotations":sum_freq(roles),
    }
    matrix=[rows[0]]
    for r in rows[1:]:
        metric=r[0]
        if metric in vals:
            matrix.append([metric,str(vals[metric]),r[2]])
        else:
            matrix.append(r)
    return matrix

def masaq_sheets():
    p=ROOT/"data"/"Quranic"/"MASAQ.csv"
    case=Counter()
    marker=Counter()
    cross=defaultdict(Counter)
    total=0
    nonnull_case=0
    nonnull_marker=0
    with p.open(encoding="utf-8-sig",newline="") as f:
        for r in csv.DictReader(f):
            total+=1
            c=(r.get("Case_Mood") or "").strip()
            m=(r.get("Case_Mood_Marker") or "").strip()
            if c:
                case[c]+=1; nonnull_case+=1
            if m:
                marker[m]+=1; nonnull_marker+=1
            if c and m: cross[c][m]+=1
    case_order=sorted(case.items(),key=lambda x:(-x[1],x[0]))
    inflected={"NOMINATIVE","ACCUSATIVE","GENITIVE","JUSSIVE"}
    inf_n=sum(case.get(k,0) for k in inflected)
    case_matrix=[["Rank","MASAQ Case_Mood","Frequency","% of all MASAQ rows","% of non-null Case_Mood rows","% of inflected states only (NOM/ACC/GEN/JUS)"]]
    for i,(label,n) in enumerate(case_order,1):
        case_matrix.append([i,label,n,n/total*100,n/nonnull_case*100 if nonnull_case else 0,n/inf_n*100 if label in inflected and inf_n else 0])
    marker_order=sorted(marker.items(),key=lambda x:(-x[1],x[0]))
    pretty={
      "KASRA":"Kasrah case/mood marker","FATHA":"Fathah case/mood marker","DHAMMA":"Dammah case/mood marker",
      "SUKUN":"Sukoon marker","NUN":"Nun ending","DEL_NUN":"Nun deletion","YAA":"Ya ending",
      "WAW":"Waw ending","ALIF":"Alif ending","IMP_DHAMMA":"Implied Dammah","IMP_FATHA":"Implied Fathah",
      "IMP_KASRA":"Implied Kasrah","FATHA_DIPTOTE":"Fathah on diptote","DEL_VOWEL":"Weak-vowel deletion"
    }
    marker_matrix=[["Rank","Marker","Interpretation","Frequency","% of non-null marker annotations","Cumulative frequency","Cumulative %"]]
    cum=0
    for i,(label,n) in enumerate(marker_order,1):
        cum+=n
        marker_matrix.append([i,label,pretty.get(label,"Source marker label"),n,n/nonnull_marker*100 if nonnull_marker else 0,cum,cum/nonnull_marker*100 if nonnull_marker else 0])
    markers=["SUKUN","FATHA","KASRA","DHAMMA","NUN","DEL_NUN","YAA","IMP_DHAMMA","IMP_FATHA","WAW","IMP_KASRA","FATHA_DIPTOTE","DEL_VOWEL","ALIF"]
    cross_matrix=[["Case_Mood"]+markers]
    for label,_ in case_order:
        cross_matrix.append([label]+[cross[label].get(m,0) for m in markers])
    return case_matrix,marker_matrix,cross_matrix

def case_mood_workbook():
    static_w=static["Quranic_Arabic_Irab_Case_and_Mood_Analysis.xlsx"]
    case=read_rows("qac_nominal_case_frequency.csv")
    c_map={"NOM":"Raf‘ / Nominative","ACC":"Nasb / Accusative","GEN":"Jarr / Genitive"}
    case_m=[["Rank","QAC tag","Arabic grammar state","Frequency","Percentage of labelled noun cases","Cumulative frequency","Cumulative %"]]
    for r in case:
        case_m.append([num(r["rank"]),r["nominal_case"],c_map.get(r["nominal_case"],r["nominal_case"]),num(r["frequency"]),num(r["percentage"]),num(r["cumulative_frequency"]),num(r["cumulative_percentage"])])
    moods=read_rows("04d_fiil_mood_frequency_imperfect_only.csv")
    mood_m=[["Rank","QAC mood","Arabic grammar state","Frequency","Percentage of imperfect verb occurrences","Cumulative frequency","Cumulative %"]]
    mood_map={"INDICATIVE (default)":"Marfu‘ / Indicative","JUS":"Majzum / Jussive","SUBJ":"Mansub / Subjunctive"}
    for r in moods:
        mood_m.append([num(r["rank"]),r["verb_mood"],mood_map.get(r["verb_mood"],r["verb_mood"]),num(r["frequency"]),num(r["percentage_of_imperfect_verb_occurrences"]),num(r["cumulative_frequency"]),num(r["cumulative_percentage"])])
    c,m,x=masaq_sheets()
    return {
      "Read Me":static_w["Read Me"],
      "QAC Noun Cases":case_m,
      "QAC Verb Mood":mood_m,
      "MASAQ Case Mood":c,
      "MASAQ Markers":m,
      "Status x Marker":x,
      "Signs Reference":static_w["Signs Reference"],
      "Course Map":static_w["Course Map"],
      "Worked Examples":static_w["Worked Examples"],
    }

def make_data_analysis():
    surface=csv_sheet_rows("vocabulary_surface_frequency.csv",
      ["rank","surface_form_uthmani","frequency","pct_of_quranic_word_tokens","cumulative_frequency","cumulative_pct","unique_ayahs","unique_surahs"])
    lemma=csv_sheet_rows("vocabulary_lemma_frequency.csv",
      ["rank","lemma_arabic","lookup_or_normalized","frequency","pct_of_mapped_occurrences","cumulative_frequency","cumulative_pct","unique_word_locations"])
    root=csv_sheet_rows("vocabulary_root_frequency.csv",
      ["rank","root_arabic","lookup_or_normalized","frequency","pct_of_mapped_occurrences","cumulative_frequency","cumulative_pct","unique_word_locations"],
      aliases={"lookup_or_normalized":"root_transliteration"})
    forms=csv_sheet_rows("sarf_verb_form_frequency.csv",
      ["rank","verb_form","frequency","percentage_of_verb_occurrences","cumulative_frequency","cumulative_percentage","unique_word_positions","unique_ayahs","unique_surahs"])
    fh,fr=bundle_rows()
    relations=csv_sheet_rows("nahw_relationship_complete_qac.csv",
      ["rank","original_relationship_label","arabic_label","source_relation_id","frequency","percentage_of_observed_relation_instances","cumulative_frequency","cumulative_percentage","unique_word_positions","unique_ayahs","ayah_incidence_pct","unique_surahs","virtual_or_unlocated_nodes","status"])
    masaq=csv_sheet_rows("nahw_all_masaq_roles.csv",
      ["rank","masaq_role_code","english_definition","arabic_definition","frequency","percentage_of_observed_role_instances","cumulative_frequency","cumulative_percentage","unique_ayahs","ayah_incidence_pct","unique_surahs","status"])
    # De-duplicate topic data across the four original workbook deliverables:
    # surface word frequencies live only in Quranic_Vocabulary_Frequency.xlsx;
    # Sarf/Nahw tables live only in Quranic_Sarf_Nahw_Frequency.xlsx.
    # This workbook therefore owns QUL lemma/root mappings plus metrics and notes.
    notes = static["Quranic_Arabic_Data_Analysis.xlsx"]["Notes"] + [
      ["Workbook organization", "Surface Words are in Quranic_Vocabulary_Frequency.xlsx; Sarf/Nahw datasets are in Quranic_Sarf_Nahw_Frequency.xlsx. Each analytical table is published once."]
    ]
    return {
      "QUL Lemmas":lemma,
      "QUL Roots":root,
      "Metrics":feature_metrics_sheet(),
      "Notes":notes
    }

def make_sarf_nahw():
    forms=csv_sheet_rows("sarf_verb_form_frequency.csv",
      ["rank","verb_form","frequency","percentage_of_verb_occurrences","cumulative_frequency","cumulative_percentage","unique_word_positions","unique_ayahs","unique_surahs"])
    fh,fr=bundle_rows()
    relations=csv_sheet_rows("nahw_relationship_complete_qac.csv",
      ["rank","original_relationship_label","arabic_label","source_relation_id","frequency","percentage_of_observed_relation_instances","cumulative_frequency","cumulative_percentage","unique_word_positions","unique_ayahs","ayah_incidence_pct","unique_surahs","virtual_or_unlocated_nodes","status"])
    masaq=csv_sheet_rows("nahw_all_masaq_roles.csv",
      ["rank","masaq_role_code","english_definition","arabic_definition","frequency","percentage_of_observed_role_instances","cumulative_frequency","cumulative_percentage","unique_ayahs","ayah_incidence_pct","unique_surahs","status"])
    return {"Sarf Verb Forms":forms,"Sarf Feature Bundles":[fh]+fr,
            "QAC Nahw Relations":relations,"MASAQ Nahw Roles":masaq}

def export_vocabulary_streaming():
    """Stream the 21k-row Arabic surface table to artifact_tool in small batches."""
    wb=Workbook.create()
    sh=wb.worksheets.add("Surface Word Frequency")
    headers=["rank","surface_form_uthmani","frequency","pct_of_quranic_word_tokens",
             "cumulative_frequency","cumulative_pct","unique_ayahs","unique_surahs"]
    sh.get_range_by_indexes(0,0,1,len(headers)).values=[headers]
    csv_path=FREQ/"vocabulary_surface_frequency.csv"
    chunk=[]
    start_row=1
    total=0
    with csv_path.open(encoding="utf-8-sig",newline="") as f:
        for r in csv.DictReader(f):
            chunk.append([
                int(r["rank"]), r["surface_form_uthmani"], int(r["frequency"]),
                float(r["pct_of_quranic_word_tokens"]), int(r["cumulative_frequency"]),
                float(r["cumulative_pct"]), int(r["unique_ayahs"]), int(r["unique_surahs"])
            ])
            if len(chunk)>=1000:
                sh.get_range_by_indexes(start_row,0,len(chunk),len(headers)).values=chunk
                start_row+=len(chunk); total+=len(chunk); chunk=[]
        if chunk:
            sh.get_range_by_indexes(start_row,0,len(chunk),len(headers)).values=chunk
            total+=len(chunk)
    sh.freeze_panes.freeze_rows(1)
    out=OUT/"Quranic_Vocabulary_Frequency.xlsx"
    tmp=OUT/"Quranic_Vocabulary_Frequency.tmp.xlsx"
    SpreadsheetFile.export_xlsx(wb).save(str(tmp))
    os.replace(tmp,out)
    print("EXPORTED",out.name,out.stat().st_size,"sheets",1,"data_rows",total)
    manifest=write_manifest()
    print("WROTE workbook source manifest with",len(manifest["inputs"]),"input files")


def export_book(filename, sheets):
    wb=Workbook.create()
    for idx,(name,matrix) in enumerate(sheets.items(),1):
        tablename="T"+str(idx)+"_"+re.sub(r"[^A-Za-z0-9]","",name)[:20]
        add_sheet(wb,name,matrix,tablename)
    out=OUT/filename
    tmp=OUT/(out.stem+".tmp"+out.suffix)
    SpreadsheetFile.export_xlsx(wb).save(str(tmp))
    os.replace(tmp,out)
    print("EXPORTED",out.name, out.stat().st_size, "sheets",len(sheets))

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--only-vocabulary", action="store_true",
                    help="Build only the large Arabic surface-vocabulary workbook in a fresh artifact_tool process.")
    ap.add_argument("--skip-vocabulary", action="store_true",
                    help="Build the three smaller workbooks, leaving the large vocabulary workbook for a fresh process.")
    args=ap.parse_args()
    if args.only_vocabulary:
        export_vocabulary_streaming()
        return
    if not args.skip_vocabulary:
        script=str(Path(__file__).resolve())
        subprocess.run([sys.executable,script,"--skip-vocabulary"],cwd=ROOT,check=True)
        time.sleep(8)
        subprocess.run([sys.executable,script,"--only-vocabulary"],cwd=ROOT,check=True)
        return
    export_book("Quranic_Arabic_Data_Analysis.xlsx",make_data_analysis())
    export_book("Quranic_Arabic_Irab_Case_and_Mood_Analysis.xlsx",case_mood_workbook())
    export_book("Quranic_Sarf_Nahw_Frequency.xlsx",make_sarf_nahw())
    if not args.skip_vocabulary:
        export_vocabulary_streaming()

if __name__=="__main__":
    main()
