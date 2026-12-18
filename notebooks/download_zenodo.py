from __future__ import annotations

import argparse
import os
import urllib.parse
import zipfile

from pathlib import Path

import requests


ZENODO_BASE_URL = "https://zenodo.org"
DEFAULT_TIMEOUT_SECONDS = 60


def get_file_from_zenodo(
    url: str,
    filename: str,
    *,
    timeout: int = DEFAULT_TIMEOUT_SECONDS,
) -> str:
    """Fetch the first link containing *filename* from a Zenodo record page."""
    from bs4 import BeautifulSoup

    response = requests.get(url, timeout=timeout)
    if response.status_code != 200:
        raise ValueError(
            f"Failed to access {url} (status code: {response.status_code})",
        )

    soup = BeautifulSoup(response.content, "html.parser")
    urls = [a["href"] for a in soup.find_all("a", href=True) if filename in a["href"]]
    if not urls:
        raise ValueError(f"Can't get the link for '{filename}' on {url}")

    file_url = str(urls[0])
    if not file_url.startswith("http"):
        file_url = urllib.parse.urljoin(ZENODO_BASE_URL, file_url)
    return file_url


def download_file(
    file_url: str,
    output_path: str | Path,
    *,
    timeout: int = DEFAULT_TIMEOUT_SECONDS,
) -> None:
    """Stream *file_url* to *output_path* without buffering the entire archive."""
    dest = Path(output_path)
    dest.parent.mkdir(parents=True, exist_ok=True)
    with requests.get(file_url, stream=True, timeout=timeout) as response:
        if response.status_code != 200:
            raise ValueError(
                f"Failed to download the file from {file_url} "
                f"(status code: {response.status_code})",
            )
        with dest.open("wb") as fh:
            for chunk in response.iter_content(chunk_size=65536):
                if chunk:
                    fh.write(chunk)
    print(f"File downloaded successfully and saved to: {dest}")


def unzip_file(zip_path: str | Path, extract_to: str | Path) -> None:
    """Safely unzip *zip_path* into *extract_to*, rejecting path-traversal entries."""
    dest_root = Path(extract_to or ".").resolve()
    if not zipfile.is_zipfile(zip_path):
        raise ValueError(f"{zip_path} is not a valid zip file.")

    with zipfile.ZipFile(zip_path, "r") as zip_ref:
        for member in zip_ref.infolist():
            member_path = (dest_root / member.filename).resolve()
            if not member_path.is_relative_to(dest_root):
                raise ValueError(
                    f"Unsafe zip entry escapes target directory: {member.filename}",
                )
        zip_ref.extractall(dest_root)
    print(f"File unzipped successfully to: {dest_root}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Fetch a file link from a Zenodo page using a filename.",
    )
    parser.add_argument("url", type=str, help="The Zenodo URL to fetch data from.")
    parser.add_argument(
        "filename",
        type=str,
        help="The filename to search for in the file links.",
    )
    parser.add_argument(
        "output",
        type=str,
        help="Output file path to save the downloaded file.",
    )
    parser.add_argument(
        "--unzip",
        action="store_true",
        help="Flag to unzip the downloaded file.",
    )
    args = parser.parse_args(argv)

    try:
        file_url = get_file_from_zenodo(args.url, args.filename)
        download_file(file_url, args.output)
        if args.unzip:
            output_dir = os.path.dirname(args.output) or "."
            unzip_file(args.output, output_dir)
    except (ValueError, requests.RequestException, OSError) as exc:
        print(f"Error: {exc}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
