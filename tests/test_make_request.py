# Copyright (c) 2026 Splunk Inc.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import sys
from pathlib import Path

import httpx2
import pytest
from soar_sdk.exceptions import ActionFailure

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from soar_sdk.params import MakeRequestParams

from src.actions.make_request import logger, make_request
from src.asset import Asset
from src.consts import BASIC_AUTH_TYPE


@pytest.fixture
def asset():
    return Asset(
        url="https://example.service-now.com",
        username="test-user",
        password="test-password",  # pragma: allowlist secret
        oauth_grant_type=BASIC_AUTH_TYPE,
    )


@pytest.mark.parametrize(
    ("query_parameters", "expected_limit"),
    [
        ('{"sysparm_limit": 2}', ["2"]),
        ("{}", ["5"]),
        ("?sysparm_limit=2", ["5", "2"]),
    ],
)
def test_make_request_preserves_endpoint_query(
    monkeypatch, asset, query_parameters, expected_limit
):
    requests = []
    messages = []
    client_class = httpx2.Client

    def handle_request(request):
        requests.append(request)
        return httpx2.Response(200, json={"result": []})

    def make_client(**kwargs):
        return client_class(transport=httpx2.MockTransport(handle_request), **kwargs)

    def log_info(message, *args):
        messages.append(message % args if args else message)

    monkeypatch.setattr(httpx2, "Client", make_client)
    monkeypatch.setattr(logger, "info", log_info)
    params = MakeRequestParams(
        http_method="GET",
        endpoint=(
            "/api/now/table/incident?sysparm_query=active%3Dtrue"
            "&sysparm_fields=number%2Csys_id&sysparm_limit=5"
        ),
        query_parameters=query_parameters,
    )

    output = make_request(params, asset)

    assert output.status_code == 200
    assert len(requests) == 1
    query = requests[0].url.params
    assert query["sysparm_query"] == "active=true"
    assert query["sysparm_fields"] == "number,sys_id"
    assert query.get_list("sysparm_limit") == expected_limit
    assert "Make Request completed with HTTP 200" in messages
    assert all(params.endpoint not in message for message in messages)


@pytest.mark.parametrize("field", ["headers", "body"])
def test_make_request_omits_invalid_json_from_error(asset, field):
    params = MakeRequestParams(
        http_method="GET",
        endpoint="/api/now/table/incident",
        **{field: '{"example": "private-value"'},
    )

    with pytest.raises(
        ActionFailure, match=rf"Invalid JSON {field} at line 1, column \d+"
    ) as failure:
        make_request(params, asset)

    assert "private-value" not in str(failure.value)
    assert failure.value.__suppress_context__


def test_make_request_omits_request_details_from_transport_error(monkeypatch, asset):
    client_class = httpx2.Client

    def handle_request(request):
        raise httpx2.ConnectError(
            f"Failed to connect to {request.url}", request=request
        )

    def make_client(**kwargs):
        return client_class(transport=httpx2.MockTransport(handle_request), **kwargs)

    monkeypatch.setattr(httpx2, "Client", make_client)
    params = MakeRequestParams(
        http_method="GET", endpoint="/api/now/table/incident?example=private-value"
    )

    with pytest.raises(
        ActionFailure, match=r"Error connecting to ServiceNow \(ConnectError\)"
    ) as failure:
        make_request(params, asset)

    assert "private-value" not in str(failure.value)
    assert failure.value.__suppress_context__
