from __future__ import annotations

from datetime import date, datetime, timedelta, timezone

import pytest

from codevault.dates import (
    add_business_days,
    add_months,
    age_in_years,
    business_days_between,
    date_range,
    days_in_month,
    days_in_year,
    days_left_in_month,
    days_since,
    days_until,
    end_of_day,
    end_of_month,
    end_of_week,
    format_duration,
    from_unix_timestamp,
    humanize_timedelta,
    is_afternoon,
    is_business_day,
    is_dst_active,
    is_end_of_quarter,
    is_first_day_of_month,
    is_first_day_of_year,
    is_future_date,
    is_last_day_of_month,
    is_last_day_of_year,
    is_leap_day,
    is_leap_year,
    is_leap_year_date,
    is_morning,
    is_past_date,
    is_same_day,
    is_same_decade,
    is_same_month,
    is_same_month_and_day,
    is_same_quarter,
    is_same_week,
    is_same_year,
    is_start_of_quarter,
    is_valid_date_parts,
    is_valid_iso_date_str,
    is_weekday,
    is_weekend,
    is_weekend_or_holiday,
    iso_week_bounds,
    iter_months,
    iter_weekdays,
    month_bounds,
    next_month_start,
    next_weekday,
    parse_duration,
    parse_iso_datetime,
    previous_month_start,
    previous_weekday,
    quarter_bounds,
    quarter_of_date,
    start_of_day,
    start_of_month,
    start_of_week,
    to_unix_timestamp,
    utc_now,
    week_of_year,
    weekday_name,
    year_bounds,
)


def test_utc_now() -> None:
    now = utc_now()
    assert now.tzinfo is timezone.utc


def test_parse_iso_datetime() -> None:
    dt_z = parse_iso_datetime("2026-03-01T12:30:00Z")
    assert dt_z == datetime(2026, 3, 1, 12, 30, 0, tzinfo=timezone.utc)

    dt_frac = parse_iso_datetime("2026-03-01t12:30:00.5z")
    assert dt_frac == datetime(2026, 3, 1, 12, 30, 0, 500_000, tzinfo=timezone.utc)

    dt_date_only = parse_iso_datetime("2026-03-01", assume_utc=True)
    assert dt_date_only == datetime(2026, 3, 1, 0, 0, 0, tzinfo=timezone.utc)

    dt_naive = parse_iso_datetime("2026-03-01T12:30:00")
    assert dt_naive.tzinfo is None

    dt_assumed = parse_iso_datetime("2026-03-01T12:30:00", assume_utc=True)
    assert dt_assumed.tzinfo is timezone.utc

    with pytest.raises(ValueError, match="empty"):
        parse_iso_datetime("   ")


def test_format_duration() -> None:
    assert format_duration(0) == "0s"
    assert format_duration(0, compact=False) == "0 seconds"
    assert format_duration(0.25) == "250ms"
    assert format_duration(0.9999) == "1s"
    assert format_duration(1.9999) == "2s"
    assert format_duration(0.001, compact=False) == "1 millisecond"
    assert format_duration(1.001, compact=False) == "1 second 1 millisecond"
    assert format_duration(1.25, compact=False) == "1 second 250 milliseconds"
    assert format_duration(3665) == "1h 1m 5s"
    assert format_duration(3665, compact=False) == "1 hour 1 minute 5 seconds"
    assert format_duration(90061) == "1d 1h 1m 1s"
    assert format_duration(1.5) == "1s 500ms"
    with pytest.raises(ValueError, match="non-negative"):
        format_duration(-1)
    with pytest.raises(ValueError, match="finite"):
        format_duration(float("nan"))
    with pytest.raises(ValueError, match="finite"):
        format_duration(float("inf"))


def test_humanize_timedelta() -> None:
    assert humanize_timedelta(timedelta(seconds=2)) == "just now"
    assert humanize_timedelta(timedelta(seconds=-4)) == "just now"
    assert humanize_timedelta(timedelta(seconds=10)) == "in 10 seconds"
    assert humanize_timedelta(timedelta(minutes=-5)) == "5 minutes ago"
    assert humanize_timedelta(timedelta(hours=1)) == "in 1 hour"
    assert humanize_timedelta(timedelta(days=2)) == "in 2 days"
    assert humanize_timedelta(timedelta(days=-400)) == "1 year ago"


