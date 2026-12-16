from __future__ import annotations

import json
import logging
import os
import sys
import warnings

import pytest

from codevault.devtools import (
    CapturedOutput,
    CircuitBreaker,
    CircuitOpenError,
    JsonLogFormatter,
    RateLimiter,
    Stopwatch,
    capture_output,
    deprecated,
    env_bool_or_none,
    env_flag,
    env_float,
    env_int,
    env_list,
    env_or_default,
    env_or_none,
    format_elapsed,
    format_exception_short,
    get_env,
    get_env_prefix,
    is_ci_env,
    is_debug_env,
    is_debugger_attached,
    is_env_set,
    is_frozen_binary,
    is_interactive_tty,
    is_linux_os,
    is_linux_platform,
    is_macos_os,
    is_macos_platform,
    is_posix_os,
    is_windows_os,
    is_windows_platform,
    memory_size_bytes,
    python_major_minor,
    python_version_tuple,
    require_env,
    suppress_and_log,
    temp_env,
    timed,
    warn_once,
)


def test_stopwatch() -> None:
    ticks = iter([10.0, 10.25, 10.5])
    sw = Stopwatch(clock=lambda: next(ticks))
    assert sw.elapsed == 0.0
    with pytest.raises(RuntimeError, match="not been started"):
        sw.stop()

    with sw:
        assert sw.elapsed == 0.25
    assert sw.elapsed == 0.5


def test_timed() -> None:
    recorded: list[tuple[str, float]] = []

    @timed(reporter=lambda name, elapsed: recorded.append((name, elapsed)))
    def add(a: int, b: int) -> int:
        return a + b

    assert add(2, 3) == 5
    assert len(recorded) == 1
    assert recorded[0][0].endswith("add")
    assert recorded[0][1] >= 0.0


def test_rate_limiter() -> None:
    now = 100.0
    limiter = RateLimiter(max_calls=2, period=10.0, clock=lambda: now)
    assert limiter.remaining() == 2
    assert limiter.allow() is True
    assert limiter.allow() is True
    assert limiter.allow() is False
    assert limiter.remaining() == 0

    now = 111.0
    assert limiter.remaining() == 2
    assert limiter.allow() is True

    with pytest.raises(ValueError, match="max_calls"):
        RateLimiter(0, 1.0)
    with pytest.raises(ValueError, match="period"):
        RateLimiter(1, 0.0)


def test_get_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("CV_STR", "hello")
    monkeypatch.setenv("CV_INT", "42")
    monkeypatch.setenv("CV_FLOAT", "3.14")
    monkeypatch.setenv("CV_BOOL_T", "yes")
    monkeypatch.setenv("CV_BOOL_F", "off")
    monkeypatch.setenv("CV_BOOL_BAD", "maybe")
    monkeypatch.setenv("CV_LIST", "a, b, , c")

    assert get_env("CV_STR") == "hello"
    assert get_env("CV_MISSING", "fallback") == "fallback"
    assert get_env("CV_INT", cast=int) == 42
    assert get_env("CV_FLOAT", cast=float) == 3.14
    assert get_env("CV_BOOL_T", cast=bool) is True
    assert get_env("CV_BOOL_F", cast=bool) is False
    assert get_env("CV_LIST", cast=list) == ["a", "b", "c"]

    with pytest.raises(ValueError, match="bool"):
        get_env("CV_BOOL_BAD", cast=bool)
    with pytest.raises(KeyError, match="Required"):
        get_env("CV_MISSING", required=True)


def test_suppress_and_log(caplog: pytest.LogCaptureFixture) -> None:
    def _boom() -> None:
        raise ValueError("boom")

    with (
        caplog.at_level(logging.WARNING),
        suppress_and_log(ValueError, message="Ignored") as errors,
    ):
        _boom()
    assert len(errors) == 1
    assert "Ignored: boom" in caplog.text


def test_deprecated() -> None:
    @deprecated("Will be removed in v1.0.", replacement="new_fn")
    def old_fn(x: int) -> int:
        return x + 1

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        assert old_fn(1) == 2
    assert len(caught) == 1
    assert issubclass(caught[0].category, DeprecationWarning)
    assert "Use new_fn instead." in str(caught[0].message)


def test_circuit_breaker() -> None:
    now = 0.0
    cb = CircuitBreaker(failure_threshold=2, recovery_timeout=5.0, clock=lambda: now)
    assert cb.state == "closed"

    def fail() -> None:
        raise OSError("down")

    with pytest.raises(OSError):
        cb.call(fail)
    assert cb.state == "closed"

    with pytest.raises(OSError):
        cb.call(fail)
    assert cb.state == "open"

    with pytest.raises(CircuitOpenError, match="open"):
        cb.call(lambda: "ok")

    now = 5.0
    assert cb.state == "half_open"
    with pytest.raises(OSError):
        cb.call(fail)
    assert cb.state == "open"

    now = 10.0
    assert cb.call(lambda x: x * 2, 21) == 42
    assert cb.state == "closed"

    with pytest.raises(ValueError, match="failure_threshold"):
        CircuitBreaker(0, 1.0)
    with pytest.raises(ValueError, match="recovery_timeout"):
        CircuitBreaker(1, 0.0)


