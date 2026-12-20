import logging

from datetime import date, datetime, timezone
from pathlib import Path


logger = logging.getLogger(__name__)

PROJECT_DIR = Path(__file__).resolve().parents[2]

BRONZE_DIR = PROJECT_DIR / "data" / "bronze"


def save_raw(data: bytes, report_date: date) -> Path:
    snapshot = datetime.now(timezone.utc).strftime(
        "%Y%m%dT%H%M%S%fZ"
    )

    directory = (
        BRONZE_DIR
        / "cbr"
        / f"request_date={report_date.isoformat()}"
        / f"snapshot={snapshot}"
    )

    directory.mkdir(parents=True, exist_ok=False)

    file_path = directory / "rates.xml"

    file_path.write_bytes(data)

    logger.info("Файл сохранён: %s", file_path)

    return file_path