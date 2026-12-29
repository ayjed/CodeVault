"""Input and data validation utilities."""

from __future__ import annotations

import base64
import binascii
import ipaddress
import json
import keyword
import re
import uuid
from collections.abc import Iterable, Mapping
from datetime import date
from decimal import Decimal
from typing import Any, TypeVar
from urllib.parse import urlparse

from codevault.dates import parse_iso_datetime

T = TypeVar("T")
TNum = TypeVar("TNum", int, float, Decimal)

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
_MAC_RE = re.compile(
    r"^(?:[0-9A-Fa-f]{2}[:-]){5}[0-9A-Fa-f]{2}$|^(?:[0-9A-Fa-f]{4}\.){2}[0-9A-Fa-f]{4}$"
)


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


def is_slug(value: str, *, separator: str = "-") -> bool:
    """Return ``True`` if ``value`` is a valid lowercase ASCII slug.

    Raises:
        ValueError: If ``separator`` is empty.

    Example:
        >>> is_slug("hello-world-2026")
        True
    """
    if not separator:
        raise ValueError("separator must be non-empty")
    if not isinstance(value, str) or not value:
        return False
    escaped = re.escape(separator)
    return bool(re.match(rf"^[a-z0-9]+(?:{escaped}[a-z0-9]+)*$", value))


def is_port(value: object, *, allow_privileged: bool = True) -> bool:
    """Return ``True`` if ``value`` is a valid TCP/UDP port number (1-65535).

    Rejects booleans and non-integer inputs.
    """
    if isinstance(value, bool) or not isinstance(value, int):
        return False
    min_port = 1 if allow_privileged else 1024
    return min_port <= value <= 65535


def in_closed_range(value: TNum, min_value: TNum, max_value: TNum) -> bool:
    """Return ``True`` if ``min_value <= value <= max_value``.

    Raises:
        ValueError: If ``min_value > max_value``.
    """
    if min_value > max_value:
        raise ValueError("min_value must not exceed max_value")
    return min_value <= value <= max_value


def is_cidr(value: str, *, strict: bool = True) -> bool:
    """Return ``True`` if ``value`` is a valid IPv4 or IPv6 CIDR network block.

    Example:
        >>> is_cidr("192.168.1.0/24")
        True
    """
    if not isinstance(value, str) or "/" not in value:
        return False
    try:
        ipaddress.ip_network(value, strict=strict)
        return True
    except ValueError:
        return False


def is_mac_address(value: str) -> bool:
    """Return ``True`` if ``value`` matches standard colon, hyphen, or dot MAC formats.

    Example:
        >>> is_mac_address("aa:bb:cc:dd:ee:ff")
        True
    """
    return isinstance(value, str) and bool(_MAC_RE.match(value))


_CRON_BOUNDS: tuple[tuple[int, int], ...] = (
    (0, 59),  # minute
    (0, 23),  # hour
    (1, 31),  # day of month
    (1, 12),  # month
    (0, 7),   # day of week
)
_ISO_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def _valid_cron_field(field: str, min_val: int, max_val: int) -> bool:
    if not field:
        return False
    for part in field.split(","):
        if not part:
            return False
        base, sep, step_str = part.partition("/")
        if sep and (not step_str.isdigit() or int(step_str) < 1):
            return False
        if base == "*":
            continue
        if "-" in base:
            lo_str, dash, hi_str = base.partition("-")
            if not dash or not lo_str.isdigit() or not hi_str.isdigit():
                return False
            lo, hi = int(lo_str), int(hi_str)
            if not (min_val <= lo <= hi <= max_val):
                return False
        elif base.isdigit():
            val = int(base)
            if not (min_val <= val <= max_val):
                return False
        else:
            return False
    return True


def is_cron_expr(value: str) -> bool:
    """Validate a standard 5-field cron expression (``min hour dom month dow``).

    Example:
        >>> is_cron_expr("*/15 9-17 * * 1-5")
        True
    """
    fields = value.strip().split()
    if len(fields) != 5:
        return False
    return all(
        _valid_cron_field(field, min_val, max_val)
        for field, (min_val, max_val) in zip(fields, _CRON_BOUNDS, strict=True)
    )


