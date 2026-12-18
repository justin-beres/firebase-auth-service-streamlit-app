# src/application/app_auth_use_case/ports.py

from typing import Protocol

from auth_firebase.application.app_auth_use_case.fb_auth_dtos import (
    AuthenticatedIdentity,
)


class AuthenticationError(Exception):
    """The submitted credentials were not accepted."""


class AuthenticationServiceError(Exception):
    """Authentication could not be completed because the service failed."""


class AuthenticationPort(Protocol):
    def authenticate(
            self,
            email: str,
            password: str,
    ) -> AuthenticatedIdentity:
        ...
