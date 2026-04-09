"""
file_organizer.py - Organize files in a directory by extension.

Usage:
    python file_organizer.py <source_dir> [--recursive] [--dry-run]
"""

import argparse
import shutil
from pathlib import Path

EXTENSION_GROUPS = {
    "images": {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg", ".webp"},
    "documents": {".pdf", ".doc", ".docx", ".txt", ".odt", ".rtf"},
    "spreadsheets": {".xls", ".xlsx", ".csv", ".ods"},
    "videos": {".mp4", ".mkv", ".avi", ".mov", ".wmv"},
    "audio": {".mp3", ".wav", ".flac", ".aac", ".ogg"},
    "archives": {".zip", ".tar", ".gz", ".bz2", ".7z", ".rar"},
    "code": {".py", ".js", ".ts", ".java", ".c", ".cpp", ".go", ".rs", ".sh"},
}


def get_category(suffix: str) -> str:
    suffix = suffix.lower()
    for category, extensions in EXTENSION_GROUPS.items():
        if suffix in extensions:
            return category
    return "misc"


def collect_files(source: Path, recursive: bool) -> list[Path]:
    if recursive:
        return [p for p in source.rglob("*") if p.is_file()]
    return [p for p in source.iterdir() if p.is_file()]


def organize(source_dir: str, recursive: bool = False, dry_run: bool = False) -> dict:
    source = Path(source_dir).resolve()
    if not source.is_dir():
        raise ValueError(f"Not a directory: {source}")

    files = collect_files(source, recursive)
    moved: dict[str, dict] = {}

    for file in files:
        file_size = file.stat().st_size
        category = get_category(file.suffix)
        dest_dir = source / category
        dest = dest_dir / file.name

        if dry_run:
            print(f"[dry-run] {file.name} → {category}/")
        else:
            dest_dir.mkdir(exist_ok=True)
            if dest.exists():
                stem = file.stem
                dest = dest_dir / f"{stem}_{file.stat().st_mtime_ns}{file.suffix}"
            shutil.move(str(file), str(dest))

        entry = moved.setdefault(category, {"files": [], "total_bytes": 0})
        entry["files"].append(file.name)
        entry["total_bytes"] += file_size

    return moved


def main():
    parser = argparse.ArgumentParser(description="Organize files by type.")
    parser.add_argument("source_dir", help="Directory to organize")
    parser.add_argument(
        "--recursive",
        action="store_true",
        help="Also organize files in subdirectories",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview moves without making changes",
    )
    args = parser.parse_args()

    result = organize(args.source_dir, recursive=args.recursive, dry_run=args.dry_run)

    # TODO: log each move to a JSON file so moves can be undone later
    total = sum(len(v["files"]) for v in result.values())
    print(f"\nOrganized {total} file(s):")
    for category, info in sorted(result.items()):
        size_kb = info["total_bytes"] / 1024
        print(f"  {category}/  ({len(info['files'])} file(s), {size_kb:.1f} KB)")


if __name__ == "__main__":
    main()