def is_iso_date(value: str) -> bool:
    """Return ``True`` if ``value`` is a valid ``YYYY-MM-DD`` calendar date."""
    if not isinstance(value, str) or not _ISO_DATE_RE.match(value):
        return False
    try:
        date.fromisoformat(value)
        return True
    except ValueError:
        return False


def is_iso_datetime(value: str, *, allow_date_only: bool = False) -> bool:
    """Return ``True`` if ``value`` is a valid ISO-8601 datetime string."""
    if not isinstance(value, str) or not value.strip():
        return False
    if not allow_date_only and _ISO_DATE_RE.match(value.strip()):
        return False
    try:
        parse_iso_datetime(value)
        return True
    except ValueError:
        return False


def validate_keys(
    mapping: Mapping[str, Any],
    *,
    required: Iterable[str] = (),
    allowed: Iterable[str] | None = None,
) -> None:
    """Validate required and allowed keys on ``mapping``, raising ``ValueError`` on mismatch.

    Example:
        >>> validate_keys({"host": "localhost", "port": 8080}, required=["host"])
    """
    present = set(mapping.keys())
    missing = sorted(set(required) - present)
    if missing:
        raise ValueError(f"Missing required keys: {', '.join(missing)}")
    if allowed is not None:
        allowed_set = set(allowed) | set(required)
        unexpected = sorted(present - allowed_set)
        if unexpected:
            raise ValueError(f"Unexpected keys: {', '.join(unexpected)}")


def is_base64(value: str, *, urlsafe: bool = False) -> bool:
    """Return ``True`` if ``value`` is valid non-empty Base64 (or URL-safe Base64) text."""
    if not value or any(ch.isspace() for ch in value):
        return False
    try:
        raw = value.encode("ascii")
        if urlsafe:
            if re.fullmatch(rb"[A-Za-z0-9_-]+={0,2}", raw) is None:
                return False
            decoded = base64.urlsafe_b64decode(raw)
            return base64.urlsafe_b64encode(decoded) == raw
        base64.b64decode(raw, validate=True)
        return True
    except (UnicodeEncodeError, binascii.Error, ValueError):
        return False


def is_identifier(value: str, *, allow_keyword: bool = False) -> bool:
    """Return ``True`` if ``value`` is a valid Python identifier (excluding keywords by default)."""
    if not value.isidentifier():
        return False
    return allow_keyword or not keyword.iskeyword(value)


def is_luhn(value: str) -> bool:
    """Return ``True`` if ``value`` passes the Luhn mod-10 checksum.

    Spaces and hyphens are ignored before validation; empty or single-digit
    inputs and non-digit characters return ``False``.

    Example:
        >>> is_luhn("79927398713")
        True
    """
    cleaned = value.replace(" ", "").replace("-", "")
    if len(cleaned) < 2 or not (cleaned.isascii() and cleaned.isdigit()):
        return False

    total = 0
    for idx, ch in enumerate(reversed(cleaned)):
        digit = ord(ch) - 48
        if idx % 2 == 1:
            digit *= 2
            if digit > 9:
                digit -= 9
        total += digit
    return total % 10 == 0


def _parse_ip(value: str) -> ipaddress.IPv4Address | ipaddress.IPv6Address | None:
    try:
        return ipaddress.ip_address(value)
    except ValueError:
        return None


def is_private_ip(value: str) -> bool:
    """Return ``True`` if ``value`` is a valid private IPv4 or IPv6 address.

    Example:
        >>> is_private_ip("192.168.1.10"), is_private_ip("8.8.8.8")
        (True, False)
    """
    addr = _parse_ip(value)
    return addr is not None and addr.is_private


def is_loopback_ip(value: str) -> bool:
    """Return ``True`` if ``value`` is a valid loopback IPv4 or IPv6 address.

    Example:
        >>> is_loopback_ip("127.0.0.1"), is_loopback_ip("::1")
        (True, True)
    """
    addr = _parse_ip(value)
    return addr is not None and addr.is_loopback


def is_ascii(value: str) -> bool:
    """Return ``True`` if all characters in ``value`` are ASCII (U+0000..U+007F)."""
    return value.isascii()


def is_printable_ascii(value: str) -> bool:
    """Return ``True`` if all characters in ``value`` are printable ASCII (0x20..0x7E)."""
    return value.isascii() and value.isprintable()


_HEX_CHARS = frozenset("0123456789abcdefABCDEF")


