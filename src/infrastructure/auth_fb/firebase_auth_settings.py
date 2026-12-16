# /src/infrastructure/config/firebase_auth_settings.py

from dataclasses import dataclass

from src.infrastructure.secret_provider import SecretProvider


@dataclass(frozen=True, slots=True)
class FirebaseAuthApiSettings:
    api_key: str
    auth_domain: str
    project_id: str
    app_id: str


"""
@dataclass(frozen=True)
class FirebaseAdminSettings:
    database_url: str
    service_account_info: dict[str, Any]


@dataclass(frozen=True, slots=True)
class FirebaseWebSettings:
    client: FirebaseAuthApiSettings
    database_url: str
    storage_bucket: str
    messaging_sender_id: str
"""


def load_firebase_client_settings(
        secret_provider: SecretProvider,
) -> FirebaseAuthApiSettings:
    return FirebaseAuthApiSettings(
        api_key=secret_provider.get_required("FIREBASE_API_KEY"),
        auth_domain=secret_provider.get_required("FIREBASE_AUTH_DOMAIN"),
        project_id=secret_provider.get_required("FIREBASE_PROJECT_ID"),
        app_id=secret_provider.get_required("FIREBASE_APP_ID"),
    )
