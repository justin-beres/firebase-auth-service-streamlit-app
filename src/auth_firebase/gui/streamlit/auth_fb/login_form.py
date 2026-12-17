# src/gui/streamlit/auth_fb/login_form.py

import streamlit as st

from src.auth_firebase.application.app_auth_use_case.ports import (
    AuthenticationError
)
from src.auth_firebase.gui.streamlit.shared_streamlit_utils import (
    SIGN_IN_BUTTON_KEY,
    format_button_auth_sign_in,
)
from src.auth_firebase.interface_adapters.auth_controllers.auth_controller import (
    AuthController
)
from src.auth_firebase.interface_adapters.presenters.auth.auth_presenter import (
    AuthPresenter
)


class LoginForm:
    def __init__(
            self,
            auth_controller: AuthController,
            auth_presenter: AuthPresenter,
    ) -> None:
        self.auth_controller = auth_controller
        self.auth_presenter = auth_presenter

    def render(self) -> None:
        st.title(":material/login: Sign-in")

        with st.form(
                "firebase_login",
                clear_on_submit=True,
                border=False,
        ):
            col1, _ = st.columns(2)
            col2, _ = st.columns(2)
            with col1:
                email = st.text_input(
                    ":material/alternate_email: Email Address",
                    placeholder="you@example.com",
                    key="auth_user_name",
                )

            with col2:
                password = st.text_input(
                    ":material/key: Password",
                    type="password",
                    key="auth_pwd",
                )

            format_button_auth_sign_in()
            submitted = st.form_submit_button(
                "Sign-in",
                key=SIGN_IN_BUTTON_KEY,
            )

            if not submitted:
                return

        try:
            login_result = self.auth_controller.login(
                email=email,
                password=password,
            )
        except AuthenticationError:
            view_model = self.auth_presenter.present_authentication_error()
        except Exception:
            view_model = self.auth_presenter.present_unexpected_error()
        else:
            view_model = self.auth_presenter.present_success(login_result)

        if not view_model.success:
            st.error(view_model.message)
            return

        st.success(f":material/lock_open_right: {view_model.message}")
        st.write(
            f":material/id_card: Firebase UID: `{view_model.user_id}`")
        st.write(
            f":material/cloud_done: Instance: `Alerta Alpha`")

        if view_model.email:
            st.caption(
                f":material/alternate_email: Email: {view_model.email}")
