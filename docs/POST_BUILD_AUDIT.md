# Post-build audit and source-coverage notes

## Checks performed on the packaged project

These checks were performed against the consolidated working tree and then rechecked against the final release archive:

- The original uploaded source archive passed gzip and TAR integrity checks and contained 675 entries. The final `quran-annotation-platform-final.tar.gz` passed a complete gzip/TAR read; it contains 221 TAR entries and 180 regular files (about 20 MB compressed).
- Python byte-compilation succeeded for all Python files (`compileall`).
- `python run_all.py --list` exited successfully and listed stages 00–16.
- Stage 00 was run again from the fresh extraction: all 35 manifested source files passed byte-size and SHA-256 checks; the Treebank profile was 139,376 rows by 43 columns.
- Ten central source inputs (two IndoPak JSONs, QAC morphology file, Treebank CSV, CAMorphFeatures workbook, and five QAC label/lexicon CSVs) were independently compared with their original archive entries and matched byte-for-byte.
- The canonical `data/` tree had no repeated SHA-256 file contents.
- The final extracted release tree was independently scanned: **zero repeated SHA-256 file contents** across all 180 regular files.
- An initial whole-source scan found two byte-identical duplicated project README copies. The redundant copies under `docs/lineage/` were removed; the canonical documents remain at `modules/reproducible_analysis/README_SOURCE.md` and `modules/phrase_chunks/README_SOURCE.md`.
- The final package includes 23 query scripts, 16 reference-table CSV files (including their reference manifest), five editable DOCX book masters, one workbook content blueprint, four generated XLSX workbooks, and eight generated DOCX/PDF report pairs (eight DOCX and eight PDF files).

`BUILD_VERIFICATION.md` records the full analytical pipeline run, including 34/34 grammar checks, 53/53 table checks, Reproducible Analysis validation, all 16 chunk tables and 23/23 query self-tests. The full multi-stage analytical pipeline was not rerun after the publishing-inventory-only correction; the three Stage 11–12 report generators, Stage 15 publishing builder, all 20 publishing manifest hashes, Python compilation and stage discovery were rechecked separately.

## Correction: Reproducible Analysis CSV inventory

The user-provided merged specification mentions 84 CSVs in one place. The actual uploaded archive was enumerated directly:

- Reproducible Analysis `output/csv/`: 79 CSV files.
- Older Frequency CSV Pack: 40 CSV files.
- Shared filenames between those sets: 37.
- Unique legacy-only CSVs: 3.
- Distinct CSV names to generate across both packages: 79 + 40 - 37 = **82**.

The consolidated baseline lists exactly those 82 names: no missing and no extra filenames. The three legacy-only outputs are:
- `sarf_verb_mood_frequency.csv`
- `vocabulary_lemma_frequency_qac.csv`
- `vocabulary_root_frequency_qac.csv`

Therefore, 82 is the verified distinct CSV output count for the archived source snapshot; the isolated figure of 84 in the merged specification does not match the archive inventory.

## Source materials restored in this audit

The initial consolidation retained the generators but omitted a few supporting lineage assets from the ChatGPT package. This audit restores them without creating duplicate runtime implementations:

- `modules/reproducible_analysis/README_SOURCE.md` (canonical source copy; identical duplicate under `docs/lineage/` removed)
- `docs/lineage/reproducible-analysis/PIPELINE_TEST_RESULTS.md`
- `docs/lineage/reproducible-analysis/PROJECT_FILE_MANIFEST.sha256`
- `modules/phrase_chunks/README_SOURCE.md` (canonical source copy; identical duplicate under `docs/lineage/` removed)
- `docs/lineage/phrase-chunk-dataset/BUILD_INFO.txt`
- `docs/lineage/phrase-chunk-dataset/SOURCES_AND_ALIGNMENT.md`
- `modules/phrase_chunks/examples/select_chunks.py`

The old Reproducible Analysis project-file manifest is historical: it hashes the prior nested ZIPs and old generated outputs, so it is retained as provenance and is not used as the manifest for this consolidated repository. The active source manifest remains `data/SOURCE_MANIFEST.csv`. Exact duplicate README copies were removed so that each source document has one canonical location.

The chunk example is adapted to read `output/chunks/csv/quran_chunk_occurrences.csv`, the unified project's generated path.

## Remaining feature/source qualifications

1. The original Coverage Planner application source (app.py, engine, CLI and PyQt GUI) was not included in the uploaded project archive. The unified project contains a CLI reimplementation and a Streamlit interface based on the supplied functional specification. The original GUI itself is not recovered.
2. The five authored narrative books are regenerated from editable DOCX masters, with data-backed tables refreshed where available. Three analytical reports are generated directly from current CSV outputs. The four XLSX workbooks are regenerated from canonical tables plus a single JSON blueprint for static teaching content.
3. QAC, MASAQ and QUL token populations are kept separate. A complete cross-source token-alignment table remains future work and is not claimed to exist.
4. The chunk dataset's original `select_chunks.py` helper is now preserved as an adapted example under `modules/phrase_chunks/examples/`.
5. Regenerable intermediate `build/` and `output/` tables are excluded from the release, but the 20 final publishing deliverables (8 DOCX, 8 PDF and 4 XLSX), their manifests and the three Stage 11–12 report DOCX files are included.


## Publishing pipeline scope correction

The initial publishing revision contained five book DOCX/PDF pairs and four XLSX workbooks. The corrected publishing build now includes the two Reproducible Analysis report DOCX files and the Phrase Chunk report DOCX file produced by Stages 11–12, plus their three PDF conversions. The verified publishing manifest contains 20 deliverables: 8 DOCX, 8 PDF and 4 XLSX. Stage 11 and Stage 12 must run before Stage 15. The full analytical pipeline was not rerun after this publishing-only correction; the three Stage 11–12 report generators and the revised Stage 15 publisher were run and validated separately.
