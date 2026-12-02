"""Test SidecarWriter"""

import dataclasses
import json
import os
import pathlib

import pytest

from osxphotos import PhotosDB
from osxphotos._constants import (
    _UNKNOWN_PERSON,
    SIDECAR_EXIFTOOL,
    SIDECAR_JSON,
    SIDECAR_XMP,
)
from osxphotos.exiftool import get_exiftool_path
from osxphotos.exifwriter import ExifOptions
from osxphotos.exportoptions import ExportOptions, ExportResults
from osxphotos.sidecars import SidecarWriter, exiftool_json_sidecar, xmp_sidecar

PHOTOS_DB = "tests/Test-13.0.0.photoslibrary"

# Pumkins1 has (almost) all metadata fields
UUID_ALL_METADATA = "F12384F6-CD17-4151-ACBA-AE0E3688539E"  # Pumkins1.jpg
UUID_MERGE_KEYWORDS = "1EB2B765-0765-43BA-A90C-0D0580E6172C"  # Pumpkins3.jpg
UUID_UNNAMED_FACE = "3DD2C897-F19E-4CA6-8C22-B027D5A71907"  # IMG_4547.jpg

# determine if exiftool installed so exiftool tests can be skipped
try:
    exiftool_path = get_exiftool_path()
except FileNotFoundError:
    exiftool_path = None


@pytest.fixture(scope="module")
def photosdb():
    return PhotosDB(dbfile=os.path.join(os.getcwd(), PHOTOS_DB))


def test_xmp_sidecar(photosdb: PhotosDB):
    """Test xmp_sidecar function"""
    photo = photosdb.get_photo(UUID_ALL_METADATA)
    options = ExportOptions()
    sidecar = xmp_sidecar(photo, options)

    # this doesn't validate the entire XMP sidecar, just that expected metadata appears in the sidecar
    assert "Girls with pumpkins" in sidecar
    assert "<stArea:h>0.090346</stArea:h>" in sidecar


def test_xmp_sidecar_template(photosdb: PhotosDB):
    """Test xmp_sidecar function with a template"""
    photo = photosdb.get_photo(UUID_ALL_METADATA)
    options = ExportOptions(keyword_template=["FooBar"])
    sidecar = xmp_sidecar(photo=photo, options=options)
    assert "FooBar" in sidecar


def test_xmp_sidecar_skips_unnamed_faces(photosdb: PhotosDB):
    """Test xmp_sidecar excludes unnamed face regions, like the exiftool sidecar (#1626)"""
    # Pumpkins3 has two named faces (Katie, Suzy) and one unnamed face
    sidecar = xmp_sidecar(photosdb.get_photo(UUID_MERGE_KEYWORDS), ExportOptions())
    assert "<mwg-rs:Name></mwg-rs:Name>" not in sidecar
    assert "<MPReg:PersonDisplayName></MPReg:PersonDisplayName>" not in sidecar
    assert sidecar.count("<mwg-rs:Type>Face</mwg-rs:Type>") == 2
    assert sidecar.count("<MPReg:PersonDisplayName>") == 2

    # IMG_4547 has only an unnamed face so no region block should be written
    sidecar = xmp_sidecar(photosdb.get_photo(UUID_UNNAMED_FACE), ExportOptions())
    assert "<mwg-rs:Regions" not in sidecar
    assert "<MP:RegionInfo" not in sidecar


@pytest.mark.skipif(exiftool_path is None, reason="exiftool not installed")
def test_xmp_sidecar_merge_keywords_persons(photosdb: PhotosDB):
    """Test merge_merge_exif_keywords, merge_exif_persons"""
    photo = photosdb.get_photo(UUID_MERGE_KEYWORDS)

    # sourcery skip: extract-duplicate-method, no-conditionals-in-tests, no-loop-in-tests

    # first without merge_*
    options = ExportOptions()
    sidecar = xmp_sidecar(photo, options)

    for person in photo.persons:
        if person == _UNKNOWN_PERSON:
            continue
        assert f"<rdf:li>{person}</rdf:li>" in sidecar

    for keyword in photo.keywords:
        assert f"<rdf:li>{keyword}</rdf:li>" in sidecar

    assert "<rdf:li>Tim</rdf:li>" not in sidecar
    assert "<rdf:li>Test</rdf:li>" not in sidecar

    # now with merge_*
    options = ExportOptions(merge_exif_keywords=True, merge_exif_persons=True)
    sidecar = xmp_sidecar(photo, options)

    for person in photo.persons:
        if person == _UNKNOWN_PERSON:
            continue
        assert f"<rdf:li>{person}</rdf:li>" in sidecar

    for keyword in photo.keywords:
        assert f"<rdf:li>{keyword}</rdf:li>" in sidecar

    assert "<rdf:li>Tim</rdf:li>" in sidecar
    assert "<rdf:li>Test</rdf:li>" in sidecar


