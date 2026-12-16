"""List and collection manipulation utilities."""

from __future__ import annotations

from collections import Counter, deque
from collections.abc import Callable, Hashable, Iterable, Mapping, Sequence
from operator import itemgetter
from typing import Any, TypeVar

T = TypeVar("T")
K = TypeVar("K", bound=Hashable)
V = TypeVar("V")


def chunk(items: Iterable[T], size: int) -> list[list[T]]:
    """Split ``items`` into consecutive lists of up to ``size`` elements.

    Raises:
        ValueError: If ``size <= 0``.

    Example:
        >>> chunk([1, 2, 3, 4, 5], 2)
        [[1, 2], [3, 4], [5]]
    """
    if size <= 0:
        raise ValueError("size must be a positive integer")
    result: list[list[T]] = []
    current: list[T] = []
    for item in items:
        current.append(item)
        if len(current) == size:
            result.append(current)
            current = []
    if current:
        result.append(current)
    return result


def unique_ordered(
    items: Iterable[T],
    *,
    key: Callable[[T], Hashable] | None = None,
) -> list[T]:
    """Deduplicate ``items`` while preserving first-seen order.

    Example:
        >>> unique_ordered(["a", "b", "a", "c", "b"])
        ['a', 'b', 'c']
    """
    seen: set[Hashable] = set()
    result: list[T] = []
    for item in items:
        marker: Hashable = key(item) if key is not None else item
        if marker not in seen:
            seen.add(marker)
            result.append(item)
    return result


def flatten(items: Iterable[Any], *, depth: int | None = None) -> list[Any]:
    """Flatten nested iterables up to ``depth`` levels (strings/bytes are treated as atoms).

    Args:
        items: Nested iterable to flatten.
        depth: Maximum depth to flatten. ``None`` flattens arbitrarily deep.

    Raises:
        ValueError: If ``depth`` is negative.

    Example:
        >>> flatten([1, [2, [3, 4]], 5])
        [1, 2, 3, 4, 5]
    """
    if depth is not None and depth < 0:
        raise ValueError("depth must be non-negative")

    result: list[Any] = []
    stack: list[tuple[Any, int | None]] = [(iter(items), depth)]
    while stack:
        iterator, remaining = stack[-1]
        try:
            element = next(iterator)
        except StopIteration:
            stack.pop()
            continue

        is_nested = (
            isinstance(element, Iterable)
            and not isinstance(element, (str, bytes, bytearray))
        )
        if is_nested and (remaining is None or remaining > 0):
            next_depth = None if remaining is None else remaining - 1
            stack.append((iter(element), next_depth))
        else:
            result.append(element)

    return result


def group_by(items: Iterable[T], key: Callable[[T], K]) -> dict[K, list[T]]:
    """Group elements of ``items`` into a dictionary keyed by ``key(item)``.

    Example:
        >>> group_by(["apple", "apricot", "banana"], lambda s: s[0])
        {'a': ['apple', 'apricot'], 'b': ['banana']}
    """
    groups: dict[K, list[T]] = {}
    for item in items:
        group_key = key(item)
        groups.setdefault(group_key, []).append(item)
    return groups


def partition(
    items: Iterable[T],
    predicate: Callable[[T], bool],
) -> tuple[list[T], list[T]]:
    """Split ``items`` into ``(matching, non_matching)`` based on ``predicate``.

    Example:
        >>> partition([1, 2, 3, 4], lambda x: x % 2 == 0)
        ([2, 4], [1, 3])
    """
    truthy: list[T] = []
    falsy: list[T] = []
    for item in items:
        if predicate(item):
            truthy.append(item)
        else:
            falsy.append(item)
    return truthy, falsy


def sliding_window(items: Iterable[T], size: int) -> list[tuple[T, ...]]:
    """Generate overlapping fixed-size tuples across ``items``.

    Raises:
        ValueError: If ``size <= 0``.

    Example:
        >>> sliding_window([1, 2, 3, 4], 3)
        [(1, 2, 3), (2, 3, 4)]
    """
    if size <= 0:
        raise ValueError("size must be a positive integer")
    window: deque[T] = deque(maxlen=size)
    result: list[tuple[T, ...]] = []
    for item in items:
        window.append(item)
        if len(window) == size:
            result.append(tuple(window))
    return result


