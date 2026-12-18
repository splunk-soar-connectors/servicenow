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

"""ServiceNow API client."""

import json
from typing import TYPE_CHECKING, Any, Optional
from urllib.parse import urlparse

from bs4 import BeautifulSoup
import httpx2
from soar_sdk.auth import BasicAuth, OAuthBearerAuth
from soar_sdk.auth.client import OAuthClientError
from soar_sdk.exceptions import ActionFailure
from soar_sdk.logging import getLogger

from .consts import (
    API_URI,
    BASIC_AUTH_TYPE,
    CLIENT_CREDENTIALS_GRANT_TYPE,
    DEFAULT_LIMIT,
    DEFAULT_OFFSET,
    DEFAULT_REQUEST_TIMEOUT,
    MAX_PAGES,
    PASSWORD_GRANT_TYPE,
    SC_CAT_ITEMS_ENDPOINT,
    TABLE_ENDPOINT,
    TicketNotFoundException,
)
from .oauth_client import (
    ServiceNowClientCredentialsAuth,
    ServiceNowOAuthClient,
    create_servicenow_oauth_client,
)
from .helpers import validate_path_segment

if TYPE_CHECKING:
    from .asset import Asset

logger = getLogger()


class ServiceNowAPIError(ActionFailure):
    """A non-success response returned by the ServiceNow API."""

    def __init__(self, status_code: int, message: str):
        self.status_code = status_code
        super().__init__(message)