def test_is_weekend_and_add_business_days() -> None:
    friday = date(2026, 12, 18)
    saturday = date(2026, 12, 19)
    sunday = date(2026, 12, 20)
    monday = date(2026, 12, 21)

    assert not is_weekend(friday)
    assert is_weekend(saturday)
    assert is_weekend(sunday)
    assert add_business_days(friday, 0) == friday
    assert add_business_days(friday, 1) == monday
    assert add_business_days(monday, -1) == friday
    assert add_business_days(saturday, 1) == monday


def test_date_range() -> None:
    assert date_range(date(2026, 1, 1), date(2026, 1, 3)) == [
        date(2026, 1, 1),
        date(2026, 1, 2),
        date(2026, 1, 3),
    ]
    assert date_range(date(2026, 1, 1), date(2026, 1, 3), inclusive=False) == [
        date(2026, 1, 1),
        date(2026, 1, 2),
    ]
    assert date_range(date(2026, 1, 5), date(2026, 1, 1), step_days=-2) == [
        date(2026, 1, 5),
        date(2026, 1, 3),
        date(2026, 1, 1),
    ]
    with pytest.raises(ValueError, match="non-zero"):
        date_range(date(2026, 1, 1), date(2026, 1, 2), step_days=0)
    with pytest.raises(ValueError, match="after"):
        date_range(date(2026, 1, 5), date(2026, 1, 1), step_days=1)
    with pytest.raises(ValueError, match="before"):
        date_range(date(2026, 1, 1), date(2026, 1, 5), step_days=-1)


def test_day_and_month_bounds() -> None:
    day = date(2026, 5, 10)
    assert start_of_day(day) == datetime(2026, 5, 10, 0, 0, 0)
    assert end_of_day(day) == datetime(2026, 5, 10, 23, 59, 59, 999999)

    aware = datetime(2026, 5, 10, 14, 30, tzinfo=timezone.utc)
    assert start_of_day(aware) == datetime(2026, 5, 10, 0, 0, 0, tzinfo=timezone.utc)
    assert end_of_day(aware) == datetime(2026, 5, 10, 23, 59, 59, 999999, tzinfo=timezone.utc)

    assert month_bounds(2024, 2) == (date(2024, 2, 1), date(2024, 2, 29))
    assert month_bounds(2026, 2) == (date(2026, 2, 1), date(2026, 2, 28))
    with pytest.raises(ValueError):
        month_bounds(2026, 13)


def test_parse_duration() -> None:
    assert parse_duration("1h 30m") == timedelta(hours=1, minutes=30)
    assert parse_duration("2w 1d 500ms") == timedelta(weeks=2, days=1, milliseconds=500)
    assert parse_duration("1.5m") == timedelta(seconds=90)
    assert parse_duration("45s") == timedelta(seconds=45)
    assert parse_duration("999999999d") == timedelta(days=999_999_999)
    assert parse_duration("999999999d 23h 59m 59.999999s") == timedelta.max
    with pytest.raises(ValueError, match="empty"):
        parse_duration("   ")
    with pytest.raises(ValueError, match="Invalid"):
        parse_duration("abc")
    with pytest.raises(ValueError, match="Invalid"):
        parse_duration("10m extra")
    with pytest.raises(ValueError, match="timedelta range"):
        parse_duration("999999999999999999999999999999999999999999999s")
    with pytest.raises(ValueError, match="timedelta range"):
        parse_duration("1000000000d")


def test_business_days_between() -> None:
    friday = date(2026, 12, 18)
    saturday = date(2026, 12, 19)
    monday = date(2026, 12, 21)
    next_friday = date(2026, 12, 25)

    assert business_days_between(friday, monday) == 1
    assert business_days_between(friday, monday, inclusive=True) == 2
    assert business_days_between(monday, friday) == -1
    assert business_days_between(friday, next_friday) == 5
    assert business_days_between(friday, friday) == 0
    assert business_days_between(friday, friday, inclusive=True) == 1
    assert business_days_between(saturday, saturday, inclusive=True) == 0


