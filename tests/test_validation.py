from __future__ import annotations

import pytest

from codevault.validation import (
    in_closed_range,
    is_alnum_underscore,
    is_ascii,
    is_base64,
    is_cidr,
    is_cron_expr,
    is_email,
    is_hex_color,
    is_hex_string,
    is_identifier,
    is_ipv4,
    is_ipv6,
    is_iso_date,
    is_iso_datetime,
    is_json,
    is_loopback_ip,
    is_luhn,
    is_mac_address,
    is_md5,
    is_non_empty_bytes,
    is_non_empty_bytes_or_str,
    is_non_empty_dict,
    is_non_empty_frozenset,
    is_non_empty_list,
    is_non_empty_mapping,
    is_non_empty_sequence,
    is_non_empty_set,
    is_non_empty_set_or_frozenset,
    is_non_empty_str,
    is_non_empty_tuple,
    is_non_negative_int,
    is_numeric_str,
    is_percentage,
    is_port,
    is_positive_float,
    is_positive_int,
    is_printable_ascii,
    is_private_ip,
    is_semver,
    is_sha256,
    is_slug,
    is_strictly_decreasing,
    is_strictly_increasing,
    is_url,
    is_uuid,
    is_valid_blake2b_hex,
    is_valid_crc32,
    is_valid_email_list,
    is_valid_ipv4_cidr,
    is_valid_ipv6_cidr,
    is_valid_json_object,
    is_valid_port_or_zero,
    is_valid_port_range,
    is_valid_port_str,
    is_valid_semver,
    is_valid_sha1,
    is_valid_sha256,
    is_valid_sha384,
    is_valid_sha512,
    is_valid_slug,
    is_valid_uuid_v4,
    require,
    validate_keys,
)


def test_is_email() -> None:
    assert is_email("ada.lovelace+dev@example.co.uk")
    assert not is_email("")
    assert not is_email("plainaddress")
    assert not is_email(".ada@example.com")
    assert not is_email("ada..bob@example.com")
    assert not is_email("ada@-example.com")
    assert not is_email("ada@localhost")


def test_is_url() -> None:
    assert is_url("https://github.com/ayjed/CodeVault")
    assert is_url("http://localhost:8080/health")
    assert is_url("ftp://files.example.com/archive.tar.gz", schemes=("ftp",))
    assert not is_url("ftp://files.example.com/archive.tar.gz")
    assert not is_url("not a url")
    assert not is_url("https://example.com/with space")


def test_is_uuid() -> None:
    v4 = "550e8400-e29b-41d4-a716-446655440000"
    assert is_uuid(v4)
    assert is_uuid(v4, version=4)
    assert not is_uuid(v4, version=1)
    assert not is_uuid("not-a-uuid")


def test_is_ip() -> None:
    assert is_ipv4("192.168.1.1")
    assert not is_ipv4("999.0.0.1")
    assert not is_ipv4("::1")
    assert is_ipv6("2001:db8::1")
    assert is_ipv6("::1")
    assert not is_ipv6("192.168.1.1")


def test_is_json() -> None:
    assert is_json('{"a": 1}')
    assert is_json("[1, 2, 3]")
    assert not is_json("")
    assert not is_json("{invalid}")


def test_is_non_empty_str() -> None:
    assert is_non_empty_str("hello")
    assert not is_non_empty_str("   \n\t")
    assert not is_non_empty_str(123)


def test_require() -> None:
    assert require("ok") == "ok"
    with pytest.raises(ValueError, match="missing token"):
        require(None, "missing token")


def test_is_semver_and_hex_color() -> None:
    assert is_semver("0.1.0")
    assert is_semver("1.2.3-alpha.1+build.42")
    assert not is_semver("v1.0.0")
    assert not is_semver("01.0.0")
    assert not is_semver("1.2")

    assert is_hex_color("#fff")
    assert is_hex_color("#123456")
    assert is_hex_color("#12345678")
    assert not is_hex_color("#12345678", allow_alpha=False)
    assert not is_hex_color("123456")
    assert not is_hex_color("#12345")


