"""Test that photos in shared albums are exported with the right extension #1833"""

from __future__ import annotations

import pathlib
import shutil
import sqlite3

import pytest
from click.testing import CliRunner

import osxphotos
from osxphotos.cli import export
from osxphotos.photoexporter import get_original_filename_for_export

from .conftest import repo_path

PHOTOS_DB = repo_path("tests/Test-Shared-10.15.1.photoslibrary")
UUID_SHARED = "35243F7D-88C4-4408-B516-C74406E90C15"  # a JPEG in a shared album

# name the photo was uploaded with, name it should be exported with
FILENAMES = [
    ("IMG_0590.HEIC", "IMG_0590.jpeg"),
    ("IMG_3070.DNG", "IMG_3070.jpeg"),
    ("IMG_0006.JPG", "IMG_0006.JPG"),
    ("IMG_0006.jpeg", "IMG_0006.jpeg"),
]


@pytest.fixture
def shared_library(tmp_path: pathlib.Path, request: pytest.FixtureRequest) -> str:
    """Copy of the test library with the shared photo's original filename changed"""
    library = tmp_path / "Test.photoslibrary"
    shutil.copytree(PHOTOS_DB, library)
    conn = sqlite3.connect(library / "database" / "Photos.sqlite")
    with conn:
        conn.execute(
            """UPDATE ZADDITIONALASSETATTRIBUTES SET ZORIGINALFILENAME = ?
            WHERE ZASSET = (SELECT Z_PK FROM ZGENERICASSET WHERE ZUUID = ?)""",
            (request.param, UUID_SHARED),
        )
    conn.close()
    return str(library)


def exported_files(path: pathlib.Path) -> list[str]:
    """Names of exported files, without the export database"""
    return [p.name for p in path.iterdir() if not p.name.startswith(".")]


@pytest.mark.parametrize("shared_library", ["a/b.HEIC"], indirect=True)
def test_get_original_filename_for_export_slash(shared_library: str):
    """Test only the extension is changed if the original filename contains a slash"""
    photo = osxphotos.PhotosDB(shared_library).get_photo(UUID_SHARED)
    assert get_original_filename_for_export(photo) == "a/b.jpeg"


@pytest.mark.parametrize(
    "shared_library,expected", FILENAMES, indirect=["shared_library"]
)
def test_export_shared_extension(shared_library: str, expected: str, tmp_path):
    """Test PhotoInfo.export() uses the extension of the actual file"""
    dest = tmp_path / "export"
    dest.mkdir()
    photo = osxphotos.PhotosDB(shared_library).get_photo(UUID_SHARED)
    assert photo.export(str(dest)) == [str(dest / expected)]


@pytest.mark.parametrize(
    "shared_library,expected", FILENAMES, indirect=["shared_library"]
)
@pytest.mark.parametrize(
    "options,prefix", [([], ""), (["--filename", "x_{original_name}"], "x_")]
)
def test_cli_export_shared_extension(
    shared_library: str, expected: str, options: list[str], prefix: str, tmp_path
):
    """Test osxphotos export uses the extension of the actual file, also with --update"""
    dest = tmp_path / "export"
    dest.mkdir()
    args = ["--library", shared_library, str(dest), "--uuid", UUID_SHARED, *options]

    result = CliRunner().invoke(export, args)
    assert result.exit_code == 0
    assert exported_files(dest) == [prefix + expected]

    result = CliRunner().invoke(export, [*args, "--update"])
    assert result.exit_code == 0
    assert "skipped: 1" in result.output
    assert exported_files(dest) == [prefix + expected]
