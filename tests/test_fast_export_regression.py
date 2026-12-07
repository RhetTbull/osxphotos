"""Portable regressions for incremental export; no user library required."""
import json
import unittest
from types import SimpleNamespace
from unittest.mock import PropertyMock, patch

from osxphotos.photoexporter import PhotoExporter
from osxphotos.photoinfo import PhotoInfo
from osxphotos.phototemplate import PhotoTemplate, RenderOptions


class FastExportTests(unittest.TestCase):
    def test_templates_reuse_syntax_but_not_values(self):
        template = "{folder_album,Ohne Album}"
        album = SimpleNamespace(folder_names=["Tinkering"], title="FreeMDU")
        photo = SimpleNamespace(uuid="test", burst=False, album_info=[album], shared_library=True)
        render = lambda t: PhotoTemplate(photo).render(t, RenderOptions())[0]
        self.assertEqual(render(template), ["Tinkering/FreeMDU"])
        self.assertEqual(render("{photo.shared_library?shared,}"), ["shared"])
        photo.album_info = []
        photo.shared_library = False
        self.assertEqual(render(template), ["Ohne Album"])
        self.assertNotIn("shared", render("{photo.shared_library?shared,}"))

    def test_caption_and_analysis_share_one_read(self):
        for caption_first in (True, False):
            photo = object.__new__(PhotoInfo)
            data = {"image_caption": {"imageCaptionText": "original"}}
            with patch("osxphotos.photoinfo.get_media_analysis_results", return_value=data) as read:
                if caption_first:
                    self.assertEqual(photo.ai_caption, "original")
                photo.media_analysis["image_caption"]["imageCaptionText"] = "modified"
                self.assertEqual(photo.ai_caption, "original")
                read.assert_called_once_with(photo)

    def test_history_and_snapshot(self):
        exporter = object.__new__(PhotoExporter)
        current = '{"title": "new", "labels": ["a"]}'
        exporter._photo_json_full = current
        exporter._photo_data_minified = None
        class Record:
            pass
        for previous in [None, current, json.dumps(json.loads(current), sort_keys=True),
                         '{"title": "old", "labels": ["a"]}']:
            rec = Record()
            prop = PropertyMock(return_value=previous)
            with patch.object(Record, "photoinfo", prop, create=True):
                diff = exporter._update_photo_snapshot(rec)
                if previous == current:
                    prop.assert_called_once_with()
                else:
                    self.assertEqual(prop.call_args.args, (current,))
                if previous and '"old"' in previous:
                    self.assertIn("title", diff)
                else:
                    self.assertIsNone(diff)


if __name__ == "__main__":
    unittest.main()
