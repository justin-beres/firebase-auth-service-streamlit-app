from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import Mock

import pytest
import requests
from streamlit.testing.v1 import AppTest

import consumer_config
import session_management
import execution_diagnostics
from consumer_config import ConsumerConfiguration, ConsumerConfigurationError
from session_management import SESSION_STATE_KEY


APP_PATH = Path(__file__).resolve().parents[1] / "app.py"
UID = "authorized-synthetic-uid"
EMAIL = "authorized@example.test"
NOW = datetime(2026, 1, 1, tzinfo=timezone.utc)


class FakeResponse:
    def __init__(self, status_code, payload):
        self.status_code = status_code
        self._payload = payload

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.HTTPError("synthetic transport response")

    def json(self):
        return self._payload


@pytest.fixture(autouse=True)
def block_unexpected_authentication_requests(monkeypatch):
    def unexpected_request(*args, **kwargs):
        raise AssertionError("Unexpected outbound Firebase Authentication request")

    monkeypatch.setattr(
        "auth_firebase.infrastructure.auth_fb.firebase_client_auth_service.requests.post",
        unexpected_request,
    )


@pytest.fixture
def app_config(monkeypatch):
    config = ConsumerConfiguration(
        firebase_api_key="synthetic-consumer-api-key",
        authorized_uids=frozenset({UID}),
        session_timeout_seconds=900,
    )
    active = {"value": config}
    monkeypatch.setattr(
        consumer_config,
        "load_consumer_configuration",
        lambda: active["value"],
    )
    monkeypatch.setattr(session_management, "utc_now", lambda: NOW)
    return active


def app_test():
    return AppTest.from_file(str(APP_PATH)).run()


def click_login(at, email="person@example.test", password="synthetic-password"):
    next(widget for widget in at.text_input if widget.key == "consumer_auth_email").set_value(email)
    next(widget for widget in at.text_input if widget.key == "consumer_auth_password").set_value(password)
    next(widget for widget in at.button if widget.key == "consumer_auth_sign_in_button").click()
    return at.run()


def http_result(monkeypatch, status, payload, calls=None):
    def post(*args, **kwargs):
        assert kwargs["params"]["key"] == "synthetic-consumer-api-key"
        if calls is not None:
            calls.append(True)
        return FakeResponse(status, payload)

    monkeypatch.setattr(
        "auth_firebase.infrastructure.auth_fb.firebase_client_auth_service.requests.post",
        post,
    )


def rendered_text(at):
    values = []
    for kind in ("title", "header", "subheader", "markdown", "caption", "text", "success", "error", "warning"):
        values.extend(str(item.value) for item in at.get(kind))
    return "\n".join(values)


def test_initial_state_renders_login_and_never_authenticates(app_config):
    at = app_test()
    assert any("Sign-in" in str(item.value) for item in at.title)
    assert "Protected Demonstration Content" not in rendered_text(at)
    assert execution_diagnostics.DIAGNOSTIC_ID_KEY in at.session_state
    assert len(at.session_state[execution_diagnostics.DIAGNOSTIC_ID_KEY]) == 32
    assert at.session_state[execution_diagnostics.EXECUTION_COUNT_KEY] == 1
    assert at.session_state[execution_diagnostics.LAST_EXECUTION_UTC_KEY] == NOW
    assert len(at.expander) == 0
    assert not at.exception


@pytest.mark.parametrize(
    ("status", "payload", "message"),
    [
        (400, {"error": {"message": "INVALID_LOGIN_CREDENTIALS"}}, "Check your email and password"),
        (503, {"error": {"message": "UNAVAILABLE"}}, "Unable to complete sign-in right now"),
    ],
)
def test_rejected_credentials_and_service_failures_do_not_establish_session(
    monkeypatch, app_config, status, payload, message
):
    http_result(monkeypatch, status, payload)
    at = click_login(app_test(), password="synthetic-password")
    assert message in rendered_text(at)
    assert SESSION_STATE_KEY not in at.session_state
    assert "Protected Demonstration Content" not in rendered_text(at)
    # AppTest does not emulate Streamlit's browser-side clearing operation;
    # verify the package form exposes the clear-on-submit contract to the client.
    assert at.get("form")[0].proto.form.clear_on_submit is True
    assert not at.exception


