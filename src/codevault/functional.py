"""Functional programming and higher-order control-flow utilities."""

from __future__ import annotations

import functools
import random
import time
from collections.abc import Callable
from typing import Any, ParamSpec, TypeVar

P = ParamSpec("P")
R = TypeVar("R")
T = TypeVar("T")


def identity(value: T) -> T:
    """Return ``value`` unchanged."""
    return value


def tap(value: T, side_effect: Callable[[T], Any]) -> T:
    """Invoke ``side_effect(value)`` and return ``value`` for fluent pipelines."""
    side_effect(value)
    return value


def pipe(value: Any, *functions: Callable[[Any], Any]) -> Any:
    """Pass ``value`` sequentially through ``functions`` from left to right.

    Example:
        >>> pipe("  hello ", str.strip, str.upper)
        'HELLO'
    """
    current = value
    for fn in functions:
        current = fn(current)
    return current


def compose(*functions: Callable[[Any], Any]) -> Callable[[Any], Any]:
    """Compose ``functions`` from right to left: ``compose(f, g)(x) == f(g(x))``.

    Example:
        >>> compose(str.upper, str.strip)("  hello ")
        'HELLO'
    """

    def _composed(value: Any) -> Any:
        current = value
        for fn in reversed(functions):
            current = fn(current)
        return current

    return _composed


def memoize(maxsize: int | None = 128) -> Callable[[Callable[P, R]], Callable[P, R]]:
    """Typed LRU memoization decorator wrapping ``functools.lru_cache``.

    Example:
        >>> @memoize(maxsize=64)
        ... def fib(n: int) -> int:
        ...     return n if n < 2 else fib(n - 1) + fib(n - 2)
    """

    def _decorator(func: Callable[P, R]) -> Callable[P, R]:
        cached = functools.lru_cache(maxsize=maxsize)(func)
        return cached  # type: ignore[return-value]

    return _decorator


def once(func: Callable[P, R]) -> Callable[P, R]:
    """Ensure ``func`` runs at most once, caching and returning its first result."""
    has_run = False
    cached_result: R

    @functools.wraps(func)
    def _wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        nonlocal has_run, cached_result
        if not has_run:
            cached_result = func(*args, **kwargs)
            has_run = True
        return cached_result

    return _wrapper


def retry(
    *,
    max_attempts: int = 3,
    delay: float = 0.1,
    backoff: float = 2.0,
    jitter: float = 0.0,
    exceptions: type[BaseException] | tuple[type[BaseException], ...] = Exception,
    sleep_fn: Callable[[float], None] = time.sleep,
) -> Callable[[Callable[P, R]], Callable[P, R]]:
    """Retry a callable on specified exceptions with exponential backoff and optional jitter.

    Raises:
        ValueError: If ``max_attempts < 1``, ``delay < 0``, ``backoff < 1``, or ``jitter < 0``.
    """
    if max_attempts < 1:
        raise ValueError("max_attempts must be at least 1")
    if delay < 0:
        raise ValueError("delay must be non-negative")
    if backoff < 1:
        raise ValueError("backoff must be at least 1")
    if jitter < 0:
        raise ValueError("jitter must be non-negative")

    def _decorator(func: Callable[P, R]) -> Callable[P, R]:
        @functools.wraps(func)
        def _wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            current_delay = delay
            for attempt in range(1, max_attempts + 1):
                try:
                    return func(*args, **kwargs)
                except exceptions:
                    if attempt == max_attempts:
                        raise
                    extra = random.uniform(0.0, jitter) if jitter > 0 else 0.0
                    wait_time = current_delay + extra
                    if wait_time > 0:
                        sleep_fn(wait_time)
                    current_delay *= backoff
            raise AssertionError("unreachable")  # pragma: no cover

        return _wrapper

    return _decorator


def negate(predicate: Callable[P, bool]) -> Callable[P, bool]:
    """Return a predicate returning the logical negation of ``predicate(*args, **kwargs)``.

    Example:
        >>> is_odd = negate(lambda x: x % 2 == 0)
        >>> is_odd(3)
        True
    """

    @functools.wraps(predicate)
    def _negated(*args: P.args, **kwargs: P.kwargs) -> bool:
        return not predicate(*args, **kwargs)

    return _negated


def partial_right(
    func: Callable[..., R],
    *right_args: Any,
    **right_kwargs: Any,
) -> Callable[..., R]:
    """Bind trailing positional arguments and keyword arguments to ``func``.

    Example:
        >>> sub_from = partial_right(lambda a, b: a - b, 3)
        >>> sub_from(10)
        7
    """

    @functools.wraps(func)
    def _bound(*args: Any, **kwargs: Any) -> R:
        merged_kwargs = {**right_kwargs, **kwargs}
        return func(*args, *right_args, **merged_kwargs)

    return _bound


