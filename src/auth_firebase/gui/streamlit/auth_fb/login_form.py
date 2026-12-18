# src/gui/streamlit/auth_fb/login_form.py

import streamlit as st

from auth_firebase.application.app_auth_use_case.fb_auth_dtos import (
    AuthenticationStatus,
    LoginResult,
)
from auth_firebase.application.app_auth_use_case.ports import (
    AuthenticationError
)
from auth_firebase.gui.streamlit.shared_streamlit_utils import (
    format_button_auth_sign_in,
)
from auth_firebase.interface_adapters.auth_controllers.auth_controller import (
    AuthController
)
from auth_firebase.interface_adapters.presenters.auth.auth_presenter import (
    AuthPresenter
)
from auth_firebase.configuration_errors import (
    AuthenticationConfigurationError,
)


class LoginForm:
    def __init__(
            self,
            auth_controller: AuthController,
            auth_presenter: AuthPresenter,
            *,
            widget_key_prefix: str = "auth_firebase",
    ) -> None:
        if (
                not isinstance(widget_key_prefix, str)
                or not widget_key_prefix.strip()
                or not all(
                    character.isalnum() or character in "_-"
                    for character in widget_key_prefix
                )
        ):
            raise AuthenticationConfigurationError(
                "widget_key_prefix must contain only letters, numbers, '_' or '-'."
            )
        self.auth_controller = auth_controller
        self.auth_presenter = auth_presenter
        self.widget_key_prefix = widget_key_prefix

    def render(self) -> LoginResult | None:
        form_key = f"{self.widget_key_prefix}_login_form"
        email_key = f"{self.widget_key_prefix}_email"
        password_key = f"{self.widget_key_prefix}_password"
        button_key = f"{self.widget_key_prefix}_sign_in_button"

        st.title(":material/login: Sign-in")

        with st.form(
                form_key,
                clear_on_submit=True,
                border=False,
        ):
            col1, _ = st.columns(2)
            col2, _ = st.columns(2)
            with col1:
                email = st.text_input(
                    ":material/alternate_email: Email Address",
                    placeholder="you@example.com",
                    key=email_key,
                )

            with col2:
                password = st.text_input(
                    ":material/key: Password",
                    type="password",
                    key=password_key,
                )

            format_button_auth_sign_in(button_key)
            submitted = st.form_submit_button(
                "Sign-in",
                key=button_key,
            )

            if not submitted:
                return

        try:
            result = self.auth_controller.login(
                email=email,
                password=password,
            )
        except AuthenticationError:
            result = LoginResult(
                status=AuthenticationStatus.INVALID_CREDENTIALS,
                identity=None,
            )
        except Exception:
            result = LoginResult(
                status=AuthenticationStatus.SERVICE_UNAVAILABLE,
                identity=None,
            )

        view_model = self.auth_presenter.present_result(result)
        if not view_model.success:
            st.error(view_model.message)
        else:
            st.success(f":material/lock_open_right: {view_model.message}")

        return result
