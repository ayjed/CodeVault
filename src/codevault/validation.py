"""Input and data validation utilities."""

from __future__ import annotations

import ipaddress
import json
import re
import uuid
from collections.abc import Iterable
from typing import TypeVar
from urllib.parse import urlparse

T = TypeVar("T")

_EMAIL_RE = re.compile(
    r"^[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+$"
)
_SEMVER_RE = re.compile(
    r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)"
    r"(?:-((?:0|[1-9]\d*|\d*[a-zA-Z-][0-9a-zA-Z-]*)"
    r"(?:\.(?:0|[1-9]\d*|\d*[a-zA-Z-][0-9a-zA-Z-]*))*))?"
    r"(?:\+([0-9a-zA-Z-]+(?:\.[0-9a-zA-Z-]+)*))?$"
)
_HEX_COLOR_RE = re.compile(r"^#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{4}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})$")


def is_email(value: str) -> bool:
    """Validate whether ``value`` looks like a well-formed email address.

    Example:
        >>> is_email("ada@example.com")
        True
    """
    if not value or len(value) > 254 or ".." in value:
        return False
    if not _EMAIL_RE.match(value):
        return False
    local, domain = value.rsplit("@", 1)
    if len(local) > 64 or local.startswith(".") or local.endswith("."):
        return False
    labels = domain.split(".")
    return all(
        1 <= len(label) <= 63 and not label.startswith("-") and not label.endswith("-")
        for label in labels
    )


def is_url(value: str, *, schemes: Iterable[str] = ("http", "https")) -> bool:
    """Validate whether ``value`` is a well-formed URL with an allowed scheme and host.

    Example:
        >>> is_url("https://github.com/ayjed/CodeVault")
        True
    """
    if not value or any(ch.isspace() for ch in value):
        return False
    parsed = urlparse(value)
    allowed = {s.lower() for s in schemes}
    return parsed.scheme.lower() in allowed and bool(parsed.netloc)


def is_uuid(value: str, *, version: int | None = None) -> bool:
    """Validate whether ``value`` is a valid UUID string, optionally checking version.

    Example:
        >>> is_uuid("550e8400-e29b-41d4-a716-446655440000", version=4)
        True
    """
    try:
        parsed = uuid.UUID(value)
    except (ValueError, AttributeError, TypeError):
        return False
    return version is None or parsed.version == version


def is_ipv4(value: str) -> bool:
    """Return ``True`` if ``value`` is a valid IPv4 address."""
    try:
        ipaddress.IPv4Address(value)
        return True
    except (ipaddress.AddressValueError, ValueError):
        return False


def is_ipv6(value: str) -> bool:
    """Return ``True`` if ``value`` is a valid IPv6 address."""
    try:
        ipaddress.IPv6Address(value)
        return True
    except (ipaddress.AddressValueError, ValueError):
        return False


def is_json(value: str) -> bool:
    """Return ``True`` if ``value`` parses cleanly as JSON."""
    if not isinstance(value, str) or not value.strip():
        return False
    try:
        json.loads(value)
        return True
    except (json.JSONDecodeError, TypeError):
        return False


def is_non_empty_str(value: object) -> bool:
    """Return ``True`` if ``value`` is a ``str`` containing non-whitespace characters."""
    return isinstance(value, str) and bool(value.strip())


def require(value: T | None, message: str = "Value must not be None") -> T:
    """Ensure ``value`` is not ``None``, raising ``ValueError`` otherwise.

    Example:
        >>> require("token", "API token is required")
        'token'
    """
    if value is None:
        raise ValueError(message)
    return value


def is_semver(value: str) -> bool:
    """Return ``True`` if ``value`` conforms to Semantic Versioning 2.0.0.

    Example:
        >>> is_semver("1.2.3-alpha.1+build.42")
        True
    """
    return isinstance(value, str) and bool(_SEMVER_RE.match(value))


def is_hex_color(value: str, *, allow_alpha: bool = True) -> bool:
    """Return ``True`` if ``value`` is a valid CSS hex color (``#RGB``, ``#RRGGBB``, etc.).

    Example:
        >>> is_hex_color("#ff8800")
        True
    """
    if not isinstance(value, str) or not _HEX_COLOR_RE.match(value):
        return False
    return allow_alpha or len(value) not in (5, 9)
