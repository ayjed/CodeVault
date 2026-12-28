"""URL construction, inspection, and query-parameter utilities."""

from __future__ import annotations

from collections.abc import Iterable, Mapping, Sequence
from typing import Any
from urllib.parse import parse_qs, parse_qsl, unquote_plus, urlencode, urljoin, urlparse, urlunparse


def join_url_paths(*segments: str) -> str:
    """Join URL path segments without creating duplicate or missing slashes.

    Example:
        >>> join_url_paths("/api/", "/v1/", "users/42/")
        '/api/v1/users/42/'
    """
    non_empty = [seg for seg in segments if seg]
    if not non_empty:
        return ""
    leading_slash = non_empty[0].startswith("/")
    trailing_slash = non_empty[-1].endswith("/")
    cleaned = [seg.strip("/") for seg in non_empty if seg.strip("/")]
    if not cleaned:
        return "/" if (leading_slash or trailing_slash) else ""
    joined = "/".join(cleaned)
    if leading_slash:
        joined = f"/{joined}"
    if trailing_slash:
        joined = f"{joined}/"
    return joined


def build_url(
    base_url: str,
    *path_segments: str,
    params: Mapping[str, Any] | None = None,
    fragment: str | None = None,
) -> str:
    """Construct a full URL from ``base_url``, optional path segments, and query parameters.

    Parameters with ``None`` values are omitted; sequence values are expanded via ``doseq=True``.

    Example:
        >>> build_url("https://api.example.com/v1/", "/items", params={"page": 2, "tag": "a"})
        'https://api.example.com/v1/items?page=2&tag=a'
    """
    parsed = urlparse(base_url)
    base_path = parsed.path
    if path_segments:
        merged_path = join_url_paths(base_path, *path_segments)
        if not merged_path.startswith("/") and parsed.netloc:
            merged_path = f"/{merged_path}"
    else:
        merged_path = base_path

    query_pairs: list[tuple[str, str]] = []
    if parsed.query:
        for k, vals in parse_qs(parsed.query, keep_blank_values=True).items():
            for v in vals:
                query_pairs.append((k, v))

    if params:
        for key, value in params.items():
            if value is None:
                continue
            if isinstance(value, (list, tuple)):
                for item in value:
                    if item is not None:
                        query_pairs.append((str(key), str(item)))
            else:
                query_pairs.append((str(key), str(value)))

    encoded_query = urlencode(query_pairs)
    final_fragment = fragment if fragment is not None else parsed.fragment
    return urlunparse(
        (parsed.scheme, parsed.netloc, merged_path, parsed.params, encoded_query, final_fragment)
    )


def parse_query_params(
    url_or_query: str,
    *,
    multi: bool = False,
) -> dict[str, str] | dict[str, list[str]]:
    """Parse query parameters from a full URL or raw query string.

    Args:
        url_or_query: Full URL (e.g. ``https://x.com?a=1``) or query string (``a=1&b=2``).
        multi: If ``True``, return ``dict[str, list[str]]``; otherwise return last value per key.
    """
    is_full_or_q = "://" in url_or_query or "?" in url_or_query
    query = urlparse(url_or_query).query if is_full_or_q else url_or_query
    if query.startswith("?"):
        query = query[1:]
    parsed = parse_qs(query, keep_blank_values=True)
    if multi:
        return parsed
    return {k: vals[-1] for k, vals in parsed.items() if vals}


def update_query_params(
    url: str,
    updates: Mapping[str, Any],
    *,
    remove: Iterable[str] = (),
) -> str:
    """Return ``url`` with query parameters updated, added, or removed.

    Keys mapped to ``None`` in ``updates`` or listed in ``remove`` are deleted.
    """
    parsed = urlparse(url)
    current = parse_qs(parsed.query, keep_blank_values=True)

    for key in remove:
        current.pop(key, None)

    for key, value in updates.items():
        if value is None:
            current.pop(key, None)
        elif isinstance(value, Sequence) and not isinstance(value, (str, bytes)):
            current[key] = [str(v) for v in value if v is not None]
        else:
            current[key] = [str(value)]

    encoded = urlencode(current, doseq=True)
    return urlunparse(
        (parsed.scheme, parsed.netloc, parsed.path, parsed.params, encoded, parsed.fragment)
    )


