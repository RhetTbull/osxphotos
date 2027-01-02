"""Regression tests for changing the filename extension of an existing export."""

from __future__ import annotations

import pathlib
import shutil
from types import SimpleNamespace

import pytest
from click.testing import CliRunner

from osxphotos.cli import export
from osxphotos.export_db import ExportDB, ExportDBInMemory
from osxphotos.exportoptions import ExportOptions
from osxphotos.fileutil import FileUtilMacOS
from osxphotos.photoexporter import PhotoExporter
from osxphotos.platform import is_macos
from osxphotos.stat_cache import DirectoryStatCache

from .conftest import repo_path

TIFF_UUID = "8846E3E6-8AC8-4857-8448-E3D025784410"
TEST_LIBRARY = repo_path("tests/Test-13.0.0.photoslibrary")
JPEG_UUID = "E9BC5C36-7CD1-40A1-A72B-8B8FAC227D51"
OTHER_UUID = "44D459D6-3D7C-412F-8218-88797C1D1118"


@pytest.fixture(scope="module")
def export_library(tmp_path_factory: pytest.TempPathFactory) -> pathlib.Path:
    parent = tmp_path_factory.mktemp("extension-library")
    return shutil.copytree(
        TEST_LIBRARY, parent / "fixture.photoslibrary", symlinks=True
    )


@pytest.mark.skipif(not is_macos, reason="TIFF-to-JPEG conversion requires macOS")
def test_update_preserves_stem_when_conversion_changes_extension(
    tmp_path: pathlib.Path,
    export_library: pathlib.Path,
    monkeypatch: pytest.MonkeyPatch,
):
    # Supply a JPEG at the encoder boundary so this test covers export naming
    # and cleanup independently of the Mac's image conversion backend.
    fixture = export_library / "originals" / "E" / f"{JPEG_UUID}.jpeg"

    def supply_jpeg(src: str, dest: str, compression_quality: float) -> None:
        assert pathlib.Path(src).suffix == ".tiff"
        shutil.copyfile(fixture, dest)

    monkeypatch.setattr(FileUtilMacOS, "convert_to_jpeg", staticmethod(supply_jpeg))
    runner = CliRunner()
    args = [
        str(tmp_path),
        "--library",
        str(export_library),
        "--uuid",
        TIFF_UUID,
    ]
    first_result = runner.invoke(export, args)
    assert first_result.exit_code == 0, first_result.output
    assert (tmp_path / "IMG_1693.tif").is_file()

    jpeg_args = [*args, "--update", "--convert-to-jpeg"]
    jpeg_result = runner.invoke(export, jpeg_args)
    assert jpeg_result.exit_code == 0, jpeg_result.output
    assert sorted(path.name for path in tmp_path.glob("IMG_1693*")) == [
        "IMG_1693.jpeg",
        "IMG_1693.tif",
    ], jpeg_result.output

    jpg_args = [*jpeg_args, "--jpeg-ext", "jpg"]
    jpg_result = runner.invoke(export, jpg_args)
    assert jpg_result.exit_code == 0, jpg_result.output
    assert sorted(path.name for path in tmp_path.glob("IMG_1693*")) == [
        "IMG_1693.jpeg",
        "IMG_1693.jpg",
        "IMG_1693.tif",
    ], jpg_result.output

    cleanup_result = runner.invoke(export, [*jpg_args, "--cleanup"])
    assert cleanup_result.exit_code == 0, cleanup_result.output
    assert [path.name for path in tmp_path.glob("IMG_1693*")] == ["IMG_1693.jpg"]
    assert (tmp_path / "IMG_1693.jpg").read_bytes().startswith(b"\xff\xd8")


