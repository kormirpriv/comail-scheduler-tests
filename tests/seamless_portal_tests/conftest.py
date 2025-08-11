import json
import os
import re
import shutil
from logging import getLogger

import pytest
import random

from utils.api_client import APIClient
from utils.api_models.seamless_portal_models.pool_weeks_models import PoolWeek

logger = getLogger(__name__)


@pytest.fixture
def api_client(configuration: dict, auth_token_user: str) -> APIClient:
    return APIClient(
        base_url=configuration["api"]["seamless_url"], token=auth_token_user
    )


@pytest.fixture()
def pool_weeks(api_client: APIClient) -> list[PoolWeek]:
    response = api_client.get("pool-weeks/", params={"all_records": "true"})
    response.raise_for_status()
    response_json = response.json()  # if response is bytes or str
    pool_weeks = [PoolWeek(**item) for item in response_json]
    return pool_weeks


@pytest.fixture()
def new_pool_week(api_client: APIClient, pool_weeks: list[PoolWeek]) -> PoolWeek:
    target_year = 2025
    max_year = 2030

    while target_year <= max_year:
        weeks = {pw.week for pw in pool_weeks if pw.year == target_year}

        if len(weeks) < 53:
            while (week := random.randint(1, 53)) in weeks:
                logger.info("Regenerating new week number.")
            break

        logger.info(f"All weeks in {target_year} are taken. Moving to next year.")
        target_year += 1
    else:
        raise ValueError("No available week number found in the given year range.")

    logger.info(f"Selected week {week} for year {target_year}")

    response = api_client.post(f"pool-weeks/", json={"year": target_year, "week": week})
    print(response.text)
    response.raise_for_status()
    created_pool_week = PoolWeek(**response.json())
    logger.info(f"Created new pool week {created_pool_week}")

    yield created_pool_week

    try:
        response = api_client.delete(f"pool-weeks/{created_pool_week.id}/")
        response.raise_for_status()
        logger.info(f"Deleted pool week {created_pool_week}")
    except Exception as e:
        logger.error(e)


@pytest.fixture()
def versions(api_client: APIClient, new_pool_week: PoolWeek):

    filepath = os.path.join("data", "25_2025_THU_VersionFile.xlsx")
    filename = os.path.basename(filepath)

    new_filename = re.sub(
        r"^\d+_\d+_", f"{new_pool_week.week}_{new_pool_week.year}_", filename
    )

    new_filepath = os.path.join(os.path.dirname(filepath), new_filename)

    shutil.copyfile(filepath, new_filepath)

    try:
        with open(new_filepath, "rb") as f:
            file = {"file_uploaded": f}
            response = api_client.post("upload/from-file/", files=file)
            logger.info(f"Uploaded version file with pool week {new_pool_week.week}-{new_pool_week.year}")
            response.raise_for_status()

    except Exception as e:
        logger.error(e)

    yield

    os.remove(new_filepath)