def throttle(
    min_interval: float,
    *,
    clock: Callable[[], float] = time.monotonic,
) -> Callable[[Callable[P, R]], Callable[P, R | None]]:
    """Limit calls to at most once per ``min_interval`` seconds, returning ``None`` if skipped.

    Raises:
        ValueError: If ``min_interval <= 0``.
    """
    if min_interval <= 0:
        raise ValueError("min_interval must be positive")

    def _decorator(func: Callable[P, R]) -> Callable[P, R | None]:
        last_called: float | None = None

        @functools.wraps(func)
        def _wrapper(*args: P.args, **kwargs: P.kwargs) -> R | None:
            nonlocal last_called
            now = clock()
            if last_called is not None and (now - last_called) < min_interval:
                return None
            last_called = now
            return func(*args, **kwargs)

        return _wrapper

    return _decorator


def safe_call(
    func: Callable[P, R],
    *,
    default: R | None = None,
    exceptions: type[BaseException] | tuple[type[BaseException], ...] = Exception,
) -> Callable[P, R | None]:
    """Wrap ``func`` so matching ``exceptions`` return ``default`` instead of propagating."""

    @functools.wraps(func)
    def _wrapper(*args: P.args, **kwargs: P.kwargs) -> R | None:
        try:
            return func(*args, **kwargs)
        except exceptions:
            return default

    return _wrapper


def fan_out(value: T, *functions: Callable[[T], Any]) -> list[Any]:
    """Apply each function in ``functions`` to ``value`` and return the list of results.

    Example:
        >>> fan_out("Ada", str.lower, str.upper, len)
        ['ada', 'ADA', 3]
    """
    return [fn(value) for fn in functions]


def pipe_funcs(*functions: Callable[[Any], Any]) -> Callable[[Any], Any]:
    """Return a reusable callable passing a value through ``functions`` left to right.

    Example:
        >>> clean = pipe_funcs(str.strip, str.lower)
        >>> clean("  CodeVault  ")
        'codevault'
    """
    fns = list(functions)

    def _pipeline(value: Any) -> Any:
        return pipe(value, *fns)

    return _pipeline


def coalesce_calls(*callables: Callable[[], T | None]) -> T | None:
    """Invoke zero-argument ``callables`` lazily in order and return the first non-``None`` result.

    Example:
        >>> coalesce_calls(lambda: None, lambda: "fallback", lambda: "ignored")
        'fallback'
    """
    for fn in callables:
        result = fn()
        if result is not None:
            return result
    return None


def memoize_ttl(
    ttl_seconds: float,
    *,
    clock: Callable[[], float] = time.monotonic,
) -> Callable[[Callable[P, R]], Callable[P, R]]:
    """Cache hashable function calls for ``ttl_seconds`` seconds.

    Raises:
        ValueError: If ``ttl_seconds <= 0``.
    """
    if ttl_seconds <= 0:
        raise ValueError("ttl_seconds must be positive")

    def _decorator(func: Callable[P, R]) -> Callable[P, R]:
        cache: dict[tuple[Any, ...], tuple[float, R]] = {}

        @functools.wraps(func)
        def _wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            key = (*args, tuple(sorted(kwargs.items())))
            now = clock()
            entry = cache.get(key)
            if entry is not None and now < entry[0]:
                return entry[1]
            value = func(*args, **kwargs)
            cache[key] = (now + ttl_seconds, value)
            return value

        _wrapper.cache_clear = cache.clear  # type: ignore[attr-defined]
        return _wrapper

    return _decorator


def always(value: T) -> Callable[..., T]:
    """Return a function that always returns ``value`` regardless of arguments.

    Example:
        >>> get_zero = always(0)
        >>> get_zero("ignored", key="also_ignored")
        0
    """

    def _constant(*_args: Any, **_kwargs: Any) -> T:
        return value

    return _constant


def apply_if(
    value: T,
    condition: bool | Callable[[T], bool],
    func: Callable[[T], T],
) -> T:
    """Apply ``func(value)`` if ``condition`` is true (or ``condition(value)`` is true)."""
    should_apply = condition(value) if callable(condition) else condition
    return func(value) if should_apply else value


def call_with(value: T, func: Callable[[T], R]) -> R:
    """Invoke ``func(value)`` and return its result."""
    return func(value)