def strip_url_params(
    url: str,
    keys: Iterable[str] | None = None,
    *,
    strip_fragment: bool = False,
) -> str:
    """Remove query fields by name, or the entire query if ``keys is None``.

    Compare names case-sensitively after one form decoding pass (``+`` means
    space). Malformed percent escapes stay literal and invalid UTF-8 is decoded
    with replacement. Kept fields retain their order, duplicates, bare names,
    empty segments and original encoding. A missing match leaves the URL intact.
    Set ``strip_fragment=True`` to remove the fragment independently.
    """
    before_fragment, marker, fragment = url.partition("#")
    base, separator, query = before_fragment.partition("?")
    suffix = "" if strip_fragment else marker + fragment
    if keys is None:
        return base + suffix
    if not separator:
        return before_fragment + suffix

    # Decode only names for matching. Re-encoding the query would change unrelated fields.
    to_remove = set(keys)
    kept = [
        field
        for field in query.split("&")
        if not field or unquote_plus(field.partition("=")[0]) not in to_remove
    ]
    return base + ("?" + "&".join(kept) if kept else "") + suffix


def extract_domain(url: str, *, strip_www: bool = False) -> str:
    """Extract the lowercase hostname from ``url``, optionally stripping a leading ``www.``."""
    parsed = urlparse(url if "://" in url else f"//{url}")
    host = (parsed.hostname or "").lower()
    if strip_www and host.startswith("www."):
        return host[4:]
    return host


_DEFAULT_PORTS = {"http": 80, "https": 443}


def _effective_port(scheme: str, port: int | None) -> int | None:
    if port is not None:
        return port
    return _DEFAULT_PORTS.get(scheme)


def is_same_origin(url_a: str, url_b: str) -> bool:
    """Return ``True`` if ``url_a`` and ``url_b`` share scheme, host, and effective port.

    Example:
        >>> is_same_origin("https://Example.COM:443/a", "https://example.com/b")
        True
    """
    a = urlparse(url_a)
    b = urlparse(url_b)
    scheme_a = a.scheme.lower()
    scheme_b = b.scheme.lower()
    host_a = (a.hostname or "").lower()
    host_b = (b.hostname or "").lower()
    if not scheme_a or not host_a or not scheme_b or not host_b:
        return False
    return (
        scheme_a == scheme_b
        and host_a == host_b
        and _effective_port(scheme_a, a.port) == _effective_port(scheme_b, b.port)
    )


def normalize_url(
    url: str,
    *,
    sort_query: bool = True,
    strip_trailing_slash: bool = False,
    strip_fragment: bool = False,
) -> str:
    """Normalize scheme/host casing, remove default ports, and optionally canonicalize query/path.

    Example:
        >>> normalize_url("HTTPS://Example.COM:443/docs/?b=2&a=1", strip_trailing_slash=True)
        'https://example.com/docs?a=1&b=2'
    """
    parsed = urlparse(url)
    scheme = parsed.scheme.lower()
    host = (parsed.hostname or "").lower()
    if ":" in host:
        host = f"[{host}]"
    port = parsed.port
    if port is not None and _DEFAULT_PORTS.get(scheme) == port:
        port = None

    netloc = f"{host}:{port}" if port is not None else host
    if parsed.username:
        auth = f"{parsed.username}:{parsed.password}" if parsed.password else parsed.username
        netloc = f"{auth}@{netloc}"

    path = parsed.path
    if strip_trailing_slash and path != "/":
        path = path.rstrip("/")

    query = parsed.query
    if sort_query and query:
        pairs = sorted(
            (k, v)
            for k, vals in parse_qs(query, keep_blank_values=True).items()
            for v in vals
        )
        query = urlencode(pairs)

    fragment = "" if strip_fragment else parsed.fragment
    return urlunparse((scheme, netloc, path, parsed.params, query, fragment))


