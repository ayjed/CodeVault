"""Dictionary inspection and transformation utilities."""

from __future__ import annotations

from collections.abc import Callable, Hashable, Iterable, Mapping, Sequence
from copy import deepcopy
from types import MappingProxyType
from typing import Any, TypeVar

K = TypeVar("K", bound=Hashable)
K2 = TypeVar("K2", bound=Hashable)
V = TypeVar("V")
VHash = TypeVar("VHash", bound=Hashable)


def _resolve_path(path: str | Sequence[str], sep: str) -> list[str]:
    if isinstance(path, str):
        if not path:
            raise ValueError("path must not be empty")
        return path.split(sep)
    parts = list(path)
    if not parts:
        raise ValueError("path must not be empty")
    return parts


def deep_get(
    mapping: Mapping[str, Any],
    path: str | Sequence[str],
    default: Any = None,
    *,
    sep: str = ".",
) -> Any:
    """Retrieve a nested value from ``mapping`` via a delimited path or key sequence.

    Example:
        >>> deep_get({"a": {"b": {"c": 42}}}, "a.b.c")
        42
    """
    keys = _resolve_path(path, sep)
    current: Any = mapping
    for key in keys:
        if isinstance(current, Mapping) and key in current:
            current = current[key]
        else:
            return default
    return current


def deep_set(
    mapping: Mapping[str, Any],
    path: str | Sequence[str],
    value: Any,
    *,
    sep: str = ".",
) -> dict[str, Any]:
    """Return a deep copy of ``mapping`` with ``value`` set at ``path``.

    Intermediate dictionaries are created as needed. Existing non-mapping values
    along the path are replaced with dictionaries.

    Example:
        >>> deep_set({"a": {"b": 1}}, "a.c", 2)
        {'a': {'b': 1, 'c': 2}}
    """
    keys = _resolve_path(path, sep)
    root: dict[str, Any] = deepcopy(dict(mapping))
    current = root
    for key in keys[:-1]:
        next_val = current.get(key)
        if not isinstance(next_val, dict):
            next_val = {}
            current[key] = next_val
        current = next_val
    current[keys[-1]] = deepcopy(value)
    return root


def deep_merge(*mappings: Mapping[str, Any]) -> dict[str, Any]:
    """Recursively merge multiple mappings from left to right without mutating inputs.

    Later mappings take precedence. Nested mappings are merged recursively;
    non-mapping values are deep-copied and overwritten.

    Example:
        >>> deep_merge({"a": {"x": 1}}, {"a": {"y": 2}, "b": 3})
        {'a': {'x': 1, 'y': 2}, 'b': 3}
    """
    result: dict[str, Any] = {}
    for mapping in mappings:
        for key, value in mapping.items():
            if (
                key in result
                and isinstance(result[key], dict)
                and isinstance(value, Mapping)
            ):
                result[key] = deep_merge(result[key], value)
            elif isinstance(value, Mapping):
                result[key] = deep_merge(value)
            else:
                result[key] = deepcopy(value)
    return result


def flatten_dict(
    mapping: Mapping[str, Any],
    *,
    sep: str = ".",
    prefix: str = "",
) -> dict[str, Any]:
    """Flatten a nested mapping into a single-level dict with delimited keys.

    Empty nested mappings are preserved as ``{}`` under their prefix key.

    Example:
        >>> flatten_dict({"user": {"name": "Ada", "age": 30}})
        {'user.name': 'Ada', 'user.age': 30}
    """
    if not sep:
        raise ValueError("sep must be a non-empty string")
    result: dict[str, Any] = {}
    for key, value in mapping.items():
        full_key = f"{prefix}{sep}{key}" if prefix else str(key)
        if isinstance(value, Mapping) and value:
            result.update(flatten_dict(value, sep=sep, prefix=full_key))
        elif isinstance(value, Mapping):
            result[full_key] = {}
        else:
            result[full_key] = value
    return result


