# src/application/auth_fb/login_user_use_case.py

from auth_firebase.application.app_auth_use_case.fb_auth_dtos import (
    AuthenticationStatus,
    AuthenticatedIdentity,
    LoginRequestDTO,
    LoginResult,
)
from auth_firebase.application.app_auth_use_case.ports import (
    AuthenticationError,
    AuthenticationPort,
    AuthenticationServiceError,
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
    ) -> LoginResult:
        try:
            authenticated_user: AuthenticatedIdentity = (
                self._authentication.authenticate(
                    email=request.email,
                    password=request.password,
                )
            )
        except AuthenticationError:
            return LoginResult(
                status=AuthenticationStatus.INVALID_CREDENTIALS,
                identity=None,
            )
        except AuthenticationServiceError:
            return LoginResult(
                status=AuthenticationStatus.SERVICE_UNAVAILABLE,
                identity=None,
            )

        return LoginResult(
            status=AuthenticationStatus.SUCCESS,
            identity=authenticated_user,
        )