def frequency_map(items: Iterable[K]) -> dict[K, int]:
    """Count occurrences of each hashable item in ``items`` preserving first-seen key order.

    Example:
        >>> frequency_map(["a", "b", "a", "c", "a"])
        {'a': 3, 'b': 1, 'c': 1}
    """
    counts: dict[K, int] = {}
    for item in items:
        counts[item] = counts.get(item, 0) + 1
    return counts


def most_common(items: Iterable[K], n: int | None = None) -> list[tuple[K, int]]:
    """Return the ``n`` most frequent items as ``(item, count)`` tuples in descending order.

    Raises:
        ValueError: If ``n`` is negative.

    Example:
        >>> most_common(["x", "y", "x", "z", "x", "y"], 2)
        [('x', 3), ('y', 2)]
    """
    if n is not None and n < 0:
        raise ValueError("n must be non-negative")
    return Counter(items).most_common(n)


def transpose_matrix(rows: Sequence[Sequence[T]]) -> list[list[T]]:
    """Transpose a rectangular 2D sequence of rows into columns.

    Raises:
        ValueError: If rows have uneven lengths.

    Example:
        >>> transpose_matrix([[1, 2, 3], [4, 5, 6]])
        [[1, 4], [2, 5], [3, 6]]
    """
    if not rows:
        return []
    width = len(rows[0])
    if any(len(row) != width for row in rows[1:]):
        raise ValueError("All rows must have the same length to transpose")
    return [[row[col_idx] for row in rows] for col_idx in range(width)]


def zip_dict(keys: Iterable[K], values: Iterable[V], *, strict: bool = True) -> dict[K, V]:
    """Build a dictionary by pairing ``keys`` with ``values``.

    Args:
        keys: Iterable of dictionary keys.
        values: Iterable of corresponding values.
        strict: If ``True`` (default), raise ``ValueError`` when lengths differ.

    Example:
        >>> zip_dict(["a", "b"], [1, 2])
        {'a': 1, 'b': 2}
    """
    return dict(zip(keys, values, strict=strict))


def index_where(items: Iterable[T], predicate: Callable[[T], bool]) -> int:
    """Return the 0-based index of the first item satisfying ``predicate``, or ``-1``.

    Example:
        >>> index_where([10, 25, 30], lambda x: x > 20)
        1
    """
    for idx, item in enumerate(items):
        if predicate(item):
            return idx
    return -1


def symmetric_diff(left: Iterable[K], right: Iterable[K]) -> list[K]:
    """Return unique elements present in either ``left`` or ``right`` but not both.

    Preserves first-seen order (``left`` items followed by ``right`` items).

    Example:
        >>> symmetric_diff([1, 2, 3], [3, 4, 5])
        [1, 2, 4, 5]
    """
    left_list = list(left)
    right_list = list(right)
    left_set = set(left_list)
    right_set = set(right_list)
    combined = [x for x in left_list if x not in right_set] + [
        y for y in right_list if y not in left_set
    ]
    return unique_ordered(combined)


def find_duplicates(
    items: Iterable[T],
    *,
    key: Callable[[T], Hashable] | None = None,
) -> list[T]:
    """Return the first repeated element for each duplicated item/key in order.

    Example:
        >>> find_duplicates([1, 2, 1, 3, 2, 1])
        [1, 2]
    """
    seen: set[Hashable] = set()
    reported: set[Hashable] = set()
    dups: list[T] = []
    for item in items:
        marker: Hashable = key(item) if key is not None else item
        if marker in seen:
            if marker not in reported:
                reported.add(marker)
                dups.append(item)
        else:
            seen.add(marker)
    return dups


def count_by(items: Iterable[T], key: Callable[[T], K]) -> dict[K, int]:
    """Count items grouped by ``key(item)`` preserving first-seen key order.

    Example:
        >>> count_by(["ant", "ape", "bat"], lambda s: s[0])
        {'a': 2, 'b': 1}
    """
    counts: dict[K, int] = {}
    for item in items:
        bucket = key(item)
        counts[bucket] = counts.get(bucket, 0) + 1
    return counts


