# src/auth_firebase/main.py

"""
Streamlit entry point:
python -m streamlit run src/auth_firebase/main.py.
"""

from pathlib import Path

import streamlit as st

from auth_firebase.gui.streamlit.app import run_app
from auth_firebase.composition_root.compose_app_authentication import (
    AuthenticationContainer,
    build_authentication_container,
)

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def main():
    authentication: AuthenticationContainer = (
        build_authentication_container(
            project_root=PROJECT_ROOT,
        )
    )

    result = run_app(
        project_root=PROJECT_ROOT,
        authentication=authentication,
        favicon_path_file=None,
    )
    if result is not None and result.success and result.identity is not None:
        st.write(f"Firebase UID: `{result.identity.uid}`")
        st.caption(f"Email: {result.identity.email}")


if __name__ == "__main__":
    main()