def unflatten_dict(mapping: Mapping[str, Any], *, sep: str = ".") -> dict[str, Any]:
    """Reconstruct a nested dictionary from a flattened key-value mapping.

    Raises:
        ValueError: If ``sep`` is empty or conflicting nested/scalar paths collide.

    Example:
        >>> unflatten_dict({"user.name": "Ada", "user.age": 30})
        {'user': {'name': 'Ada', 'age': 30}}
    """
    if not sep:
        raise ValueError("sep must be a non-empty string")
    root: dict[str, Any] = {}
    for flat_key, value in mapping.items():
        parts = flat_key.split(sep)
        current = root
        for part in parts[:-1]:
            if part not in current:
                current[part] = {}
            elif not isinstance(current[part], dict):
                raise ValueError(f"Path conflict at segment {part!r} for key {flat_key!r}")
            current = current[part]
        leaf = parts[-1]
        if leaf in current and isinstance(current[leaf], dict):
            raise ValueError(f"Path conflict at leaf {leaf!r} for key {flat_key!r}")
        current[leaf] = value
    return root


def pick(mapping: Mapping[K, V], keys: Iterable[K]) -> dict[K, V]:
    """Return a new dict containing only the specified ``keys`` present in ``mapping``.

    Example:
        >>> pick({"a": 1, "b": 2, "c": 3}, ["a", "c"])
        {'a': 1, 'c': 3}
    """
    allowed = set(keys)
    return {k: v for k, v in mapping.items() if k in allowed}


def omit(mapping: Mapping[K, V], keys: Iterable[K]) -> dict[K, V]:
    """Return a new dict excluding the specified ``keys``.

    Example:
        >>> omit({"a": 1, "b": 2, "c": 3}, ["b"])
        {'a': 1, 'c': 3}
    """
    excluded = set(keys)
    return {k: v for k, v in mapping.items() if k not in excluded}


def invert_dict(
    mapping: Mapping[K, VHash],
    *,
    allow_overwrite: bool = False,
) -> dict[VHash, K]:
    """Invert keys and values of ``mapping``.

    Raises:
        ValueError: If duplicate values exist and ``allow_overwrite`` is ``False``.

    Example:
        >>> invert_dict({"a": 1, "b": 2})
        {1: 'a', 2: 'b'}
    """
    result: dict[VHash, K] = {}
    for key, value in mapping.items():
        if value in result and not allow_overwrite:
            raise ValueError(f"Duplicate value {value!r} cannot be inverted unambiguously")
        result[value] = key
    return result


def has_path(
    mapping: Mapping[str, Any],
    path: str | Sequence[str],
    *,
    sep: str = ".",
) -> bool:
    """Return ``True`` if the nested ``path`` exists in ``mapping`` (even if its value is ``None``).

    Example:
        >>> has_path({"a": {"b": None}}, "a.b")
        True
    """
    keys = _resolve_path(path, sep)
    current: Any = mapping
    for key in keys:
        if isinstance(current, Mapping) and key in current:
            current = current[key]
        else:
            return False
    return True


def deep_delete(
    mapping: Mapping[str, Any],
    path: str | Sequence[str],
    *,
    sep: str = ".",
) -> dict[str, Any]:
    """Return a deep copy of ``mapping`` with the key at ``path`` removed if present.

    Example:
        >>> deep_delete({"a": {"b": 1, "c": 2}}, "a.b")
        {'a': {'c': 2}}
    """
    keys = _resolve_path(path, sep)
    root: dict[str, Any] = deepcopy(dict(mapping))
    current: Any = root
    for key in keys[:-1]:
        if isinstance(current, dict) and key in current:
            current = current[key]
        else:
            return root
    if isinstance(current, dict):
        current.pop(keys[-1], None)
    return root


def map_keys(
    mapping: Mapping[K, V],
    transform: Callable[[K], K2],
) -> dict[K2, V]:
    """Return a new dictionary with ``transform`` applied to every key.

    Raises:
        ValueError: If two distinct keys map to the same transformed key.

    Example:
        >>> map_keys({"a": 1, "b": 2}, str.upper)
        {'A': 1, 'B': 2}
    """
    result: dict[K2, V] = {}
    for key, value in mapping.items():
        new_key = transform(key)
        if new_key in result:
            raise ValueError(f"Transformed key collision at {new_key!r}")
        result[new_key] = value
    return result


