# Developer Runbook

### Firebase Authentication Service Streamlit Web App

📅 Created: **December 16, 2026**
📅 Revised: **December 16, 2026**
🆔 Version: **1.0**


### Application Summary

A reusable Python package providing Firebase email/password authentication and a Streamlit login component. The implementation uses an application-layer authentication port, a Firebase infrastructure adapter, and a composition root.

The package supports standalone execution for development, testing, and demonstration and is designed for integration into other Python applications.

The current implementation authenticates users through the Firebase Authentication REST API and returns the authenticated user's Firebase UID and email address.




### 1. Purpose

The package provides a reusable Streamlit login interface backed by Firebase Authentication's REST API. Its standalone Streamlit host is a development and demonstration entry point; consuming applications use the public package interface.

The package separates the application use case and port from Firebase transport and Streamlit presentation. See the [architecture guide](architecture.md) for component responsibilities, dependency direction, and the statically traced login flow.

The current implementation is limited to email and password authentication and the retrieval of the authenticated user's Firebase unique identifier (UID) and email address.




### 2. Prerequisites

- Python 3.12 or later.
- A configured Firebase project.
- Firebase Authentication with the email/password sign-in provider enabled.
- A registered Firebase user account for manual testing.
- A valid Firebase Web API key.




### 3. Environment Setup

Execute the following commands from the repository root using PowerShell.

Create a Python virtual environment:

```powershell
python -m venv .venv-package
```

Activate the virtual environment:

```powershell
.\.venv-package\Scripts\Activate.ps1
```

Install the application and its declared dependencies:

```powershell
python -m pip install -e ".[dev]"
```

This editable installation exposes `src/auth_firebase` through the
`auth_firebase` import namespace used by the package and standalone app.

Verify dependency integrity:

```powershell
python -m pip check
```

The root `pyproject.toml` file is the authoritative package metadata and dependency declaration.




### 4. Runtime Configuration

The application requires the following Firebase configuration parameter:

| Parameter          | Description                                                  |
| ------------------ | ------------------------------------------------------------ |
| `FIREBASE_API_KEY` | Firebase project Web API key used for authentication requests. |

For standalone execution, the package checks Streamlit secrets first, then the
repository-root `.env` file and process environment. A local Streamlit secret
can be configured as follows:

```text
FIREBASE_API_KEY = "your-firebase-api-key"
```

Local configuration files containing credentials or environment-specific values must not be committed to the source repository.

Firebase Realtime Database, Firebase Storage, Firebase Admin SDK, and Google Sheets configuration are not required for the current authentication workflow.




### 5. Application Execution

The application entry point is:

```powershell
src/auth_firebase/main.py
```

Launch the application from the repository root:

```powershell
python -m streamlit run src/auth_firebase/main.py
```

Streamlit starts a local web server and renders the login page in the user's browser.

The default local application URL is:

```
http://localhost:8501
```



### 6. Application Execution Flow

The application entry point initiates the Streamlit presentation layer and invokes the composition root to construct the authentication components.

The composition root loads the required runtime configuration and assembles the authentication controller, application use case, and Firebase infrastructure adapter.

When the user submits an email address and password, the presentation layer forwards the credentials to the authentication controller.

The controller constructs the authentication request and invokes the login use case.

The login use case delegates authentication to the infrastructure adapter through the application-defined authentication port.

The Firebase infrastructure adapter submits an HTTPS request to the Firebase Authentication REST API and translates the provider response into an application-compatible authentication result.

The application use case returns a `LoginResult` that distinguishes successful
authentication, rejected credentials, and service failures. The reusable login
form returns that result to its host while rendering only safe feedback. The
standalone host displays the returned UID and email as demonstration output.



### 7. Expected Results

#### Successful Authentication

The standalone host displays the identity returned by Firebase:

- Firebase user UID.
- Authenticated user email address.




#### Unsuccessful Authentication

The application renders a controlled failure message without exposing passwords, authentication tokens, or sensitive provider response details.



### 8. Application Verification

The following conditions should be verified before establishing a stable application release:

