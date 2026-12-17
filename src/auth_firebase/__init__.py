# src/auth_firebase/__init__.py

from auth_firebase.composition_root.compose_app_authentication import (
    AuthenticationContainer,
    build_authentication_container,
)

__all__ = [
    "AuthenticationContainer",
    "build_authentication_container",
]
