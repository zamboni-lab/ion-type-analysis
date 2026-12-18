from __future__ import annotations

import argparse

from pathlib import Path


def remove_empty_files(
    directory: Path,
    *,
    dry_run: bool = False,
) -> tuple[int, int]:
    """Remove non-hidden files in *directory* that contain at most one line."""
    if not directory.is_dir():
        raise NotADirectoryError(f"Not a directory: {directory}")

    checked = 0
    removed = 0
    for entry in sorted(directory.iterdir(), key=lambda p: p.name):
        if entry.name.startswith(".") or not entry.is_file():
            continue
        checked += 1
        lines = entry.read_text(encoding="utf-8", errors="ignore").splitlines(
            keepends=True,
        )
        if len(lines) <= 1:
            if not dry_run:
                entry.unlink()
            removed += 1
            action = "Would remove" if dry_run else "Removed"
            print(f"{action}: {entry}")
    return checked, removed


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Remove non-hidden files with at most one line in a directory.",
    )
    parser.add_argument(
        "-d",
        "--directory",
        type=Path,
        required=True,
        help="Path to the directory",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Report matching files without deleting them.",
    )
    args = parser.parse_args(argv)

    checked, removed = remove_empty_files(args.directory, dry_run=args.dry_run)
    print(
        f"Summary for {args.directory}: checked={checked}, "
        f"removed={removed}, kept={checked - removed}",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
