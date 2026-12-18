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

"""Register ServiceNow actions without importing the application instance."""

from soar_sdk.app import App

from . import (
    add_comment as add_comment,
    add_work_note as add_work_note,
    create_ticket as create_ticket,
    describe_catalog_item as describe_catalog_item,
    describe_service_catalog as describe_service_catalog,
    get_ticket as get_ticket,
    get_variables as get_variables,
    list_categories as list_categories,
    list_service_catalogs as list_service_catalogs,
    list_services as list_services,
    list_tickets as list_tickets,
    make_request as make_request,
    on_poll as on_poll,
    query_users as query_users,
    request_catalog_item as request_catalog_item,
    run_query as run_query,
    search_sources as search_sources,
    test_connectivity as test_connectivity,
    update_ticket as update_ticket,
)


def register_actions(app: App) -> App:
    """Register action handlers and their existing metadata."""
    app.register_action(
        action=add_comment.add_comment,
        description="Add a comment to a record",
        action_type="generic",
        read_only=False,
        render_as="table",
        verbose="Users can provide a valid ticket number in the 'id' parameter or check the 'is_sys_id' parameter and provide a valid <b>SYS ID</b> in the 'id' parameter. Users can get the <b>SYS ID</b> value for any ticket from the results of the <b>List Tickets</b> action run. For 'comment' parameter, users can provide new line(\\n), single quote(\\'), double quote(\\\\\") and backspace(\\b) as escape sequences.",
    )
    app.register_action(
        action=add_work_note.add_work_note,
        description="Add a work note to a record",
        action_type="generic",
        read_only=False,
        render_as="table",
        verbose="Users can provide a valid ticket number in the 'id' parameter or check the 'is_sys_id' parameter and provide a valid <b>SYS ID</b> in the 'id' parameter. Users can get the <b>SYS ID</b> value for any ticket from the results of the <b>List Tickets</b> action run. For 'work_note' parameter, users can provide new line(\\n), single quote(\\'), double quote(\\\\\") and backspace(\\b) as escape sequences.",
    )
    app.register_action(
        action=create_ticket.create_ticket,
        description="Create a new ticket/record",
        action_type="generic",
        read_only=False,
        verbose='Create a new ticket with the given <b>short_description</b> and <b>description</b> (the values provided in the <b>short_description</b> and <b>description</b> action parameters will override the values provided for these keys in the <b>fields</b> action parameter). Additional values can be specified in the <b>fields</b> parameter. By default, the action appends the \'Added by Phantom for container id: <container_id_of_action_run>\' footnote after the value of description provided either in the <b>description</b> or <b>fields</b> action parameters. If the value for <b>description</b> is not provided in any of the above-mentioned two action parameters, then, the default footnote will be added in the description of the created ticket. Study the results of the <b>get ticket</b> action to get more information about all the properties that can be added. The JSON that is specified in the <b>fields</b> parameter should have the keys and values specified in double-quotes string format, except in the case of boolean values, which should be either <i>True</i> or <i>False</i> (without any single quotes); for example: {\\"short_description\\": \\"Zeus, multiple actions need to be taken\\", \\"made_sla\\": False}.<br><br>If this action is performed from the playbook the easiest thing to do is create a dictionary (e.g: <i>my_fields_value_dict</i>) and then pass the return value of <i>json.dumps(my_fields_value_dict)</i> as the value of <b>fields</b>. Please see the servicenow_app playbook for an example.<br><br>One can specify a <b>table</b> other than the <i>incident</i> to create the ticket in. Do note that the fields for user-generated tables, usually are named with <i>u_</i> prefix. In such cases, it is better to use the <b>fields</b> parameter to set values.<br><br>To set a parent-child relationship between two tickets, specify the parent ticket\'s ID in a <b>parent_incident</b> field in the <b>fields</b> parameter while creating the child ticket.<br><br>ServiceNow restricts the upload time and the file size of attached files, which may cause file uploads to fail. These values can be configured by an admin on the ServiceNow device. As of this writing, please go to <a href=\\"https://support.servicenow.com/kb?id=kb_article_view&sysparm_article=KB0718101\\" target=\\"_blank\\">this link</a> on the ServiceNow Website for more information.<br><br>For updating the timeout for attaching the file please go to <b>System Definition</b>-><b>Transaction Quota Rules</b>. Update the <b>maximum duration</b> field as per your requirement in <b>REST Attachment API request timeout</b> or/and <b>REST and JSON Catch ALL</b> rule. The <b>REST Attachment API request timeout</b> rule applies to all incoming attachment requests. Any request exceeding the maximum duration set here will be cancelled and the <b>REST and JSON Catch All</b> rule will be used for all REST transactions.<br><br>If the <b>table</b> value is not specified, the action defaults to the <b>incident</b>.<br><br>ServiceNow does not return an error if an invalid field is updated or if a valid field is updated in an invalid manner (e.g: updating the <i>caller_id</i> dictionary with your dictionary). For the best results, please check the results of the action in the JSON view to verify the changes.<br><br>For the <b>short_description</b> action parameter, users can provide new line(\\n), tab(\\t), single quote(\\\'), double quote(\\\\"), alarm or beep(\\a) and backspace(\\b) as escape sequences and for the <b>description</b> action parameter, new line(\\n, \\r), tab(\\t), single quote(\\\'), double quote(\\\\"), alarm or beep(\\a) and backspace(\\b) can be provided as escape sequences.',
        summary_type=create_ticket.CreateTicketSummary,
        render_as="table",
    )
    app.register_action(
        action=describe_catalog_item.describe_catalog_item,
        description="Fetches the details of a catalog item",
        action_type="investigate",
        read_only=True,
        view_handler=describe_catalog_item.describe_catalog_item_view,
        view_template="servicenow_describe_catalog_item.html",
    )
    app.register_action(
        action=describe_service_catalog.describe_service_catalog,
        description="Fetches the details of a catalog",
        action_type="investigate",
        read_only=True,
        view_handler=describe_service_catalog.describe_service_catalog_view,
        view_template="servicenow_describe_service_catalog.html",
    )
    app.register_action(
        action=get_ticket.get_ticket,
        description="Get ticket/record information",
        action_type="investigate",
        read_only=True,
        render_as="table",
        verbose="If the <b>table</b> value is not specified, the action defaults to the <b>incident</b>. Users can provide a valid ticket number in the 'id' parameter or check the 'is_sys_id' parameter and provide a valid <b>SYS ID</b> in the 'id' parameter. Users can get the <b>SYS ID</b> value for any ticket from the results of the <b>List Tickets</b> action run.",
        summary_type=get_ticket.GetTicketSummary,
    )
    app.register_action(
        action=get_variables.get_variables,
        description="Get variables for a ticket/record",
        action_type="investigate",
        read_only=True,
        verbose="The System ID for this action can be obtained by the below steps. Navigate to ServiceNow platform and enter sc_item_option_mtom.LIST in the search panel in the left navigation pane. This opens the list of variables in a new tab. Click on the Parent Item and it will open the Requested Item page. Click on the Options menu available in the top-left corner of the page and select the 'Copy sys_id' option to copy the required System ID.",
        summary_type=get_variables.GetVariablesSummary,
        view_handler=get_variables.get_variables_view,
        view_template="servicenow_get_variables.html",
    )
    app.register_action(
        action=list_categories.list_categories,
        description="Get a list of service categories",
        action_type="investigate",
        read_only=True,
        summary_type=list_categories.ListCategoriesSummary,
        render_as="table",
    )
    app.register_action(
        action=list_service_catalogs.list_service_catalogs,
        description="Get a list of catalogs",
        action_type="investigate",
        read_only=True,
        summary_type=list_service_catalogs.ListServiceCatalogsSummary,
        render_as="table",
    )
    app.register_action(
        action=list_services.list_services,
        description="Get a list of items",
        action_type="investigate",
        read_only=True,
        verbose="The 'search text' parameter will search the text in the 'Name', 'Display Name', 'Short Description', and 'Description' fields of an item.",
        summary_type=list_services.ListServicesSummary,
        render_as="table",
    )
    app.register_action(
        action=list_tickets.list_tickets,
        description="Get a list of tickets/records",
        action_type="investigate",
        read_only=True,
        summary_type=list_tickets.ListTicketsSummary,
        render_as="table",
        verbose="Steps for getting the required filter query are as follows: In the ServiceNow instance, navigate to the required table's page. Create the query in the ServiceNow UI. On the top-left corner of the page, right-click on the query string and select the 'Copy query' option to copy the required query string. This query string can be further used or modified as per the user's need to provide in the filter parameter of the action. If the <b>table</b> value is not specified, the action defaults to the <b>incident</b>. If the <b>max_results</b> value is not specified, the action defaults to <b>100</b>. For specifying and getting the filter to work correctly, below is the criteria for the date-time fields: <ul><li>If the user provides date-time filter based on local timezone as selected on the ServiceNow settings, follow the syntax i.e. sys_created_on>javascript:gs.dateGenerate('YYYY-MM-DD','HH:mm:SS'). </li> <li>If the user provides a date-time filter based on GMT/UTC timezone, follow the syntax i.e. sys_created_on>YYYY-MM-DD HH:mm:SS.</li></ul>",
    )
    app.make_request()(make_request.make_request)
    app.on_poll()(on_poll.on_poll)
    app.register_action(
        action=query_users.query_users,
        description="Gets user data according to the specified query, username, or system ID",
        action_type="investigate",
        read_only=True,
        summary_type=query_users.QueryUsersSummary,
        render_as="table",
    )
    app.register_action(
        action=request_catalog_item.request_catalog_item,
        description="Requests a catalog item",
        action_type="generic",
        read_only=False,
        verbose="Order an item from the ServiceNow Service Catalog. Each catalog item has a set of variables which can be passed in as a JSON-formatted dictionary. Use the <b>get variables</b> action to get the list of variables that can be set for a given item. Use the <b>describe catalog item</b> action to get the list of mandatory variables.",
        render_as="table",
    )
    app.register_action(
        action=run_query.run_query,
        description="Gets object data according to the specified query",
        action_type="investigate",
        read_only=True,
        summary_type=run_query.RunQuerySummary,
        render_as="table",
    )
    app.register_action(
        action=search_sources.search_sources,
        description="Search for records across multiple tables",
        action_type="investigate",
        read_only=True,
        summary_type=search_sources.SearchSourcesSummary,
        verbose="To find the list of search source IDs for the <b>sysparm_search_sources</b> parameter, follow this path in servicenow UI: All > Workspace Experience > Administration > Search Sources. Once there, click with two fingers/right click on the source name and copy the sys_id.",
    )
    app.test_connectivity()(test_connectivity.test_connectivity)
    app.register_action(
        action=update_ticket.update_ticket,
        description="Update ticket/record information",
        action_type="generic",
        read_only=False,
        render_as="table",
        verbose='Update an already existing ticket with the values that are specified in the <b>fields</b> parameter. The user has to know the key names to set in this parameter. Study the results of the <b>get ticket</b> action to get more info about all the properties that can be updated. The JSON that is specified in the \'fields\' parameter should have the keys and values specified in double-quotes string format, except in case of boolean values, which should be either <i>True</i> or <i>False</i> (without any single quotes); for example: {\\"short_description\\": \\"Zeus, multiple actions need to be taken\\", \\"made_sla\\": False}<br><br>The action first attempts to update the ticket with the values in <b>fields</b>. If this call is successful, it continues to attach the file specified in <b>vault_id</b>. These are two separate calls made to ServiceNow.<br><br>ServiceNow restricts the upload time and the file size of attached files, which may cause file uploads (of attachments) to fail. These values can be configured by an admin on the ServiceNow device. As of this writing, please go to <a href=\\"https://support.servicenow.com/kb?id=kb_article_view&sysparm_article=KB0718101\\" target=\\"_blank\\">this link</a> on the ServiceNow Website for more information.<br><br>For updating the timeout for attaching the file please go to <b>System Definition</b>-><b>Transaction Quota Rules</b>. Update the <b>maximum duration</b> field as per your requirement in <b>REST Attachment API request timeout</b> or/and <b>REST and JSON Catch ALL</b> rule. The <b>REST Attachment API request timeout</b> rule applies to all incoming attachment requests. Any request exceeding the maximum duration set here will be cancelled and the <b>REST and JSON Catch All</b> rule will be used for all REST transactions.<br><br>If the <b>table</b> value is not specified, the action defaults to the <b>incident</b>.<br><br>ServiceNow does not return an error if an invalid field is updated, or if a valid field is updated in an invalid manner (e.g: updating the <i>caller_id</i> dictionary with your dictionary). For the best results, please check the results of the action in the JSON view to verify the changes. Users can provide a valid ticket number in the \'id\' parameter or check the \'is_sys_id\' parameter and provide a valid <b>SYS ID</b> in the \'id\' parameter. Users can get the <b>SYS ID</b> value for any ticket from the results of the <b>List Tickets</b> action run.<br><br>If the <b>short_description</b> action parameter is added as a key in the <b>fields</b> parameter then users can provide new line(\\n), tab(\\t), single quote(\\\'), double quote(\\\\"), alarm or beep(\\a) and backspace(\\b) as escape sequences in the value. Similarly if the <b>description</b> action parameter is added as a key in <b>fields</b> parameter, then new line(\\n, \\r), tab(\\t), single quote(\\\'), double quote(\\\\"), alarm or beep(\\a) and backspace(\\b) can be provided as escape sequences.',
        summary_type=update_ticket.UpdateTicketSummary,
    )
    return app
