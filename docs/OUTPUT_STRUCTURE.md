# Generated output structure

The full-release archive includes both source code and the regenerated `build/` and `output/` directories. This is intentional: extraction gives the recipient the generated CSV/JSON tables immediately, while `./run_all.sh` can rebuild them from canonical inputs.

## Canonical inputs vs generated outputs

- `data/` contains source inputs once. Do not copy raw source files into individual modules.
- `build/` contains the normalized WBW artifact produced by Stage 01.
- `output/` contains the analytical tables and publishing deliverables produced by Stages 02–15.
- `output/OUTPUT_MANIFEST.csv` records every generated artifact and reference-link path under `build/` and `output/` other than the manifest itself: relative path, byte count, SHA-256, artifact class and symbolic-link target where applicable.

## Output folders

| Folder | Contents |
|---|---|
| `output/` root | Canonical word-layer and sentence-layer JSON, grammar validation, integrity and table-validation reports |
| `output/phrases/` | Repeated phrase JSON/CSV and coverage summary; `exact-diacritics/` contains strict-spelling equivalents |
| `output/phrase-audit/` | Representation comparison and database audit |
| `output/sequences/` | POS/function sequence annotations, CSV summaries and sequence report |
| `output/analysis/` | Verb, derived-noun, vocabulary and POS/function frequency CSVs plus source-issue lists |
| `output/lexicon/` | Root families, surface forms, paradigms, noun features, pronouns, affixes, function words, hapax and proper-noun tables |
| `output/syntax/` | Case, valency, verb-preposition, idafa, adjective, particle-government, implicit-element, constituent and sentence-length tables |
| `output/reading/` | Surah reading profiles and ayah vocabulary-load tables |
| `output/memorization-order/` | Greedy orderings for words, phrases, roots, lemmas, verbs, ayahs, surahs, POS and functions |
| `output/frequency/csv/` | 81 distinct QAC/MASAQ/QUL frequency and reference CSV outputs; reference/taxonomy tables are relative symlinks to the single canonical copy in `data/reference/`; a byte-identical SARF feature-bundle alias is removed |
| `output/chunks/csv/` | 16 phrase/chunk, dependency, curriculum and teacher-review CSVs |
| `output/coverage/` | 17 dimension rankings, normalized word tokens, JSON summary, quality checks, study plan and HTML curves |
| `output/reports/` | Three generated analytical DOCX reports |
| `output/publishing/docx/` | Five generated book DOCX files |
| `output/publishing/xlsx/` | Four generated Excel workbooks |
| `output/publishing/pdf/` | Eight PDFs from the five book DOCX and three analytical DOCX reports |
| `output/publishing/` | Publishing manifests and workbook input fingerprint manifest |

## Snapshot inventory

At the current build:

- `build/`: 1 normalized WBW JSON, about 10.3 MiB.
- `output/`: 241 entries, about 435.9 MiB apparent size (including symlink targets):
  - 191 CSV
  - 27 JSON
  - 8 DOCX
  - 8 PDF
  - 4 XLSX
  - 2 TXT
  - 1 HTML
- `output/OUTPUT_MANIFEST.csv`: 241 SHA-256 inventory rows for generated files across `build/` and `output/` (the manifest does not hash itself).

The CSV extension count includes all analytical CSVs across all modules, not only the 81 frequency CSVs. Sixteen reference/methodology paths under the frequency-output folder are symlinks to canonical files, not second physical copies.

## Rebuild

From the project root:

```bash
./run_all.sh
```

The runner regenerates stages in dependency order and writes `output/OUTPUT_MANIFEST.csv` after the requested stage selection completes. Individual stages can be run when prerequisites already exist; see `README.md` for stage IDs.

## Git handling

`build/` and `output/` remain excluded by `.gitignore` in ordinary source-oriented commits to avoid repeatedly committing large generated files. They are nevertheless included in the full-release TAR.GZ. Remove the relevant `.gitignore` rules or force-add selected generated outputs if a project-hosting policy requires them to be tracked in Git.