def test_week_bounds_and_quarter() -> None:
    wed = datetime(2026, 12, 16, 10, 0)
    assert start_of_week(wed) == date(2026, 12, 14)
    assert end_of_week(wed) == date(2026, 12, 20)
    assert start_of_week(date(2026, 12, 16), week_start=6) == date(2026, 12, 13)
    assert quarter_of_date(date(2026, 1, 1)) == 1
    assert quarter_of_date(date(2026, 4, 15)) == 2
    assert quarter_of_date(date(2026, 9, 30)) == 3
    assert quarter_of_date(wed) == 4
    with pytest.raises(ValueError, match="week_start"):
        start_of_week(wed, week_start=7)


def test_unix_timestamp_roundtrip() -> None:
    dt = datetime(2026, 1, 1, 0, 0, 0, tzinfo=timezone.utc)
    ts = to_unix_timestamp(dt)
    assert from_unix_timestamp(ts) == dt
    assert to_unix_timestamp(datetime(2026, 1, 1, 0, 0, 0)) == ts
    with pytest.raises(ValueError, match="Naive"):
        to_unix_timestamp(datetime(2026, 1, 1, 0, 0, 0), assume_utc=False)


def test_leap_year_and_days_in_month() -> None:
    assert is_leap_year(2024)
    assert not is_leap_year(2026)
    assert not is_leap_year(1900)
    assert is_leap_year(2000)
    assert days_in_month(2024, 2) == 29
    assert days_in_month(2026, 2) == 28
    assert days_in_month(2026, 12) == 31
    with pytest.raises(ValueError):
        days_in_month(2026, 13)


def test_is_business_day_and_age_in_years() -> None:
    mon = date(2026, 12, 21)
    sat = date(2026, 12, 19)
    assert is_business_day(mon)
    assert not is_business_day(mon, holidays=[mon])
    assert not is_business_day(sat)

    assert age_in_years(date(2000, 6, 15), reference=date(2026, 6, 14)) == 25
    assert age_in_years(date(2000, 6, 15), reference=date(2026, 6, 15)) == 26
    assert age_in_years(date(2000, 2, 29), reference=date(2026, 2, 28)) == 25
    assert age_in_years(date(2000, 2, 29), reference=date(2026, 3, 1)) == 26
    with pytest.raises(ValueError, match="future"):
        age_in_years(date(2030, 1, 1), reference=date(2026, 1, 1))


def test_next_and_previous_weekday() -> None:
    monday = date(2026, 12, 14)
    assert next_weekday(monday, 0) == date(2026, 12, 21)
    assert next_weekday(monday, 0, inclusive=True) == monday
    assert next_weekday(monday, 4) == date(2026, 12, 18)
    assert previous_weekday(monday, 0) == date(2026, 12, 7)
    assert previous_weekday(monday, 0, inclusive=True) == monday
    assert previous_weekday(datetime(2026, 12, 18, 9, 0), 0) == monday
    with pytest.raises(ValueError, match="0\\.\\.6"):
        next_weekday(monday, 7)
    with pytest.raises(ValueError, match="0\\.\\.6"):
        previous_weekday(monday, -1)


def test_iter_months_and_quarter_bounds() -> None:
    assert list(iter_months(date(2025, 11, 20), date(2026, 2, 1))) == [
        (2025, 11),
        (2025, 12),
        (2026, 1),
        (2026, 2),
    ]
    assert list(iter_months(date(2026, 5, 1), date(2026, 5, 31))) == [(2026, 5)]
    with pytest.raises(ValueError, match="after"):
        list(iter_months(date(2026, 4, 1), date(2026, 3, 1)))

    assert quarter_bounds(2024, 1) == (date(2024, 1, 1), date(2024, 3, 31))
    assert quarter_bounds(2026, 4) == (date(2026, 10, 1), date(2026, 12, 31))
    with pytest.raises(ValueError, match="1\\.\\.4"):
        quarter_bounds(2026, 5)


