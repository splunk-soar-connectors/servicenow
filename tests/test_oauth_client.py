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

from __future__ import annotations

import sys
from pathlib import Path
from types import SimpleNamespace
from urllib.parse import parse_qs

import httpx2
import pytest
from soar_sdk.asset_state import AssetState
from soar_sdk.auth import BasicAuth, OAuthBearerAuth, OAuthGrantType
from soar_sdk.auth.client import OAuthClientError
from soar_sdk.auth.models import OAuthConfig
from soar_sdk.exceptions import ActionFailure

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.consts import (
    BASIC_AUTH_TYPE,
    CLIENT_CREDENTIALS_GRANT_TYPE,
    OAUTH_GRANT_TYPE_STATE_KEY,
    PASSWORD_GRANT_TYPE,
)
from src.oauth_client import (
    ServiceNowOAuthClient,
    encryption_helper,
)
from src.servicenow_client import ServiceNowAPIError, ServiceNowClient


@pytest.mark.parametrize("grant_type", [None, PASSWORD_GRANT_TYPE])
def test_password_modes_preserve_basic_auth_fallback(grant_type):
    asset = SimpleNamespace(
        url="https://example.service-now.com",
        username="user",
        password="pass",  # pragma: allowlist secret
        client_id=None,
        client_secret=None,
    )
    if grant_type is not None:
        asset.oauth_grant_type = grant_type
    auth = ServiceNowClient(asset).get_auth()
    assert isinstance(auth, BasicAuth)

    def handler(request):
        assert request.headers["Authorization"] == "Basic dXNlcjpwYXNz"
        return httpx2.Response(200, json={"result": []})

    with httpx2.Client(auth=auth, transport=httpx2.MockTransport(handler)) as client:
        assert client.get(f"{asset.url}/api/now/table/incident").status_code == 200


@pytest.mark.parametrize("grant_type", [None, PASSWORD_GRANT_TYPE])
def test_password_modes_keep_oauth_when_client_credentials_present(grant_type):
    asset = SimpleNamespace(
        url="https://example.service-now.com",
        username="user",
        password="pass",  # pragma: allowlist secret
        client_id="client-id",
        client_secret="client-secret",  # pragma: allowlist secret
        auth_state=FakeAuthState(),
    )
    if grant_type is not None:
        asset.oauth_grant_type = grant_type
    client = ServiceNowClient(asset)
    oauth_client = client._get_oauth_client()
    assert oauth_client.config.grant_type == OAuthGrantType.PASSWORD
    assert oauth_client.config.token_endpoint_auth_method == "client_secret_post"
    assert isinstance(client.get_auth(), OAuthBearerAuth)


class FakeBackend:
    def __init__(self, state=None):
        self.state = state or {}
        self.writes = 0

    def load_state(self):
        return self.state.copy()

    def save_state(self, state):
        self.writes += 1
        self.state = state


class FakeAuthState:
    asset_id = "asset-1"

    def __init__(self, state=None):
        self.state = state or {}
        self.backend = FakeBackend()

    def get_all(self, force_reload=False):
        return self.state

    def put_all(self, state):
        self.state = state


def make_config(grant_type=OAuthGrantType.PASSWORD):
    return OAuthConfig(
        client_id="client-id",
        client_secret="client-secret",  # pragma: allowlist secret
        token_endpoint="https://example.service-now.com/oauth_token.do",
        grant_type=grant_type,
        token_endpoint_auth_method="client_secret_post",
    )


def make_http_client(requests, access_token, refresh_token=None):
    def handler(request):
        requests.append(parse_qs(request.content.decode()))
        response_json = {
            "access_token": access_token,
            "token_type": "Bearer",
            "expires_in": 3600,
        }
        if refresh_token:
            response_json["refresh_token"] = refresh_token
        return httpx2.Response(
            200,
            json=response_json,
        )

    return httpx2.Client(transport=httpx2.MockTransport(handler))


