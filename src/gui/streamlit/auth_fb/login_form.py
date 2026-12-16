# src/gui/streamlit/auth_fb/login_form.py

import streamlit as st

from src.application.app_auth_use_case.ports import AuthenticationError
from src.interface_adapters.auth.auth_controller import AuthController
from src.interface_adapters.presenters.auth.auth_presenter import AuthPresenter


class LoginForm:
    def __init__(
            self,
            auth_controller: AuthController,
            auth_presenter: AuthPresenter,
    ) -> None:
        self.auth_controller = auth_controller
        self.auth_presenter = auth_presenter

    def render(self) -> None:
        st.title("Sign in")
        with st.form("firebase_login", clear_on_submit=True):
            email = st.text_input(
                "Email address",
                placeholder="you@example.com",
                key="auth_user_name",
            )
            password = st.text_input(
                "Password",
                type="password",
                key="auth_pwd",
            )
            submitted = st.form_submit_button("Sign in")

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

        st.success(view_model.message)
        st.write(f"Firebase UID: `{view_model.user_id}`")
        if view_model.email:
            st.caption(f"Email: {view_model.email}")
