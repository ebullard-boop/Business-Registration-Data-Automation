"""Unit tests for scraper helpers (no network calls)."""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from scraper import _safe_filename, _extension


def test_safe_filename_simple():
    assert _safe_filename("/files/BusinessData.csv") == "BusinessData.csv"


def test_safe_filename_spaces_encoded():
    assert _safe_filename("/files/Business%20Data.csv") == "Business_20Data.csv"


def test_safe_filename_no_path():
    assert _safe_filename("") == "report"


def test_extension_csv():
    assert _extension("/files/data.csv") == ".csv"


def test_extension_zip():
    assert _extension("/files/archive.ZIP") == ".ZIP"


def test_extension_none():
    assert _extension("/files/noextension") == ""
