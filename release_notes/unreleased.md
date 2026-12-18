**Unreleased**

* Migrated the app to the Splunk SOAR SDK.
* **Breaking change for Search Sources.** The action now returns `data: [{...}]`. In playbooks, custom views, and other consumers that traverse raw action results, change the legacy runtime path `action_result.data.*.*.search_results` to `action_result.data.*.search_results`. The legacy runtime payload was `data: [[{...}]]`. The summary path remains `action_result.summary.total_records`.
* Minimum supported Splunk SOAR version is 7.0.0.
* Added the `make request` action for issuing arbitrary requests to ServiceNow API endpoints.
* Added OAuth client credentials authentication support.
* Added the `oauth_grant_type` asset setting. Select `basic_auth`, `password`, or `client_credentials` to match the asset's authentication method.
* On upgrade, the app refreshes a compatible legacy password-grant token using the configured client before saving it in SDK state. Client-credentials assets request a fresh token on upgrade.
* Password-grant authentication now uses the Splunk SOAR SDK and requires an HTTPS instance URL with certificate verification enabled.
* Existing Basic Auth assets with only a username and password continue to work after upgrade. If a client secret is also saved without a client ID, select `basic_auth` in `oauth_grant_type`.
* Added options to extract IP addresses, hashes, and URLs during On Poll.
* Updated scheduled polling to use UTC checkpoints while retaining the configured timezone only for legacy checkpoint migration and compatibility state.
* Updated severity lookup to use the SOAR `/rest/container_options` endpoint, which only requires container view permissions available to the automation role by default.
* Client-credentials authentication now acquires a fresh token and retries once when ServiceNow rejects the access token as invalid.
