"""Protocol exceptions for Speedport Smart routers."""

from __future__ import annotations

from typing import Literal

type _ToTR64RefusalReason = Literal["http_401", "http_403", "login_redirect", "unknown"]


class SpeedportError(Exception):
    """Base Speedport protocol error."""


class SpeedportCommandRejectedError(SpeedportError):
    """Router did not acknowledge a state-changing command as successful."""


class SpeedportMutationOutcomeUnknownError(SpeedportError):
    """A mutation was sent but its transport result was indeterminate."""


class SpeedportConnectionError(SpeedportError):
    """Router could not be reached or returned transport failure."""


class SpeedportAuthenticationError(SpeedportError):
    """Authenticated router session could not be established or continued."""


class SpeedportToTR64AccessDeniedError(SpeedportAuthenticationError):
    """The separate ToTR64 service refused a read."""

    def __init__(
        self, message: str, *, reason: _ToTR64RefusalReason = "unknown"
    ) -> None:
        """Store only a fixed response category, never router response details."""
        super().__init__(message)
        self.reason = reason


class SpeedportInvalidCredentialsError(SpeedportAuthenticationError):
    """Router explicitly rejected the configured device password."""


class SpeedportLoginLockedError(SpeedportAuthenticationError):
    """Router temporarily blocks new management logins."""

    def __init__(self, *, retry_after: int | None = None) -> None:
        """Initialize without exposing router response details."""
        super().__init__("Router login is temporarily locked")
        self.retry_after = retry_after


class SpeedportProtocolError(SpeedportError):
    """Router returned invalid or failed protocol response."""


class SpeedportDecodeError(SpeedportProtocolError):
    """Encrypted or JSON response could not be decoded safely."""


class SpeedportSessionBusyError(SpeedportProtocolError):
    """Router rejected request because another session owns access."""

    def __init__(self, message: str, *, owner: str | None = None) -> None:
        """Initialize with an optional local owner address kept out of the message."""
        super().__init__(message)
        self.owner = owner


class SpeedportUnsupportedError(SpeedportProtocolError):
    """Router does not expose requested endpoint or capability."""
