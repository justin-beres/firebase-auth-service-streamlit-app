"""Independent Streamlit application consuming auth-firebase's public API."""

from datetime import datetime

import streamlit as st
from auth_firebase import (
    AuthenticationSettings,
    AuthenticationStatus,
    build_authentication_container,
)

from consumer_config import (
    ConsumerConfigurationError,
    load_consumer_configuration,
)
from session_management import (
    SESSION_STATE_KEY,
    ApplicationSession,
    SessionStatus,
    clear_application_session,
    create_authorized_session,
    get_valid_session,
    utc_now,
)
from execution_diagnostics import (
    ExecutionDiagnostics,
    record_application_execution,
)


def main() -> None:
    st.set_page_config(page_title="Firebase Authentication Consumer Demo", layout="centered")
    execution_time = utc_now()
    diagnostics = record_application_execution(
        st.session_state,
        now_utc=execution_time,
    )
    st.title("Firebase Authentication Consumer Demo")
    st.caption(
        "Reference consumer: the authentication package verifies credentials; this app owns access policy and sessions."
    )

    try:
        config = load_consumer_configuration()
    except ConsumerConfigurationError:
        st.error("Consumer configuration is missing or invalid. Protected content is unavailable.")
        return

    session, session_status = get_valid_session(
        st.session_state,
        authorized_uids=config.authorized_uids,
        now_utc=execution_time,
    )
    if session_status is SessionStatus.EXPIRED:
        st.warning("Your application session expired. Sign in again to continue.")
    elif session_status is SessionStatus.UNAUTHORIZED:
        st.warning("Access was removed for this account. Sign in again if access is restored.")
    elif session_status is SessionStatus.INVALID:
        st.warning("The application session was invalid. Sign in again to continue.")

    if session is not None:
        _render_dashboard(session, execution_time, diagnostics)
        return

    st.write("Sign in to verify your identity. Application access is checked separately.")
    settings = AuthenticationSettings(firebase_api_key=config.firebase_api_key)
    container = build_authentication_container(
        settings=settings,
        widget_key_prefix="consumer_auth",
    )
    result = container.login_form.render()

    if result is None or not result.success:
        return
    if result.status is not AuthenticationStatus.SUCCESS or result.identity is None:
        return

    new_session = create_authorized_session(
        result.identity,
        authorized_uids=config.authorized_uids,
        timeout_seconds=config.session_timeout_seconds,
        now_utc=execution_time,
    )
    if new_session is None:
        st.error("Authentication succeeded, but this account is not authorized for this application.")
        return

    st.session_state[SESSION_STATE_KEY] = new_session
    st.rerun()


def _render_dashboard(
    session: ApplicationSession,
    now: datetime,
    diagnostics: ExecutionDiagnostics,
) -> None:
    # Session type and authorization were revalidated immediately before this boundary.
    identity = session.identity
    st.success("Authorized application session")
    st.write(f"Firebase UID: `{identity.uid}`")
    st.write(f"Email: {identity.email}")
    st.write(f"Session created (UTC): {session.created_at_utc.isoformat()}")
    st.write(f"Session expires (UTC): {session.expires_at_utc.isoformat()}")
    remaining = max(0, int((session.expires_at_utc - now).total_seconds()))
    st.write(f"Remaining session duration: {remaining} seconds")

    if st.button("Sign out", key="consumer_sign_out"):
        clear_application_session(st.session_state)
        st.session_state.pop("consumer_auth_email", None)
        st.session_state.pop("consumer_auth_password", None)
        st.rerun()

    st.markdown("### Protected Demonstration Content")
    st.write("Synthetic example data only; this is not connected to customer systems.")
    st.metric("System status", "Operational")
    st.metric("Connected devices", 12)
    st.metric("Active gateways", 3)
    selected_view = st.selectbox(
        "Dashboard display option",
        ("Summary", "Details"),
        key="consumer_dashboard_view",
    )
    if selected_view == "Details":
        st.markdown("#### Synthetic device categories")
        st.table(
            [
                {"Device category": "Chair sensors", "Count": 5},
                {"Device category": "Mattress sensors", "Count": 4},
                {"Device category": "Floor sensors", "Count": 3},
            ]
        )

    with st.expander("Application Execution Diagnostics", expanded=True):
        st.write(f"Diagnostic session identifier: `{diagnostics.session_id[:8]}`")
        st.write(f"Application execution count: {diagnostics.execution_count}")
        st.write(
            "Last application execution (UTC): "
            f"{diagnostics.last_execution_utc.strftime('%Y-%m-%d %H:%M:%S UTC')}"
        )
        st.write(f"Selected dashboard option: {selected_view}")
        st.write(f"Authenticated session created (UTC): {session.created_at_utc.isoformat()}")
        st.write(f"Authenticated session expires (UTC): {session.expires_at_utc.isoformat()}")
        st.write(f"Remaining session duration: {remaining} seconds")
        st.caption(
            "Ordinary application executions do not extend the authenticated session deadline."
        )


if __name__ == "__main__":
    main()
