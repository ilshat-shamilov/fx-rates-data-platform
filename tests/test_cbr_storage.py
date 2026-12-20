import hashlib
import json

from datetime import date

import pytest

from ingestion.cbr import storage


def test_inspect_xml(sample_xml):
    result = storage.inspect_xml(sample_xml)

    assert result["effective_date"] == "2026-12-18"
    assert result["record_count"] == 1


def test_invalid_xml():
    data = b"<html>Service unavailable</html>"

    with pytest.raises(ValueError):
        storage.inspect_xml(data)


def test_save_raw(tmp_path, monkeypatch, sample_xml):
    monkeypatch.setattr(
        storage,
        "BRONZE_DIR",
        tmp_path
    )

    file_path = storage.save_raw(
        sample_xml,
        date(2026, 12, 19),
        "https://www.cbr.ru/scripts/XML_daily.asp"
    )

    assert file_path.exists()
    assert file_path.read_bytes() == sample_xml

    metadata_path = file_path.parent / "metadata.json"

    assert metadata_path.exists()

    metadata = json.loads(
        metadata_path.read_text(encoding="utf-8")
    )

    assert metadata["source"] == "cbr"
    assert metadata["request_date"] == "2026-12-19"
    assert metadata["effective_date"] == "2026-12-18"
    assert metadata["file_size"] == len(sample_xml)

    assert metadata["sha256"] == (
        hashlib.sha256(sample_xml).hexdigest()
    )