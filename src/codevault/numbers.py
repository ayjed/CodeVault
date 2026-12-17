"""Numeric and mathematical helper utilities."""

from __future__ import annotations

import math
import re
import statistics
from collections.abc import Iterable, Sequence
from decimal import ROUND_HALF_UP, Decimal
from typing import TypeVar

TNum = TypeVar("TNum", int, float, Decimal)


def clamp(value: TNum, min_value: TNum, max_value: TNum) -> TNum:
    """Clamp ``value`` to the inclusive interval ``[min_value, max_value]``.

    Raises:
        ValueError: If ``min_value > max_value``.

    Example:
        >>> clamp(15, 0, 10)
        10
    """
    if min_value > max_value:
        raise ValueError(f"min_value ({min_value}) must not exceed max_value ({max_value})")
    if value < min_value:
        return min_value
    if value > max_value:
        return max_value
    return value


def safe_divide(numerator: float, denominator: float, *, default: float = 0.0) -> float:
    """Divide ``numerator`` by ``denominator``, returning ``default`` if denominator is zero.

    Example:
        >>> safe_divide(10, 0, default=-1.0)
        -1.0
    """
    if denominator == 0:
        return default
    return numerator / denominator


def round_half_up(value: int | float | Decimal, decimals: int = 0) -> Decimal:
    """Round a number using standard half-up rounding via ``Decimal``.

    Args:
        value: Numeric value to round.
        decimals: Number of decimal places (can be negative for tens, hundreds, etc.).

    Example:
        >>> round_half_up(2.345, 2)
        Decimal('2.35')
    """
    dec = value if isinstance(value, Decimal) else Decimal(str(value))
    if decimals >= 0:
        quantum = Decimal(f"1e-{decimals}") if decimals > 0 else Decimal("1")
    else:
        quantum = Decimal(f"1e{-decimals}")
    return dec.quantize(quantum, rounding=ROUND_HALF_UP)


def percentage(
    part: float,
    whole: float,
    *,
    decimals: int = 2,
    default: float = 0.0,
) -> float:
    """Calculate ``(part / whole) * 100`` rounded to ``decimals`` places.

    Returns ``default`` when ``whole`` is zero.

    Example:
        >>> percentage(3, 8)
        37.5
    """
    if whole == 0:
        return default
    return round((part / whole) * 100.0, decimals)


def moving_average(values: Sequence[float], window: int) -> list[float]:
    """Compute the simple moving average over ``values`` with window size ``window``.

    Raises:
        ValueError: If ``window <= 0`` or ``window > len(values)`` (when ``values`` is non-empty).

    Example:
        >>> moving_average([1, 2, 3, 4, 5], 3)
        [2.0, 3.0, 4.0]
    """
    if window <= 0:
        raise ValueError("window must be a positive integer")
    if not values:
        return []
    if window > len(values):
        raise ValueError("window cannot exceed the number of values")

    running_sum = sum(values[:window])
    result = [running_sum / window]
    for idx in range(window, len(values)):
        running_sum += values[idx] - values[idx - window]
        result.append(running_sum / window)
    return result


def lerp(start: float, end: float, t: float, *, clamp_t: bool = False) -> float:
    """Linearly interpolate between ``start`` and ``end`` at factor ``t``.

    Example:
        >>> lerp(10.0, 20.0, 0.25)
        12.5
    """
    factor = clamp(t, 0.0, 1.0) if clamp_t else t
    return start + (end - start) * factor


def percentile(values: Sequence[float], q: float) -> float:
    """Compute the ``q``-th percentile (0 <= q <= 100) using linear interpolation.

    Raises:
        ValueError: If ``values`` is empty or ``q`` is outside ``[0, 100]``.

    Example:
        >>> percentile([10, 20, 30, 40], 50)
        25.0
    """
    if not values:
        raise ValueError("values must not be empty")
    if not 0.0 <= q <= 100.0:
        raise ValueError("q must be between 0 and 100 inclusive")

    sorted_vals = sorted(float(v) for v in values)
    if len(sorted_vals) == 1:
        return sorted_vals[0]

    rank = (q / 100.0) * (len(sorted_vals) - 1)
    lower_idx = math.floor(rank)
    upper_idx = math.ceil(rank)
    if lower_idx == upper_idx:
        return sorted_vals[lower_idx]

    weight = rank - lower_idx
    return sorted_vals[lower_idx] * (1.0 - weight) + sorted_vals[upper_idx] * weight


def is_prime(n: int) -> bool:
    """Return ``True`` if integer ``n`` is prime, ``False`` otherwise.

    Example:
        >>> is_prime(17)
        True
    """
    if n < 2:
        return False
    if n in (2, 3):
        return True
    if n % 2 == 0 or n % 3 == 0:
        return False
    factor = 5
    while factor * factor <= n:
        if n % factor == 0 or n % (factor + 2) == 0:
            return False
        factor += 6
    return True


def gcd(*values: int) -> int:
    """Compute the greatest common divisor of one or more integers.

    Raises:
        ValueError: If no integers are provided.

    Example:
        >>> gcd(24, 36, 60)
        12
    """
    if not values:
        raise ValueError("at least one integer is required")
    return math.gcd(*values)


def lcm(*values: int) -> int:
    """Compute the least common multiple of one or more integers.

    Raises:
        ValueError: If no integers are provided.

    Example:
        >>> lcm(4, 6, 10)
        60
    """
    if not values:
        raise ValueError("at least one integer is required")
    return math.lcm(*values)


