# Editable narrative masters

These five DOCX files are the authored narrative/teaching sources for the publishing pipeline. `publishing/generate_documents.py` opens each master, refreshes its mapped statistical tables from current canonical outputs, and saves a new DOCX under `output/publishing/docx/`.

Do not edit the generated output DOCX files directly. Edit the corresponding master here, then rebuild. The Studio Grammar Architecture document has no mapped dynamic statistics tables; its authored content and teaching tables are preserved unchanged through the generator.
