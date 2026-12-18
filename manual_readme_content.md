**Notes**

- **Asset Configuration Parameter**

  - on_poll_table: Table to ingest issues from.

  - on_poll_filter: Filter to use with On Poll separated by '^' (e.g. description=This is a
    test^assigned_to=test.name).

  - first_run_container: Maximum containers to ingest for the first run of scheduled polling.

  - max_container: Maximum containers to ingest for subsequent runs of scheduled polling.

  - severity: Custom severity of the ingested artifact.

    - **Using Custom Severities on Ingested Data**
      - Custom severities can be applied to Containers and Artifacts ingested via On Poll.
        The app reads severity options from the SOAR `/rest/container_options` endpoint,
        which only requires container view permissions available to the automation role by
        default.

      - In order to use the custom severity it is necessary to create a severity over (
        **Administration** > **Event Settings** > **Severity** ). If custom severity has
        not been provided in the asset configuration, then the default severity from "
        **Administration** > **Event Settings** > **Severity** " will be considered.

- **The functioning of On Poll**

  - On Poll ingests the details of the tickets/records of a table provided by the user. An
    ingested container's name will be set to the 'short_description' of the ticket/record. If
    the ticket/record does not have any short_description then a default name will be given to
    the container.

  - **Two ways of polling**

    - Manual polling

      - The application will fetch the number of tickets/records controlled by the
        container_count parameter set in the Poll Now window.
      - Tickets/records can be restricted by providing a filter in the configuration
        parameter.

    - Scheduled Polling

      - The application will fetch the number of tickets/records, controlled by the
        'first_run_container' configuration parameter for the first run of Scheduled Polling
        and by the 'max_container' configuration parameter for the other runs of Scheduled
        Polling. Each poll will ingest tickets/records which have been created or updated
        since the previous run of Scheduled Polling.

- **Specific functionality of ServiceNow On Poll**

  - When the app is installed with Python version 3 and if the data is ingested using On Poll
    with query A and label B, it will list down the containers accordingly. If the ticket that
    is already ingested is updated, and then if the On Poll is executed again with the same
    label i.e. label B and with the same query A, it will not update the container properties
    but will add the updated ticket as an artifact in the already created container.

- **Test Connectivity and authentication**

  - Set the asset URL to the ServiceNow instance origin, for example
    `https://myservicenow.enterprise.com`. Include the port if your instance requires one.
    Select the authentication mode in `oauth_grant_type`.

  - **Basic Auth (`basic_auth`)** uses the configured Username and Password and ignores
    saved OAuth credentials. Existing assets with only a username and password continue to
    use Basic Auth after upgrade. If an existing Basic Auth asset also has a Client Secret
    saved without a Client ID, explicitly select `basic_auth`.

  - **OAuth password grant (`password`)** uses the Client ID and Client Secret. Test
    Connectivity first tries a stored refresh token. If there is no usable refresh token,
    the app uses the configured Username and Password to request an access token and a new
    refresh token. Use an HTTPS instance URL with certificate verification enabled.

  - **OAuth client credentials grant (`client_credentials`)** requests a fresh access
    token using only the Client ID and Client Secret. Enable inbound client credentials
    and assign an OAuth Application User on the OAuth client record in ServiceNow.
    The app uses that user's permissions. See
    [ServiceNow client credentials setup](https://www.servicenow.com/docs/r/platform-security/authentication/client-credentials.html).

  - After authentication, Test Connectivity queries the Incident table with a limit of one
    record. The authenticating user needs read access to that table and the permissions
    required by the actions the asset will run.

- In order to use the app actions, a user must have these roles itil, sn_request_write, and
  catalog. In some actions, the user can also provide the table name as input in that case the
  user must have the role/permission to access that table.

## Port Information

The app uses HTTP/ HTTPS protocol for communicating with the ServiceNow server. Below are the
default ports used by Splunk SOAR.

|         SERVICE NAME | TRANSPORT PROTOCOL | PORT |
|----------------------|--------------------|------|
|         http | tcp | 80 |
|         https | tcp | 443 |