def test_is_slug_port_and_range() -> None:
    assert is_slug("hello-world-2026")
    assert is_slug("hello_world", separator="_")
    assert not is_slug("-leading")
    assert not is_slug("Upper-Case")
    assert not is_slug("")
    with pytest.raises(ValueError, match="separator"):
        is_slug("abc", separator="")

    assert is_port(80)
    assert is_port(65535)
    assert not is_port(80, allow_privileged=False)
    assert is_port(8080, allow_privileged=False)
    assert not is_port(0)
    assert not is_port(65536)
    assert not is_port(True)
    assert not is_port("80")

    assert in_closed_range(5, 1, 5)
    assert not in_closed_range(0, 1, 5)
    with pytest.raises(ValueError, match="min_value"):
        in_closed_range(5, 10, 1)


def test_is_cidr_and_mac_address() -> None:
    assert is_cidr("192.168.1.0/24")
    assert is_cidr("2001:db8::/32")
    assert not is_cidr("192.168.1.1")
    assert not is_cidr("192.168.1.5/24")
    assert is_cidr("192.168.1.5/24", strict=False)

    assert is_mac_address("aa:bb:cc:dd:ee:ff")
    assert is_mac_address("AA-BB-CC-DD-EE-FF")
    assert is_mac_address("aabb.ccdd.eeff")
    assert not is_mac_address("aa:bb:cc:dd:ee")
    assert not is_mac_address("zz:bb:cc:dd:ee:ff")


def test_is_cron_expr() -> None:
    assert is_cron_expr("*/15 9-17 * * 1-5")
    assert is_cron_expr("0,30 0 1 1-12/2 0")
    assert not is_cron_expr("* * * *")
    assert not is_cron_expr("60 * * * *")
    assert not is_cron_expr("*/0 * * * *")
    assert not is_cron_expr("10-5 * * * *")
    assert not is_cron_expr("1,,2 * * * *")
    assert not is_cron_expr("bad * * * *")


def test_is_iso_date_and_datetime() -> None:
    assert is_iso_date("2026-12-15")
    assert is_iso_date("2024-02-29")
    assert not is_iso_date("2026-02-30")
    assert not is_iso_date("20261215")

    assert is_iso_datetime("2026-12-15T10:30:00Z")
    assert is_iso_datetime("2026-12-15t10:30:00.5+02:00")
    assert not is_iso_datetime("2026-12-15")
    assert is_iso_datetime("2026-12-15", allow_date_only=True)
    assert not is_iso_datetime("not-a-date")


def test_validate_keys() -> None:
    validate_keys({"host": "localhost", "port": 8080}, required=["host"], allowed=["port"])
    with pytest.raises(ValueError, match="Missing required keys: api_key, host"):
        validate_keys({}, required=["host", "api_key"])
    with pytest.raises(ValueError, match="Unexpected keys: extra"):
        validate_keys({"host": "x", "extra": 1}, required=["host"], allowed=["port"])


@pytest.mark.filterwarnings("error::FutureWarning")
@pytest.mark.parametrize("value", ["+w==", "/w==", "+/8=", "a+b/", "a-b/", "_+8="])
def test_urlsafe_base64_rejects_standard_or_mixed_alphabet(value: str) -> None:
    assert not is_base64(value, urlsafe=True)


@pytest.mark.parametrize("value", ["-w==", "_w==", "-_8=", "YWJj", "YQ=="])
def test_urlsafe_base64_accepts_canonical_values(value: str) -> None:
    assert is_base64(value, urlsafe=True)


@pytest.mark.parametrize(
    "value", ["", "YQ", "YQ=", "YQ===", "Y=Q=", "YR==", "YQ==!", "Y Q==", "é==="]
)
def test_urlsafe_base64_rejects_noncanonical_values(value: str) -> None:
    assert not is_base64(value, urlsafe=True)


def test_standard_base64_preserves_its_own_alphabet() -> None:
    assert is_base64("+/8=")
    assert not is_base64("-_8=")


def test_is_base64_and_identifier() -> None:
    assert is_base64("aGVsbG8=")
    assert not is_base64("")
    assert not is_base64("not!base64!")
    assert is_base64("--__--__", urlsafe=True)
    assert not is_base64("a+b/", urlsafe=True)

    assert is_identifier("valid_name_2")
    assert not is_identifier("2invalid")
    assert not is_identifier("class")
    assert is_identifier("class", allow_keyword=True)