def test_successful_but_unauthorized_identity_is_denied(monkeypatch, app_config):
    http_result(
        monkeypatch,
        200,
        {"localId": "not-allowlisted", "email": "nobody@example.test", "idToken": "synthetic-id-token"},
    )
    at = click_login(app_test())
    assert "not authorized" in rendered_text(at)
    assert SESSION_STATE_KEY not in at.session_state
    assert "Protected Demonstration Content" not in rendered_text(at)
    assert len(at.expander) == 0
    assert "authorized-synthetic-uid" not in rendered_text(at)


def test_successful_authorized_login_renders_protected_content(monkeypatch, app_config):
    calls = []
    http_result(
        monkeypatch,
        200,
        {"localId": UID, "email": EMAIL, "idToken": "synthetic-id-token", "refreshToken": "synthetic-refresh"},
        calls,
    )
    at = click_login(app_test())
    assert "Protected Demonstration Content" in rendered_text(at)
    assert len(at.expander) == 1
    assert "Application execution count:" in rendered_text(at)
    assert "Last application execution (UTC):" in rendered_text(at)
    assert "Selected dashboard option: Summary" in rendered_text(at)
    assert "Authenticated session created (UTC):" in rendered_text(at)
    assert "Authenticated session expires (UTC):" in rendered_text(at)
    assert UID in rendered_text(at)
    assert EMAIL in rendered_text(at)
    assert len(calls) == 1
    session = at.session_state[SESSION_STATE_KEY]
    assert session.created_at_utc == NOW
    assert session.expires_at_utc == NOW + timedelta(seconds=900)
    assert "synthetic-password" not in repr(session)
    assert "synthetic-consumer-api-key" not in repr(session)
    assert "synthetic-id-token" not in repr(session)
    assert "synthetic-refresh" not in repr(session)


def test_selectbox_rerun_is_visible_without_authentication_or_deadline_extension(
    monkeypatch, app_config
):
    calls = []
    http_result(monkeypatch, 200, {"localId": UID, "email": EMAIL}, calls)
    at = click_login(app_test())
    session = at.session_state[SESSION_STATE_KEY]
    original_created = session.created_at_utc
    original_deadline = session.expires_at_utc
    diagnostic_id = at.session_state[execution_diagnostics.DIAGNOSTIC_ID_KEY]
    previous_count = at.session_state[execution_diagnostics.EXECUTION_COUNT_KEY]
    times = {"now": NOW + timedelta(seconds=5)}
    monkeypatch.setattr(session_management, "utc_now", lambda: times["now"])
    next(widget for widget in at.selectbox if widget.key == "consumer_dashboard_view").select("Details")
    at.run(timeout=10)
    assert "Protected Demonstration Content" in rendered_text(at)
    assert "Selected dashboard option: Details" in rendered_text(at)
    assert len(at.table) == 1
    assert at.session_state[execution_diagnostics.EXECUTION_COUNT_KEY] > previous_count
    assert at.session_state[execution_diagnostics.LAST_EXECUTION_UTC_KEY] == times["now"]
    assert at.session_state[execution_diagnostics.DIAGNOSTIC_ID_KEY] == diagnostic_id
    assert len(calls) == 1
    current = at.session_state[SESSION_STATE_KEY]
    assert current.identity == session.identity
    assert current.created_at_utc == original_created
    assert current.expires_at_utc == original_deadline
    assert "Remaining session duration: 895 seconds" in rendered_text(at)


