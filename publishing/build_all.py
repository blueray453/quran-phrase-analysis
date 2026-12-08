#!/usr/bin/env python3
"""Generate the complete publishing deliverable set: DOCX, XLSX and PDF."""
from __future__ import annotations
import argparse, os, subprocess, sys, json, shutil, time, zipfile, xml.etree.ElementTree as ET
from pathlib import Path
from workbook_fingerprint import is_current as workbook_outputs_current

ROOT=Path(__file__).resolve().parents[1]
PY=sys.executable
PUBLISH=ROOT/"output"/"publishing"
DOCX=PUBLISH/"docx"
XLSX=PUBLISH/"xlsx"
PDF=PUBLISH/"pdf"

def run(cmd, timeout=None):
    print("$ "+" ".join(map(str,cmd)),flush=True)
    subprocess.run([str(x) for x in cmd],cwd=ROOT,check=True,timeout=timeout)

def validate_outputs(require_pdfs=True):
    expected_docx=[
      DOCX/"Quranic_Arabic_Complete_Grammar_and_Frequency_Analysis.docx",
      DOCX/"Quranic_Arabic_Curriculum_Irab_Case_and_Mood_Addendum.docx",
      DOCX/"Quranic_Arabic_Quantitative_Ism_Feature_Distributions.docx",
      DOCX/"Quranic_Arabic_Studio_Grammar_Architecture_Phrase_Analysis_v2.docx",
      DOCX/"Quranic_Arabic_Studio_Revised_Curriculum_and_Product_Plan.docx",
      ROOT/"output"/"reports"/"complete_analysis_report.docx",
      ROOT/"output"/"reports"/"quantitative_ism_report.docx",
      ROOT/"output"/"reports"/"curriculum_alignment_and_chunk_dataset.docx",
    ]
    expected_xlsx=[
      "Quranic_Arabic_Data_Analysis.xlsx",
      "Quranic_Arabic_Irab_Case_and_Mood_Analysis.xlsx",
      "Quranic_Sarf_Nahw_Frequency.xlsx",
      "Quranic_Vocabulary_Frequency.xlsx",
    ]
    expected_pdfs=[PDF/(p.stem+".pdf") for p in expected_docx]
    required_groups=[expected_docx, [XLSX/n for n in expected_xlsx]]
    if require_pdfs:
        required_groups.append(expected_pdfs)
    for paths in required_groups:
        missing=[str(p.relative_to(ROOT)) for p in paths if not p.is_file() or p.stat().st_size<1024]
        if missing: raise RuntimeError(f"Missing or suspiciously small publishing deliverables: {missing}")
    for p in expected_docx:
        with zipfile.ZipFile(p) as z:
            if z.testzip() is not None or "word/document.xml" not in z.namelist():
                raise RuntimeError(f"Invalid DOCX package: {p}")
    expected_sheets={
        "Quranic_Arabic_Data_Analysis.xlsx":4,
        "Quranic_Arabic_Irab_Case_and_Mood_Analysis.xlsx":9,
        "Quranic_Sarf_Nahw_Frequency.xlsx":4,
        "Quranic_Vocabulary_Frequency.xlsx":1,
    }
    for name in expected_xlsx:
        p=XLSX/name
        with zipfile.ZipFile(p) as z:
            if z.testzip() is not None or "xl/workbook.xml" not in z.namelist():
                raise RuntimeError(f"Invalid XLSX package: {p}")
            wb=ET.fromstring(z.read("xl/workbook.xml"))
            sheet_count=len(wb.findall(".//{http://schemas.openxmlformats.org/spreadsheetml/2006/main}sheet"))
            if sheet_count != expected_sheets[name]:
                raise RuntimeError(f"{p.name}: expected {expected_sheets[name]} sheets, got {sheet_count}")
    if require_pdfs:
        for p in expected_pdfs:
            if p.read_bytes()[:5] != b"%PDF-":
                raise RuntimeError(f"Invalid PDF header: {p}")
    return expected_docx,expected_xlsx

