# src/infrastructure/auth_fb/firebase_auth_settings.py

from dataclasses import dataclass, field

from auth_firebase.infrastructure.secret_provider import (
    SecretProvider
)


class AuthenticationConfigurationError(ValueError):
    """Invalid or ambiguous authentication configuration."""


@dataclass(frozen=True, slots=True)
class AuthenticationSettings:
    firebase_api_key: str = field(repr=False)

    def __post_init__(self) -> None:
        if (
                not isinstance(self.firebase_api_key, str)
                or not self.firebase_api_key.strip()
        ):
            raise AuthenticationConfigurationError(
                "Firebase API key must be a non-empty string."
            )
        object.__setattr__(
            self,
            "firebase_api_key",
            self.firebase_api_key.strip(),
        )

    @property
    def api_key(self) -> str:
        """Compatibility accessor for the standalone configuration path."""
        return self.firebase_api_key


# Legacy type name for internal imports; the public field is now
# ``firebase_api_key``.
FirebaseAuthApiSettings = AuthenticationSettings


def load_firebase_client_settings(
        secret_provider: SecretProvider,
) -> AuthenticationSettings:
    return AuthenticationSettings(
        firebase_api_key=secret_provider.get_required("FIREBASE_API_KEY"),
    )
