# ServiceNow

Publisher: Splunk <br>
Connector Version: 2.7.0 <br>
Product Vendor: ServiceNow <br>
Product Name: ServiceNow <br>
Minimum Product Version: 7.0.0

This app integrates with ServiceNow to perform investigative and generic actions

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
    refresh token.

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

### Configuration variables

This table lists the configuration variables required to operate ServiceNow. These variables are specified when configuring a ServiceNow asset in Splunk SOAR.

VARIABLE | REQUIRED | TYPE | DESCRIPTION
-------- | -------- | ---- | -----------
**username** | optional | string | Username. Required for basic_auth and password. |
**password** | optional | password | Password. Required for basic_auth and password. |
**timezone** | optional | timezone | Timezone used only to interpret and preserve legacy On Poll checkpoint state during an app upgrade. New checkpoints use UTC. |
**url** | required | string | Device URL including the port, e.g. https://myservicenow.enterprise.com:8080 |
**on_poll_table** | optional | string | Table to ingest issues from |
**on_poll_filter** | optional | string | Optional ServiceNow encoded query appended to On Poll. Separate conditions with '^' and do not include a leading '^'. Applies to manual and scheduled polling. |
**client_id** | optional | string | OAuth client ID. Required together with client_secret for password or client_credentials; ignored when basic_auth is selected. |
**client_secret** | optional | password | OAuth client secret. Required together with client_id for password or client_credentials; ignored when basic_auth is selected. |
**oauth_grant_type** | optional | string | Authentication mode: basic_auth uses username/password; password uses client_id/client_secret plus username/password; client_credentials uses client_id/client_secret only. For client_credentials, configure an OAuth Application User in ServiceNow. |
**first_run_container** | optional | numeric | Max container (For first run of schedule polling) |
**max_container** | optional | numeric | Max container (For other runs of schedule polling) |
**severity** | optional | string | Severity to apply to Containers and Artifacts ingested via On Poll |
**extract_ips** | optional | boolean | Extract IP addresses (IPv4 and IPv6) from ingested issues |
**extract_hashes** | optional | boolean | Extract file hashes (MD5, SHA1, SHA256) from ingested issues |
**extract_urls** | optional | boolean | Extract URLs from ingested issues |

### Supported Actions

