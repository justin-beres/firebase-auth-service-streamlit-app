# Developer Runbook

### Firebase Authentication Service Streamlit Web App

📅 Created: **December 16, 2026**
📅 Revised: **December 16, 2026**
🆔 Version: **1.0**


### Application Summary

A reusable Python authentication package providing Firebase email/password authentication and Streamlit presentation components, implemented using Clean Architecture principles.

The package supports standalone execution for development, testing, and demonstration and is designed for integration into other Python applications.

The current implementation authenticates users through the Firebase Authentication REST API and returns the authenticated user's Firebase UID and email address.




### 1. Purpose

This application is a standalone Streamlit-based authentication prototype that provides a user login interface backed by the Firebase Authentication REST API.

The application demonstrates a modular authentication capability developed according to Clean Architecture principles, with the objective of supporting reuse in future applications.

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
python -m venv .venv
```

Activate the virtual environment:

```powershell
.\.venv\Scripts\Activate.ps1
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

The `pyproject.toml` file is the authoritative declaration of project dependencies.




### 4. Runtime Configuration

The application requires the following Firebase configuration parameter:

| Parameter          | Description                                                  |
| ------------------ | ------------------------------------------------------------ |
| `FIREBASE_API_KEY` | Firebase project Web API key used for authentication requests. |

For local Streamlit execution, configure the parameter in `.streamlit/secrets.toml`:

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

The result is returned through the application and presentation layers and rendered in the Streamlit interface.



### 7. Expected Results

#### Successful Authentication

The application renders a successful authentication result containing:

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

The application currently demonstrates standalone Firebase user authentication.

The following capabilities are outside the scope of the current development version:

- Persistent authenticated session management.
- Logout and token lifecycle management.
- User profile retrieval.
- Google Sheets integration.
- Role-based access control.
- User permissions and authorization.
- Cross-application authentication.
- Public authentication API endpoints.




### 11. Python Package Verification

The application uses the standard Python `src` package layout, with `auth_firebase` as its importable package namespace.

Following installation, verify that the package is available in the active Python environment:

```powershell
python -c "import auth_firebase; print(auth_firebase.__file__)"
```


Verify the public package interface:

```powershell
python -c "from auth_firebase import AuthenticationContainer, build_authentication_container; print('Import successful')"
```

The authentication package is intended to be installed as a dependency of consuming applications rather than copied into their source-code directories.

The standalone entry point is intended for development, testing, and demonstration. Consuming applications should use the public package interface instead of invoking the standalone entry point.
