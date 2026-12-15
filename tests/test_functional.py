from __future__ import annotations

import pytest

from codevault.functional import compose, identity, memoize, once, pipe, retry, tap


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
