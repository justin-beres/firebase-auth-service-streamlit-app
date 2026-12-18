# src/composition_root/compose_app_authentication.py

from dataclasses import dataclass
from pathlib import Path

from auth_firebase.application.app_auth_use_case.ports import (
    AuthenticationPort
)
from auth_firebase.application.app_auth_use_case.login_user_use_case import (
    LoginUser
)
from auth_firebase.infrastructure.auth_fb.firebase_client_auth_service import (
    FirebaseAuthenticationAdapter,
)
from auth_firebase.interface_adapters.auth_controllers.auth_controller import (
    AuthController,
)
from auth_firebase.interface_adapters.presenters.auth.auth_presenter import (
    AuthPresenter,
)
from auth_firebase.composition_root.compose_root_config import (
    RuntimeConfiguration,
    load_runtime_config,
)
from auth_firebase.gui.streamlit.auth_fb.login_form import LoginForm
from auth_firebase.infrastructure.auth_fb.firebase_auth_settings import (
    AuthenticationConfigurationError,
    AuthenticationSettings,
)


@dataclass(frozen=True, slots=True)
class AuthenticationContainer:
    auth_controller: AuthController
    auth_presenter: AuthPresenter
    login_form: LoginForm


def build_authentication_container(
        project_root: Path | None = None,
        *,
        settings: AuthenticationSettings | None = None,
        widget_key_prefix: str = "auth_firebase",
) -> AuthenticationContainer:
    if settings is not None and project_root is not None:
        raise AuthenticationConfigurationError(
            "Pass either settings or project_root, not both."
        )

    if settings is None:
        if project_root is None:
            raise AuthenticationConfigurationError(
                "Authentication settings are required."
            )
        if not isinstance(project_root, Path):
            raise AuthenticationConfigurationError(
                "project_root must be a pathlib.Path."
            )
        runtime: RuntimeConfiguration = load_runtime_config(
            project_root=project_root,
        )
        settings = runtime.authentication_settings
    elif not isinstance(settings, AuthenticationSettings):
        raise AuthenticationConfigurationError(
            "settings must be an AuthenticationSettings instance."
        )

    auth_service: AuthenticationPort = FirebaseAuthenticationAdapter(
        api_key=settings.firebase_api_key,
    )

    login_user: LoginUser = LoginUser(
        authentication=auth_service,
    )

    auth_controller = AuthController(
        login_user=login_user,
    )

    auth_presenter = AuthPresenter()
    login_form = LoginForm(
        auth_controller=auth_controller,
        auth_presenter=auth_presenter,
        widget_key_prefix=widget_key_prefix,
    )

    return AuthenticationContainer(
        auth_controller=auth_controller,
        auth_presenter=auth_presenter,
        login_form=login_form,
    )
