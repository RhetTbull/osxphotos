"""Test osxphotos with bad or missing Photos database, #1805, #1893, #2001"""

import os
import pathlib
import shutil

from osxphotos import PhotosDB
from osxphotos.photosdb.photosdb_utils import get_photos_library_version

PHOTOS_DB = "tests/Test-13.0.0.photoslibrary/"
CWD = os.getcwd()


def copy_photos_library(dest: pathlib.Path) -> pathlib.Path:
    """Make a copy of the Photos library for testing"""
    return pathlib.Path(shutil.copytree(os.path.join(CWD, PHOTOS_DB), dest))


def test_missing_photos_db(tmp_path: pathlib.Path):
    """Test missing photos.db file"""
    test_library = copy_photos_library(tmp_path / "Test.photoslibrary")
    (test_library / "database" / "photos.db").unlink()
    photosdb = PhotosDB(test_library)
    assert photosdb is not None


def test_bad_photos_db(tmp_path: pathlib.Path):
    """Test malformed photos.db file"""
    test_library = copy_photos_library(tmp_path / "Test.photoslibrary")
    (test_library / "database" / "photos.db").unlink()
    (test_library / "database" / "photos.db").touch()
    photosdb = PhotosDB(test_library)
    assert photosdb is not None


def test_missing_photos_db_get_photos_library_version(tmp_path: pathlib.Path):
    """Test get_photos_library_version with missing photos.db file"""
    test_library = copy_photos_library(tmp_path / "Test.photoslibrary")
    (test_library / "database" / "photos.db").unlink()
    version = get_photos_library_version(str(test_library))
    assert version == 8


def test_bad_photos_db_get_photos_library_version(tmp_path: pathlib.Path):
    """Test get_photos_library_version with malformed photos.db file"""
    test_library = copy_photos_library(tmp_path / "Test.photoslibrary")
    (test_library / "database" / "photos.db").unlink()
    (test_library / "database" / "photos.db").touch()
    version = get_photos_library_version(str(test_library))
    assert version == 8


def processing_database_lines(captured: str) -> list[str]:
    """Return the "Processing database" verbose lines from captured stdout"""
    return [
        line
        for line in captured.splitlines()
        if line.startswith("Processing database ")
    ]


def test_processing_database_reported_once_for_library_directory(
    tmp_path: pathlib.Path, capsys
):
    """A .photoslibrary path must not announce the same database file twice, #2001"""
    test_library = copy_photos_library(tmp_path / "Test.photoslibrary")
    PhotosDB(test_library, verbose=print)
    lines = processing_database_lines(capsys.readouterr().out)
    assert len(lines) == 1
    assert lines[0].endswith("Photos.sqlite")


def test_processing_database_reported_for_both_files(tmp_path: pathlib.Path, capsys):
    """photos.db and Photos.sqlite are both announced when they are different files, #2001"""
    test_library = copy_photos_library(tmp_path / "Test.photoslibrary")
    PhotosDB(test_library / "database" / "photos.db", verbose=print)
    lines = processing_database_lines(capsys.readouterr().out)
    assert len(lines) == 2
    assert lines[0].endswith("photos.db")
    assert lines[1].endswith("Photos.sqlite")
