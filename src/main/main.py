# src/main/main.py

"""
Streamlit entry point: python -m streamlit run src/main/main.py.
"""

from pathlib import Path

import sys

PROJECT_ROOT = Path(__file__).resolve().parents[2]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import logging

from src.main.legacy.compose_streamlit_app import (
    build_authentication_service_app
)

APP_NAME = "Name of This App"
PATH_FILE_FAVICON = PROJECT_ROOT / "src/gui/streamlit/static/favicon" / "favicon.ico"
INCLUDE_LOGIN_LOG: bool = False
INCLUDE_USER_ROLE: bool = False
INCLUDE_USER_PROFILE: bool = False


def configure_logging() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(levelname)s |  %(message)s | %(filename)s:%(lineno)d",
    )


def main(
        app_name: str = APP_NAME,
        favicon_file: Path = PATH_FILE_FAVICON,
        include_login_log: bool = INCLUDE_LOGIN_LOG,
        include_user_role: bool = INCLUDE_USER_ROLE,
        include_user_profile: bool = INCLUDE_USER_PROFILE,
) -> None:

    build_authentication_service_app(
        project_root=PROJECT_ROOT,
        app_name=app_name,
        favicon_file=favicon_file,
        include_login_log=include_login_log,
        include_user_role=include_user_role,
        include_user_profile=include_user_profile,
    ).run()


if __name__ == "__main__":
    main()
