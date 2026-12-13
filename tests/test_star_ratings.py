"""Test star ratings (macOS 27+): PhotoInfo.rating, --rating query, XMP:Rating export, and related tools"""

from __future__ import annotations

import csv
import io
import json
import pathlib
import shutil
from types import SimpleNamespace

import pytest
from click.testing import CliRunner

import osxphotos
from osxphotos.cli import cli_main
from osxphotos.exiftool import get_exiftool_path
from osxphotos.exifwriter import ExifOptions, ExifWriter, xmp_rating_for_photo
from osxphotos.photoquery import (
    IncompatibleQueryOptions,
    QueryOptions,
    normalize_ratings,
    parse_rating,
    query_options_from_kwargs,
)
from osxphotos.platform import is_macos

# photo_inspect and push_exif assert macOS on import so import them inside macOS-only tests
macos_only = pytest.mark.skipif(not is_macos, reason="requires macOS")

try:
    exiftool = get_exiftool_path()
except FileNotFoundError:
    exiftool = None

# Test-27.2_with_ratings contains one photo rated each of 1-5 stars and 8 unrated assets;
# the 5-star photo is also marked as favorite (and is the only favorite)
RATINGS_LIBRARY = "tests/Test-27.2_with_ratings.photoslibrary"
RATINGS = {
    "6F570409-7B94-4D89-AFC6-D04BF11E5EA8": 1,
    "FC37DBA6-CF22-4E3E-AB70-755587454608": 2,
    "17BC6605-3A6D-472E-B257-1E5B37684F16": 3,
    "25D96C78-DDE8-4E88-AB29-2F0BD5830F0E": 4,
    "DE2FCB28-0078-4A78-BDF6-2B53F8ACF9B7": 5,
}
RATINGS_UUID = "17BC6605-3A6D-472E-B257-1E5B37684F16"  # 3 stars, not favorite
UNRATED_UUID = "3BA3DD6F-3B22-4A7C-B185-8DD744290184"
FAVORITE_UUID = "DE2FCB28-0078-4A78-BDF6-2B53F8ACF9B7"
NUM_UNRATED = 8

# Test-13.0.0 predates the ZASSET.ZRATING column
NO_RATING_COLUMN_LIBRARY = "tests/Test-13.0.0.photoslibrary"


@pytest.fixture(scope="module")
def ratings_library(tmp_path_factory: pytest.TempPathFactory) -> str:
    """Copy of the ratings library so the fixture library is never opened in place"""
    dest = tmp_path_factory.mktemp("ratings") / pathlib.Path(RATINGS_LIBRARY).name
    shutil.copytree(RATINGS_LIBRARY, dest, symlinks=True)
    return str(dest)


@pytest.fixture(scope="module")
def ratings_db(ratings_library: str) -> osxphotos.PhotosDB:
    return osxphotos.PhotosDB(dbfile=ratings_library)


@pytest.mark.parametrize("uuid,rating", [*RATINGS.items(), (UNRATED_UUID, 0)])
def test_rating_property(ratings_db: osxphotos.PhotosDB, uuid: str, rating: int):
    """Test PhotoInfo.rating reads ZASSET.ZRATING"""
    photo = ratings_db.get_photo(uuid)
    assert photo.rating == rating
    assert isinstance(photo.rating, int)


def test_rating_counts(ratings_db: osxphotos.PhotosDB):
    """Test that only the expected photos are rated"""
    photos = ratings_db.photos()
    assert {p.uuid: p.rating for p in photos if p.rating} == RATINGS
    assert len([p for p in photos if not p.rating]) == NUM_UNRATED


def test_rating_no_column():
    """Test that libraries without ZRATING report rating == 0 for all photos"""
    photosdb = osxphotos.PhotosDB(dbfile=NO_RATING_COLUMN_LIBRARY)
    assert all(p.rating == 0 for p in photosdb.photos())