def test_sidecarwriter_json(photosdb: PhotosDB, tmp_path: pathlib.Path):
    """Test SidecarWriter with JSON output"""
    photo = photosdb.get_photo(UUID_ALL_METADATA)
    sidecar_writer = SidecarWriter(photo)
    options = ExportOptions(sidecar=SIDECAR_JSON)
    results = sidecar_writer.write_sidecar_files(
        tmp_path / "test.jpg", options, ExportResults()
    )
    assert len(results.sidecar_json_written) == 1
    assert pathlib.Path(results.sidecar_json_written[0]).name == "test.jpg.json"
    with open(results.sidecar_json_written[0], "r") as fp:
        sidecar_dict = json.load(fp)[0]
    assert sidecar_dict["IPTC:Keywords"] == photo.keywords


def test_sidecarwriter_exiftool(photosdb: PhotosDB, tmp_path: pathlib.Path):
    """Test SidecarWriter with exiftool JSON output"""
    photo = photosdb.get_photo(UUID_ALL_METADATA)
    sidecar_writer = SidecarWriter(photo)
    options = ExportOptions(sidecar=SIDECAR_EXIFTOOL)
    results = sidecar_writer.write_sidecar_files(
        tmp_path / "test.jpg", options, ExportResults()
    )
    assert len(results.sidecar_exiftool_written) == 1
    assert pathlib.Path(results.sidecar_exiftool_written[0]).name == "test.jpg.json"
    with open(results.sidecar_exiftool_written[0], "r") as fp:
        sidecar_dict = json.load(fp)[0]
    assert sidecar_dict["Keywords"] == photo.keywords


def test_sidecarwriter_xmp_exiftool(photosdb: PhotosDB, tmp_path: pathlib.Path):
    """Test SidecarWriter with multi-sidecar output"""
    photo = photosdb.get_photo(UUID_ALL_METADATA)
    sidecar_writer = SidecarWriter(photo)
    options = ExportOptions(sidecar=SIDECAR_EXIFTOOL | SIDECAR_XMP)
    results = sidecar_writer.write_sidecar_files(
        tmp_path / "test.jpg", options, ExportResults()
    )
    assert len(results.sidecar_exiftool_written) == 1
    assert len(results.sidecar_xmp_written) == 1
    assert pathlib.Path(results.sidecar_exiftool_written[0]).name == "test.jpg.json"
    assert pathlib.Path(results.sidecar_xmp_written[0]).name == "test.jpg.xmp"


def test_sidecarwriter_xmp_json(photosdb: PhotosDB, tmp_path: pathlib.Path):
    """Test SidecarWriter with multi-sidecar output and drop extension"""
    photo = photosdb.get_photo(UUID_ALL_METADATA)
    sidecar_writer = SidecarWriter(photo)
    options = ExportOptions(sidecar=SIDECAR_JSON | SIDECAR_XMP, sidecar_drop_ext=True)
    results = sidecar_writer.write_sidecar_files(
        tmp_path / "test.jpg", options, ExportResults()
    )
    assert len(results.sidecar_json_written) == 1
    assert len(results.sidecar_xmp_written) == 1
    assert pathlib.Path(results.sidecar_json_written[0]).name == "test.json"
    assert pathlib.Path(results.sidecar_xmp_written[0]).name == "test.xmp"


def test_sidecarwriter_update_skips_render_when_sidecar_inputs_unchanged(
    photosdb: PhotosDB, tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch
):
    """Built-in sidecars should skip rendering when digest, signature, and file sig match."""
    photo = photosdb.get_photo(UUID_ALL_METADATA)
    sidecar_writer = SidecarWriter(photo)
    from osxphotos.export_db import ExportDBTemp

    export_db = ExportDBTemp()
    dest = tmp_path / "test.jpg"
    dest.write_text("image")

    options = ExportOptions(
        sidecar=SIDECAR_JSON | SIDECAR_XMP,
        export_db=export_db,
    )
    sidecar_writer.write_sidecar_files(dest, options, ExportResults())
    with export_db.create_or_get_file_record(dest, photo.uuid) as record:
        record.digest = photo.hexdigest

    update_options = dataclasses.replace(options, update=True)

    def _unexpected_render(*args, **kwargs):
        raise AssertionError("sidecar content should not have been rendered")

    monkeypatch.setattr(
        "osxphotos.sidecars.exiftool_json_sidecar",
        _unexpected_render,
    )
    monkeypatch.setattr(sidecar_writer, "xmp_sidecar", _unexpected_render)

    results = sidecar_writer.write_sidecar_files(dest, update_options, ExportResults())

    assert len(results.sidecar_json_skipped) == 1
    assert len(results.sidecar_xmp_skipped) == 1


def _shift_mtime(path: pathlib.Path, seconds: float):
    """Move a file's mtime forward without touching its content, the way a delayed
    write-back flush on a network share does."""
    st = path.stat()
    os.utime(path, (st.st_atime, st.st_mtime + seconds))