def _is_hex_digest(value: str, length: int) -> bool:
    return len(value) == length and all(ch in _HEX_CHARS for ch in value)


def is_md5(value: str) -> bool:
    """Return ``True`` if ``value`` is a 32-character hexadecimal MD5 digest."""
    return _is_hex_digest(value, 32)


def is_sha256(value: str) -> bool:
    """Return ``True`` if ``value`` is a 64-character hexadecimal SHA-256 digest."""
    return _is_hex_digest(value, 64)


def is_hex_string(value: str) -> bool:
    """Return ``True`` if ``value`` is a non-empty hexadecimal string."""
    return bool(value) and all(ch in _HEX_CHARS for ch in value)


def is_alnum_underscore(value: str) -> bool:
    """Return ``True`` if ``value`` is non-empty and contains only ASCII alphanumerics or ``_``."""
    return bool(value) and value.isascii() and all(ch.isalnum() or ch == "_" for ch in value)


def is_numeric_str(value: str) -> bool:
    """Return ``True`` if ``value`` is a non-empty string of ASCII digits."""
    return bool(value) and value.isascii() and value.isdigit()


def is_positive_int(value: Any) -> bool:
    """Return ``True`` if ``value`` is a strictly positive ``int`` (excluding ``bool``)."""
    return isinstance(value, int) and not isinstance(value, bool) and value > 0


def is_non_negative_int(value: Any) -> bool:
    """Return ``True`` if ``value`` is a non-negative ``int`` (excluding ``bool``)."""
    return isinstance(value, int) and not isinstance(value, bool) and value >= 0


def is_valid_port_range(start: int, end: int) -> bool:
    """Return ``True`` if ``1 <= start <= end <= 65535``."""
    return is_port(start) and is_port(end) and start <= end


def is_non_empty_list(value: Any) -> bool:
    """Return ``True`` if ``value`` is a non-empty ``list``."""
    return isinstance(value, list) and len(value) > 0


def is_non_empty_dict(value: Any) -> bool:
    """Return ``True`` if ``value`` is a non-empty ``dict``."""
    return isinstance(value, dict) and len(value) > 0


def is_percentage(value: float) -> bool:
    """Return ``True`` if ``value`` is a finite number in ``[0.0, 100.0]``."""
    import math

    return math.isfinite(value) and 0.0 <= value <= 100.0


def is_strictly_increasing(values: Iterable[float]) -> bool:
    """Return ``True`` if each element in ``values`` is strictly greater than the previous."""
    items = list(values)
    return all(items[i] < items[i + 1] for i in range(len(items) - 1))


def is_strictly_decreasing(values: Iterable[float]) -> bool:
    """Return ``True`` if each element in ``values`` is strictly less than the previous."""
    items = list(values)
    return all(items[i] > items[i + 1] for i in range(len(items) - 1))


def is_positive_float(value: Any) -> bool:
    """Return ``True`` if ``value`` is a finite int/float strictly greater than 0."""
    import math

    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    return math.isfinite(value) and value > 0.0


def is_non_empty_tuple(value: Any) -> bool:
    """Return ``True`` if ``value`` is a non-empty ``tuple``."""
    return isinstance(value, tuple) and len(value) > 0


def is_non_empty_set(value: Any) -> bool:
    """Return ``True`` if ``value`` is a non-empty ``set``."""
    return isinstance(value, set) and len(value) > 0


def is_valid_json_object(text: str) -> bool:
    """Return ``True`` if ``text`` is valid JSON decoding to a JSON object (``dict``)."""
    try:
        return isinstance(json.loads(text), dict)
    except (ValueError, TypeError):
        return False


def is_non_empty_bytes(value: Any) -> bool:
    """Return ``True`` if ``value`` is a non-empty ``bytes`` instance."""
    return isinstance(value, bytes) and len(value) > 0


def is_non_empty_sequence(value: Any) -> bool:
    """Return ``True`` if ``value`` is a non-empty list or tuple (excluding strings/bytes)."""
    return isinstance(value, (list, tuple)) and len(value) > 0


def is_non_empty_mapping(value: Any) -> bool:
    """Return ``True`` if ``value`` is a non-empty ``Mapping``."""
    return isinstance(value, Mapping) and len(value) > 0