def test_client_credentials_fetches_token_without_username_or_password():
    requests = []
    auth_state = FakeAuthState()
    client = ServiceNowOAuthClient(
        config=make_config(OAuthGrantType.CLIENT_CREDENTIALS),
        auth_state=auth_state,
        http_client=make_http_client(requests, "client-token"),
    )

    token = client.get_valid_token()

    assert token.access_token == "client-token"
    assert requests == [
        {
            "grant_type": [CLIENT_CREDENTIALS_GRANT_TYPE],
            "client_id": ["client-id"],
            "client_secret": ["client-secret"],
        }
    ]
    assert auth_state.state[OAUTH_GRANT_TYPE_STATE_KEY] == CLIENT_CREDENTIALS_GRANT_TYPE


@pytest.mark.parametrize(
    ("upload", "first_status", "first_error", "retry_status"),
    [
        (False, 401, {"error": "invalid_token"}, 200),
        (True, 401, {"error": "invalid_token"}, 201),
        (False, 401, {"error": "invalid_token"}, 401),
        (False, 401, {"error": "unauthorized"}, None),
        (False, 401, ["invalid_token"], None),
        (False, 403, {"error": "invalid_token"}, None),
    ],
)
def test_client_credentials_invalid_token_retry(
    monkeypatch, upload, first_status, first_error, retry_status
):
    config = make_config(OAuthGrantType.CLIENT_CREDENTIALS)
    auth_state = FakeAuthState()
    asset = SimpleNamespace(
        url="https://example.service-now.com",
        username=None,
        password=None,
        client_id=config.client_id,
        client_secret=config.client_secret,
        oauth_grant_type=CLIENT_CREDENTIALS_GRANT_TYPE,
    )
    token_requests = []
    api_requests = []
    tokens = iter(("first-access", "fresh-access"))

    def respond(request):
        if request.url.path == "/oauth_token.do":
            token_requests.append(parse_qs(request.content.decode()))
            return httpx2.Response(
                200, json={"access_token": next(tokens), "expires_in": 3600}
            )

        api_requests.append(
            (
                request.headers["Authorization"],
                request.method,
                request.url,
                request.headers["Content-Type"],
                request.content,
            )
        )
        if len(api_requests) == 1:
            return httpx2.Response(first_status, json=first_error)
        if retry_status == 401:
            return httpx2.Response(401, json={"error": "invalid_token"})
        return httpx2.Response(retry_status, json={"result": {"sys_id": "test-id"}})

    transport = httpx2.MockTransport(respond)
    http_client = httpx2.Client
    client = ServiceNowClient(asset)
    with http_client(transport=transport) as token_client:
        client._oauth_client = ServiceNowOAuthClient(
            config, auth_state, http_client=token_client
        )
        monkeypatch.setattr(
            "src.servicenow_client.httpx2.Client",
            lambda **kwargs: http_client(transport=transport, **kwargs),
        )
        if upload:
            success, result, error = client.upload_attachment(
                "incident", "test-id", "notes.txt", b"test attachment", "text/plain"
            )
            assert (success, result, error) == (True, {"sys_id": "test-id"}, None)
            assert api_requests[0][3:] == ("text/plain", b"test attachment")
        elif retry_status == 200:
            assert client.make_rest_call(
                "/table/incident", params={"sysparm_limit": 1}
            ) == {"result": {"sys_id": "test-id"}}
        else:
            with pytest.raises(ServiceNowAPIError) as exc:
                client.make_rest_call("/table/incident")
            assert exc.value.status_code == first_status

    assert [form["grant_type"] for form in token_requests] == [
        [CLIENT_CREDENTIALS_GRANT_TYPE]
    ] * len(token_requests)
    assert all("refresh_token" not in form for form in token_requests)
    assert api_requests[0][0] == "Bearer first-access"
    if retry_status is None:
        assert len(token_requests) == len(api_requests) == 1
    else:
        assert len(token_requests) == len(api_requests) == 2
        assert api_requests[1][0] == "Bearer fresh-access"
        assert api_requests[1][1:] == api_requests[0][1:]
        assert auth_state.state["oauth"]["token"]["access_token"] == "fresh-access"


