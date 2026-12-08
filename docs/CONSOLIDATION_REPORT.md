# Consolidation report

## Scope examined

The complete uploaded `quran-phrase-analysis.tar.gz` archive passed gzip and TAR integrity checks. It contained 675 entries across seven project folders and extracted without truncation. The consolidated repository was assembled from those supplied sources and the separately supplied merged input/output specification.

## Sources grouped

### Grammar annotation lineage

- `quran-grammar-annotation`
- `quran-grammar-annotation-v2`
- `quran-grammar-annotation-v3`
- `quran-annotations-bangla-full-claude-final`

The integrated Claude-final pipeline was selected as the base because it includes the grammar JSON layers, phrase analysis, sequences, morphology/frequency analysis, lexicon, syntax, reading, table validation, documentation and 23 query scripts. Earlier versions were consulted for lineage and feature confirmation; their duplicate implementation trees were not copied as additional runtime versions.

### Phrase-analysis lineage

- `quran-phrase-analysis-z`
- `quran-phrase-analysis-grammar`

The grammar-enabled phrase-analysis outputs and source methodology were reviewed. Its distinct word/ayah lemma, root and stem databases were added to the canonical data store. The representation-comparison and DB-audit script was retained as stage 05. Treebank conversion helpers were kept under `tools/legacy_import/`, outside the main pipeline.

### ChatGPT analytical package

- `Quranic_Arabic_Reproducible_Analysis`: source scripts, data requirements, reference tables and report generators retained as a separate module.
- `Quranic_Arabic_Phrase_Chunk_Dataset`: source scripts and documentation retained as a module. Its build and validator were adapted to read the canonical grammar and phrase outputs directly, removing the four frozen JSON input copies.
- `Quranic_Arabic_Frequency_CSV_Pack`: the three unique CSVs are regenerated from the canonical Treebank source. SHA-256 baselines are stored in `tests/baselines/legacy_qac_sha256.txt`, not as duplicate CSV data. Its methodology and analysis notes are retained.
- Five authored book DOCX masters are retained as editable narrative sources under `publishing/templates/docx/`. The publishing layer regenerates those five book DOCX files and refreshes their data-backed tables, then includes the two Stage 11 Reproducible Analysis DOCX reports and the Stage 12 Phrase Chunk report. It converts all eight DOCX reports to PDFs and rebuilds four XLSX workbooks. Static workbook teaching/reference content is represented once in `publishing/blueprints/workbook_static_sheets.json`.

## Canonical data deduplication

One copy is held in `data/` of shared Quran text, raw WBW, QAC Treebank exports, QAC reference lexicons, QAC v0.4 morphology, QUL word-to-lemma/root/stem databases, and the MASAQ/QUL source data. The normalized WBW JSON is generated into `build/`; its archived SHA-256 is retained in `CHECKSUMS.sha256` rather than storing a second copy of the derived file. The ayah-level lemma/root/stem databases are retained because they are needed for the representation audit. The 16 Reproducible Analysis reference tables are retained once under `data/reference/reproducible-analysis/`.

`data/SOURCE_MANIFEST.csv` contains byte size and SHA-256 for all canonical data files. Stage 00 verified all 35 manifested source files (36 physical files under `data/` including the manifest itself); it also independently confirmed the Treebank profile (139,376 data rows and 43 columns) and required input presence.

## Unique functionality retained

- Lossless grammar JSON layers and validation.
- Normalized and exact-diacritics repeated phrase analysis.
- Stem/lemma/root representation comparison and ayah/word database audit.
- POS and grammatical function sequence analysis and memorization ordering.
- Verb form, derived-noun, frequency and source issue analyses.
- Lexicon, syntax, reading and memorization tables.
- 23 query scripts and their self-tests.
- Separate QAC, MASAQ and QUL source-population frequency analysis, Ism distributions, 79 archived CSV tables plus three legacy-only CSV tables, companion summaries and DOCX report generators.
- 16-table phrase chunk dataset, curriculum links, dependency edges and teacher review queue.
- Coverage ranks, thresholds, curves, strict combined coverage and study plan.
- Five narrative book masters and workbook static teaching/reference content; generated publication files are produced under Stage 15.

## Publishing revision