def is_valid_port_str(value: str) -> bool:
    """Return ``True`` if ``value`` is an ASCII integer string in ``1..65535``."""
    return is_numeric_str(value) and is_port(int(value))


def is_valid_port_or_zero(value: Any) -> bool:
    """Return ``True`` if ``value`` is an ``int`` (non-bool) in ``0..65535``."""
    return isinstance(value, int) and not isinstance(value, bool) and 0 <= value <= 65535


def is_non_empty_bytes_or_str(value: Any) -> bool:
    """Return ``True`` if ``value`` is a non-empty ``str`` or ``bytes``."""
    return isinstance(value, (str, bytes)) and len(value) > 0


def is_valid_ipv4_cidr(value: str) -> bool:
    """Return ``True`` if ``value`` is a valid IPv4 CIDR network (e.g. ``10.0.0.0/8``)."""
    try:
        net = ipaddress.ip_network(value, strict=False)
        return isinstance(net, ipaddress.IPv4Network)
    except ValueError:
        return False


def is_valid_ipv6_cidr(value: str) -> bool:
    """Return ``True`` if ``value`` is a valid IPv6 CIDR network (e.g. ``fe80::/64``)."""
    try:
        net = ipaddress.ip_network(value, strict=False)
        return isinstance(net, ipaddress.IPv6Network)
    except ValueError:
        return False


def is_non_empty_frozenset(value: Any) -> bool:
    """Return ``True`` if ``value`` is a non-empty ``frozenset``."""
    return isinstance(value, frozenset) and len(value) > 0


def is_valid_email_list(values: Iterable[str]) -> bool:
    """Return ``True`` if every string in ``values`` is a valid email address."""
    return all(is_email(v) for v in values)


def is_valid_uuid_v4(value: str) -> bool:
    """Return ``True`` if ``value`` is a valid version-4 UUID string."""
    try:
        parsed = uuid.UUID(value)
        return parsed.version == 4
    except (ValueError, AttributeError):
        return False


def is_non_empty_set_or_frozenset(value: Any) -> bool:
    """Return ``True`` if ``value`` is a non-empty ``set`` or ``frozenset``."""
    return isinstance(value, (set, frozenset)) and len(value) > 0


def is_valid_sha1(value: str) -> bool:
    """Return ``True`` if ``value`` is a 40-character hexadecimal SHA-1 digest."""
    return _is_hex_digest(value, 40)


def is_valid_sha256(value: str) -> bool:
    """Return True if *value* is a 64-character hexadecimal SHA-256 digest."""
    return len(value) == 64 and all(ch in "0123456789abcdefABCDEF" for ch in value)


def is_valid_sha512(value: str) -> bool:
    """Return True if *value* is a 128-character hexadecimal SHA-512 digest."""
    return len(value) == 128 and all(ch in "0123456789abcdefABCDEF" for ch in value)


def is_valid_crc32(value: str) -> bool:
    """Return True if *value* is an 8-character hexadecimal CRC32 checksum."""
    return len(value) == 8 and all(ch in "0123456789abcdefABCDEF" for ch in value)


def is_valid_blake2b_hex(value: str) -> bool:
    """Return True if *value* is a 128-character hexadecimal BLAKE2b digest."""
    return len(value) == 128 and all(ch in "0123456789abcdefABCDEF" for ch in value)


def is_valid_sha384(value: str) -> bool:
    """Return True if *value* is a 96-character hexadecimal SHA-384 digest."""
    return len(value) == 96 and all(ch in "0123456789abcdefABCDEF" for ch in value)


_SEMVER_RE = re.compile(
    r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)"
    r"(?:-((?:0|[1-9]\d*|\d*[a-zA-Z-][0-9a-zA-Z-]*)"
    r"(?:\.(?:0|[1-9]\d*|\d*[a-zA-Z-][0-9a-zA-Z-]*))*))?"
    r"(?:\+([0-9a-zA-Z-]+(?:\.[0-9a-zA-Z-]+)*))?$"
)
_SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


def is_valid_semver(value: str) -> bool:
    """Return True if *value* is a valid Semantic Versioning 2.0.0 string."""
    return bool(_SEMVER_RE.fullmatch(value))


def is_valid_slug(value: str) -> bool:
    """Return True if *value* is a lowercase hyphen-separated ASCII slug."""
    return bool(_SLUG_RE.fullmatch(value))
