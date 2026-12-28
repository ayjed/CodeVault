from __future__ import annotations

import pytest

from codevault.urls import (
    build_url,
    canonicalize_query,
    ensure_url_scheme,
    extract_domain,
    get_url_extension,
    get_url_host,
    get_url_path,
    get_url_port,
    get_url_scheme,
    has_query_param,
    has_query_string,
    has_url_credentials,
    has_url_fragment,
    is_absolute_url,
    is_data_url,
    is_ftp_url,
    is_http_url,
    is_https_url,
    is_localhost_url,
    is_mailto_url,
    is_relative_url,
    is_same_origin,
    is_ssh_url,
    is_tel_url,
    is_urn,
    is_ws_url,
    join_url_paths,
    mask_url_credentials,
    normalize_url,
    parse_query_params,
    replace_url_host,
    replace_url_path,
    resolve_url_join,
    split_host_port,
    strip_tracking_params,
    strip_url_fragment,
    strip_url_params,
    strip_url_port,
    strip_url_query,
    update_query_params,
)


def test_join_url_paths() -> None:
    assert join_url_paths("/api/", "/v1/", "users/42/") == "/api/v1/users/42/"
    assert join_url_paths("api", "v1", "items") == "api/v1/items"
    assert join_url_paths("/", "/") == "/"
    assert join_url_paths("") == ""


def test_build_url() -> None:
    url = build_url(
        "https://api.example.com/v1/",
        "/items",
        "search",
        params={"q": "python", "tag": ["a", "b"], "ignored": None},
        fragment="top",
    )
    assert url == "https://api.example.com/v1/items/search?q=python&tag=a&tag=b#top"

    merged = build_url("https://example.com/path?existing=1", params={"extra": 2})
    assert merged == "https://example.com/path?existing=1&extra=2"


def test_parse_query_params() -> None:
    assert parse_query_params("https://example.com?a=1&b=two&a=3") == {"a": "3", "b": "two"}
    assert parse_query_params("?a=1&a=2&empty=", multi=True) == {
        "a": ["1", "2"],
        "empty": [""],
    }


def test_update_query_params() -> None:
    updated = update_query_params(
        "https://example.com/list?page=1&sort=asc&token=secret",
        {"page": 2, "tag": ["x", "y"], "token": None},
        remove=["sort"],
    )
    assert updated == "https://example.com/list?page=2&tag=x&tag=y"


def test_strip_url_params() -> None:
    url = "https://example.com/page?a=1&b=2#sec"
    assert strip_url_params(url, ["b"]) == "https://example.com/page?a=1#sec"
    assert strip_url_params(url, strip_fragment=True) == "https://example.com/page"


@pytest.mark.parametrize(
    ("url", "keys", "expected"),
    [
        ("HTTPS://EX.test/a;v?a=1&flag&b=x%20y&a=2&drop=1&hex=%2f#p",
         ["drop"], "HTTPS://EX.test/a;v?a=1&flag&b=x%20y&a=2&hex=%2f#p"),
        ("/?one&drop&one=&drop=2&two=a=b#x?y", ["drop"], "/?one&one=&two=a=b#x?y"),
        ("?%64rop=1&keep=%26%3D&drop&keep=%2f+", ["drop"], "?keep=%26%3D&keep=%2f+"),
        ("?x+y=1&x%2By=2&x%20y=3", ["x y"], "?x%2By=2"),
        ("?x%2By=2&x+y=1", ["x+y"], "?x+y=1"),
        ("?a%3Db=1&%26=3&b=2", ["a=b", "&"], "?b=2"),
        ("/é?%E2%9C%93=1&naïve=☀#ü", ["✓"], "/é?naïve=☀#ü"),
        ("/a?x%GG=1&tail=%&x%=4", ["x%GG"], "/a?tail=%&x%=4"),
        ("?%ff=bad&%2520=keep&%20=drop", ["\ufffd", " "], "?%2520=keep"),
        ("#frag?drop=1", ["drop"], "#frag?drop=1"),
        ("/p?drop=1#x#y", ["drop"], "/p#x#y"),
        ("/p?drop=1#", ["drop"], "/p#"),
        ("?a=&=blank&b&", [""], "?a=&b&"),
        ("?&x&&drop&&", ["drop"], "?&x&&&"),
        ("?drop&", ["drop"], "?"),
        ("/a?drop&drop=2", ["drop"], "/a"),
        ("//host/a?Drop=1&drop=2&y=;%01", ["drop"], "//host/a?Drop=1&y=;%01"),
    ],
)
def test_strip_url_params_preserves_raw_segments(url: str, keys: list[str], expected: str) -> None:
    assert strip_url_params(url, iter(keys)) == expected


