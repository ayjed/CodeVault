"""Date, time, and duration helper utilities."""

from __future__ import annotations

import calendar
import math
import re
from collections.abc import Iterable, Iterator
from datetime import date, datetime, time, timedelta, timezone
from decimal import ROUND_HALF_EVEN, Decimal, localcontext

_DATE_ONLY_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
_ISO_FRAC_RE = re.compile(r"^(\d{4}-\d{2}-\d{2}[Tt ]\d{2}:\d{2}:\d{2})\.(\d+)(.*)$")
_DURATION_TOKEN_RE = re.compile(r"(\d+(?:\.\d+)?)\s*(ms|s|m|h|d|w)", re.IGNORECASE)
_DURATION_UNITS = {
    "ms": 1_000,
    "s": 1_000_000,
    "m": 60_000_000,
    "h": 3_600_000_000,
    "d": 86_400_000_000,
    "w": 604_800_000_000,
}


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
    if _DATE_ONLY_RE.match(cleaned):
        parsed_date = date.fromisoformat(cleaned)
        dt = datetime(parsed_date.year, parsed_date.month, parsed_date.day)
        return dt.replace(tzinfo=timezone.utc) if assume_utc else dt

    if cleaned.endswith(("Z", "z")):
        cleaned = f"{cleaned[:-1]}+00:00"
    if len(cleaned) > 10 and cleaned[10] == "t":
        cleaned = f"{cleaned[:10]}T{cleaned[11:]}"
    if frac_match := _ISO_FRAC_RE.match(cleaned):
        prefix, frac, suffix = frac_match.groups()
        cleaned = f"{prefix}.{(frac + '000000')[:6]}{suffix}"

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
    if not math.isfinite(seconds) or seconds < 0:
        raise ValueError("seconds must be finite and non-negative")

    total_millis = round(seconds * 1000)
    if total_millis == 0:
        return "0s" if compact else "0 seconds"

    total_seconds, remainder_ms = divmod(total_millis, 1000)
    if total_seconds == 0:
        if compact:
            return f"{remainder_ms}ms"
        unit = "millisecond" if remainder_ms == 1 else "milliseconds"
        return f"{remainder_ms} {unit}"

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

    thresholds: tuple[tuple[int, str], ...] = (
        (31_536_000, "year"),
        (2_592_000, "month"),
        (604_800, "week"),
        (86_400, "day"),
        (3_600, "hour"),
        (60, "minute"),
    )

    for unit_seconds, label in thresholds:
        if abs_seconds >= unit_seconds:
            count = int(abs_seconds // unit_seconds)
            unit_name = label
            break
    else:
        count = int(abs_seconds)
        unit_name = "second"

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


def start_of_day(value: date | datetime) -> datetime:
    """Return midnight (``00:00:00``) for ``value``, preserving timezone if ``datetime``."""
    tz = value.tzinfo if isinstance(value, datetime) else None
    return datetime.combine(value, time.min, tzinfo=tz)


def end_of_day(value: date | datetime) -> datetime:
    """Return the last microsecond (``23:59:59.999999``) for ``value``, preserving timezone."""
    tz = value.tzinfo if isinstance(value, datetime) else None
    return datetime.combine(value, time.max, tzinfo=tz)


def month_bounds(year: int, month: int) -> tuple[date, date]:
    """Return ``(first_day, last_day)`` dates for the given ``year`` and ``month``.

    Example:
        >>> month_bounds(2024, 2)
        (datetime.date(2024, 2, 1), datetime.date(2024, 2, 29))
    """
    _, last_day = calendar.monthrange(year, month)
    return date(year, month, 1), date(year, month, last_day)


def parse_duration(text: str) -> timedelta:
    """Parse a compact duration string (e.g. ``'1h 30m 500ms'``) into a ``timedelta``.

    Supports units ``w``, ``d``, ``h``, ``m``, ``s``, and ``ms``.

    Raises:
        ValueError: If ``text`` is empty, contains invalid tokens, or exceeds the
            range supported by :class:`datetime.timedelta`.

    Example:
        >>> parse_duration("1h 30m").total_seconds()
        5400.0
    """
    stripped = text.strip()
    if not stripped:
        raise ValueError("Duration string must not be empty")

    pos = 0
    with localcontext() as context:
        context.prec = len(stripped) + 20
        total_microseconds = Decimal(0)
        for match in _DURATION_TOKEN_RE.finditer(stripped):
            gap = stripped[pos : match.start()]
            if gap.strip():
                raise ValueError(f"Invalid duration segment {gap!r} in {text!r}")
            amount_str, unit = match.groups()
            total_microseconds += Decimal(amount_str) * _DURATION_UNITS[unit.lower()]
            pos = match.end()

        trailing = stripped[pos:]
        if trailing.strip() or pos == 0:
            raise ValueError(f"Invalid duration format: {text!r}")
        rounded_microseconds = total_microseconds.quantize(Decimal("1"), rounding=ROUND_HALF_EVEN)

    try:
        return timedelta(microseconds=int(rounded_microseconds))
    except OverflowError as exc:
        raise ValueError("Duration exceeds the supported timedelta range") from exc


def business_days_between(start: date, end: date, *, inclusive: bool = False) -> int:
    """Count Monday-through-Friday business days between ``start`` and ``end`` in O(1) time.

    Returns a negative count if ``start > end`` (with ``inclusive=False``). When ``inclusive=True``,
    counts the number of weekdays in the closed interval ``[min(start, end), max(start, end)]``
    (signed negatively if ``start > end``).

    Example:
        >>> business_days_between(date(2026, 12, 18), date(2026, 12, 21))
        1
    """
    if start == end:
        return 1 if (inclusive and not is_weekend(start)) else 0

    sign = 1 if end >= start else -1
    lo, hi = (start, end) if start <= end else (end, start)
    span_days = (hi - lo).days + (1 if inclusive else 0)
    full_weeks, extra_days = divmod(span_days, 7)
    weekdays = full_weeks * 5
    start_wd = lo.weekday()
    for offset in range(extra_days):
        if (start_wd + offset) % 7 < 5:
            weekdays += 1
    return sign * weekdays


def start_of_week(day: date | datetime, *, week_start: int = 0) -> date:
    """Return the first ``date`` of the week containing ``day`` (``0=Monday .. 6=Sunday``)."""
    if not 0 <= week_start <= 6:
        raise ValueError("week_start must be between 0 (Monday) and 6 (Sunday)")
    base = day.date() if isinstance(day, datetime) else day
    offset = (base.weekday() - week_start) % 7
    return base - timedelta(days=offset)


def end_of_week(day: date | datetime, *, week_start: int = 0) -> date:
    """Return the last ``date`` of the week containing ``day``."""
    return start_of_week(day, week_start=week_start) + timedelta(days=6)


def quarter_of_date(day: date | datetime) -> int:
    """Return the calendar quarter (``1`` to ``4``) for ``day``."""
    return ((day.month - 1) // 3) + 1


def to_unix_timestamp(dt: datetime, *, assume_utc: bool = True) -> float:
    """Convert ``dt`` to a UTC Unix timestamp in seconds.

    If ``dt`` is naive and ``assume_utc=True``, treats ``dt`` as UTC rather than local time.
    """
    if dt.tzinfo is None:
        if not assume_utc:
            raise ValueError("Naive datetime requires assume_utc=True")
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc).timestamp()


def from_unix_timestamp(timestamp: float) -> datetime:
    """Convert a Unix timestamp in seconds into a timezone-aware UTC ``datetime``."""
    return datetime.fromtimestamp(timestamp, tz=timezone.utc)


def is_leap_year(year: int) -> bool:
    """Return ``True`` if ``year`` is a Gregorian leap year."""
    return calendar.isleap(year)


def days_in_month(year: int, month: int) -> int:
    """Return the number of days in ``month`` (1-12) of ``year``."""
    return calendar.monthrange(year, month)[1]


def is_business_day(day: date | datetime, *, holidays: Iterable[date] = ()) -> bool:
    """Return ``True`` if ``day`` is a weekday and not in ``holidays``."""
    base = day.date() if isinstance(day, datetime) else day
    return not is_weekend(base) and base not in set(holidays)


def age_in_years(birth_date: date, *, reference: date | None = None) -> int:
    """Calculate completed whole years from ``birth_date`` to ``reference`` (default today UTC).

    Raises:
        ValueError: If ``birth_date`` is after ``reference``.
    """
    ref = reference if reference is not None else utc_now().date()
    if birth_date > ref:
        raise ValueError("birth_date must not be in the future relative to reference")
    before_birthday = (ref.month, ref.day) < (birth_date.month, birth_date.day)
    return (ref.year - birth_date.year) - (1 if before_birthday else 0)


def _step_weekday(
    day: date | datetime,
    weekday: int,
    *,
    forward: bool,
    inclusive: bool,
) -> date:
    if not 0 <= weekday <= 6:
        raise ValueError(f"weekday must be in 0..6, got {weekday}")
    base = day.date() if isinstance(day, datetime) else day
    offset = (weekday - base.weekday()) % 7 if forward else (base.weekday() - weekday) % 7
    if offset == 0 and not inclusive:
        offset = 7
    return base + timedelta(days=offset if forward else -offset)


def next_weekday(day: date | datetime, weekday: int, *, inclusive: bool = False) -> date:
    """Return the next ``date`` falling on ``weekday`` (``0=Monday`` .. ``6=Sunday``).

    Raises:
        ValueError: If ``weekday`` is outside ``0..6``.

    Example:
        >>> next_weekday(date(2026, 12, 14), 4)
        datetime.date(2026, 12, 18)
    """
    return _step_weekday(day, weekday, forward=True, inclusive=inclusive)


def previous_weekday(day: date | datetime, weekday: int, *, inclusive: bool = False) -> date:
    """Return the previous ``date`` falling on ``weekday`` (``0=Monday`` .. ``6=Sunday``).

    Raises:
        ValueError: If ``weekday`` is outside ``0..6``.

    Example:
        >>> previous_weekday(date(2026, 12, 18), 0)
        datetime.date(2026, 12, 14)
    """
    return _step_weekday(day, weekday, forward=False, inclusive=inclusive)


def iter_months(start: date, end: date) -> Iterator[tuple[int, int]]:
    """Yield inclusive ``(year, month)`` pairs from ``start``'s month through ``end``'s month.

    Raises:
        ValueError: If ``(start.year, start.month) > (end.year, end.month)``.

    Example:
        >>> list(iter_months(date(2025, 11, 15), date(2026, 2, 1)))
        [(2025, 11), (2025, 12), (2026, 1), (2026, 2)]
    """
    start_ym = (start.year, start.month)
    end_ym = (end.year, end.month)
    if start_ym > end_ym:
        raise ValueError("start month must not be after end month")
    year, month = start_ym
    while (year, month) <= end_ym:
        yield (year, month)
        if month == 12:
            year += 1
            month = 1
        else:
            month += 1


def quarter_bounds(year: int, quarter: int) -> tuple[date, date]:
    """Return inclusive ``(start_date, end_date)`` for ``quarter`` (1-4) in ``year``.

    Raises:
        ValueError: If ``quarter`` is not between 1 and 4.

    Example:
        >>> quarter_bounds(2026, 2)
        (datetime.date(2026, 4, 1), datetime.date(2026, 6, 30))
    """
    if not 1 <= quarter <= 4:
        raise ValueError(f"quarter must be in 1..4, got {quarter}")
    start_month = (quarter - 1) * 3 + 1
    end_month = start_month + 2
    return (
        date(year, start_month, 1),
        date(year, end_month, days_in_month(year, end_month)),
    )


def _to_date(value: date | datetime) -> date:
    return value.date() if isinstance(value, datetime) else value


def is_same_day(a: date | datetime, b: date | datetime) -> bool:
    """Return ``True`` if ``a`` and ``b`` fall on the same calendar date."""
    return _to_date(a) == _to_date(b)


def is_same_month(a: date | datetime, b: date | datetime) -> bool:
    """Return ``True`` if ``a`` and ``b`` fall in the same ``(year, month)``."""
    da, db = _to_date(a), _to_date(b)
    return da.year == db.year and da.month == db.month


def add_months(day: date, months: int) -> date:
    """Shift ``day`` by ``months`` calendar months, clamping day-of-month if needed.

    Example:
        >>> add_months(date(2026, 1, 31), 1)
        datetime.date(2026, 2, 28)
    """
    total_months = (day.year * 12 + (day.month - 1)) + months
    year, month_zero = divmod(total_months, 12)
    month = month_zero + 1
    clamped_day = min(day.day, days_in_month(year, month))
    return date(year, month, clamped_day)


def is_first_day_of_month(day: date | datetime) -> bool:
    """Return ``True`` if ``day`` falls on the 1st of its month."""
    return _to_date(day).day == 1


def is_last_day_of_month(day: date | datetime) -> bool:
    """Return ``True`` if ``day`` falls on the final day of its month."""
    base = _to_date(day)
    return base.day == days_in_month(base.year, base.month)


def is_weekday(day: date | datetime) -> bool:
    """Return ``True`` if ``day`` falls on Monday through Friday."""
    return _to_date(day).weekday() < 5


def weekday_name(day: date | datetime, *, short: bool = False) -> str:
    """Return the English weekday name for ``day`` (full or 3-letter abbreviation)."""
    idx = _to_date(day).weekday()
    return calendar.day_abbr[idx] if short else calendar.day_name[idx]


def days_until(target: date, *, reference: date | None = None) -> int:
    """Return signed day count from ``reference`` (default today UTC) to ``target``."""
    ref = reference if reference is not None else utc_now().date()
    return (target - ref).days


def is_same_year(a: date | datetime, b: date | datetime) -> bool:
    """Return ``True`` if ``a`` and ``b`` fall in the same calendar year."""
    return _to_date(a).year == _to_date(b).year


def start_of_month(day: date | datetime) -> date:
    """Return the first calendar date of ``day``'s month."""
    base = _to_date(day)
    return date(base.year, base.month, 1)


def end_of_month(day: date | datetime) -> date:
    """Return the last calendar date of ``day``'s month."""
    base = _to_date(day)
    return date(base.year, base.month, days_in_month(base.year, base.month))


def is_leap_day(day: date | datetime) -> bool:
    """Return ``True`` if ``day`` is February 29."""
    base = _to_date(day)
    return base.month == 2 and base.day == 29


def days_in_year(year: int) -> int:
    """Return ``366`` for leap years and ``365`` for common years."""
    return 366 if is_leap_year(year) else 365


def is_morning(dt: datetime) -> bool:
    """Return ``True`` if ``dt``'s hour is before 12:00."""
    return dt.hour < 12


def is_afternoon(dt: datetime) -> bool:
    """Return ``True`` if ``dt``'s hour is 12:00 or later."""
    return dt.hour >= 12


def week_of_year(day: date | datetime) -> int:
    """Return the ISO-8601 week number (1..53) for ``day``."""
    return _to_date(day).isocalendar().week


def is_dst_active(dt: datetime) -> bool:
    """Return ``True`` if Daylight Saving Time is active on ``dt``."""
    return bool(dt.dst())


def is_weekend_or_holiday(
    day: date | datetime,
    *,
    holidays: Iterable[date] = (),
) -> bool:
    """Return ``True`` if ``day`` is a weekend or appears in ``holidays``."""
    return not is_business_day(day, holidays=holidays)


def is_past_date(day: date, *, reference: date | None = None) -> bool:
    """Return ``True`` if ``day`` is strictly before ``reference`` (default today UTC)."""
    ref = reference if reference is not None else utc_now().date()
    return day < ref


def is_future_date(day: date, *, reference: date | None = None) -> bool:
    """Return ``True`` if ``day`` is strictly after ``reference`` (default today UTC)."""
    ref = reference if reference is not None else utc_now().date()
    return day > ref


def is_same_quarter(a: date | datetime, b: date | datetime) -> bool:
    """Return ``True`` if ``a`` and ``b`` fall in the same calendar year and quarter."""
    da, db = _to_date(a), _to_date(b)
    return da.year == db.year and quarter_of_date(da) == quarter_of_date(db)


def days_since(past: date, *, reference: date | None = None) -> int:
    """Return signed day count from ``past`` to ``reference`` (default today UTC)."""
    ref = reference if reference is not None else utc_now().date()
    return (ref - past).days


def is_valid_date_parts(year: int, month: int, day: int) -> bool:
    """Return ``True`` if ``(year, month, day)`` forms a valid Gregorian calendar date."""
    try:
        date(year, month, day)
        return True
    except ValueError:
        return False


def next_month_start(day: date | datetime) -> date:
    """Return the first day of the calendar month following ``day``."""
    base = _to_date(day)
    if base.month == 12:
        return date(base.year + 1, 1, 1)
    return date(base.year, base.month + 1, 1)


def previous_month_start(day: date | datetime) -> date:
    """Return the first day of the calendar month preceding ``day``."""
    base = _to_date(day)
    if base.month == 1:
        return date(base.year - 1, 12, 1)
    return date(base.year, base.month - 1, 1)


def is_valid_iso_date_str(value: str) -> bool:
    """Return ``True`` if ``value`` parses as an ISO-8601 ``YYYY-MM-DD`` date."""
    if not _DATE_ONLY_RE.match(value):
        return False
    try:
        date.fromisoformat(value)
        return True
    except ValueError:
        return False


def year_bounds(year: int) -> tuple[date, date]:
    """Return inclusive ``(Jan 1, Dec 31)`` dates for ``year``."""
    return (date(year, 1, 1), date(year, 12, 31))


def days_left_in_month(day: date | datetime) -> int:
    """Return the number of days remaining in ``day``'s month after ``day``."""
    base = _to_date(day)
    return days_in_month(base.year, base.month) - base.day


def iter_weekdays(start: date, end: date) -> Iterator[date]:
    """Yield inclusive Monday-through-Friday dates from ``start`` to ``end``.

    Raises:
        ValueError: If ``start > end``.
    """
    if start > end:
        raise ValueError("start must not be after end")
    curr = start
    while curr <= end:
        if curr.weekday() < 5:
            yield curr
        curr += timedelta(days=1)


def is_end_of_quarter(day: date | datetime) -> bool:
    """Return ``True`` if ``day`` is the final calendar day of its quarter."""
    base = _to_date(day)
    _, q_end = quarter_bounds(base.year, quarter_of_date(base))
    return base == q_end


def is_start_of_quarter(day: date | datetime) -> bool:
    """Return ``True`` if ``day`` is the first calendar day of its quarter."""
    base = _to_date(day)
    q_start, _ = quarter_bounds(base.year, quarter_of_date(base))
    return base == q_start


def is_leap_year_date(day: date | datetime) -> bool:
    """Return ``True`` if ``day`` falls in a Gregorian leap year."""
    return is_leap_year(_to_date(day).year)


def is_same_week(a: date | datetime, b: date | datetime) -> bool:
    """Return ``True`` if ``a`` and ``b`` fall in the same ISO-8601 week."""
    iso_a = _to_date(a).isocalendar()
    iso_b = _to_date(b).isocalendar()
    return iso_a.year == iso_b.year and iso_a.week == iso_b.week


def is_same_decade(a: date | datetime, b: date | datetime) -> bool:
    """Return ``True`` if ``a`` and ``b`` fall in the same 10-year calendar decade."""
    return (_to_date(a).year // 10) == (_to_date(b).year // 10)


def is_same_month_and_day(a: date | datetime, b: date | datetime) -> bool:
    """Return ``True`` if ``a`` and ``b`` share the same month and day (ignoring year)."""
    da, db = _to_date(a), _to_date(b)
    return da.month == db.month and da.day == db.day


def is_first_day_of_year(d: date) -> bool:
    """Return True if *d* is January 1st."""
    return d.month == 1 and d.day == 1


def is_last_day_of_year(d: date) -> bool:
    """Return True if *d* is December 31st."""
    return d.month == 12 and d.day == 31


def iso_week_bounds(year: int, week: int) -> tuple[date, date]:
    """Return inclusive ``(Monday, Sunday)`` dates for ISO-8601 ``(year, week)``."""
    monday = date.fromisocalendar(year, week, 1)
    sunday = date.fromisocalendar(year, week, 7)
    return (monday, sunday)
