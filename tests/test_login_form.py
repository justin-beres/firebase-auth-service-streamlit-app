from contextlib import nullcontext
from unittest.mock import Mock

import pytest

from auth_firebase.application.app_auth_use_case.fb_auth_dtos import (
    AuthenticationStatus,
    AuthenticatedIdentity,
    LoginResult,
)
from auth_firebase.gui.streamlit.auth_fb import login_form as login_form_module
from auth_firebase.interface_adapters.auth_controllers.auth_controller import (
    AuthController,
)
from auth_firebase.interface_adapters.presenters.auth.auth_presenter import (
    AuthPresenter,
)


class StreamlitFormFakes:
    def __init__(self, monkeypatch, *, submitted):
        self.calls = []
        self.submissions = list(submitted) if isinstance(submitted, list) else [submitted]
        self.write = Mock()
        self.caption = Mock()
        self.set_page_config = Mock()
        self.rerun = Mock()
        self.form_options = None
        self.text_inputs = []

        monkeypatch.setattr(login_form_module.st, "title", Mock())
        monkeypatch.setattr(login_form_module.st, "form", self.form)
        monkeypatch.setattr(login_form_module.st, "columns", self.columns)
        monkeypatch.setattr(login_form_module.st, "text_input", self.text_input)
        monkeypatch.setattr(
            login_form_module.st,
            "form_submit_button",
            self.form_submit_button,
        )
        monkeypatch.setattr(login_form_module.st, "success", Mock())
        monkeypatch.setattr(login_form_module.st, "error", Mock())
        monkeypatch.setattr(login_form_module.st, "write", self.write)
        monkeypatch.setattr(login_form_module.st, "caption", self.caption)
        monkeypatch.setattr(
            login_form_module.st,
            "set_page_config",
            self.set_page_config,
        )
        monkeypatch.setattr(login_form_module.st, "rerun", self.rerun)
        monkeypatch.setattr(
            login_form_module,
            "format_button_auth_sign_in",
            self.format_button,
        )

    def form(self, key, **kwargs):
        self.form_options = (key, kwargs)
        return nullcontext()

    def columns(self, count):
        return (nullcontext(), nullcontext())

    def text_input(self, label, **kwargs):
        self.text_inputs.append((label, kwargs))
        if kwargs.get("type") == "password":
            return "synthetic-password"
        return "person@example.com"

    def form_submit_button(self, label, **kwargs):
        self.calls.append((label, kwargs))
        if self.submissions:
            return self.submissions.pop(0)
        return False

    def format_button(self, key):
        self.calls.append(("format_button", key))


def make_form(controller, *, widget_key_prefix="auth_firebase"):
    return login_form_module.LoginForm(
        auth_controller=controller,
        auth_presenter=AuthPresenter(),
        widget_key_prefix=widget_key_prefix,
    )


def test_unsubmitted_form_returns_none_and_reruns_do_not_authenticate(monkeypatch):
    fakes = StreamlitFormFakes(monkeypatch, submitted=False)
    controller = Mock(spec=AuthController)
    form = make_form(controller)

    assert form.render() is None
    assert form.render() is None

    controller.login.assert_not_called()
    assert fakes.form_options == (
        "auth_firebase_login_form",
        {"clear_on_submit": True, "border": False},
    )
    assert fakes.text_inputs[0][1]["key"] == "auth_firebase_email"
    assert fakes.text_inputs[1][1]["key"] == "auth_firebase_password"
    assert fakes.text_inputs[1][1]["type"] == "password"
    assert fakes.calls[0] == ("format_button", "auth_firebase_sign_in_button")
    fakes.set_page_config.assert_not_called()
    fakes.rerun.assert_not_called()
    fakes.write.assert_not_called()
    fakes.caption.assert_not_called()


def test_explicit_submission_returns_success_once_without_displaying_identity(monkeypatch):
    fakes = StreamlitFormFakes(monkeypatch, submitted=[True, False])
    identity = AuthenticatedIdentity("firebase-uid", "person@example.com")
    result = LoginResult(AuthenticationStatus.SUCCESS, identity)
    controller = Mock(spec=AuthController)
    controller.login.return_value = result
    form = make_form(controller, widget_key_prefix="device_login")

    returned = form.render()
    rerun_result = form.render()

    assert returned is result
    assert rerun_result is None
    controller.login.assert_called_once_with(
        email="person@example.com",
        password="synthetic-password",
    )
    assert fakes.form_options[0] == "device_login_login_form"
    assert fakes.text_inputs[0][1]["key"] == "device_login_email"
    assert fakes.text_inputs[1][1]["key"] == "device_login_password"
    assert fakes.text_inputs[1][1]["type"] == "password"
    fakes.write.assert_not_called()
    fakes.caption.assert_not_called()
    login_form_module.st.success.assert_called_once()
    fakes.set_page_config.assert_not_called()
    fakes.rerun.assert_not_called()


@pytest.mark.parametrize(
    "status",
    [
        AuthenticationStatus.INVALID_CREDENTIALS,
        AuthenticationStatus.SERVICE_UNAVAILABLE,
    ],
)
def test_unsuccessful_result_is_returned_and_feedback_is_safe(monkeypatch, status):
    fakes = StreamlitFormFakes(monkeypatch, submitted=True)
    controller = Mock(spec=AuthController)
    result = LoginResult(status, None)
    controller.login.return_value = result

    returned = make_form(controller).render()

    assert returned is result
    controller.login.assert_called_once()
    login_form_module.st.error.assert_called_once()
    assert "synthetic-password" not in str(login_form_module.st.error.call_args)
    fakes.write.assert_not_called()
    fakes.caption.assert_not_called()


def test_unexpected_exception_becomes_safe_service_result(monkeypatch):
    fakes = StreamlitFormFakes(monkeypatch, submitted=True)
    controller = Mock(spec=AuthController)
    controller.login.side_effect = RuntimeError("private adapter detail")

    result = make_form(controller).render()

    assert result.status is AuthenticationStatus.SERVICE_UNAVAILABLE
    assert result.identity is None
    assert "private adapter detail" not in str(login_form_module.st.error.call_args)
    fakes.set_page_config.assert_not_called()
    fakes.rerun.assert_not_called()


def test_form_rejects_invalid_widget_namespace():
    from auth_firebase import AuthenticationConfigurationError

    with pytest.raises(AuthenticationConfigurationError, match="widget_key_prefix"):
        make_form(Mock(spec=AuthController), widget_key_prefix="bad key")
