# /src/main/compose_app_authentication.py

from dataclasses import dataclass
from pathlib import Path

from src.application.app_auth_use_case.ports import AuthenticationPort

from src.application.app_auth_use_case.login_user_use_case import LoginUser

from src.infrastructure.auth_fb.firebase_client_auth_service import (
    FirebaseAuthenticationAdapter,
)
from src.infrastructure.auth_fb.pyrebase_config_mapper import (
    PyrebaseConfigMapper,
)
from src.interface_adapters.auth.auth_controller import (
    AuthController,
)
from src.interface_adapters.presenters.auth.auth_presenter import (
    AuthPresenter,
)

from src.main.compose_root_config import (
    RuntimeConfiguration,
    load_runtime_config,
)


@dataclass(frozen=True, slots=True)
class AuthenticationContainer:
    auth_controller: AuthController
    auth_presenter: AuthPresenter


def build_authentication_service_app(
        project_root: Path,
        app_name: str,
        favicon_file: Path,
        include_login_log: bool,
        include_user_role: bool,
        include_user_profile: bool,
) -> AuthenticationContainer:
    # --- RUNTIME SETTINGS

    runtime: RuntimeConfiguration = (
        load_runtime_config(
            project_root=project_root,
        )
    )

    # --- INFRASTRUCTURE ADAPTER
    pyrebase_config = PyrebaseConfigMapper.from_settings(
        runtime.authentication_settings,
    )

    auth_service: AuthenticationPort = FirebaseAuthenticationAdapter(
        web_config=pyrebase_config,
    )

    # --- APPLICATION USE CASE
    login_user = LoginUser(
        authentication=auth_service,
    )

    # --- INTERFACE ADAPTERS

    auth_controller = AuthController(
        login_user=login_user,
    )

    auth_presenter = AuthPresenter()

    return AuthenticationContainer(
        auth_controller=auth_controller,
        auth_presenter=auth_presenter,
    )
