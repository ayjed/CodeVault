"""Developer productivity, timing, configuration, and diagnostic utilities."""

from __future__ import annotations

import functools
import io
import json
import logging
import os
import sys
import time
import warnings
from collections.abc import Callable, Iterator, Mapping
from contextlib import contextmanager, redirect_stderr, redirect_stdout
from dataclasses import dataclass, field
from datetime import datetime, timezone
from types import TracebackType
from typing import Any, ParamSpec, TypeVar, overload

P = ParamSpec("P")
R = TypeVar("R")
T = TypeVar("T")

_TRUTHY = frozenset({"1", "true", "yes", "on"})
_FALSY = frozenset({"0", "false", "no", "off"})


class Stopwatch:
    """High-resolution stopwatch usable manually or as a context manager.

    Example:
        >>> with Stopwatch() as sw:
        ...     _ = sum(range(100))
        >>> sw.elapsed >= 0
        True
    """

    def __init__(self, *, clock: Callable[[], float] = time.perf_counter) -> None:
        self._clock = clock
        self._start: float | None = None
        self._end: float | None = None
        self._last_lap: float | None = None

    def start(self) -> Stopwatch:
        """Start or restart the stopwatch."""
        now = self._clock()
        self._start = now
        self._last_lap = now
        self._end = None
        return self

    def lap(self) -> float:
        """Return seconds elapsed since start or previous ``lap()`` call."""
        if self._start is None:
            raise RuntimeError("Stopwatch has not been started")
        now = self._clock() if self._end is None else self._end
        baseline = self._last_lap if self._last_lap is not None else self._start
        self._last_lap = now
        return now - baseline

    def stop(self) -> float:
        """Stop the stopwatch and return elapsed seconds."""
        if self._start is None:
            raise RuntimeError("Stopwatch has not been started")
        if self._end is None:
            self._end = self._clock()
        return self._end - self._start

    @property
    def elapsed(self) -> float:
        """Return elapsed seconds (live if still running, final if stopped)."""
        if self._start is None:
            return 0.0
        end = self._end if self._end is not None else self._clock()
        return end - self._start

    def __enter__(self) -> Stopwatch:
        return self.start()

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        self.stop()


def timed(
    reporter: Callable[[str, float], None] | None = None,
) -> Callable[[Callable[P, R]], Callable[P, R]]:
    """Measure execution duration and pass ``(func_name, elapsed_sec)`` to ``reporter``."""

    def _decorator(func: Callable[P, R]) -> Callable[P, R]:
        @functools.wraps(func)
        def _wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            sw = Stopwatch().start()
            try:
                return func(*args, **kwargs)
            finally:
                elapsed = sw.stop()
                if reporter is not None:
                    reporter(func.__qualname__, elapsed)

        return _wrapper

    return _decorator


