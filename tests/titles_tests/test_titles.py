import logging
import pytest
import os
from utils.api_client import APIClient

logger = logging.getLogger(__name__)


class TestTitles:

    @pytest.mark.test_case_id("15282")
    def test_upload_titles(self, api_client: APIClient):
        filepath = os.path.join("data", "Customer_Data_Master_correct_mail_class.xlsx")
        endpoint = "titles/upload/from-file/"

        with open(filepath, "rb") as f:
            file = {"file_uploaded": f}
            response = api_client.post(endpoint, files=file)

        assert (
            response.status_code == 201
        ), f"Unexpected status code: {response.status_code}"

    @pytest.mark.test_case_id("15400")
    def test_upload_titles_empty(self, api_client: APIClient):
        filepath = os.path.join("data", "Customer_Data_empty.xlsx")
        endpoint = "titles/upload/from-file/"

        with open(filepath, "rb") as f:
            file = {"file_uploaded": f}
            response = api_client.post(endpoint, files=file)

        assert (
            response.status_code == 400
        ), f"Unexpected status code: {response.status_code}"
