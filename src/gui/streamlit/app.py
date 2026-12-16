# src/gui/streamlit/app.py

from pathlib import Path

import streamlit as st

from src.gui.streamlit.auth_fb.login_form import LoginForm
from src.main.compose_app_authentication import (
    AuthenticationContainer,
    build_authentication_container,
)

# PROJECT_ROOT = Path(__file__).resolve().parents[3]

# this is default icon
_FAVICON_FILE_NAME: str = "favicon.ico"

_FAVICON_DIRECTORY: Path = Path(
    "src/gui/streamlit/static/favicon"
)


def _validate_favicon(
        project_root: Path,
        favicon_path_file: Path | str | None,
) -> Path:
    default_favicon: Path = (
            project_root
            / _FAVICON_DIRECTORY
            / _FAVICON_FILE_NAME
    )

    if favicon_path_file is None:
        return default_favicon

    if not isinstance(favicon_path_file, (Path, str)):
        return default_favicon

    favicon = Path(favicon_path_file)

    if not favicon.is_absolute():
        favicon = project_root / favicon

    if not favicon.is_file():
        return default_favicon

    return favicon


def run_app(
        project_root: Path,
        favicon_path_file: Path | str | None = None,
) -> None:
    favicon: Path = _validate_favicon(
        project_root,
        favicon_path_file,
    )

    st.set_page_config(
        page_title="App Authentication",
        page_icon=favicon,
        layout="centered",
    )

    authentication: AuthenticationContainer = build_authentication_container(
        project_root=project_root,
    )

    LoginForm(
        auth_controller=authentication.auth_controller,
        auth_presenter=authentication.auth_presenter,
    ).render()