@pytest.mark.parametrize("url", [
    "HTTPS://EXAMPLE.test/p?x=%2f&x=a%20b&flag&blank=#",
    "/a?", "/a?#", "?#f", "/x#frag?not=a&query", "?x&=1&&x&", "?%=x&bad=%FE",
])
def test_strip_url_params_no_match_is_lossless(url: str) -> None:
    assert strip_url_params(url, ["missing"]) == url
    assert strip_url_params(url, []) == url
    assert strip_url_params(url, [], strip_fragment=True) == url.partition("#")[0]


def test_strip_url_params_all_and_fragment_are_independent() -> None:
    assert strip_url_params("HTTPS://Host/x?a=1#") == "HTTPS://Host/x#"
    assert strip_url_params("?x=1&drop=2##", ["drop"], strip_fragment=True) == "?x=1"
    assert strip_url_params("p?drop&x=1#frag", None, strip_fragment=True) == "p"


def test_strip_url_params_many_interleaved_fields() -> None:
    query = "&".join(f"item={i}&drop&bare" for i in range(5000))
    assert strip_url_params("?" + query, ["drop"]) == "?" + "&".join(
        f"item={i}&bare" for i in range(5000)
    )


def test_extract_domain() -> None:
    assert extract_domain("https://WWW.GitHub.com/ayjed/CodeVault") == "www.github.com"
    assert extract_domain("https://www.github.com/ayjed", strip_www=True) == "github.com"
    assert extract_domain("docs.python.org/3/", strip_www=True) == "docs.python.org"


def test_is_same_origin_and_normalize_url() -> None:
    assert is_same_origin("https://Example.COM:443/a", "https://example.com/b")
    assert not is_same_origin("http://example.com/a", "https://example.com/a")
    assert not is_same_origin("https://example.com:8443/a", "https://example.com/a")
    assert not is_same_origin("/relative", "https://example.com")

    assert (
        normalize_url(
            "HTTPS://User:Pass@Example.COM:443/docs/?b=2&a=1#frag",
            strip_trailing_slash=True,
            strip_fragment=True,
        )
        == "https://User:Pass@example.com/docs?a=1&b=2"
    )
    assert normalize_url("http://example.com:8080/", strip_trailing_slash=True) == (
        "http://example.com:8080/"
    )
    assert normalize_url("https://[2001:DB8::1]:443/a") == "https://[2001:db8::1]/a"
    assert normalize_url("http://u:p@[::1]:8080/a") == "http://u:p@[::1]:8080/a"


def test_ensure_url_scheme_and_mask_credentials() -> None:
    assert ensure_url_scheme("example.com/api") == "https://example.com/api"
    assert ensure_url_scheme("//example.com/api", scheme="http") == "http://example.com/api"
    assert ensure_url_scheme("http://example.com") == "http://example.com"
    with pytest.raises(ValueError, match="empty"):
        ensure_url_scheme("   ")

    assert mask_url_credentials("https://admin:s3cr3t@db.example.com:5432/app?ssl=1") == (
        "https://***@db.example.com:5432/app?ssl=1"
    )
    assert mask_url_credentials("https://[::1]:8080") == "https://[::1]:8080"
    assert mask_url_credentials("http://u:p@[::1]:8080/x") == "http://***@[::1]:8080/x"


def test_is_absolute_url_and_replace_path() -> None:
    assert is_absolute_url("https://example.com/path")
    assert not is_absolute_url("/relative/path")
    assert not is_absolute_url("mailto:ada@example.com")

    assert replace_url_path("https://example.com/old?x=1#top", "v2", "users") == (
        "https://example.com/v2/users?x=1#top"
    )
    assert replace_url_path("https://example.com/old", "") == "https://example.com"


def test_is_relative_url_and_resolve_url_join() -> None:
    assert is_relative_url("/v1/items")
    assert is_relative_url("../next.html")
    assert is_relative_url("//cdn.example.com/lib.js")
    assert not is_relative_url("https://example.com")
    assert not is_relative_url("mailto:hi@example.com")
    assert not is_relative_url("   ")

    assert resolve_url_join("https://example.com/a/b/c", "../d?x=1") == (
        "https://example.com/a/d?x=1"
    )
    assert resolve_url_join("https://example.com/a", "https://other.org/b") == (
        "https://other.org/b"
    )


def test_split_host_port_and_canonicalize_query() -> None:
    assert split_host_port("example.com:443") == ("example.com", 443)
    assert split_host_port("localhost", default_port=8000) == ("localhost", 8000)
    assert split_host_port("[::1]:8080") == ("::1", 8080)
    assert split_host_port("[2001:db8::1]") == ("2001:db8::1", None)
    for bad in ("", "[::1", "[::1]x", "::1", ":80", "host:abc", "host:70000"):
        with pytest.raises(ValueError):
            split_host_port(bad)

    assert canonicalize_query("?z=1&a=3&a=1&empty=") == "a=1&a=3&z=1"
    assert canonicalize_query("a=1&flag=", keep_blank_values=True) == "a=1&flag="


