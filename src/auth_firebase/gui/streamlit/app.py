# src/gui/streamlit/app.py

from pathlib import Path

import streamlit as st

from auth_firebase.application.app_auth_use_case.fb_auth_dtos import (
    LoginResult,
)
from auth_firebase.composition_root.compose_app_authentication import (
    AuthenticationContainer,
)

_FAVICON_FILE_NAME: str = "favicon.ico"  # default icon

_FAVICON_DIRECTORY: Path = (
    Path(__file__).resolve().parent / "static" / "favicon"
)


def _validate_favicon(
        project_root: Path,
        favicon_path_file: Path | str | None,
) -> Path:
    default_favicon: Path = _FAVICON_DIRECTORY / _FAVICON_FILE_NAME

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
        authentication: AuthenticationContainer,
        favicon_path_file: Path | str | None = None,
) -> LoginResult | None:
    favicon: Path = _validate_favicon(
        project_root,
        favicon_path_file,
    )

    st.set_page_config(
        page_title="App Authentication",
        page_icon=favicon,
        layout="centered",
    )

    return authentication.login_form.render()
