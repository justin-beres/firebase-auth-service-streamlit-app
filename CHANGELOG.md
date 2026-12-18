# Changelog

All notable changes to this package will be documented in this file.

## [0.1.0]

### Added

- Independently installable Firebase email/password authentication package.
- Explicit authentication configuration injection.
- Reusable Streamlit login form with structured authentication outcomes.
- Firebase UID and email identity handoff from the successful provider response.
- Firebase Authentication REST adapter with safe failure mapping.
- Standalone authentication demonstration.
- Independent Streamlit reference consumer for consumer-owned authorization and sessions.
- Offline authentication and consumer regression tests.

### Compatibility

- Requires Python 3.12 or later.
- Declares `streamlit>=1.56,<2.0`.
- Verified with Python 3.12.10 and Streamlit 1.56.0 and 1.68.0.

### Limitations

- The package does not provide consumer authorization or application-session management.
- Firebase ID and refresh tokens are not retained or returned.
- Ongoing token-revocation and account-disablement checks are not implemented.
- The reference consumer evaluates session expiration during Streamlit execution.
- Artifact verification and authorized private distribution are tracked separately from this source changelog.
