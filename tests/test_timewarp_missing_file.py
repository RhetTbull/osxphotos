"""Test that timewarp warns about photos whose original file is missing from disk (#2249)"""

from __future__ import annotations

import importlib
from types import SimpleNamespace
from typing import ClassVar

import pytest
from click.testing import CliRunner

from osxphotos.platform import is_macos

if not is_macos:
    pytest.skip("Skipping macOS only tests", allow_module_level=True)

from osxphotos.compare_exif import ExifDiff

# osxphotos.cli.timewarp is the command, which hides the module of the same name
timewarp_module = importlib.import_module("osxphotos.cli.timewarp")

MISSING = SimpleNamespace(uuid="UUID-MISSING", filename="missing.jpg")
PRESENT = SimpleNamespace(uuid="UUID-PRESENT", filename="present.jpg")


class FakePhotosDB:
    """Stands in for PhotosDB so that no Photos library is opened"""

    def get_photo(self, uuid: str) -> SimpleNamespace:
        path = None if uuid == MISSING.uuid else "/present.jpg"
        return SimpleNamespace(path=path)


class FakeExifDateTimeUpdater:
    """Records which photos would have been updated"""

    updated: ClassVar[list[tuple[str, str]]] = []

    def __init__(self, **kwargs):
        self.db = FakePhotosDB()

    def update_photos_from_exif(self, photo, use_file_modify_date=False):
        self.updated.append(("pull", photo.uuid))

    def update_exif_from_photos(self, photo) -> tuple[str, str]:
        self.updated.append(("push", photo.uuid))
        return "", ""


class FakePhotoCompare:
    """Returns the same comparison for every photo"""

    def __init__(self, **kwargs):
        self.db = FakePhotosDB()

    def timewarp_compare_exif(self, photo, plain: bool = False) -> ExifDiff:
        return ExifDiff(True, "2024-01-01", "12:00:00", "+0000", "", "", "")


@pytest.fixture
def run_timewarp(monkeypatch: pytest.MonkeyPatch):
    """Run the timewarp command on one missing and one present photo"""
    monkeypatch.setattr(
        timewarp_module,
        "get_photos_for_processing",
        lambda **kwargs: [MISSING, PRESENT],
    )
    monkeypatch.setattr(timewarp_module, "PhotoCompare", FakePhotoCompare)
    monkeypatch.setattr(timewarp_module, "ExifDateTimeUpdater", FakeExifDateTimeUpdater)
    monkeypatch.setattr(FakeExifDateTimeUpdater, "updated", [])

    def run(*args: str):
        return CliRunner().invoke(
            timewarp_module.timewarp,
            [*args, "--force", "--plain", "--exiftool-path", "/usr/bin/true"],
            terminal_width=500,
        )

    return run


@pytest.mark.parametrize(
    "options,updated",
    [
        (["--pull-exif"], [("pull", PRESENT.uuid)]),
        (["--push-exif"], [("push", PRESENT.uuid)]),
        (
            ["--pull-exif", "--push-exif"],
            [("pull", PRESENT.uuid), ("push", PRESENT.uuid)],
        ),
        (["--compare-exif"], []),
    ],
)
def test_timewarp_warns_missing_file(run_timewarp, options, updated):
    """A missing original file is reported once, without --verbose"""
    result = run_timewarp(*options)
    assert result.exit_code == 0, result.output
    stderr = " ".join(result.stderr.split())
    assert stderr.count("original file is missing") == 1
    assert MISSING.uuid in stderr
    assert PRESENT.uuid not in stderr
    assert FakeExifDateTimeUpdater.updated == updated


def test_timewarp_compare_exif_missing_file_stdout(run_timewarp):
    """The warning does not end up in the comparison output"""
    result = run_timewarp("--compare-exif")
    assert "original file is missing" not in result.stdout
    assert MISSING.uuid in result.stdout
