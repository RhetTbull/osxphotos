import json
import os
import subprocess
import time
import unittest.mock

import pytest

from osxphotos.exiftool import (
    _start_process_with_timeout,
    get_exiftool_path,
    unescape_str,
)

TEST_FILE_ONE_KEYWORD = "tests/test-images/wedding.jpg"
TEST_FILE_BAD_IMAGE = "tests/test-images/badimage.jpeg"
TEST_FILE_WARNING = "tests/test-images/exiftool_warning.heic"
TEST_FILE_MULTI_KEYWORD = "tests/test-images/Tulips.jpg"
TEST_MULTI_KEYWORDS = [
    "Top Shot",
    "flowers",
    "flower",
    "design",
    "Stock Photography",
    "vibrant",
    "plastic",
    "Digital Nomad",
    "close up",
    "stock photo",
    "outdoor",
    "wedding",
    "Reiseblogger",
    "fake",
    "colorful",
    "Indoor",
    "display",
    "photography",
]

PHOTOS_DB = "tests/Test-10.15.4.photoslibrary"
EXIF_UUID = {
    "6191423D-8DB8-4D4C-92BE-9BBBA308AAC4": {
        "EXIF:DateTimeOriginal": "2019:07:04 16:24:01",
        "EXIF:LensModel": "XF18-55mmF2.8-4 R LM OIS",
        "IPTC:Keywords": [
            "Digital Nomad",
            "Indoor",
            "Reiseblogger",
            "Stock Photography",
            "Top Shot",
            "close up",
            "colorful",
            "design",
            "display",
            "fake",
            "flower",
            "outdoor",
            "photography",
            "plastic",
            "stock photo",
            "vibrant",
        ],
        "IPTC:DocumentNotes": "https://flickr.com/e/l7FkSm4f2lQkSV3CG6xlv8Sde5uF3gVu4Hf0Qk11AnU%3D",
    },
    "E9BC5C36-7CD1-40A1-A72B-8B8FAC227D51": {
        "EXIF:Make": "NIKON CORPORATION",
        "EXIF:Model": "NIKON D810",
        "IPTC:DateCreated": "2019:04:15",
    },
}
EXIF_UUID_NO_GROUPS = {
    "6191423D-8DB8-4D4C-92BE-9BBBA308AAC4": {
        "DateTimeOriginal": "2019:07:04 16:24:01",
        "LensModel": "XF18-55mmF2.8-4 R LM OIS",
        "Keywords": [
            "Digital Nomad",
            "Indoor",
            "Reiseblogger",
            "Stock Photography",
            "Top Shot",
            "close up",
            "colorful",
            "design",
            "display",
            "fake",
            "flower",
            "outdoor",
            "photography",
            "plastic",
            "stock photo",
            "vibrant",
        ],
        "DocumentNotes": "https://flickr.com/e/l7FkSm4f2lQkSV3CG6xlv8Sde5uF3gVu4Hf0Qk11AnU%3D",
    },
    "E9BC5C36-7CD1-40A1-A72B-8B8FAC227D51": {
        "Make": "NIKON CORPORATION",
        "Model": "NIKON D810",
        "DateCreated": "2019:04:15",
    },
}
EXIF_UUID_NONE = ["A1DD1F98-2ECD-431F-9AC9-5AFEFE2D3A5C"]

QUOTED_JSON_BYTES = b'[{"ExifTool:ExifToolVersion": 12.37,"ExifTool:Now": "2022:02:22 18:14:31+00:00","ExifTool:NewGUID": "20220222181431005A76C1A4B4D508A2","ExifTool:FileSequence": 0,"ExifTool:Warning": "Error running &quot;xattr&quot; to extract XAttr tags","ExifTool:ProcessingTime": 0.157028}]'
QUOTED_JSON_STRING_UNESCAPED = '[{"ExifTool:ExifToolVersion": 12.37,"ExifTool:Now": "2022:02:22 18:14:31+00:00","ExifTool:NewGUID": "20220222181431005A76C1A4B4D508A2","ExifTool:FileSequence": 0,"ExifTool:Warning": "Error running \\"xattr\\" to extract XAttr tags","ExifTool:ProcessingTime": 0.157028}]'
QUOTED_JSON_LOADED = [
    {
        "ExifTool:ExifToolVersion": 12.37,
        "ExifTool:Now": "2022:02:22 18:14:31+00:00",
        "ExifTool:NewGUID": "20220222181431005A76C1A4B4D508A2",
        "ExifTool:FileSequence": 0,
        "ExifTool:Warning": 'Error running "xattr" to extract XAttr tags',
        "ExifTool:ProcessingTime": 0.157028,
    }
]


