# Independent Streamlit Consumer Reference

This small application demonstrates how a separately maintained Streamlit app can use the public `auth-firebase` interfaces. The package is distributed under the MIT License; third-party dependencies retain their own terms. PyPI publication is deferred. The local changelog says v0.1.0 remains unreleased, and GitHub Release availability has not been verified here. If a verified release is available, install its exact wheel rather than resolving an unqualified package-index name. This is a reference implementation, not a production-ready security framework.

The example uses Python 3.12 or newer. The authentication package declares `streamlit>=1.66.1,<2.0` and `pillow>=13.0.0`. Candidate verification used Python 3.12.10 with Streamlit 1.66.1/Pillow 13.0.0 and Streamlit 1.68.0/Pillow 13.0.0. Streamlit 1.68.0 with Pillow 13.0.0 is the recommended initial deployment selection, subject to consumer verification. Earlier Streamlit 1.56.0 results are historical; 1.56.0 and 1.66.0 are below the current supported minimum. Other permitted versions have not all been tested.

Pillow is installed through Streamlit; the authentication package does not directly import it. The security floor is explicit because Streamlit 1.66.1 permits, but does not require, Pillow 13.0.0. Normal dependency resolution must be allowed to enforce the package's minimums; do not bypass or ignore conflicts. This is a point-in-time dependency assessment, not a comprehensive security audit.

Each consumer application owns its complete platform-specific deployment lock: exact direct and transitive versions, approved hashes, the exact authorized auth-firebase artifact identity and hash, target Python/platform, and a repeatable update process. Consumers must verify artifacts and reassess dependencies regularly. `streamlit==1.68.0` plus `pillow==13.0.0` is only a recommended pair, not a complete lock. Use a complete hash-verified requirements lock for controlled deployments.

## Responsibilities

The package verifies email/password credentials with Firebase Authentication, renders the reusable form, and returns `LoginResult`. The consumer supplies configuration and separately performs authorization and application-session management:

1. **Authentication** establishes an identity from Firebase’s response.
2. **Authorization** checks that identity’s exact Firebase UID against the consumer’s trusted server-side allowlist.
3. **Application session** is an absolute, in-memory, consumer-owned session stored in this Streamlit session’s state.

Authentication success alone does not grant access. A valid application session is rechecked against the configured UID allowlist and its expiration before protected content is rendered on each application execution.

## Structure

```text
streamlit_consumer/
├── .streamlit/
│   └── secrets.toml.example
├── app.py
├── authorization.py
├── consumer_config.py
├── requirements.txt
├── session_management.py
└── tests/
    ├── test_authorization.py
    ├── test_consumer_app.py
    ├── test_consumer_config.py
    └── test_session_management.py
```

The app uses only these package exports:

```python
from auth_firebase import (
    AuthenticationSettings,
    AuthenticationStatus,
    build_authentication_container,
)
```

Its composition flow is:

```python
settings = AuthenticationSettings(firebase_api_key=config.firebase_api_key)
container = build_authentication_container(
    settings=settings,
    widget_key_prefix="consumer_auth",
)
result = container.login_form.render()

if result is not None and result.success and result.identity is not None:
    session = create_authorized_session(
        result.identity,
        authorized_uids=config.authorized_uids,
        timeout_seconds=config.session_timeout_seconds,
        now_utc=utc_now(),
    )  # Returns None unless the exact UID is authorized.
```

The application constructs a fresh container during a run; construction does not issue an authentication request. Firebase transport runs only after the user submits the package’s form.

