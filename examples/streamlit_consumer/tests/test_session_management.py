from datetime import datetime, timedelta, timezone

import pytest
from auth_firebase import AuthenticatedIdentity

from session_management import (
    SESSION_STATE_KEY,
    ApplicationSession,
    SessionStatus,
    clear_application_session,
    create_authorized_session,
    get_valid_session,
    validate_application_session,
)


UTC = timezone.utc
NOW = datetime(2026, 1, 1, tzinfo=UTC)
IDENTITY = AuthenticatedIdentity(uid="authorized-uid", email="user@example.test")


def create_session(identity=IDENTITY, allowlist=frozenset({"authorized-uid"})):
    return create_authorized_session(
        identity,
        authorized_uids=allowlist,
        timeout_seconds=900,
        now_utc=NOW,
    )


def test_session_created_only_for_authorized_identity_and_uses_absolute_deadline():
    session = create_session()
    assert session is not None
    assert session.created_at_utc == NOW
    assert session.expires_at_utc == NOW + timedelta(seconds=900)
    assert create_session(allowlist=frozenset()) is None
    assert create_session(allowlist=frozenset({"other-uid"})) is None


@pytest.mark.parametrize("timeout", [0, -1, True, "900"])
def test_session_creation_rejects_invalid_timeouts(timeout):
    with pytest.raises(ValueError):
        create_authorized_session(
            IDENTITY,
            authorized_uids=frozenset({"authorized-uid"}),
            timeout_seconds=timeout,
            now_utc=NOW,
        )


def test_session_validity_checks_expiration_and_current_authorization():
    session = create_session()
    assert validate_application_session(
        session,
        authorized_uids=frozenset({"authorized-uid"}),
        now_utc=NOW + timedelta(seconds=899),
    ) is SessionStatus.VALID
    for seconds in (900, 901):
        assert validate_application_session(
            session,
            authorized_uids=frozenset({"authorized-uid"}),
            now_utc=NOW + timedelta(seconds=seconds),
        ) is SessionStatus.EXPIRED
    assert validate_application_session(
        session,
        authorized_uids=frozenset({"withdrawn-uid"}),
        now_utc=NOW + timedelta(seconds=1),
    ) is SessionStatus.UNAUTHORIZED


@pytest.mark.parametrize("session", ["malformed", object()])
def test_malformed_session_is_rejected_and_removed(session):
    state = {SESSION_STATE_KEY: session, "unrelated": "preserved"}
    result, status = get_valid_session(
        state,
        authorized_uids=frozenset({"authorized-uid"}),
        now_utc=NOW,
    )
    assert result is None
    assert status is SessionStatus.INVALID
    assert SESSION_STATE_KEY not in state
    assert state["unrelated"] == "preserved"


@pytest.mark.parametrize(
    "invalid_session",
    [
        ApplicationSession(IDENTITY, NOW.replace(tzinfo=None), NOW + timedelta(seconds=10)),
        ApplicationSession(IDENTITY, NOW, NOW),
        ApplicationSession(IDENTITY, NOW + timedelta(seconds=1), NOW + timedelta(seconds=10)),
    ],
)
def test_invalid_session_timestamps_are_rejected(invalid_session):
    assert validate_application_session(
        invalid_session,
        authorized_uids=frozenset({"authorized-uid"}),
        now_utc=NOW,
    ) is SessionStatus.INVALID


def test_expired_and_withdrawn_sessions_are_removed():
    for allowlist, current, expected in (
        (frozenset({"authorized-uid"}), NOW + timedelta(seconds=900), SessionStatus.EXPIRED),
        (frozenset({"other-uid"}), NOW, SessionStatus.UNAUTHORIZED),
    ):
        state = {SESSION_STATE_KEY: create_session()}
        result, status = get_valid_session(state, authorized_uids=allowlist, now_utc=current)
        assert result is None
        assert status is expected
        assert SESSION_STATE_KEY not in state


def test_ordinary_validations_do_not_extend_deadline():
    session = create_session()
    state = {SESSION_STATE_KEY: session}
    original_expiration = session.expires_at_utc
    for _ in range(3):
        result, status = get_valid_session(
            state,
            authorized_uids=frozenset({"authorized-uid"}),
            now_utc=NOW + timedelta(minutes=1),
        )
        assert result is session
        assert status is SessionStatus.VALID
    assert state[SESSION_STATE_KEY].expires_at_utc == original_expiration


def test_logout_removes_only_consumer_session_and_session_contains_identity_only():
    state = {SESSION_STATE_KEY: create_session(), "consumer_widget": "value"}
    session = state[SESSION_STATE_KEY]
    clear_application_session(state)
    assert SESSION_STATE_KEY not in state
    assert state["consumer_widget"] == "value"
    assert "password" not in repr(session).lower()
    assert "api_key" not in repr(session).lower()
    assert "token" not in repr(session).lower()


def test_separate_state_mappings_do_not_share_sessions():
    first = {SESSION_STATE_KEY: create_session()}
    second = {}
    session, _ = get_valid_session(
        first,
        authorized_uids=frozenset({"authorized-uid"}),
        now_utc=NOW,
    )
    other, status = get_valid_session(
        second,
        authorized_uids=frozenset({"authorized-uid"}),
        now_utc=NOW,
    )
    assert session is not None
    assert other is None
    assert status is SessionStatus.MISSING
