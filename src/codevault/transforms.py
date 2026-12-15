"""Data transformation and normalization utilities."""

from __future__ import annotations

import math
import re
from collections.abc import Callable, Hashable, Iterable, Mapping, Sequence
from dataclasses import dataclass
from typing import Any, Literal, TypeVar

from codevault.dicts import flatten_dict, unflatten_dict
from codevault.strings import to_snake_case

K = TypeVar("K", bound=Hashable)
V = TypeVar("V")

_WHITESPACE_RE = re.compile(r"\s+")
_TRUTHY_STRINGS = frozenset({"1", "true", "t", "yes", "y", "on"})
_FALSY_STRINGS = frozenset({"0", "false", "f", "no", "n", "off"})


@dataclass(frozen=True, slots=True)
class DictDiff:
    """Structured difference between two mappings."""

    added: dict[str, Any]
    removed: dict[str, Any]
    changed: dict[str, tuple[Any, Any]]


def records_to_index(
    records: Iterable[Mapping[str, Any]],
    key_field: str,
    *,
    allow_overwrite: bool = False,
) -> dict[Any, dict[str, Any]]:
    """Index a sequence of record mappings by ``key_field``.

    Raises:
        KeyError: If a record is missing ``key_field``.
        ValueError: If duplicate key values exist and ``allow_overwrite`` is ``False``.

    Example:
        >>> records_to_index([{"id": 1, "name": "Ada"}], "id")
        {1: {'id': 1, 'name': 'Ada'}}
    """
    index: dict[Any, dict[str, Any]] = {}
    for record in records:
        if key_field not in record:
            raise KeyError(f"Record is missing key field {key_field!r}")
        key = record[key_field]
        if key in index and not allow_overwrite:
            raise ValueError(f"Duplicate key value {key!r} for field {key_field!r}")
        index[key] = dict(record)
    return index


def pivot_records(
    records: Iterable[Mapping[str, Any]],
    *,
    index_key: str,
    column_key: str,
    value_key: str,
    aggregator: Callable[[list[Any]], Any] | None = None,
) -> dict[Any, dict[Any, Any]]:
    """Pivot tabular records into ``{row_key: {col_key: value}}``.

    When multiple records share ``(row_key, col_key)``, ``aggregator`` combines
    the collected values (defaulting to keeping the last value).
    """
    buckets: dict[Any, dict[Any, list[Any]]] = {}
    for record in records:
        row_val = record[index_key]
        col_val = record[column_key]
        val = record[value_key]
        buckets.setdefault(row_val, {}).setdefault(col_val, []).append(val)

    agg = aggregator if aggregator is not None else (lambda vals: vals[-1])
    return {
        row_val: {col_val: agg(vals) for col_val, vals in cols.items()}
        for row_val, cols in buckets.items()
    }


def rename_keys(
    mapping: Mapping[str, V],
    key_map: Mapping[str, str],
) -> dict[str, V]:
    """Return a copy of ``mapping`` with keys renamed according to ``key_map``.

    Raises:
        ValueError: If renaming creates a collision with an existing key.
    """
    result: dict[str, V] = {}
    for key, value in mapping.items():
        new_key = key_map.get(key, key)
        if new_key in result:
            raise ValueError(f"Key collision after renaming {key!r} -> {new_key!r}")
        result[new_key] = value
    return result


def coerce_bool(value: object, *, default: bool | None = None) -> bool:
    """Strictly parse common boolean representations (bool, int 0/1, yes/no, true/false, on/off).

    Raises:
        ValueError: If ``value`` cannot be interpreted as a boolean and ``default is None``.
    """
    if isinstance(value, bool):
        return value
    if isinstance(value, int) and value in (0, 1):
        return bool(value)
    if isinstance(value, str):
        normalized = value.strip().lower()
        if normalized in _TRUTHY_STRINGS:
            return True
        if normalized in _FALSY_STRINGS:
            return False
    if default is not None:
        return default
    raise ValueError(f"Cannot coerce {value!r} to bool")


def normalize_whitespace(text: str) -> str:
    """Trim outer whitespace and collapse internal runs of whitespace to a single space."""
    return _WHITESPACE_RE.sub(" ", text).strip()


