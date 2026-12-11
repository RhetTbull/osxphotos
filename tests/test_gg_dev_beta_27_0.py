"""Test macOS 27.0 (Tahoe developer beta) Photos library"""

import datetime
import json
import pathlib
import shutil
import sqlite3

import pytest

from osxphotos import PhotosDB
from osxphotos.photoquery import QueryOptions

PHOTOS_DB = "./tests/Test-27.0_DevBeta.photoslibrary/database/photos.db"
PHOTOS_DB_PATH = "/Test-27.0_DevBeta.photoslibrary/database/photos.db"
PHOTOS_LIBRARY_PATH = "/Test-27.0_DevBeta.photoslibrary"

TEST_JSON = pathlib.Path(__file__).parent / "test-Test-27.0_DevBeta.json"

LIBRARY_NAME = "Test-27.0_DevBeta.photoslibrary"


@pytest.fixture(scope="session")
def photosdb():
    """Return a PhotosDB object for use by tests."""
    return PhotosDB(dbfile=PHOTOS_DB)


@pytest.fixture(scope="session")
def expected_photoinfo():
    """Load expected PhotoInfo JSON data."""
    with open(TEST_JSON, "r") as f:
        return json.load(f)


def _normalize_for_comparison(obj):
    if isinstance(obj, dict):
        return {k: _normalize_for_comparison(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_normalize_for_comparison(v) for v in obj]
    if isinstance(obj, str):
        # Normalize paths
        if LIBRARY_NAME in obj:
            # Extract just the relative path from the library name onwards
            parts = obj.split(LIBRARY_NAME)
            if len(parts) >= 2:
                return LIBRARY_NAME + parts[1]
        # Normalize ISO 8601 date strings to datetime objects
        if (
            obj
            and (obj.count("-") >= 2 or "T" in obj)
            and ("T" in obj or obj.count(":") >= 2)
        ):
            try:
                return datetime.datetime.fromisoformat(obj.replace("Z", "+00:00"))
            except ValueError:
                pass
    return obj


def test_photosdb_loads(photosdb):
    """Test that the macOS 27.0 library loads and reports the expected version."""
    assert photosdb.photos_version == 12
    assert len(photosdb.photos(movies=True)) == 13


def test_photoinfo_json(photosdb, expected_photoinfo):
    """Test that PhotoInfo.json(shallow=False) matches expected JSON data."""
    expected_map = {item["uuid"]: item for item in expected_photoinfo}
    for uuid, expected in expected_map.items():
        photo = photosdb.photos(uuid=[uuid])[0]
        actual = json.loads(photo.json(shallow=False))
        assert _normalize_for_comparison(actual) == _normalize_for_comparison(expected)


@pytest.fixture
def library_copy(tmp_path):
    """Make a writable copy of the fixture database for filename and resource changes."""
    library = tmp_path / LIBRARY_NAME
    shutil.copytree(pathlib.Path(PHOTOS_DB).parent, library / "database")
    return library


def test_original_uti_edited_files(library_copy):
    """The original resource identifies edited photos even with misleading filenames."""
    with sqlite3.connect(library_copy / "database/Photos.sqlite") as conn:
        conn.executemany(
            "UPDATE ZADDITIONALASSETATTRIBUTES SET ZORIGINALFILENAME=? WHERE ZORIGINALFILENAME=?",
            [
                ("extensionless", "IMG_0003_DSC03584.dng"),
                ("wrong.jpg", "IMG_3092.heic"),
                ("wrong.heic", "IMG_0001_wedding.jpg"),
            ],
        )
        # A render and a video resource must not replace the still original.
        conn.execute(
            """UPDATE ZINTERNALRESOURCE SET ZDATASTORESUBTYPE=1,
                   ZRESOURCETYPE=CASE ZVERSION WHEN 3 THEN 1 ELSE 0 END,
                   ZVERSION=CASE ZVERSION WHEN 3 THEN 0 ELSE ZVERSION END
               WHERE ZASSET=(SELECT ZASSET FROM ZADDITIONALASSETATTRIBUTES
                             WHERE ZORIGINALFILENAME='extensionless')
                 AND ZVERSION IN (2, 3)"""
        )
    photosdb = PhotosDB(dbfile=str(library_copy))
    photos = {p.original_filename: p for p in photosdb.photos()}
    assert photos["extensionless"].uti == "public.jpeg"
    assert photos["extensionless"].uti_original == "com.adobe.raw-image"
    assert photos["extensionless"].israw
    assert photos["wrong.jpg"].uti_original == "public.heic"
    assert photos["wrong.heic"].uti_original == "public.jpeg"
    assert photosdb.query(QueryOptions(uti="raw-image")) == [photos["extensionless"]]


def test_original_uti_unknown_resource(library_copy):
    """Use an extension or unedited asset type when the resource code is unknown."""
    with sqlite3.connect(library_copy / "database/Photos.sqlite") as conn:
        conn.execute("UPDATE ZINTERNALRESOURCE SET ZCOMPACTUTI='999' WHERE ZVERSION=0")
        conn.executemany(
            "UPDATE ZADDITIONALASSETATTRIBUTES SET ZORIGINALFILENAME=? WHERE ZORIGINALFILENAME=?",
            [
                ("no-extension", "IMG_0003_DSC03584.dng"),
                ("unedited.heic", "IMG_1994.JPG"),
            ],
        )
    photosdb = PhotosDB(dbfile=str(library_copy))
    photos = {p.original_filename: p for p in photosdb.photos()}
    assert photos["no-extension"].uti_original is None
    assert not photos["no-extension"].israw
    assert photos["IMG_3092.heic"].uti_original == "public.heic"
    assert photos["unedited.heic"].uti_original == "public.jpeg"
    assert photosdb.query(QueryOptions(uti="raw-image")) == []