def filter_dict(
    mapping: Mapping[K, V],
    predicate: Callable[[K, V], bool],
) -> dict[K, V]:
    """Return a new dictionary containing items for which ``predicate(key, value)`` is true.

    Example:
        >>> filter_dict({"a": 1, "b": 10, "c": 3}, lambda _k, v: v >= 3)
        {'b': 10, 'c': 3}
    """
    return {k: v for k, v in mapping.items() if predicate(k, v)}


def deep_diff(
    before: Mapping[str, Any],
    after: Mapping[str, Any],
    *,
    sep: str = ".",
) -> dict[str, Any]:
    """Recursively diff two nested mappings into ``added``, ``removed``, and ``changed`` paths.

    Example:
        >>> deep_diff({"a": {"x": 1}}, {"a": {"x": 2, "y": 3}})
        {'added': {'a.y': 3}, 'removed': {}, 'changed': {'a.x': (1, 2)}}
    """
    if not sep:
        raise ValueError("sep must not be empty")
    added: dict[str, Any] = {}
    removed: dict[str, Any] = {}
    changed: dict[str, tuple[Any, Any]] = {}

    def _walk(left: Mapping[str, Any], right: Mapping[str, Any], prefix: str) -> None:
        left_keys = set(left.keys())
        right_keys = set(right.keys())
        for k in sorted(right_keys - left_keys):
            path = f"{prefix}{sep}{k}" if prefix else k
            added[path] = deepcopy(right[k])
        for k in sorted(left_keys - right_keys):
            path = f"{prefix}{sep}{k}" if prefix else k
            removed[path] = deepcopy(left[k])
        for k in sorted(left_keys & right_keys):
            path = f"{prefix}{sep}{k}" if prefix else k
            lv, rv = left[k], right[k]
            if isinstance(lv, Mapping) and isinstance(rv, Mapping):
                _walk(lv, rv, path)
            elif lv != rv:
                changed[path] = (deepcopy(lv), deepcopy(rv))

    _walk(before, after, "")
    return {"added": added, "removed": removed, "changed": changed}


def strip_none_values(
    mapping: Mapping[str, Any],
    *,
    recursive: bool = False,
) -> dict[str, Any]:
    """Return a copy of ``mapping`` with ``None`` values removed.

    When ``recursive=True``, nested mappings are also stripped recursively.
    """
    result: dict[str, Any] = {}
    for key, value in mapping.items():
        if value is None:
            continue
        if recursive and isinstance(value, Mapping):
            result[key] = strip_none_values(value, recursive=True)
        else:
            result[key] = deepcopy(value)
    return result


def ensure_defaults(
    mapping: Mapping[str, Any],
    defaults: Mapping[str, Any],
) -> dict[str, Any]:
    """Return a new dict containing ``mapping`` with missing keys populated from ``defaults``."""
    return deep_merge(defaults, mapping)


def deep_freeze(value: Any) -> Any:
    """Recursively freeze mappings (to ``MappingProxyType``), sequences (to ``tuple``), and sets.

    Strings and bytes are returned unchanged.

    Example:
        >>> frozen = deep_freeze({"nums": [1, 2], "meta": {"ok": True}})
        >>> frozen["nums"]
        (1, 2)
    """
    if isinstance(value, Mapping):
        return MappingProxyType({k: deep_freeze(v) for k, v in value.items()})
    if isinstance(value, (list, tuple)):
        return tuple(deep_freeze(item) for item in value)
    if isinstance(value, (set, frozenset)):
        return frozenset(deep_freeze(item) for item in value)
    return value


def merge_dicts_with(
    mappings: Iterable[Mapping[K, V]],
    resolver: Callable[[V, V], V],
) -> dict[K, V]:
    """Merge ``mappings`` left-to-right, combining colliding values with ``resolver``.

    Example:
        >>> merge_dicts_with([{"a": 1, "b": 2}, {"b": 3, "c": 4}], lambda x, y: x + y)
        {'a': 1, 'b': 5, 'c': 4}
    """
    result: dict[K, V] = {}
    for mapping in mappings:
        for key, value in mapping.items():
            if key in result:
                result[key] = resolver(result[key], value)
            else:
                result[key] = value
    return result


