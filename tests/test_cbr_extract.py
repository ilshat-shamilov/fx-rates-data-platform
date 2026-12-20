from datetime import date
from unittest.mock import Mock

import pytest
import requests

from ingestion.cbr import extract


def test_extract_rates(monkeypatch, sample_xml):
    response = Mock()

    response.status_code = 200
    response.content = sample_xml

    mock_get = Mock(return_value=response)

    monkeypatch.setattr(requests, "get", mock_get)

    result = extract.extract_rates(date(2026, 12, 18))

    assert result == sample_xml

    mock_get.assert_called_once_with(
        extract.URL,
        params={"date_req": "18/12/2026"},
        timeout=30
    )

    response.raise_for_status.assert_called_once()


def test_extract_http_error(monkeypatch):
    response = Mock()

    response.raise_for_status.side_effect = (
        requests.exceptions.HTTPError("503 Service Unavailable")
    )

    monkeypatch.setattr(
        requests,
        "get",
        Mock(return_value=response)
    )

    with pytest.raises(requests.exceptions.HTTPError):
        extract.extract_rates(date(2026, 12, 18))