def test_rating_asdict_json(ratings_db: osxphotos.PhotosDB):
    """Test that rating is included in asdict() and json()"""
    photo = ratings_db.get_photo(FAVORITE_UUID)
    assert photo.asdict(shallow=False)["rating"] == 5
    assert json.loads(photo.json(shallow=False))["rating"] == 5


@pytest.mark.parametrize(
    "value,expected",
    [
        (0, (0,)),
        (5, (5,)),
        ("3", (3,)),
        (" 4 ", (4,)),
        ("3-5", (3, 4, 5)),
        ("0 - 1", (0, 1)),
        ("2-2", (2,)),
    ],
)
def test_parse_rating(value: int | str, expected: tuple[int, ...]):
    assert parse_rating(value) == expected


@pytest.mark.parametrize("value", [6, -1, "6", "a", "", "5-3", "1-6", "1,2", True])
def test_parse_rating_invalid(value: int | str):
    with pytest.raises(ValueError):
        parse_rating(value)


@pytest.mark.parametrize(
    "values,expected",
    [
        (4, (4,)),
        ("4-5", (4, 5)),
        ([5, 1, 5], (1, 5)),
        (((4,), (1, 2)), (1, 2, 4)),
        ([[3, 4], "1-2"], (1, 2, 3, 4)),
    ],
)
def test_normalize_ratings(values, expected: tuple[int, ...]):
    assert normalize_ratings(values) == expected


def test_query_options_from_kwargs_rating():
    """Test that CLI-style nested rating tuples are flattened"""
    options = query_options_from_kwargs(rating=((4, 5), (1,)))
    assert options.rating == (1, 4, 5)


@pytest.mark.parametrize("rating,expected", [(0, (0,)), ((), None), (None, None)])
def test_query_options_from_kwargs_rating_zero_or_empty(rating, expected):
    """Test that rating=0 (unrated) is a filter and an empty value is not"""
    assert query_options_from_kwargs(rating=rating).rating == expected


def test_query_options_from_kwargs_rating_invalid():
    with pytest.raises(IncompatibleQueryOptions):
        query_options_from_kwargs(rating=(9,))


@pytest.mark.parametrize(
    "rating,expected",
    [
        ((0,), NUM_UNRATED),
        ((1,), 1),
        ((5,), 1),
        ((4, 5), 2),
        (("1-5",), 5),
        ((0, 5), NUM_UNRATED + 1),
    ],
)
def test_query_rating(ratings_db: osxphotos.PhotosDB, rating: tuple, expected: int):
    """Test PhotosDB.query() with rating"""
    photos = ratings_db.query(QueryOptions(rating=rating))
    assert len(photos) == expected
    allowed = set(normalize_ratings(rating))
    assert all(p.rating in allowed for p in photos)


@pytest.mark.parametrize("rating,expected", [(0, NUM_UNRATED), ((), NUM_UNRATED + 5)])
def test_query_rating_zero_or_empty(
    ratings_db: osxphotos.PhotosDB, rating, expected: int
):
    """Test that bare rating=0 matches unrated photos and an empty rating does not filter"""
    assert len(ratings_db.query(QueryOptions(rating=rating))) == expected


@pytest.mark.parametrize(
    "args,expected",
    [
        (["--rating", "0"], NUM_UNRATED),
        (["--rating", "3"], 1),
        (["--rating", "4-5"], 2),
        (["--rating", "1", "--rating", "2"], 2),
        (["--rating", "1-5", "--favorite"], 1),
        (["--rating", "1-4", "--favorite"], 0),
    ],
)
def test_cli_query_rating(ratings_library: str, args: list[str], expected: int):
    """Test osxphotos query --rating"""
    result = CliRunner().invoke(
        cli_main, ["query", "--library", ratings_library, "--count", *args]
    )
    assert result.exit_code == 0, result.output
    assert result.output.strip().splitlines()[-1] == str(expected)


@pytest.mark.parametrize("value", ["6", "x", "5-1"])
def test_cli_query_rating_invalid(ratings_library: str, value: str):
    result = CliRunner().invoke(
        cli_main, ["query", "--library", ratings_library, "--rating", value]
    )
    assert result.exit_code != 0
    assert "Invalid value for '--rating'" in result.output