def compact_truthy(
    items: Iterable[T | None],
    *,
    none_only: bool = False,
) -> list[T]:
    """Filter out falsy values (or only ``None`` when ``none_only=True``).

    Example:
        >>> compact_truthy([0, 1, None, "", "ok", False])
        [1, 'ok']
    """
    if none_only:
        return [item for item in items if item is not None]
    return [item for item in items if item]


def pluck_field(
    records: Iterable[Mapping[str, Any]],
    field: str,
    *,
    default: Any = None,
    skip_missing: bool = False,
) -> list[Any]:
    """Extract ``field`` from each mapping in ``records``."""
    if skip_missing:
        return [rec[field] for rec in records if field in rec]
    return [rec.get(field, default) for rec in records]


def sort_by_keys(
    records: Iterable[Mapping[str, Any]],
    keys: Sequence[str | tuple[str, bool]],
) -> list[dict[str, Any]]:
    """Stably sort mappings by multiple ``keys`` (field name or ``(field, descending)``).

    Example:
        >>> rows = [{"g": "b", "n": 1}, {"g": "a", "n": 2}, {"g": "a", "n": 10}]
        >>> sort_by_keys(rows, ["g", ("n", True)])
        [{'g': 'a', 'n': 10}, {'g': 'a', 'n': 2}, {'g': 'b', 'n': 1}]
    """
    result = [dict(r) for r in records]
    for spec in reversed(keys):
        field, reverse = (spec, False) if isinstance(spec, str) else spec
        result.sort(key=itemgetter(field), reverse=reverse)
    return result


def rotate_list(items: Sequence[T], steps: int = 1) -> list[T]:
    """Return a copy of ``items`` rotated by ``steps`` (right if positive, left if negative).

    Example:
        >>> rotate_list([1, 2, 3, 4], 1)
        [4, 1, 2, 3]
    """
    n = len(items)
    if n == 0:
        return []
    shift = steps % n
    if shift == 0:
        return list(items)
    return [*items[-shift:], *items[:-shift]]


def move_item(items: Sequence[T], src_index: int, dst_index: int) -> list[T]:
    """Return a copy of ``items`` with the item at ``src_index`` moved to ``dst_index``.

    Supports negative indices matching Python sequences.

    Raises:
        IndexError: If ``src_index`` or ``dst_index`` is out of bounds.

    Example:
        >>> move_item(["a", "b", "c", "d"], 0, 2)
        ['b', 'c', 'a', 'd']
    """
    n = len(items)
    if not (-n <= src_index < n):
        raise IndexError(f"src_index {src_index} out of range for length {n}")
    if not (-n <= dst_index < n):
        raise IndexError(f"dst_index {dst_index} out of range for length {n}")
    src = src_index % n
    dst = dst_index % n
    result = list(items)
    item = result.pop(src)
    result.insert(dst, item)
    return result


def min_max_by(
    items: Iterable[T],
    key: Callable[[T], Any] | None = None,
) -> tuple[T, T]:
    """Return ``(minimum, maximum)`` from ``items`` in a single pass.

    When multiple items share an extreme key value, the earliest seen is returned.

    Raises:
        ValueError: If ``items`` is empty.

    Example:
        >>> min_max_by(["pear", "fig", "banana"], key=len)
        ('fig', 'banana')
    """
    iterator = iter(items)
    try:
        first_item = next(iterator)
    except StopIteration as exc:
        raise ValueError("min_max_by() arg is an empty iterable") from exc

    min_item = max_item = first_item
    min_key: Any = key(first_item) if key is not None else first_item
    max_key: Any = min_key
    for item in iterator:
        curr_key: Any = key(item) if key is not None else item
        if curr_key < min_key:
            min_key = curr_key
            min_item = item
        if curr_key > max_key:
            max_key = curr_key
            max_item = item
    return min_item, max_item