def test_is_same_day_and_month() -> None:
    d1 = date(2026, 5, 10)
    dt1 = datetime(2026, 5, 10, 23, 59)
    d2 = date(2026, 5, 20)
    d3 = date(2025, 5, 10)
    assert is_same_day(d1, dt1)
    assert not is_same_day(d1, d2)
    assert is_same_month(d1, d2)
    assert not is_same_month(d1, d3)


def test_add_months() -> None:
    assert add_months(date(2026, 1, 31), 1) == date(2026, 2, 28)
    assert add_months(date(2024, 1, 31), 1) == date(2024, 2, 29)
    assert add_months(date(2026, 3, 31), -1) == date(2026, 2, 28)
    assert add_months(date(2026, 11, 15), 2) == date(2027, 1, 15)


def test_month_edge_predicates() -> None:
    assert is_first_day_of_month(date(2026, 3, 1))
    assert not is_first_day_of_month(date(2026, 3, 2))
    assert is_last_day_of_month(date(2024, 2, 29))
    assert not is_last_day_of_month(date(2026, 2, 27))
    assert is_last_day_of_month(datetime(2026, 2, 28, 12, 0))


def test_is_weekday_and_weekday_name() -> None:
    mon = date(2026, 12, 14)
    sat = date(2026, 12, 19)
    assert is_weekday(mon)
    assert not is_weekday(sat)
    assert weekday_name(mon) == "Monday"
    assert weekday_name(sat, short=True) == "Sat"


def test_days_until() -> None:
    assert days_until(date(2026, 12, 20), reference=date(2026, 12, 15)) == 5
    assert days_until(date(2026, 12, 10), reference=date(2026, 12, 15)) == -5


def test_is_same_year() -> None:
    assert is_same_year(date(2026, 1, 1), datetime(2026, 12, 31, 23, 59))
    assert not is_same_year(date(2025, 12, 31), date(2026, 1, 1))


def test_start_and_end_of_month() -> None:
    assert start_of_month(date(2024, 2, 15)) == date(2024, 2, 1)
    assert end_of_month(date(2024, 2, 15)) == date(2024, 2, 29)
    assert end_of_month(datetime(2026, 4, 3, 10, 0)) == date(2026, 4, 30)


def test_is_leap_day() -> None:
    assert is_leap_day(date(2024, 2, 29))
    assert not is_leap_day(date(2024, 2, 28))


def test_days_in_year() -> None:
    assert days_in_year(2024) == 366
    assert days_in_year(2026) == 365


def test_is_morning_and_afternoon() -> None:
    assert is_morning(datetime(2026, 1, 1, 9, 30))
    assert not is_morning(datetime(2026, 1, 1, 12, 0))
    assert is_afternoon(datetime(2026, 1, 1, 12, 0))
    assert not is_afternoon(datetime(2026, 1, 1, 11, 59))


def test_week_of_year() -> None:
    assert week_of_year(date(2026, 1, 1)) == 1
    assert week_of_year(date(2026, 12, 31)) == 53


def test_is_dst_active() -> None:
    assert not is_dst_active(datetime(2026, 1, 1, 12, 0, tzinfo=timezone.utc))
    assert not is_dst_active(datetime(2026, 1, 1, 12, 0))


def test_is_weekend_or_holiday() -> None:
    mon = date(2026, 12, 21)
    sat = date(2026, 12, 19)
    assert is_weekend_or_holiday(sat)
    assert is_weekend_or_holiday(mon, holidays=[mon])
    assert not is_weekend_or_holiday(mon)


def test_past_and_future_date() -> None:
    ref = date(2026, 12, 16)
    assert is_past_date(date(2026, 12, 15), reference=ref)
    assert not is_past_date(ref, reference=ref)
    assert is_future_date(date(2026, 12, 17), reference=ref)
    assert not is_future_date(ref, reference=ref)