def prime_factors(n: int) -> list[int]:
    """Return the prime factorization of integer ``n >= 1`` in ascending order.

    Raises:
        ValueError: If ``n < 1``.

    Example:
        >>> prime_factors(360)
        [2, 2, 2, 3, 3, 5]
    """
    if n < 1:
        raise ValueError("n must be a positive integer")
    factors: list[int] = []
    remaining = n
    while remaining % 2 == 0:
        factors.append(2)
        remaining //= 2
    divisor = 3
    while divisor * divisor <= remaining:
        while remaining % divisor == 0:
            factors.append(divisor)
            remaining //= divisor
        divisor += 2
    if remaining > 1:
        factors.append(remaining)
    return factors


def mean(values: Sequence[float]) -> float:
    """Return the arithmetic mean of ``values``.

    Raises:
        ValueError: If ``values`` is empty.

    Example:
        >>> mean([2, 4, 6])
        4.0
    """
    if not values:
        raise ValueError("values must not be empty")
    return float(statistics.fmean(values))


def median(values: Sequence[float]) -> float:
    """Return the median (middle value) of ``values``.

    Raises:
        ValueError: If ``values`` is empty.

    Example:
        >>> median([10, 30, 20, 40])
        25.0
    """
    if not values:
        raise ValueError("values must not be empty")
    return float(statistics.median(values))


def stddev(values: Sequence[float], *, sample: bool = True) -> float:
    """Return the sample (or population when ``sample=False``) standard deviation.

    Raises:
        ValueError: If ``values`` is empty or has fewer than 2 items when ``sample=True``.

    Example:
        >>> round(stddev([2, 4, 4, 4, 5, 5, 7, 9], sample=False), 2)
        2.0
    """
    if not values:
        raise ValueError("values must not be empty")
    if sample:
        if len(values) < 2:
            raise ValueError("sample standard deviation requires at least two values")
        return float(statistics.stdev(values))
    return float(statistics.pstdev(values))


_COMPACT_SUFFIXES = ("", "K", "M", "B", "T")
_HUMAN_NUM_RE = re.compile(r"^\s*([+-]?\d+(?:\.\d+)?)\s*([KMBT]?)\s*$", re.IGNORECASE)
_SUFFIX_MULTIPLIERS = {
    "": 1,
    "K": 1_000,
    "M": 1_000_000,
    "B": 1_000_000_000,
    "T": 1_000_000_000_000,
}


def human_int(value: int, *, decimals: int = 1) -> str:
    """Format an integer in compact notation (e.g. ``1500 -> '1.5K'``).

    Raises:
        ValueError: If ``decimals < 0``.

    Example:
        >>> human_int(1500)
        '1.5K'
    """
    if decimals < 0:
        raise ValueError("decimals must be non-negative")
    sign = "-" if value < 0 else ""
    num = float(abs(value))
    if num < 1000:
        return f"{value}"
    idx = 0
    while num >= 1000 and idx < len(_COMPACT_SUFFIXES) - 1:
        num /= 1000.0
        idx += 1
    formatted = f"{num:.{decimals}f}".rstrip("0").rstrip(".")
    return f"{sign}{formatted}{_COMPACT_SUFFIXES[idx]}"


def parse_human_number(text: str) -> float:
    """Parse a compact number string such as ``'1.5K'`` or ``'2M'`` into a float.

    Raises:
        ValueError: If ``text`` does not match a valid compact number format.

    Example:
        >>> parse_human_number("2.5M")
        2500000.0
    """
    match = _HUMAN_NUM_RE.match(text)
    if not match:
        raise ValueError(f"Invalid compact number format: {text!r}")
    base_str, suffix = match.groups()
    return float(base_str) * _SUFFIX_MULTIPLIERS[suffix.upper()]


def variance(values: Sequence[float], *, sample: bool = True) -> float:
    """Return sample (or population when ``sample=False``) variance of ``values``."""
    if not values:
        raise ValueError("values must not be empty")
    if sample:
        if len(values) < 2:
            raise ValueError("sample variance requires at least two values")
        return float(statistics.variance(values))
    return float(statistics.pvariance(values))


def weighted_average(values: Sequence[float], weights: Sequence[float]) -> float:
    """Compute the weighted arithmetic mean of ``values`` using ``weights``.

    Raises:
        ValueError: If lengths mismatch, inputs are empty, or weight sum is zero.

    Example:
        >>> weighted_average([80, 90], [0.25, 0.75])
        87.5
    """
    if not values:
        raise ValueError("values must not be empty")
    if len(values) != len(weights):
        raise ValueError("values and weights must have the same length")
    total_weight = sum(weights)
    if total_weight == 0:
        raise ValueError("sum of weights must be non-zero")
    return sum(v * w for v, w in zip(values, weights, strict=True)) / total_weight


def normalize_range(
    values: Sequence[float],
    *,
    low: float = 0.0,
    high: float = 1.0,
) -> list[float]:
    """Scale ``values`` linearly into ``[low, high]`` using min-max normalization.

    Constant sequences map all items to ``low``.

    Raises:
        ValueError: If ``low > high``.

    Example:
        >>> normalize_range([10, 20, 30])
        [0.0, 0.5, 1.0]
    """
    if low > high:
        raise ValueError("low must not exceed high")
    if not values:
        return []
    min_v = min(values)
    max_v = max(values)
    span = max_v - min_v
    if span == 0:
        return [float(low)] * len(values)
    target_span = high - low
    return [low + ((v - min_v) / span) * target_span for v in values]


