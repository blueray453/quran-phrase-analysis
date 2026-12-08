#!/usr/bin/env python3
"""Regenerate all authored DOCX books from editable masters and current pipeline CSV/JSON outputs.

The master DOCX files are the editable narrative/teaching source. The script refreshes
data-backed tables from the canonical generated outputs, retaining document styles,
section layout, authored explanations, examples and instructional tables.
"""
from __future__ import annotations
import csv, json, sys
from pathlib import Path
from docx import Document

ROOT = Path(__file__).resolve().parents[1]
MASTER = ROOT / "publishing" / "templates" / "docx"
OUT = ROOT / "output" / "publishing" / "docx"
FREQ = ROOT / "output" / "frequency" / "csv"
ANALYSIS = ROOT / "output" / "analysis"

def rows(rel: str):
    p = FREQ / rel
    with p.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def analysis_rows(rel: str):
    p = ANALYSIS / rel
    with p.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def fmt_int(v):
    try: return f"{int(float(v)):,}"
    except Exception: return str(v)

def fmt_pct(v, decimals=2):
    try: return f"{float(v):.{decimals}f}%"
    except Exception: return str(v)

def val(row, key, default=""):
    return row.get(key, default)

def replace_table_body(table, data_rows):
    """Replace body values while retaining the source header and existing table layout."""
    if not table.rows:
        return
    ncols = len(table.rows[0].cells)
    capacity = max(0, len(table.rows) - 1)
    if len(data_rows) > capacity:
        raise ValueError(
            f"Table has capacity for {capacity} data rows but generator supplied "
            f"{len(data_rows)}; refusing to silently truncate generated content. "
            "Expand the authored master table or explicitly define a top-N output."
        )
    use = data_rows
    for ridx in range(capacity):
        rowvals = use[ridx] if ridx < len(use) else []
        cells = table.rows[ridx + 1].cells
        for cidx in range(ncols):
            text = str(rowvals[cidx]) if cidx < len(rowvals) and rowvals[cidx] is not None else ""
            cells[cidx].text = text

def label_map(values, mapping=None):
    mapping = mapping or {}
    return mapping.get(values, values)

