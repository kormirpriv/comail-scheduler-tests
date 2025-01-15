import logging
from logging import config, getLogger
import pytest
import requests
import os
import yaml
from utils.api_client import APIClient

logger = getLogger(__name__)

with open(
    os.path.join(
        os.path.realpath(os.path.join(os.getcwd(), os.path.dirname(__file__))),
        "../logging.yml",
    ),
    "r",
) as f:
    config = yaml.safe_load(f.read())
    logging.config.dictConfig(config)


@pytest.fixture(scope="session")
def configuration() -> dict:
    with open(os.path.join("env", "config.yaml"), "r", encoding="utf-8") as file:
        return yaml.safe_load(file)


@pytest.fixture
def api_client(configuration: dict) -> APIClient:
    return APIClient(
        base_url=configuration["api"]["url"], token=configuration["api"]["token"]
    )