def fibonacci(n: int) -> int:
    """Return the ``n``-th Fibonacci number iteratively (``fibonacci(0) == 0``).

    Raises:
        ValueError: If ``n < 0``.
    """
    if n < 0:
        raise ValueError("n must be non-negative")
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a


def is_power_of_two(n: int) -> bool:
    """Return ``True`` if positive integer ``n`` is an exact power of two."""
    return n > 0 and (n & (n - 1)) == 0


def next_power_of_two(n: int) -> int:
    """Return the smallest power of two ``>= n`` (minimum ``1``)."""
    if n <= 1:
        return 1
    return 1 << (n - 1).bit_length()


def running_total(values: Iterable[float]) -> list[float]:
    """Return cumulative prefix sums for ``values`` as floats.

    Example:
        >>> running_total([1, 2, 3, 4])
        [1.0, 3.0, 6.0, 10.0]
    """
    total = 0.0
    result: list[float] = []
    for val in values:
        total += float(val)
        result.append(total)
    return result


def delta_series(values: Sequence[float]) -> list[float]:
    """Return consecutive differences ``[values[i] - values[i - 1]]`` for ``i >= 1``.

    Example:
        >>> delta_series([10, 15, 12, 20])
        [5.0, -3.0, 8.0]
    """
    if len(values) < 2:
        return []
    return [float(values[i] - values[i - 1]) for i in range(1, len(values))]


def clamp_unit(value: float) -> float:
    """Clamp ``value`` to the closed unit interval ``[0.0, 1.0]``.

    Example:
        >>> clamp_unit(1.25), clamp_unit(-0.5)
        (1.0, 0.0)
    """
    return clamp(float(value), 0.0, 1.0)


def remap_range(
    value: float,
    in_min: float,
    in_max: float,
    out_min: float,
    out_max: float,
    *,
    clamped: bool = False,
) -> float:
    """Linearly map ``value`` from ``[in_min, in_max]`` to ``[out_min, out_max]``.

    Set ``clamped=True`` to clamp the interpolation factor to ``[0.0, 1.0]``.

    Raises:
        ValueError: If ``in_min == in_max``.

    Example:
        >>> remap_range(5.0, 0.0, 10.0, 100.0, 200.0)
        150.0
    """
    if in_min == in_max:
        raise ValueError("Input range must be non-zero (in_min != in_max)")
    t = (value - in_min) / (in_max - in_min)
    if clamped:
        t = clamp_unit(t)
    return out_min + t * (out_max - out_min)


def is_even(n: int) -> bool:
    """Return ``True`` if integer ``n`` is divisible by 2."""
    return n % 2 == 0


def is_odd(n: int) -> bool:
    """Return ``True`` if integer ``n`` is not divisible by 2."""
    return n % 2 != 0


def factorial(n: int) -> int:
    """Compute ``n!`` for a non-negative integer ``n``.

    Raises:
        ValueError: If ``n`` is negative.

    Example:
        >>> factorial(5)
        120
    """
    if n < 0:
        raise ValueError(f"factorial requires a non-negative integer, got {n}")
    return math.factorial(n)


def geometric_mean(values: Iterable[float]) -> float:
    """Return the geometric mean of positive numbers in ``values``.

    Raises:
        ValueError: If ``values`` is empty or contains non-positive numbers.

    Example:
        >>> geometric_mean([4.0, 9.0])
        6.0
    """
    items = [float(v) for v in values]
    if not items or any(v <= 0 for v in items):
        raise ValueError("geometric_mean requires a non-empty sequence of positive numbers")
    return float(statistics.geometric_mean(items))


def harmonic_mean(values: Iterable[float]) -> float:
    """Return the harmonic mean of non-negative numbers in ``values``.

    Raises:
        ValueError: If ``values`` is empty or contains negative numbers.

    Example:
        >>> harmonic_mean([2.0, 6.0])
        3.0
    """
    items = [float(v) for v in values]
    if not items or any(v < 0 for v in items):
        raise ValueError("harmonic_mean requires a non-empty sequence of non-negative numbers")
    if 0.0 in items:
        return 0.0
    return float(statistics.harmonic_mean(items))


def combinations_count(n: int, k: int) -> int:
    """Return the binomial coefficient ``n choose k``.

    Raises:
        ValueError: If ``n < 0`` or ``k < 0``.

    Example:
        >>> combinations_count(5, 2)
        10
    """
    if n < 0 or k < 0:
        raise ValueError("n and k must be non-negative")
    return math.comb(n, k)


def permutations_count(n: int, k: int) -> int:
    """Return the number of ``k``-permutations of ``n`` items.

    Raises:
        ValueError: If ``n < 0`` or ``k < 0``.

    Example:
        >>> permutations_count(5, 2)
        20
    """
    if n < 0 or k < 0:
        raise ValueError("n and k must be non-negative")
    return math.perm(n, k)


def iqr(values: Iterable[float]) -> float:
    """Return the interquartile range (Q3 - Q1) of ``values``.

    Raises:
        ValueError: If ``values`` is empty.

    Example:
        >>> iqr([1, 2, 3, 4, 5])
        2.0
    """
    items = list(values)
    if not items:
        raise ValueError("iqr requires a non-empty sequence of numbers")
    return percentile(items, 75.0) - percentile(items, 25.0)


def sign(value: float) -> int:
    """Return ``-1`` if ``value < 0``, ``1`` if ``value > 0``, or ``0`` if ``value == 0``.

    Raises:
        ValueError: If ``value`` is NaN.

    Example:
        >>> sign(-3.5), sign(0.0), sign(42)
        (-1, 0, 1)
    """
    if math.isnan(value):
        raise ValueError("sign is undefined for NaN")
    if value > 0:
        return 1
    if value < 0:
        return -1
    return 0


