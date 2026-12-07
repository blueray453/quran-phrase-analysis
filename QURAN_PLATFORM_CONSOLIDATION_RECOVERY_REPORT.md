# Quran Annotation Platform — consolidation recovery report

## Archive integrity

- Uploaded archive: `quran-phrase-analysis.tar.gz`
- Mounted archive size observed: 200,966,144 bytes.
- Gzip stream ended unexpectedly before its end marker.
- Sequential recovery stopped while extracting `quran-grammar-annotation/output/indopak-nastaleeq-sentence-grammar-normalized.json`.
- Recovered 527 archive entries, including 461 regular files and about 1.33 GB of file content.
- The archive cannot currently be treated as a complete source snapshot.

## Recovered project folders

| Folder | Recovered files | Approx. size |
|---|---:|---:|
| `quran-annotations-bangla-full-chatgpt-final-books` | 168 | 469.0 MB |
| `quran-annotations-bangla-full-claude-final` | 128 | 163.8 MB |
| `quran-grammar-annotation` | 21 | 154.3 MB |
| `quran-grammar-annotation-v2` | 32 | 249.0 MB |
| `quran-grammar-annotation-v3` | 70 | 244.9 MB |
| `quran-phrase-analysis-grammar` | 31 | 64.7 MB |
| `quran-phrase-analysis-z` | 11 | 20.3 MB |

## Consolidation decisions supported by recovered material

1. Use `quran-annotations-bangla-full-claude-final` as the grammar/annotation integration base, but do not discard any older-stage features until their outputs are mapped.
2. Treat `quran-phrase-analysis-z` and `quran-phrase-analysis-grammar` as one phrase-analysis lineage. Preserve the exact-diacritics outputs, `representation-comparison.csv`, `db-audit.json`, and the three ayah-level SQLite databases where present.
3. Integrate `Quranic_Arabic_Reproducible_Analysis` as a distinct multi-source frequency module. Preserve the QAC, MASAQ and QUL populations as separate sources.
4. Integrate `Quranic_Arabic_Phrase_Chunk_Dataset` as a downstream module consuming canonical grammar/phrase outputs, not frozen duplicate JSON copies.
5. Integrate the Coverage Planner as its own module only after its original source code is supplied or recovered.
6. Keep finished books/workbooks as release deliverables unless a verified generator exists. Do not discard them merely because a generator is absent.

## Critical source components not present in the recovered files

- `quran-annotations-bangla-full-claude-final/pipeline/07_lexicon_tables.py` — the Claude runner calls this stage; current lexicon CSV outputs exist, but the generator was not recovered.
- `quran-annotations-bangla-full-claude-final/pipeline/lib/study_data.py` — imported by the syntax, reading and validation stages; not recovered.
- `quran-annotations-bangla-full-claude-final/queries/_self_test.py` — referenced by the runner but not recovered.
- The Claude-final runner references `pipeline/01_normalize.py`; a normalizer is available in the v3 lineage and can be reused only after verifying its input/output assumptions.
- `Quranic_Arabic_Reproducible_Analysis/README.md` documents `run_pipeline.py`, but that runner is not present in the recovered tree. The individual generator scripts are present and a new runner can be authored.
- Coverage Planner source (`app.py`, engine, CLI and GUI) is not present in the recovered archive.
- Some expected raw grammar inputs and finished report files are absent from the recovered snapshot; the archive cutoff means their absence cannot be assumed intentional.

## Proposed single-repository structure

```text
quran-annotation-platform/
  data/
    raw/                 # one canonical copy per source dataset
    reference/           # taxonomies, templates and codebooks
    manifests/           # checksums, provenance and licences
  src/
    grammar/             # word/sentence annotation and query layer
    phrases/             # normalized and exact-diacritics analysis + audits
    sequences/           # POS/function sequences and memorization order
    morphology/          # verb and derived-noun analysis
    lexicon/             # lexicon tables
    syntax/              # syntax and dependency tables
    reading/             # ayah/surah vocabulary and reading orders
    frequency/           # separate QAC, MASAQ and QUL populations
    chunks/              # phrase chunk dataset and curriculum audit
    coverage/            # coverage planner
    reports/             # DOCX generation from canonical outputs
  queries/               # merged 23-question query library
  app/                   # Streamlit interface
  tests/
  output/                # generated deliverables, no duplicate source copies
  run_all.sh
  README.md
```

## Upload validation and recovery

Run on the source machine:

```bash
gzip -t quran-phrase-analysis.tar.gz
tar -tzf quran-phrase-analysis.tar.gz >/dev/null
```

If both commands succeed locally, split the archive into uploadable parts:

```bash
split -b 80M quran-phrase-analysis.tar.gz quran-phrase-analysis.part-
```

Upload every `quran-phrase-analysis.part-*` file. The parts can be reassembled in order with:

```bash
cat quran-phrase-analysis.part-* > quran-phrase-analysis.tar.gz
gzip -t quran-phrase-analysis.tar.gz
```

Include the Coverage Planner source and any root-level source/configuration files in the complete archive. If local `gzip -t` fails, recreate the archive before splitting it.

## Completion rule

Do not mark the consolidated repository feature-complete until every stage has a source implementation, every listed deliverable maps to exactly one generator (or is explicitly retained as a static reference artifact), all source populations and licences are documented, and the end-to-end validation passes.