class RateLimiter:
    """Token-bucket rate limiter supporting deterministic clock injection.

    Args:
        max_calls: Maximum calls allowed per ``period`` seconds.
        period: Time window in seconds.
        clock: Monotonic clock callable returning seconds.
    """

    def __init__(
        self,
        max_calls: int,
        period: float,
        *,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        if max_calls <= 0:
            raise ValueError("max_calls must be positive")
        if period <= 0:
            raise ValueError("period must be positive")
        self.max_calls = max_calls
        self.period = period
        self._clock = clock
        self._timestamps: list[float] = []

    def _prune(self, now: float) -> None:
        cutoff = now - self.period
        self._timestamps = [ts for ts in self._timestamps if ts > cutoff]

    def allow(self) -> bool:
        """Record a call if capacity remains and return ``True``, else ``False``."""
        now = self._clock()
        self._prune(now)
        if len(self._timestamps) >= self.max_calls:
            return False
        self._timestamps.append(now)
        return True

    def remaining(self) -> int:
        """Return remaining calls available in the current window."""
        self._prune(self._clock())
        return max(0, self.max_calls - len(self._timestamps))


@overload
def get_env(
    name: str,
    default: None = None,
    *,
    cast: type[T] = ...,
    required: bool = ...,
) -> T | None: ...


@overload
def get_env(
    name: str,
    default: T,
    *,
    cast: type[T] = ...,
    required: bool = ...,
) -> T: ...


def get_env(
    name: str,
    default: Any = None,
    *,
    cast: type[Any] = str,
    required: bool = False,
) -> Any:
    """Read an env var and cast it to ``str``, ``int``, ``float``, ``bool``, or ``list``.

    Raises:
        KeyError: If ``required`` is ``True`` and ``name`` is missing or empty.
        ValueError: If casting fails.
    """
    raw = os.environ.get(name)
    if raw is None or raw == "":
        if required:
            raise KeyError(f"Required environment variable {name!r} is not set")
        return default

    if cast is str:
        return raw
    if cast is int:
        return int(raw)
    if cast is float:
        return float(raw)
    if cast is bool:
        lowered = raw.strip().lower()
        if lowered in _TRUTHY:
            return True
        if lowered in _FALSY:
            return False
        raise ValueError(f"Cannot cast environment variable {name!r}={raw!r} to bool")
    if cast is list:
        return [item.strip() for item in raw.split(",") if item.strip()]
    return cast(raw)


@contextmanager
def suppress_and_log(
    *exceptions: type[BaseException],
    logger: logging.Logger | None = None,
    message: str = "Suppressed exception",
) -> Iterator[list[BaseException]]:
    """Suppress matching exceptions while logging and capturing them into a returned list."""
    target_exceptions = exceptions or (Exception,)
    captured: list[BaseException] = []
    active_logger = logger or logging.getLogger("codevault")
    try:
        yield captured
    except target_exceptions as exc:
        captured.append(exc)
        active_logger.warning("%s: %s", message, exc)


def deprecated(
    reason: str = "",
    *,
    replacement: str | None = None,
) -> Callable[[Callable[P, R]], Callable[P, R]]:
    """Mark a function as deprecated, emitting a ``DeprecationWarning`` on each call."""

    def _decorator(func: Callable[P, R]) -> Callable[P, R]:
        @functools.wraps(func)
        def _wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            parts = [f"{func.__qualname__} is deprecated."]
            if reason:
                parts.append(reason)
            if replacement:
                parts.append(f"Use {replacement} instead.")
            warnings.warn(" ".join(parts), DeprecationWarning, stacklevel=2)
            return func(*args, **kwargs)

        return _wrapper

    return _decorator


class CircuitOpenError(RuntimeError):
    """Raised when a call is rejected because the ``CircuitBreaker`` is open."""


class CircuitBreaker:
    """Lightweight circuit breaker with ``closed``, ``open``, and ``half_open`` states.

    Args:
        failure_threshold: Consecutive failures before tripping to ``open``.
        recovery_timeout: Seconds to wait in ``open`` state before probing via ``half_open``.
        clock: Monotonic clock callable for deterministic testing.
    """

    def __init__(
        self,
        failure_threshold: int = 3,
        recovery_timeout: float = 30.0,
        *,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        if failure_threshold <= 0:
            raise ValueError("failure_threshold must be positive")
        if recovery_timeout <= 0:
            raise ValueError("recovery_timeout must be positive")
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self._clock = clock
        self._failures = 0
        self._opened_at: float | None = None

    @property
    def state(self) -> str:
        """Return current circuit state: ``'closed'``, ``'open'``, or ``'half_open'``."""
        if self._opened_at is None:
            return "closed"
        if (self._clock() - self._opened_at) >= self.recovery_timeout:
            return "half_open"
        return "open"

    def reset(self) -> None:
        """Reset failure counter and close the circuit."""
        self._failures = 0
        self._opened_at = None

    def call(self, func: Callable[P, R], *args: P.args, **kwargs: P.kwargs) -> R:
        """Execute ``func(*args, **kwargs)`` under circuit-breaker protection."""
        current_state = self.state
        if current_state == "open":
            raise CircuitOpenError("Circuit breaker is open")
        try:
            result = func(*args, **kwargs)
        except Exception:
            self._failures += 1
            if current_state == "half_open" or self._failures >= self.failure_threshold:
                self._opened_at = self._clock()
            raise
        self.reset()
        return result


@dataclass(slots=True)
class CapturedOutput:
    """Buffers captured by :func:`capture_output`."""

    _stdout: io.StringIO = field(default_factory=io.StringIO)
    _stderr: io.StringIO = field(default_factory=io.StringIO)

    @property
    def stdout(self) -> str:
        """Captured standard output text."""
        return self._stdout.getvalue()

    @property
    def stderr(self) -> str:
        """Captured standard error text."""
        return self._stderr.getvalue()


@contextmanager
def capture_output() -> Iterator[CapturedOutput]:
    """Capture ``sys.stdout`` and ``sys.stderr`` inside a ``with`` block."""
    captured = CapturedOutput()
    with redirect_stdout(captured._stdout), redirect_stderr(captured._stderr):
        yield captured


class JsonLogFormatter(logging.Formatter):
    """Structured single-line JSON formatter for Python :mod:`logging` records."""

    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, Any] = {
            "timestamp": datetime.fromtimestamp(record.created, tz=timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        if record.exc_info:
            payload["exception"] = self.formatException(record.exc_info)
        return json.dumps(payload, ensure_ascii=False)


def get_env_prefix(
    prefix: str,
    *,
    strip_prefix: bool = True,
    lowercase_keys: bool = False,
) -> dict[str, str]:
    """Return environment variables whose names start with ``prefix``."""
    if not prefix:
        raise ValueError("prefix must not be empty")
    result: dict[str, str] = {}
    for key, value in sorted(os.environ.items()):
        if key.startswith(prefix):
            out_key = key[len(prefix) :] if strip_prefix else key
            if lowercase_keys:
                out_key = out_key.lower()
            result[out_key] = value
    return result


def memory_size_bytes(obj: object) -> int:
    """Recursively estimate the in-memory footprint in bytes for containers and objects."""
    seen: set[int] = set()
    stack: list[object] = [obj]
    total = 0

    while stack:
        current = stack.pop()
        obj_id = id(current)
        if obj_id in seen:
            continue
        seen.add(obj_id)
        total += sys.getsizeof(current)
        if isinstance(current, dict):
            stack.extend(current.keys())
            stack.extend(current.values())
        elif isinstance(current, (list, tuple, set, frozenset)):
            stack.extend(current)
    return total


@contextmanager
def temp_env(updates: Mapping[str, str | None]) -> Iterator[None]:
    """Temporarily apply environment variable ``updates`` inside a ``with`` block.

    Keys mapped to ``None`` are temporarily unset; original values are restored on exit.
    """
    previous = {key: os.environ.get(key) for key in updates}
    for key, value in updates.items():
        if value is None:
            os.environ.pop(key, None)
        else:
            os.environ[key] = value
    try:
        yield
    finally:
        for key, old_val in previous.items():
            if old_val is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = old_val


_WARNED_MESSAGES: set[tuple[type[Warning], str]] = set()


def warn_once(
    message: str,
    *,
    category: type[Warning] = UserWarning,
    stacklevel: int = 2,
) -> bool:
    """Emit ``warnings.warn`` at most once per ``(category, message)`` pair.

    Returns ``True`` when the warning is emitted and ``False`` when suppressed.
    """
    key = (category, message)
    if key in _WARNED_MESSAGES:
        return False
    _WARNED_MESSAGES.add(key)
    warnings.warn(message, category=category, stacklevel=stacklevel)
    return True


def require_env(name: str) -> str:
    """Return non-empty environment variable ``name`` or raise ``RuntimeError``."""
    value = os.environ.get(name)
    if value is None or not value.strip():
        raise RuntimeError(f"Required environment variable {name!r} is missing or empty")
    return value


def env_flag(name: str, *, default: bool = False) -> bool:
    """Parse boolean environment variable ``name``, returning ``default`` if unset."""
    raw = os.environ.get(name)
    if raw is None:
        return default
    normalized = raw.strip().lower()
    if normalized in _TRUTHY:
        return True
    if normalized in _FALSY:
        return False
    raise ValueError(f"Invalid boolean value for {name!r}: {raw!r}")


def format_exception_short(exc: BaseException) -> str:
    """Format ``exc`` concisely as ``'ExceptionType: message'`` (or just type name)."""
    name = type(exc).__name__
    msg = str(exc)
    return f"{name}: {msg}" if msg else name


def python_version_tuple() -> tuple[int, int, int]:
    """Return the running Python interpreter version as ``(major, minor, micro)``."""
    info = sys.version_info
    return (info.major, info.minor, info.micro)


def is_env_set(name: str) -> bool:
    """Return ``True`` if environment variable ``name`` is set and non-empty."""
    return bool(os.environ.get(name))


def env_int(name: str, *, default: int | None = None) -> int:
    """Parse integer environment variable ``name``, or return ``default`` if unset.

    Raises:
        RuntimeError: If ``name`` is unset and ``default is None``.
        ValueError: If the environment value is not a valid base-10 integer.
    """
    raw = os.environ.get(name)
    if raw is None:
        if default is not None:
            return default
        raise RuntimeError(f"Required environment variable {name!r} is missing")
    return int(raw.strip(), 10)


def env_float(name: str, *, default: float | None = None) -> float:
    """Parse float environment variable ``name``, or return ``default`` if unset.

    Raises:
        RuntimeError: If ``name`` is unset and ``default is None``.
        ValueError: If the environment value is not a finite float.
    """
    raw = os.environ.get(name)
    if raw is None:
        if default is not None:
            return default
        raise RuntimeError(f"Required environment variable {name!r} is missing")
    return float(raw.strip())


def env_list(
    name: str,
    *,
    sep: str = ",",
    default: list[str] | None = None,
) -> list[str]:
    """Parse delimited environment variable ``name`` into stripped non-empty strings."""
    raw = os.environ.get(name)
    if raw is None:
        return list(default) if default is not None else []
    return [part.strip() for part in raw.split(sep) if part.strip()]


def env_or_default(name: str, default: str = "") -> str:
    """Return environment variable ``name`` if set and non-empty, else ``default``."""
    val = os.environ.get(name)
    return val if val else default


def is_ci_env() -> bool:
    """Return ``True`` if common CI environment variables (``CI``, ``GITHUB_ACTIONS``) are set."""
    return is_env_set("CI") or is_env_set("GITHUB_ACTIONS")


def is_windows_os() -> bool:
    """Return ``True`` if running on Windows (``sys.platform == 'win32'``)."""
    return sys.platform == "win32"


def is_posix_os() -> bool:
    """Return ``True`` if running on a POSIX operating system (``os.name == 'posix'``)."""
    return os.name == "posix"


def python_major_minor() -> tuple[int, int]:
    """Return the running Python interpreter ``(major, minor)`` version tuple."""
    info = sys.version_info
    return (info.major, info.minor)


def format_elapsed(seconds: float) -> str:
    """Format elapsed ``seconds`` concisely as ``ms``, ``s``, or ``Xm Ys``.

    Raises:
        ValueError: If ``seconds < 0``.
    """
    if seconds < 0:
        raise ValueError("seconds must be non-negative")
    if seconds < 1.0:
        return f"{seconds * 1000:.0f}ms"
    if seconds < 60.0:
        return f"{seconds:.2f}s"
    mins, rem = divmod(int(seconds), 60)
    return f"{mins}m {rem}s"


def is_debug_env() -> bool:
    """Return ``True`` if ``DEBUG`` is truthy or ``ENV`` is ``dev``/``development``/``debug``."""
    if env_flag("DEBUG", default=False):
        return True
    return os.environ.get("ENV", "").strip().lower() in {"dev", "development", "debug"}


def is_macos_os() -> bool:
    """Return ``True`` if running on macOS (``sys.platform == 'darwin'``)."""
    return sys.platform == "darwin"


def is_linux_os() -> bool:
    """Return ``True`` if running on Linux (``sys.platform.startswith('linux')``)."""
    return sys.platform.startswith("linux")


def env_or_none(name: str) -> str | None:
    """Return stripped environment variable ``name`` if non-empty, else ``None``."""
    raw = os.environ.get(name)
    if raw is None or not raw.strip():
        return None
    return raw.strip()


def env_bool_or_none(name: str) -> bool | None:
    """Parse boolean environment variable ``name``, returning ``None`` if unset."""
    if name not in os.environ:
        return None
    return env_flag(name)


def is_interactive_tty() -> bool:
    """Return ``True`` if both ``sys.stdin`` and ``sys.stdout`` are attached to a TTY."""
    return sys.stdin.isatty() and sys.stdout.isatty()


def is_debugger_attached() -> bool:
    """Return True if a Python trace function (debugger) is currently active."""
    return sys.gettrace() is not None


def is_frozen_binary() -> bool:
    """Return True if running inside a frozen executable (e.g. PyInstaller)."""
    return bool(getattr(sys, "frozen", False))


def is_windows_platform() -> bool:
    """Return True if the current OS platform is Windows."""
    return sys.platform.startswith("win")


def is_linux_platform() -> bool:
    """Return True if the current OS platform is Linux."""
    return sys.platform.startswith("linux")


def is_macos_platform() -> bool:
    """Return True if the current OS platform is macOS (Darwin)."""
    return sys.platform == "darwin"
