# /src/main/compose_root_config.py

from dataclasses import dataclass
from pathlib import Path

#
# --- INFRASTRUCTURE CONFIGURATION

from src.infrastructure.config.app_config_loader import (
    AppConfigLoader,
)
from src.infrastructure.config.app_config_models import (
    AppRuntimeConfig,
)
from src.infrastructure.secret_provider import (
    EnvSecretProvider,
    StreamlitSecretProvider,
    FallbackSecretProvider,
    SecretProvider,
)

from src.infrastructure.config.settings_loader import (
    load_settings,
)

from src.infrastructure.config.settings_model import (
    Settings,
)

from src.infrastructure.auth_fb.firebase_auth_settings import (
    FirebaseAuthApiSettings,
    load_firebase_client_settings,
)

import logging


@dataclass(frozen=True, slots=True)
class RuntimeConfiguration:
    authentication_settings: FirebaseAuthApiSettings
    project_settings: Settings
    app_config: AppRuntimeConfig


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
    logging.info("Project root resolved: %s", project_root)

    secret_provider = _build_secret_provider(
        project_root=project_root,
    )

    firebase_auth_settings: FirebaseAuthApiSettings = (
        load_firebase_client_settings(
            secret_provider=secret_provider,
        )
    )

    project_settings = load_settings(
        project_root=project_root,
        secret_provider=secret_provider,
    )

    app_config = AppConfigLoader.load_from_json(
        project_settings.config_path,
        project_root=project_root,
    )

    return RuntimeConfiguration(
        authentication_settings=firebase_auth_settings,
        project_settings=project_settings,
        app_config=app_config,
    )