def test_sidecarwriter_update_sig_drift_unchanged_content_not_rewritten(
    photosdb: PhotosDB, tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch
):
    """A sidecar whose mtime moved after it was recorded but whose content is unchanged
    must be skipped, not rewritten, and its stored signature refreshed so the next run
    takes the fast path."""
    photo = photosdb.get_photo(UUID_ALL_METADATA)
    sidecar_writer = SidecarWriter(photo)
    from osxphotos.export_db import ExportDBTemp

    export_db = ExportDBTemp()
    dest = tmp_path / "test.jpg"
    dest.write_text("image")

    options = ExportOptions(sidecar=SIDECAR_JSON | SIDECAR_XMP, export_db=export_db)
    sidecar_writer.write_sidecar_files(dest, options, ExportResults())
    with export_db.create_or_get_file_record(dest, photo.uuid) as record:
        record.digest = photo.hexdigest

    sidecars = [tmp_path / "test.jpg.json", tmp_path / "test.jpg.xmp"]
    for sidecar in sidecars:
        _shift_mtime(sidecar, 40)
    drifted_mtimes = [sidecar.stat().st_mtime for sidecar in sidecars]

    update_options = dataclasses.replace(options, update=True)
    results = sidecar_writer.write_sidecar_files(dest, update_options, ExportResults())

    assert not results.sidecar_json_written
    assert not results.sidecar_xmp_written
    assert len(results.sidecar_json_skipped) == 1
    assert len(results.sidecar_xmp_skipped) == 1
    # not rewritten: a write would have reset the mtime
    assert [sidecar.stat().st_mtime for sidecar in sidecars] == drifted_mtimes

    # the refreshed signature lets the next run skip without rendering at all
    def _unexpected_render(*args, **kwargs):
        raise AssertionError("sidecar content should not have been rendered")

    monkeypatch.setattr("osxphotos.sidecars.exiftool_json_sidecar", _unexpected_render)
    monkeypatch.setattr(sidecar_writer, "xmp_sidecar", _unexpected_render)
    results = sidecar_writer.write_sidecar_files(dest, update_options, ExportResults())
    assert len(results.sidecar_json_skipped) == 1
    assert len(results.sidecar_xmp_skipped) == 1


def test_sidecarwriter_update_sig_drift_changed_content_rewritten(
    photosdb: PhotosDB, tmp_path: pathlib.Path
):
    """A sidecar whose content on disk no longer matches what osxphotos wrote is still
    rewritten on --update."""
    photo = photosdb.get_photo(UUID_ALL_METADATA)
    sidecar_writer = SidecarWriter(photo)
    from osxphotos.export_db import ExportDBTemp

    export_db = ExportDBTemp()
    dest = tmp_path / "test.jpg"
    dest.write_text("image")

    options = ExportOptions(sidecar=SIDECAR_JSON, export_db=export_db)
    sidecar_writer.write_sidecar_files(dest, options, ExportResults())
    with export_db.create_or_get_file_record(dest, photo.uuid) as record:
        record.digest = photo.hexdigest

    sidecar = tmp_path / "test.jpg.json"
    expected = sidecar.read_text()
    sidecar.write_text("[]")
    _shift_mtime(sidecar, 40)

    update_options = dataclasses.replace(options, update=True)
    results = sidecar_writer.write_sidecar_files(dest, update_options, ExportResults())

    assert len(results.sidecar_json_written) == 1
    assert sidecar.read_text() == expected


def test_exiftool_json_sidecar(photosdb: PhotosDB):
    """Test exiftool_json_sidecar()"""
    photo = photosdb.get_photo(UUID_ALL_METADATA)
    options = ExportOptions()
    sidecar = exiftool_json_sidecar(photo=photo, options=options)
    sidecar_dict = json.loads(sidecar)[0]
    assert sidecar_dict["XMP:Description"] == "Girls with pumpkins"
    assert "SourceFile" not in sidecar_dict  # didn't pass filename arg


def test_exiftool_json_sidecar_filename(photosdb: PhotosDB):
    """Test exiftool_json_sidecar() with filename arg"""
    photo = photosdb.get_photo(UUID_ALL_METADATA)
    options = ExportOptions()
    sidecar = exiftool_json_sidecar(photo=photo, options=options, filename="Test.jpg")
    sidecar_dict = json.loads(sidecar)[0]
    assert sidecar_dict["XMP:Description"] == "Girls with pumpkins"
    assert sidecar_dict["SourceFile"] == "Test.jpg"


def test_exiftool_json_sidecar_exifoptions(photosdb: PhotosDB):
    """Test exiftool_json_sidecar() with ExifOptions"""
    photo = photosdb.get_photo(UUID_ALL_METADATA)
    options = ExifOptions()
    sidecar = exiftool_json_sidecar(photo=photo, options=options)
    sidecar_dict = json.loads(sidecar)[0]
    assert sidecar_dict["XMP:Description"] == "Girls with pumpkins"
    assert "SourceFile" not in sidecar_dict  # didn't pass filename arg