def intersperse(items: Iterable[T], separator: V) -> list[T | V]:
    """Insert ``separator`` between adjacent elements of ``items``.

    Example:
        >>> intersperse([1, 2, 3], 0)
        [1, 0, 2, 0, 3]
    """
    result: list[T | V] = []
    for idx, item in enumerate(items):
        if idx > 0:
            result.append(separator)
        result.append(item)
    return result


def take_every(items: Iterable[T], step: int, *, offset: int = 0) -> list[T]:
    """Return every ``step``-th element from ``items`` starting at index ``offset``.

    Raises:
        ValueError: If ``step < 1`` or ``offset < 0``.

    Example:
        >>> take_every([10, 20, 30, 40, 50], 2, offset=1)
        [20, 40]
    """
    if step < 1:
        raise ValueError(f"step must be at least 1, got {step}")
    if offset < 0:
        raise ValueError(f"offset must be non-negative, got {offset}")
    return [item for idx, item in enumerate(items) if idx >= offset and (idx - offset) % step == 0]


def split_at_indices(items: Sequence[T], indices: Iterable[int]) -> list[list[T]]:
    """Split ``items`` into slices at the sorted 0-based ``indices``.

    Raises:
        ValueError: If any index is negative.

    Example:
        >>> split_at_indices([1, 2, 3, 4, 5], [2, 4])
        [[1, 2], [3, 4], [5]]
    """
    cuts: list[int] = []
    for idx in indices:
        if idx < 0:
            raise ValueError(f"Split index must be non-negative, got {idx}")
        cuts.append(min(idx, len(items)))
    result: list[list[T]] = []
    prev = 0
    for cut in sorted(set(cuts)):
        result.append(list(items[prev:cut]))
        prev = cut
    result.append(list(items[prev:]))
    return result


def is_sorted(
    items: Iterable[Any],
    *,
    reverse: bool = False,
    strict: bool = False,
) -> bool:
    """Return ``True`` if ``items`` are sorted (optionally descending or strictly).

    Example:
        >>> is_sorted([1, 2, 2, 3]), is_sorted([1, 2, 2, 3], strict=True)
        (True, False)
    """
    iterator = iter(items)
    try:
        prev = next(iterator)
    except StopIteration:
        return True
    for curr in iterator:
        if reverse:
            bad = curr >= prev if strict else curr > prev
        else:
            bad = curr <= prev if strict else curr < prev
        if bad:
            return False
        prev = curr
    return True


def all_equal(items: Iterable[Any]) -> bool:
    """Return ``True`` if all elements in ``items`` are equal (or ``items`` is empty)."""
    iterator = iter(items)
    try:
        first = next(iterator)
    except StopIteration:
        return True
    return all(item == first for item in iterator)


def all_unique(items: Iterable[Hashable]) -> bool:
    """Return ``True`` if all elements in ``items`` are distinct."""
    seen: set[Hashable] = set()
    for item in items:
        if item in seen:
            return False
        seen.add(item)
    return True


def swap_elements(items: Sequence[T], i: int, j: int) -> list[T]:
    """Return a copy of ``items`` with elements at ``i`` and ``j`` swapped.

    Raises:
        IndexError: If ``i`` or ``j`` is out of bounds.
    """
    n = len(items)
    if not (-n <= i < n):
        raise IndexError(f"Index i={i} out of range for length {n}")
    if not (-n <= j < n):
        raise IndexError(f"Index j={j} out of range for length {n}")
    result = list(items)
    result[i], result[j] = result[j], result[i]
    return result


def find_last_index(items: Sequence[T], predicate: Callable[[T], bool]) -> int:
    """Return the last 0-based index in ``items`` satisfying ``predicate``, or ``-1``.

    Example:
        >>> find_last_index([1, 4, 2, 4, 3], lambda x: x == 4)
        3
    """
    for idx in range(len(items) - 1, -1, -1):
        if predicate(items[idx]):
            return idx
    return -1


def argmax(items: Sequence[Any]) -> int:
    """Return the index of the maximum element in non-empty ``items``.

    Raises:
        ValueError: If ``items`` is empty.
    """
    if not items:
        raise ValueError("argmax() arg is an empty sequence")
    return max(range(len(items)), key=items.__getitem__)


