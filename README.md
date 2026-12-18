# auth-firebase

auth-firebase is a reusable Python package for Firebase email/password authentication and a reusable Streamlit login interface. After Firebase accepts credentials, it returns the authenticated Firebase UID and email. The consuming application owns authorization and its application session.

## Private distribution and ownership

Copyright © 2026 Justin Beres. This package is proprietary and is not licensed for public distribution. Use in an independently maintained application requires express authorization from the copyright owner. See [LICENSE](LICENSE). Third-party dependencies retain their own license terms.

The initial distribution method is an authorized, controlled wheel. No public package-registry release is offered. Do not install an unqualified auth-firebase from a public registry.

Once the approved private release wheel is available, install that authorized artifact:

    python -m pip install .\auth_firebase-0.1.0-py3-none-any.whl

The wheel must be obtained from an owner-approved distribution location and verified using its published SHA-256. The existing verification wheels are development artifacts, not the approved release artifacts.

## Supported public API

Import supported interfaces from the package root:

- AuthenticationSettings
- AuthenticationConfigurationError
- AuthenticationContainer
- AuthenticatedIdentity
- AuthenticationStatus
- LoginResult
- build_authentication_container

The documented consumer operation is container.login_form.render(). Internal module paths, infrastructure adapters, controller and presenter attributes, and other implementation details are not part of the supported compatibility contract. The reference consumer is an example, not a stable library API.

## Consumer usage

Obtain configuration using the consumer application's own configuration provider and inject it explicitly:

    import streamlit as st

    from auth_firebase import (
        AuthenticationSettings,
        build_authentication_container,
    )

    settings = AuthenticationSettings(
        firebase_api_key=st.secrets["FIREBASE_API_KEY"],
    )
    container = build_authentication_container(settings=settings)

    result = container.login_form.render()
    if result is not None and result.success:
        identity = result.identity
        assert identity is not None
        # The consumer must authorize this identity before creating a session.

The example demonstrates authentication-result handoff only. Do not render protected content solely because authentication succeeded.

## Configuration and construction

AuthenticationSettings(firebase_api_key: str) is immutable, validates and trims the supplied API key, and hides it from its representation. Explicit settings do not read the package's .env, Streamlit secrets, current working directory, or repository layout.

build_authentication_container has the following public signature:

    def build_authentication_container(
        project_root: Path | None = None,
        *,
        settings: AuthenticationSettings | None = None,
        widget_key_prefix: str = "auth_firebase",
    ) -> AuthenticationContainer

Pass exactly one configuration mode. Consumers should use the explicit settings argument. The project_root mode is retained for the standalone demonstration and loads its Streamlit-secrets, .env, or environment configuration. Supplying both modes, neither mode, invalid settings, missing standalone API-key configuration, or an invalid widget prefix raises AuthenticationConfigurationError. The builder constructs dependencies; it does not authenticate or render widgets.

Use a distinct widget_key_prefix when embedding multiple login forms on one page.

## Login-form and result contract

container.login_form.render() returns None when no form submission occurred during that application execution. Following a submitted attempt, it returns LoginResult:

- AuthenticationStatus.SUCCESS ("success") includes an AuthenticatedIdentity.
- AuthenticationStatus.INVALID_CREDENTIALS ("invalid_credentials") has no identity.
- AuthenticationStatus.SERVICE_UNAVAILABLE ("service_unavailable") has no identity.

The result exposes status, identity, and the convenience boolean success. On success, identity has uid and email, sourced from Firebase's successful response. A success result must have identity; unsuccessful results must not. The form displays safe feedback. The consumer should branch on status when it needs to distinguish rejected credentials from service failures.

Expected package configuration failures are represented by AuthenticationConfigurationError. Authentication outcomes are returned in LoginResult. Do not rely on exception behavior from internal modules.

## Consumer responsibilities

The consumer is responsible for:

- Obtaining and protecting its own configuration.
- Authorizing the returned identity against a trusted policy.
- Creating, validating, expiring, and clearing its application session.
- Handling navigation and logout.
- Protecting each access to business data and resources.
- Defining its production security policy.

Authentication establishes identity for the completed login attempt; it does not grant authorization or create a persistent session.

## Compatibility and dependencies

Declared requirements:

- Python >=3.12
- Streamlit >=1.56,<2.0

Verified environments:

- Python 3.12.10 with Streamlit 1.56.0
- Python 3.12.10 with Streamlit 1.68.0

The declared Streamlit range is broader than the versions verified. These results do not establish compatibility with every version permitted by the resolver.

Runtime dependencies are streamlit, requests, and python-dotenv. Test tooling is declared in the dev extra.

## Standalone demonstration

From the repository root, install the development checkout and launch the demonstration:

    python -m pip install -e ".[dev]"
    python -m streamlit run src/auth_firebase/main.py

The standalone host owns page configuration, loads its own configuration, and displays successful identity as demonstration output. The reusable login component does not set page configuration.

## Reference consumer

[examples/streamlit_consumer/README.md](examples/streamlit_consumer/README.md) documents a non-editable wheel installation and a consumer-owned UID allowlist, application session, logout, and protected synthetic dashboard. It is an educational reference, not a production access-control framework.

## Security limitations

The login form masks the password and clears its inputs after submission. Expected failures receive safe messages. The settings representation hides the API key, but representation redaction does not prevent disclosure through explicit serialization or arbitrary logging. The current Firebase REST endpoint transmits its API key in a query parameter; HTTP diagnostics, exception handling, and request logging must be managed carefully. Do not log credentials or configuration indiscriminately.

The package does not return or retain Firebase ID or refresh tokens. It cannot subsequently validate those tokens, detect token revocation, or detect account disablement after login. A consumer-owned session may remain valid after Firebase-side account changes. The reference consumer checks session expiration when Streamlit executes; it does not continuously enforce expiration in an idle browser, and already rendered content may remain visible until the next execution or refresh.

This package has not received a comprehensive independent security audit. No claim is made that dependencies are free of vulnerabilities. Consumers must assess their own operational and data-protection requirements.

## Public API stability and versioning

The supported contract is limited to the seven documented package-root exports, their documented constructors and signatures, public result fields, status names and values, the login-form render() method, result semantics, and expected configuration errors. Internal modules and composition details are not supported public APIs.

Version policy:

| Version | Intended meaning |
|---|---|
| 0.1.0 | Initial formal release |
| 0.1.x | Backward-compatible corrections |
| 0.x minor increment | New functionality or deliberate documented breaking change during pre-1.0 development |
| 1.0.0 | Mature public-interface commitment |
| Post-1.0 patch | Backward-compatible correction |
| Post-1.0 minor | Backward-compatible functionality |
| Post-1.0 major | Breaking public-interface change |

Breaking changes during 0.x remain deliberate and documented. Released artifacts must not be silently replaced with different contents under the same version.

See [CHANGELOG.md](CHANGELOG.md) for release history. The version recorded in package metadata does not by itself establish that release artifacts have been verified or distributed.

## Development and verification

    python -m pip install -e ".[dev]"
    python -m pytest -q
    python -m pip check

pyproject.toml is the authoritative package metadata. Temporary verification wheels are not release artifacts. The release procedure will build and inspect the wheel and source distribution from an approved source commit, calculate SHA-256 hashes, install the artifacts independently, and record test and dependency results before any authorized private distribution.
