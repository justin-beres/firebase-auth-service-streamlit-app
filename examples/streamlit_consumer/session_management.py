"""Consumer-owned, in-memory application session helpers."""

from collections.abc import MutableMapping
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from enum import StrEnum

from auth_firebase import AuthenticatedIdentity

from authorization import is_authorized


SESSION_STATE_KEY = "consumer_demo.application_session"


@dataclass(frozen=True, slots=True)
class ApplicationSession:
    identity: AuthenticatedIdentity
    created_at_utc: datetime
    expires_at_utc: datetime


class SessionStatus(StrEnum):
    VALID = "valid"
    MISSING = "missing"
    INVALID = "invalid"
    EXPIRED = "expired"
    UNAUTHORIZED = "unauthorized"


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def create_authorized_session(
    identity: AuthenticatedIdentity,
    *,
    authorized_uids: frozenset[str],
    timeout_seconds: int,
    now_utc: datetime,
) -> ApplicationSession | None:
    if not isinstance(identity, AuthenticatedIdentity):
        return None
    if not is_authorized(identity.uid, authorized_uids):
        return None
    if not _is_aware_utc(now_utc):
        raise ValueError("Session clock must provide a timezone-aware UTC datetime.")
    if isinstance(timeout_seconds, bool) or not isinstance(timeout_seconds, int) or timeout_seconds <= 0:
        raise ValueError("Session timeout must be a positive integer.")

    return ApplicationSession(
        identity=identity,
        created_at_utc=now_utc,
        expires_at_utc=now_utc + timedelta(seconds=timeout_seconds),
    )


def validate_application_session(
    session: object,
    *,
    authorized_uids: frozenset[str],
    now_utc: datetime,
) -> SessionStatus:
    if session is None:
        return SessionStatus.MISSING
    if not isinstance(session, ApplicationSession):
        return SessionStatus.INVALID
    if (
        not isinstance(session.identity, AuthenticatedIdentity)
        or not _is_aware_utc(session.created_at_utc)
        or not _is_aware_utc(session.expires_at_utc)
        or session.expires_at_utc <= session.created_at_utc
        or not _is_aware_utc(now_utc)
        or now_utc < session.created_at_utc
    ):
        return SessionStatus.INVALID
    if now_utc >= session.expires_at_utc:
        return SessionStatus.EXPIRED
    if not is_authorized(session.identity.uid, authorized_uids):
        return SessionStatus.UNAUTHORIZED
    return SessionStatus.VALID


def get_valid_session(
    state: MutableMapping[str, object],
    *,
    authorized_uids: frozenset[str],
    now_utc: datetime,
) -> tuple[ApplicationSession | None, SessionStatus]:
    status = validate_application_session(
        state.get(SESSION_STATE_KEY),
        authorized_uids=authorized_uids,
        now_utc=now_utc,
    )
    session = state.get(SESSION_STATE_KEY)
    if status is not SessionStatus.VALID:
        state.pop(SESSION_STATE_KEY, None)
        return None, status
    return session, status  # type: ignore[return-value]


def clear_application_session(state: MutableMapping[str, object]) -> None:
    """Remove only the session key owned by this reference consumer."""
    state.pop(SESSION_STATE_KEY, None)


def _is_aware_utc(value: object) -> bool:
    return (
        isinstance(value, datetime)
        and value.tzinfo is not None
        and value.utcoffset() == timedelta(0)
    )
