# Firebase Authentication Streamlit App

## Application Description

A reusable Python authentication package providing an email-and-password login interface using Firebase Authentication and Streamlit.

The package is implemented according to Clean Architecture principles, separating application logic, interface adapters, infrastructure, and presentation components.

Following successful authentication, the application returns the authenticated user's Firebase UID and email address.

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

The authentication package is designed for installation as a dependency of another Python application.

The intended public Python package interface is:

```python
from auth_firebase import (
    AuthenticationContainer,
    build_authentication_container,
)
```

The consuming application's composition root is responsible for configuring and constructing the authentication components.

## Current Limitations

The current implementation demonstrates standalone user authentication. Persistent authenticated sessions, token lifecycle management, logout, user profiles, authorization, and complete integration with consuming applications remain outside the current scope.

The package does not expose a network-accessible authentication API.

## Documentation

Refer to the Developer Runbook for environment setup, runtime configuration, application execution, and verification procedures.
