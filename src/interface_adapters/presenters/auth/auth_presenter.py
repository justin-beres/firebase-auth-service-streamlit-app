# src/interface_adapters/presenters/auth/auth_presenter.py

from dataclasses import dataclass

from src.application.app_auth_use_case.fb_auth_dtos import LoginResultDTO


@dataclass(frozen=True)
class AuthViewModel:
    success: bool
    message: str
    user_id: str | None = None
    email: str | None = None


class AuthPresenter:
    def present_success(self, result: LoginResultDTO) -> AuthViewModel:
        return AuthViewModel(
            success=True,
            message="Signed in successfully.",
            user_id=result.user_id,
            email=result.email,
        )

    def present_authentication_error(self) -> AuthViewModel:
        return AuthViewModel(
            success=False,
            message=(
                "Sign-in failed. Check your email and password, then try again."
            ),
        )

    def present_unexpected_error(self) -> AuthViewModel:
        return AuthViewModel(
            success=False,
            message="Unable to complete sign-in right now. Please try again.",
        )
