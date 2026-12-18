from auth_firebase import (
    AuthenticationContainer,
    build_authentication_container,
)


def test_documented_public_imports_are_available():
    assert AuthenticationContainer is not None
    assert callable(build_authentication_container)
