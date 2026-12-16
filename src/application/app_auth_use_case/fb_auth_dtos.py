# /src/application/auth_fb/fb_auth_dtos.py

"""
AuthenticationResultDTO = auth_fb provider output
TenantMembershipDTO = tenant membership projection
LoginRequestDTO = client input
LoginResultDTO = application output
"""

from dataclasses import dataclass



@dataclass(frozen=True)
class AuthenticatedUserDTO:
    email: str
    uid: str
    id_token: str = ""
    refresh_token: str = ""
    display_name: str = ""


"""
@dataclass(frozen=True, slots=True)
class TenantMembershipDTO:
    tenant_id: str
    role: UserRoleEnum
"""


@dataclass(frozen=True, slots=True)
class LoginRequestDTO:
    email: str
    password: str


@dataclass(frozen=True, slots=True)
class LoginResultDTO:
    user_id: str
    email: str
    display_name: str | None = None
