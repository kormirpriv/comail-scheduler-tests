import copy
import logging
import random
from io import BytesIO

import faker
import pandas as pd
import pytest
import os

from faker import Faker
from pydantic import ValidationError

from tests.helpers import validate_pagination
from utils.api_client import APIClient
from utils.api_models.titles_models import (
    TitlesResponse,
    Title,
    CreateTitleResponse,
    StatusEnum,
    TitleMailClass,
    PrePrinted,
    ImbSource,
    AccountType,
    RateType,
)
from tests.titles_tests.helpers import (
    validate_json_response_with_params,
    export_file_column_names,
    title_data_factory,
)

logger = logging.getLogger(__name__)

faker = Faker()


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
        ), f"Unexpected status code: {response.status_code, response.text}"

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

    @pytest.mark.test_case_id("15280")
    def test_get_titles(self, api_client: APIClient):
        endpoint = "titles/"
        response = api_client.get(endpoint)

        assert (
            response.status_code == 200
        ), f"Unexpected status code: {response.status_code}"

        try:
            titles = TitlesResponse(**response.json())
            assert titles.results != []
        except (AssertionError, ValidationError) as e:
            logger.error(f"Unexpected response for title:{e}")
            raise AssertionError(e)

    @pytest.mark.parametrize(
        "params",
        [
            {"search": "HARD"},
            {"order_by": "customer__name"},
            {"order_by": "alpha_code"},
            {"order_by": "mail_class"},
            {"order_by": "title"},
            {"status": "Active"},
            {"page": 2},
            {"page_size": 30},
            {"search": "FIS", "status": "Active"},
            {"search": "ACCESS INTELLIGENCE", "order_by": "customer__name"},
            {"search": "CHEMICAL ENGINEERING", "order_by": "title", "page_size": 12},
            {
                "search": "ACCESS INTELLIGENCE",
                "order_by": "customer__name",
                "page_size": 17,
                "status": "Active",
            },
            {"search": "ACCESS INTELLIGENCE LLC"},
        ],
    )
    @pytest.mark.test_case_id("15472")
    def test_get_titles_with_params(self, api_client: APIClient, params: dict | None):
        endpoint = "titles/"
        response = api_client.get(endpoint, params=params)

        assert (
            response.status_code == 200
        ), f"Unexpected status code: {response.status_code}"

        try:
            titles = TitlesResponse(**response.json())
            assert titles.results != []
        except (AssertionError, ValidationError) as e:
            logger.error(f"Unexpected response for title:{e}")
            raise AssertionError(e)

        errors = validate_json_response_with_params(
            TitlesResponse(**response.json()).results, params
        )
        assert errors == [], logger.info(f"Get titles/ failed with params {params}")

    @pytest.mark.test_case_id("15495")
    def test_get_titles_pagination(self, api_client: APIClient):
        endpoint = "titles/"
        errors = validate_pagination(
            api_client, endpoint=endpoint, response_model=TitlesResponse
        )
        assert not errors, f"Errors encountered in pagination: {errors}"

    @pytest.mark.test_case_id("15496")
    def test_get_titles_page_out_of_bound(self, api_client: APIClient):
        params = {"page": 10000}
        endpoint = "titles/"
        response = api_client.get(endpoint, params=params)
        assert (
            response.status_code == 404
        ), f"Unexpected status code: {response.status_code}. Should be 404."

    @pytest.mark.parametrize(
        "params",
        [
            {"status": "Inactive"},
        ],
    )
    @pytest.mark.test_case_id("15497")
    def test_non_active_status(self, api_client: APIClient, params: dict):
        endpoint = "titles/"
        response = api_client.get(endpoint, params=params)
        assert (
            response.status_code == 200
        ), f"Unexpected status code: {response.status_code}"

        try:
            titles = TitlesResponse(**response.json())
            assert titles.results == []
        except (AssertionError, ValidationError) as e:
            logger.error(f"Unexpected response for title:{e}")
            raise AssertionError(e)

        errors = validate_json_response_with_params(
            TitlesResponse(**response.json()).results, params
        )
        assert errors == [], f"Get titles/ failed with params {params}"

    @pytest.mark.test_case_id("15498")
    def test_get_titles_invalid_status(self, api_client: APIClient):
        params = {"status": "abcdefghij"}
        endpoint = "titles/"
        response = api_client.get(endpoint, params=params)
        assert (
            response.status_code == 400
        ), f"Unexpected status code: {response.status_code}. Should be 400."

    @pytest.mark.test_case_id("15499")
    def test_get_titles_notfound_search(self, api_client: APIClient):
        params = {"search": f"{'abcdefghij' * 10}"}
        endpoint = "titles/"
        response = api_client.get(endpoint, params=params)
        assert (
            response.status_code == 200
        ), f"Unexpected status code: {response.status_code}. Should be 200."
        assert response.json()["results"] == [], f"Results are not empty"

    @pytest.mark.test_case_id("15500")
    def test_get_titles_long_search(self, api_client: APIClient):
        params = {"search": f"{'abcdefghij' * 1000}"}
        endpoint = "titles/"
        response = api_client.get(endpoint, params=params)
        assert (
            response.status_code == 414
        ), f"Unexpected status code: {response.status_code}. Should be 414."

    @pytest.mark.test_case_id("15501")
    def test_get_title_by_id(
        self, api_client: APIClient, title, titles_active: list[Title]
    ):
        endpoint = "titles/"
        title = random.choice(titles_active)
        response = api_client.get(f"{endpoint}/{title.id}/")
        assert (
            response.status_code == 200
        ), f"Unexpected status code: {response.status_code}. Should be 200."
        try:
            fetched_title = Title(**response.json())
        except (AssertionError, ValidationError) as e:
            logger.error(f"Unexpected response for get 'titles/id':{e}")
            raise AssertionError(e)
        assert (
            title == fetched_title
        ), f"Fetched title is different from the expected one."

    @pytest.mark.test_case_id("15502")
    def test_get_title_non_existing_id(self, api_client: APIClient):
        non_existing_id = random.randint(10**9, 10**10 - 1)
        endpoint = f"titles/{non_existing_id}"
        response = api_client.get(endpoint)
        assert (
            response.status_code == 404
        ), f"Unexpected status code: {response.status_code}"

    @pytest.mark.test_case_id("15503")
    def test_get_title_invalid_id(self, api_client: APIClient):
        invalid_id = "invalid_id"
        endpoint = f"titles/{invalid_id}/"
        response = api_client.get(endpoint)
        assert (
            response.status_code == 404
        ), f"Unexpected status code: {response.status_code}"

    @pytest.mark.parametrize(
        "params",
        [
            {"fields": "id"},
            {"fields": "title"},
            {"fields": ""},
            {"fields": "customer"},
            {"fields": "accessed_by"},
            {"fields": "status"},
            {"fields": "created_by"},
            {"fields": "created_date"},
            {"fields": "updated_date"},
            {"fields": "updated_by"},
            {"fields": "mail_class"},
            {"fields": "title,id"},
            {"fields": "customer,title,id"},
            {
                "fields": "title,customer,accessed_by,status,created_by,created_date,updated_date,updated_by,mail_class"
            },
            {"fields": "origin", "order_by": "origin"},
            {"fields": "title,id,customer", "order_by": "title"},
        ],
    )
    @pytest.mark.test_case_id("15504")
    def test_get_titles_shortlist(self, api_client: APIClient, params: dict):
        endpoint = "titles/shortlist/"
        response = api_client.get(endpoint, params=params)

        assert (
            response.status_code == 200
        ), f"Unexpected status code: {response.status_code}"
        assert response.json() != [], f"Empty response"

        for title in response.json():
            fields = params["fields"].split(",")
            for field in fields:
                if field == "":
                    assert "id" in title
                else:
                    assert field in title

        validate_json_response_with_params(response.json(), params)

    @pytest.mark.parametrize(
        "params",
        [{"fields": "field"}],
    )
    @pytest.mark.test_case_id("15505")
    def test_get_titles_shortlist_invalid_field(
        self, api_client: APIClient, params: dict
    ):
        endpoint = "titles/shortlist/"
        response = api_client.get(endpoint, params=params)

        assert (
            response.status_code != 200
        ), f"Unexpected status code: {response.status_code}"  # TODO change it to 400

    @pytest.mark.test_case_id("15922")
    def test_add_title(self, api_client: APIClient, title: CreateTitleResponse):
        assert title.status == StatusEnum.ACTIVE.value, logger.error(
            f"Created active title has no Active status: {title}"
        )

    @pytest.mark.test_case_id("15923")
    def test_add_draft_title(self, api_client: APIClient, draft_title: Title):
        assert (
            draft_title.status == StatusEnum.DRAFT.value
        ), f"Created draft title has no draft status: {draft_title}"

    @pytest.mark.test_case_id("15924")
    def test_add_title_without_required_fields(
        self, api_client: APIClient, titles: Title
    ):
        faker = Faker()
        data = {field: None for field in CreateTitleResponse.__fields__}
        data["title"] = faker.word()
        data["accessed_by"] = titles[0].accessed_by.id
        data["status"] = StatusEnum.ACTIVE.value
        customers = api_client.get(endpoint="tenants/customers/")
        data["customer"] = customers.json()[1]["id"]
        response = api_client.post(endpoint="titles/", json=data)

        assert (
            response.status_code == 400
        ), f"Unexpected status code: {response.status_code}"

    @pytest.mark.test_case_id("15925")
    def test_export_titles(self, api_client: APIClient):
        response = api_client.get("titles/export/", params={"output_format": "xlsx"})
        assert (
            response.status_code == 200
        ), f"Unexpected status code: {response.status_code}"
        assert (
            response.headers["Content-Type"]
            == "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        ), f"Unexpected content type: {response.headers['Content-Type']}"

        df = pd.read_excel(BytesIO(response.content))

        assert (
            list(df.columns) == export_file_column_names
        ), f"Unexpected columns: {df.columns}"
        assert len(df) > 1, f"File is empty."

    @pytest.mark.test_case_id("16008")
    def test_get_report_details_pdf(self, api_client: APIClient, title: Title):
        endpoint = f"titles/{title.id}/report/details/pdf/"
        response = api_client.get(endpoint)
        assert (
            response.status_code == 200
        ), f"Unexpected status code: {response.status_code}"

        assert (
            response.headers.get("Content-Type") == "application/pdf"
        ), "Invalid content type"

        pdf_content = response.content
        assert pdf_content, "Downloaded PDF is empty"

    @pytest.mark.test_case_id("16009")
    def test_put_titles(
        self, api_client: APIClient, title: CreateTitleResponse, titles: Title
    ):
        title_data = title_data_factory()
        data = copy.deepcopy(title_data)
        data["accessed_by"] = titles[0].accessed_by.id
        customers = api_client.get(endpoint="tenants/customers/")
        data["customer"] = customers.json()[1]["id"]
        data["title"] = f"test-title-{faker.unique.uuid4()}"
        response = api_client.put(endpoint=f"titles/{title.id}/", data=data)
        logger.info(response.text)
        assert (
            response.status_code == 200
        ), f"Unexpected status code: {response.status_code}"
        try:
            title = CreateTitleResponse(**response.json())
        except ValidationError as e:
            raise AssertionError(e)