try:
    exiftool = get_exiftool_path()
except:
    exiftool = None

if exiftool is None:
    pytest.skip("could not find exiftool in path", allow_module_level=True)


def test_get_exiftool_path():
    import osxphotos.exiftool

    exiftool = osxphotos.exiftool.get_exiftool_path()
    assert exiftool is not None


def test_version():
    import osxphotos.exiftool

    exif = osxphotos.exiftool.ExifTool(TEST_FILE_ONE_KEYWORD)
    assert exif.version is not None
    assert isinstance(exif.version, str)


def test_read():
    import osxphotos.exiftool

    exif = osxphotos.exiftool.ExifTool(TEST_FILE_ONE_KEYWORD)
    assert exif.data["File:MIMEType"] == "image/jpeg"
    assert exif.data["EXIF:ISO"] == 160
    assert exif.data["IPTC:Keywords"] == "wedding"


def test_setvalue_1():
    # test setting a tag value
    import os.path
    import tempfile

    import osxphotos.exiftool
    from osxphotos.fileutil import FileUtil

    tempdir = tempfile.TemporaryDirectory(prefix="osxphotos_")
    tempfile = os.path.join(tempdir.name, os.path.basename(TEST_FILE_ONE_KEYWORD))
    FileUtil.copy(TEST_FILE_ONE_KEYWORD, tempfile)

    exif = osxphotos.exiftool.ExifTool(tempfile)
    exif.setvalue("IPTC:Keywords", "test")
    assert not exif.error

    exif._read_exif()
    assert exif.data["IPTC:Keywords"] == "test"


def test_setvalue_multiline():
    # test setting a tag value with embedded newline
    import os.path
    import tempfile

    import osxphotos.exiftool
    from osxphotos.fileutil import FileUtil

    tempdir = tempfile.TemporaryDirectory(prefix="osxphotos_")
    tempfile = os.path.join(tempdir.name, os.path.basename(TEST_FILE_ONE_KEYWORD))
    FileUtil.copy(TEST_FILE_ONE_KEYWORD, tempfile)

    exif = osxphotos.exiftool.ExifTool(tempfile)
    exif.setvalue("EXIF:ImageDescription", "multi\nline")
    assert not exif.error

    exif._read_exif()
    assert exif.data["EXIF:ImageDescription"] == "multi\nline"


def test_setvalue_non_alphanumeric_chars():
    # test setting a tag value non-alphanumeric characters
    import os.path
    import tempfile

    import osxphotos.exiftool
    from osxphotos.fileutil import FileUtil

    tempdir = tempfile.TemporaryDirectory(prefix="osxphotos_")
    tempfile = os.path.join(tempdir.name, os.path.basename(TEST_FILE_ONE_KEYWORD))
    FileUtil.copy(TEST_FILE_ONE_KEYWORD, tempfile)

    exif = osxphotos.exiftool.ExifTool(tempfile)
    exif.setvalue("EXIF:ImageDescription", "<hello>{world}$bye#foo%bar")
    assert not exif.error

    exif._read_exif()
    assert exif.data["EXIF:ImageDescription"] == "<hello>{world}$bye#foo%bar"


def test_setvalue_warning():
    # test setting illegal tag value generates warning
    import os.path
    import tempfile

    import osxphotos.exiftool
    from osxphotos.fileutil import FileUtil

    tempdir = tempfile.TemporaryDirectory(prefix="osxphotos_")
    tempfile = os.path.join(tempdir.name, os.path.basename(TEST_FILE_ONE_KEYWORD))
    FileUtil.copy(TEST_FILE_ONE_KEYWORD, tempfile)

    exif = osxphotos.exiftool.ExifTool(tempfile)
    exif.setvalue("IPTC:Foo", "test")
    assert exif.warning


