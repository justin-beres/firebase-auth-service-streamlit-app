# src/main/compose_app_authentication.py

from dataclasses import dataclass
from pathlib import Path

from src.application.app_auth_use_case.ports import (
    AuthenticationPort
)
from src.application.app_auth_use_case.login_user_use_case import (
    LoginUser
)
from src.infrastructure.auth_fb.firebase_client_auth_service import (
    FirebaseAuthenticationAdapter,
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


def build_authentication_container(
        project_root: Path,
) -> AuthenticationContainer:
    runtime: RuntimeConfiguration = (
        load_runtime_config(
            project_root=project_root,
        )
    )

    auth_service: AuthenticationPort = FirebaseAuthenticationAdapter(
        api_key=runtime.authentication_settings.api_key,
    )

    login_user: LoginUser = LoginUser(
        authentication=auth_service,
    )

    auth_controller = AuthController(
        login_user=login_user,
    )

    auth_presenter = AuthPresenter()

    return AuthenticationContainer(
        auth_controller=auth_controller,
        auth_presenter=auth_presenter,
    )