def test_is_same_quarter() -> None:
    assert is_same_quarter(date(2026, 1, 1), date(2026, 3, 31))
    assert not is_same_quarter(date(2026, 3, 31), date(2026, 4, 1))


def test_days_since() -> None:
    assert days_since(date(2026, 12, 10), reference=date(2026, 12, 15)) == 5
    assert days_since(date(2026, 12, 20), reference=date(2026, 12, 15)) == -5


def test_is_valid_date_parts() -> None:
    assert is_valid_date_parts(2024, 2, 29)
    assert not is_valid_date_parts(2026, 2, 29)
    assert not is_valid_date_parts(2026, 13, 1)


def test_next_month_start() -> None:
    assert next_month_start(date(2026, 12, 16)) == date(2027, 1, 1)
    assert next_month_start(date(2026, 3, 15)) == date(2026, 4, 1)


def test_previous_month_start() -> None:
    assert previous_month_start(date(2026, 1, 15)) == date(2025, 12, 1)
    assert previous_month_start(date(2026, 5, 20)) == date(2026, 4, 1)


def test_is_valid_iso_date_str() -> None:
    assert is_valid_iso_date_str("2024-02-29")
    assert not is_valid_iso_date_str("2026-02-29")
    assert not is_valid_iso_date_str("20261216")


def test_year_bounds() -> None:
    assert year_bounds(2026) == (date(2026, 1, 1), date(2026, 12, 31))


def test_days_left_in_month() -> None:
    assert days_left_in_month(date(2024, 2, 20)) == 9
    assert days_left_in_month(date(2026, 12, 31)) == 0


def test_iter_weekdays() -> None:
    days = list(iter_weekdays(date(2026, 12, 18), date(2026, 12, 21)))
    assert days == [date(2026, 12, 18), date(2026, 12, 21)]
    with pytest.raises(ValueError, match="after"):
        list(iter_weekdays(date(2026, 12, 21), date(2026, 12, 18)))


def test_is_end_of_quarter() -> None:
    assert is_end_of_quarter(date(2026, 3, 31))
    assert not is_end_of_quarter(date(2026, 3, 30))


def test_is_start_of_quarter() -> None:
    assert is_start_of_quarter(date(2026, 4, 1))
    assert not is_start_of_quarter(date(2026, 4, 2))


def test_is_leap_year_date() -> None:
    assert is_leap_year_date(date(2024, 5, 1))
    assert not is_leap_year_date(date(2026, 5, 1))


def test_is_same_week() -> None:
    assert is_same_week(date(2026, 12, 14), date(2026, 12, 20))
    assert not is_same_week(date(2026, 12, 14), date(2026, 12, 21))


def test_is_same_decade() -> None:
    assert is_same_decade(date(2020, 1, 1), date(2029, 12, 31))
    assert not is_same_decade(date(2019, 12, 31), date(2020, 1, 1))


def test_is_same_month_and_day() -> None:
    assert is_same_month_and_day(date(2000, 6, 15), date(2026, 6, 15))
    assert not is_same_month_and_day(date(2000, 6, 15), date(2026, 6, 16))


def test_is_first_day_of_year() -> None:
    assert is_first_day_of_year(date(2024, 1, 1)) is True
    assert is_first_day_of_year(date(2024, 1, 2)) is False


def test_is_last_day_of_year() -> None:
    assert is_last_day_of_year(date(2024, 12, 31)) is True
    assert is_last_day_of_year(date(2024, 12, 30)) is False


def test_dates_year_and_month_boundary_edge_cases() -> None:
    assert is_first_day_of_month(date(2024, 2, 1)) is True
    assert is_last_day_of_year(date(2023, 12, 31)) is True
    assert is_last_day_of_year(date(2024, 1, 1)) is False


def test_iso_week_bounds() -> None:
    mon, sun = iso_week_bounds(2026, 1)
    assert mon.weekday() == 0
    assert sun.weekday() == 6
    assert (sun - mon).days == 6
    with pytest.raises(ValueError):
        iso_week_bounds(2026, 54)
