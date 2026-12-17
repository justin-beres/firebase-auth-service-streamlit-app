# src/interface_adapters/presenters/auth_controllers/auth_presenter.py

from src.auth_firebase.application.app_auth_use_case.fb_auth_dtos import (
    LoginResultDTO
)
from src.auth_firebase.interface_adapters.view_models.auth.auth_view_models import (
    AuthViewModel
)


class AuthPresenter:
    @staticmethod
    def present_success(
            result: LoginResultDTO
    ) -> AuthViewModel:
        return AuthViewModel(
            success=True,
            message="Signed in successfully.",
            user_id=result.user_id,
            email=result.email,
        )

    @staticmethod
    def present_authentication_error() -> AuthViewModel:
        return AuthViewModel(
            success=False,
            message=(
                ":material/lock: Sign-in failed. Check your email and password, then try again."
            ),
        )

    @staticmethod
    def present_unexpected_error() -> AuthViewModel:
        return AuthViewModel(
            success=False,
            message=":material/error: Unable to complete sign-in right now. Please try again.",
        )