def ensure_url_scheme(url: str, *, scheme: str = "https") -> str:
    """Ensure ``url`` includes an explicit scheme (defaulting to ``https``)."""
    stripped = url.strip()
    if not stripped:
        raise ValueError("url must not be empty")
    parsed = urlparse(stripped)
    if parsed.scheme:
        return stripped
    cleaned_body = stripped.lstrip("/")
    return f"{scheme}://{cleaned_body}"


def mask_url_credentials(url: str, *, mask: str = "***") -> str:
    """Redact username and password credentials from ``url`` for safe logging.

    Example:
        >>> mask_url_credentials("https://admin:s3cr3t@db.example.com/app")
        'https://***@db.example.com/app'
    """
    parsed = urlparse(url)
    if parsed.username is None and parsed.password is None:
        return url
    host = parsed.hostname or ""
    if ":" in host:
        host = f"[{host}]"
    port_part = f":{parsed.port}" if parsed.port is not None else ""
    new_netloc = f"{mask}@{host}{port_part}"
    return urlunparse(
        (parsed.scheme, new_netloc, parsed.path, parsed.params, parsed.query, parsed.fragment)
    )


def is_absolute_url(url: str) -> bool:
    """Return ``True`` if ``url`` has both a scheme and network location."""
    parsed = urlparse(url.strip())
    return bool(parsed.scheme and parsed.netloc)


def replace_url_path(url: str, *segments: str) -> str:
    """Replace the path component of ``url`` with joined ``segments``."""
    parsed = urlparse(url)
    joined = join_url_paths(*segments)
    if parsed.netloc and joined and not joined.startswith("/"):
        joined = f"/{joined}"
    return urlunparse(
        (parsed.scheme, parsed.netloc, joined, parsed.params, parsed.query, parsed.fragment)
    )


def is_relative_url(url: str) -> bool:
    """Return ``True`` if ``url`` is non-empty and has no URL scheme.

    Example:
        >>> is_relative_url("/docs/guide"), is_relative_url("https://example.com")
        (True, False)
    """
    stripped = url.strip()
    if not stripped:
        return False
    return not urlparse(stripped).scheme


def resolve_url_join(base_url: str, relative_url: str) -> str:
    """Resolve ``relative_url`` against ``base_url`` using RFC 3986 resolution rules.

    Example:
        >>> resolve_url_join("https://example.com/docs/intro/", "../api/ref")
        'https://example.com/docs/api/ref'
    """
    return urljoin(base_url, relative_url)


def split_host_port(
    address: str,
    *,
    default_port: int | None = None,
) -> tuple[str, int | None]:
    """Split ``host[:port]`` (including bracketed IPv6 ``[::1]:8080``) into ``(host, port)``.

    Raises:
        ValueError: If ``address`` is empty, malformed, or has an invalid port outside ``1..65535``.

    Example:
        >>> split_host_port("[::1]:8080")
        ('::1', 8080)
    """
    raw = address.strip()
    if not raw:
        raise ValueError("address must not be empty")

    port_str: str | None = None
    if raw.startswith("["):
        end_bracket = raw.find("]")
        if end_bracket == -1:
            raise ValueError(f"Invalid IPv6 host address: {address!r}")
        host = raw[1:end_bracket]
        remainder = raw[end_bracket + 1 :]
        if remainder:
            if not remainder.startswith(":"):
                raise ValueError(f"Invalid host:port syntax: {address!r}")
            port_str = remainder[1:]
    elif ":" in raw:
        if raw.count(":") > 1:
            raise ValueError(f"Unbracketed IPv6 address with ambiguity: {address!r}")
        host, port_str = raw.split(":", 1)
    else:
        host = raw

    if not host:
        raise ValueError(f"Missing host in address: {address!r}")
    if port_str is None:
        return host, default_port
    if not port_str.isdigit():
        raise ValueError(f"Invalid port in address: {address!r}")
    port = int(port_str)
    if not 1 <= port <= 65535:
        raise ValueError(f"Port must be in 1..65535, got {port}")
    return host, port


