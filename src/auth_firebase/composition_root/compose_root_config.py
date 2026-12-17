# src/composition_root/compose_root_config.py

from dataclasses import dataclass
from pathlib import Path

#
# --- INFRASTRUCTURE CONFIGURATION

from src.auth_firebase.infrastructure.secret_provider import (
    EnvSecretProvider,
    StreamlitSecretProvider,
    FallbackSecretProvider,
    SecretProvider,
)

from src.auth_firebase.infrastructure.auth_fb.firebase_auth_settings import (
    FirebaseAuthApiSettings,
    load_firebase_client_settings,
)

@dataclass(frozen=True, slots=True)
class RuntimeConfiguration:
    authentication_settings: FirebaseAuthApiSettings


def _build_secret_provider(
        *,
        project_root: Path,
) -> SecretProvider:
    secret_provider = FallbackSecretProvider(
        StreamlitSecretProvider(),
        EnvSecretProvider(
            env_path=project_root / ".env",
            require_env_file=False,
        ),
    )
    return secret_provider


def load_runtime_config(
        project_root: Path,
) -> RuntimeConfiguration:
    secret_provider = _build_secret_provider(
        project_root=project_root,
    )

    firebase_auth_settings: FirebaseAuthApiSettings = (
        load_firebase_client_settings(
            secret_provider=secret_provider,
        )
    )

    return RuntimeConfiguration(
        authentication_settings=firebase_auth_settings,
    )
