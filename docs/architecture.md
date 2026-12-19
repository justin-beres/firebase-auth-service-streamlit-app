# Package architecture

This guide describes the implemented `auth-firebase` package for maintainers and Streamlit integrators. The architecture and workflow below are based on static inspection of the source at the repository revision used for this documentation update; they were not verified by running the application.

## Components and dependency direction

The package follows the Clean Architecture boundaries required by [AGENTS.md](../AGENTS.md). The component view distinguishes source dependencies and interface realization from the runtime request to Firebase. The consumer imports the supported package-root API; the composition root builds the implementation graph.

![UML component diagram of auth-firebase package boundaries](diagrams/component-diagram.svg)

[Editable PlantUML source](diagrams/component-diagram.puml).

`application/app_auth_use_case/ports.py` defines `AuthenticationPort`; `login_user_use_case.py` calls it and maps expected authentication failures to result statuses. `infrastructure/auth_fb/firebase_client_auth_service.py` implements the port. `composition_root/compose_app_authentication.py` injects the adapter and constructs the controller, presenter, and Streamlit login form. The GUI and interface adapters call the application use case; the application does not depend on Streamlit.

The package root (`src/auth_firebase/__init__.py`) supports seven documented exports: `AuthenticationSettings`, `AuthenticationConfigurationError`, `AuthenticationContainer`, `AuthenticatedIdentity`, `AuthenticationStatus`, `LoginResult`, and `build_authentication_container`. Consumers should depend on these exports and `container.login_form.render()`, not internal module paths or container implementation attributes. The builder accepts either explicit settings supplied by the consumer or the standalone `project_root` configuration mode.

## Authentication workflow and Firebase integration

The sequence view follows a submitted login attempt from the consumer's Streamlit page through the form, controller, use case, application port, Firebase adapter, and Firebase Authentication REST API. It is a source-derived workflow, not a record of a live request.

![UML sequence diagram of Firebase authentication](diagrams/authentication-sequence.svg)

[Editable PlantUML source](diagrams/authentication-sequence.puml).

`FirebaseAuthenticationAdapter.authenticate()` posts to Firebase's `accounts:signInWithPassword` endpoint. It sends the API key as the `key` query parameter and the submitted email and password in the JSON request body. A successful response supplies `localId` and email for `AuthenticatedIdentity`; the adapter does not return the response's ID or refresh tokens. Known credential-rejection codes map to `INVALID_CREDENTIALS`; transport, other HTTP, and malformed-response failures map to `SERVICE_UNAVAILABLE`. The login form returns `None` before submission or a `LoginResult` after an attempt.

## Responsibility boundary

The package authenticates credentials and returns identity for that login attempt. It does not authorize the identity, create or validate an application session, manage logout, protect consumer resources, or revalidate Firebase account/token state later. The consuming application owns those decisions and must apply its authorization policy before exposing protected content. The independent [consumer example](../examples/streamlit_consumer/README.md) illustrates a consumer-owned UID allowlist and in-memory session; it is not part of the package API.

The existing [deployment diagram](deployment-diagram.png) is an illustrative deployment scenario. Its depicted hosting environment has not been verified, and it should not be read as the package's deployment topology. Deployment depends on the consuming application.

## Evidence and limits

Key implementation references: `src/auth_firebase/__init__.py`; `application/app_auth_use_case/ports.py`, `login_user_use_case.py`, and `fb_auth_dtos.py`; `interface_adapters/auth_controllers/auth_controller.py`; `infrastructure/auth_fb/firebase_client_auth_service.py`; `composition_root/compose_app_authentication.py`; and `gui/streamlit/auth_fb/login_form.py`. Package requirements and supported Python version are declared in [`pyproject.toml`](../pyproject.toml). Runtime behavior, deployment, and release artifact availability were not verified as part of this documentation update.
