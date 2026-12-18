# src/interface_adapters/presenters/auth_controllers/auth_presenter.py

from auth_firebase.application.app_auth_use_case.fb_auth_dtos import (
    AuthenticationStatus,
    LoginResult,
)
from auth_firebase.interface_adapters.view_models.auth.auth_view_models import (
    AuthViewModel
)


class AuthPresenter:
    @staticmethod
    def present_result(result: LoginResult) -> AuthViewModel:
        if result.status is AuthenticationStatus.SUCCESS:
            return AuthViewModel(
                success=True,
                message="Signed in successfully.",
            )
        if result.status is AuthenticationStatus.INVALID_CREDENTIALS:
            return AuthViewModel(
                success=False,
                message=(
                    ":material/lock: Sign-in failed. Check your email and password, then try again."
                ),
            )
        return AuthViewModel(
            success=False,
            message=":material/error: Unable to complete sign-in right now. Please try again.",
        )