class ServiceNowClient:
    """Client for ServiceNow API operations."""

    def __init__(
        self,
        asset: "Asset",
        *,
        verify_ssl: bool = True,
        timeout: float = DEFAULT_REQUEST_TIMEOUT,
    ):
        """
        Initialize ServiceNow client.
        """
        self.asset = asset
        self._base_url = self._normalize_base_url(asset.url)
        self.verify_ssl = verify_ssl
        self.timeout = timeout
        self._response_headers: dict[str, str] = {}
        self._oauth_client: Optional[ServiceNowOAuthClient] = None

    @staticmethod
    def _normalize_base_url(configured_url: str) -> str:
        """Validate and normalize the configured ServiceNow instance URL."""
        base_url = configured_url or ""
        if any(character.isspace() or ord(character) < 32 for character in base_url):
            raise ActionFailure(
                "Invalid ServiceNow URL configured. Include only the instance origin, "
                "for example https://myservicenow.enterprise.com"
            )

        try:
            parsed_url = urlparse(base_url)
            hostname = parsed_url.hostname
            _port = parsed_url.port
        except ValueError as e:
            raise ActionFailure(
                "Invalid ServiceNow URL configured. Include only the instance origin, "
                "for example https://myservicenow.enterprise.com"
            ) from e

        if (
            parsed_url.scheme not in {"http", "https"}
            or not hostname
            or parsed_url.username is not None
            or parsed_url.password is not None
            or parsed_url.path.rstrip("/")
            or parsed_url.params
            or parsed_url.query
            or parsed_url.fragment
        ):
            raise ActionFailure(
                "Invalid ServiceNow URL configured. Include only the instance origin, "
                "for example https://myservicenow.enterprise.com"
            )
        return base_url.rstrip("/")

    def build_url(self, endpoint: str) -> str:
        """Build an absolute ServiceNow URL from an endpoint path."""
        parsed_endpoint = urlparse(endpoint)
        if parsed_endpoint.scheme or parsed_endpoint.netloc:
            raise ActionFailure(
                "Invalid endpoint. Provide only the path after the configured "
                "ServiceNow URL, for example '/api/now/table/incident'."
            )
        if not endpoint.startswith("/"):
            endpoint = f"/{endpoint}"
        return f"{self._base_url}{endpoint}"

    def _get_oauth_client(self) -> ServiceNowOAuthClient:
        if self._oauth_client is None:
            oauth_grant_type = getattr(
                self.asset, "oauth_grant_type", PASSWORD_GRANT_TYPE
            )
            if oauth_grant_type in (None, PASSWORD_GRANT_TYPE) and (
                urlparse(self._base_url).scheme != "https" or not self.verify_ssl
            ):
                raise ActionFailure(
                    "ServiceNow password grant requires an HTTPS URL with "
                    "certificate verification enabled."
                )
            self._oauth_client = create_servicenow_oauth_client(
                base_url=self._base_url,
                client_id=self.asset.client_id,
                client_secret=self.asset.client_secret,
                auth_state=self.asset.auth_state,
                username=self.asset.username or None,
                password=self.asset.password or None,
                grant_type=oauth_grant_type,
                verify_ssl=self.verify_ssl,
                timeout=self.timeout,
            )
        return self._oauth_client

    def force_new_oauth_token(self) -> None:
        """Fetch a fresh OAuth token while preserving refresh-token fallback."""
        self._get_oauth_client().force_new_token()

    def get_auth(self) -> httpx2.Auth:
        """Return an httpx2.Auth object for the configured credential type."""
        client_id = self.asset.client_id
        client_secret = self.asset.client_secret
        username = self.asset.username
        password = self.asset.password
        auth_type = getattr(self.asset, "oauth_grant_type", PASSWORD_GRANT_TYPE)

        if auth_type == BASIC_AUTH_TYPE:
            if username and password:
                logger.info("Using Basic Auth authentication")
                return BasicAuth(username, password)
            raise ActionFailure(
                "Basic Auth requires username and password. Provide both values or "
                "select an OAuth authentication type."
            )

        if auth_type == CLIENT_CREDENTIALS_GRANT_TYPE:
            if not client_id or not client_secret:
                raise ActionFailure(
                    "Client credentials authentication requires both client_id and "
                    "client_secret."
                )
            logger.info("Using OAuth authentication")
            return ServiceNowClientCredentialsAuth(self._get_oauth_client())

        if client_id or client_secret:
            if not client_id:
                raise ActionFailure(
                    "OAuth configuration is incomplete: client_id is required when "
                    "client_secret is configured. To use Basic Auth, select basic_auth "
                    "as the authentication type."
                )
            if not client_secret:
                raise ActionFailure(
                    "OAuth configuration is incomplete: client_secret is required when "
                    "client_id is configured. To use Basic Auth, select basic_auth as "
                    "the authentication type."
                )
            logger.info("Using OAuth authentication")
            return OAuthBearerAuth(self._get_oauth_client(), auto_refresh=True)

        # Preserve legacy assets that default to password but only have
        # username/password configured for Basic Auth.
        if auth_type == PASSWORD_GRANT_TYPE and username and password:
            logger.info("Using Basic Auth authentication")
            return BasicAuth(username, password)

        raise ActionFailure(
            "Authentication credentials required. Provide either: "
            "(1) client_id and client_secret for OAuth, or "
            "(2) username and password for Basic Auth"
        )

    def _process_empty_response(
        self, response: httpx2.Response, table_location_prefix: str
    ) -> dict:
        """Convert a successful empty table response into the legacy result shape."""
        location = response.headers.get("Location")
        if not location:
            return {}

        expected_location = urlparse(table_location_prefix)
        actual_location = urlparse(location)
        expected_path = expected_location.path.rstrip("/")
        actual_path = actual_location.path.rstrip("/")

        if (
            actual_location.scheme != expected_location.scheme
            or actual_location.netloc != expected_location.netloc
            or not actual_path.startswith(f"{expected_path}/")
        ):
            return {}

        sys_id = actual_path.rsplit("/", 1)[-1]
        if not sys_id:
            return {}

        return {"result": {"sys_id": sys_id}}

    def _process_response(
        self, response: httpx2.Response, *, table_location_prefix: str
    ) -> dict:
        """
        Process HTTP response from ServiceNow API
        """
        # Try to parse response as JSON
        try:
            response_json = response.json()
        except json.JSONDecodeError as e:
            # Reject non-success statuses, including unfollowed redirects.
            if not response.is_success:
                # Extract a clean error message from HTML or text response
                error_message = self._extract_error_from_response(response)
                raise ServiceNowAPIError(
                    response.status_code,
                    f"ServiceNow API request failed (HTTP {response.status_code}): {error_message}",
                ) from e
            # Preserve legacy handling for successful empty table responses. The
            # Table API may suppress the response body while returning the new
            # record URL in the Location header.
            if 200 <= response.status_code < 205:
                return self._process_empty_response(response, table_location_prefix)

            # Non-error non-JSON response
            return {}

        # Reject non-success statuses even when the body contains valid JSON.
        if not response.is_success:
            error_msg = self._extract_error_from_json(response_json)
            raise ServiceNowAPIError(
                response.status_code,
                f"ServiceNow API error (HTTP {response.status_code}): {error_msg}",
            )

        return response_json

    def _extract_error_from_json(self, response_json: Any) -> str:
        """
        Extract error message from ServiceNow JSON error response
        """
        if not isinstance(response_json, dict):
            error_str = str(response_json)
            return error_str[:200] + "..." if len(error_str) > 200 else error_str

        # Standard ServiceNow REST API error format
        error = response_json.get("error", {})
        if isinstance(error, dict):
            message = error.get("message", "")
            detail = error.get("detail", "")
            if message:
                return f"{message}{f': {detail}' if detail else ''}"
        elif isinstance(error, str):
            detail = response_json.get("error_description", "")
            return f"{error}{f': {detail}' if detail else ''}"

        # Fallback: return whole response (truncated)
        error_str = str(response_json)
        return error_str[:200] + "..." if len(error_str) > 200 else error_str

    def _extract_error_from_response(self, response: httpx2.Response) -> str:
        """
        Extract user-friendly error message from non-JSON response (HTML, text, etc.)
        """
        content = response.text
        if not content:
            return "Unknown error (empty response)"

        if "<html" in content.lower() or "<body" in content.lower():
            soup = BeautifulSoup(content, "html.parser")
            for element in soup(["script", "style", "footer", "nav"]):
                element.extract()
            content = soup.get_text(" ")

        content = " ".join(content.split())

        if not content:
            return "Unknown error (empty response)"

        return content[:500] + "..." if len(content) > 500 else content

    def make_rest_call(
        self,
        endpoint: str,
        params: Optional[dict] = None,
        data: Optional[dict] = None,
        method: str = "get",
        api_uri: Optional[str] = None,
    ) -> dict:
        """Make a REST API call to ServiceNow."""
        if params is None:
            params = {}
        if api_uri is None:
            api_uri = API_URI

        # HTTPX's params argument replaces the URL query, so merge it explicitly.
        url = httpx2.URL(self.build_url(f"{api_uri}{endpoint}")).copy_merge_params(
            params
        )

        try:
            with httpx2.Client(auth=self.get_auth(), timeout=self.timeout) as client:
                response = client.request(
                    method=method.upper(),
                    url=url,
                    json=data,
                    headers={"Content-Type": "application/json"},
                )
            self._response_headers = dict(response.headers)
        except ActionFailure:
            raise
        except httpx2.RequestError as e:
            raise ActionFailure(f"Error connecting to server: {e}") from e
        except OAuthClientError as e:
            raise ActionFailure(f"ServiceNow authentication failed: {e}") from e

        return self._process_response(
            response,
            table_location_prefix=self.build_url(f"{api_uri}/table"),
        )

    def get_sys_id_from_ticket_number(
        self,
        table_name: str,
        ticket_number: str,
    ) -> str:
        """
        Convert ticket number to sys_id by querying ServiceNow
        """
        table_name = validate_path_segment("table", table_name)
        ticket_number = validate_path_segment("ticket_number", ticket_number)
        params = {"sysparm_query": f"number={ticket_number}"}
        endpoint = TABLE_ENDPOINT.format(table_name)

        response = self.make_rest_call(endpoint, params=params)

        # Check if result exists - this is the "ticket not found" case
        if not response.get("result"):
            raise TicketNotFoundException(
                f"Ticket not found with number: {ticket_number}"
            )

        # Get sys_id from first result
        results = response.get("result", [])
        if not results or not isinstance(results, list) or len(results) == 0:
            raise TicketNotFoundException(
                f"Ticket not found with number: {ticket_number}"
            )

        ticket = results[0]
        if ticket.get("number") != ticket_number:
            raise TicketNotFoundException(
                "ServiceNow returned a different ticket than the requested ticket number"
            )

        sys_id = ticket.get("sys_id")
        if not sys_id:
            raise TicketNotFoundException(
                f"Unable to fetch ticket SYS ID for number: {ticket_number}"
            )
        sys_id = validate_path_segment("sys_id", sys_id)

        logger.info(f"Converted ticket number {ticket_number} to sys_id: {sys_id}")
        return sys_id

    def paginator(
        self, endpoint: str, payload: Optional[dict] = None, limit: Optional[int] = None
    ) -> list[dict]:
        """
        Paginate through ServiceNow API results
        """
        items_list = []
        if payload is None:
            payload = {}

        payload["sysparm_offset"] = DEFAULT_OFFSET
        payload["sysparm_limit"] = min(limit, DEFAULT_LIMIT) if limit else DEFAULT_LIMIT
        total_item_count = 0
        page_count = 0

        while True:
            response = self.make_rest_call(endpoint, params=payload)
            page_count += 1

            total_count_header = self._response_headers.get(
                "X-Total-Count"
            ) or self._response_headers.get("x-total-count")
            if total_count_header is not None:
                try:
                    total_item_count = int(total_count_header)
                except (TypeError, ValueError):
                    logger.warning(
                        "Ignoring invalid ServiceNow X-Total-Count header: "
                        f"{total_count_header}"
                    )

            result = response.get("result")
            if result:
                items_list.extend(result if isinstance(result, list) else [result])

            if limit and len(items_list) >= limit:
                return items_list[:limit]

            # ACL filtering can leave a page empty even when later records remain.
            if not result and total_item_count <= (
                payload["sysparm_offset"] + payload["sysparm_limit"]
            ):
                return items_list

            if (
                payload["sysparm_offset"] + payload["sysparm_limit"] >= total_item_count
                and total_item_count > 0
            ):
                return items_list

            if page_count >= MAX_PAGES:
                logger.warning(f"Reached the maximum of {MAX_PAGES} ServiceNow pages")
                return items_list

            payload["sysparm_offset"] += payload["sysparm_limit"]

            if limit:
                remaining = limit - len(items_list)
                if remaining <= 0:
                    return items_list
                payload["sysparm_limit"] = min(remaining, DEFAULT_LIMIT)

    def fetch_catalog_items(
        self,
        catalog_sys_id: Optional[str] = None,
        category_sys_id: Optional[str] = None,
        search_text: Optional[str] = None,
        limit: Optional[int] = None,
        split_catalogs: bool = True,
    ) -> list[dict]:
        """
        Fetch catalog items/services with optional filters
        """
        # Build query parameters based on filters
        payload = {}
        query_parts = []

        # Add catalog filter if provided
        if catalog_sys_id:
            query_parts.append(f"sc_catalogsLIKE{catalog_sys_id}")

        # Add category filter if provided
        if category_sys_id:
            query_parts.append(f"category={category_sys_id}")

        # Add search text filter if provided
        if search_text:
            # Search across multiple fields with OR logic
            search_query = (
                f"nameLIKE{search_text}^OR"
                f"descriptionLIKE{search_text}^OR"
                f"sys_nameLIKE{search_text}^OR"
                f"short_descriptionLIKE{search_text}"
            )
            query_parts.append(search_query)

        # Combine all query parts with ^ (AND operator)
        if query_parts:
            payload["sysparm_query"] = "^".join(query_parts)

        # Use paginator to fetch services
        services = self.paginator(SC_CAT_ITEMS_ENDPOINT, payload=payload, limit=limit)

        if split_catalogs:
            # Process services: split sc_catalogs field if present
            for service in services:
                sc_catalogs = service.get("sc_catalogs")
                if sc_catalogs:
                    # Split comma-separated catalogs
                    service["catalogs"] = sc_catalogs.split(",")
                else:
                    service["catalogs"] = sc_catalogs

        return services

    def upload_attachment(
        self,
        table: str,
        ticket_id: str,
        filename: str,
        file_content: bytes,
        mime_type: Optional[str],
    ) -> tuple[bool, dict | None, str | None]:
        """
        Upload a file attachment to ServiceNow
        """
        content_type = mime_type if mime_type else "application/octet-stream"

        endpoint = "/attachment/file"
        params = {"table_name": table, "table_sys_id": ticket_id, "file_name": filename}

        try:
            url = self.build_url(f"{API_URI}{endpoint}")

            with httpx2.Client(auth=self.get_auth(), timeout=self.timeout) as client:
                response = client.post(
                    url,
                    headers={"Content-Type": content_type},
                    params=params,
                    content=file_content,
                )

            # Process response
            if response.status_code >= 400:
                try:
                    error_message = self._extract_error_from_json(response.json())
                except json.JSONDecodeError:
                    error_message = self._extract_error_from_response(response)

                error_message = (
                    f"Failed to upload attachment: HTTP {response.status_code}: "
                    f"{error_message}"
                )
                logger.error(error_message)
                return False, None, error_message

            try:
                response_json = response.json()
                return True, response_json.get("result", {}), None
            except json.JSONDecodeError as e:
                error_message = f"Failed to parse attachment upload response: {e}"
                logger.error(error_message)
                return False, None, error_message

        except OAuthClientError as e:
            error_message = f"ServiceNow authentication failed: {e}"
            logger.error(error_message)
            return False, None, error_message
        except httpx2.RequestError as e:
            error_message = f"Error uploading attachment: {e}"
            logger.error(error_message)
            return False, None, error_message
