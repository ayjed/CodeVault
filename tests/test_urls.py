from __future__ import annotations

from codevault.urls import (
    build_url,
    extract_domain,
    join_url_paths,
    parse_query_params,
    strip_url_params,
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


def test_extract_domain() -> None:
    assert extract_domain("https://WWW.GitHub.com/ayjed/CodeVault") == "www.github.com"
    assert extract_domain("https://www.github.com/ayjed", strip_www=True) == "github.com"
    assert extract_domain("docs.python.org/3/", strip_www=True) == "docs.python.org"
