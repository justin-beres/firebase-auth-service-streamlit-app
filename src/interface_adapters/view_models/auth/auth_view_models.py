# src/interface_adapters/view_models/auth_view_models.py

from dataclasses import dataclass


@dataclass(frozen=True)
class AuthViewModel:
    success: bool
    message: str
    user_id: str | None = None
    email: str | None = None