def test_is_luhn() -> None:
    assert is_luhn("79927398713")
    assert is_luhn("7992-7398-713")
    assert is_luhn("4992 7398 716")
    assert not is_luhn("79927398714")
    assert not is_luhn("0")
    assert not is_luhn("7992a398713")


def test_is_private_and_loopback_ip() -> None:
    assert is_private_ip("10.0.0.1")
    assert is_private_ip("192.168.0.1")
    assert is_private_ip("fc00::1")
    assert not is_private_ip("8.8.8.8")
    assert not is_private_ip("not-an-ip")

    assert is_loopback_ip("127.0.0.1")
    assert is_loopback_ip("::1")
    assert not is_loopback_ip("10.0.0.1")
    assert not is_loopback_ip("invalid")


def test_is_ascii_and_printable_ascii() -> None:
    assert is_ascii("hello!\n")
    assert is_ascii("")
    assert not is_ascii("café")

    assert is_printable_ascii("hello 123!")
    assert not is_printable_ascii("hello\n")
    assert not is_printable_ascii("café")


def test_is_md5_and_is_sha256() -> None:
    assert is_md5("d41d8cd98f00b204e9800998ecf8427e")
    assert is_md5("D41D8CD98F00B204E9800998ECF8427E")
    assert not is_md5("d41d8cd9")
    assert not is_md5("g" * 32)

    assert is_sha256("e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855")
    assert not is_sha256("a" * 63)
    assert not is_sha256("z" * 64)


def test_is_hex_string() -> None:
    assert is_hex_string("deadBEEF09")
    assert not is_hex_string("")
    assert not is_hex_string("0xdead")


def test_is_alnum_underscore_and_is_numeric_str() -> None:
    assert is_alnum_underscore("user_123")
    assert not is_alnum_underscore("user-123")
    assert not is_alnum_underscore("")
    assert is_numeric_str("012345")
    assert not is_numeric_str("-12")
    assert not is_numeric_str("")


def test_int_sign_validators() -> None:
    assert is_positive_int(1)
    assert not is_positive_int(0)
    assert not is_positive_int(True)
    assert is_non_negative_int(0)
    assert not is_non_negative_int(-1)
    assert not is_non_negative_int(False)


def test_is_valid_port_range() -> None:
    assert is_valid_port_range(8000, 8080)
    assert is_valid_port_range(443, 443)
    assert not is_valid_port_range(8080, 8000)
    assert not is_valid_port_range(0, 80)


def test_non_empty_container_validators() -> None:
    assert is_non_empty_list([1])
    assert not is_non_empty_list([])
    assert not is_non_empty_list((1,))
    assert is_non_empty_dict({"a": 1})
    assert not is_non_empty_dict({})


def test_is_percentage() -> None:
    assert is_percentage(0.0)
    assert is_percentage(99.5)
    assert not is_percentage(-0.1)
    assert not is_percentage(100.1)
    assert not is_percentage(float("nan"))


def test_monotonic_validators() -> None:
    assert is_strictly_increasing([1, 2, 3])
    assert not is_strictly_increasing([1, 2, 2])
    assert is_strictly_decreasing([3, 2, 1])
    assert not is_strictly_decreasing([3, 3, 1])


def test_is_positive_float() -> None:
    assert is_positive_float(0.5)
    assert is_positive_float(2)
    assert not is_positive_float(0.0)
    assert not is_positive_float(True)
    assert not is_positive_float(float("inf"))


def test_non_empty_tuple_and_set() -> None:
    assert is_non_empty_tuple((1,))
    assert not is_non_empty_tuple(())
    assert is_non_empty_set({1})
    assert not is_non_empty_set(set())


def test_is_valid_json_object() -> None:
    assert is_valid_json_object('{"a": 1}')
    assert not is_valid_json_object("[1, 2]")
    assert not is_valid_json_object("{bad")


def test_is_non_empty_bytes() -> None:
    assert is_non_empty_bytes(b"ok")
    assert not is_non_empty_bytes(b"")
    assert not is_non_empty_bytes("ok")


def test_is_non_empty_sequence() -> None:
    assert is_non_empty_sequence([1])
    assert is_non_empty_sequence((1,))
    assert not is_non_empty_sequence([])
    assert not is_non_empty_sequence("abc")
    assert not is_non_empty_sequence(b"abc")


