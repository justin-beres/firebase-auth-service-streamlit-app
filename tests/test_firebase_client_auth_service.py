# tests/test_firebase_client_auth_service.py

from unittest.mock import Mock

import pytest
import requests

from auth_firebase.application.app_auth_use_case.fb_auth_dtos import (
    AuthenticatedIdentity,
)
from auth_firebase.application.app_auth_use_case.ports import (
    AuthenticationError,
    AuthenticationServiceError,
)
from auth_firebase.infrastructure.auth_fb.firebase_auth_settings import (
    AuthenticationSettings,
    load_firebase_client_settings,
)
from auth_firebase.configuration_errors import (
    AuthenticationConfigurationError,
)
from auth_firebase.infrastructure.auth_fb.firebase_client_auth_service import (
    FirebaseAuthenticationAdapter,
)
from auth_firebase.infrastructure.secret_provider import SecretProvider


API_KEY = "test-api-key"
EMAIL = "person@example.com"
PASSWORD = "test-password"


def make_response(payload, *, status_code=200):
    response = Mock()
    response.status_code = status_code
    response.json.return_value = payload
    if status_code >= 400:
        response.raise_for_status.side_effect = requests.HTTPError(
            "sensitive provider response",
            response=response,
        )
    return response


def make_adapter():
    return FirebaseAuthenticationAdapter(api_key=API_KEY)


def test_success_sends_auth_request_and_maps_uid_and_email(monkeypatch):
    response = make_response(
        {
            "email": EMAIL,
            "localId": "firebase-uid-123",
            "idToken": "sensitive-id-token",
            "refreshToken": "sensitive-refresh-token",
        }
    )
    post = Mock(return_value=response)
    monkeypatch.setattr(
        "auth_firebase.infrastructure.auth_fb.firebase_client_auth_service.requests.post",
        post,
    )

    user = make_adapter().authenticate(EMAIL, PASSWORD)

    assert user == AuthenticatedIdentity(
        uid="firebase-uid-123",
        email=EMAIL,
    )
    post.assert_called_once_with(
        FirebaseAuthenticationAdapter.SIGN_IN_ENDPOINT,
        params={"key": API_KEY},
        json={
            "email": EMAIL,
            "password": PASSWORD,
            "returnSecureToken": True,
        },
        timeout=FirebaseAuthenticationAdapter.REQUEST_TIMEOUT_SECONDS,
    )


def test_invalid_credentials_raise_safe_authentication_error(monkeypatch):
    response = make_response(
        {"error": {"message": "INVALID_PASSWORD"}},
        status_code=400,
    )
    monkeypatch.setattr(
        "auth_firebase.infrastructure.auth_fb.firebase_client_auth_service.requests.post",
        Mock(return_value=response),
    )

    with pytest.raises(AuthenticationError) as raised:
        make_adapter().authenticate(EMAIL, PASSWORD)

    assert str(raised.value) == "The email or password was not accepted."
    assert API_KEY not in str(raised.value)
    assert PASSWORD not in str(raised.value)
    assert "sensitive provider response" not in str(raised.value)


@pytest.mark.parametrize(
    "request_error",
    [
        requests.ConnectionError("sensitive request details"),
        requests.Timeout("sensitive request details"),
    ],
    ids=["connection-failure", "timeout"],
)
def test_connection_and_timeout_failures_are_safe(monkeypatch, request_error):
    monkeypatch.setattr(
        "auth_firebase.infrastructure.auth_fb.firebase_client_auth_service.requests.post",
        Mock(side_effect=request_error),
    )

    with pytest.raises(AuthenticationServiceError) as raised:
        make_adapter().authenticate(EMAIL, PASSWORD)

    assert "sensitive request details" not in str(raised.value)
    assert PASSWORD not in str(raised.value)
    assert API_KEY not in str(raised.value)


def test_non_authentication_http_error_is_service_error(monkeypatch):
    response = make_response(
        {"error": {"message": "API_KEY_INVALID"}},
        status_code=400,
    )
    monkeypatch.setattr(
        "auth_firebase.infrastructure.auth_fb.firebase_client_auth_service.requests.post",
        Mock(return_value=response),
    )

    with pytest.raises(AuthenticationServiceError) as raised:
        make_adapter().authenticate(EMAIL, PASSWORD)

    assert str(raised.value) == "Firebase Authentication returned an error."
    assert API_KEY not in str(raised.value)
    assert "API_KEY_INVALID" not in str(raised.value)


@pytest.mark.parametrize(
    "payload",
    [
        ["unexpected", "list"],
        {"email": EMAIL},
        {"localId": "firebase-uid-123"},
        {"email": "  ", "localId": "firebase-uid-123"},
        {"email": EMAIL, "localId": "  "},
        {"email": "not-an-email", "localId": "firebase-uid-123"},
    ],
    ids=[
        "non-object",
        "missing-uid",
        "missing-email",
        "empty-email",
        "empty-uid",
        "invalid-email",
    ],
)
def test_malformed_success_payload_is_service_error(monkeypatch, payload):
    response = make_response(payload)
    monkeypatch.setattr(
        "auth_firebase.infrastructure.auth_fb.firebase_client_auth_service.requests.post",
        Mock(return_value=response),
    )

    with pytest.raises(AuthenticationServiceError) as raised:
        make_adapter().authenticate(EMAIL, PASSWORD)

    assert str(raised.value) == (
        "Firebase Authentication returned an invalid response."
    )


def test_invalid_json_payload_is_service_error(monkeypatch):
    response = make_response(None)
    response.json.side_effect = ValueError("sensitive response body")
    monkeypatch.setattr(
        "auth_firebase.infrastructure.auth_fb.firebase_client_auth_service.requests.post",
        Mock(return_value=response),
    )

    with pytest.raises(AuthenticationServiceError) as raised:
        make_adapter().authenticate(EMAIL, PASSWORD)

    assert str(raised.value) == (
        "Firebase Authentication returned an invalid response."
    )
    assert "sensitive response body" not in str(raised.value)


class MissingSecretProvider(SecretProvider):
    def get(self, name: str, default: str | None = None) -> str | None:
        return default


def test_missing_api_key_configuration_is_clear_and_safe():
    with pytest.raises(AuthenticationConfigurationError) as raised:
        load_firebase_client_settings(MissingSecretProvider())

    assert str(raised.value) == (
        "Required configuration value FIREBASE_API_KEY must be a non-empty string."
    )


def test_firebase_settings_alias_is_removed():
    import auth_firebase.infrastructure.auth_fb.firebase_auth_settings as settings_module

    assert not hasattr(settings_module, "FirebaseAuthApiSettings")
    assert AuthenticationSettings(firebase_api_key=API_KEY).firebase_api_key == API_KEY
