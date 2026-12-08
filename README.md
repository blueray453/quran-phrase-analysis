# Quran Annotation Platform

A consolidated, reproducible project that brings together the grammar-annotation lineage, phrase-analysis lineage, ChatGPT Reproducible Analysis, Phrase Chunk Dataset, and a coverage-planning module. The repository keeps canonical source data once and generates the analytical deliverables into a single `output/` tree.

## Quick start

Requirements: Python 3.10+, `openpyxl` (for reading source workbooks) and `python-docx`. PDF export requires LibreOffice (`soffice`). XLSX authoring uses the `artifact_tool` spreadsheet runtime available in the supported build environment; it is not replaced with a different workbook library. The optional Streamlit UI is installed with `pip install -r requirements-app.txt`.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
./run_all.sh
```

The complete build runs stages `00` through `16` in dependency order. To run a selected range after its prerequisites have been built:

```bash
./run_all.sh --list
./run_all.sh 00 01 02 03
./run_all.sh 04 05 06 07 08 09 10
./run_all.sh 11 12 13 14 15 16

# Optional interactive Coverage Planner
pip install -r requirements-app.txt
streamlit run app/streamlit_app.py
```

To customize the Coverage Planner instead of using its default settings, run it directly after Stage 02 has built the JSON layers:

```bash
python3 modules/coverage_planner/coverage_planner.py \
  --target-coverage 85 --denominator annotated \
  --slowdown-window 25 --slowdown-threshold 0.5 \
  --sarf-field verb_form --nahw-field rel_label \
  --study-size-lemma 50 --study-size-root 50 \
  --study-size-sarf 20 --study-size-nahw 20