def docx_complete():
    out = []
    # T05: update scope numbers while keeping the denominator of each population explicit.
    surface = rows("vocabulary_surface_frequency.csv")
    lemmas = rows("vocabulary_lemma_frequency.csv")
    roots = rows("vocabulary_root_frequency.csv")
    forms = rows("sarf_verb_form_frequency.csv")
    qac_rel = rows("nahw_relationship_complete_qac.csv")
    masaq = rows("nahw_all_masaq_roles.csv")
    def sum_col(rs, key="frequency"):
        return sum(int(float(r.get(key, 0) or 0)) for r in rs)
    surface_n = sum_col(surface)
    lemma_n = sum_col(lemmas)
    root_n = sum_col(roots)
    verb_n = sum_col(forms)
    rel_n = sum_col(qac_rel)
    masaq_n = sum_col(masaq)
    t5 = [
        ["QUL surface WBW word-token entries", fmt_int(surface_n), fmt_int(surface_n), "Primary denominator for surface-form frequency."],
        ["QUL lemma-mapped occurrences", fmt_int(lemma_n), fmt_int(surface_n), "Mapped lemma population only; do not treat as all WBW tokens."],
        ["QUL root-mapped occurrences", fmt_int(root_n), fmt_int(surface_n), "Mapped root population only; do not treat as all WBW tokens."],
        ["QAC annotated verb-stem occurrences", fmt_int(verb_n), fmt_int(verb_n), "QAC-derived verb population; unmarked/default categories are retained."],
        ["QAC observed dependency-relation instances", fmt_int(rel_n), fmt_int(rel_n), "QAC dependency relation population."],
        ["MASAQ syntactic-role annotations", fmt_int(masaq_n), fmt_int(masaq_n), "Separate MASAQ annotation population; not interchangeable with QAC relations."]
    ]
    thresholds = rows("18_vocabulary_surface_coverage_thresholds.csv")
    t6 = [[fmt_pct(r["target_coverage_pct"],0), fmt_int(r["distinct_surface_forms_required"])] for r in thresholds]
    t7 = [[fmt_int(r["rank"]),r["surface_form_uthmani"],fmt_int(r["frequency"]),fmt_pct(r["pct_of_quranic_word_tokens"],3),fmt_int(r["unique_ayahs"]),fmt_int(r["unique_surahs"])] for r in surface[:15]]
    t8 = [[fmt_int(r["rank"]),r["lemma_arabic"],fmt_int(r["frequency"]),fmt_pct(r["pct_of_mapped_occurrences"],3)] for r in lemmas[:15]]
    t9 = [[fmt_int(r["rank"]),r["root_arabic"],r["root_transliteration"],fmt_int(r["frequency"]),fmt_pct(r["pct_of_mapped_occurrences"],3)] for r in roots[:12]]
    t10 = [[fmt_int(r["rank"]),r["verb_form"],fmt_int(r["frequency"]),fmt_pct(r["percentage_of_verb_occurrences"],2),fmt_pct(r["cumulative_percentage"],2)] for r in forms[:11]]
    properties = rows("04a_fiil_properties_frequency.csv")
    byprop = {}
    for r in properties:
        byprop.setdefault(r["property"], []).append(r)
    def prop_rows(name, label_col="value_label"):
        return [[r[label_col],fmt_int(r["frequency"]),fmt_pct(r["percentage_within_property"],2),fmt_int(r["unique_ayahs"]),fmt_int(r["unique_surahs"])] for r in byprop.get(name, [])]
    t11 = prop_rows("Aspect / tense")
    t12 = prop_rows("Voice")
    t13 = prop_rows("Person")
    t14 = prop_rows("Gender")
    t15 = prop_rows("Number")
    moods = [r for r in properties if r["property"] == "Mood (IMPF only)"]
    t16 = [[r["value_label"], {"Indicative / Marfu‘ (defaulted when unmarked)":"Marfu‘ (مرفوع)","Jussive / Majzum":"Majzum (مجزوم)","Subjunctive / Mansub":"Mansub (منصوب)"}.get(r["value_label"],""),fmt_int(r["frequency"]),fmt_pct(r["percentage_within_property"],2)] for r in moods]
    derived = rows("sarf_derived_noun_frequency.csv")
    t17 = [[r["derived_noun_category"],fmt_int(r["frequency"]),fmt_pct(r["percentage"],2)] for r in derived]
    cases = rows("qac_nominal_case_frequency.csv")
    c_map = {"NOM":"Marfu‘ / Raf‘","ACC":"Mansub / Nasb","GEN":"Majrur / Jarr"}
    t19 = [[c_map.get(r["nominal_case"],r["nominal_case"]),fmt_int(r["frequency"]),fmt_pct(r["percentage"],2)] for r in cases]
    spans = rows("15_available_source_phrase_span_frequency.csv")
    t24 = [[r["source_label_english"],r["source_label_arabic"],fmt_int(r["source_span_count"]),fmt_pct(r["pct_of_annotated_constituent_spans"],2),fmt_int(r["unique_ayahs"]),fmt_int(r["unique_surahs"])] for r in spans[:6]]
    t25 = [[fmt_int(r["rank"]),r["masaq_role_code"],r["english_definition"],fmt_int(r["frequency"]),fmt_pct(r["percentage_of_observed_role_instances"],2)] for r in masaq[:12]]
    mappings = {5:t5,6:t6,7:t7,8:t8,9:t9,10:t10,11:t11,12:t12,13:t13,14:t14,15:t15,16:t16,17:t17,19:t19,24:t24,25:t25}
    return mappings