def test_setvalue_error():
    # test setting tag on bad image generates error
    import os.path
    import tempfile

    import osxphotos.exiftool
    from osxphotos.fileutil import FileUtil

    tempdir = tempfile.TemporaryDirectory(prefix="osxphotos_")
    tempfile = os.path.join(tempdir.name, os.path.basename(TEST_FILE_BAD_IMAGE))
    FileUtil.copy(TEST_FILE_BAD_IMAGE, tempfile)

    exif = osxphotos.exiftool.ExifTool(tempfile)
    exif.setvalue("IPTC:Keywords", "test")
    assert exif.error


def test_setvalue_context_manager():
    # test setting a tag value as context manager
    import os.path
    import tempfile

    import osxphotos.exiftool
    from osxphotos.fileutil import FileUtil

    tempdir = tempfile.TemporaryDirectory(prefix="osxphotos_")
    tempfile = os.path.join(tempdir.name, os.path.basename(TEST_FILE_ONE_KEYWORD))
    FileUtil.copy(TEST_FILE_ONE_KEYWORD, tempfile)

    with osxphotos.exiftool.ExifTool(tempfile) as exif:
        exif.setvalue("IPTC:Keywords", "test1")
        exif.setvalue("IPTC:Keywords", "test2")
        exif.setvalue("XMP:Title", "title")
        exif.setvalue("XMP:Subject", "subject")

    assert not exif.error

    exif2 = osxphotos.exiftool.ExifTool(tempfile)
    exif2._read_exif()
    assert sorted(exif2.data["IPTC:Keywords"]) == ["test1", "test2"]
    assert exif2.data["XMP:Title"] == "title"
    assert exif2.data["XMP:Subject"] == "subject"


def test_setvalue_context_manager_warning():
    # test setting a tag value as context manager when warning generated
    import os.path
    import tempfile

    import osxphotos.exiftool
    from osxphotos.fileutil import FileUtil

    tempdir = tempfile.TemporaryDirectory(prefix="osxphotos_")
    tempfile = os.path.join(tempdir.name, os.path.basename(TEST_FILE_ONE_KEYWORD))
    FileUtil.copy(TEST_FILE_ONE_KEYWORD, tempfile)

    with osxphotos.exiftool.ExifTool(tempfile) as exif:
        exif.setvalue("Foo:Bar", "test1")
    assert exif.warning


def test_setvalue_context_manager_error():
    # test setting a tag value as context manager when error generated
    import os.path
    import tempfile

    import osxphotos.exiftool
    from osxphotos.fileutil import FileUtil

    tempdir = tempfile.TemporaryDirectory(prefix="osxphotos_")
    tempfile = os.path.join(tempdir.name, os.path.basename(TEST_FILE_BAD_IMAGE))
    FileUtil.copy(TEST_FILE_BAD_IMAGE, tempfile)

    with osxphotos.exiftool.ExifTool(tempfile) as exif:
        exif.setvalue("IPTC:Keywords", "test1")
    assert exif.error


def test_flags():
    # test that flags work
    import os.path
    import tempfile

    import osxphotos.exiftool
    from osxphotos.fileutil import FileUtil

    tempdir = tempfile.TemporaryDirectory(prefix="osxphotos_")
    tempfile = os.path.join(tempdir.name, os.path.basename(TEST_FILE_WARNING))
    FileUtil.copy(TEST_FILE_WARNING, tempfile)

    with osxphotos.exiftool.ExifTool(tempfile) as exif:
        exif.setvalue("XMP:Subject", "foo/bar")
    assert exif.warning

    # test again with -m: ignore minor warnings
    FileUtil.unlink(tempfile)
    FileUtil.copy(TEST_FILE_WARNING, tempfile)
    with osxphotos.exiftool.ExifTool(tempfile, flags=["-m"]) as exif:
        exif.setvalue("XMP:Subject", "foo/bar")
    assert not exif.warning


