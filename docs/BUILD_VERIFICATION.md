# Build and verification record

The consolidated project was exercised against the complete uploaded archive in the build environment.

## Source integrity and core data

- Uploaded `.tar.gz`: gzip integrity check and TAR listing/extraction passed; 675 archive entries were present.
- Stage 00: all 35 rows in `data/SOURCE_MANIFEST.csv` passed size and SHA-256 checks. The `data/` directory has 36 physical files including the manifest itself.
- Treebank reader: `Quranic.csv` loaded as UTF-16 tab-separated data with 139,376 data rows and 43 columns.
- Stage 01: normalized WBW JSON matched the archived reference SHA-256; it contains 83,668 entries (77,432 word entries and 6,236 verse-end markers).
- Stage 02: generated 77,432 word records, 128,219 segments, 11,693 sentence records and 139,376 sentence nodes.
- Stage 03: 34/34 grammar JSON validation checks passed. The QAC v0.4 line-ending discrepancy is checked by validating the CRLF-normalized digest in memory; the source file is not modified.

## Analytical stages

- Stage 04: normalized and exact-diacritics phrase analysis generated successfully. Normalized coverage was 88.90%; exact-diacritics coverage was 83.75%.
- Stage 05: representation comparison and database audit generated successfully, including the ayah-level and word-level mapping comparisons.
- Stage 06: POS and grammatical-function sequence tables and memorization orders generated successfully.
- Stage 07: morphology, derived-form, frequency and source-issue analysis generated successfully.
- Stage 08: all 12 lexicon tables generated successfully.
- Stage 09: all 12 syntax tables generated successfully.
- Stage 10: reading profiles and memorization-order tables generated successfully.
- Stage 11: Reproducible Analysis validation passed. The frequency output contains 81 non-duplicate CSV files: the consolidated 79-name source inventory (with one byte-identical legacy alias removed) plus the three unique historical Frequency CSV Pack outputs, with one duplicate-content alias excluded. The three historical-only files matched their recorded SHA-256 baselines. Two DOCX reports were generated.
- Stage 12: all 16 phrase/chunk CSV tables passed the module validator; the curriculum/chunk DOCX report was generated.
- Stage 13: Coverage Planner generated 17 ranked dimensions and passed its output checks for 77,432 word rows.
- Stage 14: core output validation passed all 53 checks; phrase audit, 81-file frequency inventory, three legacy hashes, Reproducible Analysis, 16 phrase-chunk tables and 17-dimension coverage validations passed.
- Stage 15 (initial publishing pass): generated the five book DOCX, four XLSX and five book PDFs. The five book PDF files were rendered and visually inspected; XLSX structural inspection confirmed sheet counts of 4, 9, 4 and 1, with 21,294 rows in the surface-word worksheet.
- Stage 16: all 23 query self-tests passed.
- The full generated-output snapshot contains 241 files under `output/` (191 CSV, 27 JSON, 8 DOCX, 8 PDF, 4 XLSX, 2 TXT and 1 HTML) plus the 10.3 MiB normalized WBW build file. `output/OUTPUT_MANIFEST.csv` lists SHA-256 and byte size for all 241 generated artifacts across `build/` and `output/`.


## Important qualifications

- The original Coverage Planner `app.py`, engine, CLI and GUI were not included in the uploaded archive. The included Python CLI and Streamlit interface are reimplementations of the behavior described in the supplied merged specification, not recovered original code. The old GUI is not reproduced.
- Five authored narrative books remain editable DOCX source masters; data-backed tables are programmatically refreshed where available. Two Reproducible Analysis reports and one Phrase Chunk report are generated from current CSV outputs. Four XLSX books are generated from canonical tables and a JSON blueprint for authored static reference sheets. The final publishing set is 8 DOCX + 8 PDF + 4 XLSX.
- Chunk tables are regenerated from canonical grammar and phrase outputs; they are validated by the supplied chunk validator. They are not claimed to be byte-identical to the frozen ChatGPT snapshots.
- QAC, MASAQ and QUL populations remain separately named. Their token populations and percentages must not be combined as if they were one aligned corpus.
- PDF conversion requires LibreOffice. DOCX generation does not. XLSX authoring requires the `artifact_tool` runtime in the supported build environment; it is not installed by the ordinary pip requirements file. The 21,294-row Arabic vocabulary workbook has a frozen header and no whole-sheet styling due runtime instability on large Arabic sheets.

## Re-run on another machine

From the repository root:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
./run_all.sh
```

For the interactive Coverage Planner UI:

```bash
pip install -r requirements-app.txt
streamlit run app/streamlit_app.py
```


## Final publishing inventory and post-build verification

The final publishing builder includes eight DOCX documents: five authored book documents plus two Stage 11 Reproducible Analysis reports and one Stage 12 Phrase Chunk report. It converts all eight DOCX files to PDF and includes four XLSX workbooks, for a total of 20 published files.

After the inventory correction:
- The five book DOCX generators passed their table-capacity checks; generated table counts were 16/28, 1/13, 12/12, 0/33 and 4/17.
- All three Stage 11–12 report generators completed against the archived analytical CSV outputs.
- The revised publishing builder converted all eight DOCX files to PDF, validated all four XLSX packages, and wrote a valid 20-file SHA-256 manifest.
- The manifest was independently rechecked: all 20 paths, byte sizes and SHA-256 digests match the packaged files.
- All eight PDFs were text-extracted and visually inspected after rendering. Their page counts were 16, 7, 9, 17, 16, 41, 6 and 9 pages; no empty pages or replacement-glyph problems were detected. The final page of the Complete Grammar report was adjusted to keep its concluding editorial note together.
- The full analytical pipeline was not rerun after this publishing-only correction. Stages 11 and 12 must run before Stage 15 because they create the three additional analytical DOCX reports.

The DOCX table generator fails explicitly if generated data rows exceed the authored master-table capacity; it no longer silently truncates excess rows.
