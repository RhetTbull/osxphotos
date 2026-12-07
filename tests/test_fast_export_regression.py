"""Portable regressions for incremental export; no user library required."""

from __future__ import annotations

import json
from types import SimpleNamespace
from unittest.mock import patch

import pytest

from osxphotos.photoexporter import PhotoExporter
from osxphotos.photoinfo import PhotoInfo
from osxphotos.phototemplate import PhotoTemplate, RenderOptions

CURRENT_JSON = '{"title": "new", "labels": ["a"]}'


class FakeRecord:
    """Minimal stand-in for ExportRecord that tracks writes to photoinfo"""

    def __init__(self, photoinfo: str | None):
        self._photoinfo = photoinfo
        self.writes: list[str] = []

    @property
    def photoinfo(self) -> str | None:
        return self._photoinfo

    @photoinfo.setter
    def photoinfo(self, value: str):
        self.writes.append(value)
        self._photoinfo = value


def _render(photo: SimpleNamespace, template: str) -> list[str]:
    return PhotoTemplate(photo).render(template, RenderOptions())[0]


def test_templates_reuse_syntax_but_not_values():
    """Cached template parsing must not leak rendered values between photos"""
    template = "{folder_album,Ohne Album}"
    album = SimpleNamespace(folder_names=["Tinkering"], title="FreeMDU")
    photo = SimpleNamespace(
        uuid="test", burst=False, album_info=[album], shared_library=True
    )
    assert _render(photo, template) == ["Tinkering/FreeMDU"]
    assert _render(photo, "{photo.shared_library?shared,}") == ["shared"]

    photo.album_info = []
    photo.shared_library = False
    assert _render(photo, template) == ["Ohne Album"]
    assert "shared" not in _render(photo, "{photo.shared_library?shared,}")


@pytest.mark.parametrize("caption_first", [True, False])
def test_caption_and_analysis_share_one_read(caption_first: bool):
    """ai_caption and media_analysis share one read and the caption is not affected by mutation"""
    photo = object.__new__(PhotoInfo)
    data = {"image_caption": {"imageCaptionText": "original"}}
    with patch(
        "osxphotos.photoinfo.get_media_analysis_results", return_value=data
    ) as read:
        if caption_first:
            assert photo.ai_caption == "original"
        photo.media_analysis["image_caption"]["imageCaptionText"] = "modified"
        assert photo.ai_caption == "original"
        read.assert_called_once_with(photo)


@pytest.mark.parametrize(
    "previous,expect_write,expect_diff",
    [
        (None, True, False),
        (CURRENT_JSON, False, False),
        (json.dumps(json.loads(CURRENT_JSON), sort_keys=True), True, False),
        ('{"title": "old", "labels": ["a"]}', True, True),
    ],
    ids=["no_previous", "unchanged", "reordered_keys", "changed_title"],
)
def test_update_photo_snapshot(
    previous: str | None, expect_write: bool, expect_diff: bool
):
    """Snapshot is written only when it changed; diff is computed only for real changes"""
    exporter = object.__new__(PhotoExporter)
    exporter._photo_json_full = CURRENT_JSON
    exporter._photo_data_minified = None
    rec = FakeRecord(previous)

    diff = exporter._update_photo_snapshot(rec)

    assert rec.writes == ([CURRENT_JSON] if expect_write else [])
    assert rec.photoinfo == CURRENT_JSON
    if expect_diff:
        assert "title" in diff
    else:
        assert diff is None