def _validate_same_length(a: Sequence[float], b: Sequence[float]) -> None:
    if len(a) != len(b):
        raise ValueError(f"Vector lengths must match, got {len(a)} and {len(b)}")


def dot_product(a: Sequence[float], b: Sequence[float]) -> float:
    """Compute the dot product of two equal-length numeric sequences.

    Raises:
        ValueError: If ``a`` and ``b`` have different lengths.

    Example:
        >>> dot_product([1, 2, 3], [4, 5, 6])
        32.0
    """
    _validate_same_length(a, b)
    return float(sum(x * y for x, y in zip(a, b, strict=True)))


def euclidean_distance(a: Sequence[float], b: Sequence[float]) -> float:
    """Compute the Euclidean distance between two equal-length numeric sequences.

    Raises:
        ValueError: If ``a`` and ``b`` have different lengths.

    Example:
        >>> euclidean_distance([0, 0], [3, 4])
        5.0
    """
    _validate_same_length(a, b)
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b, strict=True)))


def is_divisible(n: int, divisor: int) -> bool:
    """Return ``True`` if ``n`` is evenly divisible by ``divisor`` (false for ``0``)."""
    return divisor != 0 and n % divisor == 0


def approx_equal(
    a: float,
    b: float,
    *,
    rel_tol: float = 1e-9,
    abs_tol: float = 0.0,
) -> bool:
    """Return ``True`` if ``a`` and ``b`` are close using ``math.isclose``."""
    return math.isclose(a, b, rel_tol=rel_tol, abs_tol=abs_tol)


def degrees_to_radians(degrees: float) -> float:
    """Convert an angle from degrees to radians."""
    return math.radians(degrees)


def radians_to_degrees(radians: float) -> float:
    """Convert an angle from radians to degrees."""
    return math.degrees(radians)


def sign_changes(values: Sequence[float]) -> int:
    """Count how many times non-zero values in ``values`` flip sign.

    Zeros are ignored when tracking sign transitions.

    Example:
        >>> sign_changes([1, -2, 0, -3, 4])
        2
    """
    changes = 0
    prev_sign = 0
    for val in values:
        if val == 0:
            continue
        curr = 1 if val > 0 else -1
        if prev_sign != 0 and curr != prev_sign:
            changes += 1
        prev_sign = curr
    return changes


def is_perfect_square(n: int) -> bool:
    """Return ``True`` if ``n`` is a non-negative perfect square."""
    if n < 0:
        return False
    root = math.isqrt(n)
    return root * root == n


def triangular_number(n: int) -> int:
    """Return the ``n``-th triangular number ``n * (n + 1) // 2``.

    Raises:
        ValueError: If ``n < 0``.
    """
    if n < 0:
        raise ValueError("n must be non-negative")
    return n * (n + 1) // 2


def digital_root(n: int) -> int:
    """Return the single-digit digital root of non-negative integer ``n``.

    Raises:
        ValueError: If ``n < 0``.
    """
    if n < 0:
        raise ValueError("n must be non-negative")
    if n == 0:
        return 0
    return 1 + (n - 1) % 9


def sum_of_squares(values: Iterable[float]) -> float:
    """Return the sum of squares of all numbers in ``values``."""
    return float(sum(float(v) ** 2 for v in values))


def rms(values: Iterable[float]) -> float:
    """Return the root mean square of ``values``.

    Raises:
        ValueError: If ``values`` is empty.
    """
    items = [float(v) for v in values]
    if not items:
        raise ValueError("rms requires a non-empty sequence of numbers")
    return math.sqrt(sum(v * v for v in items) / len(items))


def cube_root(value: float) -> float:
    """Return the real cube root of ``value``, preserving negative signs."""
    return math.copysign(abs(value) ** (1.0 / 3.0), value)


def manhattan_distance(a: Sequence[float], b: Sequence[float]) -> float:
    """Compute the L1 (Manhattan) distance between two equal-length numeric sequences.

    Raises:
        ValueError: If ``a`` and ``b`` have different lengths.
    """
    _validate_same_length(a, b)
    return float(sum(abs(x - y) for x, y in zip(a, b, strict=True)))


def chebyshev_distance(a: Sequence[float], b: Sequence[float]) -> float:
    """Compute the L-infinity (Chebyshev) distance between two equal-length sequences.

    Raises:
        ValueError: If ``a`` and ``b`` have different lengths.
    """
    _validate_same_length(a, b)
    if not a:
        return 0.0
    return float(max(abs(x - y) for x, y in zip(a, b, strict=True)))


def is_coprime(a: int, b: int) -> bool:
    """Return ``True`` if integers ``a`` and ``b`` are coprime (``gcd(|a|, |b|) == 1``)."""
    return math.gcd(a, b) == 1


def is_perfect_cube(n: int) -> bool:
    """Return ``True`` if integer ``n`` is a perfect cube (including negative cubes)."""
    root = round(abs(n) ** (1.0 / 3.0))
    if n < 0:
        root = -root
    return bool(root * root * root == n)


def product(values: Iterable[float]) -> float:
    """Return the product of all numbers in ``values`` (``1.0`` for empty)."""
    result = 1.0
    for val in values:
        result *= float(val)
    return result


def midrange(values: Iterable[float]) -> float:
    """Return ``(min(values) + max(values)) / 2``.

    Raises:
        ValueError: If ``values`` is empty.
    """
    items = [float(v) for v in values]
    if not items:
        raise ValueError("midrange requires a non-empty sequence")
    return (min(items) + max(items)) / 2.0


