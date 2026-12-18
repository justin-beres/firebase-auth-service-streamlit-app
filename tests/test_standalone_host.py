from unittest.mock import Mock

from auth_firebase.application.app_auth_use_case.fb_auth_dtos import (
    AuthenticationStatus,
    AuthenticatedIdentity,
    LoginResult,
)
from auth_firebase.gui.streamlit import app as standalone_app
from auth_firebase import main as standalone_main


def test_standalone_host_renders_the_container_login_form(monkeypatch, tmp_path):
    identity = AuthenticatedIdentity("firebase-uid", "person@example.com")
    result = LoginResult(AuthenticationStatus.SUCCESS, identity)
    container = Mock()
    container.login_form.render.return_value = result
    set_page_config = Mock()
    monkeypatch.setattr(standalone_app.st, "set_page_config", set_page_config)

    returned = standalone_app.run_app(
        project_root=tmp_path,
        authentication=container,
    )

    assert returned is result
    container.login_form.render.assert_called_once_with()
    set_page_config.assert_called_once()


def test_standalone_main_displays_identity_outside_reusable_form(monkeypatch):
    identity = AuthenticatedIdentity("firebase-uid", "person@example.com")
    result = LoginResult(AuthenticationStatus.SUCCESS, identity)
    container = Mock()
    builder = Mock(return_value=container)
    run_app = Mock(return_value=result)
    write = Mock()
    caption = Mock()
    monkeypatch.setattr(standalone_main, "build_authentication_container", builder)
    monkeypatch.setattr(standalone_main, "run_app", run_app)
    monkeypatch.setattr(standalone_main.st, "write", write)
    monkeypatch.setattr(standalone_main.st, "caption", caption)

    standalone_main.main()

    builder.assert_called_once_with(project_root=standalone_main.PROJECT_ROOT)
    run_app.assert_called_once_with(
        project_root=standalone_main.PROJECT_ROOT,
        authentication=container,
        favicon_path_file=None,
    )
    write.assert_called_once_with("Firebase UID: `firebase-uid`")
    caption.assert_called_once_with("Email: person@example.com")
