#!/usr/bin/env python3
"""Find exact and near-duplicate folders using file hashes and relative paths."""

from __future__ import annotations

import argparse
import csv
import hashlib
import os
from collections import Counter
from pathlib import Path

IGNORE_DIRS = {
    ".git", ".hg", ".svn", "__pycache__", ".pytest_cache",
    ".mypy_cache", ".ruff_cache", "node_modules", ".venv", "venv",
}


def sha256_file(path: Path, cache: dict[tuple[str, int, int], str]) -> str:
    st = path.stat()
    key = (str(path.resolve()), st.st_size, st.st_mtime_ns)
    if key not in cache:
        h = hashlib.sha256()
        with path.open("rb") as f:
            for chunk in iter(lambda: f.read(1024 * 1024), b""):
                h.update(chunk)
        cache[key] = h.hexdigest()
    return cache[key]


def discover_folders(root: Path, recursive: bool) -> list[Path]:
    if not recursive:
        return sorted(
            (p for p in root.iterdir() if p.is_dir() and not p.is_symlink()
             and p.name not in IGNORE_DIRS),
            key=lambda p: str(p).lower(),
        )

    found: list[Path] = []
    for current, dirs, _files in os.walk(root, followlinks=False):
        dirs[:] = sorted(
            d for d in dirs
            if d not in IGNORE_DIRS and not (Path(current) / d).is_symlink()
        )
        p = Path(current)
        if p != root:
            found.append(p)
    return sorted(found, key=lambda p: str(p).lower())


def index_folder(folder: Path, hash_cache: dict) -> dict[str, str]:
    """Map each relative file path to its SHA-256 hash."""
    result: dict[str, str] = {}
    for current, dirs, files in os.walk(folder, followlinks=False):
        dirs[:] = sorted(
            d for d in dirs
            if d not in IGNORE_DIRS and not (Path(current) / d).is_symlink()
        )
        for name in files:
            path = Path(current) / name
            if path.is_symlink() or not path.is_file():
                continue
            rel = path.relative_to(folder).as_posix()
            try:
                result[rel] = sha256_file(path, hash_cache)
            except (OSError, PermissionError) as exc:
                print(f"WARNING: cannot read {path}: {exc}")
    return result


def is_ancestor(a: Path, b: Path) -> bool:
    try:
        b.relative_to(a)
        return a != b
    except ValueError:
        return False


def compare(a: Path, b: Path, files_a: dict[str, str], files_b: dict[str, str]) -> dict:
    paths_a, paths_b = set(files_a), set(files_b)
    common_paths = paths_a & paths_b
    same_path_same_content = sum(files_a[p] == files_b[p] for p in common_paths)

    hashes_a, hashes_b = Counter(files_a.values()), Counter(files_b.values())
    shared_content = sum((hashes_a & hashes_b).values())
    total = len(files_a) + len(files_b)

    content_dice = (200.0 * shared_content / total) if total else 0.0
    path_jaccard = (100.0 * len(common_paths) / len(paths_a | paths_b)) if (paths_a | paths_b) else 0.0
    score = max(content_dice, path_jaccard)

    exact = files_a == files_b
    if exact:
        classification = "EXACT_DUPLICATE"
    elif content_dice >= path_jaccard:
        classification = "NEAR_DUPLICATE_CONTENT"
    else:
        classification = "RELATED_PATHS_CHECK_VERSIONS"

    return {
        "folder_a": str(a),
        "folder_b": str(b),
        "classification": classification,
        "similarity_score_pct": round(score, 1),
        "content_overlap_pct": round(content_dice, 1),
        "relative_path_overlap_pct": round(path_jaccard, 1),
        "same_relative_path_and_content": same_path_same_content,
        "shared_identical_files_any_path": shared_content,
        "common_relative_paths": len(common_paths),
        "file_count_a": len(files_a),
        "file_count_b": len(files_b),
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Report exact and near-duplicate folders by SHA-256 and file paths."
    )
    parser.add_argument("root", nargs="?", default=".", help="folder containing the projects (default: current directory)")
    parser.add_argument("--recursive", action="store_true", help="compare every folder, not just immediate child folders")
    parser.add_argument("--threshold", type=float, default=35.0, help="minimum similarity percentage to report (default: 35)")
    parser.add_argument("--min-shared", type=int, default=2, help="minimum shared paths or identical file contents (default: 2)")
    parser.add_argument("--output", default="folder_similarity_report.csv", help="CSV report path")
    args = parser.parse_args()

    root = Path(args.root).expanduser().resolve()
    if not root.is_dir():
        parser.error(f"not a directory: {root}")

    folders = discover_folders(root, args.recursive)
    hash_cache: dict[tuple[str, int, int], str] = {}
    indexes: dict[Path, dict[str, str]] = {}

    print(f"Root: {root}")
    print(f"Folders discovered: {len(folders)}")
    print("Hashing files...")
    for i, folder in enumerate(folders, 1):
        indexes[folder] = index_folder(folder, hash_cache)
        if i % 10 == 0 or i == len(folders):
            print(f"  indexed {i}/{len(folders)} folders")

    rows: list[dict] = []
    for i, a in enumerate(folders):
        for b in folders[i + 1:]:
            # In recursive mode, avoid comparing a folder against its own parent/child.
            if args.recursive and (is_ancestor(a, b) or is_ancestor(b, a)):
                continue
            fa, fb = indexes[a], indexes[b]
            if not fa or not fb:
                continue
            row = compare(a, b, fa, fb)
            evidence = max(row["shared_identical_files_any_path"], row["common_relative_paths"])
            if row["similarity_score_pct"] >= args.threshold and evidence >= args.min_shared:
                rows.append(row)

    rows.sort(key=lambda r: (
        r["classification"] != "EXACT_DUPLICATE",
        -r["similarity_score_pct"],
        r["folder_a"].lower(),
        r["folder_b"].lower(),
    ))

    output = Path(args.output).expanduser()
    if not output.is_absolute():
        output = Path.cwd() / output
    output.parent.mkdir(parents=True, exist_ok=True)

    columns = [
        "folder_a", "folder_b", "classification", "similarity_score_pct",
        "content_overlap_pct", "relative_path_overlap_pct",
        "same_relative_path_and_content", "shared_identical_files_any_path",
        "common_relative_paths", "file_count_a", "file_count_b",
    ]
    with output.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)

    exact_count = sum(r["classification"] == "EXACT_DUPLICATE" for r in rows)
    print("\nFinished.")
    print(f"Folders checked: {len(folders)}")
    print(f"Unique files hashed: {len(hash_cache)}")
    print(f"Matching folder pairs: {len(rows)}")
    print(f"Exact duplicate pairs: {exact_count}")
    print(f"CSV report: {output}")

    if rows:
        print("\nTop matches:")
        for row in rows[:25]:
            print(
                f"[{row['classification']}] {row['similarity_score_pct']:5.1f}%  "
                f"{row['folder_a']}  <->  {row['folder_b']}"
            )
    else:
        print("No pairs met the selected threshold. Try --threshold 20 or --min-shared 1.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