def test_get_url_extension_and_strip_fragment() -> None:
    assert get_url_extension("https://example.com/a/b.JSON?x=1") == ".json"
    assert get_url_extension("https://example.com/a/b/") == ""
    assert get_url_extension("https://example.com/.gitignore") == ""
    assert strip_url_fragment("https://example.com/docs?q=1#sec") == "https://example.com/docs?q=1"
    assert strip_url_fragment("https://example.com/docs") == "https://example.com/docs"


def test_has_query_param() -> None:
    assert has_query_param("https://example.com?a=1&flag=", "a")
    assert has_query_param("https://example.com?a=1&flag=", "flag")
    assert not has_query_param("https://example.com?a=1", "b")


def test_get_url_port() -> None:
    assert get_url_port("https://example.com:8443/api") == 8443
    assert get_url_port("https://example.com/api") is None
    assert get_url_port("https://example.com:99999/api") is None


def test_is_https_url() -> None:
    assert is_https_url("HTTPS://example.com/path")
    assert not is_https_url("http://example.com")
    assert not is_https_url("https:///no-host")


def test_is_http_url() -> None:
    assert is_http_url("http://example.com")
    assert is_http_url("HTTPS://example.com/a")
    assert not is_http_url("ftp://example.com/a")


def test_get_url_scheme() -> None:
    assert get_url_scheme("HTTPS://example.com") == "https"
    assert get_url_scheme("/relative/path") == ""


def test_strip_url_port() -> None:
    assert strip_url_port("https://example.com:8443/api?x=1") == "https://example.com/api?x=1"
    assert strip_url_port("http://u:p@[::1]:8080/x") == "http://u:p@[::1]/x"
    assert strip_url_port("https://example.com/api") == "https://example.com/api"


def test_has_url_fragment() -> None:
    assert has_url_fragment("https://example.com/docs#intro")
    assert not has_url_fragment("https://example.com/docs")


def test_is_localhost_url() -> None:
    assert is_localhost_url("http://localhost:8000/api")
    assert is_localhost_url("http://127.0.0.1:3000")
    assert is_localhost_url("http://[::1]:8080")
    assert not is_localhost_url("https://example.com")


def test_has_query_string() -> None:
    assert has_query_string("https://example.com?a=1")
    assert not has_query_string("https://example.com")


def test_get_url_path() -> None:
    assert get_url_path("https://example.com/v1/users?x=1") == "/v1/users"
    assert get_url_path("https://example.com") == ""


def test_get_url_host() -> None:
    assert get_url_host("HTTPS://Example.COM:8443/api") == "example.com"
    assert get_url_host("/relative") == ""


def test_has_url_credentials() -> None:
    assert has_url_credentials("https://user:pass@example.com")
    assert has_url_credentials("https://user@example.com")
    assert not has_url_credentials("https://example.com")


def test_strip_url_query() -> None:
    assert strip_url_query("https://example.com/a?x=1#top") == "https://example.com/a#top"
    assert strip_url_query("https://example.com/a") == "https://example.com/a"


def test_replace_url_host() -> None:
    assert replace_url_host("https://u:p@old.com:8443/v1?a=1", "new.org") == (
        "https://u:p@new.org:8443/v1?a=1"
    )
    assert replace_url_host("http://old.com/a", "::1") == "http://[::1]/a"


def test_is_mailto_url() -> None:
    assert is_mailto_url("mailto:user@example.com")
    assert not is_mailto_url("https://example.com")
    assert not is_mailto_url("mailto:")


def test_is_ftp_url() -> None:
    assert is_ftp_url("ftp://files.example.com/pub")
    assert not is_ftp_url("https://example.com")


def test_is_ws_url() -> None:
    assert is_ws_url("wss://socket.example.com/stream")
    assert not is_ws_url("https://example.com")


def test_is_data_url() -> None:
    assert is_data_url("data:text/plain;base64,SGVsbG8=")
    assert not is_data_url("https://example.com")


def test_is_urn() -> None:
    assert is_urn("urn:isbn:0451450523")
    assert not is_urn("https://example.com")


def test_is_tel_url() -> None:
    assert is_tel_url("tel:+1-555-0199")
    assert not is_tel_url("https://example.com")


def test_is_ssh_url() -> None:
    assert is_ssh_url("ssh://git@github.com/org/repo.git") is True
    assert is_ssh_url("https://github.com/org/repo.git") is False


def test_strip_tracking_params() -> None:
    cleaned = strip_tracking_params(
        "https://example.com/page?id=42&utm_source=x&fbclid=abc#sec",
        extra_params=("ref",),
    )
    assert cleaned == "https://example.com/page?id=42#sec"
    assert strip_tracking_params("https://example.com/plain") == "https://example.com/plain"
