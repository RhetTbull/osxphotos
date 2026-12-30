"""Test share participants of photos in a shared iCloud library (#1739)

The test libraries do not contain shared library photos so a share participant
is added to a copy of the test library database.
"""

from __future__ import annotations

import json
import pathlib
import shutil

import pytest

from osxphotos import PhotosDB
from osxphotos.platform import is_macos

if not is_macos:
    pytest.skip(
        "requires macOS to create NSPersonNameComponents", allow_module_level=True
    )

from tests.test_shared_albums_collection_share import (
    entity,
    name_components,
    open_photos_db,
)

TEST_LIBRARY = "./tests/Test-26.1.photoslibrary"

PARTICIPANT_UUID = "12345678-ABCD-4321-ABCD-1234567890AB"
PARTICIPANT_EMAIL = "jane@example.com"


@pytest.fixture
def share_participant_db(tmp_path):
    """Copy test library database and add a share participant to one photo, returns (PhotosDB, uuid)"""
    library = tmp_path / pathlib.Path(TEST_LIBRARY).name
    shutil.copytree(
        pathlib.Path(TEST_LIBRARY) / "database",
        library / "database",
        ignore=shutil.ignore_patterns("search", "*.lock"),
    )
    dbfile = library / "database" / "Photos.sqlite"
    conn = open_photos_db(dbfile)

    conn.execute(
        """INSERT INTO ZSHAREPARTICIPANT
        (Z_PK, Z_ENT, Z_OPT, ZACCEPTANCESTATUS, ZISCURRENTUSER, ZEXITSTATE,
        ZPERMISSION, ZEMAILADDRESS, ZPARTICIPANTID, ZUUID, ZNAMECOMPONENTS)
        VALUES (9001, ?, 1, 2, 0, 0, 3, ?, 'participant-id', ?, ?)""",
        (
            entity(conn, "ShareParticipant"),
            PARTICIPANT_EMAIL,
            PARTICIPANT_UUID,
            name_components("Jane", "Doe"),
        ),
    )
    asset_pk, uuid = conn.execute(
        "SELECT Z_PK, ZUUID FROM ZASSET WHERE ZTRASHEDSTATE = 0 ORDER BY Z_PK LIMIT 1"
    ).fetchone()
    attributes_pk = conn.execute(
        "SELECT Z_PK FROM ZADDITIONALASSETATTRIBUTES WHERE ZASSET = ?", (asset_pk,)
    ).fetchone()[0]
    conn.execute(
        """INSERT INTO ZASSETCONTRIBUTOR
        (Z_PK, Z_ENT, Z_OPT, ZPARTICIPANT, Z3LIBRARYSCOPEASSETCONTRIBUTORS)
        VALUES (9001, ?, 1, 9001, ?)""",
        (entity(conn, "AssetContributor"), attributes_pk),
    )
    conn.commit()
    conn.close()

    return PhotosDB(dbfile=str(dbfile)), uuid


def test_share_participant_asdict(share_participant_db):
    """Test ShareParticipant.asdict() returns the participant's details"""
    photosdb, uuid = share_participant_db
    photo = photosdb.get_photo(uuid)
    assert photo.share_participants == ["Jane Doe"]
    participant = photo.share_participant_info[0].asdict()
    assert participant["uuid"] == PARTICIPANT_UUID
    assert participant["email_address"] == PARTICIPANT_EMAIL
    assert participant["name_components"]["given_name"] == "Jane"
    assert participant["name_components"]["family_name"] == "Doe"
    assert "_name_components" not in participant


def test_photoinfo_asdict_share_participants(share_participant_db):
    """Test PhotoInfo.asdict(shallow=False) and json() include share participants"""
    photosdb, uuid = share_participant_db
    photo = photosdb.get_photo(uuid)

    photo_dict = photo.asdict(shallow=False)
    assert photo_dict["share_participants"] == ["Jane Doe"]
    assert [p["uuid"] for p in photo_dict["share_participant_info"]] == [
        PARTICIPANT_UUID
    ]

    photo_json = json.loads(photo.json(shallow=False))
    assert photo_json["share_participants"] == ["Jane Doe"]
    participant = photo_json["share_participant_info"][0]
    assert participant["name_components"]["family_name"] == "Doe"

    # shallow representation is used by export and must not change
    assert "share_participants" not in photo.asdict()
    assert "share_participant_info" not in photo.asdict()