def test_jpeg_ext_update_preserves_stem_for_an_existing_jpeg(
    tmp_path: pathlib.Path, export_library: pathlib.Path
):
    runner = CliRunner()
    args = [
        str(tmp_path),
        "--library",
        str(export_library),
        "--uuid",
        JPEG_UUID,
        "--skip-edited",
    ]
    first_result = runner.invoke(export, [*args, "--jpeg-ext", "jpeg"])
    assert first_result.exit_code == 0, first_result.output
    original = tmp_path / "wedding.jpeg"
    assert original.is_file()

    update_result = runner.invoke(export, [*args, "--update", "--jpeg-ext", "jpg"])
    assert update_result.exit_code == 0, update_result.output
    assert sorted(path.name for path in tmp_path.glob("wedding*")) == [
        "wedding.jpeg",
        "wedding.jpg",
    ], update_result.output
    assert (tmp_path / "wedding.jpg").read_bytes() == original.read_bytes()


@pytest.mark.parametrize("force_update", [False, True])
@pytest.mark.parametrize("use_stat_cache", [False, True])
def test_update_ignores_own_export_and_associated_files(
    tmp_path: pathlib.Path, force_update: bool, use_stat_cache: bool
):
    db = ExportDB(tmp_path / "export.db", tmp_path)
    for name in ("IMG_1693.tif", "IMG_1693.mov", "IMG_1693.xmp"):
        path = tmp_path / name
        path.touch()
        db.create_or_get_file_record(path, TIFF_UUID)

    exporter = PhotoExporter(SimpleNamespace(uuid=TIFF_UUID, _verbose=None))
    dest = tmp_path / "IMG_1693.jpeg"
    options = ExportOptions(
        export_db=db,
        update=not force_update,
        force_update=force_update,
        stat_cache=DirectoryStatCache() if use_stat_cache else None,
    )
    assert exporter._get_dest_path(dest, options) == dest


@pytest.mark.parametrize("owner", [None, OTHER_UUID])
@pytest.mark.parametrize("collision_suffix", [".mov", ".jpeg"])
def test_update_retains_untracked_and_other_photo_collisions(
    tmp_path: pathlib.Path, owner: str | None, collision_suffix: str
):
    db = ExportDB(tmp_path / "export.db", tmp_path)
    old_export = tmp_path / "IMG_1693.tif"
    old_export.touch()
    db.create_or_get_file_record(old_export, TIFF_UUID)
    collision = old_export.with_suffix(collision_suffix)
    collision.write_bytes(b"keep this file")
    if owner:
        db.create_or_get_file_record(collision, owner)

    exporter = PhotoExporter(SimpleNamespace(uuid=TIFF_UUID, _verbose=None))
    dest = tmp_path / "IMG_1693.jpeg"
    options = ExportOptions(export_db=db, update=True)
    assert exporter._get_dest_path(dest, options) == tmp_path / "IMG_1693 (1).jpeg"
    assert collision.read_bytes() == b"keep this file"


def test_update_prefers_the_existing_same_extension_record(tmp_path: pathlib.Path):
    db = ExportDB(tmp_path / "export.db", tmp_path)
    existing = tmp_path / "IMG_1693 (1).jpeg"
    existing.touch()
    db.create_or_get_file_record(existing, TIFF_UUID)

    exporter = PhotoExporter(SimpleNamespace(uuid=TIFF_UUID, _verbose=None))
    options = ExportOptions(export_db=db, update=True)
    assert exporter._get_dest_path(tmp_path / "IMG_1693.jpeg", options) == existing


def test_dry_run_update_resolves_collisions_from_db_only(tmp_path: pathlib.Path):
    db = ExportDBInMemory(tmp_path / "export.db", tmp_path)
    dest = tmp_path / "IMG_1693.jpeg"
    dest.with_suffix(".tif").touch()
    exporter = PhotoExporter(SimpleNamespace(uuid=TIFF_UUID, _verbose=None))
    options = ExportOptions(export_db=db, update=True, dry_run=True)

    assert exporter._get_dest_path(dest, options) == dest
    db.create_or_get_file_record(dest, OTHER_UUID)
    assert exporter._get_dest_path(dest, options) == tmp_path / "IMG_1693 (1).jpeg"
