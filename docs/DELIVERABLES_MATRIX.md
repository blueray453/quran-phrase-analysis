# Deliverables-to-generator matrix

The publishing layer generates the document, workbook and PDF release from the current canonical analytical outputs. Five DOCX master files provide editable authored narrative and teaching content; scripts refresh data-backed tables. Three additional analytical reports are authored from current CSV outputs.

| Deliverable family | Output location | Generator / source | Status |
|---|---|---|---|
| Normalized WBW | `build/indopak-nastaleeq-wbw-normalized.json` | `pipeline/01_normalize.py` | Regenerated; byte-identical to supplied normalized reference |
| Grammar word/sentence layers | `output/indopak-nastaleeq-*-grammar-normalized.json` | `pipeline/02_build_json.py` | Regenerated |
| Grammar validation | `output/validation-report.json` | `pipeline/03_validate_json.py` | Regenerated; 34/34 checks passed |
| Phrase tables and coverage | `output/phrases/` | `pipeline/04_phrase_analysis.py` | Regenerated in normalized and exact-diacritics modes |
| Representation comparison and DB audit | `output/phrase-audit/` | `pipeline/05_representation_audit.py` | Unique phrase-analysis functionality retained |
| POS/function sequences | `output/sequences/` | `pipeline/06_sequences.py` | Regenerated |
| Morphology and source issue analysis | `output/analysis/` | `pipeline/07_analysis.py` | Regenerated |
| Lexicon tables | `output/lexicon/` | `pipeline/08_lexicon_tables.py` | Regenerated |
| Syntax tables | `output/syntax/` | `pipeline/09_syntax_tables.py` | Regenerated |
| Reading and memorization tables | `output/reading/`, `output/memorization-order/` | `pipeline/10_reading_tables.py` | Regenerated |
| QAC/MASAQ/QUL frequency package | `output/frequency/csv/` | `modules/reproducible_analysis/` | Rebuilt from canonical input tree; 81 distinct CSVs after removing one byte-identical alias; includes 3 unique historical tables |
| Phrase chunk tables (16 CSVs) | `output/chunks/csv/` | `modules/phrase_chunks/` | Regenerated and validated |
| Coverage rankings/curves/study plan | `output/coverage/` | `modules/coverage_planner/coverage_planner.py` | Reimplemented from supplied specification; not original planner source |
| Book documents (5 DOCX) | `output/publishing/docx/` | `publishing/generate_documents.py` + `publishing/templates/docx/*.docx` | Generated from editable authored masters; dynamic tables refreshed for 4 of 5 books; narrative-only architecture book is emitted from its editable master |
| Reproducible Analysis reports (2 DOCX) | `output/reports/complete_analysis_report.docx`; `output/reports/quantitative_ism_report.docx` | `modules/reproducible_analysis/scripts/build_reports_from_csvs.py` | Generated from current frequency CSVs in Stage 11 |
| Phrase Chunk report (1 DOCX) | `output/reports/curriculum_alignment_and_chunk_dataset.docx` | `modules/phrase_chunks/scripts/build_curriculum_audit_report.py` | Generated from current chunk CSVs in Stage 12 |
| Analytical report PDFs (3 PDF) | `output/publishing/pdf/complete_analysis_report.pdf`; `quantitative_ism_report.pdf`; `curriculum_alignment_and_chunk_dataset.pdf` | `publishing/build_all.py` + LibreOffice | Converted from the three Stage 11–12 DOCX reports |
| Book PDFs (5 PDF) | `output/publishing/pdf/` | `publishing/build_all.py` + LibreOffice | Generated from the 5 newly generated DOCX files |
| Data Analysis workbook | `output/publishing/xlsx/Quranic_Arabic_Data_Analysis.xlsx` | `publishing/generate_workbooks.py` + canonical QUL tables + JSON static blueprint | Generated; lemma/root, metrics and notes only; overlapping surface and Sarf/Nahw tables moved to their dedicated books |
| Irab Case and Mood workbook | `output/publishing/xlsx/Quranic_Arabic_Irab_Case_and_Mood_Analysis.xlsx` | `publishing/generate_workbooks.py` + QAC/MASAQ tables + JSON static blueprint | Generated; all 9 sheets |
| Sarf/Nahw Frequency workbook | `output/publishing/xlsx/Quranic_Sarf_Nahw_Frequency.xlsx` | `publishing/generate_workbooks.py` + QAC/MASAQ tables | Generated; all 4 sheets |
| Vocabulary Frequency workbook | `output/publishing/xlsx/Quranic_Vocabulary_Frequency.xlsx` | `publishing/generate_workbooks.py` + QUL surface frequency table | Generated; 21,294 data rows, frozen header; large-sheet styling omitted to avoid artifact runtime export failure |
| Publishing checksum manifest | `output/publishing/publishing_manifest.json` | `publishing/build_all.py` | SHA-256, file sizes and artifact inventory for all 20 published files (8 DOCX, 8 PDF, 4 XLSX) |
| Query docs and examples | `docs/QUESTIONS.md`, `docs/examples/` | `pipeline/15_docs.py` | Generated |
| Query self-tests | terminal result | `queries/_self_test.py` | 23/23 passed |

## Publishing source model

- `publishing/templates/docx/` contains the five editable narrative DOCX masters. These are required source documents, not the final generated outputs.
- `publishing/blueprints/workbook_static_sheets.json` contains the authored static sheet content from the original workbooks (read-me notes, sign references, course map and worked examples).
- Data-backed workbook sheets are reconstructed from the current CSV outputs. Repeated analytical topics are deliberately allocated to one workbook, not duplicated across multiple books.
- `publishing/generate_documents.py` refreshes data-backed tables in the DOCX masters; one narrative-only Studio Grammar Architecture document contains no dynamic statistical tables.
- `publishing/build_all.py` refreshes five book DOCX files, converts all eight report DOCX files (five books plus three Stage 11–12 reports) to PDF, runs the workbook generator in two isolated artifact_tool processes when inputs changed, and writes the publishing manifest.
- The large vocabulary workbook includes the complete surface-form table; its header row is frozen, while broad style operations are omitted due to an artifact_tool runtime limitation on very large Arabic sheets.