def test_summary_selection_and_independent_rerun_update_diagnostics(monkeypatch, app_config):
    calls = []
    http_result(monkeypatch, 200, {"localId": UID, "email": EMAIL}, calls)
    at = click_login(app_test())
    session = at.session_state[SESSION_STATE_KEY]
    deadline = session.expires_at_utc
    count = at.session_state[execution_diagnostics.EXECUTION_COUNT_KEY]
    times = {"now": NOW + timedelta(seconds=11)}
    monkeypatch.setattr(session_management, "utc_now", lambda: times["now"])

    next(widget for widget in at.selectbox if widget.key == "consumer_dashboard_view").select("Details")
    at.run(timeout=10)
    detailed_count = at.session_state[execution_diagnostics.EXECUTION_COUNT_KEY]
    assert detailed_count > count
    assert len(at.table) == 1

    times["now"] = NOW + timedelta(seconds=17)
    next(widget for widget in at.selectbox if widget.key == "consumer_dashboard_view").select("Summary")
    at.run()
    summary_count = at.session_state[execution_diagnostics.EXECUTION_COUNT_KEY]
    assert summary_count > detailed_count
    assert "Selected dashboard option: Summary" in rendered_text(at)
    assert len(at.table) == 0
    assert at.session_state[SESSION_STATE_KEY].expires_at_utc == deadline

    times["now"] = NOW + timedelta(seconds=23)
    at.run()
    assert at.session_state[execution_diagnostics.EXECUTION_COUNT_KEY] > summary_count
    assert at.session_state[execution_diagnostics.LAST_EXECUTION_UTC_KEY] == times["now"]
    assert at.session_state[SESSION_STATE_KEY].expires_at_utc == deadline
    assert len(calls) == 1


def test_diagnostics_do_not_contain_identity_or_credentials(monkeypatch, app_config):
    http_result(
        monkeypatch,
        200,
        {"localId": UID, "email": EMAIL, "idToken": "synthetic-id-token", "refreshToken": "synthetic-refresh"},
    )
    at = click_login(app_test())
    diagnostic_values = {
        key: at.session_state[key]
        for key in (
            execution_diagnostics.DIAGNOSTIC_ID_KEY,
            execution_diagnostics.EXECUTION_COUNT_KEY,
            execution_diagnostics.LAST_EXECUTION_UTC_KEY,
        )
    }
    assert UID not in repr(diagnostic_values)
    assert EMAIL not in repr(diagnostic_values)
    assert "synthetic-id-token" not in repr(diagnostic_values)
    assert "synthetic-refresh" not in repr(diagnostic_values)
    assert "synthetic-consumer-api-key" not in repr(diagnostic_values)


def test_expired_session_is_removed_and_login_returns(app_config, monkeypatch):
    http_result = session_management.create_authorized_session(
        # Construct via the public package DTO imported by the session module.
        session_management.AuthenticatedIdentity(uid=UID, email=EMAIL),
        authorized_uids=app_config["value"].authorized_uids,
        timeout_seconds=60,
        now_utc=NOW,
    )
    at = app_test()
    at.session_state[SESSION_STATE_KEY] = http_result
    monkeypatch.setattr(session_management, "utc_now", lambda: NOW + timedelta(seconds=60))
    at.run()
    assert SESSION_STATE_KEY not in at.session_state
    assert "Protected Demonstration Content" not in rendered_text(at)
    assert "Application Execution Diagnostics" not in rendered_text(at)
    assert "session expired" in rendered_text(at)
    assert "Sign-in" in rendered_text(at)


def test_authorization_withdrawal_invalidates_session(app_config):
    at = app_test()
    at.session_state[SESSION_STATE_KEY] = session_management.create_authorized_session(
        session_management.AuthenticatedIdentity(uid=UID, email=EMAIL),
        authorized_uids=app_config["value"].authorized_uids,
        timeout_seconds=900,
        now_utc=NOW,
    )
    app_config["value"] = ConsumerConfiguration(
        firebase_api_key="synthetic-consumer-api-key",
        authorized_uids=frozenset({"different-uid"}),
        session_timeout_seconds=900,
    )
    at.run()
    assert SESSION_STATE_KEY not in at.session_state
    assert "Protected Demonstration Content" not in rendered_text(at)
    assert "Application Execution Diagnostics" not in rendered_text(at)
    assert "Access was removed" in rendered_text(at)


def test_logout_clears_only_consumer_session(app_config):
    at = app_test()
    at.session_state[SESSION_STATE_KEY] = session_management.create_authorized_session(
        session_management.AuthenticatedIdentity(uid=UID, email=EMAIL),
        authorized_uids=app_config["value"].authorized_uids,
        timeout_seconds=900,
        now_utc=NOW,
    )
    at.session_state["unrelated_consumer_state"] = "preserve-me"
    at.session_state["consumer_auth_password"] = "synthetic-stale-password"
    at.run()
    next(widget for widget in at.button if widget.key == "consumer_sign_out").click()
    at.run()
    assert SESSION_STATE_KEY not in at.session_state
    assert at.session_state["unrelated_consumer_state"] == "preserve-me"
    assert at.session_state["consumer_auth_password"] == ""
    assert "Protected Demonstration Content" not in rendered_text(at)
    assert "Application Execution Diagnostics" not in rendered_text(at)
    assert "Sign-in" in rendered_text(at)


