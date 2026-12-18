from dataclasses import FrozenInstanceError
from pathlib import Path
from unittest.mock import Mock

import pytest

from auth_firebase import (
    AuthenticationConfigurationError,
    AuthenticationSettings,
    AuthenticationStatus,
    AuthenticatedIdentity,
    LoginResult,
    build_authentication_container,
)
from auth_firebase.application.app_auth_use_case.fb_auth_dtos import (
    LoginRequestDTO,
)
from auth_firebase.application.app_auth_use_case.login_user_use_case import (
    LoginUser,
)
from auth_firebase.application.app_auth_use_case.ports import (
    AuthenticationError,
    AuthenticationServiceError,
)
from auth_firebase.composition_root import compose_app_authentication as root
from auth_firebase.composition_root.compose_root_config import (
    RuntimeConfiguration,
)
from auth_firebase.infrastructure.auth_fb.firebase_auth_settings import (
    AuthenticationSettings as SettingsFromSettingsModule,
)


TEST_API_KEY = "synthetic-api-key"
TEST_PASSWORD = "synthetic-password"


def test_authentication_settings_is_immutable_and_hides_key():
    settings = AuthenticationSettings(firebase_api_key=TEST_API_KEY)

    assert repr(settings) == "AuthenticationSettings()"
    assert TEST_API_KEY not in repr(settings)
    with pytest.raises(FrozenInstanceError):
        settings.firebase_api_key = "changed"


@pytest.mark.parametrize("value", ["", "   ", None, 42, object()])
def test_authentication_settings_rejects_invalid_keys_without_echoing_value(value):
    with pytest.raises(AuthenticationConfigurationError) as raised:
        AuthenticationSettings(firebase_api_key=value)

    assert TEST_API_KEY not in str(raised.value)
    assert repr(value) not in str(raised.value)


def test_authentication_settings_requires_a_key():
    with pytest.raises(TypeError, match="firebase_api_key"):
        AuthenticationSettings()


def test_login_request_repr_does_not_expose_password():
    request = LoginRequestDTO("person@example.com", TEST_PASSWORD)

    assert TEST_PASSWORD not in repr(request)


@pytest.mark.parametrize(
    "uid,email",
    [
        ("", "person@example.com"),
        ("uid", "  "),
        (None, "person@example.com"),
        ("uid", "not-an-email"),
    ],
)
def test_authenticated_identity_requires_uid_and_email(uid, email):
    with pytest.raises(ValueError):
        AuthenticatedIdentity(uid=uid, email=email)


def test_login_result_rejects_inconsistent_status_and_identity_pairs():
    identity = AuthenticatedIdentity(uid="firebase-uid", email="person@example.com")

    with pytest.raises(ValueError):
        LoginResult(AuthenticationStatus.SUCCESS, None)
    with pytest.raises(ValueError):
        LoginResult(AuthenticationStatus.INVALID_CREDENTIALS, identity)
    with pytest.raises(TypeError):
        LoginResult("success", identity)


def test_login_result_holds_only_identity_and_status():
    result = LoginResult(
        AuthenticationStatus.SUCCESS,
        AuthenticatedIdentity(uid="firebase-uid", email="person@example.com"),
    )

    assert result.success
    assert result.identity.uid == "firebase-uid"
    assert result.identity.email == "person@example.com"
    assert not hasattr(result, "password")
    assert not hasattr(result.identity, "firebase_api_key")
    assert not hasattr(result.identity, "id_token")
    assert not hasattr(result.identity, "refresh_token")
    assert TEST_PASSWORD not in repr(result)
    assert TEST_API_KEY not in repr(result)


class FakeAuthentication:
    def __init__(self, output=None, error=None):
        self.output = output
        self.error = error
        self.calls = []

    def authenticate(self, email, password):
        self.calls.append((email, password))
        if self.error is not None:
            raise self.error
        return self.output


@pytest.mark.parametrize(
    "error,status",
    [
        (AuthenticationError("bad credentials"), AuthenticationStatus.INVALID_CREDENTIALS),
        (AuthenticationServiceError("private transport details"), AuthenticationStatus.SERVICE_UNAVAILABLE),
    ],
)
def test_login_use_case_maps_expected_authentication_failures(error, status):
    authentication = FakeAuthentication(error=error)
    use_case = LoginUser(authentication=authentication)

    result = use_case.execute(LoginRequestDTO("person@example.com", TEST_PASSWORD))

    assert result.status is status
    assert result.identity is None
    assert TEST_PASSWORD not in repr(result)
    assert "private transport details" not in repr(result)


def test_login_use_case_returns_firebase_identity_on_success():
    identity = AuthenticatedIdentity(uid="firebase-uid", email="person@example.com")
    authentication = FakeAuthentication(output=identity)
    result = LoginUser(authentication).execute(
        LoginRequestDTO("unverified-input@example.com", TEST_PASSWORD)
    )

    assert result.status is AuthenticationStatus.SUCCESS
    assert result.identity is identity
    assert authentication.calls == [("unverified-input@example.com", TEST_PASSWORD)]


def test_injected_builder_avoids_standalone_configuration_and_network(monkeypatch, tmp_path):
    config_loader = Mock(side_effect=AssertionError("standalone config was read"))
    monkeypatch.setattr(root, "load_runtime_config", config_loader)
    monkeypatch.setattr(
        "auth_firebase.infrastructure.auth_fb.firebase_client_auth_service.requests.post",
        Mock(side_effect=AssertionError("network was called")),
    )
    monkeypatch.chdir(tmp_path)

    container = build_authentication_container(
        settings=AuthenticationSettings(firebase_api_key=TEST_API_KEY),
        widget_key_prefix="device_auth",
    )

    assert container.auth_controller is container.login_form.auth_controller
    assert container.auth_presenter is container.login_form.auth_presenter
    assert container.login_form.widget_key_prefix == "device_auth"
    config_loader.assert_not_called()


@pytest.mark.parametrize(
    "kwargs",
    [
        {},
        {
            "settings": AuthenticationSettings(firebase_api_key=TEST_API_KEY),
            "project_root": Path("."),
        },
    ],
)
def test_builder_rejects_missing_or_ambiguous_configuration(kwargs):
    with pytest.raises(AuthenticationConfigurationError):
        build_authentication_container(**kwargs)


def test_existing_standalone_project_root_builder_path_is_preserved(monkeypatch, tmp_path):
    settings = AuthenticationSettings(firebase_api_key=TEST_API_KEY)
    loader = Mock(return_value=RuntimeConfiguration(authentication_settings=settings))
    monkeypatch.setattr(root, "load_runtime_config", loader)

    container = build_authentication_container(tmp_path)

    loader.assert_called_once_with(project_root=tmp_path)
    assert container.auth_controller._login_user._authentication._api_key == TEST_API_KEY


def test_canonical_settings_import_is_the_only_settings_name():
    assert SettingsFromSettingsModule is AuthenticationSettings
    assert not hasattr(AuthenticationSettings(firebase_api_key=TEST_API_KEY), "api_key")
    import auth_firebase.infrastructure.auth_fb.firebase_auth_settings as settings_module

    assert not hasattr(settings_module, "FirebaseAuthApiSettings")


def test_legacy_dto_aliases_are_removed():
    import auth_firebase.application.app_auth_use_case.fb_auth_dtos as dto_module

    assert not hasattr(dto_module, "AuthenticatedUserDTO")
    assert not hasattr(dto_module, "LoginResultDTO")
