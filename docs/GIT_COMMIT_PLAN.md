# Suggested Git commit sequence

The consolidated repository is delivered as one clean project tree. If a staged, explanatory Git history is desired, use the following order when assembling the first commit series. Keep each commit buildable and run the relevant tests before committing.

1. `chore: initialize platform structure and tooling` — README, requirements, `.gitignore`, runner skeleton.
2. `data: add canonical source data and provenance manifest` — unique raw inputs, reference tables, source licenses and manifest.
3. `feat: add normalization and canonical grammar layers` — stages 01–03 and shared grammar library.
4. `feat: add phrase analysis and representation audits` — stages 04–05 and retained ayah databases.
5. `feat: add sequence morphology and reading analysis` — stages 06–10.
6. `feat: integrate QAC MASAQ and QUL reproducible analysis` — Stage 11, report generators and three legacy-only table generators.
7. `feat: integrate phrase chunk and curriculum dataset` — Stage 12 and its validator/report generator.
8. `feat: add coverage planning and study-list outputs` — Stage 13, CLI and optional Streamlit UI. Note this is a reimplementation because the original planner source was not in the archive.
9. `test: add end-to-end validation and query self-tests` — Stage 14, all test baselines and Stage 16.
10. `docs: add reports and source masters; generate publishing deliverables` — Stage 15, five DOCX masters, DOCX/XLSX/PDF builders, publishing manifest and validation record.

Do not commit regenerated `build/` or `output/` content by default. They are reproducible artifacts and are ignored by `.gitignore`; preserve only small test baselines and source manifests. Do not commit secrets or redistribute licensed source datasets without confirming their terms.