def test_diagnostic_context_survives_logout_but_new_login_gets_new_app_session(
    monkeypatch, app_config
):
    calls = []
    http_result(monkeypatch, 200, {"localId": UID, "email": EMAIL}, calls)
    at = app_test()
    first_session = session_management.create_authorized_session(
        session_management.AuthenticatedIdentity(uid=UID, email=EMAIL),
        authorized_uids=app_config["value"].authorized_uids,
        timeout_seconds=900,
        now_utc=NOW,
    )
    at.session_state[SESSION_STATE_KEY] = first_session
    at.run()
    diagnostic_id = at.session_state[execution_diagnostics.DIAGNOSTIC_ID_KEY]
    next(widget for widget in at.button if widget.key == "consumer_sign_out").click()
    at.run()
    assert SESSION_STATE_KEY not in at.session_state

    relogin_time = NOW + timedelta(minutes=1)
    monkeypatch.setattr(session_management, "utc_now", lambda: relogin_time)
    click_login(at)
    second_session = at.session_state[SESSION_STATE_KEY]
    assert second_session.created_at_utc == relogin_time
    assert second_session.expires_at_utc == relogin_time + timedelta(seconds=900)
    assert at.session_state[execution_diagnostics.DIAGNOSTIC_ID_KEY] == diagnostic_id
    assert len(calls) == 1


def test_two_apptest_instances_have_isolated_sessions(app_config, monkeypatch):
    http_result(monkeypatch, 200, {"localId": UID, "email": EMAIL})
    first = click_login(app_test())
    second = app_test()
    assert SESSION_STATE_KEY in first.session_state
    assert SESSION_STATE_KEY not in second.session_state
    first_id = first.session_state[execution_diagnostics.DIAGNOSTIC_ID_KEY]
    second_id = second.session_state[execution_diagnostics.DIAGNOSTIC_ID_KEY]
    first_count = first.session_state[execution_diagnostics.EXECUTION_COUNT_KEY]
    second_count = second.session_state[execution_diagnostics.EXECUTION_COUNT_KEY]
    assert first_id != second_id
    assert "Protected Demonstration Content" in rendered_text(first)
    assert "Protected Demonstration Content" not in rendered_text(second)
    second.run()
    assert first.session_state[execution_diagnostics.EXECUTION_COUNT_KEY] == first_count
    assert second.session_state[execution_diagnostics.EXECUTION_COUNT_KEY] > second_count


def test_package_injected_configuration_does_not_use_standalone_loader(monkeypatch, app_config):
    loader = Mock(side_effect=AssertionError("standalone config loader used"))
    monkeypatch.setattr(
        "auth_firebase.composition_root.compose_root_config.load_runtime_config",
        loader,
    )
    at = app_test()
    assert not at.exception
    assert SESSION_STATE_KEY not in at.session_state
    loader.assert_not_called()


def test_invalid_consumer_configuration_prevents_protected_content(monkeypatch):
    monkeypatch.setattr(
        consumer_config,
        "load_consumer_configuration",
        Mock(side_effect=ConsumerConfigurationError("synthetic configuration error")),
    )
    at = app_test()
    assert "configuration is missing or invalid" in rendered_text(at)
    assert "Protected Demonstration Content" not in rendered_text(at)
    assert "Application Execution Diagnostics" not in rendered_text(at)


def test_login_widget_keys_are_namespaced_and_password_is_masked(app_config):
    at = app_test()
    password_widget = next(widget for widget in at.text_input if widget.key == "consumer_auth_password")
    assert password_widget.proto.type == 1  # TextInputType.PASSWORD in Streamlit's protobuf enum.
    assert any(widget.key == "consumer_auth_email" for widget in at.text_input)
    assert not at.exception