def clamp_angle_360(degrees: float) -> float:
    """Normalize any angle in degrees into the half-open interval ``[0.0, 360.0)``."""
    result = float(degrees) % 360.0
    return 0.0 if result == 360.0 else result


def moving_median(values: Sequence[float], window: int) -> list[float]:
    """Return sliding-window medians of size ``window`` over ``values``.

    Raises:
        ValueError: If ``window < 1`` or ``window > len(values)``.
    """
    if window < 1 or window > len(values):
        raise ValueError(f"window must be between 1 and {len(values)}, got {window}")
    return [
        float(statistics.median(values[i : i + window]))
        for i in range(len(values) - window + 1)
    ]


def harmonic_series(n: int) -> float:
    """Return the ``n``-th harmonic number ``sum(1 / k for k in 1..n)``.

    Raises:
        ValueError: If ``n < 0``.
    """
    if n < 0:
        raise ValueError("n must be non-negative")
    return float(sum(1.0 / k for k in range(1, n + 1)))


def is_finite_number(value: object) -> bool:
    """Return ``True`` if ``value`` is a finite ``int`` or ``float`` (excluding ``bool``)."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    return math.isfinite(value)


def clamp_non_negative(value: TNum) -> TNum:
    """Return ``value`` if ``>= 0``, otherwise zero of the same numeric type."""
    zero: TNum = type(value)(0)
    return value if value >= zero else zero


def is_within_tolerance(actual: float, expected: float, tolerance: float) -> bool:
    """Return ``True`` if ``abs(actual - expected) <= tolerance``.

    Raises:
        ValueError: If ``tolerance < 0``.
    """
    if tolerance < 0:
        raise ValueError("tolerance must be non-negative")
    return abs(actual - expected) <= tolerance


def reciprocal(value: float) -> float:
    """Return ``1.0 / value``, raising ``ValueError`` if ``value == 0``."""
    if value == 0:
        raise ValueError("reciprocal is undefined for zero")
    return 1.0 / float(value)


def sum_positives(values: Iterable[float]) -> float:
    """Return the sum of all strictly positive numbers in ``values``."""
    return float(sum(float(v) for v in values if v > 0))


def average_or_zero(values: Iterable[float]) -> float:
    """Return the arithmetic mean of ``values``, or ``0.0`` if ``values`` is empty."""
    items = [float(v) for v in values]
    return sum(items) / len(items) if items else 0.0


def clamp_min(value: TNum, minimum: TNum) -> TNum:
    """Return ``value`` if ``value >= minimum``, otherwise ``minimum``."""
    return value if value >= minimum else minimum


def clamp_max(value: TNum, maximum: TNum) -> TNum:
    """Return ``value`` if ``value <= maximum``, otherwise ``maximum``."""
    return value if value <= maximum else maximum


def is_integer_value(value: object) -> bool:
    """Return ``True`` if ``value`` is an ``int`` (non-bool) or finite whole ``float``."""
    if isinstance(value, bool):
        return False
    if isinstance(value, int):
        return True
    if isinstance(value, float):
        return math.isfinite(value) and value.is_integer()
    return False


def percent_change(old: float, new: float) -> float:
    """Return percentage change ``((new - old) / abs(old)) * 100``.

    Raises:
        ValueError: If ``old == 0``.
    """
    if old == 0:
        raise ValueError("percent_change is undefined when old == 0")
    return ((new - old) / abs(old)) * 100.0


def round_to_nearest(value: float, step: float) -> float:
    """Round ``value`` to the nearest multiple of positive ``step``.

    Raises:
        ValueError: If ``step <= 0``.
    """
    if step <= 0:
        raise ValueError("step must be positive")
    return round(value / step) * step


def clamp_unit_signed(value: float) -> float:
    """Clamp ``value`` to the closed signed unit interval ``[-1.0, 1.0]``."""
    return clamp(float(value), -1.0, 1.0)


def is_between_exclusive(value: float, low: float, high: float) -> bool:
    """Return ``True`` if ``low < value < high``."""
    return low < value < high


def linear_interpolate_series(values: Sequence[float], steps: int) -> list[float]:
    """Insert ``steps`` evenly spaced points between each consecutive pair in ``values``.

    Raises:
        ValueError: If ``steps < 0``.
    """
    if steps < 0:
        raise ValueError("steps must be non-negative")
    if len(values) < 2 or steps == 0:
        return [float(v) for v in values]
    out: list[float] = []
    for i in range(len(values) - 1):
        start, end = float(values[i]), float(values[i + 1])
        out.append(start)
        for s in range(1, steps + 1):
            out.append(lerp(start, end, s / (steps + 1)))
    out.append(float(values[-1]))
    return out


def normalize_l2(values: Sequence[float]) -> list[float]:
    """Return the L2-normalized unit vector for ``values``.

    Raises:
        ValueError: If ``values`` is empty or has zero norm.
    """
    if not values:
        raise ValueError("values must not be empty")
    norm = math.sqrt(sum(float(v) ** 2 for v in values))
    if norm == 0.0:
        raise ValueError("cannot L2-normalize a zero vector")
    return [float(v) / norm for v in values]


def is_power_of_ten(n: int) -> bool:
    """Return ``True`` if positive integer ``n`` is an exact power of 10."""
    if n < 1:
        return False
    while n % 10 == 0:
        n //= 10
    return n == 1


def geometric_series_sum(first: float, ratio: float, terms: int) -> float:
    """Return the sum of the first ``terms`` of a geometric series.

    Raises:
        ValueError: If ``terms < 0``.
    """
    if terms < 0:
        raise ValueError("terms must be non-negative")
    if terms == 0:
        return 0.0
    if ratio == 1.0:
        return float(first * terms)
    return float(first * (1.0 - ratio**terms) / (1.0 - ratio))


def is_close_zero(value: float, *, abs_tol: float = 1e-9) -> bool:
    """Return ``True`` if ``abs(value) <= abs_tol``.

    Raises:
        ValueError: If ``abs_tol < 0``.
    """
    if abs_tol < 0:
        raise ValueError("abs_tol must be non-negative")
    return abs(value) <= abs_tol


def is_odd_or_negative(n: int) -> bool:
    """Return ``True`` if integer ``n`` is odd or strictly negative."""
    return n < 0 or n % 2 != 0


def is_within_percent(actual: float, expected: float, percent: float) -> bool:
    """Return ``True`` if ``actual`` is within ``percent``% of ``expected``.

    Raises:
        ValueError: If ``percent < 0``.
    """
    if percent < 0:
        raise ValueError("percent must be non-negative")
    return abs(actual - expected) <= abs(expected) * (percent / 100.0)


def wrap_int_range(value: int, low: int, high: int) -> int:
    """Wrap integer ``value`` modularly into the inclusive interval ``[low, high]``.

    Raises:
        ValueError: If ``low > high``.
    """
    if low > high:
        raise ValueError("low must not exceed high")
    span = high - low + 1
    return low + ((value - low) % span)


def weighted_sum(values: Sequence[float], weights: Sequence[float]) -> float:
    """Compute the weighted sum of ``values`` and ``weights``.

    Raises:
        ValueError: If ``values`` and ``weights`` have different lengths.
    """
    _validate_same_length(values, weights)
    return float(sum(v * w for v, w in zip(values, weights, strict=True)))


def is_strictly_positive(value: object) -> bool:
    """Return ``True`` if ``value`` is a finite ``int`` or ``float`` > 0 (excluding ``bool``)."""
    return is_finite_number(value) and float(value) > 0.0  # type: ignore[arg-type]


def mean_absolute_deviation(values: Iterable[float]) -> float:
    """Return the mean absolute deviation around the arithmetic mean.

    Raises:
        ValueError: If ``values`` is empty.
    """
    items = [float(v) for v in values]
    if not items:
        raise ValueError("mean_absolute_deviation requires a non-empty sequence")
    avg = sum(items) / len(items)
    return sum(abs(v - avg) for v in items) / len(items)


def is_non_positive(value: object) -> bool:
    """Return ``True`` if ``value`` is a finite ``int`` or ``float`` <= 0 (excluding ``bool``)."""
    return is_finite_number(value) and float(value) <= 0.0  # type: ignore[arg-type]


def clamp_non_zero(value: float, *, epsilon: float = 1e-12) -> float:
    """Return ``value`` if ``abs(value) >= epsilon``, else ``copysign(epsilon, value)``.

    Raises:
        ValueError: If ``epsilon <= 0``.
    """
    if epsilon <= 0:
        raise ValueError("epsilon must be positive")
    if abs(value) >= epsilon:
        return float(value)
    return math.copysign(epsilon, value)


def is_even_int(value: object) -> bool:
    """Return ``True`` if ``value`` is an even ``int`` (excluding ``bool``)."""
    return isinstance(value, int) and not isinstance(value, bool) and value % 2 == 0


def is_divisible_by_all(value: int, divisors: Iterable[int]) -> bool:
    """Return True if *value* is divisible by every divisor in *divisors*."""
    return all(d != 0 and value % d == 0 for d in divisors)


def is_multiple_of_any(value: int, divisors: Iterable[int]) -> bool:
    """Return True if *value* is divisible by any non-zero divisor in *divisors*."""
    return any(d != 0 and value % d == 0 for d in divisors)


def is_strictly_between(value: float, low: float, high: float) -> bool:
    """Return True if *low* < *value* < *high*."""
    return low < value < high


def is_non_negative(value: float) -> bool:
    """Return True if *value* >= 0."""
    return value >= 0


def is_divisible_by(value: int, divisor: int) -> bool:
    """Return True if *divisor* is non-zero and *value* is divisible by *divisor*."""
    return divisor != 0 and value % divisor == 0


def is_within_inclusive(value: float, low: float, high: float) -> bool:
    """Return True if *low* <= *value* <= *high*."""
    return low <= value <= high


def compound_interest(principal: float, rate: float, periods: int) -> float:
    """Return final amount after *periods* compounding intervals at *rate*."""
    if periods < 0:
        raise ValueError("periods must be non-negative")
    return principal * ((1.0 + rate) ** periods)


def simple_interest(principal: float, rate: float, periods: int) -> float:
    """Return simple interest earned over *periods* at *rate*."""
    if periods < 0:
        raise ValueError("periods must be non-negative")
    return principal * rate * periods


def cagr(start_value: float, end_value: float, periods: int) -> float:
    """Return the compound annual growth rate over *periods*."""
    if start_value <= 0 or end_value < 0 or periods <= 0:
        raise ValueError("start_value > 0, end_value >= 0, and periods > 0 required")
    return float((end_value / start_value) ** (1.0 / periods) - 1.0)


def matrix_trace(matrix: Sequence[Sequence[float]]) -> float:
    """Return the sum of the main diagonal of a square 2D *matrix*."""
    n = len(matrix)
    if any(len(row) != n for row in matrix):
        raise ValueError("matrix must be square")
    return sum(matrix[i][i] for i in range(n))


def matrix_transpose(matrix: Sequence[Sequence[float]]) -> list[list[float]]:
    """Return the transpose of a rectangular 2D *matrix*."""
    if not matrix:
        return []
    cols = len(matrix[0])
    if any(len(row) != cols for row in matrix):
        raise ValueError("all rows must have equal length")
    return [[matrix[r][c] for r in range(len(matrix))] for c in range(cols)]


def variance_population(values: Sequence[float]) -> float:
    """Return the population variance of *values*."""
    if not values:
        raise ValueError("values must not be empty")
    mean = sum(values) / len(values)
    return sum((x - mean) ** 2 for x in values) / len(values)


def discount_present_value(future_value: float, rate: float, periods: int) -> float:
    """Return the present value of *future_value* discounted over *periods* at *rate*."""
    if periods < 0 or rate <= -1.0:
        raise ValueError("periods >= 0 and rate > -1.0 required")
    return float(future_value / ((1.0 + rate) ** periods))


def matrix_identity(size: int) -> list[list[float]]:
    """Return a *size* x *size* identity matrix."""
    if size < 0:
        raise ValueError("size must be non-negative")
    return [[1.0 if r == c else 0.0 for c in range(size)] for r in range(size)]


def matrix_add(
    a: Sequence[Sequence[float]], b: Sequence[Sequence[float]]
) -> list[list[float]]:
    """Return the element-wise sum of two same-shaped 2D matrices."""
    if len(a) != len(b):
        raise ValueError("matrices must have the same number of rows")
    result: list[list[float]] = []
    for row_a, row_b in zip(a, b, strict=True):
        if len(row_a) != len(row_b):
            raise ValueError("matrices must have the same number of columns")
        result.append([x + y for x, y in zip(row_a, row_b, strict=True)])
    return result


def matrix_scale(matrix: Sequence[Sequence[float]], scalar: float) -> list[list[float]]:
    """Return *matrix* multiplied element-wise by *scalar*."""
    return [[val * scalar for val in row] for row in matrix]


def stddev_population(values: Sequence[float]) -> float:
    """Return the population standard deviation of *values*."""
    return float(variance_population(values) ** 0.5)


def matrix_multiply(
    a: Sequence[Sequence[float]], b: Sequence[Sequence[float]]
) -> list[list[float]]:
    """Return the matrix product of 2D matrices *a* and *b*."""
    if not a or not b:
        return []
    cols_a = len(a[0])
    rows_b = len(b)
    if cols_a != rows_b:
        raise ValueError("incompatible matrix dimensions for multiplication")
    cols_b = len(b[0])
    return [
        [sum(a[i][k] * b[k][j] for k in range(cols_a)) for j in range(cols_b)]
        for i in range(len(a))
    ]


def matrix_determinant_2x2(matrix: Sequence[Sequence[float]]) -> float:
    """Return the determinant of a 2x2 *matrix*."""
    if len(matrix) != 2 or any(len(row) != 2 for row in matrix):
        raise ValueError("matrix must be 2x2")
    return float(matrix[0][0] * matrix[1][1] - matrix[0][1] * matrix[1][0])


def net_present_value(rate: float, cashflows: Sequence[float]) -> float:
    """Return the Net Present Value (NPV) of *cashflows* at discount *rate*."""
    if rate <= -1.0:
        raise ValueError("rate must be > -1.0")
    return float(sum(cf / ((1.0 + rate) ** t) for t, cf in enumerate(cashflows)))


def z_score(value: float, mean: float, stddev: float) -> float:
    """Return the standard z-score of *value* given *mean* and *stddev*."""
    if stddev <= 0:
        raise ValueError("stddev must be > 0")
    return (value - mean) / stddev


def covariance_population(xs: Sequence[float], ys: Sequence[float]) -> float:
    """Return the population covariance of equal-length sequences *xs* and *ys*."""
    if not xs or len(xs) != len(ys):
        raise ValueError("xs and ys must be non-empty and equal length")
    mean_x = sum(xs) / len(xs)
    mean_y = sum(ys) / len(ys)
    return sum((x - mean_x) * (y - mean_y) for x, y in zip(xs, ys, strict=True)) / len(xs)


def pearson_correlation(xs: Sequence[float], ys: Sequence[float]) -> float:
    """Return the Pearson correlation coefficient of *xs* and *ys*."""
    cov = covariance_population(xs, ys)
    sx = stddev_population(xs)
    sy = stddev_population(ys)
    if sx == 0 or sy == 0:
        raise ValueError("standard deviation must be non-zero")
    return cov / (sx * sy)


def vector_norm(values: Sequence[float]) -> float:
    """Return the Euclidean L2 norm of *values*."""
    return float(sum(v * v for v in values) ** 0.5)


def roi(gain: float, cost: float) -> float:
    """Return Return on Investment ``(gain - cost) / cost``."""
    if cost == 0:
        raise ValueError("cost must be non-zero")
    return (gain - cost) / cost


def break_even_units(
    fixed_cost: float, price_per_unit: float, variable_cost_per_unit: float
) -> float:
    """Return the break-even sales volume in units."""
    margin = price_per_unit - variable_cost_per_unit
    if margin <= 0:
        raise ValueError("price_per_unit must exceed variable_cost_per_unit")
    return fixed_cost / margin


def gross_margin(revenue: float, cost: float) -> float:
    """Return the gross margin ratio ``(revenue - cost) / revenue``."""
    if revenue == 0:
        raise ValueError("revenue must be non-zero")
    return (revenue - cost) / revenue


def moving_sum(values: Sequence[float], window: int) -> list[float]:
    """Return sliding-window sums of *values* with window size *window*."""
    if window <= 0:
        raise ValueError("window must be positive")
    if window > len(values):
        return []
    curr = float(sum(values[:window]))
    result = [curr]
    for i in range(window, len(values)):
        curr += values[i] - values[i - window]
        result.append(curr)
    return result


def matrix_frobenius_norm(matrix: Sequence[Sequence[float]]) -> float:
    """Return the Frobenius norm of a 2D *matrix*."""
    return float(sum(val * val for row in matrix for val in row) ** 0.5)


def matrix_is_symmetric(matrix: Sequence[Sequence[float]]) -> bool:
    """Return True if square 2D *matrix* equals its transpose."""
    n = len(matrix)
    if any(len(row) != n for row in matrix):
        return False
    return all(matrix[i][j] == matrix[j][i] for i in range(n) for j in range(i + 1, n))


def triangle_area_heron(a: float, b: float, c: float) -> float:
    """Return the area of a triangle with side lengths *a*, *b*, *c* using Heron's formula."""
    if a <= 0 or b <= 0 or c <= 0 or a + b <= c or a + c <= b or b + c <= a:
        raise ValueError("invalid triangle side lengths")
    s = (a + b + c) / 2.0
    return float((s * (s - a) * (s - b) * (s - c)) ** 0.5)


