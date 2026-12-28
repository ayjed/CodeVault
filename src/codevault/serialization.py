"""JSON and CSV serialization helpers."""

from __future__ import annotations

import configparser
import csv
import io
import json
from collections.abc import Iterable, Iterator, Mapping, Sequence
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path
from typing import Any
from uuid import UUID

from codevault.paths import atomic_write_text


def _json_default(obj: Any) -> Any:
    if isinstance(obj, (datetime, date)):
        return obj.isoformat()
    if isinstance(obj, (Path, UUID)):
        return str(obj)
    if isinstance(obj, Decimal):
        return float(obj)
    if isinstance(obj, set):
        return sorted(obj, key=str)
    raise TypeError(f"Object of type {type(obj).__name__} is not JSON serializable")


def safe_json_loads(
    raw: str,
    *,
    default: Any = None,
    expected_type: type[Any] | tuple[type[Any], ...] | None = None,
) -> Any:
    """Parse JSON safely, returning ``default`` on decode or type mismatch errors.

    Example:
        >>> safe_json_loads('{"ok": true}', expected_type=dict)
        {'ok': True}
        >>> safe_json_loads("not json", default={})
        {}
    """
    try:
        parsed = json.loads(raw)
    except (json.JSONDecodeError, TypeError):
        return default
    if expected_type is not None and not isinstance(parsed, expected_type):
        return default
    return parsed


def pretty_json(data: Any, *, indent: int = 2, sort_keys: bool = True) -> str:
    """Serialize ``data`` to formatted JSON (supports ``datetime``, ``Path``, ``UUID``, etc.).

    Example:
        >>> pretty_json({"b": 1, "a": 2}, indent=2)
        '{\\n  "a": 2,\\n  "b": 1\\n}'
    """
    return json.dumps(
        data,
        indent=indent,
        sort_keys=sort_keys,
        ensure_ascii=False,
        default=_json_default,
    )


def read_json(path: str | Path, *, encoding: str = "utf-8") -> Any:
    """Read and parse a JSON file from ``path``."""
    return json.loads(Path(path).read_text(encoding=encoding))


def write_json(
    path: str | Path,
    data: Any,
    *,
    indent: int = 2,
    sort_keys: bool = True,
    encoding: str = "utf-8",
) -> Path:
    """Atomically write ``data`` as pretty JSON to ``path``."""
    content = pretty_json(data, indent=indent, sort_keys=sort_keys) + "\n"
    return atomic_write_text(path, content, encoding=encoding)


def csv_to_dicts(
    text: str,
    *,
    delimiter: str = ",",
    strip_whitespace: bool = False,
) -> list[dict[str, str]]:
    """Parse CSV text with a header row into a list of dictionaries.

    Missing cells are returned as empty strings. Rows with more cells than the
    header or duplicate header names raise ``csv.Error`` rather than returning
    an invalid dictionary. When ``strip_whitespace`` is true, duplicate names
    are checked after trimming.

    Example:
        >>> csv_to_dicts("name,age\\nAda,36\\n")
        [{'name': 'Ada', 'age': '36'}]
    """
    # A whitespace delimiter can itself form a header with repeated empty names.
    if not text or (text.isspace() and delimiter not in text):
        return []
    reader = csv.DictReader(io.StringIO(text, newline=""), delimiter=delimiter)
    _validate_csv_headers(reader.fieldnames, strip_whitespace=strip_whitespace)
    return [
        _normalize_csv_row(row, strip_whitespace=strip_whitespace)
        for row in reader
    ]


def _validate_csv_headers(
    fieldnames: Sequence[str] | None,
    *,
    strip_whitespace: bool,
) -> None:
    """Reject duplicate CSV headers that dictionaries cannot represent safely."""
    if fieldnames is None:
        return
    names = {name.strip() if strip_whitespace else name for name in fieldnames}
    if len(names) != len(fieldnames):
        raise csv.Error("CSV header contains duplicate field names")


