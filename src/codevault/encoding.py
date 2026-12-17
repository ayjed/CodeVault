"""Encoding, decoding, hashing, and escaping utilities."""

from __future__ import annotations

import base64
import binascii
import codecs
import hashlib
import hmac
import html
import re
import zlib
from urllib.parse import quote, quote_plus, unquote, unquote_plus


def b64_encode(data: str | bytes, *, urlsafe: bool = False, encoding: str = "utf-8") -> str:
    """Encode string or bytes to Base64 ASCII text.

    Example:
        >>> b64_encode("hello")
        'aGVsbG8='
    """
    raw = data.encode(encoding) if isinstance(data, str) else data
    encoded = base64.urlsafe_b64encode(raw) if urlsafe else base64.b64encode(raw)
    return encoded.decode("ascii")


def b64_decode(
    token: str | bytes,
    *,
    urlsafe: bool = False,
    as_bytes: bool = False,
    encoding: str = "utf-8",
) -> str | bytes:
    """Decode standard or URL-safe Base64 into a UTF-8 string or raw ``bytes``.

    When ``urlsafe=True``, only the URL-safe ``-`` and ``_`` alphabet is accepted;
    standard ``+`` and ``/`` characters are rejected instead of being mixed in.

    Example:
        >>> b64_decode("aGVsbG8=")
        'hello'
    """
    raw = token.encode("ascii") if isinstance(token, str) else token
    if urlsafe and re.fullmatch(rb"[A-Za-z0-9_-]*={0,2}", raw) is None:
        raise binascii.Error("invalid URL-safe Base64 alphabet or padding")
    decoded = base64.b64decode(raw, altchars=b"-_" if urlsafe else None, validate=True)
    return decoded if as_bytes else decoded.decode(encoding)


def hex_encode(data: str | bytes, *, encoding: str = "utf-8") -> str:
    """Encode string or bytes into lowercase hexadecimal characters."""
    raw = data.encode(encoding) if isinstance(data, str) else data
    return raw.hex()


def hex_decode(
    hex_str: str,
    *,
    as_bytes: bool = False,
    encoding: str = "utf-8",
) -> str | bytes:
    """Decode a hexadecimal string into ``str`` or ``bytes``."""
    raw = bytes.fromhex(hex_str)
    return raw if as_bytes else raw.decode(encoding)


def sha256_hash(data: str | bytes, *, encoding: str = "utf-8") -> str:
    """Compute the lowercase hexadecimal SHA-256 digest of ``data``."""
    raw = data.encode(encoding) if isinstance(data, str) else data
    return hashlib.sha256(raw).hexdigest()


def hmac_sign(key: str | bytes, message: str | bytes, *, encoding: str = "utf-8") -> str:
    """Compute a lowercase hexadecimal HMAC-SHA256 signature."""
    key_bytes = key.encode(encoding) if isinstance(key, str) else key
    msg_bytes = message.encode(encoding) if isinstance(message, str) else message
    return hmac.new(key_bytes, msg_bytes, hashlib.sha256).hexdigest()


def constant_time_compare(a: str | bytes, b: str | bytes, *, encoding: str = "utf-8") -> bool:
    """Compare two secrets in constant time to mitigate timing attacks."""
    a_bytes = a.encode(encoding) if isinstance(a, str) else a
    b_bytes = b.encode(encoding) if isinstance(b, str) else b
    return hmac.compare_digest(a_bytes, b_bytes)


def html_escape(text: str, *, quote: bool = True) -> str:
    """Escape HTML special characters (``&``, ``<``, ``>``, quotes)."""
    return html.escape(text, quote=quote)


def html_unescape(text: str) -> str:
    """Unescape HTML character references back into Unicode text."""
    return html.unescape(text)


def url_encode(text: str, *, plus_spaces: bool = False, safe: str = "") -> str:
    """Percent-encode ``text`` for URLs (or form query strings when ``plus_spaces=True``)."""
    return quote_plus(text, safe=safe) if plus_spaces else quote(text, safe=safe)


def url_decode(text: str, *, plus_spaces: bool = False) -> str:
    """Decode percent-encoded URL text (or ``+`` as space when ``plus_spaces=True``)."""
    return unquote_plus(text) if plus_spaces else unquote(text)


def rot13(text: str) -> str:
    """Apply symmetric ROT13 letter substitution to ASCII alphabetic characters."""
    return codecs.encode(text, "rot_13")


def crc32_checksum(data: str | bytes, *, encoding: str = "utf-8") -> str:
    """Compute the 8-character lowercase hexadecimal CRC32 checksum of ``data``."""
    raw = data.encode(encoding) if isinstance(data, str) else data
    return f"{zlib.crc32(raw) & 0xFFFFFFFF:08x}"


def blake2b_hash(
    data: str | bytes,
    *,
    digest_size: int = 32,
    encoding: str = "utf-8",
) -> str:
    """Compute a lowercase hexadecimal BLAKE2b digest with ``digest_size`` bytes (1-64).

    Raises:
        ValueError: If ``digest_size`` is outside ``1..64``.
    """
    if not 1 <= digest_size <= 64:
        raise ValueError("digest_size must be between 1 and 64")
    raw = data.encode(encoding) if isinstance(data, str) else data
    return hashlib.blake2b(raw, digest_size=digest_size).hexdigest()


