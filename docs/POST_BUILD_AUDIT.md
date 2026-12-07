# Post-build audit and source-coverage notes

## Checks performed on the packaged project

These checks were performed by extracting the delivered `quran-annotation-platform.tar.gz` into a fresh audit directory:

- The delivered tar.gz archive could be opened and listed; it contained 187 entries before this audit addendum.
- Python byte-compilation succeeded for all Python files (`compileall`).
- `python run_all.py --list` exited successfully and listed stages 00–16.
- Stage 00 was run again from the fresh extraction: all 35 manifested source files passed byte-size and SHA-256 checks; the Treebank profile was 139,376 rows by 43 columns.
- Ten central source inputs (two IndoPak JSONs, QAC morphology file, Treebank CSV, CAMorphFeatures workbook, and five QAC label/lexicon CSVs) were independently compared with their original archive entries and matched byte-for-byte.
- The canonical `data/` tree had no repeated SHA-256 file contents.
- The entire packaged source tree had no repeated SHA-256 file contents at the time of this audit.
- The package includes 23 query scripts, 16 reference-table CSV files (including their reference manifest), and 14 curated DOCX/PDF/XLSX deliverables.

The previous `BUILD_VERIFICATION.md` records the full pipeline run, including 34/34 grammar checks, 53/53 table checks, Reproducible Analysis validation, all 16 chunk tables and 23/23 query self-tests. This post-build audit did not rerun the full multi-stage pipeline; it independently rechecked archive contents, Python compilation, stage discovery, source integrity and duplicate-content status.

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

- `docs/lineage/reproducible-analysis/README.md`
- `docs/lineage/reproducible-analysis/PIPELINE_TEST_RESULTS.md`
- `docs/lineage/reproducible-analysis/PROJECT_FILE_MANIFEST.sha256`
- `docs/lineage/phrase-chunk-dataset/README.md`
- `docs/lineage/phrase-chunk-dataset/BUILD_INFO.txt`
- `docs/lineage/phrase-chunk-dataset/SOURCES_AND_ALIGNMENT.md`
- `modules/phrase_chunks/examples/select_chunks.py`

The old Reproducible Analysis project-file manifest is historical: it hashes the prior nested ZIPs and old generated outputs, so it is retained as provenance and is not used as the manifest for this consolidated repository. The active source manifest remains `data/SOURCE_MANIFEST.csv`.

The chunk example is adapted to read `output/chunks/csv/quran_chunk_occurrences.csv`, the unified project's generated path.

## Remaining feature/source qualifications

1. The original Coverage Planner application source (app.py, engine, CLI and PyQt GUI) was not included in the uploaded project archive. The unified project contains a CLI reimplementation and a Streamlit interface based on the supplied functional specification. The original GUI itself is not recovered.
2. Several authored DOCX/PDF/XLSX books had no source generators in the archive. They are retained as curated deliverables; they are not falsely represented as reproducible from the pipeline.
3. QAC, MASAQ and QUL token populations are kept separate. A complete cross-source token-alignment table remains future work and is not claimed to exist.
4. The chunk dataset's original `select_chunks.py` helper is now preserved as an adapted example under `modules/phrase_chunks/examples/`.
5. Generated `build/` and `output/` results are intentionally excluded from the source release archive. They are recreated by `./run_all.sh`.
