# src/application/app_auth_use_case/ports.py

from typing import Protocol

from src.application.app_auth_use_case.fb_auth_dtos import AuthenticatedUserDTO


class AuthenticationError(Exception):
    """A safe, provider-independent authentication failure."""


class AuthenticationPort(Protocol):
    def authenticate(
            self,
            email: str,
            password: str,
    ) -> AuthenticatedUserDTO:
        ...