[add comment](#action-add-comment) - Add a comment to a record <br>
[add work note](#action-add-work-note) - Add a work note to a record <br>
[create ticket](#action-create-ticket) - Create a new ticket/record <br>
[describe catalog item](#action-describe-catalog-item) - Fetches the details of a catalog item <br>
[describe service catalog](#action-describe-service-catalog) - Fetches the details of a catalog <br>
[get ticket](#action-get-ticket) - Get ticket/record information <br>
[get variables](#action-get-variables) - Get variables for a ticket/record <br>
[list categories](#action-list-categories) - Get a list of service categories <br>
[list service catalogs](#action-list-service-catalogs) - Get a list of catalogs <br>
[list services](#action-list-services) - Get a list of items <br>
[list tickets](#action-list-tickets) - Get a list of tickets/records <br>
[make request](#action-make-request) - Execute an arbitrary HTTP request against the ServiceNow instance. <br>
[on poll](#action-on-poll) - Ingest ServiceNow records as SOAR containers and optional IOC artifacts. <br>
[query users](#action-query-users) - Gets user data according to the specified query, username, or system ID <br>
[request catalog item](#action-request-catalog-item) - Requests a catalog item <br>
[run query](#action-run-query) - Gets object data according to the specified query <br>
[search sources](#action-search-sources) - Search for records across multiple tables <br>
[test connectivity](#action-test-connectivity) - Test ServiceNow connectivity by querying a single incident. <br>
[update ticket](#action-update-ticket) - Update ticket/record information

## action: 'add comment'

Add a comment to a record

Type: **generic** <br>
Read only: **False**

Users can provide a valid ticket number in the 'id' parameter or check the 'is_sys_id' parameter and provide a valid <b>SYS ID</b> in the 'id' parameter. Users can get the <b>SYS ID</b> value for any ticket from the results of the <b>List Tickets</b> action run. For 'comment' parameter, users can provide new line(\\n), single quote(\\'), double quote(\\\\") and backspace(\\b) as escape sequences.

#### Action Parameters

PARAMETER | REQUIRED | DESCRIPTION | TYPE | CONTAINS
--------- | -------- | ----------- | ---- | --------
**table_name** | required | Table to query | string | `servicenow table` |
**id** | required | SYS ID or ticket number of a record | string | `servicenow ticket sysid` `servicenow ticket number` |
**comment** | required | Comment to add | string | |
**is_sys_id** | optional | Whether the value provided in the ID parameter is SYS ID or ticket number | boolean | |

#### Action Output

DATA PATH | TYPE | CONTAINS | EXAMPLE VALUES
--------- | ---- | -------- | --------------
action_result.status | string | | success failure |
action_result.message | string | | |
action_result.parameter.table_name | string | `servicenow table` | |
action_result.parameter.id | string | `servicenow ticket sysid` `servicenow ticket number` | |
action_result.parameter.comment | string | | |
action_result.parameter.is_sys_id | boolean | | |
action_result.data.\*.acquisition_method | string | | |
action_result.data.\*.active | string | | false |
action_result.data.\*.activity_due | string | | UNKNOWN |
action_result.data.\*.additional_assignee_list | string | | |
action_result.data.\*.approval | string | | Not Yet Requested |
action_result.data.\*.approval_history | string | | |
action_result.data.\*.approval_set | string | | |
action_result.data.\*.asset_tag | string | | P1000479 |
action_result.data.\*.asset_tracking_strategy | string | | Leave to category |
action_result.data.\*.assigned | string | | 2018-07-29 00:00:00 |
action_result.data.\*.assigned_condition | string | | |
action_result.data.\*.barcode | string | | G73SW-XN2 |
action_result.data.\*.beneficiary | string | | |
action_result.data.\*.bundle | string | | false |
action_result.data.\*.business_duration | string | | 0 Seconds |
action_result.data.\*.business_service | string | | |
action_result.data.\*.business_stc | string | | 0 |
action_result.data.\*.calendar_duration | string | | 1 Minute |
action_result.data.\*.calendar_stc | string | | 114 |
action_result.data.\*.category | string | | Hardware |
action_result.data.\*.caused_by | string | | |
action_result.data.\*.certified | string | | false |
action_result.data.\*.checked_in | string | | |
action_result.data.\*.checked_out | string | | |
action_result.data.\*.child_incidents | string | | 1 |
action_result.data.\*.close_code | string | | Solved (Permanently) |
action_result.data.\*.close_notes | string | | This is not an issue with the USB port. Replaced the headset to resolve the issue. |
action_result.data.\*.closed_at | string | | 2018-12-09 19:29:08 |
action_result.data.\*.cmdb_ci | string | | |
action_result.data.\*.cmdb_ci_class | string | | |
action_result.data.\*.cmdb_model_category | string | | Computer |
action_result.data.\*.number | string | `servicenow ticket number` | INC0000001 |
action_result.data.\*.sys_id | string | `servicenow ticket sysid` `md5` | |
action_result.data.\*.short_description | string | | My computer is not detecting the headphone device |
action_result.data.\*.comments | string | | 2019-10-15 03:31:23 - System Administrator (Additional comments)<br>test12345 comment<br><br>2019-10-15 02:25:50 - System Administrator (Additional comments)<br>This is a test123 comment<br><br>2019-10-10 06:00:48 - System Administrator (Additional comments)<br>This is a test comment<br><br>2019-10-10 05:45:58 - System Administrator (Additional comments)<br>This is a test comment<br><br> |
action_result.data.\*.comments_and_work_notes | string | | 2019-10-15 03:31:23 - System Administrator (Additional comments)<br>test12345 comment<br><br>2019-10-15 02:27:07 - System Administrator (Work notes)<br>This is a test123 work note<br><br>2019-10-15 02:25:50 - System Administrator (Additional comments)<br>This is a test123 comment<br><br>2019-10-10 06:00:48 - System Administrator (Additional comments)<br>This is a test comment<br><br>2019-10-10 05:54:52 - System Administrator (Work notes)<br>This is a test work note<br><br>2019-10-10 05:45:58 - System Administrator (Additional comments)<br>This is a test comment<br><br> |
action_result.data.\*.contact_type | string | | |
action_result.data.\*.correlation_display | string | | |
action_result.data.\*.correlation_id | string | | |
action_result.data.\*.cost | string | | $1,799.99 |
action_result.data.\*.delivery_date | string | | 2018-01-15 23:00:00 |
action_result.data.\*.delivery_plan | string | | |
action_result.data.\*.delivery_task | string | | |
action_result.data.\*.depreciated_amount | string | | $968.47 |
action_result.data.\*.depreciation_date | string | | 2018-02-28 23:00:00 |
action_result.data.\*.description | string | | My computer is not detecting the headphone device. It could be an issue with the USB port. |
action_result.data.\*.display_name | string | | P1000479 - Apple MacBook Pro 15" |
action_result.data.\*.disposal_reason | string | | |
action_result.data.\*.due | string | | |
action_result.data.\*.due_date | string | | |
action_result.data.\*.due_in | string | | |
action_result.data.\*.entitlement_condition | string | | |
action_result.data.\*.escalation | string | | Normal |
action_result.data.\*.expected_start | string | | |
action_result.data.\*.expenditure_type | string | | |
action_result.data.\*.flow_rate | string | | |
action_result.data.\*.follow_up | string | | |
action_result.data.\*.full_name | string | | |
action_result.data.\*.gl_account | string | | |
action_result.data.\*.group_list | string | | |
action_result.data.\*.hold_reason | string | | |
action_result.data.\*.impact | string | | 2 - Medium |
action_result.data.\*.incident_state | string | | Closed |
action_result.data.\*.install_date | string | | 2018-02-27 23:00:00 |
action_result.data.\*.install_status | string | | In use |
action_result.data.\*.invoice_number | string | | |
action_result.data.\*.is_merged_license | string | | false |
action_result.data.\*.justification | string | | |
action_result.data.\*.knowledge | string | | false |
action_result.data.\*.lease_id | string | | |
action_result.data.\*.license_key | string | | |
action_result.data.\*.made_sla | string | | true |
action_result.data.\*.main_component | string | | |
action_result.data.\*.managed_by | string | | |
action_result.data.\*.merged_into | string | | |
action_result.data.\*.model_number | string | | G73SW-XN2 |
action_result.data.\*.name | string | | G Series |
action_result.data.\*.notify | string | | Do Not Notify |
action_result.data.\*.old_status | string | | |
action_result.data.\*.old_substatus | string | | |
action_result.data.\*.opened_at | string | | 2018-09-16 05:49:23 |
action_result.data.\*.order | string | | |
action_result.data.\*.order_date | string | | 2017-12-22 23:00:00 |
action_result.data.\*.owned_by | string | | |
action_result.data.\*.owner | string | | |
action_result.data.\*.parent | string | | |
action_result.data.\*.parent_incident | string | | |
action_result.data.\*.picture | string | | |
action_result.data.\*.po_number | string | | PO100004 |
action_result.data.\*.power_consumption | string | | |
action_result.data.\*.pre_allocated | string | | false |
action_result.data.\*.priority | string | | 3 - Moderate |
action_result.data.\*.problem_id | string | | |
action_result.data.\*.purchase_date | string | | 2018-01-05 |
action_result.data.\*.quantity | string | | 1 |
action_result.data.\*.rack_units | string | | 1 |
action_result.data.\*.reassignment_count | string | | 0 |
action_result.data.\*.reopen_count | string | | 0 |
action_result.data.\*.reopened_by | string | | |
action_result.data.\*.reopened_time | string | | |
action_result.data.\*.request_line | string | | |
action_result.data.\*.resale_price | string | | $0.00 |
action_result.data.\*.reserved_for | string | | |
action_result.data.\*.residual | string | | $831.52 |
action_result.data.\*.residual_date | string | | 2020-11-08 |
action_result.data.\*.resolved_at | string | | 2018-09-16 05:51:17 |
action_result.data.\*.retired | string | | |
action_result.data.\*.retirement_date | string | | |
action_result.data.\*.rfc | string | | |
action_result.data.\*.rights | string | | 600 |
action_result.data.\*.salvage_value | string | | $0.00 |
action_result.data.\*.serial_number | string | | BQP-854-D33246-GH |
action_result.data.\*.service_offering | string | | |
action_result.data.\*.severity | string | | 3 - Low |
action_result.data.\*.skip_sync | string | | false |
action_result.data.\*.sla | string | | |
action_result.data.\*.sla_due | string | | UNKNOWN |
action_result.data.\*.sound_power | string | | |
action_result.data.\*.state | string | | Closed |
action_result.data.\*.status | string | | In Production |
action_result.data.\*.subcategory | string | | |
action_result.data.\*.substatus | string | | |
action_result.data.\*.support_group | string | | |
action_result.data.\*.supported_by | string | | |
action_result.data.\*.sys_class_name | string | | Incident |
action_result.data.\*.sys_created_by | string | | admin |
action_result.data.\*.sys_created_on | string | | 2018-09-16 05:50:05 |
action_result.data.\*.sys_domain_path | string | `domain` | / |
action_result.data.\*.sys_mod_count | string | | 16 |
action_result.data.\*.sys_tags | string | | |
action_result.data.\*.sys_updated_by | string | | admin |
action_result.data.\*.sys_updated_on | string | | 2019-10-15 03:31:23 |
action_result.data.\*.time_worked | string | | |
action_result.data.\*.type | string | | Generic |
action_result.data.\*.u_short_description | string | | |
action_result.data.\*.upon_approval | string | | Proceed to Next Task |
action_result.data.\*.upon_reject | string | | Cancel all future Tasks |
action_result.data.\*.urgency | string | | 2 - Medium |
action_result.data.\*.user_input | string | | |
action_result.data.\*.warranty_expiration | string | | 2021-02-27 |
action_result.data.\*.watch_list | string | | |
action_result.data.\*.weight | string | | |
action_result.data.\*.work_end | string | | |
action_result.data.\*.work_notes | string | | 2019-10-15 02:27:07 - System Administrator (Work notes)<br>This is a test123 work note<br><br>2019-10-10 05:54:52 - System Administrator (Work notes)<br>This is a test work note<br><br> |
action_result.data.\*.work_notes_list | string | | |
action_result.data.\*.work_start | string | | |
action_result.data.\*.assigned_to | string | | |
action_result.data.\*.assignment_group | string | | |
action_result.data.\*.caller_id | string | | |
action_result.data.\*.ci | string | | |
action_result.data.\*.company | string | | |
action_result.data.\*.location | string | | |
action_result.data.\*.opened_by | string | | |
action_result.data.\*.resolved_by | string | | |
summary.total_objects | numeric | | 1 |
summary.total_objects_successful | numeric | | 1 |

## action: 'add work note'

Add a work note to a record

Type: **generic** <br>
Read only: **False**

Users can provide a valid ticket number in the 'id' parameter or check the 'is_sys_id' parameter and provide a valid <b>SYS ID</b> in the 'id' parameter. Users can get the <b>SYS ID</b> value for any ticket from the results of the <b>List Tickets</b> action run. For 'work_note' parameter, users can provide new line(\\n), single quote(\\'), double quote(\\\\") and backspace(\\b) as escape sequences.

#### Action Parameters

PARAMETER | REQUIRED | DESCRIPTION | TYPE | CONTAINS
--------- | -------- | ----------- | ---- | --------
**table_name** | required | Table to query | string | `servicenow table` |
**id** | required | SYS ID or ticket number of a record | string | `servicenow ticket sysid` `servicenow ticket number` |
**work_note** | required | Work note to add | string | |
**is_sys_id** | optional | Whether the value provided in the ID parameter is SYS ID or ticket number | boolean | |

#### Action Output

DATA PATH | TYPE | CONTAINS | EXAMPLE VALUES
--------- | ---- | -------- | --------------
action_result.status | string | | success failure |
action_result.message | string | | |
action_result.parameter.table_name | string | `servicenow table` | |
action_result.parameter.id | string | `servicenow ticket sysid` `servicenow ticket number` | |
action_result.parameter.work_note | string | | |
action_result.parameter.is_sys_id | boolean | | |
action_result.data.\*.number | string | `servicenow ticket number` | INC0000001 |
action_result.data.\*.short_description | string | | My computer is not detecting the headphone device |
action_result.data.\*.sys_id | string | `servicenow ticket sysid` `md5` | |
action_result.data.\*.work_notes | string | | 2019-10-15 03:56:58 - System Administrator (Work notes)<br>check work note<br><br>2019-10-15 02:27:07 - System Administrator (Work notes)<br>This is a test123 work note<br><br>2019-10-10 05:54:52 - System Administrator (Work notes)<br>This is a test work note<br><br> |
action_result.data.\*.assigned_to | string | | |
action_result.data.\*.assignment_group | string | | |
action_result.data.\*.caller_id | string | | |
action_result.data.\*.ci | string | | |
action_result.data.\*.company | string | | |
action_result.data.\*.opened_by | string | | |
action_result.data.\*.resolved_by | string | | |
action_result.data.\*.acquisition_method | string | | |
action_result.data.\*.active | string | | false |
action_result.data.\*.activity_due | string | | UNKNOWN |
action_result.data.\*.additional_assignee_list | string | | |
action_result.data.\*.approval | string | | Not Yet Requested |
action_result.data.\*.approval_history | string | | |
action_result.data.\*.approval_set | string | | |
action_result.data.\*.asset_tag | string | | SW000077 |
action_result.data.\*.assigned | string | | 2020-02-02 23:00:00 |
action_result.data.\*.assigned_condition | string | | |
action_result.data.\*.beneficiary | string | | |
action_result.data.\*.business_duration | string | | 0 Seconds |
action_result.data.\*.business_service | string | | |
action_result.data.\*.business_stc | string | | 0 |
action_result.data.\*.calendar_duration | string | | 1 Minute |
action_result.data.\*.calendar_stc | string | | 114 |
action_result.data.\*.category | string | | Hardware |
action_result.data.\*.caused_by | string | | |
action_result.data.\*.checked_in | string | | |
action_result.data.\*.checked_out | string | | |
action_result.data.\*.child_incidents | string | | |
action_result.data.\*.close_code | string | | Solved (Permanently) |
action_result.data.\*.close_notes | string | | This is not an issue with the USB port. Replaced the headset to resolve the issue. |
action_result.data.\*.closed_at | string | | 2018-12-09 19:29:08 |
action_result.data.\*.cmdb_ci | string | | |
action_result.data.\*.comments | string | | 2019-10-15 03:31:23 - System Administrator (Additional comments)<br>test12345 comment<br><br>2019-10-15 02:25:50 - System Administrator (Additional comments)<br>This is a test123 comment<br><br>2019-10-10 06:00:48 - System Administrator (Additional comments)<br>This is a test comment<br><br>2019-10-10 05:45:58 - System Administrator (Additional comments)<br>This is a test comment<br><br> |
action_result.data.\*.comments_and_work_notes | string | | 2019-10-15 03:56:58 - System Administrator (Work notes)<br>check work note<br><br>2019-10-15 03:31:23 - System Administrator (Additional comments)<br>test12345 comment<br><br>2019-10-15 02:27:07 - System Administrator (Work notes)<br>This is a test123 work note<br><br>2019-10-15 02:25:50 - System Administrator (Additional comments)<br>This is a test123 comment<br><br>2019-10-10 06:00:48 - System Administrator (Additional comments)<br>This is a test comment<br><br>2019-10-10 05:54:52 - System Administrator (Work notes)<br>This is a test work note<br><br>2019-10-10 05:45:58 - System Administrator (Additional comments)<br>This is a test comment<br><br> |
action_result.data.\*.contact_type | string | | |
action_result.data.\*.contract | string | | |
action_result.data.\*.correlation_display | string | | |
action_result.data.\*.correlation_id | string | | |
action_result.data.\*.cost | string | | $590.00 |
action_result.data.\*.cost_center | string | | |
action_result.data.\*.delivery_date | string | | |
action_result.data.\*.delivery_plan | string | | |
action_result.data.\*.delivery_task | string | | |
action_result.data.\*.department | string | | |
action_result.data.\*.depreciated_amount | string | | $0.00 |
action_result.data.\*.depreciation | string | | |
action_result.data.\*.depreciation_date | string | | |
action_result.data.\*.description | string | | My computer is not detecting the headphone device. It could be an issue with the USB port. |
action_result.data.\*.display_name | string | | SW000077 Test |
action_result.data.\*.disposal_reason | string | | |
action_result.data.\*.due | string | | |
action_result.data.\*.due_date | string | | |
action_result.data.\*.due_in | string | | |
action_result.data.\*.entitlement_condition | string | | |
action_result.data.\*.escalation | string | | Normal |
action_result.data.\*.expected_start | string | | |
action_result.data.\*.expenditure_type | string | | |
action_result.data.\*.follow_up | string | | |
action_result.data.\*.gl_account | string | | |
action_result.data.\*.group_list | string | | |
action_result.data.\*.hold_reason | string | | |
action_result.data.\*.impact | string | | 2 - Medium |
action_result.data.\*.incident_state | string | | Closed |
action_result.data.\*.install_date | string | | 2019-08-19 01:00:00 |
action_result.data.\*.install_status | string | | In use |
action_result.data.\*.invoice_number | string | | |
action_result.data.\*.is_merged_license | string | | false |
action_result.data.\*.justification | string | | |
action_result.data.\*.knowledge | string | | false |
action_result.data.\*.lease_id | string | | |
action_result.data.\*.license_key | string | | |
action_result.data.\*.location | string | | |
action_result.data.\*.made_sla | string | | true |
action_result.data.\*.managed_by | string | | |
action_result.data.\*.merged_into | string | | |
action_result.data.\*.notify | string | | Do Not Notify |
action_result.data.\*.old_status | string | | |
action_result.data.\*.old_substatus | string | | |
action_result.data.\*.opened_at | string | | 2018-09-16 05:49:23 |
action_result.data.\*.order | string | | |
action_result.data.\*.order_date | string | | |
action_result.data.\*.owned_by | string | | |
action_result.data.\*.parent | string | | |
action_result.data.\*.parent_incident | string | | |
action_result.data.\*.po_number | string | | |
action_result.data.\*.pre_allocated | string | | false |
action_result.data.\*.priority | string | | 3 - Moderate |
action_result.data.\*.problem_id | string | | |
action_result.data.\*.purchase_date | string | | |
action_result.data.\*.quantity | string | | 1 |
action_result.data.\*.reassignment_count | string | | 0 |
action_result.data.\*.reopen_count | string | | 0 |
action_result.data.\*.reopened_by | string | | |
action_result.data.\*.reopened_time | string | | |
action_result.data.\*.request_line | string | | |
action_result.data.\*.resale_price | string | | $0.00 |
action_result.data.\*.reserved_for | string | | |
action_result.data.\*.residual | string | | $0.00 |
action_result.data.\*.residual_date | string | | |
action_result.data.\*.resolved_at | string | | 2018-09-16 05:51:17 |
action_result.data.\*.retired | string | | |
action_result.data.\*.retirement_date | string | | |
action_result.data.\*.rfc | string | | |
action_result.data.\*.rights | string | | 10 |
action_result.data.\*.route_reason | string | | |
action_result.data.\*.salvage_value | string | | $0.00 |
action_result.data.\*.serial_number | string | | |
action_result.data.\*.service_offering | string | | |
action_result.data.\*.severity | string | | 3 - Low |
action_result.data.\*.skip_sync | string | | false |
action_result.data.\*.sla_due | string | | UNKNOWN |
action_result.data.\*.state | string | | Closed |
action_result.data.\*.subcategory | string | | |
action_result.data.\*.substatus | string | | |
action_result.data.\*.support_group | string | | |
action_result.data.\*.supported_by | string | | |
action_result.data.\*.sys_class_name | string | | Incident |
action_result.data.\*.sys_created_by | string | | admin |
action_result.data.\*.sys_created_on | string | | 2018-09-16 05:50:05 |
action_result.data.\*.sys_domain_path | string | `domain` | / |
action_result.data.\*.sys_mod_count | string | | 17 |
action_result.data.\*.sys_tags | string | | |
action_result.data.\*.sys_updated_by | string | | admin |
action_result.data.\*.sys_updated_on | string | | 2019-10-15 03:56:58 |
action_result.data.\*.task_effective_number | string | | INC0010111 |
action_result.data.\*.time_worked | string | | |
action_result.data.\*.u_short_description | string | | |
action_result.data.\*.universal_request | string | | |
action_result.data.\*.upon_approval | string | | Proceed to Next Task |
action_result.data.\*.upon_reject | string | | Cancel all future Tasks |
action_result.data.\*.urgency | string | | 2 - Medium |
action_result.data.\*.user_input | string | | |
action_result.data.\*.warranty_expiration | string | | |
action_result.data.\*.watch_list | string | | |
action_result.data.\*.work_end | string | | |
action_result.data.\*.work_notes_list | string | | |
action_result.data.\*.work_start | string | | |
summary.total_objects | numeric | | 1 |
summary.total_objects_successful | numeric | | 1 |

## action: 'create ticket'

Create a new ticket/record

Type: **generic** <br>
Read only: **False**

Create a new ticket with the given <b>short_description</b> and <b>description</b> (the values provided in the <b>short_description</b> and <b>description</b> action parameters will override the values provided for these keys in the <b>fields</b> action parameter). Additional values can be specified in the <b>fields</b> parameter. By default, the action appends the 'Added by Phantom for container id: \<container_id_of_action_run>' footnote after the value of description provided either in the <b>description</b> or <b>fields</b> action parameters. If the value for <b>description</b> is not provided in any of the above-mentioned two action parameters, then, the default footnote will be added in the description of the created ticket. Study the results of the <b>get ticket</b> action to get more information about all the properties that can be added. The JSON that is specified in the <b>fields</b> parameter should have the keys and values specified in double-quotes string format, except in the case of boolean values, which should be either <i>True</i> or <i>False</i> (without any single quotes); for example: {\\"short_description\\": \\"Zeus, multiple actions need to be taken\\", \\"made_sla\\": False}.<br><br>If this action is performed from the playbook the easiest thing to do is create a dictionary (e.g: <i>my_fields_value_dict</i>) and then pass the return value of <i>json.dumps(my_fields_value_dict)</i> as the value of <b>fields</b>. Please see the servicenow_app playbook for an example.<br><br>One can specify a <b>table</b> other than the <i>incident</i> to create the ticket in. Do note that the fields for user-generated tables, usually are named with <i>u\_</i> prefix. In such cases, it is better to use the <b>fields</b> parameter to set values.<br><br>To set a parent-child relationship between two tickets, specify the parent ticket's ID in a <b>parent_incident</b> field in the <b>fields</b> parameter while creating the child ticket.<br><br>ServiceNow restricts the upload time and the file size of attached files, which may cause file uploads to fail. These values can be configured by an admin on the ServiceNow device. As of this writing, please go to \<a href=\\"https://support.servicenow.com/kb?id=kb_article_view&sysparm_article=KB0718101\\" target=\\"\_blank\\">this link</a> on the ServiceNow Website for more information.<br><br>For updating the timeout for attaching the file please go to <b>System Definition</b>-><b>Transaction Quota Rules</b>. Update the <b>maximum duration</b> field as per your requirement in <b>REST Attachment API request timeout</b> or/and <b>REST and JSON Catch ALL</b> rule. The <b>REST Attachment API request timeout</b> rule applies to all incoming attachment requests. Any request exceeding the maximum duration set here will be cancelled and the <b>REST and JSON Catch All</b> rule will be used for all REST transactions.<br><br>If the <b>table</b> value is not specified, the action defaults to the <b>incident</b>.<br><br>ServiceNow does not return an error if an invalid field is updated or if a valid field is updated in an invalid manner (e.g: updating the <i>caller_id</i> dictionary with your dictionary). For the best results, please check the results of the action in the JSON view to verify the changes.<br><br>For the <b>short_description</b> action parameter, users can provide new line(\\n), tab(\\t), single quote(\\'), double quote(\\\\"), alarm or beep(\\a) and backspace(\\b) as escape sequences and for the <b>description</b> action parameter, new line(\\n, \\r), tab(\\t), single quote(\\'), double quote(\\\\"), alarm or beep(\\a) and backspace(\\b) can be provided as escape sequences.

#### Action Parameters

PARAMETER | REQUIRED | DESCRIPTION | TYPE | CONTAINS
--------- | -------- | ----------- | ---- | --------
**short_description** | optional | Ticket short description | string | |
**table** | optional | Table to add to | string | `servicenow table` |
**vault_id** | optional | To attach a file to a ticket, the file must first be in the vault. When the Vault ID of a file is provided, it is uploaded and attached to the ticket (Comma-delimited) | string | `vault id` |
**description** | optional | Ticket description | string | |
**fields** | optional | JSON containing field values | string | |

#### Action Output

DATA PATH | TYPE | CONTAINS | EXAMPLE VALUES
--------- | ---- | -------- | --------------
action_result.status | string | | success failure |
action_result.message | string | | |
action_result.parameter.short_description | string | | |
action_result.parameter.table | string | `servicenow table` | |
action_result.parameter.vault_id | string | `vault id` | |
action_result.parameter.description | string | | |
action_result.parameter.fields | string | | |
action_result.data.\*.number | string | `servicenow ticket number` | INC0000001 |
action_result.data.\*.description | string | | Investigative actions to check for the presence of phapp_servicenow<br><br>Added by Phantom for container id: 000 |
action_result.data.\*.short_description | string | | phapp_servicenow, Multiple action need to be taken |
action_result.data.\*.category | string | | inquiry |
action_result.data.\*.sys_id | string | `servicenow ticket sysid` `md5` | |
action_result.data.\*.severity | string | | 3 |
action_result.data.\*.priority | string | | 5 |
action_result.data.\*.opened_at | string | | 2018-11-22 09:57:05 |
action_result.data.\*.closed_at | string | | |
action_result.data.\*.acquisition_method | string | | |
action_result.data.\*.active | string | | true |
action_result.data.\*.assigned_to.link | string | | |
action_result.data.\*.assigned_to.value | string | | |
action_result.data.\*.assignment_group | string | | |
action_result.data.\*.business_service | string | | |
action_result.data.\*.caller_id | string | | |
action_result.data.\*.ci | string | | |
action_result.data.\*.cmdb_ci | string | | |
action_result.data.\*.company | string | | |
action_result.data.\*.location.link | string | | |
action_result.data.\*.location.value | string | | |
action_result.data.\*.opened_by.link | string | `url` | |
action_result.data.\*.opened_by.value | string | `md5` | |
action_result.data.\*.resolved_by | string | | |
action_result.data.\*.service_offering | string | | |
action_result.data.\*.activity_due | string | | |
action_result.data.\*.additional_assignee_list | string | | |
action_result.data.\*.approval | string | | not requested |
action_result.data.\*.approval_history | string | | |
action_result.data.\*.approval_set | string | | |
action_result.data.\*.asset_tag | string | | |
action_result.data.\*.assigned | string | | |
action_result.data.\*.assigned_condition | string | | |
action_result.data.\*.attachment_details.\*.average_image_color | string | | |
action_result.data.\*.attachment_details.\*.chunk_size_bytes | string | | 734003 |
action_result.data.\*.attachment_details.\*.compressed | string | | |
action_result.data.\*.attachment_details.\*.content_type | string | | |
action_result.data.\*.attachment_details.\*.download_link | string | `url` | |
action_result.data.\*.attachment_details.\*.file_name | string | `file name` | |
action_result.data.\*.attachment_details.\*.hash | string | | |
action_result.data.\*.attachment_details.\*.image_height | string | | |
action_result.data.\*.attachment_details.\*.image_width | string | | |
action_result.data.\*.attachment_details.\*.size_bytes | string | | |
action_result.data.\*.attachment_details.\*.size_compressed | string | | |
action_result.data.\*.attachment_details.\*.state | string | | available |
action_result.data.\*.attachment_details.\*.sys_created_by | string | | |
action_result.data.\*.attachment_details.\*.sys_created_on | string | | |
action_result.data.\*.attachment_details.\*.sys_id | string | | |
action_result.data.\*.attachment_details.\*.sys_mod_count | string | | |
action_result.data.\*.attachment_details.\*.sys_tags | string | | |
action_result.data.\*.attachment_details.\*.sys_updated_by | string | | |
action_result.data.\*.attachment_details.\*.sys_updated_on | string | | |
action_result.data.\*.attachment_details.\*.table_name | string | | |
action_result.data.\*.attachment_details.\*.table_sys_id | string | | |
action_result.data.\*.beneficiary | string | | |
action_result.data.\*.business_duration | string | | |
action_result.data.\*.business_stc | string | | |
action_result.data.\*.calendar_duration | string | | |
action_result.data.\*.calendar_stc | string | | |
action_result.data.\*.caused_by | string | | |
action_result.data.\*.checked_in | string | | |
action_result.data.\*.checked_out | string | | |
action_result.data.\*.child_incidents | string | | 0 |
action_result.data.\*.close_code | string | | |
action_result.data.\*.close_notes | string | | |
action_result.data.\*.comments | string | | |
action_result.data.\*.comments_and_work_notes | string | | |
action_result.data.\*.contact_type | string | | |
action_result.data.\*.correlation_display | string | | |
action_result.data.\*.correlation_id | string | | |
action_result.data.\*.cost | string | | 0 |
action_result.data.\*.delivery_date | string | | |
action_result.data.\*.delivery_plan | string | | |
action_result.data.\*.delivery_task | string | | |
action_result.data.\*.depreciated_amount | string | | 0 |
action_result.data.\*.depreciation_date | string | | |
action_result.data.\*.display_name | string | | |
action_result.data.\*.disposal_reason | string | | |
action_result.data.\*.due | string | | |
action_result.data.\*.due_date | string | | |
action_result.data.\*.due_in | string | | |
action_result.data.\*.entitlement_condition | string | | |
action_result.data.\*.escalation | string | | 0 |
action_result.data.\*.expected_start | string | | |
action_result.data.\*.expenditure_type | string | | |
action_result.data.\*.follow_up | string | | |
action_result.data.\*.gl_account | string | | |
action_result.data.\*.group_list | string | | |
action_result.data.\*.hold_reason | string | | |
action_result.data.\*.impact | string | | 3 |
action_result.data.\*.incident_state | string | | 1 |
action_result.data.\*.install_date | string | | |
action_result.data.\*.install_status | string | | 1 |
action_result.data.\*.invoice_number | string | | |
action_result.data.\*.is_merged_license | string | | false |
action_result.data.\*.justification | string | | |
action_result.data.\*.knowledge | string | | false |
action_result.data.\*.lease_id | string | | |
action_result.data.\*.license_key | string | | |
action_result.data.\*.made_sla | string | | true |
action_result.data.\*.merged_into | string | | |
action_result.data.\*.notify | string | | 1 |
action_result.data.\*.old_status | string | | |
action_result.data.\*.old_substatus | string | | |
action_result.data.\*.order | string | | |
action_result.data.\*.order_date | string | | |
action_result.data.\*.owned_by | string | | |
action_result.data.\*.parent | string | | |
action_result.data.\*.parent_incident | string | | |
action_result.data.\*.po_number | string | | |
action_result.data.\*.pre_allocated | string | | false |
action_result.data.\*.problem_id | string | | |
action_result.data.\*.purchase_date | string | | |
action_result.data.\*.quantity | string | | 1 |
action_result.data.\*.reassignment_count | string | | 0 |
action_result.data.\*.reopen_count | string | | 0 |
action_result.data.\*.reopened_by | string | | |
action_result.data.\*.reopened_time | string | | |
action_result.data.\*.request_line | string | | |
action_result.data.\*.resale_price | string | | 0 |
action_result.data.\*.reserved_for | string | | |
action_result.data.\*.residual | string | | 0 |
action_result.data.\*.residual_date | string | | |
action_result.data.\*.resolved_at | string | | |
action_result.data.\*.retired | string | | |
action_result.data.\*.retirement_date | string | | |
action_result.data.\*.rights | string | | |
action_result.data.\*.salvage_value | string | | 0 |
action_result.data.\*.serial_number | string | | |
action_result.data.\*.skip_sync | string | | false |
action_result.data.\*.sla_due | string | | |
action_result.data.\*.state | string | | 1 |
action_result.data.\*.subcategory | string | | |
action_result.data.\*.substatus | string | | |
action_result.data.\*.sys_class_name | string | | incident |
action_result.data.\*.sys_created_by | string | | admin |
action_result.data.\*.sys_created_on | string | | 2018-11-22 09:57:05 |
action_result.data.\*.sys_domain_path | string | `domain` | / |
action_result.data.\*.sys_mod_count | string | | 0 |
action_result.data.\*.sys_tags | string | | |
action_result.data.\*.sys_updated_by | string | | admin |
action_result.data.\*.sys_updated_on | string | | 2018-11-22 09:57:05 |
action_result.data.\*.time_worked | string | | |
action_result.data.\*.u_short_description | string | | |
action_result.data.\*.upon_approval | string | | proceed |
action_result.data.\*.upon_reject | string | | cancel |
action_result.data.\*.urgency | string | | 3 |
action_result.data.\*.user_input | string | | |
action_result.data.\*.warranty_expiration | string | | |
action_result.data.\*.watch_list | string | | |
action_result.data.\*.work_end | string | | |
action_result.data.\*.work_notes | string | | |
action_result.data.\*.work_notes_list | string | | |
action_result.data.\*.work_start | string | | |
action_result.data.\*.closed_by | string | | |
action_result.data.\*.cost_center | string | | |
action_result.data.\*.department | string | | |
action_result.data.\*.depreciation | string | | |
action_result.data.\*.managed_by | string | | |
action_result.data.\*.model.link | string | | |
action_result.data.\*.model.value | string | | |
action_result.data.\*.model_category.link | string | | |
action_result.data.\*.model_category.value | string | | |
action_result.data.\*.rfc | string | | |
action_result.data.\*.stockroom | string | | |
action_result.data.\*.support_group | string | | |
action_result.data.\*.supported_by | string | | |
action_result.data.\*.sys_domain.link | string | `url` | |
action_result.data.\*.sys_domain.value | string | | |
action_result.data.\*.vendor | string | | |
action_result.summary.created_ticket_id | string | `servicenow ticket sysid` `md5` | |
action_result.summary.successfully_added_attachments_count | numeric | | 1 2 3 |
action_result.summary.vault_failure_details | string | | Invalid Vault ID: vault_id_1, vault_id_2 |
summary.total_objects | numeric | | 1 |
summary.total_objects_successful | numeric | | 1 |

## action: 'describe catalog item'

Fetches the details of a catalog item

Type: **investigate** <br>
Read only: **True**

#### Action Parameters

PARAMETER | REQUIRED | DESCRIPTION | TYPE | CONTAINS
--------- | -------- | ----------- | ---- | --------
**sys_id** | required | SYS ID of an item | string | `servicenow item sys id` `md5` |

#### Action Output

DATA PATH | TYPE | CONTAINS | EXAMPLE VALUES
--------- | ---- | -------- | --------------
action_result.status | string | | success failure |
action_result.message | string | | |
action_result.parameter.sys_id | string | `servicenow item sys id` `md5` | |
action_result.data.\*.catalogs.\*.active | boolean | | True False |
action_result.data.\*.catalogs.\*.sys_id | string | `servicenow catalog sys id` `md5` | |
action_result.data.\*.catalogs.\*.title | string | | Service Catalog |
action_result.data.\*.categories.\*.active | boolean | | True False |
action_result.data.\*.categories.\*.category.active | boolean | | True False |
action_result.data.\*.categories.\*.category.sys_id | string | | |
action_result.data.\*.categories.\*.category.title | string | | Can We Help You? |
action_result.data.\*.categories.\*.sys_id | string | `servicenow category sys id` `md5` | |
action_result.data.\*.categories.\*.title | string | | Can We Help You? |
action_result.data.\*.category.sys_id | string | `servicenow category sys id` `md5` | |
action_result.data.\*.category.title | string | | Can We Help You? |
action_result.data.\*.client_script.onLoad.\*.appliesTo | string | | |
action_result.data.\*.client_script.onLoad.\*.condition | string | | |
action_result.data.\*.client_script.onLoad.\*.fieldName | string | | |
action_result.data.\*.client_script.onLoad.\*.script | string | | |
action_result.data.\*.client_script.onLoad.\*.sys_id | string | | |
action_result.data.\*.client_script.onLoad.\*.type | string | | |
action_result.data.\*.client_script.onLoad.\*.ui_type | string | | |
action_result.data.\*.client_script.onLoad.\*.variable_set | string | | |
action_result.data.\*.content_type | string | | |
action_result.data.\*.description | string | | <p>Here you can request a new Knowledge Base to be used. A Knowledge Base can be used to store Knowledge in an organization and anyone can request for a new one to be created.</p> |
action_result.data.\*.icon | string | | images/icons/catalog_item.gifx |
action_result.data.\*.kb_article | string | | |
action_result.data.\*.local_currency | string | | USD |
action_result.data.\*.localized_price | string | | $600.00 |
action_result.data.\*.localized_recurring_price | string | | $0.00 |
action_result.data.\*.mandatory_attachment | boolean | | True False |
action_result.data.\*.name | string | | Request Knowledge Base |
action_result.data.\*.order | numeric | | 0 |
action_result.data.\*.picture | string | | |
action_result.data.\*.price | string | | $600.00 |
action_result.data.\*.price_currency | string | | USD |
action_result.data.\*.recurring_frequency | string | | |
action_result.data.\*.recurring_price | string | | $0.00 |
action_result.data.\*.recurring_price_currency | string | | USD |
action_result.data.\*.request_method | string | | |
action_result.data.\*.short_description | string | | Request for a Knowledge Base |
action_result.data.\*.show_delivery_time | boolean | | True False |
action_result.data.\*.show_price | boolean | | True False |
action_result.data.\*.show_quantity | boolean | | True False |
action_result.data.\*.show_wishlist | boolean | | True False |
action_result.data.\*.sys_class_name | string | | sc_cat_item_producer |
action_result.data.\*.sys_id | string | `servicenow item sys id` `md5` | |
action_result.data.\*.type | string | | record_producer |
action_result.data.\*.url | string | | |
action_result.data.\*.variables.\*.attributes | string | | edge_encryption_enabled=true |
action_result.data.\*.variables.\*.children.\*.attributes | string | | edge_encryption_enabled=true |
action_result.data.\*.variables.\*.children.\*.display_type | string | | CheckBox |
action_result.data.\*.variables.\*.children.\*.displayvalue | string | | false |
action_result.data.\*.variables.\*.children.\*.friendly_type | string | | check_box |
action_result.data.\*.variables.\*.children.\*.help_text | string | | |
action_result.data.\*.variables.\*.children.\*.id | string | | 90b72d4b4f7b4200086eeed18110c701 |
action_result.data.\*.variables.\*.children.\*.label | string | | Adobe Acrobat |
action_result.data.\*.variables.\*.children.\*.mandatory | boolean | | True False |
action_result.data.\*.variables.\*.children.\*.max_length | numeric | | 0 |
action_result.data.\*.variables.\*.children.\*.name | string | | acrobat |
action_result.data.\*.variables.\*.children.\*.pricing_implications | boolean | | True False |
action_result.data.\*.variables.\*.children.\*.read_only | boolean | | True False |
action_result.data.\*.variables.\*.children.\*.render_label | boolean | | True False |
action_result.data.\*.variables.\*.children.\*.type | numeric | | 7 |
action_result.data.\*.variables.\*.children.\*.value | boolean | | True False |
action_result.data.\*.variables.\*.display_type | string | | Multi Line Text |
action_result.data.\*.variables.\*.displayvalue | string | | |
action_result.data.\*.variables.\*.friendly_type | string | | multi_line_text |
action_result.data.\*.variables.\*.help_text | string | | |
action_result.data.\*.variables.\*.id | string | `md5` | |
action_result.data.\*.variables.\*.label | string | | What is the reason for this Knowledge Base to be created? |
action_result.data.\*.variables.\*.macro | string | | std_chg_retire_rp_buttons |
action_result.data.\*.variables.\*.mandatory | boolean | | True False |
action_result.data.\*.variables.\*.max_length | numeric | | 0 |
action_result.data.\*.variables.\*.name | string | | request_reason |
action_result.data.\*.variables.\*.read_only | boolean | | True False |
action_result.data.\*.variables.\*.ref_qualifier | string | | retired=false^EQ |
action_result.data.\*.variables.\*.reference | string | | std_change_record_producer |
action_result.data.\*.variables.\*.render_label | boolean | | True False |
action_result.data.\*.variables.\*.type | numeric | | 2 |
action_result.data.\*.variables.\*.value | string | | |
action_result.data.\*.visible_standalone | boolean | | True False |
summary.total_objects | numeric | | 1 |
summary.total_objects_successful | numeric | | 1 |

## action: 'describe service catalog'

Fetches the details of a catalog

Type: **investigate** <br>
Read only: **True**

#### Action Parameters

PARAMETER | REQUIRED | DESCRIPTION | TYPE | CONTAINS
--------- | -------- | ----------- | ---- | --------
**sys_id** | required | SYS ID of a catalog | string | `servicenow catalog sys id` `md5` |
**max_results** | optional | Max number of service catalog items to return | numeric | |

#### Action Output

DATA PATH | TYPE | CONTAINS | EXAMPLE VALUES
--------- | ---- | -------- | --------------
action_result.status | string | | success failure |
action_result.message | string | | |
action_result.parameter.sys_id | string | `servicenow catalog sys id` `md5` | |
action_result.parameter.max_results | numeric | | |
action_result.data.\*.active | string | | true |
action_result.data.\*.background_color | string | | #FFFFFF |
action_result.data.\*.categories.\*.active | string | | true |
action_result.data.\*.categories.\*.description | string | | Propose a new Standard Change Template. Modify or Retire an existing Standard Change Template. |
action_result.data.\*.categories.\*.entitlement_script | string | | |
action_result.data.\*.categories.\*.header_icon | string | | |
action_result.data.\*.categories.\*.homepage_image | string | | |
action_result.data.\*.categories.\*.homepage_renderer.link | string | `url` | |
action_result.data.\*.categories.\*.homepage_renderer.value | string | `md5` | |
action_result.data.\*.categories.\*.icon | string | | |
action_result.data.\*.categories.\*.image | string | | |
action_result.data.\*.categories.\*.location | string | | |
action_result.data.\*.categories.\*.module | string | | |
action_result.data.\*.categories.\*.mobile_hide_description | string | | false |
action_result.data.\*.categories.\*.mobile_picture | string | | |
action_result.data.\*.categories.\*.mobile_subcategory_render_type | string | | list |
action_result.data.\*.categories.\*.order | string | | 0 |
action_result.data.\*.categories.\*.parent.link | string | `url` | |
action_result.data.\*.categories.\*.parent.value | string | `md5` | |
action_result.data.\*.categories.\*.roles | string | | |
action_result.data.\*.categories.\*.sc_catalog.link | string | `url` | |
action_result.data.\*.categories.\*.sc_catalog.value | string | `md5` | |
action_result.data.\*.categories.\*.show_in_cms | string | | false |
action_result.data.\*.categories.\*.sys_class_name | string | | sc_category |
action_result.data.\*.categories.\*.sys_created_by | string | | admin |
action_result.data.\*.categories.\*.sys_created_on | string | | 2015-06-24 04:53:17 |
action_result.data.\*.categories.\*.sys_id | string | `servicenow category sys id` `md5` | |
action_result.data.\*.categories.\*.sys_mod_count | string | | 1 |
action_result.data.\*.categories.\*.sys_name | string | | Template Management |
action_result.data.\*.categories.\*.sys_package.link | string | `url` | |
action_result.data.\*.categories.\*.sys_package.value | string | `md5` | |
action_result.data.\*.categories.\*.sys_policy | string | | |
action_result.data.\*.categories.\*.sys_scope.link | string | `url` | |
action_result.data.\*.categories.\*.sys_scope.value | string | `md5` | |
action_result.data.\*.categories.\*.sys_tags | string | | |
action_result.data.\*.categories.\*.sys_update_name | string | | sc_category_00728916937002002dcef157b67ffb6d |
action_result.data.\*.categories.\*.sys_updated_by | string | | admin |
action_result.data.\*.categories.\*.sys_updated_on | string | | 2015-06-24 04:54:20 |
action_result.data.\*.categories.\*.title | string | | Template Management |
action_result.data.\*.description | string | | Service Catalog - IT Now |
action_result.data.\*.desktop_continue_shopping | string | | |
action_result.data.\*.desktop_home_page | string | | |
action_result.data.\*.desktop_image | string | | |
action_result.data.\*.editors | string | | |
action_result.data.\*.enable_wish_list | string | | false |
action_result.data.\*.items.\*.active | string | | true |
action_result.data.\*.items.\*.availability | string | | on_desktop |
action_result.data.\*.items.\*.billable | string | | false |
action_result.data.\*.items.\*.catalogs.\* | string | | |
action_result.data.\*.items.\*.category.link | string | | |
action_result.data.\*.items.\*.category.value | string | | |
action_result.data.\*.items.\*.category.sys_id | string | `servicenow category sys id` `md5` | |
action_result.data.\*.items.\*.category.title | string | | |
action_result.data.\*.items.\*.content_type | string | | |
action_result.data.\*.items.\*.cost | string | | 0 |
action_result.data.\*.items.\*.custom_cart | string | | |
action_result.data.\*.items.\*.delivery_plan.link | string | | |
action_result.data.\*.items.\*.delivery_plan.value | string | | |
action_result.data.\*.items.\*.delivery_plan_script | string | | |
action_result.data.\*.items.\*.delivery_time | string | | 1970-01-03 00:00:00 |
action_result.data.\*.items.\*.description | string | | <p class="p1"><font size="2"><span class="s1">Request an existing Standard Change Template is made unavailable when it is no longer required or no longer acceptable as a Standard Change. This will be confirmed by your Change Management team.</span></font></p> |
action_result.data.\*.items.\*.display_price_property | string | | non_zero |
action_result.data.\*.items.\*.entitlement_script | string | | |
action_result.data.\*.items.\*.group | string | | |
action_result.data.\*.items.\*.hide_sp | string | | true |
action_result.data.\*.items.\*.icon | string | | images/icons/catalog_item.gifx |
action_result.data.\*.items.\*.ignore_price | string | | true |
action_result.data.\*.items.\*.image | string | | |
action_result.data.\*.items.\*.kb_article | string | | |
action_result.data.\*.items.\*.list_price | string | | 0 |
action_result.data.\*.items.\*.local_currency | string | | USD |
action_result.data.\*.items.\*.localized_price | string | | $139.99 |
action_result.data.\*.items.\*.localized_recurring_price | string | | $0.00 |
action_result.data.\*.items.\*.location | string | | |
action_result.data.\*.items.\*.mandatory_attachment | string | | false |
action_result.data.\*.items.\*.meta | string | | |
action_result.data.\*.items.\*.mobile_hide_price | string | | false |
action_result.data.\*.items.\*.mobile_picture | string | | |
action_result.data.\*.items.\*.mobile_picture_type | string | | use_desktop_picture |
action_result.data.\*.items.\*.name | string | | Retire a Standard Change Template |
action_result.data.\*.items.\*.model.link | string | | |
action_result.data.\*.items.\*.model.value | string | | |
action_result.data.\*.items.\*.no_attachment_v2 | string | | false |
action_result.data.\*.items.\*.no_cart | string | | false |
action_result.data.\*.items.\*.no_cart_v2 | string | | false |
action_result.data.\*.items.\*.no_delivery_time_v2 | string | | false |
action_result.data.\*.items.\*.no_order | string | | false |
action_result.data.\*.items.\*.no_order_now | string | | false |
action_result.data.\*.items.\*.no_proceed_checkout | string | | false |
action_result.data.\*.items.\*.no_quantity | string | | false |
action_result.data.\*.items.\*.no_quantity_v2 | string | | false |
action_result.data.\*.items.\*.no_search | string | | false |
action_result.data.\*.items.\*.no_wishlist_v2 | string | | false |
action_result.data.\*.items.\*.omit_price | string | | false |
action_result.data.\*.items.\*.order | string | | 30 |
action_result.data.\*.items.\*.ordered_item_link | string | | |
action_result.data.\*.items.\*.picture | string | | |
action_result.data.\*.items.\*.preview | string | | JavaScript: popupOpenStandard("com.glideapp.servicecatalog_cat_item_view.do?v=1&sysparm_id=011f117a9f3002002920bde8132e7020&sysparm_preview=true", "summary"); |
action_result.data.\*.items.\*.price | string | | 0 |
action_result.data.\*.items.\*.price_currency | string | | USD |
action_result.data.\*.items.\*.recurring_frequency | string | | |
action_result.data.\*.items.\*.recurring_price | string | | 0 |
action_result.data.\*.items.\*.recurring_price_currency | string | | USD |
action_result.data.\*.items.\*.request_method | string | | |
action_result.data.\*.items.\*.roles | string | | |
action_result.data.\*.items.\*.sc_catalogs | string | | |
action_result.data.\*.items.\*.sc_ic_item_staging | string | | |
action_result.data.\*.items.\*.sc_ic_version | string | | |
action_result.data.\*.items.\*.short_description | string | | |
action_result.data.\*.items.\*.show_delivery_time | boolean | | True False |
action_result.data.\*.items.\*.show_price | boolean | | True False |
action_result.data.\*.items.\*.show_quantity | boolean | | True False |
action_result.data.\*.items.\*.show_variable_help_on_load | string | | false |
action_result.data.\*.items.\*.show_wishlist | boolean | | True False |
action_result.data.\*.items.\*.start_closed | string | | false |
action_result.data.\*.items.\*.sys_class_name | string | | sc_cat_item_producer |
action_result.data.\*.items.\*.sys_created_by | string | | admin |
action_result.data.\*.items.\*.sys_created_on | string | | 2015-06-25 20:19:46 |
action_result.data.\*.items.\*.sys_id | string | `servicenow item sys id` `md5` | |
action_result.data.\*.items.\*.sys_mod_count | string | | 21 |
action_result.data.\*.items.\*.sys_name | string | | Retire a Standard Change Template |
action_result.data.\*.items.\*.sys_package.link | string | | |
action_result.data.\*.items.\*.sys_package.value | string | | |
action_result.data.\*.items.\*.sys_policy | string | | |
action_result.data.\*.items.\*.sys_scope.link | string | | |
action_result.data.\*.items.\*.sys_scope.value | string | | |
action_result.data.\*.items.\*.sys_tags | string | | |
action_result.data.\*.items.\*.sys_update_name | string | | sc_cat_item_producer_011f117a9f3002002920bde8132e7020 |
action_result.data.\*.items.\*.sys_updated_by | string | | admin |
action_result.data.\*.items.\*.sys_updated_on | string | | 2017-11-02 22:38:21 |
action_result.data.\*.items.\*.type | string | | item |
action_result.data.\*.items.\*.url | string | | |
action_result.data.\*.items.\*.use_sc_layout | string | | true |
action_result.data.\*.items.\*.template.link | string | | |
action_result.data.\*.items.\*.template.value | string | | |
action_result.data.\*.items.\*.vendor.link | string | | |
action_result.data.\*.items.\*.vendor.value | string | | |
action_result.data.\*.items.\*.visible_bundle | string | | true |
action_result.data.\*.items.\*.visible_guide | string | | true |
action_result.data.\*.items.\*.visible_standalone | string | | true |
action_result.data.\*.items.\*.workflow.link | string | | |
action_result.data.\*.items.\*.workflow.value | string | | |
action_result.data.\*.manager | string | | |
action_result.data.\*.sys_class_name | string | | sc_catalog |
action_result.data.\*.sys_created_by | string | | admin |
action_result.data.\*.sys_created_on | string | | 2013-09-19 11:03:11 |
action_result.data.\*.sys_id | string | `servicenow catalog sys id` `md5` | |
action_result.data.\*.sys_mod_count | string | | 48 |
action_result.data.\*.sys_name | string | | Service Catalog |
action_result.data.\*.sys_package.link | string | `url` | |
action_result.data.\*.sys_package.value | string | `md5` | |
action_result.data.\*.sys_policy | string | | |
action_result.data.\*.sys_scope.link | string | `url` | |
action_result.data.\*.sys_scope.value | string | | |
action_result.data.\*.sys_tags | string | | |
action_result.data.\*.sys_update_name | string | | sc_catalog_e0d08b13c3330100c8b837659bba8fb4 |
action_result.data.\*.sys_updated_by | string | | admin |
action_result.data.\*.sys_updated_on | string | | 2016-06-16 05:19:58 |
action_result.data.\*.title | string | | Service Catalog |
summary.total_objects | numeric | | 1 |
summary.total_objects_successful | numeric | | 1 |

## action: 'get ticket'

Get ticket/record information

Type: **investigate** <br>
Read only: **True**

If the <b>table</b> value is not specified, the action defaults to the <b>incident</b>. Users can provide a valid ticket number in the 'id' parameter or check the 'is_sys_id' parameter and provide a valid <b>SYS ID</b> in the 'id' parameter. Users can get the <b>SYS ID</b> value for any ticket from the results of the <b>List Tickets</b> action run.

#### Action Parameters

PARAMETER | REQUIRED | DESCRIPTION | TYPE | CONTAINS
--------- | -------- | ----------- | ---- | --------
**table** | optional | Table to query | string | `servicenow table` |
**id** | required | SYS ID or ticket number of a record | string | `servicenow ticket sysid` `servicenow ticket number` |
**is_sys_id** | optional | Whether the value provided in the ID parameter is SYS ID or ticket number | boolean | |

#### Action Output

DATA PATH | TYPE | CONTAINS | EXAMPLE VALUES
--------- | ---- | -------- | --------------
action_result.status | string | | success failure |
action_result.message | string | | |
action_result.parameter.table | string | `servicenow table` | |
action_result.parameter.id | string | `servicenow ticket sysid` `servicenow ticket number` | |
action_result.parameter.is_sys_id | boolean | | |
action_result.data.\*.number | string | `servicenow ticket number` | INC0000001 |
action_result.data.\*.description | string | | User can't access email on mail.company.com.<br> |
action_result.data.\*.short_description | string | | phapp_servicenow_update, Run file reputation actions only |
action_result.data.\*.sys_id | string | `servicenow ticket sysid` `md5` | |
action_result.data.\*.severity | string | | 1 |
action_result.data.\*.priority | string | | 1 |
action_result.data.\*.opened_at | string | | 2018-02-07 23:09:51 |
action_result.data.\*.closed_at | string | | 2018-02-08 23:10:06 |
action_result.data.\*.assigned_to.link | string | `url` | |
action_result.data.\*.assigned_to.value | string | `md5` | |
action_result.data.\*.assignment_group.link | string | `url` | |
action_result.data.\*.assignment_group.value | string | `md5` | |
action_result.data.\*.business_service.link | string | | |
action_result.data.\*.business_service.value | string | | |
action_result.data.\*.caller_id.link | string | `url` | |
action_result.data.\*.caller_id.value | string | `md5` | |
action_result.data.\*.ci | string | | |
action_result.data.\*.company.link | string | `url` | |
action_result.data.\*.company.value | string | `md5` | |
action_result.data.\*.location.link | string | `url` | |
action_result.data.\*.location.value | string | `md5` | |
action_result.data.\*.opened_by.link | string | `url` | |
action_result.data.\*.opened_by.value | string | `md5` | |
action_result.data.\*.resolved_by.link | string | `url` | |
action_result.data.\*.resolved_by.value | string | `md5` | |
action_result.data.\*.request_item | string | | |
action_result.data.\*.acquisition_method | string | | |
action_result.data.\*.active | string | | false |
action_result.data.\*.activity_due | string | | |
action_result.data.\*.additional_assignee_list | string | | |
action_result.data.\*.approval | string | | |
action_result.data.\*.approval_history | string | | |
action_result.data.\*.approval_set | string | | |
action_result.data.\*.asset_tag | string | | |
action_result.data.\*.asset_tracking_strategy | string | | leave_to_category |
action_result.data.\*.assigned | string | | |
action_result.data.\*.assigned_condition | string | | |
action_result.data.\*.attachment_details.\*.average_image_color | string | | |
action_result.data.\*.attachment_details.\*.chunk_size_bytes | string | | 734003 |
action_result.data.\*.attachment_details.\*.compressed | string | | |
action_result.data.\*.attachment_details.\*.content_type | string | | |
action_result.data.\*.attachment_details.\*.download_link | string | | |
action_result.data.\*.attachment_details.\*.file_name | string | | |
action_result.data.\*.attachment_details.\*.hash | string | | |
action_result.data.\*.attachment_details.\*.image_height | string | | |
action_result.data.\*.attachment_details.\*.image_width | string | | |
action_result.data.\*.attachment_details.\*.size_bytes | string | | |
action_result.data.\*.attachment_details.\*.size_compressed | string | | |
action_result.data.\*.attachment_details.\*.state | string | | available |
action_result.data.\*.attachment_details.\*.sys_created_by | string | | |
action_result.data.\*.attachment_details.\*.sys_created_on | string | | |
action_result.data.\*.attachment_details.\*.sys_id | string | | |
action_result.data.\*.attachment_details.\*.sys_mod_count | string | | |
action_result.data.\*.attachment_details.\*.sys_tags | string | | |
action_result.data.\*.attachment_details.\*.sys_updated_by | string | | |
action_result.data.\*.attachment_details.\*.sys_updated_on | string | | |
action_result.data.\*.attachment_details.\*.table_name | string | | |
action_result.data.\*.attachment_details.\*.table_sys_id | string | | |
action_result.data.\*.barcode | string | | G73SW-XN2 |
action_result.data.\*.beneficiary | string | | |
action_result.data.\*.bundle | string | | false |
action_result.data.\*.business_duration | string | | 1970-01-22 21:46:21 |
action_result.data.\*.business_stc | string | | 1892781 |
action_result.data.\*.calendar_duration | string | | 1970-04-02 20:46:21 |
action_result.data.\*.calendar_stc | string | | 7937181 |
action_result.data.\*.category | string | | network |
action_result.data.\*.caused_by | string | | |
action_result.data.\*.certified | string | | false |
action_result.data.\*.checked_in | string | | |
action_result.data.\*.checked_out | string | | |
action_result.data.\*.child_incidents | string | | |
action_result.data.\*.closed_by.link | string | `url` | |
action_result.data.\*.closed_by.value | string | `md5` | |
action_result.data.\*.close_code | string | | Closed/Resolved by Caller |
action_result.data.\*.close_notes | string | | Closed before close notes were made mandatory<br> |
action_result.data.\*.cmdb_ci.link | string | `url` | |
action_result.data.\*.cmdb_ci.value | string | `md5` | |
action_result.data.\*.cmdb_ci_class | string | | |
action_result.data.\*.cmdb_model_category | string | | |
action_result.data.\*.comments | string | | |
action_result.data.\*.comments_and_work_notes | string | | |
action_result.data.\*.contact_type | string | | |
action_result.data.\*.correlation_display | string | | |
action_result.data.\*.correlation_id | string | | |
action_result.data.\*.cost | string | | 0 |
action_result.data.\*.cost_center | string | | |
action_result.data.\*.delivery_date | string | | |
action_result.data.\*.delivery_plan | string | | |
action_result.data.\*.delivery_task | string | | |
action_result.data.\*.department | string | | |
action_result.data.\*.depreciated_amount | string | | 0 |
action_result.data.\*.depreciation_date | string | | |
action_result.data.\*.depreciation | string | | |
action_result.data.\*.display_name | string | | |
action_result.data.\*.disposal_reason | string | | |
action_result.data.\*.due | string | | |
action_result.data.\*.due_date | string | | |
action_result.data.\*.due_in | string | | |
action_result.data.\*.entitlement_condition | string | | |
action_result.data.\*.escalation | string | | 0 |
action_result.data.\*.expected_start | string | | |
action_result.data.\*.expenditure_type | string | | |
action_result.data.\*.flow_rate | string | | |
action_result.data.\*.follow_up | string | | |
action_result.data.\*.full_name | string | | |
action_result.data.\*.gl_account | string | | |
action_result.data.\*.group_list | string | | |
action_result.data.\*.hold_reason | string | | |
action_result.data.\*.impact | string | | 1 |
action_result.data.\*.incident_state | string | | 7 |
action_result.data.\*.install_date | string | | |
action_result.data.\*.install_status | string | | 1 |
action_result.data.\*.invoice_number | string | | |
action_result.data.\*.is_merged_license | string | | false |
action_result.data.\*.justification | string | | |
action_result.data.\*.knowledge | string | | false |
action_result.data.\*.lease_id | string | | |
action_result.data.\*.license_key | string | | |
action_result.data.\*.made_sla | string | | false |
action_result.data.\*.main_component | string | | |
action_result.data.\*.managed_by | string | | |
action_result.data.\*.manufacturer.link | string | | |
action_result.data.\*.manufacturer.value | string | | |
action_result.data.\*.merged_into | string | | |
action_result.data.\*.model.link | string | | |
action_result.data.\*.model.value | string | | |
action_result.data.\*.model_category.link | string | | |
action_result.data.\*.model_category.value | string | | |
action_result.data.\*.model_number | string | | G73SW-XN2 |
action_result.data.\*.name | string | | G Series |
action_result.data.\*.notify | string | | 1 |
action_result.data.\*.old_status | string | | |
action_result.data.\*.old_substatus | string | | |
action_result.data.\*.order | string | | |
action_result.data.\*.order_date | string | | |
action_result.data.\*.owned_by | string | | |
action_result.data.\*.owner | string | | |
action_result.data.\*.parent | string | | |
action_result.data.\*.parent_incident | string | | |
action_result.data.\*.problem_id.link | string | `url` | |
action_result.data.\*.problem_id.value | string | `md5` | |
action_result.data.\*.picture | string | | |
action_result.data.\*.po_number | string | | |
action_result.data.\*.power_consumption | string | | |
action_result.data.\*.pre_allocated | string | | false |
action_result.data.\*.product_catalog_item.link | string | | |
action_result.data.\*.product_catalog_item.value | string | | |
action_result.data.\*.purchase_date | string | | |
action_result.data.\*.quantity | string | | 1 |
action_result.data.\*.rack_units | string | | 1 |
action_result.data.\*.reassignment_count | string | | 1 |
action_result.data.\*.reopen_count | string | | |
action_result.data.\*.reopened_by | string | | |
action_result.data.\*.reopened_time | string | | |
action_result.data.\*.request_line | string | | |
action_result.data.\*.resale_price | string | | 0 |
action_result.data.\*.reserved_for | string | | |
action_result.data.\*.residual | string | | 0 |
action_result.data.\*.residual_date | string | | |
action_result.data.\*.resolved_at | string | | 2018-05-10 19:56:12 |
action_result.data.\*.retired | string | | |
action_result.data.\*.retirement_date | string | | |
action_result.data.\*.rfc | string | | |
action_result.data.\*.rights | string | | 600 |
action_result.data.\*.salvage_value | string | | 0 |
action_result.data.\*.serial_number | string | | |
action_result.data.\*.service_offering | string | | |
action_result.data.\*.skip_sync | string | | false |
action_result.data.\*.sla | string | | |
action_result.data.\*.sla_due | string | | |
action_result.data.\*.sound_power | string | | |
action_result.data.\*.state | string | | 7 |
action_result.data.\*.status | string | | In Production |
action_result.data.\*.stockroom.link | string | | |
action_result.data.\*.stockroom.value | string | | |
action_result.data.\*.subcategory | string | | |
action_result.data.\*.substatus | string | | |
action_result.data.\*.support_group | string | | |
action_result.data.\*.supported_by | string | | |
action_result.data.\*.sys_class_name | string | | incident |
action_result.data.\*.sys_created_by | string | | pat |
action_result.data.\*.sys_created_on | string | | 2016-09-08 18:24:13 |
action_result.data.\*.sys_domain.link | string | `url` | |
action_result.data.\*.sys_domain.value | string | | |
action_result.data.\*.sys_domain_path | string | `domain` | / |
action_result.data.\*.sys_mod_count | string | | 22 |
action_result.data.\*.sys_tags | string | | |
action_result.data.\*.sys_updated_by | string | | admin |
action_result.data.\*.sys_updated_on | string | | 2018-11-21 05:51:32 |
action_result.data.\*.time_worked | string | | |
action_result.data.\*.type | string | | Generic |
action_result.data.\*.u_short_description | string | | |
action_result.data.\*.upon_approval | string | | |
action_result.data.\*.upon_reject | string | | |
action_result.data.\*.urgency | string | | 1 |
action_result.data.\*.user_input | string | | |
action_result.data.\*.vendor.link | string | | |
action_result.data.\*.vendor.value | string | | |
action_result.data.\*.warranty_expiration | string | | |
action_result.data.\*.watch_list | string | | |
action_result.data.\*.weight | string | | |
action_result.data.\*.work_end | string | | |
action_result.data.\*.work_notes | string | | |
action_result.data.\*.work_notes_list | string | | |
action_result.data.\*.work_start | string | | |
action_result.data.\*.comments_section.\* | string | | |
action_result.data.\*.worknotes_section.\* | string | | |
action_result.summary.queried_ticket_id | string | `servicenow ticket sysid` `md5` | |
summary.total_objects | numeric | | 1 |
summary.total_objects_successful | numeric | | 1 |

## action: 'get variables'

Get variables for a ticket/record

Type: **investigate** <br>
Read only: **True**

The System ID for this action can be obtained by the below steps. Navigate to ServiceNow platform and enter sc_item_option_mtom.LIST in the search panel in the left navigation pane. This opens the list of variables in a new tab. Click on the Parent Item and it will open the Requested Item page. Click on the Options menu available in the top-left corner of the page and select the 'Copy sys_id' option to copy the required System ID.

#### Action Parameters

PARAMETER | REQUIRED | DESCRIPTION | TYPE | CONTAINS
--------- | -------- | ----------- | ---- | --------
**sys_id** | required | Request Item System ID | string | `servicenow item sys id` `md5` |

#### Action Output

DATA PATH | TYPE | CONTAINS | EXAMPLE VALUES
--------- | ---- | -------- | --------------
action_result.status | string | | success failure |
action_result.message | string | | |
action_result.parameter.sys_id | string | `servicenow item sys id` `md5` | |
action_result.data.\*.Additional software requirements | string | | |
action_result.data.\*.Adobe Acrobat | string | | |
action_result.data.\*.Adobe Photoshop | string | | |
action_result.data.\*.Optional Software | string | | |
action_result.summary.num_variables | numeric | | 1 2 5 |
summary.total_objects | numeric | | 1 |
summary.total_objects_successful | numeric | | 1 |

## action: 'list categories'

Get a list of service categories

Type: **investigate** <br>
Read only: **True**

#### Action Parameters

PARAMETER | REQUIRED | DESCRIPTION | TYPE | CONTAINS
--------- | -------- | ----------- | ---- | --------
**max_results** | optional | Max number of categories to return | numeric | |

#### Action Output

DATA PATH | TYPE | CONTAINS | EXAMPLE VALUES
--------- | ---- | -------- | --------------
action_result.status | string | | success failure |
action_result.message | string | | |
action_result.parameter.max_results | numeric | | |
action_result.data.\*.title | string | | Template Management Hardware Software |
action_result.data.\*.sys_id | string | `servicenow category sys id` `md5` | |
action_result.data.\*.sc_catalog.link | string | `url` | |
action_result.data.\*.sc_catalog.value | string | `servicenow catalog sys id` `md5` | |
action_result.data.\*.description | string | | Propose a new Standard Change Template. Modify or Retire an existing Standard Change Template. |
action_result.data.\*.active | string | | true false |
action_result.data.\*.order | string | | 0 1 2 |
action_result.data.\*.sys_created_on | string | | 2015-06-24 04:53:17 |
action_result.data.\*.sys_updated_on | string | | 2015-06-24 04:54:20 |
action_result.data.\*.entitlement_script | string | | |
action_result.data.\*.header_icon | string | | |
action_result.data.\*.homepage_image | string | | |
action_result.data.\*.homepage_renderer.link | string | `url` | |
action_result.data.\*.homepage_renderer.value | string | `md5` | |
action_result.data.\*.icon | string | | |
action_result.data.\*.image | string | | |
action_result.data.\*.location | string | | |
action_result.data.\*.mobile_hide_description | string | | false true |
action_result.data.\*.mobile_picture | string | | |
action_result.data.\*.mobile_subcategory_render_type | string | | list |
action_result.data.\*.module.link | string | | |
action_result.data.\*.module.value | string | | |
action_result.data.\*.parent.link | string | `url` | |
action_result.data.\*.parent.value | string | `md5` | |
action_result.data.\*.roles | string | | |
action_result.data.\*.show_in_cms | string | | false true |
action_result.data.\*.sys_class_name | string | | sc_category |
action_result.data.\*.sys_created_by | string | | admin system |
action_result.data.\*.sys_mod_count | string | | 0 1 2 |
action_result.data.\*.sys_name | string | | Template Management Hardware Software |
action_result.data.\*.sys_package.link | string | `url` | |
action_result.data.\*.sys_package.value | string | `md5` | |
action_result.data.\*.sys_policy | string | | |
action_result.data.\*.sys_scope.link | string | `url` | |
action_result.data.\*.sys_scope.value | string | | |
action_result.data.\*.sys_tags | string | | |
action_result.data.\*.sys_update_name | string | | sc_category_00728916937002002dcef157b67ffb6d |
action_result.data.\*.sys_updated_by | string | | admin system |
action_result.summary.categories_returned | numeric | | 5 10 50 |
summary.total_objects | numeric | | 1 |
summary.total_objects_successful | numeric | | 1 |

## action: 'list service catalogs'

Get a list of catalogs

Type: **investigate** <br>
Read only: **True**

#### Action Parameters

PARAMETER | REQUIRED | DESCRIPTION | TYPE | CONTAINS
--------- | -------- | ----------- | ---- | --------
**max_results** | optional | Max number of service catalogs to return | numeric | |

#### Action Output

DATA PATH | TYPE | CONTAINS | EXAMPLE VALUES
--------- | ---- | -------- | --------------
action_result.status | string | | success failure |
action_result.message | string | | |
action_result.parameter.max_results | numeric | | |
action_result.data.\*.title | string | | test_catalog |
action_result.data.\*.description | string | | |
action_result.data.\*.active | string | | true |
action_result.data.\*.sys_id | string | `servicenow catalog sys id` `md5` | |
action_result.data.\*.background_color | string | | white |
action_result.data.\*.sys_created_on | string | | 2019-10-11 06:12:27 |
action_result.data.\*.sys_updated_on | string | | 2019-10-11 06:12:27 |
action_result.data.\*.desktop_continue_shopping | string | | |
action_result.data.\*.desktop_home_page | string | | |
action_result.data.\*.desktop_image | string | | |
action_result.data.\*.editors | string | | |
action_result.data.\*.enable_wish_list | string | | false |
action_result.data.\*.manager | string | | |
action_result.data.\*.sys_class_name | string | | sc_catalog |
action_result.data.\*.sys_created_by | string | | admin |
action_result.data.\*.sys_mod_count | string | | 0 |
action_result.data.\*.sys_name | string | | test_catalog |
action_result.data.\*.sys_policy | string | | |
action_result.data.\*.sys_tags | string | | |
action_result.data.\*.sys_update_name | string | | |
action_result.data.\*.sys_updated_by | string | | admin |
action_result.data.\*.sys_package.link | string | `url` | |
action_result.data.\*.sys_package.value | string | `md5` | |
action_result.data.\*.sys_scope.link | string | `url` | |
action_result.data.\*.sys_scope.value | string | | |
action_result.summary.service_catalogs_returned | numeric | | 2 |
summary.total_objects | numeric | | 1 |
summary.total_objects_successful | numeric | | 1 |

## action: 'list services'

Get a list of items

Type: **investigate** <br>
Read only: **True**

The 'search text' parameter will search the text in the 'Name', 'Display Name', 'Short Description', and 'Description' fields of an item.

#### Action Parameters

PARAMETER | REQUIRED | DESCRIPTION | TYPE | CONTAINS
--------- | -------- | ----------- | ---- | --------
**catalog_sys_id** | optional | SYS ID of a catalog | string | `servicenow catalog sys id` `md5` |
**category_sys_id** | optional | SYS ID of a category | string | `servicenow category sys id` `md5` |
**search_text** | optional | Text pattern to search over | string | |
**max_results** | optional | Max number of items to return | numeric | |

#### Action Output

DATA PATH | TYPE | CONTAINS | EXAMPLE VALUES
--------- | ---- | -------- | --------------
action_result.status | string | | success failure |
action_result.message | string | | |
action_result.parameter.catalog_sys_id | string | `servicenow catalog sys id` `md5` | |
action_result.parameter.category_sys_id | string | `servicenow category sys id` `md5` | |
action_result.parameter.search_text | string | | |
action_result.parameter.max_results | numeric | | |
action_result.data.\*.category.link | string | `url` | |
action_result.data.\*.category.value | string | `md5` | |
action_result.data.\*.name | string | | Retire a Standard Change Template |
action_result.data.\*.short_description | string | | |
action_result.data.\*.sys_id | string | `md5` | |
action_result.data.\*.catalogs.\* | string | `md5` | |
action_result.data.\*.active | string | | true |
action_result.data.\*.availability | string | | on_desktop |
action_result.data.\*.billable | string | | false |
action_result.data.\*.cost | string | | 0 |
action_result.data.\*.custom_cart | string | | |
action_result.data.\*.delivery_plan_script | string | | |
action_result.data.\*.delivery_time | string | | 1970-01-03 00:00:00 |
action_result.data.\*.description | string | | <p class="p1"><font size="2"><span class="s1">Request an existing Standard Change Template is made unavailable when it is no longer required or no longer acceptable as a Standard Change. This will be confirmed by your Change Management team.</span></font></p> |
action_result.data.\*.display_price_property | string | | non_zero |
action_result.data.\*.entitlement_script | string | | |
action_result.data.\*.group | string | | |
action_result.data.\*.hide_sp | string | | true |
action_result.data.\*.icon | string | | |
action_result.data.\*.ignore_price | string | | true |
action_result.data.\*.image | string | | |
action_result.data.\*.list_price | string | | 0 |
action_result.data.\*.location | string | | |
action_result.data.\*.mandatory_attachment | string | | false |
action_result.data.\*.meta | string | | |
action_result.data.\*.mobile_hide_price | string | | false |
action_result.data.\*.mobile_picture | string | | |
action_result.data.\*.mobile_picture_type | string | | use_desktop_picture |
action_result.data.\*.no_attachment_v2 | string | | false |
action_result.data.\*.no_cart | string | | false |
action_result.data.\*.no_cart_v2 | string | | false |
action_result.data.\*.no_delivery_time_v2 | string | | false |
action_result.data.\*.no_order | string | | false |
action_result.data.\*.no_order_now | string | | false |
action_result.data.\*.no_proceed_checkout | string | | false |
action_result.data.\*.no_quantity | string | | false |
action_result.data.\*.no_quantity_v2 | string | | false |
action_result.data.\*.no_search | string | | false |
action_result.data.\*.no_wishlist_v2 | string | | false |
action_result.data.\*.omit_price | string | | false |
action_result.data.\*.order | string | | 30 |
action_result.data.\*.ordered_item_link | string | | |
action_result.data.\*.picture | string | | |
action_result.data.\*.preview | string | | JavaScript: popupOpenStandard("com.glideapp.servicecatalog_cat_item_view.do?v=1&sysparm_id=011f117a9f3002002920bde8132e7020&sysparm_preview=true", "summary"); |
action_result.data.\*.price | string | | 0 |
action_result.data.\*.recurring_frequency | string | | |
action_result.data.\*.recurring_price | string | | 0 |
action_result.data.\*.request_method | string | | |
action_result.data.\*.roles | string | | |
action_result.data.\*.sc_catalogs | string | `md5` | |
action_result.data.\*.sc_ic_item_staging | string | | |
action_result.data.\*.sc_ic_version | string | | |
action_result.data.\*.show_variable_help_on_load | string | | false |
action_result.data.\*.start_closed | string | | false |
action_result.data.\*.sys_class_name | string | | sc_cat_item_producer |
action_result.data.\*.sys_created_by | string | | admin |
action_result.data.\*.sys_created_on | string | | 2015-06-25 20:19:46 |
action_result.data.\*.sys_mod_count | string | | 21 |
action_result.data.\*.sys_name | string | | Retire a Standard Change Template |
action_result.data.\*.sys_policy | string | | |
action_result.data.\*.sys_tags | string | | |
action_result.data.\*.sys_update_name | string | | sc_cat_item_producer_011f117a9f3002002920bde8132e7020 |
action_result.data.\*.sys_updated_by | string | | admin |
action_result.data.\*.sys_updated_on | string | | 2017-11-02 22:38:21 |
action_result.data.\*.type | string | | item |
action_result.data.\*.use_sc_layout | string | | true |
action_result.data.\*.visible_bundle | string | | true |
action_result.data.\*.visible_guide | string | | true |
action_result.data.\*.visible_standalone | string | | true |
action_result.data.\*.delivery_plan.link | string | `url` | |
action_result.data.\*.delivery_plan.value | string | `md5` | |
action_result.data.\*.model.link | string | | |
action_result.data.\*.model.value | string | | |
action_result.data.\*.sys_package.link | string | `url` | |
action_result.data.\*.sys_package.value | string | `md5` | |
action_result.data.\*.sys_scope.link | string | `url` | |
action_result.data.\*.sys_scope.value | string | | |
action_result.data.\*.template.link | string | | |
action_result.data.\*.template.value | string | | |
action_result.data.\*.vendor.link | string | | |
action_result.data.\*.vendor.value | string | | |
action_result.data.\*.workflow.link | string | | |
action_result.data.\*.workflow.value | string | | |
action_result.summary.services_returned | numeric | | 3 |
summary.total_objects | numeric | | 1 |
summary.total_objects_successful | numeric | | 1 |

## action: 'list tickets'

Get a list of tickets/records

Type: **investigate** <br>
Read only: **True**

Steps for getting the required filter query are as follows: In the ServiceNow instance, navigate to the required table's page. Create the query in the ServiceNow UI. On the top-left corner of the page, right-click on the query string and select the 'Copy query' option to copy the required query string. This query string can be further used or modified as per the user's need to provide in the filter parameter of the action. If the <b>table</b> value is not specified, the action defaults to the <b>incident</b>. If the <b>max_results</b> value is not specified, the action defaults to <b>100</b>. For specifying and getting the filter to work correctly, below is the criteria for the date-time fields: <ul><li>If the user provides date-time filter based on local timezone as selected on the ServiceNow settings, follow the syntax i.e. sys_created_on>javascript:gs.dateGenerate('YYYY-MM-DD','HH:mm:SS'). </li> <li>If the user provides a date-time filter based on GMT/UTC timezone, follow the syntax i.e. sys_created_on>YYYY-MM-DD HH:mm:SS.</li></ul>

#### Action Parameters

PARAMETER | REQUIRED | DESCRIPTION | TYPE | CONTAINS
--------- | -------- | ----------- | ---- | --------
**filter** | optional | Filter to use with action separated by '^' (e.g. description=This is a test^assigned_to=john.smith) | string | |
**table** | optional | Table to query | string | `servicenow table` |
**max_results** | optional | Max number of records to return | numeric | |

#### Action Output

DATA PATH | TYPE | CONTAINS | EXAMPLE VALUES
--------- | ---- | -------- | --------------
action_result.status | string | | success failure |
action_result.message | string | | |
action_result.parameter.filter | string | | |
action_result.parameter.table | string | `servicenow table` | |
action_result.parameter.max_results | numeric | | |
action_result.data.\*.number | string | `servicenow ticket number` | INC0000001 |
action_result.data.\*.description | string | | User can't access email on mail.company.com.<br> |
action_result.data.\*.short_description | string | | phapp_servicenow_update, Run file reputation actions only |
action_result.data.\*.sys_id | string | `servicenow ticket sysid` `md5` | |
action_result.data.\*.severity | string | | 1 |
action_result.data.\*.priority | string | | 1 |
action_result.data.\*.opened_at | string | | 2018-02-07 23:09:51 |
action_result.data.\*.closed_at | string | | 2018-02-08 23:10:06 |
action_result.data.\*.active | string | | false |
action_result.data.\*.assigned_to.link | string | `url` | |
action_result.data.\*.assigned_to.value | string | `md5` | |
action_result.data.\*.assignment_group.link | string | `url` | |
action_result.data.\*.assignment_group.value | string | `md5` | |
action_result.data.\*.business_service.link | string | `url` | |
action_result.data.\*.business_service.value | string | `md5` | |
action_result.data.\*.caller_id.link | string | `url` | |
action_result.data.\*.caller_id.value | string | `md5` | |
action_result.data.\*.ci | string | | |
action_result.data.\*.cmdb_ci.link | string | `url` | |
action_result.data.\*.cmdb_ci.value | string | `md5` | |
action_result.data.\*.company.link | string | `url` | |
action_result.data.\*.company.value | string | `md5` | |
action_result.data.\*.activity_due | string | | |
action_result.data.\*.additional_assignee_list | string | | |
action_result.data.\*.approval | string | | |
action_result.data.\*.approval_history | string | | |
action_result.data.\*.approval_set | string | | |
action_result.data.\*.business_duration | string | | 1970-01-22 21:46:21 |
action_result.data.\*.business_stc | string | | 1892781 |
action_result.data.\*.calendar_duration | string | | 1970-04-02 20:46:21 |
action_result.data.\*.calendar_stc | string | | 7937181 |
action_result.data.\*.category | string | | network |
action_result.data.\*.caused_by | string | | |
action_result.data.\*.child_incidents | string | | |
action_result.data.\*.closed_by.link | string | `url` | |
action_result.data.\*.closed_by.value | string | `md5` | |
action_result.data.\*.close_code | string | | Closed/Resolved by Caller |
action_result.data.\*.close_notes | string | | Closed before close notes were made mandatory<br> |
action_result.data.\*.comments | string | | |
action_result.data.\*.comments_and_work_notes | string | | |
action_result.data.\*.contact_type | string | | |
action_result.data.\*.correlation_display | string | | |
action_result.data.\*.correlation_id | string | | |
action_result.data.\*.delivery_plan | string | | |
action_result.data.\*.delivery_task | string | | |
action_result.data.\*.due_date | string | | |
action_result.data.\*.escalation | string | | 0 |
action_result.data.\*.expected_start | string | | |
action_result.data.\*.follow_up | string | | |
action_result.data.\*.group_list | string | | |
action_result.data.\*.hold_reason | string | | |
action_result.data.\*.impact | string | | 1 |
action_result.data.\*.incident_state | string | | 7 |
action_result.data.\*.knowledge | string | | false |
action_result.data.\*.location.link | string | `url` | |
action_result.data.\*.location.value | string | `md5` | |
action_result.data.\*.made_sla | string | | false |
action_result.data.\*.notify | string | | 1 |
action_result.data.\*.opened_by.link | string | `url` | |
action_result.data.\*.opened_by.value | string | `md5` | |
action_result.data.\*.order | string | | |
action_result.data.\*.parent | string | | |
action_result.data.\*.parent_incident.link | string | | |
action_result.data.\*.parent_incident.value | string | | |
action_result.data.\*.problem_id.link | string | `url` | |
action_result.data.\*.problem_id.value | string | `md5` | |
action_result.data.\*.reassignment_count | string | | 1 |
action_result.data.\*.reopen_count | string | | |
action_result.data.\*.reopened_by | string | | |
action_result.data.\*.reopened_time | string | | |
action_result.data.\*.request_item.link | string | | |
action_result.data.\*.request_item.value | string | | |
action_result.data.\*.resolved_at | string | | 2018-05-10 19:56:12 |
action_result.data.\*.resolved_by.link | string | `url` | |
action_result.data.\*.resolved_by.value | string | `md5` | |
action_result.data.\*.rfc.link | string | `url` | |
action_result.data.\*.rfc.value | string | `md5` | |
action_result.data.\*.sc_item_option | string | | |
action_result.data.\*.service_offering | string | | |
action_result.data.\*.sla_due | string | | |
action_result.data.\*.state | string | | 7 |
action_result.data.\*.subcategory | string | | |
action_result.data.\*.sys_class_name | string | | incident |
action_result.data.\*.sys_created_by | string | | pat |
action_result.data.\*.sys_created_on | string | | 2016-09-08 18:24:13 |
action_result.data.\*.sys_domain.link | string | `url` | |
action_result.data.\*.sys_domain.value | string | | |
action_result.data.\*.sys_domain_path | string | `domain` | / |
action_result.data.\*.sys_mod_count | string | | 22 |
action_result.data.\*.sys_tags | string | | |
action_result.data.\*.sys_updated_by | string | | admin |
action_result.data.\*.sys_updated_on | string | | 2018-11-21 05:51:32 |
action_result.data.\*.time_worked | string | | |
action_result.data.\*.u_short_description | string | | |
action_result.data.\*.upon_approval | string | | |
action_result.data.\*.upon_reject | string | | |
action_result.data.\*.urgency | string | | 1 |
action_result.data.\*.user_input | string | | |
action_result.data.\*.watch_list | string | | |
action_result.data.\*.work_end | string | | |
action_result.data.\*.work_notes | string | | |
action_result.data.\*.work_notes_list | string | | |
action_result.data.\*.work_start | string | | |
action_result.summary.total_tickets | numeric | | 10 50 100 |
summary.total_objects | numeric | | 1 |
summary.total_objects_successful | numeric | | 1 |

## action: 'make request'

Execute an arbitrary HTTP request against the ServiceNow instance.

Type: **generic** <br>
Read only: **False**

'make request' action for the app. Used to handle arbitrary HTTP requests with the app's asset

#### Action Parameters

PARAMETER | REQUIRED | DESCRIPTION | TYPE | CONTAINS
--------- | -------- | ----------- | ---- | --------
**http_method** | optional | The HTTP method to use for the request. | string | |
**endpoint** | required | ServiceNow API endpoint path appended to the base URL. Do not include the base URL itself. Examples: '/api/now/table/incident' | string | |
**headers** | optional | The headers to send with the request (JSON object). An example is {'Content-Type': 'application/json'} | string | |
**query_parameters** | optional | Parameters to append to the URL (JSON object or query string). An example is ?key=value&key2=value2 | string | |
**body** | optional | The request body to send. When Content-Type contains 'json', this must be a JSON object. For other content types, the body is sent as raw text. | string | |
**timeout** | optional | The timeout for the request in seconds. | numeric | |
**verify_ssl** | optional | Whether to verify the SSL certificate. | boolean | |

#### Action Output

DATA PATH | TYPE | CONTAINS | EXAMPLE VALUES
--------- | ---- | -------- | --------------
action_result.status | string | | success failure |
action_result.message | string | | |
action_result.parameter.http_method | string | | |
action_result.parameter.endpoint | string | | |
action_result.parameter.headers | string | | |
action_result.parameter.query_parameters | string | | |
action_result.parameter.body | string | | |
action_result.parameter.timeout | numeric | | |
action_result.parameter.verify_ssl | boolean | | |
action_result.data.\*.status_code | numeric | | 200 404 500 |
action_result.data.\*.response_body | string | | {"key": "value"} |
summary.total_objects | numeric | | 1 |
summary.total_objects_successful | numeric | | 1 |

## action: 'on poll'

Ingest ServiceNow records as SOAR containers and optional IOC artifacts.

Type: **ingest** <br>
Read only: **True**

Callback action for the on_poll ingest functionality

#### Action Parameters

PARAMETER | REQUIRED | DESCRIPTION | TYPE | CONTAINS
--------- | -------- | ----------- | ---- | --------
**start_time** | optional | Start of time range, in epoch time (milliseconds). | numeric | |
**end_time** | optional | End of time range, in epoch time (milliseconds). | numeric | |
**container_count** | optional | Maximum number of container records to query for. | numeric | |
**artifact_count** | optional | Maximum number of artifact records to query for. | numeric | |
**container_id** | optional | Comma-separated list of container IDs to limit the ingestion to. | string | |

#### Action Output

No Output

## action: 'query users'

Gets user data according to the specified query, username, or system ID

Type: **investigate** <br>
Read only: **True**

#### Action Parameters

PARAMETER | REQUIRED | DESCRIPTION | TYPE | CONTAINS
--------- | -------- | ----------- | ---- | --------
**query** | optional | The query to run. e.g. sysparm_query=user_name=admin | string | |
**user_id** | optional | Query by user system ID | string | |
**username** | optional | Query by username | string | |
**max_results** | optional | Max number of records to return | numeric | |

#### Action Output

DATA PATH | TYPE | CONTAINS | EXAMPLE VALUES
--------- | ---- | -------- | --------------
action_result.status | string | | success failure |
action_result.message | string | | |
action_result.parameter.query | string | | |
action_result.parameter.user_id | string | | |
action_result.parameter.username | string | | |
action_result.parameter.max_results | numeric | | |
action_result.data.\*.user_name | string | | admin |
action_result.data.\*.name | string | | System Administrator |
action_result.data.\*.email | string | `email` | abc@pqr.us |
action_result.data.\*.active | string | | true |
action_result.data.\*.title | string | | System Administrator |
action_result.data.\*.first_name | string | | System |
action_result.data.\*.last_name | string | | Administrator |
action_result.data.\*.sys_id | string | `md5` | |
action_result.data.\*.last_login | string | | 2022-06-24 |
action_result.data.\*.avatar | string | `md5` | |
action_result.data.\*.building | string | | |
action_result.data.\*.calendar_integration | string | | 1 |
action_result.data.\*.city | string | | |
action_result.data.\*.company | string | | |
action_result.data.\*.cost_center | string | | |
action_result.data.\*.department.link | string | `url` | |
action_result.data.\*.department.value | string | `md5` | |
action_result.data.\*.country | string | | |
action_result.data.\*.date_format | string | | |
action_result.data.\*.default_perspective | string | | |
action_result.data.\*.employee_number | string | | |
action_result.data.\*.enable_multifactor_authn | string | | false |
action_result.data.\*.failed_attempts | string | | 0 |
action_result.data.\*.gender | string | | |
action_result.data.\*.home_phone | string | | |
action_result.data.\*.internal_integration_user | string | | false |
action_result.data.\*.introduction | string | | |
action_result.data.\*.last_login_time | string | | 2022-06-24 22:32:15 |
action_result.data.\*.ldap_server | string | | |
action_result.data.\*.location | string | | |
action_result.data.\*.locked_out | string | | false |
action_result.data.\*.manager | string | | |
action_result.data.\*.middle_name | string | | |
action_result.data.\*.mobile_phone | string | | |
action_result.data.\*.notification | string | | 2 |
action_result.data.\*.password_needs_reset | string | | false |
action_result.data.\*.phone | string | | |
action_result.data.\*.photo | string | | |
action_result.data.\*.preferred_language | string | | |
action_result.data.\*.roles | string | | admin |
action_result.data.\*.schedule | string | | |
action_result.data.\*.source | string | | |
action_result.data.\*.state | string | | |
action_result.data.\*.street | string | | |
action_result.data.\*.sys_class_name | string | | sys_user |
action_result.data.\*.sys_created_by | string | | fred.luddy |
action_result.data.\*.sys_created_on | string | | 2007-07-03 18:48:47 |
action_result.data.\*.sys_domain_path | string | `domain` | |
action_result.data.\*.sys_mod_count | string | | 110 |
action_result.data.\*.sys_tags | string | | |
action_result.data.\*.sys_updated_by | string | | system |
action_result.data.\*.sys_updated_on | string | | 2022-06-24 22:32:28 |
action_result.data.\*.time_format | string | | |
action_result.data.\*.time_zone | string | | |
action_result.data.\*.vip | string | | false |
action_result.data.\*.web_service_access_only | string | | false |
action_result.data.\*.zip | string | | |
action_result.data.\*.sys_domain.link | string | `url` | |
action_result.data.\*.sys_domain.value | string | | |
action_result.summary.total_users | numeric | | 1 |
summary.total_objects | numeric | | 1 |
summary.total_objects_successful | numeric | | 1 |

## action: 'request catalog item'

Requests a catalog item

Type: **generic** <br>
Read only: **False**

Order an item from the ServiceNow Service Catalog. Each catalog item has a set of variables which can be passed in as a JSON-formatted dictionary. Use the <b>get variables</b> action to get the list of variables that can be set for a given item. Use the <b>describe catalog item</b> action to get the list of mandatory variables.

#### Action Parameters

PARAMETER | REQUIRED | DESCRIPTION | TYPE | CONTAINS
--------- | -------- | ----------- | ---- | --------
**sys_id** | required | SYS ID of an item | string | `servicenow item sys id` `md5` |
**variables** | optional | JSON containing variables values | string | |
**quantity** | required | Number of items to request | numeric | |

#### Action Output

DATA PATH | TYPE | CONTAINS | EXAMPLE VALUES
--------- | ---- | -------- | --------------
action_result.status | string | | success failure |
action_result.message | string | | |
action_result.parameter.sys_id | string | `servicenow item sys id` `md5` | |
action_result.parameter.variables | string | | |
action_result.parameter.quantity | numeric | | |
action_result.data.\*.number | string | `servicenow ticket number` | REQ0010008 |
action_result.data.\*.short_description | string | | |
action_result.data.\*.priority | string | | 4 |
action_result.data.\*.price | string | | 0 |
action_result.data.\*.due_date | string | | 2019-10-18 13:49:24 |
action_result.data.\*.assigned_to | string | | |
action_result.data.\*.active | string | | true |
action_result.data.\*.activity_due | string | | |
action_result.data.\*.additional_assignee_list | string | | |
action_result.data.\*.approval | string | | approved |
action_result.data.\*.approval_history | string | | |
action_result.data.\*.approval_set | string | | |
action_result.data.\*.assignment_group | string | | |
action_result.data.\*.business_duration | string | | |
action_result.data.\*.business_service | string | | |
action_result.data.\*.calendar_duration | string | | |
action_result.data.\*.calendar_stc | string | | |
action_result.data.\*.close_notes | string | | |
action_result.data.\*.closed_at | string | | |
action_result.data.\*.closed_by | string | | |
action_result.data.\*.cmdb_ci | string | | |
action_result.data.\*.comments | string | | |
action_result.data.\*.comments_and_work_notes | string | | |
action_result.data.\*.company | string | | |
action_result.data.\*.contact_type | string | | |
action_result.data.\*.correlation_display | string | | |
action_result.data.\*.correlation_id | string | | |
action_result.data.\*.delivery_address | string | | |
action_result.data.\*.delivery_plan | string | | |
action_result.data.\*.delivery_task | string | | |
action_result.data.\*.description | string | | |
action_result.data.\*.escalation | string | | 0 |
action_result.data.\*.expected_start | string | | |
action_result.data.\*.follow_up | string | | |
action_result.data.\*.group_list | string | | |
action_result.data.\*.impact | string | | 3 |
action_result.data.\*.knowledge | string | | false |
action_result.data.\*.location | string | | |
action_result.data.\*.made_sla | string | | true |
action_result.data.\*.opened_at | string | | 2019-10-18 13:49:24 |
action_result.data.\*.opened_by.link | string | `url` | |
action_result.data.\*.opened_by.value | string | `md5` | |
action_result.data.\*.order | string | | |
action_result.data.\*.parent | string | | |
action_result.data.\*.parent_interaction | string | | |
action_result.data.\*.reassignment_count | string | | 0 |
action_result.data.\*.request_state | string | | in_process |
action_result.data.\*.requested_date | string | | |
action_result.data.\*.requested_for.link | string | `url` | |
action_result.data.\*.requested_for.value | string | `md5` | |
action_result.data.\*.service_offering | string | | |
action_result.data.\*.sla_due | string | | |
action_result.data.\*.special_instructions | string | | |
action_result.data.\*.stage | string | | requested |
action_result.data.\*.state | string | | 1 |
action_result.data.\*.sys_class_name | string | | sc_request |
action_result.data.\*.sys_created_by | string | | admin |
action_result.data.\*.sys_created_on | string | | 2019-10-18 13:49:24 |
action_result.data.\*.sys_domain_path | string | `domain` | / |
action_result.data.\*.sys_id | string | `md5` | |
action_result.data.\*.sys_mod_count | string | | 0 |
action_result.data.\*.sys_tags | string | | |
action_result.data.\*.sys_updated_by | string | | admin |
action_result.data.\*.sys_updated_on | string | | 2019-10-18 13:49:24 |
action_result.data.\*.time_worked | string | | |
action_result.data.\*.upon_approval | string | | proceed |
action_result.data.\*.upon_reject | string | | cancel |
action_result.data.\*.urgency | string | | 3 |
action_result.data.\*.user_input | string | | |
action_result.data.\*.watch_list | string | | |
action_result.data.\*.work_end | string | | |
action_result.data.\*.work_notes | string | | |
action_result.data.\*.work_notes_list | string | | |
action_result.data.\*.work_start | string | | |
action_result.data.\*.sys_domain.link | string | `url` | |
action_result.data.\*.sys_domain.value | string | | |
summary.total_objects | numeric | | 1 |
summary.total_objects_successful | numeric | | 1 |

## action: 'run query'

Gets object data according to the specified query

Type: **investigate** <br>
Read only: **True**

#### Action Parameters

PARAMETER | REQUIRED | DESCRIPTION | TYPE | CONTAINS
--------- | -------- | ----------- | ---- | --------
**query** | required | The query to search for e.g. sysparm_query=short_descriptionLIKEaudit | string | |
**query_table** | required | Name of the table to be searched task | string | `servicenow table` |
**max_results** | optional | Max number of records to return | numeric | |

#### Action Output

DATA PATH | TYPE | CONTAINS | EXAMPLE VALUES
--------- | ---- | -------- | --------------
action_result.status | string | | success failure |
action_result.message | string | | |
action_result.parameter.query | string | | |
action_result.parameter.query_table | string | `servicenow table` | |
action_result.parameter.max_results | numeric | | |
action_result.data.\*.number | string | `servicenow ticket number` | INC0000001 |
action_result.data.\*.description | string | | I can access my folder but can't access my team's folder on our file share |
action_result.data.\*.short_description | string | | Unable to access team file share |
action_result.data.\*.sys_id | string | `servicenow ticket sysid` `md5` | |
action_result.data.\*.severity | string | | 3 |
action_result.data.\*.priority | string | | 3 |
action_result.data.\*.opened_at | string | | 2016-08-10 16:14:29 |
action_result.data.\*.closed_at | string | | 2018-02-08 23:10:06 |
action_result.data.\*.assigned_to.link | string | `url` | |
action_result.data.\*.assigned_to.value | string | `md5` | |
action_result.data.\*.assignment_group.link | string | `url` | |
action_result.data.\*.assignment_group.value | string | `md5` | |
action_result.data.\*.business_service.link | string | `url` | |
action_result.data.\*.business_service.value | string | `md5` | |
action_result.data.\*.caller_id.link | string | `url` | |
action_result.data.\*.caller_id.value | string | `md5` | |
action_result.data.\*.closed_by.link | string | `url` | |
action_result.data.\*.closed_by.value | string | `md5` | |
action_result.data.\*.cmdb_ci.link | string | `url` | |
action_result.data.\*.cmdb_ci.value | string | `md5` | |
action_result.data.\*.company.link | string | `url` | |
action_result.data.\*.company.value | string | `md5` | |
action_result.data.\*.location.link | string | `url` | |
action_result.data.\*.location.value | string | `md5` | |
action_result.data.\*.opened_by.link | string | `url` | |
action_result.data.\*.opened_by.value | string | `md5` | |
action_result.data.\*.parent_incident.link | string | | |
action_result.data.\*.parent_incident.value | string | | |
action_result.data.\*.problem_id.link | string | `url` | |
action_result.data.\*.problem_id.value | string | `md5` | |
action_result.data.\*.resolved_by.link | string | `url` | |
action_result.data.\*.resolved_by.value | string | `md5` | |
action_result.data.\*.rfc.link | string | `url` | |
action_result.data.\*.rfc.value | string | `md5` | |
action_result.data.\*.sys_domain.link | string | `url` | |
action_result.data.\*.sys_domain.value | string | | |
action_result.data.\*.active | string | | true |
action_result.data.\*.activity_due | string | | |
action_result.data.\*.additional_assignee_list | string | | |
action_result.data.\*.admin_user | string | | |
action_result.data.\*.approval | string | | not requested |
action_result.data.\*.approval_history | string | | |
action_result.data.\*.approval_set | string | | |
action_result.data.\*.business_duration | string | | 1970-01-22 21:46:21 |
action_result.data.\*.business_stc | string | | 1892781 |
action_result.data.\*.calendar_duration | string | | 1970-04-02 20:46:21 |
action_result.data.\*.calendar_stc | string | | 7937181 |
action_result.data.\*.category | string | | inquiry |
action_result.data.\*.caused_by | string | | |
action_result.data.\*.child_incidents | string | | 0 |
action_result.data.\*.close_code | string | | Closed/Resolved by Caller |
action_result.data.\*.close_notes | string | | Closed before close notes were made mandatory<br> |
action_result.data.\*.cluster_node | string | | |
action_result.data.\*.comments | string | | |
action_result.data.\*.comments_and_work_notes | string | | |
action_result.data.\*.contact_type | string | | self-service |
action_result.data.\*.correlation_display | string | | |
action_result.data.\*.correlation_id | string | | |
action_result.data.\*.database_name | string | | |
action_result.data.\*.database_tablespace | string | | |
action_result.data.\*.database_type | string | | |
action_result.data.\*.database_url | string | | |
action_result.data.\*.database_user | string | | |
action_result.data.\*.delivery_plan | string | | |
action_result.data.\*.delivery_task | string | | |
action_result.data.\*.due_date | string | | |
action_result.data.\*.escalation | string | | 0 |
action_result.data.\*.expected_start | string | | |
action_result.data.\*.follow_up | string | | |
action_result.data.\*.group_list | string | | |
action_result.data.\*.hold_reason | string | | |
action_result.data.\*.impact | string | | 2 |
action_result.data.\*.incident_state | string | | 1 |
action_result.data.\*.instance_id | string | | |
action_result.data.\*.instance_name | string | | Source Instance |
action_result.data.\*.instance_url | string | | |
action_result.data.\*.knowledge | string | | false |
action_result.data.\*.made_sla | string | | true |
action_result.data.\*.notify | string | | 1 |
action_result.data.\*.order | string | | |
action_result.data.\*.parent | string | | |
action_result.data.\*.primary | string | | |
action_result.data.\*.production | string | | true |
action_result.data.\*.reassignment_count | string | | 0 |
action_result.data.\*.reopen_count | string | | 0 |
action_result.data.\*.reopened_by | string | | |
action_result.data.\*.reopened_time | string | | |
action_result.data.\*.resolved_at | string | | 2018-05-10 19:56:12 |
action_result.data.\*.service_offering | string | | |
action_result.data.\*.sla_due | string | | |
action_result.data.\*.source | string | | true |
action_result.data.\*.state | string | | 1 |
action_result.data.\*.subcategory | string | | |
action_result.data.\*.sys_class_name | string | | incident |
action_result.data.\*.sys_created_by | string | | admin |
action_result.data.\*.sys_created_on | string | | 2016-08-10 16:14:29 |
action_result.data.\*.sys_domain_path | string | `domain` | / |
action_result.data.\*.sys_mod_count | string | | 0 |
action_result.data.\*.sys_tags | string | | |
action_result.data.\*.sys_updated_by | string | | admin |
action_result.data.\*.sys_updated_on | string | | 2016-08-10 16:14:29 |
action_result.data.\*.time_worked | string | | |
action_result.data.\*.u_short_description | string | | |
action_result.data.\*.upon_approval | string | | proceed |
action_result.data.\*.upon_reject | string | | cancel |
action_result.data.\*.urgency | string | | 2 |
action_result.data.\*.user_input | string | | |
action_result.data.\*.validation_error | string | | |
action_result.data.\*.war_version | string | | |
action_result.data.\*.watch_list | string | | |
action_result.data.\*.work_end | string | | |
action_result.data.\*.work_notes | string | | |
action_result.data.\*.work_notes_list | string | | |
action_result.data.\*.work_start | string | | |
action_result.summary.total_tickets | numeric | | 10 50 100 |
summary.total_objects | numeric | | 1 |
summary.total_objects_successful | numeric | | 1 |

## action: 'search sources'

Search for records across multiple tables

Type: **investigate** <br>
Read only: **True**

To find the list of search source IDs for the <b>sysparm_search_sources</b> parameter, follow this path in servicenow UI: All > Workspace Experience > Administration > Search Sources. Once there, click with two fingers/right click on the source name and copy the sys_id.

#### Action Parameters

PARAMETER | REQUIRED | DESCRIPTION | TYPE | CONTAINS
--------- | -------- | ----------- | ---- | --------
**sysparm_term** | required | Search record for the given term | string | |
**sysparm_search_sources** | required | SYS ID of search sources, Comma-separated list allowed | string | `servicenow ticket sysid` |

#### Action Output

DATA PATH | TYPE | CONTAINS | EXAMPLE VALUES
--------- | ---- | -------- | --------------
action_result.status | string | | success failure |
action_result.message | string | | |
action_result.parameter.sysparm_term | string | | |
action_result.parameter.sysparm_search_sources | string | `servicenow ticket sysid` | |
action_result.data.\*.result_count | numeric | | |
action_result.data.\*.search_results.\*.fields.\*.label | string | | Number |
action_result.data.\*.search_results.\*.fields.\*.label_plural | string | | Numbers |
action_result.data.\*.search_results.\*.fields.\*.max_length | numeric | | 40 |
action_result.data.\*.search_results.\*.fields.\*.name | string | | number |
action_result.data.\*.search_results.\*.fields.\*.reference | string | | sys_user_group |
action_result.data.\*.search_results.\*.fields.\*.type | string | | string |
action_result.data.\*.search_results.\*.label | string | | Problem |
action_result.data.\*.search_results.\*.limit | numeric | | 20 |
action_result.data.\*.search_results.\*.page | numeric | | 1 |
action_result.data.\*.search_results.\*.query | string | | 123TEXTQUEtest=Fix Applied |
action_result.data.\*.search_results.\*.record_count | numeric | | |
action_result.data.\*.search_results.\*.records.\*.data.assignment_group.display | string | | |
action_result.data.\*.search_results.\*.records.\*.data.assignment_group.value | string | | |
action_result.data.\*.search_results.\*.records.\*.data.caller_id.display | string | | |
action_result.data.\*.search_results.\*.records.\*.data.caller_id.value | string | | |
action_result.data.\*.search_results.\*.records.\*.data.category.display | string | | |
action_result.data.\*.search_results.\*.records.\*.data.category.value | string | | |
action_result.data.\*.search_results.\*.records.\*.data.cmdb_ci.display | string | | |
action_result.data.\*.search_results.\*.records.\*.data.cmdb_ci.value | string | | |
action_result.data.\*.search_results.\*.records.\*.data.number.display | string | | |
action_result.data.\*.search_results.\*.records.\*.data.number.value | string | | |
action_result.data.\*.search_results.\*.records.\*.data.opened_at.display | string | | |
action_result.data.\*.search_results.\*.records.\*.data.opened_at.value | string | | |
action_result.data.\*.search_results.\*.records.\*.data.priority.display | string | | |
action_result.data.\*.search_results.\*.records.\*.data.priority.value | string | | |
action_result.data.\*.search_results.\*.records.\*.data.related_incidents.display | string | | |
action_result.data.\*.search_results.\*.records.\*.data.related_incidents.value | string | | |
action_result.data.\*.search_results.\*.records.\*.data.resolution_code.display | string | | |
action_result.data.\*.search_results.\*.records.\*.data.resolution_code.value | string | | |
action_result.data.\*.search_results.\*.records.\*.data.state.display | string | | |
action_result.data.\*.search_results.\*.records.\*.data.state.value | string | | |
action_result.data.\*.search_results.\*.records.\*.data.sys_id.display | string | | |
action_result.data.\*.search_results.\*.records.\*.data.sys_id.value | string | | |
action_result.data.\*.search_results.\*.records.\*.metadata.description | string | | |
action_result.data.\*.search_results.\*.records.\*.metadata.thumbnail_url | string | | |
action_result.data.\*.search_results.\*.records.\*.metadata.title | string | | hello |
action_result.data.\*.search_results.\*.records.\*.record_class_name | string | | incident |
action_result.data.\*.search_results.\*.records.\*.record_url | string | | /incident.do?sys_id=test978221106401f1e99f11&sysparm_view=text_search |
action_result.data.\*.search_results.\*.records.\*.sys_id | string | | c673ettest97822119953af11 |
action_result.data.\*.search_results.\*.records.\*.table | string | | incident |
action_result.data.\*.search_results.\*.sys_id | string | | test897862996401f1e3f1990e |
action_result.data.\*.search_results.\*.term | string | | Resolved |
action_result.data.\*.sources.\*.condition.display | string | | |
action_result.data.\*.sources.\*.condition.value | string | | |
action_result.data.\*.sources.\*.name.display | string | | |
action_result.data.\*.sources.\*.name.value | string | | |
action_result.data.\*.sources.\*.source_table | string | | Problem |
action_result.data.\*.sources.\*.sys_id | string | `servicenow ticket sysid` | test8699964099f153af0e99 |
action_result.data.\*.term | string | | Resolved |
action_result.summary.total_records | numeric | | 10 50 100 |
summary.total_objects | numeric | | 1 |
summary.total_objects_successful | numeric | | 1 |

## action: 'test connectivity'

Test ServiceNow connectivity by querying a single incident.

Type: **test** <br>
Read only: **True**

Basic test for app.

#### Action Parameters

No parameters are required for this action

#### Action Output

DATA PATH | TYPE | CONTAINS | EXAMPLE VALUES
--------- | ---- | -------- | --------------
action_result.status | string | | success failure |
action_result.message | string | | |
summary.total_objects | numeric | | 1 |
summary.total_objects_successful | numeric | | 1 |

## action: 'update ticket'

Update ticket/record information

Type: **generic** <br>
Read only: **False**

Update an already existing ticket with the values that are specified in the <b>fields</b> parameter. The user has to know the key names to set in this parameter. Study the results of the <b>get ticket</b> action to get more info about all the properties that can be updated. The JSON that is specified in the 'fields' parameter should have the keys and values specified in double-quotes string format, except in case of boolean values, which should be either <i>True</i> or <i>False</i> (without any single quotes); for example: {\\"short_description\\": \\"Zeus, multiple actions need to be taken\\", \\"made_sla\\": False}<br><br>The action first attempts to update the ticket with the values in <b>fields</b>. If this call is successful, it continues to attach the file specified in <b>vault_id</b>. These are two separate calls made to ServiceNow.<br><br>ServiceNow restricts the upload time and the file size of attached files, which may cause file uploads (of attachments) to fail. These values can be configured by an admin on the ServiceNow device. As of this writing, please go to \<a href=\\"https://support.servicenow.com/kb?id=kb_article_view&sysparm_article=KB0718101\\" target=\\"\_blank\\">this link</a> on the ServiceNow Website for more information.<br><br>For updating the timeout for attaching the file please go to <b>System Definition</b>-><b>Transaction Quota Rules</b>. Update the <b>maximum duration</b> field as per your requirement in <b>REST Attachment API request timeout</b> or/and <b>REST and JSON Catch ALL</b> rule. The <b>REST Attachment API request timeout</b> rule applies to all incoming attachment requests. Any request exceeding the maximum duration set here will be cancelled and the <b>REST and JSON Catch All</b> rule will be used for all REST transactions.<br><br>If the <b>table</b> value is not specified, the action defaults to the <b>incident</b>.<br><br>ServiceNow does not return an error if an invalid field is updated, or if a valid field is updated in an invalid manner (e.g: updating the <i>caller_id</i> dictionary with your dictionary). For the best results, please check the results of the action in the JSON view to verify the changes. Users can provide a valid ticket number in the 'id' parameter or check the 'is_sys_id' parameter and provide a valid <b>SYS ID</b> in the 'id' parameter. Users can get the <b>SYS ID</b> value for any ticket from the results of the <b>List Tickets</b> action run.<br><br>If the <b>short_description</b> action parameter is added as a key in the <b>fields</b> parameter then users can provide new line(\\n), tab(\\t), single quote(\\'), double quote(\\\\"), alarm or beep(\\a) and backspace(\\b) as escape sequences in the value. Similarly if the <b>description</b> action parameter is added as a key in <b>fields</b> parameter, then new line(\\n, \\r), tab(\\t), single quote(\\'), double quote(\\\\"), alarm or beep(\\a) and backspace(\\b) can be provided as escape sequences.

#### Action Parameters

PARAMETER | REQUIRED | DESCRIPTION | TYPE | CONTAINS
--------- | -------- | ----------- | ---- | --------
**table** | optional | Ticket table | string | `servicenow table` |
**vault_id** | optional | To attach a file to a ticket, the file must first be in the vault. When the vault ID of a file is provided, it is uploaded and attached to the ticket (Comma-delimited) | string | `vault id` |
**id** | required | SYS ID or ticket number of a record | string | `servicenow ticket sysid` `servicenow ticket number` |
**fields** | optional | JSON containing field values | string | |
**is_sys_id** | optional | Whether the value provided in the ID parameter is SYS ID or ticket number | boolean | |

#### Action Output

DATA PATH | TYPE | CONTAINS | EXAMPLE VALUES
--------- | ---- | -------- | --------------
action_result.status | string | | success failure |
action_result.message | string | | |
action_result.parameter.table | string | `servicenow table` | |
action_result.parameter.vault_id | string | `vault id` | |
action_result.parameter.id | string | `servicenow ticket sysid` `servicenow ticket number` | |
action_result.parameter.fields | string | | |
action_result.parameter.is_sys_id | boolean | | |
action_result.data.\*.number | string | `servicenow ticket number` | INC0000001 |
action_result.data.\*.short_description | string | | phapp_servicenow_update, Run file reputation actions only |
action_result.data.\*.description | string | | User can't access email on mail.company.com.<br> |
action_result.data.\*.state | string | | 7 |
action_result.data.\*.priority | string | | 1 |
action_result.data.\*.severity | string | | 1 |
action_result.data.\*.category | string | | network |
action_result.data.\*.sys_id | string | `servicenow ticket sysid` `md5` | |
action_result.data.\*.opened_at | string | | 2018-02-07 23:09:51 |
action_result.data.\*.closed_at | string | | 2018-02-08 23:10:06 |
action_result.data.\*.assigned_to.link | string | `url` | |
action_result.data.\*.assigned_to.value | string | `md5` | |
action_result.data.\*.assignment_group.link | string | `url` | |
action_result.data.\*.assignment_group.value | string | `md5` | |
action_result.data.\*.business_service.link | string | | |
action_result.data.\*.business_service.value | string | | |
action_result.data.\*.caller_id.link | string | `url` | |
action_result.data.\*.caller_id.value | string | `md5` | |
action_result.data.\*.ci.link | string | | |
action_result.data.\*.ci.value | string | | |
action_result.data.\*.cmdb_ci.link | string | `url` | |
action_result.data.\*.cmdb_ci.value | string | `md5` | |
action_result.data.\*.company.link | string | `url` | |
action_result.data.\*.company.value | string | `md5` | |
action_result.data.\*.location.link | string | `url` | |
action_result.data.\*.location.value | string | `md5` | |
action_result.data.\*.opened_by.link | string | `url` | |
action_result.data.\*.opened_by.value | string | `md5` | |
action_result.data.\*.owned_by.link | string | | |
action_result.data.\*.owned_by.value | string | | |
action_result.data.\*.resolved_by.link | string | `url` | |
action_result.data.\*.resolved_by.value | string | `md5` | |
action_result.data.\*.request_item | string | | |
action_result.data.\*.acquisition_method | string | | |
action_result.data.\*.active | string | | false |
action_result.data.\*.activity_due | string | | |
action_result.data.\*.additional_assignee_list | string | | |
action_result.data.\*.approval | string | | |
action_result.data.\*.approval_history | string | | |
action_result.data.\*.approval_set | string | | |
action_result.data.\*.asset_tag | string | | |
action_result.data.\*.assigned | string | | |
action_result.data.\*.attachment_details.\*.average_image_color | string | | |
action_result.data.\*.attachment_details.\*.chunk_size_bytes | string | | 734003 |
action_result.data.\*.attachment_details.\*.compressed | string | | |
action_result.data.\*.attachment_details.\*.content_type | string | | |
action_result.data.\*.attachment_details.\*.download_link | string | | |
action_result.data.\*.attachment_details.\*.file_name | string | | |
action_result.data.\*.attachment_details.\*.hash | string | | |
action_result.data.\*.attachment_details.\*.image_height | string | | |
action_result.data.\*.attachment_details.\*.image_width | string | | |
action_result.data.\*.attachment_details.\*.size_bytes | string | | |
action_result.data.\*.attachment_details.\*.size_compressed | string | | |
action_result.data.\*.attachment_details.\*.state | string | | available |
action_result.data.\*.attachment_details.\*.sys_created_by | string | | |
action_result.data.\*.attachment_details.\*.sys_created_on | string | | |
action_result.data.\*.attachment_details.\*.sys_id | string | | |
action_result.data.\*.attachment_details.\*.sys_mod_count | string | | |
action_result.data.\*.attachment_details.\*.sys_tags | string | | |
action_result.data.\*.attachment_details.\*.sys_updated_by | string | | |
action_result.data.\*.attachment_details.\*.sys_updated_on | string | | |
action_result.data.\*.attachment_details.\*.table_name | string | | |
action_result.data.\*.attachment_details.\*.table_sys_id | string | | |
action_result.data.\*.beneficiary | string | | |
action_result.data.\*.business_duration | string | | 1970-01-22 21:46:21 |
action_result.data.\*.business_stc | string | | 1892781 |
action_result.data.\*.calendar_duration | string | | 1970-04-02 20:46:21 |
action_result.data.\*.calendar_stc | string | | 7937181 |
action_result.data.\*.caused_by | string | | |
action_result.data.\*.checked_in | string | | |
action_result.data.\*.checked_out | string | | |
action_result.data.\*.child_incidents | string | | |
action_result.data.\*.close_code | string | | Closed/Resolved by Caller |
action_result.data.\*.close_notes | string | | Closed before close notes were made mandatory<br> |
action_result.data.\*.comments | string | | |
action_result.data.\*.comments_and_work_notes | string | | |
action_result.data.\*.contact_type | string | | |
action_result.data.\*.correlation_display | string | | |
action_result.data.\*.correlation_id | string | | |
action_result.data.\*.cost | string | | 0 |
action_result.data.\*.delivery_date | string | | |
action_result.data.\*.delivery_plan | string | | |
action_result.data.\*.delivery_task | string | | |
action_result.data.\*.depreciated_amount | string | | 0 |
action_result.data.\*.depreciation_date | string | | |
action_result.data.\*.display_name | string | | |
action_result.data.\*.disposal_reason | string | | |
action_result.data.\*.due | string | | |
action_result.data.\*.due_date | string | | |
action_result.data.\*.due_in | string | | |
action_result.data.\*.escalation | string | | 0 |
action_result.data.\*.expected_start | string | | |
action_result.data.\*.expenditure_type | string | | |
action_result.data.\*.follow_up | string | | |
action_result.data.\*.gl_account | string | | |
action_result.data.\*.group_list | string | | |
action_result.data.\*.hold_reason | string | | |
action_result.data.\*.impact | string | | 1 |
action_result.data.\*.incident_state | string | | 7 |
action_result.data.\*.install_date | string | | |
action_result.data.\*.install_status | string | | 1 |
action_result.data.\*.invoice_number | string | | |
action_result.data.\*.justification | string | | |
action_result.data.\*.knowledge | string | | false |
action_result.data.\*.lease_id | string | | |
action_result.data.\*.made_sla | string | | false |
action_result.data.\*.managed_by | string | | |
action_result.data.\*.notify | string | | 1 |
action_result.data.\*.old_status | string | | |
action_result.data.\*.old_substatus | string | | |
action_result.data.\*.order | string | | |
action_result.data.\*.order_date | string | | |
action_result.data.\*.parent | string | | |
action_result.data.\*.parent_incident | string | | |
action_result.data.\*.po_number | string | | |
action_result.data.\*.pre_allocated | string | | false |
action_result.data.\*.purchase_date | string | | |
action_result.data.\*.quantity | string | | 1 |
action_result.data.\*.reassignment_count | string | | 1 |
action_result.data.\*.reopen_count | string | | |
action_result.data.\*.reopened_by | string | | |
action_result.data.\*.reopened_time | string | | |
action_result.data.\*.request_line | string | | |
action_result.data.\*.resale_price | string | | 0 |
action_result.data.\*.reserved_for | string | | |
action_result.data.\*.residual | string | | 0 |
action_result.data.\*.residual_date | string | | |
action_result.data.\*.resolved_at | string | | 2018-05-10 19:56:12 |
action_result.data.\*.retired | string | | |
action_result.data.\*.retirement_date | string | | |
action_result.data.\*.problem_id.link | string | `url` | |
action_result.data.\*.problem_id.value | string | `md5` | |
action_result.data.\*.rfc | string | | |
action_result.data.\*.salvage_value | string | | 0 |
action_result.data.\*.serial_number | string | | |
action_result.data.\*.service_offering | string | | |
action_result.data.\*.skip_sync | string | | false |
action_result.data.\*.sla_due | string | | |
action_result.data.\*.stockroom | string | | |
action_result.data.\*.subcategory | string | | |
action_result.data.\*.substatus | string | | |
action_result.data.\*.support_group | string | | |
action_result.data.\*.supported_by | string | | |
action_result.data.\*.sys_class_name | string | | incident |
action_result.data.\*.sys_created_by | string | | pat |
action_result.data.\*.sys_created_on | string | | 2016-09-08 18:24:13 |
action_result.data.\*.sys_domain_path | string | `domain` | / |
action_result.data.\*.sys_mod_count | string | | 22 |
action_result.data.\*.sys_tags | string | | |
action_result.data.\*.sys_updated_by | string | | admin |
action_result.data.\*.sys_updated_on | string | | 2018-11-21 05:51:32 |
action_result.data.\*.time_worked | string | | |
action_result.data.\*.u_short_description | string | | |
action_result.data.\*.upon_approval | string | | |
action_result.data.\*.upon_reject | string | | |
action_result.data.\*.urgency | string | | 1 |
action_result.data.\*.user_input | string | | |
action_result.data.\*.warranty_expiration | string | | |
action_result.data.\*.watch_list | string | | |
action_result.data.\*.work_end | string | | |
action_result.data.\*.work_notes | string | | |
action_result.data.\*.work_notes_list | string | | |
action_result.data.\*.work_start | string | | |
action_result.data.\*.closed_by.link | string | `url` | |
action_result.data.\*.closed_by.value | string | `md5` | |
action_result.data.\*.cost_center.link | string | | |
action_result.data.\*.cost_center.value | string | | |
action_result.data.\*.department.link | string | | |
action_result.data.\*.department.value | string | | |
action_result.data.\*.depreciation.link | string | | |
action_result.data.\*.depreciation.value | string | | |
action_result.data.\*.model.link | string | | |
action_result.data.\*.model.value | string | | |
action_result.data.\*.model_category.link | string | | |
action_result.data.\*.model_category.value | string | | |
action_result.data.\*.sys_domain.link | string | `url` | |
action_result.data.\*.sys_domain.value | string | | |
action_result.data.\*.vendor.link | string | | |
action_result.data.\*.vendor.value | string | | |
action_result.summary.fields_updated | boolean | | True False |
action_result.summary.successfully_added_attachments_count | numeric | | 1 2 3 |
action_result.summary.vault_failure_details | string | | Invalid Vault ID: vault_id_1, vault_id_2 |
summary.total_objects | numeric | | 1 |
summary.total_objects_successful | numeric | | 1 |

______________________________________________________________________

Auto-generated Splunk SOAR Connector documentation.

Copyright 2026 Splunk Inc.

Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at

http://www.apache.org/licenses/LICENSE-2.0

Unless required by applicable law or agreed to in writing,
software distributed under the License is distributed on an "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
See the License for the specific language governing permissions and limitations under the License.
