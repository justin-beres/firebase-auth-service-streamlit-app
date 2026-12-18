# src/auth_firebase/__init__.py

from auth_firebase.application.app_auth_use_case.fb_auth_dtos import (
    AuthenticationStatus,
    AuthenticatedIdentity,
    LoginResult,
)
from auth_firebase.composition_root.compose_app_authentication import (
    AuthenticationContainer,
    build_authentication_container,
)
from auth_firebase.infrastructure.auth_fb.firebase_auth_settings import (
    AuthenticationSettings,
)
from auth_firebase.configuration_errors import (
    AuthenticationConfigurationError,
)

__all__ = [
    "AuthenticationConfigurationError",
    "AuthenticationContainer",
    "AuthenticationSettings",
    "AuthenticationStatus",
    "AuthenticatedIdentity",
    "LoginResult",
    "build_authentication_container",
]