def test_client_credentials_does_not_use_refresh_token_flow():
    requests = []
    auth_state = FakeAuthState(
        {
            "oauth": {
                "token": {
                    "access_token": "expired-token",
                    "token_type": "Bearer",
                    "expires_at": 1,
                    "refresh_token": "old-refresh-token",
                },
                "client_id": "client-id",
            },
            OAUTH_GRANT_TYPE_STATE_KEY: CLIENT_CREDENTIALS_GRANT_TYPE,
        }
    )
    client = ServiceNowOAuthClient(
        config=make_config(OAuthGrantType.CLIENT_CREDENTIALS),
        auth_state=auth_state,
        http_client=make_http_client(requests, "new-client-token"),
    )

    token = client.get_valid_token()

    assert token.access_token == "new-client-token"
    assert requests[0]["grant_type"] == [CLIENT_CREDENTIALS_GRANT_TYPE]
    assert "refresh_token" not in requests[0]


def test_password_grant_auth_type_fetches_oauth_password_grant():
    requests = []
    auth_state = FakeAuthState()
    client = ServiceNowOAuthClient(
        config=make_config(),
        auth_state=auth_state,
        username="service-user",
        password="service-password",  # pragma: allowlist secret
        http_client=make_http_client(
            requests, "password-token", refresh_token="password-refresh-token"
        ),
    )

    token = client.get_valid_token()

    assert token.access_token == "password-token"
    assert token.refresh_token == "password-refresh-token"
    assert requests == [
        {
            "grant_type": [PASSWORD_GRANT_TYPE],
            "client_id": ["client-id"],
            "username": ["service-user"],
            "password": ["service-password"],
            "client_secret": ["client-secret"],
        }
    ]
    assert (
        auth_state.state["oauth_password"]["token"]["access_token"] == "password-token"
    )
    assert "oauth" not in auth_state.state


def test_password_grant_requires_refresh_token():
    requests = []
    auth_state = FakeAuthState()
    client = ServiceNowOAuthClient(
        config=make_config(),
        auth_state=auth_state,
        username="service-user",
        password="service-password",  # pragma: allowlist secret
        http_client=make_http_client(requests, "password-token"),
    )

    with pytest.raises(OAuthClientError, match="missing a refresh token"):
        client.get_valid_token()

    assert auth_state.state == {}


def test_password_mode_reuses_stored_password_token():
    requests = []
    auth_state = FakeAuthState(
        {
            "oauth_password": {
                "token": {
                    "access_token": "old-password-token",
                    "token_type": "Bearer",
                    "expires_at": 9999999999,
                },
                "client_id": "client-id",
                "token_endpoint": make_config().token_endpoint,
            },
        }
    )
    client = ServiceNowOAuthClient(
        config=make_config(),
        auth_state=auth_state,
        username="service-user",
        password="service-password",  # pragma: allowlist secret
        http_client=make_http_client(
            requests, "password-token", refresh_token="password-refresh-token"
        ),
    )

    token = client.get_valid_token()

    assert token.access_token == "old-password-token"
    assert requests == []


def test_grant_type_change_discards_stored_password_token():
    requests = []
    auth_state = FakeAuthState(
        {
            "oauth": {
                "token": {
                    "access_token": "old-password-token",
                    "token_type": "Bearer",
                    "expires_at": 9999999999,
                },
                "client_id": "client-id",
            },
            OAUTH_GRANT_TYPE_STATE_KEY: PASSWORD_GRANT_TYPE,
        }
    )
    client = ServiceNowOAuthClient(
        config=make_config(OAuthGrantType.CLIENT_CREDENTIALS),
        auth_state=auth_state,
        http_client=make_http_client(requests, "client-token"),
    )

    token = client.get_valid_token()

    assert token.access_token == "client-token"
    assert requests[0]["grant_type"] == [CLIENT_CREDENTIALS_GRANT_TYPE]
    assert auth_state.state[OAUTH_GRANT_TYPE_STATE_KEY] == CLIENT_CREDENTIALS_GRANT_TYPE