def diff_dicts(
    before: Mapping[str, Any],
    after: Mapping[str, Any],
) -> DictDiff:
    """Compute added, removed, and changed keys between ``before`` and ``after``."""
    before_keys = set(before.keys())
    after_keys = set(after.keys())

    added = {k: after[k] for k in sorted(after_keys - before_keys)}
    removed = {k: before[k] for k in sorted(before_keys - after_keys)}
    changed = {
        k: (before[k], after[k])
        for k in sorted(before_keys & after_keys)
        if before[k] != after[k]
    }
    return DictDiff(added=added, removed=removed, changed=changed)


def map_values(
    mapping: Mapping[K, V],
    transform: Callable[[V], Any],
) -> dict[K, Any]:
    """Return a new dict with ``transform`` applied to every value in ``mapping``."""
    return {k: transform(v) for k, v in mapping.items()}


def select_fields(
    records: Sequence[Mapping[str, Any]],
    fields: Iterable[str],
) -> list[dict[str, Any]]:
    """Project each mapping in ``records`` to only the specified ``fields``."""
    field_list = list(fields)
    return [{field: record[field] for field in field_list if field in record} for record in records]


def group_aggregate(
    records: Iterable[Mapping[str, Any]],
    *,
    group_key: str,
    value_key: str,
    aggregator: Callable[[list[Any]], Any] = sum,
) -> dict[Any, Any]:
    """Group records by ``group_key`` and aggregate ``value_key`` values per group.

    Example:
        >>> rows = [{"dept": "eng", "cost": 10}, {"dept": "eng", "cost": 15}]
        >>> group_aggregate(rows, group_key="dept", value_key="cost")
        {'eng': 25}
    """
    buckets: dict[Any, list[Any]] = {}
    for record in records:
        buckets.setdefault(record[group_key], []).append(record[value_key])
    return {key: aggregator(values) for key, values in buckets.items()}


def coerce_int(value: object, *, default: int | None = None) -> int:
    """Strictly parse ``value`` into an ``int``, rejecting booleans and lossy floats.

    Raises:
        ValueError: If ``value`` cannot be parsed cleanly and ``default is None``.

    Example:
        >>> coerce_int(" 42 ")
        42
    """
    if isinstance(value, bool):
        if default is not None:
            return default
        raise ValueError(f"Cannot coerce bool {value!r} to int")
    if isinstance(value, int):
        return value
    if isinstance(value, float):
        if math.isfinite(value) and value.is_integer():
            return int(value)
    elif isinstance(value, str):
        stripped = value.strip()
        if stripped:
            try:
                return int(stripped, 10)
            except ValueError:
                pass
    if default is not None:
        return default
    raise ValueError(f"Cannot coerce {value!r} to int")


def coerce_float(
    value: object,
    *,
    allow_nan: bool = False,
    default: float | None = None,
) -> float:
    """Strictly parse ``value`` into a ``float``, rejecting booleans and non-finite values.

    Raises:
        ValueError: If ``value`` cannot be parsed cleanly and ``default is None``.

    Example:
        >>> coerce_float("3.14")
        3.14
    """
    if isinstance(value, bool):
        if default is not None:
            return default
        raise ValueError(f"Cannot coerce bool {value!r} to float")
    if isinstance(value, (int, float, str)):
        try:
            parsed = float(value.strip() if isinstance(value, str) else value)
        except ValueError:
            parsed = float("nan")
            if default is not None:
                return default
            raise ValueError(f"Cannot coerce {value!r} to float") from None
        if not allow_nan and not math.isfinite(parsed):
            if default is not None:
                return default
            raise ValueError(f"Non-finite float {value!r} is not allowed")
        return parsed
    if default is not None:
        return default
    raise ValueError(f"Cannot coerce {value!r} to float")


