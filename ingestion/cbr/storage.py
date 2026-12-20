import logging
import hashlib
import json
import xml.etree.ElementTree as ET

from datetime import date, datetime, timezone
from pathlib import Path


logger = logging.getLogger(__name__)

PROJECT_DIR = Path(__file__).resolve().parents[2]

BRONZE_DIR = PROJECT_DIR / "data" / "bronze"


def inspect_xml(data: bytes) -> dict:
    root = ET.fromstring(data)

    if root.tag != "ValCurs":
        raise ValueError("Некорректная структура XML")

    currencies = root.findall("Valute")

    if not currencies:
        raise ValueError("XML не содержит курсов валют")

    effective_date = datetime.strptime(
        root.attrib["Date"],
        "%d.%m.%Y"
    ).date()

    return {
        "effective_date": effective_date.isoformat(),
        "record_count": len(currencies)
    }


def save_raw(
    data: bytes,
    report_date: date,
    source_endpoint: str
) -> Path:

    xml_info = inspect_xml(data)

    saved_at = datetime.now(timezone.utc)

    snapshot = saved_at.strftime("%Y%m%dT%H%M%S%fZ")

    directory = (
        BRONZE_DIR
        / "cbr"
        / f"request_date={report_date.isoformat()}"
        / f"snapshot={snapshot}"
    )

    directory.mkdir(parents=True, exist_ok=False)

    file_path = directory / "rates.xml"

    file_path.write_bytes(data)

    metadata = {
        "source": "cbr",
        "source_endpoint": source_endpoint,
        "request_date": report_date.isoformat(),
        "effective_date": xml_info["effective_date"],
        "saved_at": saved_at.isoformat(),
        "snapshot_id": snapshot,
        "file_name": file_path.name,
        "file_size": len(data),
        "record_count": xml_info["record_count"],
        "sha256": hashlib.sha256(data).hexdigest()
    }

    metadata_path = directory / "metadata.json"

    metadata_path.write_text(
        json.dumps(metadata, ensure_ascii=False, indent=4),
        encoding="utf-8"
    )

    logger.info("Данные сохранены: %s", file_path)
    logger.info("Метаданные сохранены: %s", metadata_path)

    return file_path