@pytest.fixture
def legacy_oauth_state():
    return {
        "app_version": "2.7.0",
        "oauth_grant_type": PASSWORD_GRANT_TYPE,
        "oauth_client_id": "client-id",
        "oauth_token": {
            "access_token": "legacy-access",
            "refresh_token": "legacy-refresh",
        },
        "last_time": "2026-01-02 03:04:05",
    }


@pytest.fixture
def migration_test(monkeypatch, legacy_oauth_state):
    backend = FakeBackend(legacy_oauth_state)
    auth_state = AssetState(backend, "auth", "asset-1", encrypted=False)
    asset = SimpleNamespace(
        auth_state=auth_state,
        url="https://example.service-now.com",
        client_id="client-id",
        client_secret="client-secret",  # pragma: allowlist secret
        username=None,
        password=None,
        oauth_grant_type=PASSWORD_GRANT_TYPE,
    )
    requests = []
    client_class = httpx2.Client

    def handler(request):
        requests.append(request)
        if request.url.path != "/oauth_token.do":
            return httpx2.Response(200, json={"result": []})

        # The old token must stay outside SDK auth state until ServiceNow
        # has accepted the request and issued a replacement.
        assert backend.writes == 0
        return httpx2.Response(
            200,
            json={
                "access_token": "new-access",
                "refresh_token": "new-refresh",
                "token_type": "Bearer",
                "expires_in": 3600,
            },
        )

    def mock_client(**kwargs):
        return client_class(transport=httpx2.MockTransport(handler), **kwargs)

    monkeypatch.setattr(httpx2, "Client", mock_client)
    return asset, backend, requests


@pytest.mark.parametrize("force_new", [False, True])
def test_matching_legacy_password_token_is_refreshed_once(
    monkeypatch, legacy_oauth_state, migration_test, force_new
):
    asset, backend, requests = migration_test
    legacy_oauth_state["is_encrypted"] = True
    legacy_oauth_state["oauth_token"]["refresh_token"] = "encrypted-fixture"

    def decrypt(value, asset_id):
        assert (value, asset_id) == ("encrypted-fixture", "asset-1")
        return "legacy-refresh"

    monkeypatch.setattr(encryption_helper, "decrypt", decrypt)
    client = ServiceNowClient(asset)
    if force_new:
        client.force_new_oauth_token()
    client.make_rest_call("/table/incident")
    ServiceNowClient(asset).make_rest_call("/table/incident")

    token_request, *resource_requests = requests
    form = parse_qs(token_request.content.decode())
    assert form["grant_type"] == ["refresh_token"]
    assert form["client_id"] == [asset.client_id]
    assert form["refresh_token"] == ["legacy-refresh"]
    assert [request.headers["Authorization"] for request in resource_requests] == [
        "Bearer new-access",
        "Bearer new-access",
    ]
    assert backend.writes == 1
    stored = asset.auth_state.get_all()
    assert stored["oauth_password"]["client_id"] == asset.client_id
    assert stored["oauth_password"]["token_endpoint"] == f"{asset.url}/oauth_token.do"
    assert stored["oauth_password"]["token"]["access_token"] == "new-access"
    assert "oauth" not in stored
    assert backend.state["last_time"] == legacy_oauth_state["last_time"]
    assert backend.state["oauth_token"]["access_token"] == "legacy-access"