def convert_pdfs():
    if shutil.which("soffice") is None:
        raise RuntimeError("LibreOffice (soffice) is required to generate the eight PDFs. Install LibreOffice or rerun publishing/build_all.py --skip-pdf.")
    PDF.mkdir(parents=True,exist_ok=True)
    docs=sorted(DOCX.glob("*.docx")) + sorted((ROOT/"output"/"reports").glob("*.docx"))
    if len(docs) != 8:
        raise RuntimeError(f"Expected 8 DOCX sources (5 books + 3 analytical reports), found {len(docs)}: {[p.name for p in docs]}")
    # Remove existing PDFs first; LibreOffice may otherwise leave stale files untouched.
    for doc in docs:
        target=PDF/(doc.stem+".pdf")
        if target.exists():
            target.unlink()
    profile=Path("/tmp")/f"lo_quran_publishing_{os.getpid()}"
    cmd=["soffice",f"-env:UserInstallation={profile.as_uri()}","--headless","--convert-to","pdf","--outdir",str(PDF),*[str(p) for p in docs]]
    run(cmd,timeout=300)

def make_manifest(expected_docx,expected_xlsx,include_pdfs=True):
    files=[]
    import hashlib
    pdf_paths=[PDF/(p.stem+".pdf") for p in expected_docx]
    if include_pdfs:
        pdf_paths=[p for p in pdf_paths if p.is_file()]
    else:
        pdf_paths=[]
    for kind,paths in [
        ("docx", expected_docx),
        ("xlsx", [XLSX/n for n in expected_xlsx]),
        ("pdf", pdf_paths),
    ]:
        for p in sorted(paths):
            h=hashlib.sha256(p.read_bytes()).hexdigest()
            files.append({"type":kind,"path":str(p.relative_to(ROOT)),"bytes":p.stat().st_size,"sha256":h})
    manifest={"status":"generated","docx_count":len(expected_docx),"xlsx_count":len(expected_xlsx),
              "pdf_count":len([x for x in files if x["type"]=="pdf"]),"outputs":files}
    (PUBLISH/"publishing_manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding="utf-8")
    return manifest

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--skip-workbooks",action="store_true")
    ap.add_argument("--force-workbooks",action="store_true",
                    help="Rebuild all four XLSX deliverables even when source fingerprints are unchanged.")
    ap.add_argument("--skip-pdf",action="store_true")
    a=ap.parse_args()
    DOCX.mkdir(parents=True,exist_ok=True); XLSX.mkdir(parents=True,exist_ok=True); PDF.mkdir(parents=True,exist_ok=True)
    run([PY,"publishing/generate_documents.py"],timeout=180)
    if not a.skip_workbooks:
        if not a.force_workbooks and workbook_outputs_current():
            print("Workbook inputs are unchanged; reusing the verified XLSX build. Use --force-workbooks to regenerate.",flush=True)
        else:
            run([PY,"publishing/generate_workbooks.py","--skip-vocabulary"],timeout=300)
            time.sleep(8)
            # Keep the large Arabic workbook in its own artifact_tool process.
            vocab_error = None
            for attempt in range(1,4):
                try:
                    run([PY,"publishing/generate_workbooks.py","--only-vocabulary"],timeout=300)
                    vocab_error = None
                    break
                except subprocess.CalledProcessError as e:
                    vocab_error = e
                    if attempt < 3:
                        print(f"Vocabulary workbook export failed (attempt {attempt}/3); cooling down before retry.",flush=True)
                        time.sleep(12)
            if vocab_error is not None:
                raise vocab_error
    if not a.skip_pdf:
        convert_pdfs()
    expected_docx,expected_xlsx=validate_outputs(require_pdfs=not a.skip_pdf)
    manifest=make_manifest(expected_docx,expected_xlsx,include_pdfs=not a.skip_pdf)
    print("Publishing outputs complete:",manifest["docx_count"],"DOCX,",manifest["xlsx_count"],"XLSX,",manifest["pdf_count"],"PDF",flush=True)

if __name__=="__main__":
    main()