def argmin(items: Sequence[Any]) -> int:
    """Return the index of the minimum element in non-empty ``items``.

    Raises:
        ValueError: If ``items`` is empty.
    """
    if not items:
        raise ValueError("argmin() arg is an empty sequence")
    return min(range(len(items)), key=items.__getitem__)


def frequencies_percent(items: Iterable[K]) -> dict[K, float]:
    """Return percentage share (0..100) for each distinct item in ``items``."""
    counts = Counter(items)
    total = sum(counts.values())
    if total == 0:
        return {}
    return {key: (count / total) * 100.0 for key, count in counts.items()}


def circular_pairs(items: Sequence[T]) -> list[tuple[T, T]]:
    """Return consecutive pairs ``(items[i], items[(i + 1) % n])`` wrapping around."""
    n = len(items)
    if n == 0:
        return []
    return [(items[i], items[(i + 1) % n]) for i in range(n)]


def count_truthy(items: Iterable[Any]) -> int:
    """Count elements in ``items`` that evaluate to ``True``."""
    return sum(1 for item in items if item)


def count_falsy(items: Iterable[Any]) -> int:
    """Count elements in ``items`` that evaluate to ``False``."""
    return sum(1 for item in items if not item)


def remove_at_indices(items: Sequence[T], indices: Iterable[int]) -> list[T]:
    """Return a copy of ``items`` with elements at 0-based ``indices`` removed."""
    n = len(items)
    drop = {idx if idx >= 0 else n + idx for idx in indices}
    return [item for idx, item in enumerate(items) if idx not in drop]


def take_while_inclusive(items: Iterable[T], predicate: Callable[[T], bool]) -> list[T]:
    """Collect items while ``predicate(item)`` holds, including the first failing item."""
    result: list[T] = []
    for item in items:
        result.append(item)
        if not predicate(item):
            break
    return result


def has_duplicates(items: Iterable[Hashable]) -> bool:
    """Return ``True`` if ``items`` contains any repeated element."""
    return not all_unique(items)


def head(items: Iterable[T], n: int = 1) -> list[T]:
    """Return the first ``n`` elements of ``items``.

    Raises:
        ValueError: If ``n < 0``.
    """
    if n < 0:
        raise ValueError("n must be non-negative")
    out: list[T] = []
    for idx, item in enumerate(items):
        if idx >= n:
            break
        out.append(item)
    return out


def tail(items: Sequence[T], n: int = 1) -> list[T]:
    """Return the last ``n`` elements of ``items``.

    Raises:
        ValueError: If ``n < 0``.
    """
    if n < 0:
        raise ValueError("n must be non-negative")
    if n == 0:
        return []
    return list(items[-n:])


def replace_where(
    items: Iterable[T],
    predicate: Callable[[T], bool],
    replacement: T,
) -> list[T]:
    """Return a list replacing every item matching ``predicate`` with ``replacement``."""
    return [replacement if predicate(item) else item for item in items]


def zip_strict(left: Iterable[T], right: Iterable[V]) -> list[tuple[T, V]]:
    """Zip ``left`` and ``right`` into pairs, raising ``ValueError`` on length mismatch."""
    return list(zip(left, right, strict=True))


def drop_while_inclusive(items: Iterable[T], predicate: Callable[[T], bool]) -> list[T]:
    """Drop items while ``predicate(item)`` holds and also drop the first failing item."""
    iterator = iter(items)
    for item in iterator:
        if not predicate(item):
            return list(iterator)
    return []


def group_consecutive(
    items: Iterable[T],
    *,
    key: Callable[[T], Any] | None = None,
) -> list[list[T]]:
    """Group consecutive elements of ``items`` that share the same key."""
    groups: list[list[T]] = []
    prev_key: Any = object()
    for item in items:
        curr_key: Any = key(item) if key is not None else item
        if not groups or curr_key != prev_key:
            groups.append([item])
            prev_key = curr_key
        else:
            groups[-1].append(item)
    return groups


