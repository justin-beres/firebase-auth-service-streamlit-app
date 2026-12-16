# src/infrastructure/auth_fb/firebase_client_auth_service.py

from typing import Any

import pyrebase
from requests.exceptions import HTTPError

from src.application.app_auth_use_case.fb_auth_dtos import AuthenticatedUserDTO
from src.application.app_auth_use_case.ports import (
    AuthenticationError,
    AuthenticationPort,
)


class FirebaseAuthenticationAdapter(AuthenticationPort):
    def __init__(self,
                 web_config: dict[str, Any]) -> None:
        firebase = pyrebase.initialize_app(web_config)
        self._auth = firebase.auth()

    def authenticate(
            self,
            email: str,
            password: str,
    ) -> AuthenticatedUserDTO:
        try:
            user: dict[str, Any] = self._auth.sign_in_with_email_and_password(
                email,
                password,
            )
        except HTTPError:
            raise AuthenticationError(
                "Firebase Authentication rejected the sign-in request."
            ) from None

        return AuthenticatedUserDTO(
            email=user["email"],
            uid=user["localId"],
        )
