"""Test that the AppleScript export does not return the .aae adjustments sidecar as the image (#2358)

When exporting the original of an edited photo, Photos may write the photo, its Live Photo
video and its adjustments sidecar (e.g. IMG_O1234.aae). photoscript is replaced by a fake,
so Photos is never touched.
"""

from __future__ import annotations

import pathlib
from types import SimpleNamespace

import pytest

from osxphotos.platform import is_macos

if is_macos:
    import osxphotos.photoexporter as photoexporter_module
    from osxphotos.photoexporter import PhotoExporter

pytestmark = pytest.mark.skipif(not is_macos, reason="Only runs on macOS")

IMAGE = b"heic image data"
VIDEO = b"mov video data"
SIDECAR = (
    b'<?xml version="1.0" encoding="UTF-8"?>\n<plist version="1.0"><dict/></plist>\n'
)


def fake_photoscript_photo(files: dict[str, bytes]) -> type:
    """Return a stand-in for photoscript.Photo whose export writes files"""

    class FakePhoto:
        def __init__(self, uuid: str):
            self.uuid = uuid
            self.filename = "IMG_1234.HEIC"

        def export(
            self, export_path: str, original: bool = False, timeout: int = 120
        ) -> list[str]:
            for name, data in files.items():
                (pathlib.Path(export_path) / name).write_bytes(data)
            return list(files)

    return FakePhoto


@pytest.mark.parametrize(
    "live_photo,expected",
    [
        (False, {"IMG_1234.HEIC": IMAGE}),
        (True, {"IMG_1234.HEIC": IMAGE, "IMG_1234.mov": VIDEO}),
    ],
)
def test_applescript_export_skips_aae_sidecar(
    monkeypatch, tmp_path, live_photo, expected
):
    """The .aae sidecar exported by Photos is neither returned nor copied"""
    files = {"IMG_1234.HEIC": IMAGE, "IMG_1234.mov": VIDEO, "IMG_O1234.aae": SIDECAR}
    monkeypatch.setattr(
        photoexporter_module.photoscript, "Photo", fake_photoscript_photo(files)
    )
    exporter = PhotoExporter(SimpleNamespace(_verbose=lambda *args, **kwargs: None))

    exported = exporter._export_photo_uuid_applescript(
        "UUID",
        tmp_path,
        filestem="IMG_1234",
        original=True,
        edited=False,
        live_photo=live_photo,
        timeout=10,
    )

    assert sorted(pathlib.Path(p).name for p in exported) == sorted(expected)
    assert {p.name: p.read_bytes() for p in tmp_path.iterdir()} == expected


def test_applescript_export_video_with_aae_sidecar(monkeypatch, tmp_path):
    """An edited video exported with an .aae sidecar is not mistaken for a Live Photo video"""
    files = {"IMG_1234.mov": VIDEO, "IMG_O1234.aae": SIDECAR}
    monkeypatch.setattr(
        photoexporter_module.photoscript, "Photo", fake_photoscript_photo(files)
    )
    exporter = PhotoExporter(SimpleNamespace(_verbose=lambda *args, **kwargs: None))

    exported = exporter._export_photo_uuid_applescript(
        "UUID",
        tmp_path,
        filestem="IMG_1234",
        original=True,
        edited=False,
        live_photo=False,
        timeout=10,
    )

    assert [pathlib.Path(p).name for p in exported] == ["IMG_1234.mov"]
    assert {p.name: p.read_bytes() for p in tmp_path.iterdir()} == {
        "IMG_1234.mov": VIDEO
    }