def circle_area(radius: float) -> float:
    """Return the area of a circle with non-negative *radius*."""
    if radius < 0:
        raise ValueError("radius must be non-negative")
    return math.pi * radius * radius


def circle_circumference(radius: float) -> float:
    """Return the circumference of a circle with non-negative *radius*."""
    if radius < 0:
        raise ValueError("radius must be non-negative")
    return 2.0 * math.pi * radius


def rule_of_72(annual_rate_pct: float) -> float:
    """Estimate years to double an investment at *annual_rate_pct* (e.g. 8 for 8%)."""
    if annual_rate_pct <= 0:
        raise ValueError("annual_rate_pct must be positive")
    return 72.0 / annual_rate_pct


def deg_to_rad(degrees: float) -> float:
    """Convert *degrees* to radians."""
    return math.radians(degrees)


def rad_to_deg(radians: float) -> float:
    """Convert *radians* to degrees."""
    return math.degrees(radians)


def shannon_entropy(probabilities: Sequence[float]) -> float:
    """Return Shannon entropy (base 2) of a discrete probability distribution."""
    if any(p < 0 for p in probabilities):
        raise ValueError("probabilities must be non-negative")
    return float(-sum(p * math.log2(p) for p in probabilities if p > 0))


def softmax(values: Sequence[float]) -> list[float]:
    """Return numerically stable softmax probabilities for *values*."""
    if not values:
        return []
    peak = max(values)
    exps = [math.exp(v - peak) for v in values]
    total = sum(exps)
    return [e / total for e in exps]


