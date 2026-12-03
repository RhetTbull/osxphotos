"""Test Timewarp library forwarding without opening or modifying a Photos library."""

from importlib import import_module

import pytest
from click.testing import CliRunner

from osxphotos.platform import is_macos

if is_macos:
    timewarp_module = import_module("osxphotos.cli.timewarp")
else:
    pytest.skip("Timewarp requires macOS", allow_module_level=True)


@pytest.fixture(params=[False, True], ids=["default-library", "explicit-library"])
def library_args(request, tmp_path):
    if not request.param:
        return [], None
    library = tmp_path / "Test.photoslibrary"
    library.mkdir()
    return ["--library", str(library)], str(library)


def test_album_query_uses_requested_library(mocker, library_args):
    args, library = library_args
    photos_db = mocker.patch.object(timewarp_module, "PhotosDB")
    photo_query = mocker.patch.object(timewarp_module, "photo_query", return_value=[])

    result = CliRunner().invoke(
        timewarp_module.timewarp, ["--inspect", "--album", "Test Album", *args]
    )

    assert result.exit_code == 0, result.output
    photos_db.assert_called_once_with(dbfile=library)
    photo_query.assert_called_once()
    assert photo_query.call_args.args[1].album == ("Test Album",)


def test_timezone_reads_creation_date_from_requested_library(mocker, library_args):
    args, library = library_args
    photo = mocker.Mock()
    mocker.patch.object(
        timewarp_module, "get_photos_for_processing", return_value=[photo]
    )
    date_lookup = mocker.Mock()

    def get_date_created(photo, library_path=None):
        return date_lookup(photo, library_path)

    mocker.patch.object(timewarp_module, "get_photo_date_created", get_date_created)
    updater = mocker.patch.object(timewarp_module, "PhotoTimeZoneUpdater")

    result = CliRunner().invoke(
        timewarp_module.timewarp, ["--timezone", "+0200", "--force", *args]
    )

    assert result.exit_code == 0, result.output
    date_lookup.assert_called_once_with(photo, library)
    updater.return_value.update_photo.assert_called_once_with(photo)