``` 

The pipeline is intentionally fail-fast: a stage failure stops the requested build. Large analytical stages can take several minutes and require substantial free disk space.


## Included generated-output snapshot

This full-release archive includes the generated analytical `build/` and `output/` trees, not just source code and publishing files. In particular, it includes the canonical grammar JSON layers, phrase annotations and phrase CSVs (normalized and exact-diacritics), representation audit files, sequence JSON/CSVs, morphology/frequency analysis, lexicon, syntax, reading, memorization-order, 81 distinct QAC/MASAQ/QUL frequency CSVs, 16 chunk CSVs, coverage rankings/JSON/HTML, validation reports, and all generated DOCX/PDF/XLSX publishing deliverables.

`output/OUTPUT_MANIFEST.csv` inventories each generated file with its relative path, byte size and SHA-256. Run `./run_all.sh` to regenerate the full tree. Reference/taxonomy CSVs and methodology README files appear under `output/frequency/csv/` as relative symbolic links to their one canonical copy under `data/reference/` or `docs/`; they remain accessible at the expected output paths without duplicate file storage. The generated trees remain ignored by `.gitignore` for ordinary source-oriented Git commits; they are included in this full-release archive so the supplied outputs are immediately available after extraction. The current snapshot contains 241 output files (191 CSV, 27 JSON, 8 DOCX, 8 PDF, 4 XLSX, 2 TXT and 1 HTML) plus the normalized WBW JSON under `build/`.

## Pipeline

| Stage | Purpose | Principal outputs |
|---|---|---|
| 00 | Verify the source manifest, hashes and Treebank profile | `output/integrity_report.json` |
| 01 | Normalize IndoPak WBW text and check its archived reference SHA-256 | `build/indopak-nastaleeq-wbw-normalized.json` |
| 02 | Build canonical word and sentence grammar layers | `output/indopak-nastaleeq-wbw-grammar-normalized.json`; `output/indopak-nastaleeq-sentence-grammar-normalized.json` |
| 03 | Validate alignment, lossless Treebank reconstruction, structure, derived data and QAC v0.4 cross-checks | `output/validation-report.json` |
| 04 | Repeated words/phrases in normalized and exact-diacritics modes | `output/phrases/`; `output/memorization-order/` |
| 05 | Compare surface/normalized/stem/lemma/root representations and audit word/ayah databases | `output/phrase-audit/representation-comparison.csv`; `db-audit.json` |
| 06 | POS and grammatical-function sequence analysis | `output/sequences/`; sequence memorization orders |
| 07 | Verb, derived-noun, vocabulary frequency and source-issue analysis | `output/analysis/` |
| 08 | Lexicon and morphology tables | `output/lexicon/` |
| 09 | Syntax, relations, constituents and constructions | `output/syntax/` |
| 10 | Surah/ayah reading profiles and vocabulary memorization orders | `output/reading/`; `output/memorization-order/` |
| 11 | QAC, MASAQ and QUL population-specific frequency tables and DOCX reports | `output/frequency/csv/`; `output/reports/` |
| 12 | Phrase/chunk dataset, curriculum links and teacher-review queue | `output/chunks/csv/`; chunk report |
| 13 | Coverage ranks, curves, data-quality tables and study plan | `output/coverage/` |
| 14 | Validate core tables, Reproducible Analysis, chunks and coverage outputs | validation reports and stage checks |
| 15 | Generate question docs/examples and build eight DOCX reports, four XLSX workbooks and eight PDFs | `docs/`; `output/reports/`; `output/publishing/` |
| 16 | Run the 23 query self-tests | terminal PASS/FAIL summary |

## Consolidation choices

- The Claude-final implementation is the base for grammar, phrase, lexicon, syntax, reading and query stages.
- The older grammar v1/v2/v3 folders are not copied as parallel implementations. Their unique sequence functionality is retained in the consolidated sequence stage and shared sequence engine.
- The phrase-analysis-only databases (`ayah-lemma.db`, `ayah-root.db`, `ayah-stem.db`) and representation/database audit are retained.
- Reproducible Analysis is a separate module because it uses QAC, MASAQ and QUL source populations that must not be conflated.
- Phrase Chunk Dataset is retained as a downstream consumer, but its source JSON files are read directly from the canonical pipeline outputs rather than duplicated as frozen inputs.
- The three unique Frequency CSV Pack outputs are regenerated from the canonical Treebank source. Their historic SHA-256 values are kept as test expectations, not as duplicate CSV copies.
- Five authored book DOCX files are retained as editable narrative masters under `publishing/templates/docx/`; their data-backed tables are refreshed from canonical outputs. Two Reproducible Analysis DOCX reports and one Phrase Chunk report are generated directly from Stage 11–12 CSV outputs. The publishing stage converts all eight DOCX reports to PDFs and rebuilds four XLSX workbooks from canonical CSV/JSON sources and a single workbook-content blueprint.
- The Coverage Planner source application was not present in the uploaded archive. `modules/coverage_planner/coverage_planner.py` is a documented reimplementation of the behavior and outputs described in the supplied merged specification; it is not the recovered original UI/engine.

## Canonical data

All unique source inputs are stored once under `data/`. `data/SOURCE_MANIFEST.csv` records relative path, byte size, SHA-256 and role. Stage 00 verifies every manifested file. The normalized WBW JSON is a derived output, not a second copy of an input: Stage 01 verifies its bytes against the archived SHA-256 in `data/CHECKSUMS.sha256`. `Quranic/Quranic.csv` is UTF-16 tab-separated despite its `.csv` extension; readers must preserve that encoding/delimiter.

Key populations are intentionally separate:

- Treebank/QAC: grammar annotations and source-frequency analyses.
- QUL: Uthmani WBW surface vocabulary and word-to-lemma/root/stem mappings.
- MASAQ: separate syntactic-role annotations.

Their counts and percentages are not interchangeable and must not be added together. The Reproducible Analysis module recreates the 79 CSVs found in its archived output directory plus the three unique CSV tables from the earlier Frequency CSV Pack. One of the 79 names was a byte-identical alias of another SARF feature-bundle table, so the consolidated package writes 78 non-duplicate current tables plus the three historical-only tables: 81 distinct frequency CSV files total, alongside companion JSON summaries and methodology notes. Its output namespace labels these source-specific tables accordingly.

## Publishing deliverables

The publishing layer is part of Stage 15 and can also be run independently:

```bash
python3 publishing/build_all.py
```

It programmatically generates:

- 5 book DOCX files from editable narrative masters in `publishing/templates/docx/`, refreshing data-backed tables from current pipeline outputs.
- 2 Reproducible Analysis DOCX reports and 1 Phrase Chunk curriculum DOCX report, generated from current CSV outputs in Stages 11–12.
- 8 PDFs by converting all 8 newly generated DOCX reports with LibreOffice.
- 4 XLSX workbooks from current canonical analysis tables plus authored static workbook content held in `publishing/blueprints/workbook_static_sheets.json`.

Workbook content is intentionally de-duplicated across the four deliverables: QUL surface-word frequencies appear only in `Quranic_Vocabulary_Frequency.xlsx`; Sarf/Nahw frequency tables appear only in `Quranic_Sarf_Nahw_Frequency.xlsx`; the Data Analysis workbook contains the QUL lemma/root tables, metrics and notes. The Irab workbook contains the QAC/MASAQ case-and-mood teaching material.

The large 21,294-row Arabic surface-vocabulary workbook is streamed in batches and exported separately through `artifact_tool` to reduce runtime resource exhaustion. Its header row is frozen; full-range formatting is intentionally omitted for this large sheet because the runtime failed when formatting it.

The five book DOCX files are written to `output/publishing/docx/`; the two analytical DOCX reports and chunk report remain in `output/reports/`; all eight PDFs are written to `output/publishing/pdf/`; the four XLSX workbooks are written to `output/publishing/xlsx/`. `output/publishing/publishing_manifest.json` records the 20 final-file sizes and SHA-256 digests (8 DOCX, 8 PDF, 4 XLSX). A second `workbook_source_manifest.json` fingerprints workbook inputs; unchanged workbooks are reused, while modified inputs trigger XLSX regeneration. Use `python3 publishing/build_all.py --force-workbooks` to force a rebuild. The five master DOCX files and the workbook JSON blueprint are required source assets; the generated DOCX/PDF/XLSX files are outputs, not template sources.

## Important caveats

1. The uploaded archive did not contain the original Coverage Planner `app.py`, engine, CLI and GUI. The included coverage CLI is a reimplementation based on the user-provided specification. The previous UI (including GUI) is not reproduced.
2. Five book DOCX files use editable narrative masters as source content, with data-backed tables refreshed programmatically. The two Reproducible Analysis reports and Phrase Chunk Dataset report are authored from their generators and current CSV outputs. Workbook static teaching/reference content is maintained in a JSON blueprint and data-backed sheets are rebuilt.
3. PDF conversion of newly generated DOCX reports requires LibreOffice (`soffice`). Without it, run `python3 publishing/build_all.py --skip-pdf`; the build manifest will record zero PDFs, and DOCX/XLSX outputs will still be validated.
4. Source licensing and redistribution terms vary by dataset. Read `docs/CHATGPT_SOURCES_AND_LICENSES.md` and preserve the supplied notices before redistribution or commercial use.
5. The three unique legacy QAC frequency tables were regenerated against the supplied snapshots and their output hashes match the recorded baselines. The full analytical pipeline passed in the build environment before the final publishing-inventory correction; the publishing layer was separately retested with all eight DOCX reports, four XLSX workbooks and eight PDFs. Rerun `./run_all.sh` after extraction to verify the full build on the target machine.

## Project map

- `data/`: unique canonical source data, lexical databases, reference tables and source manifest.
- `pipeline/`: stages 00–16 and shared grammar library.
- `modules/reproducible_analysis/`: QAC/MASAQ/QUL frequency analysis and report generators.
- `modules/phrase_chunks/`: chunk dataset and curriculum audit generators.
- `modules/coverage_planner/`: coverage ranking/curve/study-plan implementation (CLI).
- `app/streamlit_app.py`: optional settings UI, ranked tables, data-quality view and coverage curves.
- `queries/`: 23 word, grammar, syntax, frequency and reading query scripts.
- `output/`: complete generated analytical and publishing outputs (ignored by Git by default, but included in the full-release archive); `output/OUTPUT_MANIFEST.csv` inventories each generated file.
- `publishing/templates/docx/`: five editable authored narrative masters used by the DOCX generator.
- `publishing/blueprints/workbook_static_sheets.json`: original static workbook teaching/reference content; all data sheets are regenerated from canonical tables.
- `docs/`: consolidated docs, source lineage notes (including retained original ChatGPT module READMEs, build notes, and historical checksums), licenses, schemas and methodology.

## Reproducibility notes

Run stages in order. The stages can also be run individually for development, but later stages depend on earlier stage outputs. Do not edit source data in-place. If source data changes, update the source manifest deliberately and rerun the full pipeline.