A publishing layer was added after the analytical stages. `publishing/generate_documents.py` uses five editable DOCX masters and refreshes data-backed tables. `publishing/generate_workbooks.py` rebuilds four XLSX workbooks from current CSV/JSON sources; overlapping data tables are assigned to only one workbook. `publishing/build_all.py` converts all eight generated DOCX reports (five book documents plus three analytical reports from Stages 11–12) to PDFs and writes a SHA-256 publishing manifest. Workbook generation runs in two fresh `artifact_tool` processes (three smaller books, then the large 21,294-row Arabic surface vocabulary workbook) to avoid cumulative runtime exhaustion. One narrative-only DOCX master has no data-backed tables to refresh; its full authored content remains the source template.

## Adaptations and reimplementations

1. Reproducible Analysis originally expected nested source ZIPs. Its runner now points to the single canonical `data/` folders; the data were not recopied.
2. Phrase Chunk builder/validator now accept explicit canonical word-layer, sentence-layer, normalized-phrase and exact-phrase paths. This removes the need for separate frozen copies in the module.
3. The original Coverage Planner application source was not in the uploaded archive. `modules/coverage_planner/coverage_planner.py` was implemented from the user's merged specification. It is a new CLI implementation, not the original app, engine or GUI.
4. The three unique legacy QAC frequency tables were regenerated with byte-for-byte SHA-256 matches to their original snapshots. Their generator and expected hashes are included.

## Verification performed

- Archive integrity: gzip and TAR listing/extraction passed.
- Canonical source integrity: Stage 00 passed for all 35 manifested source files (the `data/` directory contains 36 physical files including `SOURCE_MANIFEST.csv`).
- Normalization: Stage 01 passed; output was byte-identical to the supplied normalized source (83,668 WBW entries, 77,432 written words, 6,236 verse-end markers; two word glyphs restored).
- Grammar build: Stage 02 completed and produced 77,432 word records, 128,219 segments, 11,693 sentences and 139,376 sentence nodes.
- The three unique legacy QAC frequency outputs were verified against the historic SHA-256 baselines.
- Core JSON validation: 34/34 checks passed.
- Core analytical tables: 53/53 checks passed.
- Reproducible Analysis: all snapshot validation checks passed; generated CSV inventory matched all 79 archived names plus three legacy-only CSVs.
- Phrase Chunk Dataset: all 16 CSV tables validated against four canonical inputs.
- Coverage Planner: 77,432 word rows and 17 dimensions passed its output checks.
- Query library: 23/23 self-tests passed.
- Publishing revision: 8 DOCX reports, 4 XLSX workbooks and 8 PDFs were generated programmatically. Five book documents use editable DOCX narrative masters, with data-backed tables refreshed from canonical outputs; three additional analytical DOCX reports are generated directly from Stage 11–12 CSV outputs. The eight PDFs are converted from those eight newly generated DOCX files. The four XLSX workbooks are built from current canonical tables and static workbook content represented in one JSON blueprint.

## Known gaps

- No original Coverage Planner app/engine/CLI/GUI source was present; its logic has been reimplemented from the written specification, and its prior GUI is not retained.
- Authored narrative in the five book documents remains maintained in editable DOCX masters; the pipeline refreshes their data-backed tables rather than composing every narrative sentence from raw data. Static workbook teaching/reference content is maintained in the workbook blueprint.
- Generated PDFs require LibreOffice.
- Cross-source alignment between QAC, MASAQ and QUL is not perfectly token-aligned. The output namespaces and documentation keep their populations separate; a full explicit cross-source alignment dataset remains a future enhancement.


## Publishing inventory correction

The first publishing revision covered five authored book DOCX/PDF pairs and four XLSX workbooks. A post-release audit identified three additional reports already generated by the analytical pipeline in Stages 11–12. `publishing/build_all.py` now includes these DOCX reports in its PDF conversion and SHA-256 manifest:

- `output/reports/complete_analysis_report.docx`
- `output/reports/quantitative_ism_report.docx`
- `output/reports/curriculum_alignment_and_chunk_dataset.docx`

The complete publishing inventory is 8 DOCX + 8 PDF + 4 XLSX = 20 files. A full run of Stages 11–15 materializes the eight DOCX and PDF outputs and the four XLSX workbooks. DOCX table refresh fails on data-row overflow rather than silently truncating.
