# src/application/app_auth_use_case/fb_auth_dtos.py

"""
AuthenticationResultDTO = auth_fb provider output
LoginRequestDTO = client input
LoginResultDTO = application output
"""

from dataclasses import dataclass, field
from enum import StrEnum


@dataclass(frozen=True)
class AuthenticatedIdentity:
    uid: str
    email: str

    def __post_init__(self) -> None:
        if (
                not isinstance(self.uid, str)
                or not self.uid.strip()
                or any(character.isspace() for character in self.uid)
                or not isinstance(self.email, str)
                or not self.email.strip()
                or any(character.isspace() for character in self.email)
                or self.email.count("@") != 1
                or not all(self.email.split("@"))
        ):
            raise ValueError(
                "An authenticated identity requires a non-empty UID and valid email."
            )


class AuthenticationStatus(StrEnum):
    SUCCESS = "success"
    INVALID_CREDENTIALS = "invalid_credentials"
    SERVICE_UNAVAILABLE = "service_unavailable"


@dataclass(frozen=True, slots=True)
class LoginRequestDTO:
    email: str
    password: str = field(repr=False)


@dataclass(frozen=True, slots=True)
class LoginResult:
    status: AuthenticationStatus
    identity: AuthenticatedIdentity | None

    def __post_init__(self) -> None:
        if not isinstance(self.status, AuthenticationStatus):
            raise TypeError("Login result status must be an AuthenticationStatus.")

        if self.status is AuthenticationStatus.SUCCESS:
            if not isinstance(self.identity, AuthenticatedIdentity):
                raise ValueError(
                    "A successful login result requires an authenticated identity."
                )
        elif self.identity is not None:
            raise ValueError(
                "An unsuccessful login result cannot contain an identity."
            )

    @property
    def success(self) -> bool:
        return self.status is AuthenticationStatus.SUCCESS


# Compatibility names for the existing internal DTO imports.
AuthenticatedUserDTO = AuthenticatedIdentity
LoginResultDTO = LoginResult
