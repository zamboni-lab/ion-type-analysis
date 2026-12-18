from __future__ import annotations

import importlib
import sys
import zipfile

from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parent.parent
NOTEBOOKS = ROOT / "notebooks"
if str(NOTEBOOKS) not in sys.path:
    sys.path.insert(0, str(NOTEBOOKS))

import download_massive
import download_zenodo
import remove_empty


def test_import_download_massive_has_no_network_side_effects() -> None:
    reloaded = importlib.reload(download_massive)
    assert "download_public_data_usi.py" in reloaded.DEFAULT_SCRIPTS


def test_remove_empty_preserves_dotfiles_and_supports_dry_run(tmp_path: Path) -> None:
    gitkeep = tmp_path / ".gitkeep"
    gitkeep.write_text("", encoding="utf-8")
    one_liner = tmp_path / "empty.tsv"
    one_liner.write_text("header_only\n", encoding="utf-8")
    two_liner = tmp_path / "data.tsv"
    two_liner.write_text("header\nrow1\n", encoding="utf-8")

    checked, would_remove = remove_empty.remove_empty_files(tmp_path, dry_run=True)
    assert (checked, would_remove) == (2, 1)
    assert one_liner.exists()
    assert gitkeep.exists()

    checked, removed = remove_empty.remove_empty_files(tmp_path, dry_run=False)
    assert (checked, removed) == (2, 1)
    assert not one_liner.exists()
    assert two_liner.exists()
    assert gitkeep.exists()


def test_unzip_file_rejects_zip_slip_and_extracts_valid_archive(tmp_path: Path) -> None:
    good_zip = tmp_path / "good.zip"
    with zipfile.ZipFile(good_zip, "w") as zf:
        zf.writestr("nested/file.txt", "ok")
    out_dir = tmp_path / "extracted"
    out_dir.mkdir()
    download_zenodo.unzip_file(good_zip, out_dir)
    assert (out_dir / "nested" / "file.txt").read_text(encoding="utf-8") == "ok"

    evil_zip = tmp_path / "evil.zip"
    with zipfile.ZipFile(evil_zip, "w") as zf:
        zf.writestr("../escape.txt", "bad")
    with pytest.raises(ValueError, match="Unsafe zip entry"):
        download_zenodo.unzip_file(evil_zip, out_dir)


def test_download_zenodo_main_exits_nonzero_on_failure(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    def _fail(url: str, filename: str, *, timeout: int = 60) -> str:
        raise ValueError("not found")

    monkeypatch.setattr(download_zenodo, "get_file_from_zenodo", _fail)
    rc = download_zenodo.main(
        ["https://zenodo.org/records/1", "x.zip", str(tmp_path / "x.zip")],
    )
    assert rc == 1
