"""Configuration owned by the independent reference consumer."""

from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Any

import streamlit as st


class ConsumerConfigurationError(ValueError):
    """Raised when trusted consumer configuration is absent or invalid."""


@dataclass(frozen=True, slots=True)
class ConsumerConfiguration:
    firebase_api_key: str = field(repr=False)
    authorized_uids: frozenset[str]
    session_timeout_seconds: int = 900

    def __post_init__(self) -> None:
        if not isinstance(self.firebase_api_key, str) or not self.firebase_api_key.strip():
            raise ConsumerConfigurationError("Firebase API key must be a non-empty string.")
        object.__setattr__(self, "firebase_api_key", self.firebase_api_key.strip())

        uids = self.authorized_uids
        if not isinstance(uids, (list, tuple, set, frozenset)) or not uids:
            raise ConsumerConfigurationError("An explicit authorized UID allowlist is required.")
        if any(
            not isinstance(uid, str)
            or not uid
            or uid != uid.strip()
            or any(character.isspace() for character in uid)
            for uid in uids
        ):
            raise ConsumerConfigurationError("Authorized UIDs must be non-empty UID strings.")
        object.__setattr__(self, "authorized_uids", frozenset(uids))

        timeout = self.session_timeout_seconds
        if isinstance(timeout, bool) or not isinstance(timeout, int) or not 1 <= timeout <= 86400:
            raise ConsumerConfigurationError(
                "Session timeout must be an integer between 1 and 86400 seconds."
            )


def load_consumer_configuration(
    source: Mapping[str, Any] | None = None,
) -> ConsumerConfiguration:
    """Load consumer-owned Streamlit secrets, or validate an explicit mapping."""
    if source is None:
        try:
            source = st.secrets
        except Exception:
            raise ConsumerConfigurationError(
                "Consumer configuration is unavailable. Configure the local secrets file."
            ) from None

    if not isinstance(source, Mapping):
        raise ConsumerConfigurationError("Consumer configuration must be a mapping.")

    try:
        api_key = source["FIREBASE_API_KEY"]
        authorized_uids = source["AUTHORIZED_FIREBASE_UIDS"]
        timeout = source.get("SESSION_TIMEOUT_SECONDS", 900)
    except KeyError:
        raise ConsumerConfigurationError(
            "Firebase API key and authorized UID allowlist are required."
        ) from None
    except Exception:
        raise ConsumerConfigurationError(
            "Consumer configuration could not be loaded."
        ) from None

    if isinstance(authorized_uids, str) or not isinstance(
        authorized_uids, (list, tuple, set, frozenset)
    ):
        raise ConsumerConfigurationError("Authorized UIDs must be configured as a list.")
    if any(not isinstance(uid, str) for uid in authorized_uids):
        raise ConsumerConfigurationError("Authorized UIDs must be non-empty UID strings.")

    return ConsumerConfiguration(
        firebase_api_key=api_key,
        authorized_uids=tuple(authorized_uids),
        session_timeout_seconds=timeout,
    )
