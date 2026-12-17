"""Tests for osxphotos.cli.selfupdate"""

from __future__ import annotations

import io
import ssl

from osxphotos.cli.selfupdate import get_latest_version


def test_get_latest_version_verifies_tls(monkeypatch):
    """get_latest_version must verify the PyPI server certificate (#2327)"""
    captured = {}

    def fake_urlopen(url, context=None):
        captured["url"] = url
        captured["context"] = context
        return io.BytesIO(b'{"info": {"version": "1.2.3"}}')

    monkeypatch.setattr("osxphotos.cli.selfupdate.urllib.request.urlopen", fake_urlopen)

    assert get_latest_version("osxphotos") == "1.2.3"
    assert captured["url"] == "https://pypi.org/pypi/osxphotos/json"

    context = captured["context"]
    assert context is not None
    assert context.verify_mode == ssl.CERT_REQUIRED
    assert context.check_hostname is True


def test_get_latest_version_certificate_error(monkeypatch):
    """A certificate verification failure is reported as ValueError"""

    def fake_urlopen(url, context=None):
        raise ssl.SSLCertVerificationError("certificate verify failed")

    monkeypatch.setattr("osxphotos.cli.selfupdate.urllib.request.urlopen", fake_urlopen)

    try:
        get_latest_version("osxphotos")
    except ValueError as e:
        assert "certificate verify failed" in str(e)
    else:
        raise AssertionError("expected ValueError")