def canonicalize_query(query: str, *, keep_blank_values: bool = False) -> str:
    """Normalize a URL query string by sorting ``(key, value)`` pairs lexicographically.

    Leading ``'?'`` is stripped before canonicalization.

    Example:
        >>> canonicalize_query("?b=2&a=2&a=1")
        'a=1&a=2&b=2'
    """
    raw = query.lstrip("?")
    pairs = sorted(parse_qsl(raw, keep_blank_values=keep_blank_values))
    return urlencode(pairs)


def get_url_extension(url: str) -> str:
    """Return the lowercase file extension from ``url``'s path, or ``''`` if none.

    Example:
        >>> get_url_extension("https://example.com/data/Report.CSV?v=1")
        '.csv'
    """
    path = urlparse(url).path.rstrip("/")
    last = path.rsplit("/", 1)[-1]
    if "." not in last or (last.startswith(".") and last.count(".") == 1):
        return ""
    return f".{last.rsplit('.', 1)[-1].lower()}"


def strip_url_fragment(url: str) -> str:
    """Return ``url`` without its ``#fragment`` component.

    Example:
        >>> strip_url_fragment("https://example.com/docs?q=1#top")
        'https://example.com/docs?q=1'
    """
    parsed = urlparse(url)
    return urlunparse((parsed.scheme, parsed.netloc, parsed.path, parsed.params, parsed.query, ""))


def has_query_param(url: str, name: str) -> bool:
    """Return ``True`` if query parameter ``name`` is present in ``url``."""
    return name in parse_qs(urlparse(url).query, keep_blank_values=True)


def get_url_port(url: str) -> int | None:
    """Return the explicit port number from ``url``, or ``None`` if absent or invalid."""
    try:
        return urlparse(url).port
    except ValueError:
        return None


def is_https_url(url: str) -> bool:
    """Return ``True`` if ``url`` uses the ``https`` scheme and has a host."""
    parsed = urlparse(url.strip())
    return parsed.scheme.lower() == "https" and bool(parsed.netloc)


def is_http_url(url: str) -> bool:
    """Return ``True`` if ``url`` uses ``http`` or ``https`` and has a host."""
    parsed = urlparse(url.strip())
    return parsed.scheme.lower() in {"http", "https"} and bool(parsed.netloc)


def get_url_scheme(url: str) -> str:
    """Return the lowercase URL scheme of ``url`` (or ``''`` if absent)."""
    return urlparse(url.strip()).scheme.lower()


def strip_url_port(url: str) -> str:
    """Remove any explicit ``:port`` from ``url`` while preserving host and credentials."""
    parsed = urlparse(url)
    if parsed.port is None:
        return url
    host = parsed.hostname or ""
    if ":" in host:
        host = f"[{host}]"
    auth = ""
    if parsed.username is not None:
        auth = parsed.username
        if parsed.password is not None:
            auth = f"{auth}:{parsed.password}"
        auth = f"{auth}@"
    return urlunparse(
        (parsed.scheme, f"{auth}{host}", parsed.path, parsed.params, parsed.query, parsed.fragment)
    )


def has_url_fragment(url: str) -> bool:
    """Return ``True`` if ``url`` contains a non-empty ``#fragment``."""
    return bool(urlparse(url).fragment)


def is_localhost_url(url: str) -> bool:
    """Return ``True`` if ``url``'s hostname is ``localhost``, ``127.0.0.1``, or ``::1``."""
    host = (urlparse(url.strip()).hostname or "").lower()
    return host in {"localhost", "127.0.0.1", "::1"}


def has_query_string(url: str) -> bool:
    """Return ``True`` if ``url`` contains a non-empty query string."""
    return bool(urlparse(url).query)