def docx_ism():
    # Tables 2-12 in the Quantitative Ism report are derived from the current QAC/MASAQ tables.
    evidence = rows("27_qac_ism_definiteness_evidence_distribution.csv")
    overlap = rows("28_qac_ism_definiteness_marker_overlap.csv")
    gender = rows("24_qac_ism_gender_distribution.csv")
    number = rows("24_qac_ism_number_distribution.csv")
    cases = rows("29_qac_ism_case_distribution_summary.csv")
    family = rows("31_masaq_ism_family_distribution.csv")
    decline = rows("32_masaq_ism_declineability_labels.csv")
    case_mood = rows("33_masaq_ism_case_mood_labels.csv")
    markers = rows("34_masaq_ism_case_marker_labels.csv")
    possessive = rows("35_masaq_ism_possessive_construct.csv")
    coverage = rows("37_masaq_ism_definiteness_marker_coverage.csv")
    def all_ism(rs):
        return [r for r in rs if r.get("QAC_POS_or_ALL") in ("ALL_ISM","ALL")]
    # Executive table uses figures supported by this run.
    def find_evidence(prefix):
        return next((r for r in evidence if r["evidence_class"].startswith(prefix)), None)
    inde = find_evidence("Explicit INDEF")
    al = next((r for r in coverage if r["marker_or_feature"].startswith("Al- article")), None)
    all_den = int(float(all_ism(gender)[0]["denominator"])) if all_ism(gender) else 40778
    case_den = int(float(cases[0]["all_Ism_denominator"])) if cases else all_den
    masaq_ism_n = sum(int(float(r["frequency"])) for r in family)
    t1 = [
        ["QAC broad Ism population",f"{fmt_int(all_den)} unique Ism word positions","Source-defined QAC Ism set; not the entire Quran token count."],
        ["Explicit INDEF evidence",fmt_int(inde["unique_word_positions"]) if inde else "—",fmt_pct(inde["pct_of_unique_Ism_word_positions"],2) if inde else "Not available"],
        ["Explicit al- prefix evidence",fmt_int(al["unique_Ism_word_positions"]) if al else "—","Segment/morphology evidence; not equivalent to every definiteness label."],
        ["QAC case-marked subset",fmt_int(cases[0]["case_marked_denominator"]) if cases else "—","Denominator for the three case distributions."],
        ["MASAQ Ism stem population",fmt_int(masaq_ism_n),"Separate MASAQ stem-level population; not directly aligned to QAC word positions."],
        ["Interpretation boundary","QAC and MASAQ retained separately","Evidence classes and annotation systems are not interchangeable."]
    ]
    t2 = [[r["evidence_class"],fmt_int(r["unique_word_positions"]),fmt_pct(r["pct_of_unique_Ism_word_positions"],2)] for r in evidence]
    t3 = [[r["overlap_pair"],fmt_int(r["unique_word_positions"])] for r in overlap]
    t4 = [[r["QAC_POS_or_ALL"],r["label"],fmt_int(r["frequency"]),fmt_pct(r["pct_within_denominator"],2),fmt_int(r["denominator"])] for r in gender]
    t5 = [[r["QAC_POS_or_ALL"],r["label"],fmt_int(r["frequency"]),fmt_pct(r["pct_within_denominator"],2),fmt_int(r["denominator"])] for r in number]
    t6 = [[r["case_state"],fmt_int(r["frequency"]),fmt_pct(r["pct_of_all_Ism_stem_rows"],2),fmt_pct(r["pct_of_case_marked_subset"],2)] for r in cases]
    t7 = [[r["Ism_family"],fmt_int(r["frequency"]),fmt_pct(r["pct_of_MASAQ_Ism_stem_rows"],2)] for r in family]
    t8 = [[r["Invariable_Declinable"],fmt_int(r["frequency"]),fmt_pct(r["pct_of_MASAQ_Ism_stem_rows"],2)] for r in decline]
    t9 = [[r["Case_Mood"],fmt_int(r["frequency"]),fmt_pct(r["pct_of_MASAQ_Ism_stem_rows"],2)] for r in case_mood]
    t10 = [[r["Case_Mood_Marker"],fmt_int(r["frequency"]),fmt_pct(r["pct_of_MASAQ_Ism_stem_rows"],2)] for r in markers]
    t11 = [[r["Possessive_Construct"],fmt_int(r["frequency"]),fmt_pct(r["pct_of_MASAQ_Ism_stem_rows"],2)] for r in possessive]
    t12 = [[r["marker_or_feature"],fmt_int(r["unique_Ism_word_positions"]),r["interpretation"]] for r in coverage]
    return {1:t1,2:t2,3:t3,4:t4,5:t5,6:t6,7:t7,8:t8,9:t9,10:t10,11:t11,12:t12}

def docx_curriculum_addendum():
    cases = rows("qac_nominal_case_frequency.csv")
    moods = rows("04d_fiil_mood_frequency_imperfect_only.csv")
    c_map = {"NOM":"Nominative / Raf‘","ACC":"Accusative / Nasb","GEN":"Genitive / Jarr"}
    t12 = []
    for r in cases:
        t12.append(["QAC / nominal case", c_map.get(r["nominal_case"],r["nominal_case"]), fmt_int(r["frequency"]), fmt_pct(r["percentage"],2)])
    for r in moods:
        t12.append(["QAC / imperfect-verb mood", r["verb_mood"], fmt_int(r["frequency"]), fmt_pct(r["percentage_of_imperfect_verb_occurrences"],2)])
    return {12:t12}

