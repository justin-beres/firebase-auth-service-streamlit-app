# src/infrastructure/auth_fb/firebase_client_auth_service.py

from typing import Any

from requests.exceptions import (
    ConnectionError,
    HTTPError,
    RequestException,
    Timeout
)

import requests

from auth_firebase.application.app_auth_use_case.fb_auth_dtos import (
    AuthenticatedIdentity,
)
from auth_firebase.application.app_auth_use_case.ports import (
    AuthenticationError,
    AuthenticationServiceError,
    AuthenticationPort,
)
from auth_firebase.configuration_errors import (
    AuthenticationConfigurationError,
)


class FirebaseAuthenticationAdapter(AuthenticationPort):
    SIGN_IN_ENDPOINT = (
        "https://identitytoolkit.googleapis.com/v1/accounts:signInWithPassword"
    )
    REQUEST_TIMEOUT_SECONDS = 10
    AUTH_REJECTION_CODES = {
        "EMAIL_NOT_FOUND",
        "INVALID_EMAIL",
        "INVALID_LOGIN_CREDENTIALS",
        "INVALID_PASSWORD",
        "USER_DISABLED",
    }

    def __init__(self, *, api_key: str) -> None:
        if not isinstance(api_key, str) or not api_key.strip():
            raise AuthenticationConfigurationError(
                "Firebase API key must be a non-empty string."
            )
        self._api_key = api_key.strip()

    def authenticate(
            self,
            email: str,
            password: str,
    ) -> AuthenticatedIdentity:
        try:
            response = requests.post(
                self.SIGN_IN_ENDPOINT,
                params={"key": self._api_key},
                json={
                    "email": email,
                    "password": password,
                    "returnSecureToken": True,
                },
                timeout=self.REQUEST_TIMEOUT_SECONDS,
            )
        except Timeout:
            raise AuthenticationServiceError(
                "Firebase Authentication request timed out."
            ) from None
        except ConnectionError:
            raise AuthenticationServiceError(
                "Could not connect to Firebase Authentication."
            ) from None
        except RequestException:
            raise AuthenticationServiceError(
                "Firebase Authentication request could not be completed."
            ) from None

        try:
            response.raise_for_status()
        except HTTPError:
            if self._is_authentication_rejection(response):
                raise AuthenticationError(
                    "The email or password was not accepted."
                ) from None
            raise AuthenticationServiceError(
                "Firebase Authentication returned an error."
            ) from None

        try:
            user: Any = response.json()
        except (ValueError, requests.exceptions.JSONDecodeError):
            raise AuthenticationServiceError(
                "Firebase Authentication returned an invalid response."
            ) from None

        if not isinstance(user, dict):
            raise AuthenticationServiceError(
                "Firebase Authentication returned an invalid response."
            )

        user_email = user.get("email")
        user_id = user.get("localId")
        if (
                not isinstance(user_email, str)
                or not user_email.strip()
                or not isinstance(user_id, str)
                or not user_id.strip()
        ):
            raise AuthenticationServiceError(
                "Firebase Authentication returned an invalid response."
            )

        try:
            return AuthenticatedIdentity(
                uid=user_id,
                email=user_email,
            )
        except ValueError:
            raise AuthenticationServiceError(
                "Firebase Authentication returned an invalid response."
            ) from None

    def _is_authentication_rejection(self, response: Any) -> bool:
        if response.status_code != 400:
            return False

        try:
            payload = response.json()
        except (ValueError, requests.exceptions.JSONDecodeError):
            return False

        if not isinstance(payload, dict):
            return False
        error = payload.get("error")
        if not isinstance(error, dict):
            return False
        code = error.get("message")
        return isinstance(code, str) and code in self.AUTH_REJECTION_CODES
