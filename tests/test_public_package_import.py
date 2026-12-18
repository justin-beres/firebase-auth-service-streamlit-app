from inspect import Parameter, signature

import auth_firebase
from auth_firebase import (
    AuthenticationConfigurationError,
    AuthenticationContainer,
    AuthenticationSettings,
    AuthenticationStatus,
    AuthenticatedIdentity,
    LoginResult,
    build_authentication_container,
)


def test_documented_public_imports_are_available():
    assert auth_firebase.__all__ == [
        "AuthenticationConfigurationError",
        "AuthenticationContainer",
        "AuthenticationSettings",
        "AuthenticationStatus",
        "AuthenticatedIdentity",
        "LoginResult",
        "build_authentication_container",
    ]
    assert AuthenticationConfigurationError is not None
    assert AuthenticationSettings is not None
    assert AuthenticationContainer is not None
    assert AuthenticatedIdentity is not None
    assert AuthenticationStatus is not None
    assert LoginResult is not None
    assert callable(build_authentication_container)


def test_documented_builder_signature_is_preserved():
    parameters = signature(build_authentication_container).parameters
    assert list(parameters) == ["project_root", "settings", "widget_key_prefix"]
    assert parameters["project_root"].default is None
    assert parameters["settings"].kind is Parameter.KEYWORD_ONLY
    assert parameters["widget_key_prefix"].kind is Parameter.KEYWORD_ONLY
    assert parameters["widget_key_prefix"].default == "auth_firebase"
