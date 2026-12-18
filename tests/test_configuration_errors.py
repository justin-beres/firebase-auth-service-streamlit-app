from pathlib import Path
from unittest.mock import Mock

import pytest
import streamlit
from streamlit.errors import StreamlitSecretNotFoundError

from auth_firebase import (
    AuthenticationConfigurationError,
    AuthenticationSettings,
    build_authentication_container,
)
from auth_firebase.composition_root import compose_app_authentication
from auth_firebase.composition_root import compose_root_config
from auth_firebase.infrastructure.auth_fb.firebase_client_auth_service import (
    FirebaseAuthenticationAdapter,
)
from auth_firebase.infrastructure.secret_provider import (
    SecretProvider,
    StreamlitSecretProvider,
)


SYNTHETIC_API_KEY = "synthetic-private-api-key"


@pytest.mark.parametrize("value", [None, 17, "", "   "])
def test_invalid_api_key_raises_safe_public_configuration_error(value):
    with pytest.raises(AuthenticationConfigurationError) as raised:
        AuthenticationSettings(firebase_api_key=value)

    assert SYNTHETIC_API_KEY not in str(raised.value)
    assert repr(value) not in str(raised.value)


def test_invalid_adapter_api_key_raises_public_configuration_error():
    with pytest.raises(AuthenticationConfigurationError):
        FirebaseAuthenticationAdapter(api_key=17)


def test_builder_without_configuration_raises_public_configuration_error():
    with pytest.raises(AuthenticationConfigurationError, match="settings are required"):
        build_authentication_container()


def test_builder_rejects_both_configuration_modes():
    with pytest.raises(AuthenticationConfigurationError, match="either settings or project_root"):
        build_authentication_container(
            Path("."),
            settings=AuthenticationSettings(firebase_api_key=SYNTHETIC_API_KEY),
        )


def test_builder_rejects_invalid_settings_type():
    with pytest.raises(AuthenticationConfigurationError, match="AuthenticationSettings"):
        build_authentication_container(settings=object())


def test_invalid_widget_key_prefix_raises_public_configuration_error():
    with pytest.raises(AuthenticationConfigurationError, match="widget_key_prefix"):
        build_authentication_container(
            settings=AuthenticationSettings(firebase_api_key=SYNTHETIC_API_KEY),
            widget_key_prefix="invalid prefix",
        )


class NoSecrets(SecretProvider):
    def get(self, name: str, default: str | None = None) -> str | None:
        return default


def test_missing_standalone_api_key_raises_public_configuration_error(monkeypatch, tmp_path):
    monkeypatch.setattr(
        compose_root_config,
        "_build_secret_provider",
        lambda *, project_root: NoSecrets(),
    )

    with pytest.raises(AuthenticationConfigurationError, match="FIREBASE_API_KEY"):
        compose_root_config.load_runtime_config(tmp_path)


def test_streamlit_missing_secrets_are_fallback_configuration(monkeypatch):
    class MissingSecrets:
        def get(self, name, default=None):
            raise StreamlitSecretNotFoundError("synthetic missing secrets")

    monkeypatch.setattr(streamlit, "secrets", MissingSecrets())

    with pytest.raises(AuthenticationConfigurationError, match="FIREBASE_API_KEY"):
        StreamlitSecretProvider().get_required("FIREBASE_API_KEY")


def test_unexpected_secret_provider_error_is_not_relabelled(monkeypatch):
    class BrokenSecrets:
        def get(self, name, default=None):
            raise RuntimeError("synthetic programming defect")

    monkeypatch.setattr(streamlit, "secrets", BrokenSecrets())

    with pytest.raises(RuntimeError, match="synthetic programming defect"):
        StreamlitSecretProvider().get_required("FIREBASE_API_KEY")


def test_non_string_standalone_secret_is_rejected_without_echoing_value(monkeypatch):
    class InvalidTypeSecrets:
        def get(self, name, default=None):
            return 123456

    monkeypatch.setattr(streamlit, "secrets", InvalidTypeSecrets())

    with pytest.raises(AuthenticationConfigurationError) as raised:
        StreamlitSecretProvider().get_required("FIREBASE_API_KEY")

    assert "123456" not in str(raised.value)


def test_unexpected_standalone_loader_error_is_not_relabelled(monkeypatch, tmp_path):
    failure = AssertionError("synthetic programming defect")
    monkeypatch.setattr(
        compose_app_authentication,
        "load_runtime_config",
        Mock(side_effect=failure),
    )

    with pytest.raises(AssertionError, match="synthetic programming defect"):
        build_authentication_container(project_root=tmp_path)
