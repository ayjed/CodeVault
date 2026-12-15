"""Lazy iterator and stream processing utilities."""

from __future__ import annotations

from collections import deque
from collections.abc import Callable, Hashable, Iterable, Iterator
from itertools import accumulate, islice, pairwise, zip_longest
from typing import Any, Generic, TypeVar, overload

T = TypeVar("T")
U = TypeVar("U")

class _SentinelType:
    def __repr__(self) -> str:
        return "<UNSET>"


_SENTINEL = _SentinelType()


def batched(iterable: Iterable[T], n: int) -> Iterator[tuple[T, ...]]:
    """Yield successive ``n``-sized tuples from ``iterable`` (Python 3.10+ compatible).

    Raises:
        ValueError: If ``n < 1``.

    Example:
        >>> list(batched(range(5), 2))
        [(0, 1), (2, 3), (4,)]
    """
    if n < 1:
        raise ValueError("n must be at least one")
    iterator = iter(iterable)
    while batch := tuple(islice(iterator, n)):
        yield batch


def take(iterable: Iterable[T], n: int) -> list[T]:
    """Return the first ``n`` items from ``iterable`` as a list.

    Raises:
        ValueError: If ``n < 0``.
    """
    if n < 0:
        raise ValueError("n must be non-negative")
    return list(islice(iterable, n))


def first(
    iterable: Iterable[T],
    *,
    predicate: Callable[[T], bool] | None = None,
    default: T | None = None,
) -> T | None:
    """Return the first element of ``iterable`` matching ``predicate``, or ``default``."""
    for item in iterable:
        if predicate is None or predicate(item):
            return item
    return default


def interleave(*iterables: Iterable[T]) -> Iterator[T]:
    """Yield elements from ``iterables`` in round-robin order until all are exhausted.

    Example:
        >>> list(interleave([1, 2, 3], [10, 20]))
        [1, 10, 2, 20, 3]
    """
    iterators = deque(iter(it) for it in iterables)
    while iterators:
        current = iterators.popleft()
        try:
            yield next(current)
            iterators.append(current)
        except StopIteration:
            continue


def consume(iterable: Iterable[T], n: int | None = None) -> None:
    """Advance ``iterable`` by ``n`` items, or exhaust it completely if ``n is None``."""
    iterator = iter(iterable)
    if n is None:
        deque(iterator, maxlen=0)
    elif n > 0:
        next(islice(iterator, n, n), None)
    elif n < 0:
        raise ValueError("n must be non-negative or None")


class peekable(Generic[T]):
    """Iterator wrapper allowing single-step or multi-step lookahead without advancing.

    Example:
        >>> it = peekable([1, 2, 3])
        >>> it.peek()
        1
        >>> list(it)
        [1, 2, 3]
    """

    def __init__(self, iterable: Iterable[T]) -> None:
        self._iterator: Iterator[T] = iter(iterable)
        self._buffer: deque[T] = deque()

    def __iter__(self) -> peekable[T]:
        return self

    def __next__(self) -> T:
        if self._buffer:
            return self._buffer.popleft()
        return next(self._iterator)

    def __bool__(self) -> bool:
        if self._buffer:
            return True
        try:
            self._buffer.append(next(self._iterator))
            return True
        except StopIteration:
            return False

    @overload
    def peek(self) -> T: ...

    @overload
    def peek(self, default: U) -> T | U: ...

    def peek(self, default: object = _SENTINEL) -> T | object:
        """Return the next item without consuming it, or ``default`` if exhausted."""
        if not self._buffer:
            try:
                self._buffer.append(next(self._iterator))
            except StopIteration as exc:
                if default is _SENTINEL:
                    raise StopIteration("peekable iterator is exhausted") from exc
                return default
        return self._buffer[0]


def pairwise_iter(iterable: Iterable[T]) -> Iterator[tuple[T, T]]:
    """Yield successive overlapping pairs ``(a, b), (b, c), ...`` from ``iterable``.

    Example:
        >>> list(pairwise_iter([1, 2, 3, 4]))
        [(1, 2), (2, 3), (3, 4)]
    """
    return pairwise(iterable)


