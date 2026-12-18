# src/auth_firebase/main.py

"""
Streamlit entry point:
python -m streamlit run src/auth_firebase/main.py.
"""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

from auth_firebase.gui.streamlit.app import run_app

from auth_firebase.composition_root.compose_app_authentication import (
    AuthenticationContainer,
    build_authentication_container,
)


def main():
    authentication: AuthenticationContainer = (
        build_authentication_container(
            project_root=PROJECT_ROOT,
        )
    )

    run_app(
        project_root=PROJECT_ROOT,
        authentication=authentication,
        favicon_path_file=None,
    )


if __name__ == "__main__":
    main()
