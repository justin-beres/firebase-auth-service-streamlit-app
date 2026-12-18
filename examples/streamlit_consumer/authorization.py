"""Application-owned authorization policy for the reference consumer."""


def is_authorized(uid: str, authorized_uids: frozenset[str]) -> bool:
    """Authorize an exact Firebase UID match against trusted configuration."""
    if not isinstance(uid, str) or not uid:
        return False
    if not isinstance(authorized_uids, frozenset) or not authorized_uids:
        return False
    return uid in authorized_uids
