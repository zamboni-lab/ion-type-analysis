from __future__ import annotations

import argparse
import importlib
import sys
import urllib.error
import urllib.request

from pathlib import Path


DEFAULT_SCRIPTS: dict[str, str] = {
    "sanitize_filename.py": (
        "https://raw.githubusercontent.com/Wang-Bioinformatics-Lab/"
        "downloadpublicdata/main/bin/sanitize_filename.py"
    ),
    "download_raw.py": (
        "https://raw.githubusercontent.com/Wang-Bioinformatics-Lab/"
        "downloadpublicdata/main/bin/download_raw.py"
    ),
    "download_public_data_usi.py": (
        "https://raw.githubusercontent.com/Wang-Bioinformatics-Lab/"
        "downloadpublicdata/main/bin/download_public_data_usi.py"
    ),
}


def download_script(
    url: str,
    dest_path: str | Path,
    *,
    timeout: float = 30.0,
) -> Path:
    """Download a helper script from *url* to *dest_path* with an explicit timeout."""
    target = Path(dest_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(url, timeout=timeout) as response:
        target.write_bytes(response.read())
    return target


def download_all_scripts(
    dest_dir: str | Path = "notebooks",
    scripts: dict[str, str] | None = None,
    *,
    timeout: float = 30.0,
) -> list[Path]:
    """Download all configured upstream download helper scripts into *dest_dir*."""
    root = Path(dest_dir)
    downloaded: list[Path] = []
    for filename, url in (scripts or DEFAULT_SCRIPTS).items():
        downloaded.append(download_script(url, root / filename, timeout=timeout))
    return downloaded


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Fetch upstream Wang-Bioinformatics-Lab MassIVE helper scripts "
            "and invoke download_public_data_usi.main()."
        ),
    )
    parser.add_argument(
        "--dest-dir",
        type=Path,
        default=Path("notebooks"),
        help="Directory where helper scripts are written.",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=30.0,
        help="HTTP request timeout in seconds.",
    )
    parser.add_argument(
        "--download-only",
        action="store_true",
        help="Download scripts without importing or executing them.",
    )
    args = parser.parse_args(argv)

    try:
        download_all_scripts(args.dest_dir, timeout=args.timeout)
    except (OSError, urllib.error.URLError) as exc:
        print(f"Error downloading helper scripts: {exc}", file=sys.stderr)
        return 1

    if args.download_only:
        return 0

    dest_str = str(args.dest_dir.resolve())
    if dest_str not in sys.path:
        sys.path.insert(0, dest_str)
    mod = importlib.import_module("download_public_data_usi")
    mod.main()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