def cross_product_3d(a: Sequence[float], b: Sequence[float]) -> tuple[float, float, float]:
    """Return the 3D cross product of 3-element vectors *a* and *b*."""
    if len(a) != 3 or len(b) != 3:
        raise ValueError("both vectors must have length 3")
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def sphere_volume(radius: float) -> float:
    """Return the volume of a sphere with non-negative *radius*."""
    if radius < 0:
        raise ValueError("radius must be non-negative")
    return (4.0 / 3.0) * math.pi * (radius ** 3)


def sphere_surface_area(radius: float) -> float:
    """Return the surface area of a sphere with non-negative *radius*."""
    if radius < 0:
        raise ValueError("radius must be non-negative")
    return 4.0 * math.pi * (radius ** 2)


def vector_normalize(values: Sequence[float]) -> list[float]:
    """Return the unit vector in the direction of *values*."""
    norm = vector_norm(values)
    if norm == 0:
        raise ValueError("cannot normalize zero vector")
    return [v / norm for v in values]


def cylinder_volume(radius: float, height: float) -> float:
    """Return the volume of a right circular cylinder."""
    if radius < 0 or height < 0:
        raise ValueError("radius and height must be non-negative")
    return math.pi * (radius ** 2) * height


def cone_volume(radius: float, height: float) -> float:
    """Return the volume of a right circular cone."""
    if radius < 0 or height < 0:
        raise ValueError("radius and height must be non-negative")
    return (1.0 / 3.0) * math.pi * (radius ** 2) * height


def angle_between_vectors(a: Sequence[float], b: Sequence[float]) -> float:
    """Return the angle in radians between non-zero vectors *a* and *b*."""
    na = vector_norm(a)
    nb = vector_norm(b)
    if na == 0 or nb == 0:
        raise ValueError("vectors must have non-zero norm")
    cos_theta = max(-1.0, min(1.0, dot_product(a, b) / (na * nb)))
    return math.acos(cos_theta)


def round_to_step(value: float, step: float) -> float:
    """Snap ``value`` to the nearest multiple of positive ``step``."""
    if step <= 0 or not math.isfinite(step):
        raise ValueError("step must be positive and finite")
    if not math.isfinite(value):
        raise ValueError("value must be finite")
    return round(value / step) * step


def sign_value(value: float) -> int:
    """Return ``-1`` if ``value < 0``, ``1`` if ``value > 0``, else ``0``."""
    if value > 0:
        return 1
    if value < 0:
        return -1
    return 0
