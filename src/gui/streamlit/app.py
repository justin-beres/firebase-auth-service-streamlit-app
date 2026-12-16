# src/gui/streamlit/app.py

from pathlib import Path

import streamlit as st

from src.gui.streamlit.auth_fb.login_form import LoginForm
from src.main.compose_app_authentication import (
    AuthenticationContainer,
    build_authentication_container,
)


PROJECT_ROOT = Path(__file__).resolve().parents[3]
FAVICON_FILE = PROJECT_ROOT / "src/gui/streamlit/static/favicon/favicon.ico"


def run_app() -> None:
    st.set_page_config(
        page_title="Firebase Authentication",
        page_icon=FAVICON_FILE,
        layout="centered",
    )

    authentication: AuthenticationContainer = build_authentication_container(
        project_root=PROJECT_ROOT,
    )
    LoginForm(
        auth_controller=authentication.auth_controller,
        auth_presenter=authentication.auth_presenter,
    ).render()
