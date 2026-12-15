"""Date, time, and duration helper utilities."""

from __future__ import annotations

from datetime import date, datetime, timedelta, timezone


def utc_now() -> datetime:
    """Return the current timezone-aware UTC ``datetime``.

    Example:
        >>> dt = utc_now()
        >>> dt.tzinfo is timezone.utc
        True
    """
    return datetime.now(timezone.utc)


def parse_iso_datetime(value: str, *, assume_utc: bool = False) -> datetime:
    """Parse an ISO-8601 datetime string, including trailing ``Z`` UTC markers.

    Args:
        value: ISO-8601 formatted datetime string.
        assume_utc: Attach ``timezone.utc`` if the parsed datetime is naive.

    Raises:
        ValueError: If ``value`` is not a valid ISO-8601 datetime string.

    Example:
        >>> parse_iso_datetime("2026-03-01T12:30:00Z").tzinfo
        datetime.timezone.utc
    """
    cleaned = value.strip()
    if not cleaned:
        raise ValueError("ISO datetime string must not be empty")
    if cleaned.endswith(("Z", "z")):
        cleaned = f"{cleaned[:-1]}+00:00"
    dt = datetime.fromisoformat(cleaned)
    if dt.tzinfo is None and assume_utc:
        return dt.replace(tzinfo=timezone.utc)
    return dt


def format_duration(seconds: float, *, compact: bool = True) -> str:
    """Format a duration in seconds into a human-readable string.

    Args:
        seconds: Non-negative duration in seconds.
        compact: Use compact labels (``1h 2m 3s``) vs verbose labels (``1 hour 2 minutes``).

    Raises:
        ValueError: If ``seconds`` is negative.

    Example:
        >>> format_duration(3665)
        '1h 1m 5s'
    """
    if seconds < 0:
        raise ValueError("seconds must be non-negative")
    if seconds == 0:
        return "0s" if compact else "0 seconds"
    if seconds < 1:
        ms = round(seconds * 1000)
        if compact:
            return f"{ms}ms"
        unit = "millisecond" if ms == 1 else "milliseconds"
        return f"{ms} {unit}"

    total_seconds = int(seconds)
    remainder_ms = round((seconds - total_seconds) * 1000)

    days, rem = divmod(total_seconds, 86_400)
    hours, rem = divmod(rem, 3_600)
    minutes, secs = divmod(rem, 60)

    parts: list[str] = []
    units = [
        (days, "d", "day"),
        (hours, "h", "hour"),
        (minutes, "m", "minute"),
        (secs, "s", "second"),
    ]
    for amount, short_unit, long_unit in units:
        if amount:
            if compact:
                parts.append(f"{amount}{short_unit}")
            else:
                suffix = "" if amount == 1 else "s"
                parts.append(f"{amount} {long_unit}{suffix}")

    if remainder_ms and not days and not hours:
        if compact:
            parts.append(f"{remainder_ms}ms")
        else:
            suffix = "" if remainder_ms == 1 else "s"
            parts.append(f"{remainder_ms} millisecond{suffix}")

    return " ".join(parts)


def humanize_timedelta(delta: timedelta) -> str:
    """Convert a ``timedelta`` into a relative phrase (e.g. ``'5 minutes ago'``).

    Positive deltas represent future intervals; negative deltas represent past intervals.

    Example:
        >>> humanize_timedelta(timedelta(minutes=-5))
        '5 minutes ago'
    """
    total_seconds = delta.total_seconds()
    abs_seconds = abs(total_seconds)
    if abs_seconds < 5:
        return "just now"

    thresholds: list[tuple[int, str]] = [
        (31_536_000, "year"),
        (2_592_000, "month"),
        (604_800, "week"),
        (86_400, "day"),
        (3_600, "hour"),
        (60, "minute"),
        (1, "second"),
    ]

    unit_name = "second"
    count = int(abs_seconds)
    for unit_seconds, label in thresholds:
        if abs_seconds >= unit_seconds:
            count = int(abs_seconds // unit_seconds)
            unit_name = label
            break

    plural = "" if count == 1 else "s"
    phrase = f"{count} {unit_name}{plural}"
    return f"in {phrase}" if total_seconds > 0 else f"{phrase} ago"


def is_weekend(day: date | datetime) -> bool:
    """Return ``True`` if ``day`` falls on Saturday or Sunday.

    Example:
        >>> is_weekend(date(2026, 12, 19))
        True
    """
    return day.weekday() >= 5


def add_business_days(start: date, days: int) -> date:
    """Add (or subtract if negative) ``days`` Monday-through-Friday business days to ``start``.

    Example:
        >>> add_business_days(date(2026, 12, 18), 1)
        datetime.date(2026, 12, 21)
    """
    if days == 0:
        return start
    step = 1 if days > 0 else -1
    remaining = abs(days)
    current = start
    while remaining > 0:
        current += timedelta(days=step)
        if not is_weekend(current):
            remaining -= 1
    return current


def date_range(
    start: date,
    end: date,
    *,
    step_days: int = 1,
    inclusive: bool = True,
) -> list[date]:
    """Generate a list of ``date`` objects from ``start`` to ``end``.

    Raises:
        ValueError: If ``step_days == 0`` or direction mismatches ``start`` and ``end``.

    Example:
        >>> date_range(date(2026, 1, 1), date(2026, 1, 3))
        [datetime.date(2026, 1, 1), datetime.date(2026, 1, 2), datetime.date(2026, 1, 3)]
    """
    if step_days == 0:
        raise ValueError("step_days must be non-zero")
    if step_days > 0 and start > end:
        raise ValueError("start must not be after end when step_days is positive")
    if step_days < 0 and start < end:
        raise ValueError("start must not be before end when step_days is negative")

    dates: list[date] = []
    current = start
    delta = timedelta(days=step_days)
    while (current <= end if inclusive else current < end) if step_days > 0 else (
        current >= end if inclusive else current > end
    ):
        dates.append(current)
        current += delta
    return dates
