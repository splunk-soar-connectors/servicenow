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

import json
from collections.abc import Generator
from typing import TYPE_CHECKING

import httpx2

from soar_sdk.auth import OAuthGrantType
from soar_sdk.auth.client import (
    SOARAssetOAuthClient,
    OAuthClientError,
    ConfigurationChangedError,
    TokenExpiredError,
    AuthorizationRequiredError,
    TokenRefreshError,
)
from soar_sdk.auth.models import OAuthConfig, OAuthState, OAuthToken
from soar_sdk.logging import getLogger
from soar_sdk.shims.phantom.encryption_helper import encryption_helper

from .consts import (
    CLIENT_CREDENTIALS_GRANT_TYPE,
    DEFAULT_REQUEST_TIMEOUT,
    OAUTH_GRANT_TYPE_STATE_KEY,
    PASSWORD_GRANT_TYPE,
    VALID_GRANT_TYPES,
)

if TYPE_CHECKING:
    from soar_sdk.asset_state import AssetState

logger = getLogger()

LEGACY_CLIENT_ID_STATE_KEY = "oauth_client_id"
SDK_PASSWORD_STATE_KEY = "oauth_password"  # noqa: S105  # pragma: allowlist secret


class ServiceNowClientCredentialsAuth(httpx2.Auth):
    """Replace a rejected client-credentials token and retry once."""

    requires_request_body = True
    requires_response_body = True

    def __init__(self, oauth_client: ServiceNowOAuthClient) -> None:
        self._oauth_client = oauth_client

    def auth_flow(
        self, request: httpx2.Request
    ) -> Generator[httpx2.Request, httpx2.Response, None]:
        token = self._oauth_client.get_valid_token()
        request.headers["Authorization"] = f"Bearer {token.access_token}"
        response = yield request
        if response.status_code != 401:
            return

        try:
            error = response.json()
        except json.JSONDecodeError:
            return
        if isinstance(error, dict) and error.get("error") == "invalid_token":
            token = self._oauth_client.force_new_token()
            request.headers["Authorization"] = f"Bearer {token.access_token}"
            yield request