def test_is_non_empty_mapping() -> None:
    assert is_non_empty_mapping({"a": 1})
    assert not is_non_empty_mapping({})
    assert not is_non_empty_mapping([1])


def test_is_valid_port_str() -> None:
    assert is_valid_port_str("8080")
    assert not is_valid_port_str("0")
    assert not is_valid_port_str("abc")


def test_is_valid_port_or_zero() -> None:
    assert is_valid_port_or_zero(0)
    assert is_valid_port_or_zero(65535)
    assert not is_valid_port_or_zero(-1)
    assert not is_valid_port_or_zero(True)


def test_is_non_empty_bytes_or_str() -> None:
    assert is_non_empty_bytes_or_str("hi")
    assert is_non_empty_bytes_or_str(b"hi")
    assert not is_non_empty_bytes_or_str("")
    assert not is_non_empty_bytes_or_str(b"")
    assert not is_non_empty_bytes_or_str(123)


def test_is_valid_ipv4_cidr() -> None:
    assert is_valid_ipv4_cidr("192.168.1.0/24")
    assert not is_valid_ipv4_cidr("fe80::/64")
    assert not is_valid_ipv4_cidr("invalid")


def test_is_valid_ipv6_cidr() -> None:
    assert is_valid_ipv6_cidr("fe80::/64")
    assert not is_valid_ipv6_cidr("192.168.1.0/24")
    assert not is_valid_ipv6_cidr("invalid")


def test_is_non_empty_frozenset() -> None:
    assert is_non_empty_frozenset(frozenset({1}))
    assert not is_non_empty_frozenset(frozenset())
    assert not is_non_empty_frozenset({1})


def test_is_valid_email_list() -> None:
    assert is_valid_email_list(["a@b.com", "c@d.org"])
    assert not is_valid_email_list(["a@b.com", "invalid"])


def test_is_valid_uuid_v4() -> None:
    assert is_valid_uuid_v4("550e8400-e29b-41d4-a716-446655440000")
    assert not is_valid_uuid_v4("550e8400-e29b-11d4-a716-446655440000")
    assert not is_valid_uuid_v4("not-a-uuid")


def test_is_non_empty_set_or_frozenset() -> None:
    assert is_non_empty_set_or_frozenset({1})
    assert is_non_empty_set_or_frozenset(frozenset({1}))
    assert not is_non_empty_set_or_frozenset(set())


def test_is_valid_sha1() -> None:
    assert is_valid_sha1("da39a3ee5e6b4b0d3255bfef95601890afd80709")
    assert not is_valid_sha1("da39a3ee")


def test_is_valid_sha256() -> None:
    assert is_valid_sha256("a" * 64) is True
    assert is_valid_sha256("a" * 63) is False
    assert is_valid_sha256("g" * 64) is False


def test_is_valid_sha512() -> None:
    assert is_valid_sha512("a" * 128) is True
    assert is_valid_sha512("a" * 127) is False
    assert is_valid_sha512("z" * 128) is False


def test_is_valid_crc32() -> None:
    assert is_valid_crc32("deadbeef") is True
    assert is_valid_crc32("deadbee") is False
    assert is_valid_crc32("deadbeeg") is False


def test_is_valid_blake2b_hex() -> None:
    assert is_valid_blake2b_hex("f" * 128) is True
    assert is_valid_blake2b_hex("f" * 64) is False


def test_is_valid_sha384() -> None:
    assert is_valid_sha384("a" * 96) is True
    assert is_valid_sha384("a" * 64) is False


def test_cron_and_iso_datetime_boundary_cases() -> None:
    assert is_cron_expr("1-a * * * *") is False
    assert is_cron_expr("a-5 * * * *") is False
    assert is_iso_datetime("   ") is False
    assert is_iso_datetime("") is False


def test_is_valid_semver_and_slug() -> None:
    assert is_valid_semver("1.2.3") is True
    assert is_valid_semver("1.0.0-alpha.1+build.42") is True
    assert is_valid_semver("01.2.3") is False
    assert is_valid_semver("1.2") is False

    assert is_valid_slug("hello-world-2") is True
    assert is_valid_slug("Hello-World") is False
    assert is_valid_slug("-leading") is False
    assert is_valid_slug("double--dash") is False
