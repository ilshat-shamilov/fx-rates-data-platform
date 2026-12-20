import argparse
import logging

from datetime import date

import requests

from ingestion.cbr.storage import save_raw


URL = "https://www.cbr.ru/scripts/XML_daily.asp"

logger = logging.getLogger(__name__)


def extract_rates(report_date: date) -> bytes:
    params = {
        "date_req": report_date.strftime("%d/%m/%Y")
    }

    logger.info("Начало загрузки данных за %s", report_date)

    try:
        response = requests.get(
            URL,
            params=params,
            timeout=30
        )

        response.raise_for_status()

        logger.info(
            "Данные получены. HTTP: %s. Размер: %s байт",
            response.status_code,
            len(response.content)
        )

        return response.content

    except requests.exceptions.Timeout:
        logger.exception("Превышено время ожидания ответа")
        raise

    except requests.exceptions.ConnectionError:
        logger.exception("Ошибка подключения к API ЦБ")
        raise

    except requests.exceptions.HTTPError:
        logger.exception("Сервер вернул HTTP-ошибку")
        raise

    except requests.exceptions.RequestException:
        logger.exception("Ошибка при выполнении запроса")
        raise


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s"
    )

    parser = argparse.ArgumentParser(
        description="Загрузка курсов валют ЦБ РФ"
    )

    parser.add_argument(
        "--date",
        type=date.fromisoformat,
        required=True,
        help="Дата загрузки в формате YYYY-MM-DD"
    )

    args = parser.parse_args()

    data = extract_rates(args.date)

    file_path = save_raw(data, args.date, URL)