def _normalize_csv_row(
    row: dict[str | None, str | list[str] | None],
    *,
    strip_whitespace: bool,
) -> dict[str, str]:
    """Normalize a ``DictReader`` row and reject cells without a header."""
    if None in row:
        raise csv.Error("CSV row has more fields than the header")
    normalized: dict[str, str] = {}
    for key, value in row.items():
        normalized_key = key or ""
        normalized_value = value if isinstance(value, str) else ""
        if strip_whitespace:
            normalized_key = normalized_key.strip()
            normalized_value = normalized_value.strip()
        normalized[normalized_key] = normalized_value
    return normalized


def dicts_to_csv(
    rows: Sequence[Mapping[str, Any]],
    *,
    fieldnames: Sequence[str] | None = None,
    delimiter: str = ",",
    lineterminator: str = "\n",
) -> str:
    """Serialize a sequence of mappings into a CSV string.

    If ``fieldnames`` is omitted, keys are discovered in order of first appearance.
    Explicit field names select columns in order and must be unique. Repeated
    names raise ``csv.Error`` even when there are no rows.
    """
    if not rows and not fieldnames:
        return ""

    resolved_fields: list[str]
    if fieldnames is not None:
        resolved_fields = list(fieldnames)
        _validate_csv_headers(resolved_fields, strip_whitespace=False)
    else:
        seen: dict[str, None] = {}
        for row in rows:
            for key in row:
                seen.setdefault(str(key), None)
        resolved_fields = list(seen.keys())

    buffer = io.StringIO()
    writer = csv.DictWriter(
        buffer,
        fieldnames=resolved_fields,
        delimiter=delimiter,
        lineterminator=lineterminator,
        extrasaction="ignore",
    )
    writer.writeheader()
    for row in rows:
        writer.writerow({k: row.get(k, "") for k in resolved_fields})
    return buffer.getvalue()


def read_csv(
    path: str | Path,
    *,
    delimiter: str = ",",
    strip_whitespace: bool = False,
    encoding: str = "utf-8",
) -> list[dict[str, str]]:
    """Read CSV dictionaries, preserving line endings inside quoted fields.

    Duplicate header names raise ``csv.Error``, including collisions after
    trimming when ``strip_whitespace`` is enabled.
    """
    with Path(path).open(encoding=encoding, newline="") as handle:
        return csv_to_dicts(
            handle.read(), delimiter=delimiter, strip_whitespace=strip_whitespace
        )


def write_csv(
    path: str | Path,
    rows: Sequence[Mapping[str, Any]],
    *,
    fieldnames: Sequence[str] | None = None,
    delimiter: str = ",",
    encoding: str = "utf-8",
) -> Path:
    """Atomically write ``rows`` to ``path`` as a CSV file.

    Duplicate field names raise ``csv.Error`` before the destination is changed.
    """
    content = dicts_to_csv(rows, fieldnames=fieldnames, delimiter=delimiter)
    return atomic_write_text(path, content, encoding=encoding)


def ndjson_loads(text: str) -> list[Any]:
    """Parse newline-delimited JSON (NDJSON) text, skipping blank lines.

    Example:
        >>> ndjson_loads('{"id": 1}\\n{"id": 2}\\n')
        [{'id': 1}, {'id': 2}]
    """
    return [json.loads(line) for line in text.splitlines() if line.strip()]


def ndjson_dumps(items: Iterable[Any], *, sort_keys: bool = True) -> str:
    """Serialize ``items`` as newline-delimited JSON (NDJSON) text with trailing newline."""
    lines = [
        json.dumps(item, sort_keys=sort_keys, ensure_ascii=False, default=_json_default)
        for item in items
    ]
    return "\n".join(lines) + ("\n" if lines else "")


def read_ndjson(path: str | Path, *, encoding: str = "utf-8") -> list[Any]:
    """Read and parse a newline-delimited JSON (NDJSON) file from ``path``."""
    return ndjson_loads(Path(path).read_text(encoding=encoding))


def write_ndjson(
    path: str | Path,
    items: Iterable[Any],
    *,
    sort_keys: bool = True,
    encoding: str = "utf-8",
) -> Path:
    """Atomically write ``items`` to ``path`` in newline-delimited JSON format."""
    content = ndjson_dumps(items, sort_keys=sort_keys)
    return atomic_write_text(path, content, encoding=encoding)


