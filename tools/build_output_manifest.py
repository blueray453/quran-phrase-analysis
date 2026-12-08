#!/usr/bin/env python3
"""Create a SHA-256 inventory for generated build/ and output/ artifacts."""
from __future__ import annotations
import argparse, csv, hashlib, os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()

def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", type=Path, default=ROOT)
    ap.add_argument("--output", type=Path, default=Path("output/OUTPUT_MANIFEST.csv"))
    a = ap.parse_args()
    base = a.root.resolve()
    target = (base / a.output).resolve()
    target.parent.mkdir(parents=True, exist_ok=True)
    files = []
    for folder in ("build", "output"):
        source = base / folder
        if not source.exists():
            continue
        for path in sorted(p for p in source.rglob("*") if p.is_file() and p.resolve() != target):
            rel = path.relative_to(base).as_posix()
            if path.is_symlink():
                kind = "reference-link"
                link_target = os.readlink(path)
            else:
                kind = "normalized-build" if folder == "build" else "generated-output"
                link_target = ""
            files.append((rel, path.stat().st_size, digest(path), kind, link_target))
    with target.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["path", "bytes", "sha256", "kind", "link_target"])
        w.writerows(files)
    print(f"Generated {target.relative_to(base)}: {len(files)} artifacts inventoried")

if __name__ == "__main__":
    main()
