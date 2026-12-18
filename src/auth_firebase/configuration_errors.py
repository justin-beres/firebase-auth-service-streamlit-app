"""Shared configuration exceptions exposed through the package root."""


class AuthenticationConfigurationError(ValueError):
    """Invalid, missing, or ambiguous Firebase authentication configuration."""