def dedupe_adjacent(items: Iterable[T]) -> list[T]:
    """Collapse consecutive equal elements in ``items`` into a single element."""
    result: list[T] = []
    for item in items:
        if not result or result[-1] != item:
            result.append(item)
    return result


def count_occurrences(items: Iterable[T], target: T) -> int:
    """Count how many elements in ``items`` equal ``target`` (works on unhashable items)."""
    return sum(1 for item in items if item == target)


def pad_list(
    items: Sequence[T],
    length: int,
    *,
    fillvalue: V | None = None,
) -> list[T | V | None]:
    """Return a copy of ``items`` padded with ``fillvalue`` to at least ``length``.

    Raises:
        ValueError: If ``length < 0``.
    """
    if length < 0:
        raise ValueError("length must be non-negative")
    out: list[T | V | None] = list(items)
    if len(out) < length:
        out.extend([fillvalue] * (length - len(out)))
    return out


def first_or_default(items: Iterable[T], default: V | None = None) -> T | V | None:
    """Return the first element of ``items``, or ``default`` if ``items`` is empty."""
    return next(iter(items), default)


def last_or_default(items: Sequence[T], default: V | None = None) -> T | V | None:
    """Return the last element of ``items``, or ``default`` if ``items`` is empty."""
    return items[-1] if items else default


def is_subset_list(subset: Iterable[K], superset: Iterable[K]) -> bool:
    """Return ``True`` if every unique element in ``subset`` appears in ``superset``."""
    return set(subset).issubset(superset)


def rotate_left(items: Sequence[T], steps: int = 1) -> list[T]:
    """Return a copy of ``items`` rotated left by ``steps`` positions."""
    return rotate_list(items, -steps)


def last_index_of(items: Sequence[T], target: T) -> int:
    """Return the last 0-based index of ``target`` in ``items``, or ``-1`` if absent."""
    for idx in range(len(items) - 1, -1, -1):
        if items[idx] == target:
            return idx
    return -1


def count_unique(items: Iterable[K]) -> int:
    """Return the number of distinct hashable elements in ``items``."""
    return len(set(items))


def all_truthy(items: Iterable[Any]) -> bool:
    """Return ``True`` if every item in ``items`` is truthy (or ``items`` is empty)."""
    return all(items)


def any_truthy(items: Iterable[Any]) -> bool:
    """Return ``True`` if at least one item in ``items`` is truthy."""
    return any(items)


def slice_window(items: Sequence[T], start: int, count: int) -> list[T]:
    """Return up to ``count`` elements from ``items`` starting at index ``start``.

    Raises:
        ValueError: If ``start < 0`` or ``count < 0``.
    """
    if start < 0 or count < 0:
        raise ValueError("start and count must be non-negative")
    return list(items[start : start + count])


def filter_not_none(items: Iterable[T | None]) -> list[T]:
    """Return a list of all elements in ``items`` that are not ``None``."""
    return [item for item in items if item is not None]


def count_none(items: Iterable[Any]) -> int:
    """Count how many elements in ``items`` are ``None``."""
    return sum(1 for item in items if item is None)


def second(items: Iterable[T], *, default: T | None = None) -> T | None:
    """Return the second element of ``items``, or ``default`` if fewer than 2 items."""
    iterator = iter(items)
    next(iterator, None)
    return next(iterator, default)


def all_same_type(items: Iterable[Any]) -> bool:
    """Return ``True`` if all elements in ``items`` have the exact same ``type``."""
    iterator = iter(items)
    try:
        first_type = type(next(iterator))
    except StopIteration:
        return True
    return all(type(item) is first_type for item in iterator)


def chunk_by_size_bytes(
    items: Iterable[str],
    max_bytes: int,
    *,
    encoding: str = "utf-8",
) -> list[list[str]]:
    """Group strings into batches whose total encoded byte length is ``<= max_bytes``.

    Raises:
        ValueError: If ``max_bytes <= 0`` or a single item exceeds ``max_bytes``.
    """
    if max_bytes <= 0:
        raise ValueError("max_bytes must be positive")
    batches: list[list[str]] = []
    current: list[str] = []
    current_bytes = 0
    for item in items:
        size = len(item.encode(encoding))
        if size > max_bytes:
            raise ValueError(f"Item byte size {size} exceeds max_bytes={max_bytes}")
        if current and current_bytes + size > max_bytes:
            batches.append(current)
            current = [item]
            current_bytes = size
        else:
            current.append(item)
            current_bytes += size
    if current:
        batches.append(current)
    return batches