def test_capture_output() -> None:
    with capture_output() as out:
        print("hello stdout")
        print("hello stderr", file=sys.stderr)
    assert isinstance(out, CapturedOutput)
    assert out.stdout == "hello stdout\n"
    assert out.stderr == "hello stderr\n"


def test_json_log_formatter() -> None:
    formatter = JsonLogFormatter()
    record = logging.LogRecord(
        name="codevault.test",
        level=logging.INFO,
        pathname=__file__,
        lineno=10,
        msg="hello %s",
        args=("world",),
        exc_info=None,
    )
    parsed = json.loads(formatter.format(record))
    assert parsed["level"] == "INFO"
    assert parsed["logger"] == "codevault.test"
    assert parsed["message"] == "hello world"
    assert "T" in parsed["timestamp"]

    try:
        raise RuntimeError("boom")
    except RuntimeError:
        err_rec = logging.LogRecord(
            name="codevault.test",
            level=logging.ERROR,
            pathname=__file__,
            lineno=20,
            msg="failed",
            args=(),
            exc_info=sys.exc_info(),
        )
    err_parsed = json.loads(formatter.format(err_rec))
    assert "RuntimeError: boom" in err_parsed["exception"]


def test_get_env_prefix(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("MYAPP_HOST", "localhost")
    monkeypatch.setenv("MYAPP_PORT", "8080")
    assert get_env_prefix("MYAPP_") == {"HOST": "localhost", "PORT": "8080"}
    assert get_env_prefix("MYAPP_", strip_prefix=False, lowercase_keys=True) == {
        "myapp_host": "localhost",
        "myapp_port": "8080",
    }
    with pytest.raises(ValueError, match="empty"):
        get_env_prefix("")


def test_stopwatch_lap_and_memory_size_bytes() -> None:
    ticks = iter([1.0, 1.5, 2.25, 3.0])
    sw = Stopwatch(clock=lambda: next(ticks))
    with pytest.raises(RuntimeError, match="not been started"):
        sw.lap()
    sw.start()
    assert sw.lap() == 0.5
    assert sw.lap() == 0.75
    assert sw.stop() == 2.0

    nested: list[object] = [1, {"a": "hello"}]
    nested.append(nested)  # cycle safe
    assert memory_size_bytes(nested) > sys.getsizeof(nested)


def test_temp_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("CV_KEEP", "orig")
    monkeypatch.delenv("CV_NEW", raising=False)
    with temp_env({"CV_KEEP": None, "CV_NEW": "123"}):
        assert "CV_KEEP" not in os.environ
        assert os.environ["CV_NEW"] == "123"
    assert os.environ["CV_KEEP"] == "orig"
    assert "CV_NEW" not in os.environ

    with pytest.raises(RuntimeError, match="boom"), temp_env({"CV_KEEP": "override"}):
        assert os.environ["CV_KEEP"] == "override"
        raise RuntimeError("boom")
    assert os.environ["CV_KEEP"] == "orig"


def test_warn_once() -> None:
    msg = "config flag deprecated in test_warn_once"
    with pytest.warns(DeprecationWarning, match="deprecated"):
        assert warn_once(msg, category=DeprecationWarning) is True
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        assert warn_once(msg, category=DeprecationWarning) is False
        assert caught == []
        assert warn_once(msg, category=UserWarning) is True
        assert len(caught) == 1


def test_require_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("CV_API_KEY", "secret-token")
    assert require_env("CV_API_KEY") == "secret-token"
    monkeypatch.setenv("CV_EMPTY", "   ")
    with pytest.raises(RuntimeError, match="missing or empty"):
        require_env("CV_EMPTY")
    monkeypatch.delenv("CV_MISSING", raising=False)
    with pytest.raises(RuntimeError, match="missing or empty"):
        require_env("CV_MISSING")


def test_env_flag(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("CV_FLAG", raising=False)
    assert env_flag("CV_FLAG") is False
    assert env_flag("CV_FLAG", default=True) is True
    monkeypatch.setenv("CV_FLAG", "YES")
    assert env_flag("CV_FLAG") is True
    monkeypatch.setenv("CV_FLAG", "off")
    assert env_flag("CV_FLAG") is False
    monkeypatch.setenv("CV_FLAG", "maybe")
    with pytest.raises(ValueError, match="Invalid boolean"):
        env_flag("CV_FLAG")


def test_format_exception_short() -> None:
    assert format_exception_short(ValueError("bad input")) == "ValueError: bad input"
    assert format_exception_short(RuntimeError()) == "RuntimeError"


def test_python_version_tuple() -> None:
    ver = python_version_tuple()
    assert len(ver) == 3
    assert ver >= (3, 10, 0)


def test_is_env_set(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("CV_SET", "1")
    assert is_env_set("CV_SET")
    monkeypatch.setenv("CV_SET", "")
    assert not is_env_set("CV_SET")
    monkeypatch.delenv("CV_SET", raising=False)
    assert not is_env_set("CV_SET")


def test_env_int(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("CV_PORT", raising=False)
    assert env_int("CV_PORT", default=8080) == 8080
    with pytest.raises(RuntimeError, match="missing"):
        env_int("CV_PORT")
    monkeypatch.setenv("CV_PORT", " 9000 ")
    assert env_int("CV_PORT") == 9000
    monkeypatch.setenv("CV_PORT", "abc")
    with pytest.raises(ValueError):
        env_int("CV_PORT")


def test_env_float(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("CV_RATE", raising=False)
    assert env_float("CV_RATE", default=0.5) == 0.5
    with pytest.raises(RuntimeError, match="missing"):
        env_float("CV_RATE")
    monkeypatch.setenv("CV_RATE", " 1.25 ")
    assert env_float("CV_RATE") == 1.25
    monkeypatch.setenv("CV_RATE", "bad")
    with pytest.raises(ValueError):
        env_float("CV_RATE")


def test_env_list(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("CV_LIST", raising=False)
    assert env_list("CV_LIST") == []
    assert env_list("CV_LIST", default=["a"]) == ["a"]
    monkeypatch.setenv("CV_LIST", " x, , y , z ")
    assert env_list("CV_LIST") == ["x", "y", "z"]


def test_env_or_default(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("CV_NAME", "prod")
    assert env_or_default("CV_NAME", "dev") == "prod"
    monkeypatch.setenv("CV_NAME", "")
    assert env_or_default("CV_NAME", "dev") == "dev"


def test_is_ci_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("CI", raising=False)
    monkeypatch.delenv("GITHUB_ACTIONS", raising=False)
    assert not is_ci_env()
    monkeypatch.setenv("CI", "true")
    assert is_ci_env()


def test_os_predicates() -> None:
    assert isinstance(is_windows_os(), bool)
    assert isinstance(is_posix_os(), bool)
    assert is_windows_os() != is_posix_os()


def test_python_major_minor() -> None:
    major, minor = python_major_minor()
    assert major == 3
    assert minor >= 10


def test_format_elapsed() -> None:
    assert format_elapsed(0.25) == "250ms"
    assert format_elapsed(3.5) == "3.50s"
    assert format_elapsed(125.0) == "2m 5s"
    with pytest.raises(ValueError, match="non-negative"):
        format_elapsed(-0.1)


def test_is_debug_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("DEBUG", raising=False)
    monkeypatch.delenv("ENV", raising=False)
    assert not is_debug_env()
    monkeypatch.setenv("DEBUG", "1")
    assert is_debug_env()
    monkeypatch.delenv("DEBUG", raising=False)
    monkeypatch.setenv("ENV", "development")
    assert is_debug_env()


def test_is_macos_os() -> None:
    assert isinstance(is_macos_os(), bool)


def test_is_linux_os() -> None:
    assert isinstance(is_linux_os(), bool)


def test_env_or_none(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("CV_OPT", "  val  ")
    assert env_or_none("CV_OPT") == "val"
    monkeypatch.setenv("CV_OPT", "   ")
    assert env_or_none("CV_OPT") is None
    monkeypatch.delenv("CV_OPT", raising=False)
    assert env_or_none("CV_OPT") is None


def test_env_bool_or_none(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("CV_OPT_BOOL", raising=False)
    assert env_bool_or_none("CV_OPT_BOOL") is None
    monkeypatch.setenv("CV_OPT_BOOL", "true")
    assert env_bool_or_none("CV_OPT_BOOL") is True


def test_is_interactive_tty() -> None:
    assert isinstance(is_interactive_tty(), bool)


def test_is_debugger_attached() -> None:
    assert isinstance(is_debugger_attached(), bool)


def test_is_frozen_binary() -> None:
    assert isinstance(is_frozen_binary(), bool)


def test_is_windows_platform() -> None:
    assert isinstance(is_windows_platform(), bool)


def test_is_linux_platform() -> None:
    assert isinstance(is_linux_platform(), bool)


def test_is_macos_platform() -> None:
    assert isinstance(is_macos_platform(), bool)