def get_url_path(url: str) -> str:
    """Return the path component of ``url``."""
    return urlparse(url).path


def get_url_host(url: str) -> str:
    """Return the lowercase hostname of ``url``, or ``''`` if absent."""
    return (urlparse(url).hostname or "").lower()


def has_url_credentials(url: str) -> bool:
    """Return ``True`` if ``url`` contains a username or password."""
    parsed = urlparse(url)
    return parsed.username is not None or parsed.password is not None


def strip_url_query(url: str) -> str:
    """Return ``url`` with its ``?query`` component removed."""
    parsed = urlparse(url)
    return urlunparse(
        (parsed.scheme, parsed.netloc, parsed.path, parsed.params, "", parsed.fragment)
    )


def replace_url_host(url: str, new_host: str) -> str:
    """Replace the hostname in ``url`` with ``new_host`` while preserving port and auth."""
    parsed = urlparse(url)
    host = f"[{new_host}]" if ":" in new_host and not new_host.startswith("[") else new_host
    auth = ""
    if parsed.username is not None:
        auth = parsed.username
        if parsed.password is not None:
            auth = f"{auth}:{parsed.password}"
        auth = f"{auth}@"
    port_part = f":{parsed.port}" if parsed.port is not None else ""
    return urlunparse(
        (
            parsed.scheme,
            f"{auth}{host}{port_part}",
            parsed.path,
            parsed.params,
            parsed.query,
            parsed.fragment,
        )
    )


def is_mailto_url(url: str) -> bool:
    """Return ``True`` if ``url`` uses the ``mailto:`` scheme with a recipient."""
    parsed = urlparse(url.strip())
    return parsed.scheme.lower() == "mailto" and "@" in parsed.path


def is_ftp_url(url: str) -> bool:
    """Return ``True`` if ``url`` uses ``ftp`` or ``ftps`` and has a host."""
    parsed = urlparse(url.strip())
    return parsed.scheme.lower() in {"ftp", "ftps"} and bool(parsed.netloc)


def is_ws_url(url: str) -> bool:
    """Return ``True`` if ``url`` uses ``ws`` or ``wss`` and has a host."""
    parsed = urlparse(url.strip())
    return parsed.scheme.lower() in {"ws", "wss"} and bool(parsed.netloc)


def is_data_url(url: str) -> bool:
    """Return ``True`` if ``url`` uses the ``data:`` URI scheme."""
    return urlparse(url.strip()).scheme.lower() == "data"


def is_urn(url: str) -> bool:
    """Return ``True`` if ``url`` uses the ``urn:`` scheme with a non-empty identifier."""
    parsed = urlparse(url.strip())
    return parsed.scheme.lower() == "urn" and bool(parsed.path)


def is_tel_url(url: str) -> bool:
    """Return ``True`` if ``url`` uses the ``tel:`` scheme with a non-empty number."""
    parsed = urlparse(url.strip())
    return parsed.scheme.lower() == "tel" and bool(parsed.path)


def is_ssh_url(url: str) -> bool:
    """Return True if *url* uses the ``ssh`` scheme."""
    return url.lower().startswith("ssh://")


def strip_tracking_params(
    url: str,
    *,
    extra_params: Iterable[str] = (),
) -> str:
    """Remove common tracking query parameters (``utm_*``, ``fbclid``, ``gclid``) from ``url``."""
    parsed = urlparse(url)
    if not parsed.query:
        return url
    blocked = {"fbclid", "gclid", "mc_cid", "mc_eid"} | {p.lower() for p in extra_params}
    kept = [
        (k, v)
        for k, v in parse_qsl(parsed.query, keep_blank_values=True)
        if not k.lower().startswith("utm_") and k.lower() not in blocked
    ]
    return urlunparse(
        (
            parsed.scheme,
            parsed.netloc,
            parsed.path,
            parsed.params,
            urlencode(kept, doseq=True),
            parsed.fragment,
        )
    )
