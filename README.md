# Firebase Authentication Streamlit App

## Application Description

A reusable Python authentication package providing an email-and-password login interface using Firebase Authentication and Streamlit.

The package is implemented according to Clean Architecture principles, separating application logic, interface adapters, infrastructure, and presentation components.

Following successful authentication, the application returns the authenticated user's Firebase UID and email address.

The package supports Python 3.12 and later. The consuming application owns
configuration retrieval, authorization decisions, and persistent session
management.

## Current Capabilities

- Firebase email/password authentication.
- Direct communication with the Firebase Authentication REST API.
- Streamlit login interface.
- Authentication controller and application use case.
- Application-defined authentication port.
- Controlled authentication and infrastructure error handling.
- Standalone application execution.

## Standalone Execution

Install the package and its dependencies from the repository root:

```powershell
python -m pip install -e ".[dev]"
```

The editable install makes the `src/auth_firebase` package available through
its installed `auth_firebase` namespace while you develop the standalone app.

Launch the standalone Streamlit application:

```powershell
python -m streamlit run src/auth_firebase/main.py
```

## Consuming Application

Install `auth-firebase` into the consuming application's environment from the
approved package source or a built wheel. During package development, use an
editable installation from this repository:

```powershell
python -m pip install -e ".[dev]"
```

The public interfaces are `AuthenticationSettings`,
`AuthenticationContainer`, `AuthenticatedIdentity`, `AuthenticationStatus`,
`LoginResult`, `AuthenticationConfigurationError`, and
`build_authentication_container`.

The consuming application supplies its own Firebase API key. A Streamlit host
can read its own secret store and inject the value:

```python
import streamlit as st

from auth_firebase import (
    AuthenticationSettings,
    AuthenticationStatus,
    AuthenticationContainer,
    build_authentication_container,
)

settings = AuthenticationSettings(
    firebase_api_key=st.secrets["FIREBASE_API_KEY"],
)
container: AuthenticationContainer = build_authentication_container(
    settings=settings,
    widget_key_prefix="device_auth",
)

result = container.login_form.render()
if result is None:
    pass  # The user has not submitted the form during this run.
elif result.status is AuthenticationStatus.SUCCESS:
    identity = result.identity
    assert identity is not None  # Guaranteed by the LoginResult contract.
    # The host application applies its own authorization and session policy.
elif result.status is AuthenticationStatus.INVALID_CREDENTIALS:
    pass  # The login form already displayed safe user feedback.
else:
    pass  # Handle service failure without exposing provider details.
```

`AuthenticationSettings` is immutable and hides the API key from its
representation. `build_authentication_container(settings=...)` does not read
the package's `.env` file or Streamlit secrets. The existing standalone form
`build_authentication_container(project_root=...)` remains available; passing
both configuration modes is an error.

`LoginResult.status` distinguishes success, rejected credentials, and service
failure. A successful result carries an `AuthenticatedIdentity` with Firebase
UID and email from the successful Firebase response. It contains no password,
API key, ID token, or refresh token. The login form returns `None` when not
submitted and returns the result after submission. `widget_key_prefix` provides
a namespace for the form's widget keys.

This result establishes identity for that authentication attempt only. It does
not provide authorization, persistent authenticated sessions, token refresh,
or token-revocation checks. The consuming application must independently
authorize access to protected data and manage any session.

## Current Limitations

The current implementation demonstrates standalone user authentication.
Persistent authenticated sessions, token lifecycle management, logout, user
profiles, authorization, and token-revocation validation remain outside the
current scope.

The package does not expose a network-accessible authentication API.

## Documentation

Refer to the Developer Runbook for environment setup, runtime configuration, application execution, and verification procedures.

An independent Streamlit consumer reference demonstrating explicit configuration injection, consumer-owned UID authorization, and local application sessions is available in [`examples/streamlit_consumer`](examples/streamlit_consumer/README.md). Its verification workflow installs the authentication wheel non-editably outside this repository.