@pytest.mark.parametrize(
    ("stored_grant", "stored_client_id"),
    [
        (CLIENT_CREDENTIALS_GRANT_TYPE, "client-id"),
        (PASSWORD_GRANT_TYPE, "old-client"),
        (PASSWORD_GRANT_TYPE, None),
        (None, "client-id"),
    ],
)
def test_mismatched_or_partially_tagged_legacy_token_is_ignored(
    legacy_oauth_state, migration_test, stored_grant, stored_client_id
):
    asset, _, requests = migration_test
    for key, value in (
        ("oauth_grant_type", stored_grant),
        ("oauth_client_id", stored_client_id),
    ):
        if value is None:
            legacy_oauth_state.pop(key)
        else:
            legacy_oauth_state[key] = value
    asset.username = "service-user"
    asset.password = "service-password"  # pragma: allowlist secret

    ServiceNowClient(asset).make_rest_call("/table/incident")

    token_request, resource_request = requests
    form = parse_qs(token_request.content.decode())
    assert form["grant_type"] == [PASSWORD_GRANT_TYPE]
    assert "refresh_token" not in form
    assert resource_request.headers["Authorization"] == "Bearer new-access"


@pytest.mark.parametrize("version", ["2.6.11", "2.7.0", "unknown", None])
def test_untagged_password_token_uses_refresh_with_configured_client(
    legacy_oauth_state, migration_test, version
):
    asset, _, requests = migration_test
    if version is None:
        legacy_oauth_state.pop("app_version")
    else:
        legacy_oauth_state["app_version"] = version
    legacy_oauth_state.pop("oauth_grant_type")
    legacy_oauth_state.pop("oauth_client_id")

    ServiceNowClient(asset).make_rest_call("/table/incident")

    token_request, resource_request = requests
    form = parse_qs(token_request.content.decode())
    assert form["grant_type"] == ["refresh_token"]
    assert form["client_id"] == [asset.client_id]
    assert form["refresh_token"] == ["legacy-refresh"]
    assert resource_request.headers["Authorization"] == "Bearer new-access"


def test_rejected_untagged_refresh_token_never_enters_sdk_state(legacy_oauth_state):
    legacy_oauth_state.pop("app_version")
    legacy_oauth_state.pop("oauth_grant_type")
    legacy_oauth_state.pop("oauth_client_id")
    backend = FakeBackend(legacy_oauth_state)
    auth_state = AssetState(backend, "auth", "asset-1", encrypted=False)
    requests = []

    def reject_refresh(request):
        requests.append(request)
        return httpx2.Response(400, json={"error": "invalid_grant"})

    with httpx2.Client(transport=httpx2.MockTransport(reject_refresh)) as http_client:
        client = ServiceNowOAuthClient(
            config=make_config(), auth_state=auth_state, http_client=http_client
        )
        with pytest.raises(OAuthClientError, match="no valid refresh token"):
            client.get_valid_token()

    (token_request,) = requests
    assert parse_qs(token_request.content.decode())["grant_type"] == ["refresh_token"]
    assert auth_state.get_all() == {}
    assert backend.writes == 0


def test_basic_auth_leaves_flat_oauth_state_alone(migration_test):
    asset, backend, requests = migration_test
    asset.oauth_grant_type = BASIC_AUTH_TYPE
    asset.username = "user"
    asset.password = "pass"  # pragma: allowlist secret

    ServiceNowClient(asset).make_rest_call("/table/incident")

    (resource_request,) = requests
    assert resource_request.url.path == "/api/now/table/incident"
    assert resource_request.headers["Authorization"] == "Basic dXNlcjpwYXNz"
    assert backend.writes == 0


def test_client_credentials_uses_fresh_token_after_upgrade(
    legacy_oauth_state, migration_test
):
    asset, _, requests = migration_test
    asset.oauth_grant_type = CLIENT_CREDENTIALS_GRANT_TYPE
    legacy_oauth_state["oauth_grant_type"] = CLIENT_CREDENTIALS_GRANT_TYPE

    ServiceNowClient(asset).make_rest_call("/table/incident")

    token_request, resource_request = requests
    form = parse_qs(token_request.content.decode())
    assert form["grant_type"] == [CLIENT_CREDENTIALS_GRANT_TYPE]
    assert "refresh_token" not in form
    assert resource_request.headers["Authorization"] == "Bearer new-access"