def invert_multi_dict(mapping: Mapping[K, VHash]) -> dict[VHash, list[K]]:
    """Invert ``mapping`` into ``{value: [keys...]}``, preserving insertion order.

    Example:
        >>> invert_multi_dict({"a": 1, "b": 2, "c": 1})
        {1: ['a', 'c'], 2: ['b']}
    """
    inverted: dict[VHash, list[K]] = {}
    for key, value in mapping.items():
        inverted.setdefault(value, []).append(key)
    return inverted


def select_by_prefix(
    mapping: Mapping[str, V],
    prefix: str,
    *,
    strip_prefix: bool = False,
) -> dict[str, V]:
    """Return a dict of entries whose keys start with ``prefix``.

    Raises:
        ValueError: If ``prefix`` is empty.

    Example:
        >>> select_by_prefix({"db_host": "localhost", "api_port": 80}, "db_", strip_prefix=True)
        {'host': 'localhost'}
    """
    if not prefix:
        raise ValueError("prefix must not be empty")
    offset = len(prefix) if strip_prefix else 0
    return {key[offset:]: value for key, value in mapping.items() if key.startswith(prefix)}


def partition_dict(
    mapping: Mapping[K, V],
    predicate: Callable[[K, V], bool],
) -> tuple[dict[K, V], dict[K, V]]:
    """Split ``mapping`` into ``(matching, non_matching)`` dicts using ``predicate(key, value)``.

    Example:
        >>> partition_dict({"a": 1, "b": 10, "c": 2}, lambda _k, v: v >= 5)
        ({'b': 10}, {'a': 1, 'c': 2})
    """
    truthy: dict[K, V] = {}
    falsy: dict[K, V] = {}
    for key, value in mapping.items():
        if predicate(key, value):
            truthy[key] = value
        else:
            falsy[key] = value
    return truthy, falsy


def rename_dict_keys(
    mapping: Mapping[K, V],
    key_map: Mapping[K, K2],
) -> dict[K | K2, V]:
    """Return a copy of ``mapping`` with keys translated via ``key_map``.

    Raises:
        ValueError: If renaming causes a key collision.

    Example:
        >>> rename_dict_keys({"old": 1, "keep": 2}, {"old": "new"})
        {'new': 1, 'keep': 2}
    """
    result: dict[K | K2, V] = {}
    for key, value in mapping.items():
        new_key: K | K2 = key_map.get(key, key)
        if new_key in result:
            raise ValueError(f"Key collision after renaming {key!r} -> {new_key!r}")
        result[new_key] = value
    return result


def pop_keys(mapping: dict[K, V], keys: Iterable[K]) -> dict[K, V]:
    """Remove any present ``keys`` from ``mapping`` in-place and return them as a dict.

    Example:
        >>> d = {"a": 1, "b": 2, "c": 3}
        >>> pop_keys(d, ["a", "c", "missing"])
        {'a': 1, 'c': 3}
    """
    popped: dict[K, V] = {}
    for key in keys:
        if key in mapping:
            popped[key] = mapping.pop(key)
    return popped


def dict_subset(subset: Mapping[Any, Any], superset: Mapping[Any, Any]) -> bool:
    """Return ``True`` if every key-value pair in ``subset`` matches ``superset``."""
    return all(key in superset and superset[key] == val for key, val in subset.items())


def compact_dict(mapping: Mapping[K, Any]) -> dict[K, Any]:
    """Return a copy of ``mapping`` with falsy values removed."""
    return {key: value for key, value in mapping.items() if value}


def get_first_present(
    mapping: Mapping[K, V],
    keys: Iterable[K],
    *,
    default: V | None = None,
) -> V | None:
    """Return the value for the first key in ``keys`` found in ``mapping``, or ``default``."""
    for key in keys:
        if key in mapping:
            return mapping[key]
    return default


