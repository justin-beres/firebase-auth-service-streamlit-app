# src/auth_firebase/main.py

"""
Streamlit entry point:
python -m streamlit run src/auth_firebase/main.py.
"""

from pathlib import Path

import sys

PROJECT_ROOT = Path(__file__).resolve().parents[2]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.auth_firebase.gui.streamlit.app import run_app

from src.auth_firebase.composition_root.compose_app_authentication import (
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
