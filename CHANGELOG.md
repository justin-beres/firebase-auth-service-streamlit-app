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

### Licensing

- Adopts the MIT License for the initial public GitHub Release. PyPI publication remains deferred.

### Compatibility

- Requires Python 3.12 or later.
- Declares `streamlit>=1.66.1,<2.0` and `pillow>=13.0.0` as its security-related image dependency floor.
- The revised dependency baseline follows the Phase 3A.4.3.1A Pillow advisory and compatibility investigation; consumer applications must maintain complete hash-verified deployment locks.
- The supported authentication interface is unchanged.
- Historical candidate checks included Python 3.12.10 with Streamlit 1.56.0 and 1.68.0. Remediated package verification is performed separately before release.

### Limitations

- The package does not provide consumer authorization or application-session management.
- Firebase ID and refresh tokens are not retained or returned.
- Ongoing token-revocation and account-disablement checks are not implemented.
- The reference consumer evaluates session expiration during Streamlit execution.
- Artifact verification and public GitHub Release publication are tracked separately from this source changelog. Version 0.1.0 remains unreleased until publication.
