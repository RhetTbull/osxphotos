"""Test appending to JSON report files"""

import json

import pytest

from osxphotos.cli.report_writer import (
    export_report_writer_factory,
    push_exif_report_writer_factory,
    sync_report_writer_factory,
)
from osxphotos.exportoptions import ExportResults

FACTORIES = [
    export_report_writer_factory,
    push_exif_report_writer_factory,
    sync_report_writer_factory,
]


@pytest.mark.parametrize("factory", FACTORIES)
def test_json_report_append_nothing_written(tmp_path, factory):
    """Appending no records must leave the report valid and unchanged"""
    report = tmp_path / "report.json"
    report.write_text('[{"filename": "1.jpg"}, {"filename": "2.jpg"}]')

    # twice: the second run has to read what the first one wrote
    for _ in range(2):
        factory(report, append=True).close()

    assert json.loads(report.read_text()) == [
        {"filename": "1.jpg"},
        {"filename": "2.jpg"},
    ]


@pytest.mark.parametrize("factory", FACTORIES)
def test_json_report_append_empty_file(tmp_path, factory):
    """Appending to an empty file must not fail (#1835)"""
    report = tmp_path / "report.json"
    report.touch()

    factory(report, append=True).close()

    assert json.loads(report.read_text()) == []


def test_json_report_append_records(tmp_path):
    """New records are added after the existing ones"""
    report = tmp_path / "report.json"

    for filename in ["1.jpg", "2.jpg"]:
        writer = export_report_writer_factory(report, append=True)
        writer.write(ExportResults(exported=[filename]))
        writer.close()

    assert [r["filename"] for r in json.loads(report.read_text())] == [
        "1.jpg",
        "2.jpg",
    ]