def test_cli_query_csv_rating(ratings_library: str):
    """Test that default query CSV output includes rating"""
    result = CliRunner().invoke(
        cli_main, ["query", "--library", ratings_library, "--rating", "2-3"]
    )
    assert result.exit_code == 0, result.output
    # skip database processing messages before the CSV header
    lines = result.output.splitlines()
    header = next(i for i, line in enumerate(lines) if line.startswith("uuid,"))
    rows = list(csv.DictReader(io.StringIO("\n".join(lines[header:]))))
    assert {r["uuid"]: int(r["rating"]) for r in rows} == {
        uuid: rating for uuid, rating in RATINGS.items() if rating in (2, 3)
    }


def _photo_stub(rating: int, favorite: bool, source: str = "Photos"):
    return SimpleNamespace(
        rating=rating, favorite=favorite, _db=SimpleNamespace(_source=source)
    )


@pytest.mark.parametrize(
    "rating,favorite,favorite_rating,source,expected",
    [
        (0, False, False, "Photos", None),
        (3, False, False, "Photos", 3),
        (5, True, False, "Photos", 5),
        (0, True, False, "Photos", None),
        (0, False, True, "Photos", 0),
        (3, False, True, "Photos", 3),
        (2, True, True, "Photos", 5),
        (0, True, True, "Photos", 5),
        (0, False, False, "iPhoto", 0),
        (4, False, False, "iPhoto", 4),
    ],
)
def test_xmp_rating_for_photo(rating, favorite, favorite_rating, source, expected):
    photo = _photo_stub(rating, favorite, source)
    assert xmp_rating_for_photo(photo, favorite_rating) == expected


@pytest.mark.parametrize(
    "uuid,favorite_rating,expected",
    [
        (RATINGS_UUID, False, 3),
        (RATINGS_UUID, True, 3),
        (FAVORITE_UUID, False, 5),
        (FAVORITE_UUID, True, 5),
        (UNRATED_UUID, False, None),
        (UNRATED_UUID, True, 0),
    ],
)
def test_exiftool_dict_rating(
    ratings_db: osxphotos.PhotosDB, uuid: str, favorite_rating: bool, expected
):
    """Test ExifWriter.exiftool_dict() includes XMP:Rating"""
    photo = ratings_db.get_photo(uuid)
    exif = ExifWriter(photo).exiftool_dict(
        options=ExifOptions(favorite_rating=favorite_rating)
    )
    assert exif.get("XMP:Rating") == expected


def test_exiftool_dict_rating_disabled(ratings_db: osxphotos.PhotosDB):
    """Test ExifOptions(rating=False) does not write XMP:Rating"""
    photo = ratings_db.get_photo(RATINGS_UUID)
    exif = ExifWriter(photo).exiftool_dict(options=ExifOptions(rating=False))
    assert "XMP:Rating" not in exif


def _xmp_rating(path: pathlib.Path) -> int | None:
    text = path.read_text()
    if "<xmp:Rating>" not in text:
        return None
    return int(text.split("<xmp:Rating>")[1].split("</xmp:Rating>")[0])


@pytest.mark.parametrize("favorite_rating", [False, True])
def test_export_sidecar_rating(
    ratings_library: str, tmp_path: pathlib.Path, favorite_rating: bool
):
    """Test export --sidecar XMP/JSON writes XMP:Rating from star ratings"""
    uuids = [*RATINGS, UNRATED_UUID]
    args = [
        "export",
        str(tmp_path),
        "--library",
        ratings_library,
        "--sidecar",
        "XMP",
        "--sidecar",
        "JSON",
        "--filename",
        "{uuid}",
        "--skip-edited",
        "--skip-raw",
        *[arg for uuid in uuids for arg in ("--uuid", uuid)],
    ]
    if favorite_rating:
        args.append("--favorite-rating")
    result = CliRunner().invoke(cli_main, args)
    assert result.exit_code == 0, result.output

    expected = dict(RATINGS)
    expected[UNRATED_UUID] = 0 if favorite_rating else None
    for uuid, rating in expected.items():
        xmp_file = next(tmp_path.glob(f"{uuid}.*.xmp"))
        assert _xmp_rating(xmp_file) == rating
        json_file = next(tmp_path.glob(f"{uuid}.*.json"))
        assert json.loads(json_file.read_text())[0].get("XMP:Rating") == rating


