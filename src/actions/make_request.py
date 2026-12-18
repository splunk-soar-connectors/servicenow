# Copyright (c) 2016-2026 Splunk Inc.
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

"""Make Request Action - Generic HTTP request to any ServiceNow API endpoint"""

import json

import httpx2
from soar_sdk.action_results import MakeRequestOutput
from soar_sdk.exceptions import ActionFailure
from soar_sdk.logging import getLogger
from soar_sdk.params import MakeRequestParams

from ..asset import Asset
from ..servicenow_client import ServiceNowClient

logger = getLogger()


def make_request(params: MakeRequestParams, asset: Asset) -> MakeRequestOutput:
    """
    Execute an arbitrary HTTP request against the ServiceNow instance.
    """
    logger.info("Starting Make Request")

    # resolve authentication
    verify = params.verify_ssl if params.verify_ssl is not None else True
    client = ServiceNowClient(asset, verify_ssl=verify)

    # build the full URL
    try:
        url: str | httpx2.URL = client.build_url(params.endpoint)
    except ValueError:
        raise ActionFailure("Invalid endpoint URL") from None

    try:
        auth = client.get_auth()
    except ActionFailure:
        raise
    except Exception as e:
        raise ActionFailure(
            f"Authentication configuration error ({type(e).__name__})"
        ) from None

    # HTTP header names are case-insensitive. httpx2.Headers preserves that
    # contract when user-supplied headers override the default.
    merged_headers = httpx2.Headers({"Content-Type": "application/json"})

    if params.query_parameters:
        try:
            parsed_query_params = json.loads(params.query_parameters)
        except (json.JSONDecodeError, TypeError):
            # Treat as raw query string.
            query_string = params.query_parameters.removeprefix("?")
            separator = "&" if "?" in url else "?"
            url += f"{separator}{query_string}"
        else:
            if not isinstance(parsed_query_params, dict):
                raise ActionFailure("query_parameters JSON must be an object")
            if parsed_query_params:
                try:
                    url = httpx2.URL(url).copy_merge_params(parsed_query_params)
                except (httpx2.InvalidURL, ValueError):
                    raise ActionFailure(
                        "Invalid endpoint URL or query parameters"
                    ) from None

    if params.headers:
        try:
            parsed_headers = json.loads(params.headers)
        except json.JSONDecodeError as error:
            raise ActionFailure(
                f"Invalid JSON headers at line {error.lineno}, column {error.colno}"
            ) from None
        if not isinstance(parsed_headers, dict):
            raise ActionFailure("Invalid JSON headers: expected a JSON object")
        try:
            merged_headers.update(parsed_headers)
        except (TypeError, ValueError):
            raise ActionFailure(
                "HTTP header names and values must be valid strings"
            ) from None

    json_body: dict | None = None
    raw_body: str | None = None
    if params.body:
        content_type = merged_headers.get("content-type", "").lower()
        if "json" in content_type:
            try:
                json_body = json.loads(params.body)
            except json.JSONDecodeError as error:
                raise ActionFailure(
                    f"Invalid JSON body at line {error.lineno}, column {error.colno}"
                ) from None
        else:
            raw_body = params.body

    # build and send the request
    timeout = params.timeout if params.timeout else 30
    try:
        with httpx2.Client(timeout=timeout, verify=verify) as client:
            response = client.request(
                method=params.http_method,
                url=url,
                auth=auth,
                headers=merged_headers,
                json=json_body,
                content=raw_body,
            )
    except httpx2.RequestError as e:
        raise ActionFailure(
            f"Error connecting to ServiceNow ({type(e).__name__})"
        ) from None
    except Exception as e:
        raise ActionFailure(
            f"Unexpected error during request ({type(e).__name__})"
        ) from None

    logger.info("Make Request completed with HTTP %s", response.status_code)

    return MakeRequestOutput(
        status_code=response.status_code, response_body=response.text
    )