def test_clear_value():
    # test clearing a tag value
    import os.path
    import tempfile

    import osxphotos.exiftool
    from osxphotos.fileutil import FileUtil

    tempdir = tempfile.TemporaryDirectory(prefix="osxphotos_")
    tempfile = os.path.join(tempdir.name, os.path.basename(TEST_FILE_ONE_KEYWORD))
    FileUtil.copy(TEST_FILE_ONE_KEYWORD, tempfile)

    exif = osxphotos.exiftool.ExifTool(tempfile)
    assert "IPTC:Keywords" in exif.data

    exif.setvalue("IPTC:Keywords", None)
    exif._read_exif()
    assert "IPTC:Keywords" not in exif.data


def test_addvalues_1():
    # test setting a tag value
    import os.path
    import tempfile

    import osxphotos.exiftool
    from osxphotos.fileutil import FileUtil

    tempdir = tempfile.TemporaryDirectory(prefix="osxphotos_")
    tempfile = os.path.join(tempdir.name, os.path.basename(TEST_FILE_ONE_KEYWORD))
    FileUtil.copy(TEST_FILE_ONE_KEYWORD, tempfile)

    exif = osxphotos.exiftool.ExifTool(tempfile)
    exif.addvalues("IPTC:Keywords", "test")
    exif._read_exif()
    assert sorted(exif.data["IPTC:Keywords"]) == sorted(["wedding", "test"])


def test_addvalues_2():
    # test setting a tag value where multiple values already exist
    import os.path
    import tempfile

    import osxphotos.exiftool
    from osxphotos.fileutil import FileUtil

    tempdir = tempfile.TemporaryDirectory(prefix="osxphotos_")
    tempfile = os.path.join(tempdir.name, os.path.basename(TEST_FILE_MULTI_KEYWORD))
    FileUtil.copy(TEST_FILE_MULTI_KEYWORD, tempfile)

    exif = osxphotos.exiftool.ExifTool(tempfile)
    assert sorted(exif.data["IPTC:Keywords"]) == sorted(TEST_MULTI_KEYWORDS)
    exif.addvalues("IPTC:Keywords", "test")
    exif._read_exif()
    assert "IPTC:Keywords" in exif.data
    test_multi = TEST_MULTI_KEYWORDS.copy()
    test_multi.append("test")
    assert sorted(exif.data["IPTC:Keywords"]) == sorted(test_multi)


def test_addvalues_non_alphanumeric_multiline():
    # test setting a tag value
    import os.path
    import tempfile

    import osxphotos.exiftool
    from osxphotos.fileutil import FileUtil

    tempdir = tempfile.TemporaryDirectory(prefix="osxphotos_")
    tempfile = os.path.join(tempdir.name, os.path.basename(TEST_FILE_ONE_KEYWORD))
    FileUtil.copy(TEST_FILE_ONE_KEYWORD, tempfile)

    exif = osxphotos.exiftool.ExifTool(tempfile)
    exif.addvalues("IPTC:Keywords", "multi\nline", "<Foo>\t{bar}")
    assert not exif.error
    exif._read_exif()
    assert sorted(exif.data["IPTC:Keywords"]) == sorted(
        ["wedding", "multi\nline", "<Foo>\t{bar}"]
    )


def test_addvalues_unicode():
    # test setting a tag value with unicode
    import os.path
    import tempfile

    import osxphotos.exiftool
    from osxphotos.fileutil import FileUtil

    tempdir = tempfile.TemporaryDirectory(prefix="osxphotos_")
    tempfile = os.path.join(tempdir.name, os.path.basename(TEST_FILE_ONE_KEYWORD))
    FileUtil.copy(TEST_FILE_ONE_KEYWORD, tempfile)

    exif = osxphotos.exiftool.ExifTool(tempfile)
    exif.setvalue("IPTC:Keywords", None)
    exif.addvalues("IPTC:Keywords", "ǂ", "Ƕ")
    assert not exif.error
    exif._read_exif()
    assert sorted(exif.data["IPTC:Keywords"]) == sorted(["ǂ", "Ƕ"])