def base32_encode(data: str | bytes, *, encoding: str = "utf-8") -> str:
    """Encode string or bytes to uppercase Base32 ASCII text."""
    raw = data.encode(encoding) if isinstance(data, str) else data
    return base64.b32encode(raw).decode("ascii")


def base32_decode(
    token: str | bytes,
    *,
    as_bytes: bool = False,
    encoding: str = "utf-8",
) -> str | bytes:
    """Decode Base32 data into a UTF-8 string or raw ``bytes``."""
    raw = token.encode("ascii") if isinstance(token, str) else token
    decoded = base64.b32decode(raw)
    return decoded if as_bytes else decoded.decode(encoding)


def base85_encode(data: str | bytes, *, encoding: str = "utf-8") -> str:
    """Encode string or bytes using RFC 1924 / Python Base85 encoding."""
    raw = data.encode(encoding) if isinstance(data, str) else data
    return base64.b85encode(raw).decode("ascii")


def base85_decode(
    token: str | bytes,
    *,
    as_bytes: bool = False,
    encoding: str = "utf-8",
) -> str | bytes:
    """Decode Base85 ASCII data into a UTF-8 string or raw ``bytes``."""
    raw = token.encode("ascii") if isinstance(token, str) else token
    decoded = base64.b85decode(raw)
    return decoded if as_bytes else decoded.decode(encoding)


def verify_hmac_signature(
    key: str | bytes,
    message: str | bytes,
    signature: str,
    *,
    encoding: str = "utf-8",
) -> bool:
    """Verify an HMAC-SHA256 hex ``signature`` in constant time."""
    expected = hmac_sign(key, message, encoding=encoding)
    return constant_time_compare(expected, signature.lower())


def xor_bytes(data: bytes | bytearray, key: bytes | bytearray) -> bytes:
    """XOR ``data`` with repeating ``key`` bytes.

    Raises:
        ValueError: If ``key`` is empty.

    Example:
        >>> xor_bytes(b"hello", b"\\x00")
        b'hello'
    """
    if not key:
        raise ValueError("key must not be empty")
    key_len = len(key)
    return bytes(byte ^ key[idx % key_len] for idx, byte in enumerate(data))


def sha512_hash(data: str | bytes, *, encoding: str = "utf-8") -> str:
    """Return the lowercase hexadecimal SHA-512 digest of ``data``."""
    raw = data.encode(encoding) if isinstance(data, str) else data
    return hashlib.sha512(raw).hexdigest()


def md5_hash(data: str | bytes, *, encoding: str = "utf-8") -> str:
    """Return the lowercase hexadecimal MD5 digest of ``data`` (non-cryptographic)."""
    raw = data.encode(encoding) if isinstance(data, str) else data
    return hashlib.md5(raw, usedforsecurity=False).hexdigest()


def rot47(text: str) -> str:
    """Apply symmetric ROT47 substitution to printable ASCII characters (33..126)."""
    chars: list[str] = []
    for ch in text:
        code = ord(ch)
        if 33 <= code <= 126:
            chars.append(chr(33 + ((code - 33 + 47) % 94)))
        else:
            chars.append(ch)
    return "".join(chars)


def sha1_hash(data: str | bytes, *, encoding: str = "utf-8") -> str:
    """Return the lowercase hexadecimal SHA-1 digest of ``data`` (non-cryptographic)."""
    raw = data.encode(encoding) if isinstance(data, str) else data
    return hashlib.sha1(raw, usedforsecurity=False).hexdigest()


def sha384_hash(data: str | bytes, *, encoding: str = "utf-8") -> str:
    """Return the lowercase hexadecimal SHA-384 digest of ``data``."""
    raw = data.encode(encoding) if isinstance(data, str) else data
    return hashlib.sha384(raw).hexdigest()


def sha224_hash(data: str | bytes, *, encoding: str = "utf-8") -> str:
    """Return the lowercase hexadecimal SHA-224 digest of ``data``."""
    raw = data.encode(encoding) if isinstance(data, str) else data
    return hashlib.sha224(raw).hexdigest()


def ascii85_encode(data: str | bytes, *, encoding: str = "utf-8", adobe: bool = False) -> str:
    """Encode ``data`` as an Ascii85 string."""
    raw = data.encode(encoding) if isinstance(data, str) else data
    return base64.a85encode(raw, adobe=adobe).decode("ascii")


def ascii85_decode(
    token: str | bytes,
    *,
    as_bytes: bool = False,
    encoding: str = "utf-8",
    adobe: bool = False,
) -> str | bytes:
    """Decode an Ascii85 string or bytes into a UTF-8 string or raw ``bytes``."""
    raw = token.encode("ascii") if isinstance(token, str) else token
    decoded = base64.a85decode(raw, adobe=adobe)
    return decoded if as_bytes else decoded.decode(encoding)
