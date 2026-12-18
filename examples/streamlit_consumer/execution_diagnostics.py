"""Non-sensitive Streamlit execution diagnostics owned by the consumer."""

from collections.abc import MutableMapping
from dataclasses import dataclass
from datetime import datetime, timedelta
from uuid import uuid4


DIAGNOSTIC_ID_KEY = "consumer_diagnostics_session_id"
EXECUTION_COUNT_KEY = "consumer_diagnostics_execution_count"
LAST_EXECUTION_UTC_KEY = "consumer_diagnostics_last_execution_utc"


@dataclass(frozen=True, slots=True)
class ExecutionDiagnostics:
    session_id: str
    execution_count: int
    last_execution_utc: datetime


def record_application_execution(
    state: MutableMapping[str, object],
    *,
    now_utc: datetime,
) -> ExecutionDiagnostics:
    if (
        not isinstance(now_utc, datetime)
        or now_utc.tzinfo is None
        or now_utc.utcoffset() != timedelta(0)
    ):
        raise ValueError("Execution diagnostics require a timezone-aware UTC timestamp.")

    diagnostic_id = state.get(DIAGNOSTIC_ID_KEY)
    if not isinstance(diagnostic_id, str) or len(diagnostic_id) != 32:
        diagnostic_id = uuid4().hex
        state[DIAGNOSTIC_ID_KEY] = diagnostic_id

    previous_count = state.get(EXECUTION_COUNT_KEY, 0)
    if isinstance(previous_count, bool) or not isinstance(previous_count, int) or previous_count < 0:
        previous_count = 0
    execution_count = previous_count + 1
    state[EXECUTION_COUNT_KEY] = execution_count
    state[LAST_EXECUTION_UTC_KEY] = now_utc

    return ExecutionDiagnostics(
        session_id=diagnostic_id,
        execution_count=execution_count,
        last_execution_utc=now_utc,
    )