def parse_dotenv(text: str) -> dict[str, str]:
    """Parse ``KEY=VALUE`` lines from a ``.env`` configuration string.

    Supports ``#`` comments, optional ``export `` prefixes, and quoted values.

    Example:
        >>> parse_dotenv('APP_ENV=prod\\nMSG="hello world" # comment')
        {'APP_ENV': 'prod', 'MSG': 'hello world'}
    """
    result: dict[str, str] = {}
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("export "):
            line = line[7:].lstrip()
        if "=" not in line:
            continue
        key, raw_val = line.split("=", 1)
        key = key.strip()
        if not key:
            continue
        val = raw_val.strip()
        if val.startswith(('"', "'")):
            quote = val[0]
            end_idx = val.find(quote, 1)
            if end_idx != -1:
                val = val[1:end_idx]
        elif " #" in val:
            val = val.split(" #", 1)[0].rstrip()
        result[key] = val
    return result


def dump_dotenv(values: Mapping[str, Any], *, sort_keys: bool = True) -> str:
    """Serialize a key-value mapping into ``.env`` format."""
    keys = sorted(values.keys()) if sort_keys else list(values.keys())
    lines: list[str] = []
    for key in keys:
        text_val = str(values[key])
        needs_quotes = any(ch.isspace() or ch in ('"', "'", "#") for ch in text_val)
        if needs_quotes:
            escaped = text_val.replace("\\", "\\\\").replace('"', '\\"')
            lines.append(f'{key}="{escaped}"')
        else:
            lines.append(f"{key}={text_val}")
    return "\n".join(lines) + ("\n" if lines else "")


def parse_ini_str(text: str) -> dict[str, dict[str, str]]:
    """Parse INI configuration text into ``{section: {key: value}}`` preserving key case."""
    parser = configparser.ConfigParser(interpolation=None)
    parser.optionxform = str  # type: ignore[assignment,method-assign]
    parser.read_string(text)
    return {section: dict(parser.items(section)) for section in parser.sections()}


def dump_ini_str(sections: Mapping[str, Mapping[str, Any]]) -> str:
    """Serialize ``{section: {key: value}}`` into INI configuration text."""
    parser = configparser.ConfigParser(interpolation=None)
    parser.optionxform = str  # type: ignore[assignment,method-assign]
    for section, mapping in sections.items():
        parser[section] = {str(k): str(v) for k, v in mapping.items()}
    buf = io.StringIO()
    parser.write(buf)
    return buf.getvalue()


def iter_ndjson(path: str | Path, *, encoding: str = "utf-8") -> Iterator[Any]:
    """Lazily yield parsed JSON values line-by-line from a newline-delimited JSON file."""
    with Path(path).open("r", encoding=encoding) as handle:
        for line in handle:
            stripped = line.strip()
            if stripped:
                yield json.loads(stripped)


def iter_csv_dicts(
    path: str | Path,
    *,
    delimiter: str = ",",
    encoding: str = "utf-8",
    strip_whitespace: bool = False,
) -> Iterator[dict[str, str]]:
    """Lazily yield CSV rows as dictionaries using the header row.

    Missing cells become empty strings. Extra cells or duplicate header names
    raise ``csv.Error``. When ``strip_whitespace`` is true, surrounding
    whitespace is removed from keys and values, matching :func:`csv_to_dicts`.
    """
    with Path(path).open("r", encoding=encoding, newline="") as handle:
        reader = csv.DictReader(handle, delimiter=delimiter)
        _validate_csv_headers(reader.fieldnames, strip_whitespace=strip_whitespace)
        for row in reader:
            yield _normalize_csv_row(row, strip_whitespace=strip_whitespace)


def read_dotenv(path: str | Path, *, encoding: str = "utf-8") -> dict[str, str]:
    """Read and parse a ``.env`` file from ``path`` into a dictionary."""
    return parse_dotenv(Path(path).read_text(encoding=encoding))


def write_dotenv(
    path: str | Path,
    values: Mapping[str, Any],
    *,
    sort_keys: bool = True,
    encoding: str = "utf-8",
) -> Path:
    """Atomically write ``values`` in ``.env`` format to ``path``."""
    return atomic_write_text(path, dump_dotenv(values, sort_keys=sort_keys), encoding=encoding)
