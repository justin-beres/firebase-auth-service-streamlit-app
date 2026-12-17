# src/infrastructure/auth_fb/firebase_auth_settings.py

from dataclasses import dataclass

from src.auth_firebase.infrastructure.secret_provider import (
    SecretProvider
)


@dataclass(frozen=True, slots=True)
class FirebaseAuthApiSettings:
    api_key: str


def load_firebase_client_settings(
        secret_provider: SecretProvider,
) -> FirebaseAuthApiSettings:
    return FirebaseAuthApiSettings(
        api_key=secret_provider.get_required("FIREBASE_API_KEY"),
    )
