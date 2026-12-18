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

import importlib
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest
from soar_sdk.action_results import ActionResult
from soar_sdk.exceptions import ActionFailure

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.app import app


def render_registered_view(action_results):
    context = {
        "QS": {},
        "container": 1,
        "app": 1,
        "no_connection": False,
        "google_maps_key": False,
        "this_widget_uuid": "variables-test",
    }
    runs = [
        ({"total_objects": 1, "total_objects_successful": 1}, [result])
        for result in action_results
    ]
    html = app.get_actions()["get_variables"].meta.view_handler(
        "get_variables", runs, context
    )
    assert context["prerender"] is True
    assert 'class="servicenow"' in html
    if any(result.get_data() for result in action_results):
        assert "Variable Question" in html
        assert "Variable Value" in html
    return html


@pytest.mark.parametrize(
    "question_names",
    [("sys_id", "variable_sys_id"), ("variable_sys_id", "sys_id"), ("requested_for",)],
)
def test_get_variables_preserves_question_keys(monkeypatch, question_names):
    module = importlib.import_module("src.actions.get_variables")

    class FakeClient:
        def __init__(self, asset):
            pass

        def make_rest_call(self, endpoint, params=None):
            if endpoint == "/table/sc_item_option_mtom":
                return {
                    "result": [
                        {"sc_item_option": {"value": name}} for name in question_names
                    ]
                }
            name = endpoint.rsplit("/", 1)[-1]
            if endpoint.startswith("/table/sc_item_option/"):
                return {
                    "result": {
                        "value": f"answer-{name}",
                        "item_option_new": {"value": name},
                    }
                }
            return {"result": {"question_text": name}}

    captured = {}
    soar = SimpleNamespace(
        set_summary=lambda summary: captured.update(summary=summary),
        set_message=lambda message: captured.update(message=message),
    )
    monkeypatch.setattr(module, "ServiceNowClient", FakeClient)
    result = module.get_variables(
        module.GetVariablesParams(sys_id="request-item"), soar, object()
    )

    assert result.model_dump() == {name: f"answer-{name}" for name in question_names}
    assert captured["summary"].num_variables == len(question_names)
    action_result = ActionResult(
        status=True, message="", param={"sys_id": "request-item"}
    )
    action_result.add_data(result.model_dump())
    html = render_registered_view([action_result])
    assert "<td>request-item</td>" in html
    for question in question_names:
        assert f"<td>{question}</td>" in html
        assert f"<td>answer-{question}</td>" in html


def test_registered_get_variables_view_keeps_results_and_parameters_aligned():
    first = ActionResult(status=True, message="", param={"sys_id": "item-first"})
    first.add_data({"Question A": "Answer A"})
    first.add_data({"Question B": "Answer B"})
    second = ActionResult(status=True, message="", param={"sys_id": "item-second"})
    second.add_data({"Question C": "Answer C"})

    html = render_registered_view([first, second])

    assert html.count("<td>item-first</td>") == 2
    assert html.count("<td>item-second</td>") == 1
    for question, answer in [
        ("Question A", "Answer A"),
        ("Question B", "Answer B"),
        ("Question C", "Answer C"),
    ]:
        assert f"<td>{question}</td>" in html
        assert f"<td>{answer}</td>" in html
    assert (
        html.index("item-first") < html.index("Question A") < html.index("Question B")
    )
    assert (
        html.index("Question B") < html.index("item-second") < html.index("Question C")
    )


def test_registered_get_variables_view_renders_without_events():
    html = render_registered_view([])
    assert "<td>" not in html


def test_get_variables_rejects_encoded_query_operators(monkeypatch):
    module = importlib.import_module("src.actions.get_variables")

    class FakeClient:
        def __init__(self, asset):
            pytest.fail("ServiceNow should not be called for an invalid sys_id")

    monkeypatch.setattr(module, "ServiceNowClient", FakeClient)
    params = module.GetVariablesParams(sys_id="item-id^ORrequest_item=other")

    with pytest.raises(ActionFailure, match="sys_id"):
        module.get_variables(params, object(), object())