def docx_studio_product():
    surface = rows("vocabulary_surface_frequency.csv")
    thresholds = rows("18_vocabulary_surface_coverage_thresholds.csv")
    forms = rows("sarf_verb_form_frequency.csv")
    rels = rows("nahw_relationship_complete_qac.csv")
    verbs_n = sum(int(float(r["frequency"])) for r in forms)
    rel_n = sum(int(float(r["frequency"])) for r in rels)
    t7 = [
        ["QUL Uthmani word-by-word",fmt_int(sum(int(float(r["frequency"])) for r in surface))+" word-token entries","Primary basis for individual surface-form frequency."],
        ["QAC Treebank export","139,376 rows / 43 columns","Treebank data includes structural rows; word positions must be regrouped."],
        ["QAC v0.4 morphology","128,219 segments","Morphological segmentation cross-check; source file is preserved."],
        ["QAC verb stems",fmt_int(verbs_n)+" occurrences","Verb properties are calculated over the annotated verb population."],
        ["QAC dependency relations",fmt_int(rel_n)+" instances","Relation instances are not MASAQ syntactic-role annotations."],
        ["MASAQ source","157,676 source rows","Separate system; 110,886 observed role annotations in frequency output."]
    ]
    t8 = [[fmt_pct(r["target_coverage_pct"],0),fmt_int(r["distinct_surface_forms_required"]),fmt_pct(r["actual_coverage_pct"],2)] for r in thresholds]
    t9 = [[r["verb_form"],fmt_int(r["frequency"]),fmt_pct(r["percentage_of_verb_occurrences"],2),fmt_pct(r["cumulative_percentage"],2)] for r in forms]
    t10 = [[r["original_relationship_label"],r["arabic_label"],fmt_int(r["frequency"]),fmt_pct(r["percentage_of_observed_relation_instances"],2),fmt_int(r["unique_ayahs"])] for r in rels[:15]]
    return {7:t7,8:t8,9:t9,10:t10}

def update_doc(path: Path, mappings: dict[int,list[list[str]]], out: Path):
    d = Document(str(path))
    # Keep the concluding release-gate paragraph together. Without this, Word
    # can leave its final two lines alone on a mostly blank extra page.
    if path.name == "Quranic_Arabic_Complete_Grammar_and_Frequency_Analysis.docx":
        for i, paragraph in enumerate(d.paragraphs):
            if paragraph.text.startswith("Every released word/phrase/clause explanation must answer:"):
                paragraph.paragraph_format.keep_together = True
                if i > 0 and d.paragraphs[i - 1].text.startswith("Editorial acceptance rule"):
                    d.paragraphs[i - 1].paragraph_format.keep_with_next = True
                break
    for idx, data in mappings.items():
        if idx < 1 or idx > len(d.tables):
            raise ValueError(f"{path.name}: requested table {idx}, have {len(d.tables)}")
        replace_table_body(d.tables[idx-1], data)
    out.parent.mkdir(parents=True, exist_ok=True)
    d.core_properties.comments = "Regenerated by publishing/generate_documents.py from canonical Quran Annotation Platform outputs."
    d.core_properties.keywords = "Quran, Arabic, grammar, generated, reproducible"
    d.save(out)
    return len(mappings)

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    mapping_by_name = {
        "Quranic_Arabic_Complete_Grammar_and_Frequency_Analysis.docx": docx_complete(),
        "Quranic_Arabic_Curriculum_Irab_Case_and_Mood_Addendum.docx": docx_curriculum_addendum(),
        "Quranic_Arabic_Quantitative_Ism_Feature_Distributions.docx": docx_ism(),
        "Quranic_Arabic_Studio_Grammar_Architecture_Phrase_Analysis_v2.docx": {},
        "Quranic_Arabic_Studio_Revised_Curriculum_and_Product_Plan.docx": docx_studio_product(),
    }
    report = {"generated": [], "templates": []}
    for name, mapping in mapping_by_name.items():
        src = MASTER / name
        if not src.exists():
            raise FileNotFoundError(f"Missing editable narrative master: {src}")
        out = OUT / name
        n = update_doc(src, mapping, out)
        report["generated"].append({"file":name,"refreshed_tables":n,"total_tables":len(Document(str(out)).tables)})
        report["templates"].append(str(src.relative_to(ROOT)))
    (OUT.parent / "generation_manifest.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