class ServiceNowOAuthClient(SOARAssetOAuthClient):
    """Apply ServiceNow's token acquisition policy to the SDK OAuth client."""

    def __init__(
        self,
        config: OAuthConfig,
        auth_state: AssetState,
        *,
        username: str | None = None,
        password: str | None = None,
        http_client: httpx2.Client | None = None,
        verify_ssl: bool = True,
        timeout: float = DEFAULT_REQUEST_TIMEOUT,
    ) -> None:
        super().__init__(
            config,
            auth_state,
            http_client=http_client,
            verify_ssl=verify_ssl,
            timeout=timeout,
        )
        self._asset_auth_state = auth_state
        self._username = username
        self._password = password

    def get_stored_token(self) -> OAuthToken | None:
        if (
            self.config.grant_type == OAuthGrantType.CLIENT_CREDENTIALS
            and self._asset_auth_state.get_all().get(OAUTH_GRANT_TYPE_STATE_KEY)
            != CLIENT_CREDENTIALS_GRANT_TYPE
        ):
            # Older connector versions could store password tokens under "oauth".
            return None
        return super().get_stored_token()

    def _store_token(self, token: OAuthToken) -> None:
        if self.config.grant_type == OAuthGrantType.PASSWORD:
            if not token.refresh_token:
                raise OAuthClientError(
                    "Password grant token response is missing a refresh token."
                )
            super()._store_token(token)
            return

        # Store the client credentials token and its grant marker in one write.
        oauth_state = OAuthState(token=token, client_id=self.config.client_id)
        current_state = self._asset_auth_state.get_all()
        current_state["oauth"] = oauth_state.model_dump(mode="json", exclude_none=True)
        current_state[OAUTH_GRANT_TYPE_STATE_KEY] = CLIENT_CREDENTIALS_GRANT_TYPE
        self._asset_auth_state.put_all(current_state)

    def _legacy_password_refresh_token(self) -> str | None:
        """Read a compatible legacy refresh token without importing its access token."""
        current_state = self._asset_auth_state.get_all()
        if SDK_PASSWORD_STATE_KEY in current_state:
            return None

        if "oauth" in current_state:
            oauth = current_state["oauth"]
            if (
                not isinstance(oauth, dict)
                or oauth.get("client_id") != self.config.client_id
                or current_state.get(OAUTH_GRANT_TYPE_STATE_KEY)
                not in (None, PASSWORD_GRANT_TYPE)
            ):
                return None
            token = oauth.get("token")
            refresh_token = (
                token.get("refresh_token") if isinstance(token, dict) else None
            )
            return refresh_token if isinstance(refresh_token, str) else None

        legacy_state = self._asset_auth_state.backend.load_state()
        if not isinstance(legacy_state, dict):
            return None
        legacy_token = legacy_state.get("oauth_token")
        if not isinstance(legacy_token, dict):
            return None

        # Older password-grant state omitted both fields. ServiceNow must
        # accept a refresh with the configured client before we save a token.
        has_legacy_identity = (
            OAUTH_GRANT_TYPE_STATE_KEY in legacy_state
            or LEGACY_CLIENT_ID_STATE_KEY in legacy_state
        )
        if has_legacy_identity and (
            legacy_state.get(OAUTH_GRANT_TYPE_STATE_KEY) != PASSWORD_GRANT_TYPE
            or legacy_state.get(LEGACY_CLIENT_ID_STATE_KEY) != self.config.client_id
        ):
            return None
        refresh_token = legacy_token.get("refresh_token")
        if not isinstance(refresh_token, str) or not refresh_token:
            return None
        if legacy_state.get("is_encrypted"):
            try:
                return encryption_helper.decrypt(
                    refresh_token, self._asset_auth_state.asset_id
                )
            except Exception:
                logger.warning("Could not decrypt the legacy ServiceNow refresh token")
                return None
        return refresh_token

    def get_valid_token(self, *, auto_refresh: bool = True) -> OAuthToken:
        """Reuse stored tokens and acquire a new ServiceNow token when needed."""
        if self.config.grant_type == OAuthGrantType.CLIENT_CREDENTIALS:
            return self._get_valid_client_credentials_token(auto_refresh=auto_refresh)

        return self._get_valid_password_grant_token(auto_refresh=auto_refresh)

    def _get_valid_client_credentials_token(
        self, *, auto_refresh: bool = True
    ) -> OAuthToken:
        try:
            token = self.get_stored_token()
        except ConfigurationChangedError:
            token = None

        if token and not token.is_expired():
            return token
        if token and not auto_refresh:
            raise TokenExpiredError("Access token has expired.")

        logger.info("Fetching new token with client credentials grant")
        return self.fetch_token_with_client_credentials()

    def _get_valid_password_grant_token(
        self, *, auto_refresh: bool = True
    ) -> OAuthToken:
        try:
            if auto_refresh and (
                refresh_token := self._legacy_password_refresh_token()
            ):
                return self.refresh_token(refresh_token)
            return super().get_valid_token(auto_refresh=auto_refresh)
        except (
            TokenExpiredError,
            AuthorizationRequiredError,
            ConfigurationChangedError,
            TokenRefreshError,
        ):
            return self._exchange_password()

    def refresh_token(self, refresh_token: str) -> OAuthToken:
        if self.config.grant_type == OAuthGrantType.CLIENT_CREDENTIALS:
            logger.info("Fetching new token with client credentials grant")
            return self.fetch_token_with_client_credentials()

        try:
            return super().refresh_token(refresh_token)
        except TokenRefreshError:
            if not (self._username and self._password):
                raise

            logger.info("Refresh token failed; falling back to legacy password grant")
            return self._exchange_password()

    def force_new_token(self) -> OAuthToken:
        """
        Fetch a fresh OAuth token without discarding the stored refresh token.
        """
        if self.config.grant_type == OAuthGrantType.CLIENT_CREDENTIALS:
            logger.info("Fetching new token with client credentials grant")
            return self.fetch_token_with_client_credentials()

        try:
            token = self.get_stored_token()
        except ConfigurationChangedError:
            token = None

        refresh_token = (
            token.refresh_token if token else self._legacy_password_refresh_token()
        )
        if refresh_token:
            return self.refresh_token(refresh_token)

        return self._exchange_password()

    def _exchange_password(self) -> OAuthToken:
        if not self._username or not self._password:
            raise OAuthClientError(
                "OAuth authentication requires username and password to generate a "
                "ServiceNow OAuth token when no valid refresh token is available."
            )

        logger.info("Fetching new token with legacy password grant")
        return self.fetch_token_with_password(
            username=self._username, password=self._password
        )


def create_servicenow_oauth_client(
    base_url: str,
    client_id: str,
    client_secret: str,
    auth_state: AssetState,
    *,
    username: str | None = None,
    password: str | None = None,
    grant_type: str | None = PASSWORD_GRANT_TYPE,
    verify_ssl: bool = True,
    timeout: float = DEFAULT_REQUEST_TIMEOUT,
) -> ServiceNowOAuthClient:
    """
    Factory function to create a ServiceNow OAuth client.
    """
    if grant_type is None:
        grant_type = PASSWORD_GRANT_TYPE
    if grant_type not in VALID_GRANT_TYPES:
        raise OAuthClientError(
            "Unsupported OAuth grant type configured. Supported values are: "
            f"{', '.join(sorted(VALID_GRANT_TYPES))}."
        )

    config = OAuthConfig(
        client_id=client_id,
        client_secret=client_secret,
        token_endpoint=f"{base_url.rstrip('/')}/oauth_token.do",
        grant_type=OAuthGrantType(grant_type),
        token_endpoint_auth_method="client_secret_post",  # noqa: S106
    )

    return ServiceNowOAuthClient(
        config=config,
        auth_state=auth_state,
        username=username,
        password=password,
        verify_ssl=verify_ssl,
        timeout=timeout,
    )