@pytest.mark.skipif(exiftool is None, reason="exiftool not installed")
@pytest.mark.parametrize("favorite_rating", [False, True])
def test_export_exiftool_rating(
    ratings_library: str, tmp_path: pathlib.Path, favorite_rating: bool
):
    """Test export --exiftool writes XMP:Rating from star ratings to the exported file"""
    uuids = [RATINGS_UUID, FAVORITE_UUID, UNRATED_UUID]
    args = [
        "export",
        str(tmp_path),
        "--library",
        ratings_library,
        "--exiftool",
        "--filename",
        "{uuid}",
        "--skip-edited",
        *[arg for uuid in uuids for arg in ("--uuid", uuid)],
    ]
    if favorite_rating:
        args.append("--favorite-rating")
    result = CliRunner().invoke(cli_main, args)
    assert result.exit_code == 0, result.output

    expected = {
        RATINGS_UUID: 3,
        FAVORITE_UUID: 5,
        UNRATED_UUID: 0 if favorite_rating else None,
    }
    for uuid, rating in expected.items():
        exported = next(tmp_path.glob(f"{uuid}.*"))
        exif = osxphotos.exiftool.ExifTool(exported).asdict()
        assert exif.get("XMP:Rating") == rating


@pytest.mark.parametrize(
    "template,uuid,expected",
    [
        ("{rating}", RATINGS_UUID, ["3"]),
        ("{rating}", UNRATED_UUID, ["_"]),
        ("{rating,unrated}", UNRATED_UUID, ["unrated"]),
        ("{rating?rated,unrated}", FAVORITE_UUID, ["rated"]),
        ("{rating?rated,unrated}", UNRATED_UUID, ["unrated"]),
        ("{rating >= 4?high,low}", FAVORITE_UUID, ["high"]),
        ("{rating >= 4?high,low}", RATINGS_UUID, ["low"]),
    ],
)
def test_template_rating(
    ratings_db: osxphotos.PhotosDB, template: str, uuid: str, expected: list[str]
):
    photo = ratings_db.get_photo(uuid)
    rendered, _ = photo.render_template(template)
    assert rendered == expected


@pytest.mark.parametrize(
    "rating,expected",
    [(0, "-"), (3, "★★★☆☆ ([num]3[/])"), (5, "★★★★★ ([num]5[/])")],
)
@macos_only
def test_inspect_format_rating(rating: int, expected: str):
    from osxphotos.cli.photo_inspect import format_rating

    assert format_rating(_photo_stub(rating, False)) == expected


@pytest.mark.parametrize(
    "metadata,expected", [(["all"], True), (["rating"], True), (["keywords"], False)]
)
@macos_only
def test_push_exif_metadata_rating(metadata: list[str], expected: bool):
    from osxphotos.cli.push_exif import set_options_from_metadata

    options = set_options_from_metadata(ExifOptions(), metadata)
    assert options.rating is expected


@pytest.mark.parametrize(
    "rating,favorite,favorite_rating,file_rating,differs",
    [
        (3, False, False, 3, False),
        (3, False, False, None, True),
        (3, False, False, 1, True),
        (0, False, False, 4, False),  # unrated photos are not written so not compared
        (0, False, True, None, True),
        (0, True, True, 5, False),
    ],
)
@macos_only
def test_push_exif_compare_rating(
    rating, favorite, favorite_rating, file_rating, differs
):
    file_data = {} if file_rating is None else {"XMP:Rating": file_rating}
    from osxphotos.cli.push_exif import compare_rating

    result = compare_rating(_photo_stub(rating, favorite), file_data, favorite_rating)
    assert bool(result) is differs
