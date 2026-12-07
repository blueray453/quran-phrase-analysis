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
- Stage 11: Reproducible Analysis validation passed. The generated CSV inventory contains the 79 CSV filenames in the archived Reproducible Analysis output plus the three unique historical Frequency CSV Pack files (82 total). The three historical files matched their recorded SHA-256 baselines. Two DOCX reports were generated.
- Stage 12: all 16 phrase/chunk CSV tables passed the module validator; the curriculum/chunk DOCX report was generated.
- Stage 13: Coverage Planner generated 17 ranked dimensions and passed its output checks for 77,432 word rows.
- Stage 14: core output validation passed all 53 checks; phrase audit, frequency inventory, legacy hashes, Reproducible Analysis, phrase chunk and coverage validations passed.
- Stage 15: generated supporting docs/examples, staged 14 curated DOCX/PDF/XLSX artifacts, generated three DOCX reports and PDF exports in the build environment.
- Stage 16: all 23 query self-tests passed.

## Important qualifications

- The original Coverage Planner `app.py`, engine, CLI and GUI were not included in the uploaded archive. The included Python CLI and Streamlit interface are reimplementations of the behavior described in the supplied merged specification, not recovered original code. The old GUI is not reproduced.
- Not every authored book or workbook came with a source generator. Those files are retained as curated deliverables. The two Reproducible Analysis reports and the Phrase Chunk report do have generators.
- Chunk tables are regenerated from canonical grammar and phrase outputs; they are validated by the supplied chunk validator. They are not claimed to be byte-identical to the frozen ChatGPT snapshots.
- QAC, MASAQ and QUL populations remain separately named. Their token populations and percentages must not be combined as if they were one aligned corpus.
- PDF conversion requires LibreOffice. DOCX generation does not.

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
