# Release verification record

This record describes checks run against the full-release TAR.GZ after extracting it into a fresh directory.

## Fresh-extraction checks

- Stage 00 passed: all 35 entries in `data/SOURCE_MANIFEST.csv` matched their byte sizes and SHA-256 hashes. `Quranic.csv` loaded as UTF-16 tab-separated data with 139,376 rows and 43 columns.
- Stage 14 passed: 53/53 core analytical-table checks; phrase representation/database audit; all 81 frequency CSV inventory entries; the three legacy frequency-output SHA-256 baselines; Reproducible Analysis validation; all 16 phrase/chunk tables; and the 17-dimension coverage output validation.
- Stage 15 passed through the normal unified runner: five authored book DOCX files and three analytical DOCX reports were generated; four XLSX workbooks passed package and sheet-count validation; eight PDFs were converted; and the publishing manifest was written. The workbook generator used its verified source-fingerprint cache for the final standard-run check.
- Stage 16 passed: all 23 query self-tests.
- Python byte-compilation passed for `pipeline/`, `modules/`, `publishing/`, `queries/`, `app/` and `tests/`.

## Workbook structure inspected

The four XLSX files were opened and inspected through `artifact_tool`:

- `Quranic_Arabic_Data_Analysis.xlsx`: 4 sheets (`QUL Lemmas`, `QUL Roots`, `Metrics`, `Notes`).
- `Quranic_Arabic_Irab_Case_and_Mood_Analysis.xlsx`: 9 sheets, including QAC noun cases/verb mood and MASAQ case/mood, markers, reference and worked examples.
- `Quranic_Sarf_Nahw_Frequency.xlsx`: 4 sheets (`Sarf Verb Forms`, `Sarf Feature Bundles`, `QAC Nahw Relations`, `MASAQ Nahw Roles`).
- `Quranic_Vocabulary_Frequency.xlsx`: 1 sheet (`Surface Word Frequency`) with 21,294 data rows plus its header.

## Output snapshot

- `output/OUTPUT_MANIFEST.csv` contains 241 inventory records for generated artifacts under `build/` and `output/` (the manifest does not hash itself).
- Every manifest path was present; all byte counts and SHA-256 values matched. All 16 symbolic links resolved.
- `output/` contains 241 entries including `OUTPUT_MANIFEST.csv`: 191 CSV paths (including the manifest itself), 27 JSON, 8 DOCX, 8 PDF, 4 XLSX, 2 TXT links and 1 HTML.
- `output/frequency/csv/` contains 81 distinct CSV paths. Fourteen are links to canonical reference tables in `data/reference/`; two TXT links resolve to canonical methodology documentation. No byte-identical SARF alias is emitted.
- A whole-tree SHA-256 scan found no duplicate contents among regular files; reference-path symlinks intentionally expose canonical content at legacy-compatible locations.

## Rebuild commands

From the project root:

```bash
./run_all.sh
```

To rerun the publishing stage after analytical outputs exist:

```bash
./run_all.sh 15
```

To force all workbook exports (requires the `artifact_tool` runtime):

```bash
python3 publishing/build_all.py --force-workbooks
```

## Scope qualifications

- The original Coverage Planner application source and PyQt GUI were not present in the supplied source archive. The unified repository contains a CLI and Streamlit reimplementation based on the written requirements.
- The five narrative books are rebuilt from editable DOCX masters, with data-backed tables refreshed where defined. The three analytical reports are generated from current CSV outputs. Four XLSX workbooks are generated from canonical data plus the single static-content blueprint.
- QAC, MASAQ and QUL frequency populations remain distinct. A complete cross-source token-alignment table is not claimed to exist.
