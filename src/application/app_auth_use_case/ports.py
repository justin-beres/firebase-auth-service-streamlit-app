# src/application/auth_fb/ports.py

from typing import Protocol

from src.application.app_auth_use_case.fb_auth_dtos import AuthenticatedUserDTO


class AuthenticationPort(Protocol):
    def authenticate(
            self,
            email: str,
            password: str,
    ) -> AuthenticatedUserDTO:
        ...