def test_old_sdk_password_token_is_refreshed_before_migration(migration_test):
    asset, backend, requests = migration_test
    backend.state["auth"] = {
        "oauth": {
            "token": {
                "access_token": "sdk-access",
                "refresh_token": "sdk-refresh",
                "token_type": "Bearer",
                "expires_at": 9999999999,
            },
            "client_id": asset.client_id,
        },
        OAUTH_GRANT_TYPE_STATE_KEY: PASSWORD_GRANT_TYPE,
    }

    ServiceNowClient(asset).make_rest_call("/table/incident")

    token_request, resource_request = requests
    form = parse_qs(token_request.content.decode())
    assert form["grant_type"] == ["refresh_token"]
    assert form["refresh_token"] == ["sdk-refresh"]
    assert resource_request.url.path == "/api/now/table/incident"
    assert resource_request.headers["Authorization"] == "Bearer new-access"
    assert backend.writes == 1
    stored = asset.auth_state.get_all()
    assert stored["oauth_password"]["token"]["access_token"] == "new-access"
    assert stored["oauth_password"]["token_endpoint"] == f"{asset.url}/oauth_token.do"


@pytest.mark.parametrize(("scheme", "verify_ssl"), [("http", True), ("https", False)])
def test_password_grant_requires_verified_https(migration_test, scheme, verify_ssl):
    asset, _, requests = migration_test
    asset.url = f"{scheme}://example.service-now.com"
    client = ServiceNowClient(asset, verify_ssl=verify_ssl)

    with pytest.raises(ActionFailure, match="certificate verification enabled"):
        client.make_rest_call("/table/incident")

    assert requests == []


def test_password_grant_retries_after_a_rejected_refresh():
    config = make_config()
    auth_state = FakeAuthState(
        {
            "oauth_password": {
                "token": {
                    "access_token": "revoked-access",
                    "refresh_token": "revoked-refresh",
                    "expires_at": 9999999999,
                },
                "client_id": config.client_id,
                "token_endpoint": config.token_endpoint,
            },
        }
    )
    requests = []

    def respond(request):
        if request.url.path == "/oauth_token.do":
            assert "Authorization" not in request.headers
            form = parse_qs(request.content.decode())
            requests.append(form["grant_type"][0])
            if form["grant_type"] == ["refresh_token"]:
                assert form["refresh_token"] == ["revoked-refresh"]
                return httpx2.Response(400, json={"error": "invalid_grant"})
            assert form["username"] == ["service-user"]
            assert form["password"] == ["service-password"]
            return httpx2.Response(
                200,
                json={
                    "access_token": "new-access",
                    "refresh_token": "new-refresh",
                    "expires_in": 3600,
                },
            )

        authorization = request.headers["Authorization"]
        requests.append(authorization)
        return httpx2.Response(200 if authorization == "Bearer new-access" else 401)

    transport = httpx2.MockTransport(respond)
    with httpx2.Client(transport=transport) as token_client:
        oauth = ServiceNowOAuthClient(
            config,
            auth_state,
            username="service-user",
            password="service-password",  # pragma: allowlist secret
            http_client=token_client,
        )
        with httpx2.Client(transport=transport, auth=OAuthBearerAuth(oauth)) as client:
            assert (
                client.get(
                    "https://example.service-now.com/api/now/table/incident"
                ).status_code
                == 200
            )

    assert requests == [
        "Bearer revoked-access",
        "refresh_token",
        PASSWORD_GRANT_TYPE,
        "Bearer new-access",
    ]
    assert auth_state.state["oauth_password"]["token"]["refresh_token"] == "new-refresh"