def frequencies_top_n(items: Iterable[K], n: int) -> list[tuple[K, int]]:
    """Return the ``n`` most frequent items as ``(item, count)`` pairs.

    Raises:
        ValueError: If ``n < 0``.
    """
    if n < 0:
        raise ValueError("n must be non-negative")
    if n == 0:
        return []
    return Counter(items).most_common(n)


def is_disjoint_lists(a: Iterable[K], b: Iterable[K]) -> bool:
    """Return ``True`` if ``a`` and ``b`` share no common elements."""
    return set(a).isdisjoint(b)


def symmetric_diff_count(a: Iterable[K], b: Iterable[K]) -> int:
    """Return the number of unique elements present in either ``a`` or ``b`` but not both."""
    return len(set(a) ^ set(b))


def count_matching(items: Iterable[T], predicate: Callable[[T], bool]) -> int:
    """Count elements in ``items`` for which ``predicate(item)`` is true."""
    return sum(1 for item in items if predicate(item))


def any_matching(items: Iterable[T], predicate: Callable[[T], bool]) -> bool:
    """Return ``True`` if at least one element in ``items`` satisfies ``predicate``."""
    return any(predicate(item) for item in items)


def all_matching(items: Iterable[T], predicate: Callable[[T], bool]) -> bool:
    """Return ``True`` if every element in ``items`` satisfies ``predicate``."""
    return all(predicate(item) for item in items)


def none_matching(items: Iterable[T], predicate: Callable[[T], bool]) -> bool:
    """Return ``True`` if no element in ``items`` satisfies ``predicate``."""
    return not any(predicate(item) for item in items)


def first_index_of(items: Sequence[T], target: T) -> int:
    """Return the first 0-based index of ``target`` in ``items``, or ``-1`` if absent."""
    for idx, item in enumerate(items):
        if item == target:
            return idx
    return -1


def count_distinct_by(items: Iterable[T], key: Callable[[T], Hashable]) -> int:
    """Count distinct elements in ``items`` using projection ``key``."""
    return len({key(item) for item in items})


def last_where(
    items: Sequence[T],
    predicate: Callable[[T], bool],
    *,
    default: T | None = None,
) -> T | None:
    """Return the last element in ``items`` matching ``predicate``, or ``default``."""
    for idx in range(len(items) - 1, -1, -1):
        if predicate(items[idx]):
            return items[idx]
    return default


def is_strict_subset_list(subset: Iterable[K], superset: Iterable[K]) -> bool:
    """Return ``True`` if unique elements of ``subset`` form a strict subset of ``superset``."""
    return set(subset) < set(superset)


def is_superset_list(superset: Iterable[K], subset: Iterable[K]) -> bool:
    """Return ``True`` if ``superset`` contains every unique element of ``subset``."""
    return set(superset).issuperset(subset)


def count_greater_than(items: Iterable[float], threshold: float) -> int:
    """Count numeric elements in ``items`` strictly greater than ``threshold``."""
    return sum(1 for item in items if item > threshold)


def all_indices_where(items: Sequence[T], predicate: Callable[[T], bool]) -> list[int]:
    """Return all 0-based indices in *items* where *predicate* holds."""
    return [idx for idx, item in enumerate(items) if predicate(item)]


def last_index_where(items: Sequence[T], predicate: Callable[[T], bool]) -> int | None:
    """Return the last index matching *predicate*, or None."""
    for idx in range(len(items) - 1, -1, -1):
        if predicate(items[idx]):
            return idx
    return None


def none_match(items: Iterable[T], predicate: Callable[[T], bool]) -> bool:
    """Return True if no item in *items* satisfies *predicate*."""
    return not any(predicate(item) for item in items)