def test_singleton():
    import osxphotos.exiftool

    exif1 = osxphotos.exiftool.ExifTool(TEST_FILE_ONE_KEYWORD)
    exif2 = osxphotos.exiftool.ExifTool(TEST_FILE_MULTI_KEYWORD)

    assert exif1._process.pid == exif2._process.pid


def test_pid():
    import osxphotos.exiftool

    exif1 = osxphotos.exiftool.ExifTool(TEST_FILE_ONE_KEYWORD)
    assert exif1.pid == exif1._process.pid


def test_exiftoolproc_process():
    import osxphotos.exiftool

    exif1 = osxphotos.exiftool.ExifTool(TEST_FILE_ONE_KEYWORD)
    assert exif1._exiftoolproc.process is not None


def test_exiftoolproc_exiftool():
    import osxphotos.exiftool

    exif1 = osxphotos.exiftool.ExifTool(TEST_FILE_ONE_KEYWORD)
    assert exif1._exiftoolproc.exiftool == osxphotos.exiftool.get_exiftool_path()


def test_as_dict():
    import osxphotos.exiftool

    exif1 = osxphotos.exiftool.ExifTool(TEST_FILE_ONE_KEYWORD)
    exifdata = exif1.asdict()
    assert exifdata["XMP:TagsList"] == "wedding"


def test_as_dict_normalized():
    import osxphotos.exiftool

    exif1 = osxphotos.exiftool.ExifTool(TEST_FILE_ONE_KEYWORD)
    exifdata = exif1.asdict(normalized=True)
    assert exifdata["xmp:tagslist"] == "wedding"
    assert "XMP:TagsList" not in exifdata


def test_as_dict_no_tag_groups():
    import osxphotos.exiftool

    exif1 = osxphotos.exiftool.ExifTool(TEST_FILE_ONE_KEYWORD)
    exifdata = exif1.asdict(tag_groups=False)
    assert exifdata["TagsList"] == "wedding"


def test_json():
    import json

    import osxphotos.exiftool

    exif1 = osxphotos.exiftool.ExifTool(TEST_FILE_ONE_KEYWORD)
    exifdata = json.loads(exif1.json())
    assert exifdata[0]["XMP:TagsList"] == "wedding"


def test_str():
    import osxphotos.exiftool

    exif1 = osxphotos.exiftool.ExifTool(TEST_FILE_ONE_KEYWORD)
    assert "file: " in str(exif1)
    assert "exiftool: " in str(exif1)


def test_photoinfo_exiftool():
    """test PhotoInfo.exiftool which returns ExifTool object for photo"""
    import osxphotos

    photosdb = osxphotos.PhotosDB(dbfile=PHOTOS_DB)
    for uuid in EXIF_UUID:
        photo = photosdb.photos(uuid=[uuid])[0]
        exiftool = photo.exiftool
        exif_dict = exiftool.asdict()
        for key, val in EXIF_UUID[uuid].items():
            assert exif_dict[key] == val


def test_photoinfo_exiftool_no_groups():
    """test PhotoInfo.exiftool which returns ExifTool object for photo without tag group names"""
    import osxphotos

    photosdb = osxphotos.PhotosDB(dbfile=PHOTOS_DB)
    for uuid in EXIF_UUID_NO_GROUPS:
        photo = photosdb.photos(uuid=[uuid])[0]
        exiftool = photo.exiftool
        exif_dict = exiftool.asdict(tag_groups=False)
        for key, val in EXIF_UUID_NO_GROUPS[uuid].items():
            assert exif_dict[key] == val


def test_photoinfo_exiftool_none():
    import osxphotos

    photosdb = osxphotos.PhotosDB(dbfile=PHOTOS_DB)
    for uuid in EXIF_UUID_NONE:
        photo = photosdb.photos(uuid=[uuid])[0]
        exiftool = photo.exiftool
        assert exiftool is None