def deduplicate_records(
    records: Iterable[Mapping[str, Any]],
    key_fields: Sequence[str],
) -> list[dict[str, Any]]:
    """Deduplicate record mappings by tuple of ``key_fields``, keeping first occurrence.

    Raises:
        ValueError: If ``key_fields`` is empty.
    """
    if not key_fields:
        raise ValueError("key_fields must not be empty")
    seen: set[tuple[Any, ...]] = set()
    result: list[dict[str, Any]] = []
    for record in records:
        key_tuple = tuple(record.get(field) for field in key_fields)
        if key_tuple not in seen:
            seen.add(key_tuple)
            result.append(dict(record))
    return result


def sanitize_record_strings(mapping: Mapping[str, Any]) -> dict[str, Any]:
    """Normalize whitespace on every string value in ``mapping``, leaving other types intact."""
    return {
        k: normalize_whitespace(v) if isinstance(v, str) else v
        for k, v in mapping.items()
    }


def flatten_records(
    records: Iterable[Mapping[str, Any]],
    *,
    sep: str = ".",
) -> list[dict[str, Any]]:
    """Flatten every nested mapping in ``records`` using ``sep``."""
    return [flatten_dict(record, sep=sep) for record in records]


def unflatten_records(
    records: Iterable[Mapping[str, Any]],
    *,
    sep: str = ".",
) -> list[dict[str, Any]]:
    """Expand every flattened mapping in ``records`` back into nested dictionaries."""
    return [unflatten_dict(record, sep=sep) for record in records]


def pivot_counts(
    records: Iterable[Mapping[str, Any]],
    row_field: str,
    col_field: str,
) -> dict[Any, dict[Any, int]]:
    """Count occurrences of ``(row_field, col_field)`` pairs as a nested table.

    Example:
        >>> rows = [{"env": "prod", "ok": True}, {"env": "prod", "ok": True}]
        >>> pivot_counts(rows, "env", "ok")
        {'prod': {True: 2}}
    """
    counts: dict[Any, dict[Any, int]] = {}
    for record in records:
        row_val = record[row_field]
        col_val = record[col_field]
        row_bucket = counts.setdefault(row_val, {})
        row_bucket[col_val] = row_bucket.get(col_val, 0) + 1
    return counts


_KEY_CASE_TRANSFORMS: dict[str, Callable[[str], str]] = {
    "snake": to_snake_case,
    "lower": lambda s: s.strip().lower(),
    "upper": lambda s: s.strip().upper(),
}


def normalize_record_keys(
    records: Iterable[Mapping[str, Any]],
    *,
    case: Literal["snake", "lower", "upper"] = "snake",
    recursive: bool = False,
) -> list[dict[str, Any]]:
    """Normalize string keys in each record mapping according to ``case``.

    Raises:
        ValueError: If ``case`` is unsupported or normalization causes a key collision.

    Example:
        >>> normalize_record_keys([{"First Name": "Ada", "userId": 1}])
        [{'first_name': 'Ada', 'user_id': 1}]
    """
    transform = _KEY_CASE_TRANSFORMS.get(case)
    if transform is None:
        valid = tuple(_KEY_CASE_TRANSFORMS)
        raise ValueError(f"Unsupported case mode {case!r}; expected one of {valid}")

    def _norm(mapping: Mapping[str, Any]) -> dict[str, Any]:
        out: dict[str, Any] = {}
        for key, value in mapping.items():
            new_key = transform(key)
            if new_key in out:
                raise ValueError(f"Key collision after normalizing {key!r} -> {new_key!r}")
            out[new_key] = _norm(value) if recursive and isinstance(value, Mapping) else value
        return out

    return [_norm(record) for record in records]


def drop_null_fields(records: Iterable[Mapping[str, Any]]) -> list[dict[str, Any]]:
    """Return copies of each mapping in ``records`` with ``None`` values removed."""
    return [{k: v for k, v in record.items() if v is not None} for record in records]


def count_missing_fields(
    records: Iterable[Mapping[str, Any]],
    fields: Iterable[str],
) -> dict[str, int]:
    """Count how many records in ``records`` are missing or have ``None`` for each field."""
    field_list = list(fields)
    counts = dict.fromkeys(field_list, 0)
    for record in records:
        for field in field_list:
            if record.get(field) is None:
                counts[field] += 1
    return counts
