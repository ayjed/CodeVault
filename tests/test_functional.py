from __future__ import annotations

import pytest

from codevault.functional import (
    always,
    apply_if,
    call_with,
    coalesce_calls,
    compose,
    fan_out,
    identity,
    memoize,
    memoize_ttl,
    negate,
    once,
    partial_right,
    pipe,
    pipe_funcs,
    retry,
    safe_call,
    tap,
    throttle,
)


def test_identity_and_tap() -> None:
    seen: list[int] = []
    assert identity(42) == 42
    assert tap(10, seen.append) == 10
    assert seen == [10]


def test_pipe_and_compose() -> None:
    assert pipe("  hello ", str.strip, str.upper) == "HELLO"
    fn = compose(str.upper, str.strip)
    assert fn("  hello ") == "HELLO"


def test_memoize_and_once() -> None:
    calls = 0

    @memoize(maxsize=8)
    def square(x: int) -> int:
        nonlocal calls
        calls += 1
        return x * x

    assert square(4) == 16
    assert square(4) == 16
    assert calls == 1

    init_calls = 0

    @once
    def init(val: str) -> str:
        nonlocal init_calls
        init_calls += 1
        return val.upper()

    assert init("ok") == "OK"
    assert init("ignored") == "OK"
    assert init_calls == 1


def test_retry_success_and_exhaustion() -> None:
    delays: list[float] = []
    attempts = 0

    @retry(max_attempts=3, delay=0.5, backoff=2.0, sleep_fn=delays.append)
    def flaky() -> str:
        nonlocal attempts
        attempts += 1
        if attempts < 3:
            raise RuntimeError("temporary")
        return "done"

    assert flaky() == "done"
    assert attempts == 3
    assert delays == [0.5, 1.0]

    @retry(max_attempts=2, delay=0.0, exceptions=ValueError, sleep_fn=delays.append)
    def always_fails() -> None:
        raise ValueError("permanent")

    with pytest.raises(ValueError, match="permanent"):
        always_fails()


def test_retry_invalid_args() -> None:
    with pytest.raises(ValueError, match="max_attempts"):
        retry(max_attempts=0)
    with pytest.raises(ValueError, match="delay"):
        retry(delay=-1)
    with pytest.raises(ValueError, match="backoff"):
        retry(backoff=0.5)
    with pytest.raises(ValueError, match="jitter"):
        retry(jitter=-0.1)


def test_negate_and_partial_right() -> None:
    is_non_empty = negate(lambda s: len(s) == 0)
    assert is_non_empty("hi") is True
    assert is_non_empty("") is False

    def format_pair(a: int, b: int, sep: str = "-") -> str:
        return f"{a}{sep}{b}"

    pair_with_ten = partial_right(format_pair, 10, sep=":")
    assert pair_with_ten(5) == "5:10"
    assert pair_with_ten(5, sep="/") == "5/10"


def test_throttle() -> None:
    now = 10.0

    @throttle(2.0, clock=lambda: now)
    def ping(x: int) -> int:
        return x * 2

    assert ping(3) == 6
    now = 11.0
    assert ping(4) is None
    now = 12.0
    assert ping(5) == 10

    with pytest.raises(ValueError, match="positive"):
        throttle(0.0)


def test_safe_call_and_fan_out() -> None:
    parse_int = safe_call(int, default=-1, exceptions=(ValueError, TypeError))
    assert parse_int("42") == 42
    assert parse_int("bad") == -1

    assert fan_out("Ada", str.lower, str.upper, len) == ["ada", "ADA", 3]
    assert fan_out(10) == []


def test_pipe_funcs_and_coalesce_calls() -> None:
    normalize = pipe_funcs(str.strip, str.upper, lambda s: f"[{s}]")
    assert normalize("  hi  ") == "[HI]"
    assert pipe_funcs()(42) == 42

    calls: list[int] = []

    def p1() -> str | None:
        calls.append(1)
        return None

    def p2() -> str | None:
        calls.append(2)
        return "found"

    def p3() -> str | None:
        calls.append(3)
        return "never"

    assert coalesce_calls(p1, p2, p3) == "found"
    assert calls == [1, 2]
    assert coalesce_calls(lambda: None) is None


def test_memoize_ttl() -> None:
    now = 100.0
    counter = 0

    @memoize_ttl(5.0, clock=lambda: now)
    def compute(x: int, *, scale: int = 1) -> int:
        nonlocal counter
        counter += 1
        return x * scale + counter

    assert compute(2, scale=10) == 21
    now = 104.0
    assert compute(2, scale=10) == 21
    now = 105.0
    assert compute(2, scale=10) == 22
    compute.cache_clear()  # type: ignore[attr-defined]
    assert compute(2, scale=10) == 23
    with pytest.raises(ValueError, match="positive"):
        memoize_ttl(0.0)


def test_always() -> None:
    fn = always("ok")
    assert fn() == "ok"
    assert fn(1, 2, key="x") == "ok"


def test_apply_if() -> None:
    assert apply_if("  hi ", True, str.strip) == "hi"
    assert apply_if("  hi ", False, str.strip) == "  hi "
    assert apply_if(-5, lambda x: x < 0, abs) == 5
    assert apply_if(5, lambda x: x < 0, abs) == 5


def test_call_with() -> None:
    assert call_with("  hi ", str.strip) == "hi"
    assert call_with(5, lambda x: x * 2) == 10