def count_value_types(mapping: Mapping[Any, Any]) -> dict[str, int]:
    """Count values in ``mapping`` grouped by their type name."""
    counts: dict[str, int] = {}
    for value in mapping.values():
        tname = type(value).__name__
        counts[tname] = counts.get(tname, 0) + 1
    return counts


def update_if_present(
    mapping: Mapping[K, V],
    updates: Mapping[K, V],
) -> dict[K, V]:
    """Return a copy of ``mapping`` updating only keys that already exist in ``mapping``."""
    return {key: updates.get(key, val) for key, val in mapping.items()}


def swap_dict_keys(mapping: Mapping[K, V], a: K, b: K) -> dict[K, V]:
    """Return a copy of ``mapping`` with the values at keys ``a`` and ``b`` swapped.

    Raises:
        KeyError: If either ``a`` or ``b`` is not in ``mapping``.
    """
    if a not in mapping or b not in mapping:
        raise KeyError(a if a not in mapping else b)
    result = dict(mapping)
    result[a], result[b] = result[b], result[a]
    return result


def filter_keys(mapping: Mapping[K, V], predicate: Callable[[K], bool]) -> dict[K, V]:
    """Return a copy of ``mapping`` keeping entries whose keys satisfy ``predicate``."""
    return {k: v for k, v in mapping.items() if predicate(k)}


def filter_values(mapping: Mapping[K, V], predicate: Callable[[V], bool]) -> dict[K, V]:
    """Return a copy of ``mapping`` keeping entries whose values satisfy ``predicate``."""
    return {k: v for k, v in mapping.items() if predicate(v)}


def flatten_keys_list(mapping: Mapping[str, Any], *, sep: str = ".") -> list[str]:
    """Return sorted dotted leaf key paths from nested ``mapping``."""
    return sorted(flatten_dict(mapping, sep=sep).keys())


def keys_sorted_by_value(
    mapping: Mapping[K, Any],
    *,
    reverse: bool = False,
) -> list[K]:
    """Return keys from ``mapping`` sorted by their corresponding values."""
    return [k for k, _ in sorted(mapping.items(), key=lambda pair: pair[1], reverse=reverse)]


def get_nested_or(
    mapping: Mapping[str, Any],
    path: str,
    default: Any = None,
    *,
    sep: str = ".",
) -> Any:
    """Safely look up dotted ``path`` in ``mapping``, returning ``default`` if missing."""
    return deep_get(mapping, path, default=default, sep=sep)


def has_all_keys(mapping: Mapping[K, Any], keys: Iterable[K]) -> bool:
    """Return ``True`` if every key in ``keys`` is present in ``mapping``."""
    return all(key in mapping for key in keys)


def has_any_key(mapping: Mapping[K, Any], keys: Iterable[K]) -> bool:
    """Return ``True`` if at least one key in ``keys`` is present in ``mapping``."""
    return any(key in mapping for key in keys)


def merge_all_shallow(mappings: Iterable[Mapping[K, V]]) -> dict[K, V]:
    """Shallow-merge ``mappings`` left-to-right, with later keys overwriting earlier ones."""
    out: dict[K, V] = {}
    for mapping in mappings:
        out.update(mapping)
    return out


def values_sorted_by_key(mapping: Mapping[Any, V], *, reverse: bool = False) -> list[V]:
    """Return values from ``mapping`` ordered by their keys."""
    return [mapping[k] for k in sorted(mapping.keys(), reverse=reverse)]


def dict_difference(left: Mapping[K, V], right: Mapping[K, Any]) -> dict[K, V]:
    """Return entries from ``left`` whose keys are not present in ``right``."""
    return {k: v for k, v in left.items() if k not in right}


def dict_intersection(left: Mapping[K, V], right: Mapping[K, Any]) -> dict[K, V]:
    """Return entries from ``left`` whose keys are also present in ``right``."""
    return {k: v for k, v in left.items() if k in right}


def dict_has_only_keys(mapping: Mapping[Any, Any], allowed: Iterable[Any]) -> bool:
    """Return ``True`` if every key in ``mapping`` is contained in ``allowed``."""
    allowed_set = set(allowed)
    return all(key in allowed_set for key in mapping)


