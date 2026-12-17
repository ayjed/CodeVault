from __future__ import annotations

import binascii

import pytest

from codevault.encoding import (
    b64_decode,
    b64_encode,
    base32_decode,
    base32_encode,
    base85_decode,
    base85_encode,
    blake2b_hash,
    constant_time_compare,
    crc32_checksum,
    hex_decode,
    hex_encode,
    hmac_sign,
    html_escape,
    html_unescape,
    md5_hash,
    rot13,
    rot47,
    sha1_hash,
    sha224_hash,
    sha256_hash,
    sha384_hash,
    sha512_hash,
    ascii85_decode,
    ascii85_encode,
    url_decode,
    url_encode,
    verify_hmac_signature,
    xor_bytes,
)


def test_b64_roundtrip() -> None:
    encoded = b64_encode("hello café")
    assert b64_decode(encoded) == "hello café"
    assert b64_decode(encoded, as_bytes=True) == "hello café".encode()

    url_tok = b64_encode(b"\xff\xef\xfe", urlsafe=True)
    assert "-" in url_tok or "_" in url_tok
    assert b64_decode(url_tok, urlsafe=True, as_bytes=True) == b"\xff\xef\xfe"
    assert b64_decode("-__-", urlsafe=True, as_bytes=True) == b"\xfb\xff\xfe"

    with pytest.raises((binascii.Error, ValueError)):
        b64_decode("not!valid!b64!")
    with pytest.raises((binascii.Error, ValueError)):
        b64_decode("aGVsbG8$=", urlsafe=True)
    with pytest.raises(binascii.Error, match="URL-safe"):
        b64_decode("+/4=", urlsafe=True)
    with pytest.raises((binascii.Error, ValueError)):
        b64_decode("-_4=")
    with pytest.raises((binascii.Error, ValueError)):
        b64_decode("abc===", urlsafe=True)
    assert b64_encode("") == ""
    assert b64_decode("", urlsafe=True) == ""
    assert b64_decode(b"aGVsbG8=", as_bytes=True) == b"hello"
    with pytest.raises((binascii.Error, ValueError)):
        b64_decode("aGVs bG8=", urlsafe=True)
    with pytest.raises(UnicodeEncodeError):
        b64_decode("café", urlsafe=True)


def test_hex_roundtrip() -> None:
    encoded = hex_encode("abc")
    assert encoded == "616263"
    assert hex_decode(encoded) == "abc"
    assert hex_decode(encoded, as_bytes=True) == b"abc"
    with pytest.raises(ValueError):
        hex_decode("zz")


def test_hashing_and_hmac() -> None:
    digest = sha256_hash("codevault")
    assert len(digest) == 64
    assert digest == sha256_hash(b"codevault")

    sig1 = hmac_sign("secret", "payload")
    sig2 = hmac_sign(b"secret", b"payload")
    assert sig1 == sig2
    assert len(sig1) == 64
    assert constant_time_compare(sig1, sig2)
    assert not constant_time_compare("abc", "abd")


def test_html_escape_unescape() -> None:
    escaped = html_escape('<script>alert("x")</script>')
    assert escaped == "&lt;script&gt;alert(&quot;x&quot;)&lt;/script&gt;"
    assert html_unescape(escaped) == '<script>alert("x")</script>'


def test_url_encode_decode_and_rot13() -> None:
    assert url_encode("hello world/a") == "hello%20world%2Fa"
    assert url_encode("hello world", plus_spaces=True) == "hello+world"
    assert url_decode("hello%20world%2Fa") == "hello world/a"
    assert url_decode("hello+world", plus_spaces=True) == "hello world"

    assert rot13("Hello, World! 123") == "Uryyb, Jbeyq! 123"
    assert rot13(rot13("CodeVault")) == "CodeVault"


def test_crc32_and_blake2b() -> None:
    assert crc32_checksum("123456789") == "cbf43926"
    assert crc32_checksum(b"123456789") == "cbf43926"

    digest = blake2b_hash("codevault", digest_size=16)
    assert len(digest) == 32
    assert digest == blake2b_hash(b"codevault", digest_size=16)
    with pytest.raises(ValueError, match="between 1 and 64"):
        blake2b_hash("abc", digest_size=0)


def test_base32_roundtrip() -> None:
    encoded = base32_encode("hello")
    assert encoded == "NBSWY3DP"
    assert base32_decode(encoded) == "hello"
    assert base32_decode(encoded, as_bytes=True) == b"hello"
    with pytest.raises(binascii.Error):
        base32_decode("INVALID!")


def test_base85_and_verify_hmac() -> None:
    encoded = base85_encode("CodeVault!")
    assert base85_decode(encoded) == "CodeVault!"
    assert base85_decode(encoded, as_bytes=True) == b"CodeVault!"

    sig = hmac_sign("k", "msg")
    assert verify_hmac_signature("k", "msg", sig)
    assert verify_hmac_signature("k", "msg", sig.upper())
    assert not verify_hmac_signature("k", "tampered", sig)


def test_xor_bytes() -> None:
    encrypted = xor_bytes(b"CodeVault", b"\x13\x37")
    assert encrypted != b"CodeVault"
    assert xor_bytes(encrypted, b"\x13\x37") == b"CodeVault"
    assert xor_bytes(b"", b"k") == b""
    with pytest.raises(ValueError, match="empty"):
        xor_bytes(b"abc", b"")


def test_sha512_hash() -> None:
    digest = sha512_hash("codevault")
    assert len(digest) == 128
    assert digest == sha512_hash(b"codevault")


def test_md5_hash() -> None:
    assert md5_hash("") == "d41d8cd98f00b204e9800998ecf8427e"
    assert md5_hash(b"") == "d41d8cd98f00b204e9800998ecf8427e"


def test_rot47() -> None:
    encoded = rot47("Hello, 123!")
    assert encoded != "Hello, 123!"
    assert rot47(encoded) == "Hello, 123!"
    assert rot47(" \n") == " \n"


def test_sha1_hash() -> None:
    assert sha1_hash("") == "da39a3ee5e6b4b0d3255bfef95601890afd80709"
    assert sha1_hash(b"") == "da39a3ee5e6b4b0d3255bfef95601890afd80709"


def test_sha384_hash() -> None:
    digest = sha384_hash("codevault")
    assert len(digest) == 96
    assert digest == sha384_hash(b"codevault")


def test_sha224_hash() -> None:
    digest = sha224_hash("codevault")
    assert len(digest) == 56
    assert digest == sha224_hash(b"codevault")


def test_ascii85_roundtrip() -> None:
    tok = ascii85_encode("hello world")
    assert ascii85_decode(tok) == "hello world"
    assert ascii85_decode(tok, as_bytes=True) == b"hello world"
    adobe_tok = ascii85_encode(b"abc", adobe=True)
    assert adobe_tok.startswith("<~") and adobe_tok.endswith("~>")
    assert ascii85_decode(adobe_tok, as_bytes=True, adobe=True) == b"abc"