@pytest.mark.skipif(os.getenv("GITHUB_ACTIONS") == "true", reason="fails on GH actions")
def test_exiftool_terminate():
    """Test that exiftool process is terminated when exiftool.terminate() is called"""
    import subprocess

    import osxphotos.exiftool

    exif1 = osxphotos.exiftool.ExifTool(TEST_FILE_ONE_KEYWORD)

    # Use pgrep to find actual exiftool processes (more reliable than ps)
    try:
        ps = subprocess.run(
            ["pgrep", "-f", "exiftool.*-stay_open"], capture_output=True, check=False
        )
        exiftool_processes_before = (
            ps.stdout.decode("utf-8").strip().split("\n") if ps.stdout.strip() else []
        )
        # Filter out empty strings
        exiftool_processes_before = [p for p in exiftool_processes_before if p]
        assert len(exiftool_processes_before) > 0, (
            "No exiftool processes found before termination"
        )
    except FileNotFoundError:
        # Fallback to ps if pgrep is not available
        ps = subprocess.run(["ps", "ax"], capture_output=True, check=False)
        stdout = ps.stdout.decode("utf-8")
        # Look for actual exiftool binary processes, not just command lines containing "exiftool"
        exiftool_lines = [
            line
            for line in stdout.split("\n")
            if "exiftool" in line and "-stay_open" in line
        ]
        assert len(exiftool_lines) > 0, "No exiftool processes found before termination"

    osxphotos.exiftool.terminate_exiftool()

    # Check that exiftool processes are terminated
    try:
        ps = subprocess.run(
            ["pgrep", "-f", "exiftool.*-stay_open"], capture_output=True, check=False
        )
        exiftool_processes_after = (
            ps.stdout.decode("utf-8").strip().split("\n") if ps.stdout.strip() else []
        )
        # Filter out empty strings
        exiftool_processes_after = [p for p in exiftool_processes_after if p]
        assert len(exiftool_processes_after) == 0, (
            f"Found {len(exiftool_processes_after)} exiftool processes still running after termination"
        )
    except FileNotFoundError:
        # Fallback to ps if pgrep is not available
        ps = subprocess.run(["ps", "ax"], capture_output=True, check=False)
        stdout = ps.stdout.decode("utf-8")
        # Look for actual exiftool binary processes, not just command lines containing "exiftool"
        exiftool_lines = [
            line
            for line in stdout.split("\n")
            if "exiftool" in line and "-stay_open" in line
        ]
        assert len(exiftool_lines) == 0, (
            f"Found {len(exiftool_lines)} exiftool processes still running after termination"
        )

    # verify we can create a new instance after termination
    exif2 = osxphotos.exiftool.ExifTool(TEST_FILE_ONE_KEYWORD)
    assert exif2.asdict()["IPTC:Keywords"] == "wedding"


def test_unescape_str():
    """Test unescape_str, #636"""
    quoted_str = unescape_str(QUOTED_JSON_BYTES.decode("utf-8"))
    assert quoted_str == QUOTED_JSON_STRING_UNESCAPED
    quoted_json = json.loads(quoted_str)
    assert quoted_json == QUOTED_JSON_LOADED


def test_large_file_support():
    """test large file support flag"""
    # doesn't actually test against a large file, just that exiftool runs correctly
    # See #722

    import os.path
    import tempfile

    import osxphotos.exiftool
    from osxphotos.fileutil import FileUtil

    tempdir = tempfile.TemporaryDirectory(prefix="osxphotos_")
    tempfile = os.path.join(tempdir.name, os.path.basename(TEST_FILE_ONE_KEYWORD))
    FileUtil.copy(TEST_FILE_ONE_KEYWORD, tempfile)

    exif = osxphotos.exiftool.ExifTool(tempfile, large_file_support=True)
    exif.setvalue("IPTC:Keywords", "test")
    assert not exif.error

    exif._read_exif()
    assert exif.data["IPTC:Keywords"] == "test"