def window_iter(
    iterable: Iterable[T],
    size: int,
    *,
    step: int = 1,
) -> Iterator[tuple[T, ...]]:
    """Lazily yield overlapping or strided tuples of ``size`` elements with stride ``step``.

    Raises:
        ValueError: If ``size < 1`` or ``step < 1``.

    Example:
        >>> list(window_iter([1, 2, 3, 4, 5], 3, step=2))
        [(1, 2, 3), (3, 4, 5)]
    """
    if size < 1:
        raise ValueError("size must be at least one")
    if step < 1:
        raise ValueError("step must be at least one")

    window: deque[T] = deque()
    skip = 0
    for item in iterable:
        if skip > 0:
            skip -= 1
            continue
        window.append(item)
        if len(window) == size:
            yield tuple(window)
            if step >= size:
                window.clear()
                skip = step - size
            else:
                for _ in range(step):
                    window.popleft()


def cycle_n(iterable: Iterable[T], n: int) -> Iterator[T]:
    """Lazily repeat ``iterable`` ``n`` times (works safely on single-use generators).

    Raises:
        ValueError: If ``n < 0``.

    Example:
        >>> list(cycle_n((x for x in [1, 2]), 3))
        [1, 2, 1, 2, 1, 2]
    """
    if n < 0:
        raise ValueError("n must be non-negative")
    if n == 0:
        return
    saved: list[T] = []
    for item in iterable:
        yield item
        if n > 1:
            saved.append(item)
    for _ in range(n - 1):
        yield from saved


def deduplicate_iter(
    iterable: Iterable[T],
    *,
    key: Callable[[T], Hashable] | None = None,
) -> Iterator[T]:
    """Lazily yield items from ``iterable``, skipping previously seen keys.

    Example:
        >>> list(deduplicate_iter([1, 2, 1, 3, 2]))
        [1, 2, 3]
    """
    seen: set[Hashable] = set()
    for item in iterable:
        marker: Hashable = key(item) if key is not None else item
        if marker not in seen:
            seen.add(marker)
            yield item


def nth_item(iterable: Iterable[T], n: int, *, default: T | None = None) -> T | None:
    """Return the 0-based ``n``-th element of ``iterable``, or ``default`` if shorter.

    Raises:
        ValueError: If ``n < 0``.
    """
    if n < 0:
        raise ValueError("n must be non-negative")
    return next(islice(iterable, n, None), default)


def split_before(
    iterable: Iterable[T],
    predicate: Callable[[T], bool],
) -> Iterator[list[T]]:
    """Split ``iterable`` into sublists, starting a new group before ``predicate`` matches.

    Example:
        >>> list(split_before([1, 2, 0, 3, 0, 4], lambda x: x == 0))
        [[1, 2], [0, 3], [0, 4]]
    """
    group: list[T] = []
    for item in iterable:
        if predicate(item) and group:
            yield group
            group = []
        group.append(item)
    if group:
        yield group


def zip_longest_fill(
    *iterables: Iterable[Any],
    fillvalue: Any = None,
) -> Iterator[tuple[Any, ...]]:
    """Zip ``iterables`` until the longest is exhausted, padding shorter ones with ``fillvalue``."""
    return zip_longest(*iterables, fillvalue=fillvalue)


def drop_until(
    iterable: Iterable[T],
    predicate: Callable[[T], bool],
) -> Iterator[T]:
    """Skip items until ``predicate(item)`` becomes true, then yield that item and all remaining."""
    iterator = iter(iterable)
    for item in iterator:
        if predicate(item):
            yield item
            yield from iterator
            return


def pad_iter(
    iterable: Iterable[T],
    min_length: int,
    *,
    fillvalue: U | None = None,
) -> Iterator[T | U | None]:
    """Yield items from ``iterable`` and pad with ``fillvalue`` to at least ``min_length``.

    Raises:
        ValueError: If ``min_length < 0``.

    Example:
        >>> list(pad_iter([1, 2], 4, fillvalue=0))
        [1, 2, 0, 0]
    """
    if min_length < 0:
        raise ValueError(f"min_length must be non-negative, got {min_length}")
    count = 0
    for item in iterable:
        count += 1
        yield item
    for _ in range(count, min_length):
        yield fillvalue