- Successful application startup.
- Successful authentication using valid credentials.
- Rejected authentication using invalid credentials.
- Controlled handling of missing configuration.
- Controlled handling of network and provider failures.
- Correct mapping of Firebase UID and email.
- No exposure of passwords or authentication tokens.

Execute the automated test suite from the repository root:

```powershell
python -m pytest -v
```

The automated tests validate Firebase REST request construction, authentication response mapping, rejected credentials, network failures, request timeouts, malformed responses, and safe exception handling.

HTTP requests are mocked during automated testing. Live Firebase authentication must be verified separately through manual acceptance testing.

```
python -m pytest
```



### 9. Application Shutdown

To terminate the local Streamlit server, press `Ctrl+C` in the terminal.




### 10. Current Scope and Limitations

The package authenticates email/password login attempts and returns a Firebase UID and email on success. It does not authorize identities or create an ongoing consumer session.

The following capabilities are outside the scope of the current development version:

- Persistent authenticated session management.
- Logout and token lifecycle management.
- User profile retrieval.
- Google Sheets integration.
- Role-based access control.
- User permissions and authorization.
- Consumer-owned session federation across applications.
- Public authentication API endpoints.
- Firebase token refresh or revocation checks.

The package returns identity for a successful authentication attempt only. It
does not authorize access to protected data or maintain a persistent session.
The consuming application owns authorization and session policy.




### 11. Python Package Verification

The application uses the standard Python `src` package layout, with `auth_firebase` as its importable package namespace.

Following installation, verify that the package is available in the active Python environment:

```powershell
python -c "import auth_firebase; print(auth_firebase.__file__)"
```


Verify the public package interface:

```powershell
python -c "from auth_firebase import AuthenticationSettings, AuthenticationStatus, AuthenticatedIdentity, LoginResult, AuthenticationContainer, build_authentication_container; print('Import successful')"
```

The authentication package is intended to be installed as a dependency of consuming applications rather than copied into their source-code directories.

The standalone entry point is intended for development, testing, and demonstration. Consuming applications should use the public package interface instead of invoking the standalone entry point.


### 12. Consuming Application Integration

The consuming application obtains the API key from its own configuration
source and injects it. The authentication package does not read the consumer's
environment, secrets, or configuration files on its behalf.

```python
import streamlit as st

from auth_firebase import (
    AuthenticationSettings,
    AuthenticationStatus,
    build_authentication_container,
)

settings = AuthenticationSettings(
    firebase_api_key=st.secrets["FIREBASE_API_KEY"],
)
container = build_authentication_container(
    settings=settings,
    widget_key_prefix="my_app_auth",
)

result = container.login_form.render()
if result is not None:
    if result.status is AuthenticationStatus.SUCCESS:
        identity = result.identity
        assert identity is not None  # Guaranteed by the LoginResult contract.
        # Apply this application's own authorization and session policy.
    elif result.status is AuthenticationStatus.INVALID_CREDENTIALS:
        pass  # Safe feedback has already been shown by the login form.
    else:
        pass  # Handle service failure without displaying provider details.
```

`container.login_form.render()` returns `None` only before an explicit form
submission. A successful `LoginResult` contains the Firebase UID and email.
Failure results contain no identity.
The result never contains the submitted password, Firebase API key, ID token, or
refresh token. It is not an ongoing authenticated session and does not validate
token revocation. A successful result alone must not grant access to protected
application data.

Use a distinct `widget_key_prefix` for each login form embedded on the same
Streamlit page. The component does not set page configuration, persist identity,
or trigger an application rerun.

For a complete independent wheel-installation and consumer-owned authorization/session example, see the [Streamlit consumer reference](../examples/streamlit_consumer/README.md).


### 13. Public Configuration Errors and API Stability

The package root exports seven supported names: `AuthenticationSettings`,
`AuthenticationConfigurationError`, `AuthenticationContainer`,
`AuthenticatedIdentity`, `AuthenticationStatus`, `LoginResult`, and
`build_authentication_container`. Consumers should use those root imports and
`container.login_form.render()`. Internal module paths, infrastructure
adapters, and the container's controller and presenter attributes are
implementation details.