def test_large_file_support_disabled():
    """test large file support flag disabled"""
    # doesn't actually test against a large file, just that exiftool runs correctly
    # See #722

    import os.path
    import tempfile

    import osxphotos.exiftool
    from osxphotos.fileutil import FileUtil

    tempdir = tempfile.TemporaryDirectory(prefix="osxphotos_")
    tempfile = os.path.join(tempdir.name, os.path.basename(TEST_FILE_ONE_KEYWORD))
    FileUtil.copy(TEST_FILE_ONE_KEYWORD, tempfile)

    exif = osxphotos.exiftool.ExifTool(tempfile, large_file_support=False)
    exif.setvalue("IPTC:Keywords", "test")
    assert not exif.error

    exif._read_exif()
    assert exif.data["IPTC:Keywords"] == "test"


def test_start_process_with_timeout():
    """test _start_process_with_timeout helper function"""

    # Test normal process startup (should succeed quickly)
    process = _start_process_with_timeout(
        ["echo", "test"], timeout=5, stdout=subprocess.PIPE
    )
    assert process is not None
    process.wait()

    # Test timeout with a process that would take too long to start
    # We'll simulate this by mocking subprocess.Popen to hang

    def hanging_popen(*args, **kwargs):

        time.sleep(1)  # Simulate hanging process creation
        return subprocess.Popen(*args, **kwargs)

    with (
        unittest.mock.patch(
            "osxphotos.exiftool.subprocess.Popen", side_effect=hanging_popen
        ),
        pytest.raises(TimeoutError),
    ):
        _start_process_with_timeout(
            ["echo", "test"], timeout=0.1, stdout=subprocess.PIPE
        )


def test_exiftool_filename_newline_rejected(tmp_path, monkeypatch):
    """A newline in the file name must not inject exiftool arguments, #2339"""
    import osxphotos.exiftool
    from osxphotos.fileutil import FileUtil

    monkeypatch.chdir(tmp_path)
    FileUtil.copy(
        os.path.join(os.path.dirname(__file__), "..", TEST_FILE_ONE_KEYWORD), "a.jpg"
    )
    evil = "a.jpg\n-if\nsystem(q(touch marker.txt))\nb.jpg"
    FileUtil.copy("a.jpg", evil)

    with pytest.raises(ValueError, match="newline"):
        osxphotos.exiftool.ExifTool(evil)
    assert not os.path.exists("marker.txt")


def test_exiftool_filename_leading_dash(tmp_path, monkeypatch):
    """A relative file name starting with "-" must not be read as an option"""
    import osxphotos.exiftool
    from osxphotos.fileutil import FileUtil

    monkeypatch.chdir(tmp_path)
    FileUtil.copy(
        os.path.join(os.path.dirname(__file__), "..", TEST_FILE_ONE_KEYWORD), "-ver"
    )

    exif = osxphotos.exiftool.ExifTool("-ver")
    assert exif.data["IPTC:Keywords"] == "wedding"


@pytest.mark.parametrize(
    "name", ["a,b}c]d|e", "multi\nline", "<Foo> & 'bar'", "[leading", "{leading"]
)
def test_setvalue_struct_special_chars(tmp_path, name):
    """Struct field values are escaped, including newlines, #2339"""
    import osxphotos.exiftool
    from osxphotos.fileutil import FileUtil

    filepath = str(tmp_path / "test.jpg")
    FileUtil.copy(TEST_FILE_ONE_KEYWORD, filepath)
    region_info = {
        "AppliedToDimensions": {"W": 10, "H": 10, "Unit": "pixel"},
        "RegionList": [
            {
                "Name": name,
                "Type": "Face",
                "Area": {"X": 0.5, "Y": 0.5, "W": 0.1, "H": 0.1, "Unit": "normalized"},
            }
        ],
    }
    exif = osxphotos.exiftool.ExifTool(filepath)
    assert exif.setvalue("XMP-mwg-rs:RegionInfo", region_info)
    assert not exif.error
    exif._read_exif()
    assert exif.data["XMP:RegionsRegionListName"] == name


def test_convert_dict_to_unquoted_json_no_newline():
    """Struct values must not contain raw newlines, #2339"""
    from osxphotos.exiftool import convert_dict_to_unquoted_json

    value = convert_dict_to_unquoted_json(
        {"RegionList": [{"Name": "a\n-if\n1", "Type": "Face"}]}
    )
    assert "\n" not in value and "\r" not in value
