"""Internal authentication only. No global keys, routes or authorization policy."""


class AuthenticationFailed(Exception):
    """Credentials or current identity cannot be accepted."""


class AuthenticationUnavailable(Exception):
    """The verifier, database or worker is unavailable. Always fail closed."""
