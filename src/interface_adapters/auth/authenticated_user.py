# /src/interface_adapters/auth_gs/authenticated_user.py

from dataclasses import dataclass


@dataclass(frozen=True)
class RawAuthenticatedUser:
    user_id: str
    email: str | None = None
    is_development_user: bool = False