# /src/domain/firebase/repositories.py

from typing import Protocol
from src.application.app_auth_use_case.fb_auth_dtos import AuthenticatedUserDTO


class AuthProvider(Protocol):
    def authenticate(self, email: str, password: str) -> AuthenticatedUserDTO:
        ...