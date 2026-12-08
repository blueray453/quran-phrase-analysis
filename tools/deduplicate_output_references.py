#!/usr/bin/env python3
"""Replace copied reference/document files under output/ with relative symlinks.

This keeps a single canonical physical copy in data/reference/ or docs/ while
preserving the familiar Reproducible Analysis output paths.
"""
from __future__ import annotations
import argparse, os
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
REFERENCE_NAMES = [
    "01b_teaching_phrase_pattern_frequency_template.csv",
    "01c_phrase_function_frequency_template.csv",
    "02a_ism_four_properties_reference_and_status.csv",
    "02b_ism_occurrence_features_output_schema.csv",
    "02e_ism_property_value_frequency_template.csv",
    "03a_sample_ayah_phrase_chunks_al_fatiha.csv",
    "03b_ayah_phrase_chunking_rules.csv",
    "03c_full_quran_ayah_phrase_chunk_output_schema.csv",
    "04a_fiil_properties_frequency.csv",
    "04c_fiil_property_reference.csv",
    "10_traditional_grammar_architecture.csv",
    "11_ism_four_properties_complete_taxonomy.csv",
    "13_phrase_construction_taxonomy.csv",
    "14_phrase_function_taxonomy_masaq.csv",
]
DOC_NAMES = [
    "README_COMPLETE_ANALYSIS.txt",
    "README_Methodology_and_Limitations.txt",
]

def link_one(output: Path, canonical: Path) -> None:
    if not canonical.is_file():
        raise FileNotFoundError(f"Canonical reference missing: {canonical}")
    output.parent.mkdir(parents=True,exist_ok=True)
    rel=os.path.relpath(canonical, output.parent)
    if output.is_symlink():
        if os.readlink(output)==rel:
            return
        output.unlink()
    elif output.exists():
        output.unlink()
    output.symlink_to(rel)

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--root",type=Path,default=ROOT)
    a=ap.parse_args()
    base=a.root.resolve()
    out=base/"output"/"frequency"/"csv"
    refs=base/"data"/"reference"/"reproducible-analysis"
    docs=base/"docs"/"reproducible_analysis"
    for name in REFERENCE_NAMES:
        link_one(out/name,refs/name)
    for name in DOC_NAMES:
        link_one(out/name,docs/name)
    # Drop the redundant differently named alias. The canonical table is
    # sarf_verb_feature_bundle_frequency.csv and remains in this directory.
    alias=out/"04b_fiil_feature_bundle_frequency.csv"
    if alias.exists() or alias.is_symlink():
        alias.unlink()
    print(f"Canonicalized {len(REFERENCE_NAMES)+len(DOC_NAMES)} reference aliases; removed duplicate SARF alias.")

if __name__=="__main__":
    main()
