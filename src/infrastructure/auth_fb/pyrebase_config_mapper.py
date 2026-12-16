# src/infrastructure/auth_fb/pyrebase_config_mapper.py

from src.infrastructure.auth_fb.firebase_auth_settings import (
    FirebaseAuthApiSettings,
)

class PyrebaseConfigMapper:
    @staticmethod
    def from_settings(
        settings: FirebaseAuthApiSettings,
    ) -> dict[str, str]:
        return {"apiKey": settings.api_key}