def deep_has_all(
    mapping: Mapping[str, Any],
    paths: Iterable[str],
    *,
    sep: str = ".",
) -> bool:
    """Return ``True`` if every dotted path in ``paths`` exists in ``mapping``."""
    return all(has_path(mapping, path, sep=sep) for path in paths)


def deep_count_leaves(mapping: Mapping[str, Any]) -> int:
    """Count all non-mapping leaf values recursively in ``mapping``."""
    total = 0
    for value in mapping.values():
        if isinstance(value, Mapping):
            total += deep_count_leaves(value)
        else:
            total += 1
    return total


def deep_count_keys(mapping: Mapping[str, Any]) -> int:
    """Count all keys recursively across ``mapping`` and any nested mappings."""
    total = 0
    for value in mapping.values():
        total += 1
        if isinstance(value, Mapping):
            total += deep_count_keys(value)
    return total


def deep_has_any(
    mapping: Mapping[str, Any],
    paths: Iterable[str],
    *,
    sep: str = ".",
) -> bool:
    """Return ``True`` if at least one dotted path in ``paths`` exists in ``mapping``."""
    return any(has_path(mapping, path, sep=sep) for path in paths)


def invert_dict_sets(mapping: Mapping[K, VHash]) -> dict[VHash, set[K]]:
    """Invert ``mapping`` into ``{value: {keys...}}``."""
    inverted: dict[VHash, set[K]] = {}
    for key, value in mapping.items():
        inverted.setdefault(value, set()).add(key)
    return inverted


def deep_get_many(
    mapping: Mapping[str, Any],
    paths: Iterable[str],
    *,
    default: Any = None,
    sep: str = ".",
) -> dict[str, Any]:
    """Extract a dict mapping each dotted path in ``paths`` to its value or ``default``."""
    return {path: deep_get(mapping, path, default=default, sep=sep) for path in paths}


def deep_set_default(
    mapping: Mapping[str, Any],
    path: str | Sequence[str],
    default: Any,
    *,
    sep: str = ".",
) -> dict[str, Any]:
    """Return a copy of ``mapping`` setting ``path`` to ``default`` only if missing."""
    if has_path(mapping, path, sep=sep):
        return dict(mapping)
    return deep_set(mapping, path, default, sep=sep)


def merge_prefer_left(left: Mapping[K, V], right: Mapping[K, V]) -> dict[K, V]:
    """Shallow-merge ``left`` and ``right``, keeping ``left``'s value on key collisions."""
    return {**right, **left}


def pop_many(mapping: dict[K, V], keys: Iterable[K]) -> dict[K, V]:
    """Remove and return a dict of *keys* present in *mapping*."""
    removed: dict[K, V] = {}
    for key in keys:
        if key in mapping:
            removed[key] = mapping.pop(key)
    return removed


def invert_unique(mapping: Mapping[K, V]) -> dict[V, K]:
    """Invert *mapping*, raising ValueError if duplicate values exist."""
    result: dict[V, K] = {}
    for key, val in mapping.items():
        if val in result:
            raise ValueError(f"Duplicate value: {val!r}")
        result[val] = key
    return result


def filter_by_keys(mapping: Mapping[K, V], predicate: Callable[[K], bool]) -> dict[K, V]:
    """Return a new dict containing entries whose keys satisfy *predicate*."""
    return {k: v for k, v in mapping.items() if predicate(k)}


def filter_by_values(mapping: Mapping[K, V], predicate: Callable[[V], bool]) -> dict[K, V]:
    """Return a new dict containing entries whose values satisfy *predicate*."""
    return {k: v for k, v in mapping.items() if predicate(v)}


def pick_keys(mapping: Mapping[K, V], keys: Iterable[K]) -> dict[K, V]:
    """Return a new dict containing only the entries whose keys appear in ``keys``."""
    allowed = set(keys)
    return {k: v for k, v in mapping.items() if k in allowed}


def omit_keys(mapping: Mapping[K, V], keys: Iterable[K]) -> dict[K, V]:
    """Return a new dict excluding any entries whose keys appear in ``keys``."""
    blocked = set(keys)
    return {k: v for k, v in mapping.items() if k not in blocked}
