# src/application/app_auth_use_case/fb_auth_dtos.py

"""
AuthenticationResultDTO = auth_fb provider output
LoginRequestDTO = client input
LoginResultDTO = application output
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class AuthenticatedUserDTO:
    email: str
    uid: str


@dataclass(frozen=True, slots=True)
class LoginRequestDTO:
    email: str
    password: str


@dataclass(frozen=True, slots=True)
class LoginResultDTO:
    user_id: str
    email: str
    display_name: str | None = None
