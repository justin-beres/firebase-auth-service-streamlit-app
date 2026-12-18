import pytest

from authorization import is_authorized


def test_authorization_uses_exact_uid_matching():
    allowlist = frozenset({"User-ABC"})
    assert is_authorized("User-ABC", allowlist)
    assert not is_authorized("user-abc", allowlist)
    assert not is_authorized("User-ABC-suffix", allowlist)
    assert not is_authorized("User-AB", allowlist)
    assert not is_authorized("person@example.test", allowlist)


@pytest.mark.parametrize("allowlist", [frozenset(), set(), [], None])
def test_missing_or_empty_authorization_configuration_fails_closed(allowlist):
    assert not is_authorized("User-ABC", allowlist)


def test_invalid_uid_cannot_be_authorized():
    assert not is_authorized("", frozenset({""}))
    assert not is_authorized(None, frozenset({"User-ABC"}))
