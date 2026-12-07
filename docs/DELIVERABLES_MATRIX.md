# Deliverables-to-generator matrix

| Deliverable family | Output location | Generator | Status |
|---|---|---|---|
| Normalized WBW | `build/indopak-nastaleeq-wbw-normalized.json` | `pipeline/01_normalize.py` | Regenerated; byte-identical to supplied normalized input |
| Grammar word/sentence layers | `output/indopak-nastaleeq-*-grammar-normalized.json` | `pipeline/02_build_json.py` | Regenerated |
| Grammar validation | `output/validation-report.json` | `pipeline/03_validate_json.py` | Regenerated; 34/34 checks passed |
| Phrase tables, coverage and phrase memorization orders | `output/phrases/`, `output/memorization-order/` | `pipeline/04_phrase_analysis.py` | Included |
| Representation comparison and DB audit | `output/phrase-audit/` | `pipeline/05_representation_audit.py` | Unique phrase-analysis functionality retained |
| POS/function sequences | `output/sequences/` | `pipeline/06_sequences.py` | Included |
| Morphology, derived nouns, core frequency and source issue lists | `output/analysis/` | `pipeline/07_analysis.py` | Included |
| Lexicon tables | `output/lexicon/` | `pipeline/08_lexicon_tables.py` | Included |
| Syntax tables | `output/syntax/` | `pipeline/09_syntax_tables.py` | Included |
| Reading and memorization tables | `output/reading/`, `output/memorization-order/` | `pipeline/10_reading_tables.py` | Included |
| QAC/MASAQ/QUL frequency package | `output/frequency/csv/` | `modules/reproducible_analysis/` | Source scripts adapted to canonical data tree |
| Three unique legacy Frequency Pack tables | `output/frequency/csv/` | `build_legacy_qac_tables.py` | Regenerated; byte-hash baselines verified |
| Complete analysis + Ism DOCX | `output/reports/` | `build_reports_from_csvs.py` | Included; generation part of Stage 11 |
| Phrase chunk tables (16 CSVs) | `output/chunks/csv/` | `modules/phrase_chunks/` | Included; heavy build; run Stage 12 |
| Chunk curriculum report DOCX | `output/reports/` | `build_curriculum_audit_report.py` | Included; generation part of Stage 12 |\n| Chunk query example | `modules/phrase_chunks/examples/select_chunks.py` | Standard-library CSV reader | Retained; filters occurrences by chunk family and/or surah |
| Coverage rankings/curves/study plan | `output/coverage/` | `modules/coverage_planner/coverage_planner.py` | Reimplemented from spec; not original source recovered |
| Core tables validation | `output/tables-validation-report.json` | `pipeline/14_validate_tables.py` | Included |
| Query docs and examples | `docs/QUESTIONS.md`, `docs/examples/` | `pipeline/15_docs.py` | Included |
| Curated narrative DOCX/PDF/XLSX books | `output/reports/curated_books/` | Copied from `assets/curated_deliverables/` | Preserved artifacts; not regenerated |
| PDF exports of generated DOCX | `output/reports/*.pdf` | LibreOffice through `build_curated_reports.py` | Optional when LibreOffice is installed |
| Query self-tests | terminal result | `queries/_self_test.py` | Included |