Consumers should inject `AuthenticationSettings(firebase_api_key=...)`.
Explicit settings do not load package configuration. The standalone builder
mode uses `project_root=Path(...)` and the package's standalone secret
providers. Use exactly one mode. Missing, malformed, or ambiguous expected
configuration raises `AuthenticationConfigurationError`; unexpected
programming errors are not reclassified as configuration errors.

The form returns `None` when not submitted and a `LoginResult` after an
authentication attempt. `SUCCESS` contains a Firebase UID and email;
`INVALID_CREDENTIALS` and `SERVICE_UNAVAILABLE` contain no identity. The
consumer still owns authorization, application sessions, expiration, logout,
and protected-data access.


### 14. Development and Public Release Preparation

The local [changelog](../CHANGELOG.md) states that v0.1.0 remains unreleased
until publication. Release availability, a release wheel, and its checksum
manifest have not been verified here. Do not assume those artifacts are
available; confirm their existence and integrity before following a release
installation procedure.

The package requires Python `>=3.12` and declares these runtime dependencies
in the authoritative root `pyproject.toml`:

```text
streamlit>=1.66.1,<2.0
requests>=2.31,<3
python-dotenv>=1.0,<2
pillow>=13.0.0
```

Streamlit 1.66.1 is the minimum supported version. Candidate compatibility
verification used Python 3.12.10 with Streamlit 1.66.1 and Pillow 13.0.0,
and with Streamlit 1.68.0 and Pillow 13.0.0. The latter pair is the
recommended initial deployment selection, subject to each consumer's own
verification. These checks do not establish compatibility with every
permitted Streamlit release or later Python version. Streamlit 1.56.0 and
1.66.0 were tested historically but are no longer supported. The remediated
package must be verified independently after its source is committed; these
candidate results are not final-artifact verification.

Pillow is a transitive Streamlit dependency and is also declared directly as
a security floor. The Phase 3A.4.3.1A investigation found that Streamlit
1.66.1 permits, but does not itself require, Pillow 13.0.0. The explicit
`pillow>=13.0.0` package requirement prevents the previously affected older
Pillow version from satisfying the package requirement through normal
resolution. Do not bypass the dependency resolver or ignore conflicts. This
point-in-time dependency assessment is not a comprehensive security audit;
reassess dependencies as advisories and releases change.

Each consuming application owns its complete deployment dependency lock. It
must capture exact direct and transitive runtime versions, approved artifact
hashes, the exact authorized auth-firebase artifact identity and hash, target
Python and platform, and an auditable regeneration/update procedure. Verify
artifact integrity and reassess vulnerabilities when updating. The pair
`streamlit==1.68.0` and `pillow==13.0.0` is only a tested candidate selection,
not a complete lock. A controlled deployment should install from a complete
hash-verified lock (for example, with pip hash-checking mode). The reusable
package does not provide a universal production lock.

Run authentication package tests from the repository root:

```powershell
python -m pytest -q
```

Run the reference consumer suite separately:

```powershell
Set-Location examples\streamlit_consumer
python -m pytest -q
Set-Location ..\..
```

The root `pyproject.toml` is authoritative. Use `python -m pip install -e
".[dev]"` only for development. Temporary verification wheels are not release
artifacts. The public release procedure will build a wheel and source
distribution from an approved commit, inspect their contents and metadata,
calculate SHA-256 hashes, install and test them independently, then retain the
exact verified artifacts. Public GitHub Release distribution must use those
artifacts; PyPI publication is deferred. Install the explicit verified wheel.

Before a release, record the source commit, Python/build-tool versions,
dependency checks and vulnerability assessment, separate package and consumer
test results for both candidate Streamlit versions, artifact inventory, and
SHA-256 values. Rebuild and reverify final release artifacts from the approved
remediated source commit; temporary verification wheels are not release
artifacts. Integrate the
reviewed branch only after remote-state verification. The release tag and
artifacts must identify the same source commit. Publishing, tagging, and
remote Git changes require separate owner authorization.