def split_after(
    iterable: Iterable[T],
    predicate: Callable[[T], bool],
) -> Iterator[list[T]]:
    """Split ``iterable`` into sublists, ending each group immediately after ``predicate`` matches.

    Example:
        >>> list(split_after([1, 0, 2, 3, 0, 4], lambda x: x == 0))
        [[1, 0], [2, 3, 0], [4]]
    """
    group: list[T] = []
    for item in iterable:
        group.append(item)
        if predicate(item):
            yield group
            group = []
    if group:
        yield group


def accumulate_iter(
    iterable: Iterable[T],
    func: Callable[[Any, T], Any] | None = None,
    *,
    initial: Any = _SENTINEL,
) -> Iterator[Any]:
    """Yield accumulated results over ``iterable`` using ``func`` (defaulting to addition).

    Example:
        >>> list(accumulate_iter([1, 2, 3, 4]))
        [1, 3, 6, 10]
    """
    if initial is _SENTINEL:
        if func is None:
            return accumulate(iterable)
        return accumulate(iterable, func)
    if func is None:
        return accumulate(iterable, initial=initial)
    return accumulate(iterable, func, initial=initial)


def count_iter(
    iterable: Iterable[T],
    predicate: Callable[[T], bool] | None = None,
) -> int:
    """Count items in ``iterable`` (or items matching ``predicate``) in constant memory.

    Example:
        >>> count_iter(range(10), lambda x: x % 2 == 0)
        5
    """
    if predicate is None:
        return sum(1 for _ in iterable)
    return sum(1 for item in iterable if predicate(item))


def repeat_each(iterable: Iterable[T], times: int) -> Iterator[T]:
    """Lazily yield each item from ``iterable`` repeated ``times`` times.

    Raises:
        ValueError: If ``times < 0``.

    Example:
        >>> list(repeat_each(["a", "b"], 2))
        ['a', 'a', 'b', 'b']
    """
    if times < 0:
        raise ValueError(f"times must be non-negative, got {times}")
    for item in iterable:
        for _ in range(times):
            yield item


def chunked_by_predicate(
    iterable: Iterable[T],
    predicate: Callable[[T], bool],
) -> Iterator[list[T]]:
    """Yield consecutive non-empty lists of items where ``predicate(item)`` is true."""
    group: list[T] = []
    for item in iterable:
        if predicate(item):
            group.append(item)
        elif group:
            yield group
            group = []
    if group:
        yield group


def skip_none(iterable: Iterable[T | None]) -> Iterator[T]:
    """Lazily yield items from ``iterable`` that are not ``None``."""
    for item in iterable:
        if item is not None:
            yield item


def iter_non_empty_lines(lines: Iterable[str], *, strip: bool = True) -> Iterator[str]:
    """Lazily yield non-empty lines from ``lines``, optionally stripping whitespace."""
    for line in lines:
        cleaned = line.strip() if strip else line
        if cleaned:
            yield cleaned


def count_true(iterable: Iterable[Any]) -> int:
    """Count truthy items in ``iterable`` in constant memory."""
    return sum(1 for item in iterable if item)


def take_every_n(iterable: Iterable[T], n: int) -> Iterator[T]:
    """Lazily yield every ``n``-th item from ``iterable`` starting at index 0.

    Raises:
        ValueError: If ``n < 1``.
    """
    if n < 1:
        raise ValueError("n must be at least 1")
    for idx, item in enumerate(iterable):
        if idx % n == 0:
            yield item


def first_where(
    iterable: Iterable[T],
    predicate: Callable[[T], bool],
    *,
    default: T | None = None,
) -> T | None:
    """Return the first item in ``iterable`` matching ``predicate``, or ``default``."""
    for item in iterable:
        if predicate(item):
            return item
    return default