## Consumer-owned configuration

Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml` in the consumer working directory and replace the placeholders privately:

```toml
FIREBASE_API_KEY = "REPLACE_WITH_TEST_PROJECT_API_KEY"
AUTHORIZED_FIREBASE_UIDS = [
  "REPLACE_WITH_AUTHORIZED_TEST_UID",
]
SESSION_TIMEOUT_SECONDS = 900
```

The Firebase key is injected into `AuthenticationSettings`; the reusable package does not discover this consumer configuration. An absent, empty, or malformed UID allowlist fails closed. UIDs are matched exactly; email addresses and partial matches do not authorize access. The session timeout must be an integer from 1 through 86400 seconds; booleans are rejected.

Never commit the real `secrets.toml`. Use a dedicated Firebase test project and authorized test accounts for manual verification.

## Application session and reruns

After a successful authentication result, the consumer checks the UID allowlist and only then stores an immutable session in `st.session_state` under `consumer_demo.application_session`. That session contains the identity and UTC creation/expiration timestamps; it contains no password, API key, or Firebase tokens. The absolute deadline does not slide forward during dashboard reruns. The Sign out action removes only this consumer’s session key.

The demonstration uses synthetic dashboard metrics and a selectbox to trigger ordinary reruns. These reruns revalidate session expiry and current UID authorization without submitting the login form again. A displayed page may remain visible in an idle browser until the next Streamlit execution or refresh; protected operations and subsequent rendering must revalidate. This app does not provide continuous, real-time enforcement.

## Application execution diagnostics

The protected dashboard includes an expanded **Application Execution Diagnostics** section. It displays a random, shortened diagnostic session identifier, the top-level application execution count, the timestamp of the latest execution in UTC, and the selected dashboard view. This identifier is generated by the consumer, contains no Firebase identity, and is not a credential or authorization input. The ID and count live only in that browser's consumer-owned Streamlit session state.

The Summary view shows the synthetic metrics. Detailed keeps those metrics and adds synthetic chair, mattress, and floor sensor counts. The selected value changes visible content so that the normal widget-triggered rerun is apparent. Each execution updates the diagnostics timestamp and counter. An ordinary rerun does not create another authenticated session, repeat Firebase authentication, or extend the original session creation/expiration timestamps. Remaining duration is recomputed as a snapshot on each execution.

Streamlit execution state and the authenticated application session have separate lifecycles. The diagnostic ID and counter may continue across logout and a later login in the same browser session; a successful later login creates a new application session with new timestamps. A separate browser session receives its own diagnostics and must authenticate independently. Diagnostics are rendered only inside the already-authorized dashboard and do not grant or establish access.

The page may remain visible while a browser is idle. Expiration and authorization are checked on the next application execution; there is no continuous browser-side expiry enforcement.

This local application session is not a Firebase session. It cannot independently detect account disabling, password changes, or Firebase token revocation during its lifetime. No Firebase tokens are returned or stored by this example. The consumer must enforce authorization and session checks before every protected operation in a real application.

## Build, install, and run

From the authentication repository root, run these PowerShell commands to build a temporary development wheel and create a fully separate consumer workspace. This wheel is for verification only; it is not a release artifact. If a GitHub Release is available, obtain its exact wheel, verify its SHA-256 against that release's manifest, and install that local artifact. This checkout does not establish that a release wheel or manifest exists. Do not install the package by an unqualified registry name. The consumer requirements allow Streamlit 1.66.1 or newer (below 2.0) and require Pillow 13.0.0 or newer; use explicit tested selections for controlled verification.

```powershell
\.venv-package\Scripts\Activate.ps1
$repo = (Get-Location).Path
$workspace = Join-Path $env:TEMP "auth-firebase-consumer-demo"
New-Item -ItemType Directory -Path "$workspace\wheels", "$workspace\consumer" -Force | Out-Null
python -m build --no-isolation --wheel --outdir "$workspace\wheels" "$repo"
Copy-Item "$repo\examples\streamlit_consumer\*" "$workspace\consumer" -Recurse -Force
Copy-Item "$repo\examples\streamlit_consumer\.streamlit" "$workspace\consumer" -Recurse -Force
python -m venv "$workspace\venv"
$python = "$workspace\venv\Scripts\python.exe"
$wheel = Get-ChildItem "$workspace\wheels\*.whl" | Select-Object -First 1
& $python -m pip install "streamlit==1.68.0" "pillow==13.0.0" "pytest>=8.0,<10.0" $wheel.FullName
Set-Location "$workspace\consumer"
Copy-Item .streamlit\secrets.toml.example .streamlit\secrets.toml
```

Edit `.streamlit\secrets.toml` locally with a dedicated test-project key and authorized test UID. Do not commit or send those values. Then activate the environment and verify its wheel import location:

```powershell
& "$workspace\venv\Scripts\Activate.ps1"
python -c "import auth_firebase; print(auth_firebase.__file__)"
python -m pip show auth-firebase streamlit pillow
python -m pip check
python -m pytest -q
```

Run the app:

```powershell
python -m streamlit run app.py
```

For manual rerun verification, note the diagnostic ID, execution count, and application-session timestamps; change Summary to Detailed and back. The content should change, the count and latest execution time should advance, the diagnostic ID and original session timestamps should remain fixed, and remaining duration should decrease. Use Sign out to return to the login form.

Authentication transport is mocked in the automated tests. They use synthetic credentials and identities and fail if an unexpected Firebase request is attempted. Passing those tests does not establish connectivity to Firebase.

## Troubleshooting and limitations

- **Configuration unavailable:** create the consumer’s local `secrets.toml` from the example. The app displays a generic configuration error and does not render protected content.
- **Authentication succeeded but access is denied:** add the exact Firebase UID to the trusted `AUTHORIZED_FIREBASE_UIDS` configuration, then rerun. The list is not shown in the GUI.
- **Package import fails:** confirm that the wheel was installed into the active environment and that `auth_firebase.__file__` resolves to that environment’s `site-packages`.
- **Session expired or authorization removed:** the session is deleted when the app next executes; sign in again after access has been restored.

The sample allowlist and in-memory session demonstrate responsibility boundaries, not a comprehensive security framework. Production consumers must design their own trusted authorization source, session protections, and checks for every protected data operation.
