# Test cloud photos

import json

import pytest

import osxphotos

PHOTOS_DB_CLOUD = "./tests/Test-Cloud-10.15.6.photoslibrary/database/photos.db"
PHOTOS_DB_NOT_CLOUD = "./tests/Test-10.15.6.photoslibrary/database/photos.db"

UUID_DICT = {
    "incloud": "37210110-E940-4227-92D3-45C40F68EB0A",
    "not_incloud": "33000A44-E4BA-43A3-9304-62A0195AB4D9",
    "cloudasset": "D11D25FF-5F31-47D2-ABA9-58418878DC15",
    "not_cloudasset": "6191423D-8DB8-4D4C-92BE-9BBBA308AAC4",
    "shared": "4AD7C8EF-2991-4519-9D3A-7F44A6F031BE",
    "cloud_guid": "C2BBC7A4-5333-46EE-BAF0-093E72111B39",
}


@pytest.fixture(scope="module")
def photosdb():
    return osxphotos.PhotosDB(dbfile=PHOTOS_DB_CLOUD)


def test_incloud(photosdb):
    photos = photosdb.photos(uuid=[UUID_DICT["incloud"]])

    assert photos[0].incloud


def test_not_incloud(photosdb):
    photos = photosdb.photos(uuid=[UUID_DICT["not_incloud"]])

    assert not photos[0].incloud


def test_cloudasset_1(photosdb):
    photos = photosdb.photos(uuid=[UUID_DICT["cloudasset"]])

    assert photos[0].iscloudasset


def test_cloudasset_2(photosdb):
    photos = photosdb.photos(uuid=[UUID_DICT["not_incloud"]])

    # not_incloud is still a cloud asset
    assert photos[0].iscloudasset


def test_cloudasset_3():
    import osxphotos

    photosdb = osxphotos.PhotosDB(PHOTOS_DB_NOT_CLOUD)
    photos = photosdb.photos(uuid=[UUID_DICT["not_cloudasset"]])

    assert not photos[0].iscloudasset


def test_path_derivatives(photosdb):
    photo = photosdb.get_photo(UUID_DICT["shared"])
    assert photo.path_derivatives


def test_cloud_guid(photosdb):
    photo = photosdb.get_photo(UUID_DICT["cloud_guid"])
    assert photo.cloud_guid == "AV6qPsEIU88bFVPKfEUjoyspg+d+"


def test_cloud_owner_hashed_id(photosdb):
    photo = photosdb.get_photo(UUID_DICT["shared"])
    assert (
        photo.cloud_owner_hashed_id
        == "01cac7cde8a8767251a2cdd183b8ed490fc6e87825f4a495389e824a41a01ba7"
    )


def test_cloud_asset_guid(photosdb):
    photo = photosdb.get_photo(UUID_DICT["cloud_guid"])
    assert photo.cloud_asset_guid == "2989639B-DCD6-4855-A007-3AD88FB94BD9"
    # cloud_asset_guid is distinct from cloud_guid (cloud master GUID)
    assert photo.cloud_asset_guid != photo.cloud_guid


def test_cloud_asset_guid_shared_album(photosdb):
    """Shared album assets have a cloud_asset_guid but no cloud_guid or fingerprint"""
    photo = photosdb.get_photo(UUID_DICT["shared"])
    assert photo.cloud_guid is None
    assert photo.fingerprint is None
    assert photo.cloud_asset_guid == "EBEC5B07-8887-46D0-8A18-05322B52C70A"


def test_cloud_asset_guid_not_cloud_asset():
    import osxphotos

    photosdb = osxphotos.PhotosDB(PHOTOS_DB_NOT_CLOUD)
    photo = photosdb.get_photo(UUID_DICT["not_cloudasset"])
    assert photo.cloud_asset_guid is None


def test_cloud_asset_guid_in_asdict(photosdb):
    """cloud_asset_guid is included in the full (non-shallow) asdict output"""
    photo = photosdb.get_photo(UUID_DICT["shared"])
    photo_dict = photo.asdict(shallow=False)
    assert photo_dict["cloud_asset_guid"] == "EBEC5B07-8887-46D0-8A18-05322B52C70A"
    # but not in the shallow dict used by export to decide what to re-export
    assert "cloud_asset_guid" not in photo.asdict()


def test_cloud_asset_guid_in_json(photosdb):
    """cloud_asset_guid survives a full JSON round-trip with a populated value"""
    photo = photosdb.get_photo(UUID_DICT["shared"])
    photo_json = json.loads(photo.json(shallow=False))
    assert photo_json["cloud_asset_guid"] == "EBEC5B07-8887-46D0-8A18-05322B52C70A"
    # shallow JSON is unchanged by this patch
    assert "cloud_asset_guid" not in json.loads(photo.json())


def test_cloud_asset_guid_json_null_when_not_cloud_asset():
    """The key is always present in full JSON, as null when the photo is not a cloud asset"""
    photosdb = osxphotos.PhotosDB(PHOTOS_DB_NOT_CLOUD)
    photo = photosdb.get_photo(UUID_DICT["not_cloudasset"])
    photo_json = json.loads(photo.json(shallow=False))
    assert "cloud_asset_guid" in photo_json
    assert photo_json["cloud_asset_guid"] is None
