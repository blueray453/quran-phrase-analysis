#!/usr/bin/env python3
"""Fingerprint canonical inputs and generated XLSX deliverables for cache validation."""
from __future__ import annotations
import hashlib
import json
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FREQ = ROOT / "output" / "frequency" / "csv"
OUT = ROOT / "output" / "publishing"
WORKBOOK_NAMES = [
    "Quranic_Arabic_Data_Analysis.xlsx",
    "Quranic_Arabic_Irab_Case_and_Mood_Analysis.xlsx",
    "Quranic_Sarf_Nahw_Frequency.xlsx",
    "Quranic_Vocabulary_Frequency.xlsx",
]

def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()

def current_inputs():
    paths = list(FREQ.glob("*.csv"))
    paths.extend([
        ROOT / "output" / "analysis" / "quran-verb-form-occurrences.csv",
        ROOT / "data" / "Quranic" / "MASAQ.csv",
        ROOT / "publishing" / "blueprints" / "workbook_static_sheets.json",
    ])
    paths = sorted({p.resolve() for p in paths}, key=lambda p: str(p))
    missing = [str(p) for p in paths if not p.is_file()]
    if missing:
        raise FileNotFoundError("Missing workbook source inputs: " + ", ".join(missing))
    return [
        {"path": str(p.relative_to(ROOT)), "bytes": p.stat().st_size, "sha256": sha256(p)}
        for p in paths
    ]

def write_manifest():
    inputs = current_inputs()
    outputs = []
    for name in WORKBOOK_NAMES:
        p = OUT / "xlsx" / name
        if not p.is_file():
            raise FileNotFoundError(f"Workbook output missing: {p}")
        with zipfile.ZipFile(p) as z:
            if z.testzip() is not None or "xl/workbook.xml" not in z.namelist():
                raise ValueError(f"Workbook package is invalid: {p}")
        outputs.append({"path": str(p.relative_to(ROOT)), "bytes": p.stat().st_size, "sha256": sha256(p)})
    report = {"schema_version": 1, "inputs": inputs, "workbooks": outputs}
    (OUT / "workbook_source_manifest.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return report

def is_current():
    path = OUT / "workbook_source_manifest.json"
    if not path.is_file():
        return False
    try:
        old = json.loads(path.read_text(encoding="utf-8"))
        if old.get("inputs") != current_inputs():
            return False
        for item in old.get("workbooks", []):
            p = ROOT / item["path"]
            if not p.is_file() or p.stat().st_size != item["bytes"] or sha256(p) != item["sha256"]:
                return False
        return len(old.get("workbooks", [])) == len(WORKBOOK_NAMES)
    except Exception:
        return False

if __name__ == "__main__":
    print("Current:", is_current())
