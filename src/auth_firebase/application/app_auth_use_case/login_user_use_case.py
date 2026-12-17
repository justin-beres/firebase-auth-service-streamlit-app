# src/application/auth_fb/login_user_use_case.py

from src.auth_firebase.application.app_auth_use_case.fb_auth_dtos import (
    AuthenticatedUserDTO,
    LoginRequestDTO,
    LoginResultDTO,
)
from src.auth_firebase.application.app_auth_use_case.ports import (
    AuthenticationPort
)


class LoginUser:
    def __init__(
            self,
            authentication: AuthenticationPort,
    ) -> None:
        self._authentication = authentication

    def execute(
            self,
            request: LoginRequestDTO,
    ) -> LoginResultDTO:
        authenticated_user: AuthenticatedUserDTO = (
            self._authentication.authenticate(
                email=request.email,
                password=request.password,
            ))

        # --- USER PROFILE: FUTURE DEV

        return LoginResultDTO(
            user_id=authenticated_user.uid,
            email=authenticated_user.email,
            # display_name=user.user_name,
        )
