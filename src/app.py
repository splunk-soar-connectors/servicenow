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

"""ServiceNow SOAR SDK application."""

from soar_sdk.app import App
from soar_sdk.logging import getLogger

from .actions import register_actions
from .asset import Asset

logger = getLogger()
logger.propagate = False


# Initialize the App
app = App(
    name="ServiceNow",
    app_type="ticketing",
    logo="logo_servicenow.svg",
    logo_dark="logo_servicenow_dark.svg",
    product_vendor="ServiceNow",
    product_name="ServiceNow",
    publisher="Splunk",
    appid="a590c3bc-ca41-4a0e-b063-8066ca868794",
    fips_compliant=True,
    asset_cls=Asset,
)


register_actions(app)

if __name__ == "__main__":
    app.cli()
