from __future__ import annotations

from decimal import Decimal

import pytest

from codevault.numbers import (
    angle_between_vectors,
    approx_equal,
    average_or_zero,
    break_even_units,
    cagr,
    chebyshev_distance,
    circle_area,
    circle_circumference,
    clamp,
    clamp_angle_360,
    clamp_max,
    clamp_min,
    clamp_non_negative,
    clamp_non_zero,
    clamp_unit,
    clamp_unit_signed,
    combinations_count,
    compound_interest,
    cone_volume,
    covariance_population,
    cross_product_3d,
    cube_root,
    cylinder_volume,
    deg_to_rad,
    degrees_to_radians,
    delta_series,
    digital_root,
    discount_present_value,
    dot_product,
    euclidean_distance,
    factorial,
    fibonacci,
    gcd,
    geometric_mean,
    geometric_series_sum,
    gross_margin,
    harmonic_mean,
    harmonic_series,
    human_int,
    iqr,
    is_between_exclusive,
    is_close_zero,
    is_coprime,
    is_divisible,
    is_divisible_by,
    is_divisible_by_all,
    is_even,
    is_even_int,
    is_finite_number,
    is_integer_value,
    is_multiple_of_any,
    is_non_negative,
    is_non_positive,
    is_odd,
    is_odd_or_negative,
    is_perfect_cube,
    is_perfect_square,
    is_power_of_ten,
    is_power_of_two,
    is_prime,
    is_strictly_between,
    is_strictly_positive,
    is_within_inclusive,
    is_within_percent,
    is_within_tolerance,
    lcm,
    lerp,
    linear_interpolate_series,
    manhattan_distance,
    matrix_add,
    matrix_determinant_2x2,
    matrix_frobenius_norm,
    matrix_identity,
    matrix_is_symmetric,
    matrix_multiply,
    matrix_scale,
    matrix_trace,
    matrix_transpose,
    mean,
    mean_absolute_deviation,
    median,
    midrange,
    moving_average,
    moving_median,
    moving_sum,
    net_present_value,
    next_power_of_two,
    normalize_l2,
    normalize_range,
    parse_human_number,
    pearson_correlation,
    percent_change,
    percentage,
    percentile,
    permutations_count,
    prime_factors,
    product,
    rad_to_deg,
    radians_to_degrees,
    reciprocal,
    remap_range,
    rms,
    roi,
    round_half_up,
    round_to_nearest,
    round_to_step,
    rule_of_72,
    running_total,
    safe_divide,
    shannon_entropy,
    sign,
    sign_changes,
    sign_value,
    simple_interest,
    softmax,
    sphere_surface_area,
    sphere_volume,
    stddev,
    stddev_population,
    sum_of_squares,
    sum_positives,
    triangle_area_heron,
    triangular_number,
    variance,
    variance_population,
    vector_norm,
    vector_normalize,
    weighted_average,
    weighted_sum,
    wrap_int_range,
    z_score,
)


def test_clamp() -> None:
    assert clamp(5, 0, 10) == 5
    assert clamp(-5, 0, 10) == 0
    assert clamp(15, 0, 10) == 10
    assert clamp(Decimal("1.5"), Decimal("0.0"), Decimal("1.0")) == Decimal("1.0")
    with pytest.raises(ValueError, match="min_value"):
        clamp(5, 10, 0)


def test_safe_divide() -> None:
    assert safe_divide(10, 2) == 5.0
    assert safe_divide(10, 0) == 0.0
    assert safe_divide(10, 0, default=-1.0) == -1.0


def test_round_half_up() -> None:
    assert round_half_up(2.345, 2) == Decimal("2.35")
    assert round_half_up(-2.345, 2) == Decimal("-2.35")
    assert round_half_up(Decimal("2.5"), 0) == Decimal("3")
    assert round_half_up(15, -1) == Decimal("2E+1")


def test_percentage() -> None:
    assert percentage(3, 8) == 37.5
    assert percentage(1, 3, decimals=1) == 33.3
    assert percentage(5, 0, default=100.0) == 100.0


def test_moving_average() -> None:
    assert moving_average([1, 2, 3, 4, 5], 3) == [2.0, 3.0, 4.0]
    assert moving_average([10, 20], 1) == [10.0, 20.0]
    assert moving_average([], 3) == []
    with pytest.raises(ValueError, match="positive"):
        moving_average([1, 2], 0)
    with pytest.raises(ValueError, match="exceed"):
        moving_average([1, 2], 3)


def test_lerp() -> None:
    assert lerp(10.0, 20.0, 0.25) == 12.5
    assert lerp(10.0, 20.0, 1.5) == 25.0
    assert lerp(10.0, 20.0, 1.5, clamp_t=True) == 20.0
    assert lerp(10.0, 20.0, -0.5, clamp_t=True) == 10.0


def test_percentile() -> None:
    assert percentile([40, 10, 30, 20], 50) == 25.0
    assert percentile([10, 20, 30, 40], 0) == 10.0
    assert percentile([10, 20, 30, 40], 100) == 40.0
    assert percentile([42], 75) == 42.0
    with pytest.raises(ValueError, match="empty"):
        percentile([], 50)
    with pytest.raises(ValueError, match="between 0 and 100"):
        percentile([1, 2], 101)


def test_is_prime() -> None:
    primes = [2, 3, 5, 7, 11, 13, 17, 97, 7919]
    non_primes = [-7, 0, 1, 4, 6, 9, 15, 25, 49, 100]
    assert all(is_prime(n) for n in primes)
    assert not any(is_prime(n) for n in non_primes)


def test_gcd_and_lcm() -> None:
    assert gcd(24, 36, 60) == 12
    assert gcd(-15, 25) == 5
    assert lcm(4, 6, 10) == 60
    assert lcm(0, 5) == 0
    with pytest.raises(ValueError, match="at least one"):
        gcd()
    with pytest.raises(ValueError, match="at least one"):
        lcm()


def test_prime_factors() -> None:
    assert prime_factors(1) == []
    assert prime_factors(17) == [17]
    assert prime_factors(360) == [2, 2, 2, 3, 3, 5]
    assert prime_factors(81) == [3, 3, 3, 3]
    with pytest.raises(ValueError, match="positive"):
        prime_factors(0)


def test_summary_statistics() -> None:
    assert mean([2, 4, 6]) == 4.0
    assert median([10, 30, 20]) == 20.0
    assert median([10, 30, 20, 40]) == 25.0
    assert stddev([2, 4, 4, 4, 5, 5, 7, 9], sample=False) == 2.0
    assert round(stddev([10, 12, 23, 23, 16, 23, 21, 16]), 4) == 5.2372

    with pytest.raises(ValueError, match="empty"):
        mean([])
    with pytest.raises(ValueError, match="empty"):
        median([])
    with pytest.raises(ValueError, match="empty"):
        stddev([])
    with pytest.raises(ValueError, match="at least two"):
        stddev([5])


def test_human_int_and_parse_human_number() -> None:
    assert human_int(999) == "999"
    assert human_int(1500) == "1.5K"
    assert human_int(2_000_000) == "2M"
    assert human_int(-3_500_000_000) == "-3.5B"
    with pytest.raises(ValueError, match="decimals"):
        human_int(1000, decimals=-1)

    assert parse_human_number("42") == 42.0
    assert parse_human_number("1.5k") == 1500.0
    assert parse_human_number(" -2.5M ") == -2_500_000.0
    with pytest.raises(ValueError, match="Invalid"):
        parse_human_number("12X")


def test_variance_and_weighted_average() -> None:
    assert variance([2, 4, 4, 4, 5, 5, 7, 9], sample=False) == 4.0
    assert round(variance([2, 4, 6]), 4) == 4.0
    with pytest.raises(ValueError, match="empty"):
        variance([])
    with pytest.raises(ValueError, match="at least two"):
        variance([1])

    assert weighted_average([80, 90], [0.25, 0.75]) == 87.5
    with pytest.raises(ValueError, match="empty"):
        weighted_average([], [])
    with pytest.raises(ValueError, match="same length"):
        weighted_average([1, 2], [1])
    with pytest.raises(ValueError, match="non-zero"):
        weighted_average([1, 2], [1, -1])


def test_normalize_range() -> None:
    assert normalize_range([10, 20, 30]) == [0.0, 0.5, 1.0]
    assert normalize_range([0, 5, 10], low=-1.0, high=1.0) == [-1.0, 0.0, 1.0]
    assert normalize_range([7, 7, 7], low=2.0, high=5.0) == [2.0, 2.0, 2.0]
    assert normalize_range([]) == []
    with pytest.raises(ValueError, match="exceed"):
        normalize_range([1, 2], low=5.0, high=1.0)


def test_fibonacci_and_powers_of_two() -> None:
    assert [fibonacci(i) for i in range(8)] == [0, 1, 1, 2, 3, 5, 8, 13]
    with pytest.raises(ValueError, match="non-negative"):
        fibonacci(-1)

    assert is_power_of_two(1)
    assert is_power_of_two(64)
    assert not is_power_of_two(0)
    assert not is_power_of_two(-8)
    assert not is_power_of_two(12)

    assert next_power_of_two(0) == 1
    assert next_power_of_two(1) == 1
    assert next_power_of_two(5) == 8
    assert next_power_of_two(16) == 16


def test_running_total_and_delta_series() -> None:
    assert running_total([1, 2, 3, 4]) == [1.0, 3.0, 6.0, 10.0]
    assert running_total([]) == []
    assert delta_series([10, 15, 12, 20]) == [5.0, -3.0, 8.0]
    assert delta_series([42]) == []
    assert delta_series([]) == []


def test_clamp_unit_and_remap_range() -> None:
    assert clamp_unit(-0.2) == 0.0
    assert clamp_unit(0.4) == 0.4
    assert clamp_unit(2.5) == 1.0

    assert remap_range(5, 0, 10, 0, 100) == 50.0
    assert remap_range(15, 0, 10, 0, 100) == 150.0
    assert remap_range(15, 0, 10, 100, 0, clamped=True) == 0.0
    with pytest.raises(ValueError, match="non-zero"):
        remap_range(1, 5, 5, 0, 10)


def test_parity_and_factorial() -> None:
    assert is_even(0)
    assert is_even(-4)
    assert not is_even(3)
    assert is_odd(3)
    assert is_odd(-5)
    assert not is_odd(8)

    assert factorial(0) == 1
    assert factorial(6) == 720
    with pytest.raises(ValueError, match="non-negative"):
        factorial(-1)


def test_geometric_and_harmonic_mean() -> None:
    assert geometric_mean([4, 9]) == pytest.approx(6.0)
    assert harmonic_mean([2, 6]) == pytest.approx(3.0)
    assert harmonic_mean([0, 4]) == 0.0
    with pytest.raises(ValueError):
        geometric_mean([])
    with pytest.raises(ValueError):
        geometric_mean([1, 0])
    with pytest.raises(ValueError):
        harmonic_mean([])
    with pytest.raises(ValueError):
        harmonic_mean([-1, 2])


def test_combinations_and_permutations_count() -> None:
    assert combinations_count(5, 2) == 10
    assert combinations_count(5, 6) == 0
    assert permutations_count(5, 2) == 20
    assert permutations_count(5, 6) == 0
    with pytest.raises(ValueError, match="non-negative"):
        combinations_count(-1, 2)
    with pytest.raises(ValueError, match="non-negative"):
        permutations_count(5, -1)


def test_iqr_and_sign() -> None:
    assert iqr([1, 2, 3, 4, 5]) == pytest.approx(2.0)
    assert iqr([7]) == 0.0
    with pytest.raises(ValueError, match="non-empty"):
        iqr([])

    assert sign(-10) == -1
    assert sign(0) == 0
    assert sign(-0.0) == 0
    assert sign(3.14) == 1
    with pytest.raises(ValueError, match="NaN"):
        sign(float("nan"))


def test_dot_product_and_euclidean_distance() -> None:
    assert dot_product([1, 2, 3], [4, 5, 6]) == 32.0
    assert dot_product([], []) == 0.0
    assert euclidean_distance([0, 0], [3, 4]) == 5.0
    assert euclidean_distance([], []) == 0.0
    with pytest.raises(ValueError, match="lengths must match"):
        dot_product([1], [1, 2])
    with pytest.raises(ValueError, match="lengths must match"):
        euclidean_distance([1, 2], [1])


def test_is_divisible_and_approx_equal() -> None:
    assert is_divisible(12, 4)
    assert not is_divisible(12, 5)
    assert not is_divisible(12, 0)
    assert approx_equal(0.1 + 0.2, 0.3)
    assert not approx_equal(1.0, 1.1)


def test_angle_conversions() -> None:
    assert degrees_to_radians(180.0) == pytest.approx(3.141592653589793)
    assert radians_to_degrees(degrees_to_radians(45.0)) == pytest.approx(45.0)


def test_sign_changes() -> None:
    assert sign_changes([1, -2, 0, -3, 4]) == 2
    assert sign_changes([0, 0, 1, 2]) == 0
    assert sign_changes([]) == 0


def test_is_perfect_square() -> None:
    assert is_perfect_square(0)
    assert is_perfect_square(1)
    assert is_perfect_square(144)
    assert not is_perfect_square(145)
    assert not is_perfect_square(-4)


def test_triangular_number() -> None:
    assert [triangular_number(i) for i in range(5)] == [0, 1, 3, 6, 10]
    with pytest.raises(ValueError, match="non-negative"):
        triangular_number(-1)


def test_digital_root() -> None:
    assert digital_root(0) == 0
    assert digital_root(9) == 9
    assert digital_root(9875) == 2
    with pytest.raises(ValueError, match="non-negative"):
        digital_root(-5)


def test_sum_of_squares() -> None:
    assert sum_of_squares([3, 4]) == 25.0
    assert sum_of_squares([]) == 0.0


def test_rms() -> None:
    assert rms([3.0, 4.0]) == pytest.approx(12.5**0.5)
    assert rms([-2.0, 2.0]) == 2.0
    with pytest.raises(ValueError, match="non-empty"):
        rms([])


def test_cube_root() -> None:
    assert cube_root(27.0) == pytest.approx(3.0)
    assert cube_root(-8.0) == pytest.approx(-2.0)
    assert cube_root(0.0) == 0.0


def test_manhattan_distance() -> None:
    assert manhattan_distance([1, 2, 3], [4, 0, 3]) == 5.0
    assert manhattan_distance([], []) == 0.0
    with pytest.raises(ValueError, match="lengths must match"):
        manhattan_distance([1], [1, 2])


def test_chebyshev_distance() -> None:
    assert chebyshev_distance([1, 5, 3], [4, 0, 3]) == 5.0
    assert chebyshev_distance([], []) == 0.0
    with pytest.raises(ValueError, match="lengths must match"):
        chebyshev_distance([1], [1, 2])


def test_is_coprime() -> None:
    assert is_coprime(14, 15)
    assert not is_coprime(14, 21)
    assert is_coprime(1, 0)


def test_is_perfect_cube() -> None:
    assert is_perfect_cube(0)
    assert is_perfect_cube(27)
    assert is_perfect_cube(-8)
    assert not is_perfect_cube(28)


def test_product() -> None:
    assert product([2, 3, 4]) == 24.0
    assert product([]) == 1.0


def test_midrange() -> None:
    assert midrange([1, 5, 9]) == 5.0
    with pytest.raises(ValueError, match="non-empty"):
        midrange([])


def test_clamp_angle_360() -> None:
    assert clamp_angle_360(450.0) == 90.0
    assert clamp_angle_360(-90.0) == 270.0
    assert clamp_angle_360(360.0) == 0.0


def test_moving_median() -> None:
    assert moving_median([1, 10, 2, 8, 3], 3) == [2.0, 8.0, 3.0]
    with pytest.raises(ValueError, match="between 1"):
        moving_median([1, 2], 3)


def test_harmonic_series() -> None:
    assert harmonic_series(0) == 0.0
    assert harmonic_series(1) == 1.0
    assert harmonic_series(4) == pytest.approx(25.0 / 12.0)
    with pytest.raises(ValueError, match="non-negative"):
        harmonic_series(-1)


def test_is_finite_number() -> None:
    assert is_finite_number(42)
    assert is_finite_number(-3.5)
    assert not is_finite_number(True)
    assert not is_finite_number(float("nan"))
    assert not is_finite_number(float("inf"))
    assert not is_finite_number("42")


def test_clamp_non_negative() -> None:
    assert clamp_non_negative(-5) == 0
    assert clamp_non_negative(5) == 5
    assert clamp_non_negative(-2.5) == 0.0
    assert clamp_non_negative(Decimal("-1.2")) == Decimal("0")


def test_is_within_tolerance() -> None:
    assert is_within_tolerance(10.05, 10.0, 0.1)
    assert not is_within_tolerance(10.2, 10.0, 0.1)
    with pytest.raises(ValueError, match="non-negative"):
        is_within_tolerance(1.0, 1.0, -0.1)


def test_reciprocal() -> None:
    assert reciprocal(4.0) == 0.25
    assert reciprocal(-2) == -0.5
    with pytest.raises(ValueError, match="zero"):
        reciprocal(0)


def test_sum_positives() -> None:
    assert sum_positives([-3, 0, 2, 5.5, -1]) == 7.5
    assert sum_positives([]) == 0.0


def test_average_or_zero() -> None:
    assert average_or_zero([2, 4, 6]) == 4.0
    assert average_or_zero([]) == 0.0


def test_clamp_min() -> None:
    assert clamp_min(3, 5) == 5
    assert clamp_min(7, 5) == 7


def test_clamp_max() -> None:
    assert clamp_max(10, 5) == 5
    assert clamp_max(3, 5) == 3


def test_is_integer_value() -> None:
    assert is_integer_value(5)
    assert is_integer_value(5.0)
    assert not is_integer_value(5.5)
    assert not is_integer_value(True)
    assert not is_integer_value(float("inf"))


def test_percent_change() -> None:
    assert percent_change(100.0, 125.0) == 25.0
    assert percent_change(100.0, 75.0) == -25.0
    with pytest.raises(ValueError, match="old == 0"):
        percent_change(0.0, 10.0)


def test_round_to_nearest() -> None:
    assert round_to_nearest(17.3, 5.0) == 15.0
    assert round_to_nearest(17.6, 5.0) == 20.0
    with pytest.raises(ValueError, match="positive"):
        round_to_nearest(10.0, 0.0)


def test_clamp_unit_signed() -> None:
    assert clamp_unit_signed(-2.5) == -1.0
    assert clamp_unit_signed(0.25) == 0.25
    assert clamp_unit_signed(3.0) == 1.0


def test_is_between_exclusive() -> None:
    assert is_between_exclusive(5.0, 1.0, 10.0)
    assert not is_between_exclusive(1.0, 1.0, 10.0)
    assert not is_between_exclusive(10.0, 1.0, 10.0)


def test_linear_interpolate_series() -> None:
    assert linear_interpolate_series([0.0, 10.0], 1) == [0.0, 5.0, 10.0]
    assert linear_interpolate_series([5.0], 2) == [5.0]
    with pytest.raises(ValueError, match="non-negative"):
        linear_interpolate_series([1.0, 2.0], -1)


def test_normalize_l2() -> None:
    assert normalize_l2([3.0, 4.0]) == [0.6, 0.8]
    with pytest.raises(ValueError, match="empty"):
        normalize_l2([])
    with pytest.raises(ValueError, match="zero vector"):
        normalize_l2([0.0, 0.0])


def test_is_power_of_ten() -> None:
    assert is_power_of_ten(1)
    assert is_power_of_ten(1000)
    assert not is_power_of_ten(0)
    assert not is_power_of_ten(20)


def test_geometric_series_sum() -> None:
    assert geometric_series_sum(1.0, 2.0, 4) == 15.0
    assert geometric_series_sum(3.0, 1.0, 5) == 15.0
    assert geometric_series_sum(2.0, 0.5, 0) == 0.0
    with pytest.raises(ValueError, match="non-negative"):
        geometric_series_sum(1.0, 2.0, -1)


def test_is_close_zero() -> None:
    assert is_close_zero(1e-12)
    assert not is_close_zero(1e-3)
    with pytest.raises(ValueError, match="non-negative"):
        is_close_zero(0.0, abs_tol=-1.0)


def test_is_odd_or_negative() -> None:
    assert is_odd_or_negative(-2)
    assert is_odd_or_negative(3)
    assert not is_odd_or_negative(4)


def test_is_within_percent() -> None:
    assert is_within_percent(105.0, 100.0, 5.0)
    assert not is_within_percent(106.0, 100.0, 5.0)
    with pytest.raises(ValueError, match="non-negative"):
        is_within_percent(1.0, 1.0, -1.0)


def test_wrap_int_range() -> None:
    assert wrap_int_range(12, 0, 9) == 2
    assert wrap_int_range(-1, 0, 9) == 9
    with pytest.raises(ValueError, match="exceed"):
        wrap_int_range(1, 5, 2)


def test_weighted_sum() -> None:
    assert weighted_sum([10, 20, 30], [0.5, 0.3, 0.2]) == pytest.approx(17.0)
    with pytest.raises(ValueError, match="lengths must match"):
        weighted_sum([1], [1, 2])


def test_is_strictly_positive() -> None:
    assert is_strictly_positive(0.01)
    assert not is_strictly_positive(0)
    assert not is_strictly_positive(True)
    assert not is_strictly_positive(float("inf"))


def test_mean_absolute_deviation() -> None:
    assert mean_absolute_deviation([2, 4, 6, 8]) == 2.0
    with pytest.raises(ValueError, match="non-empty"):
        mean_absolute_deviation([])


def test_is_non_positive() -> None:
    assert is_non_positive(0)
    assert is_non_positive(-3.5)
    assert not is_non_positive(0.1)
    assert not is_non_positive(False)


def test_clamp_non_zero() -> None:
    assert clamp_non_zero(0.0, epsilon=1e-6) == 1e-6
    assert clamp_non_zero(-1e-9, epsilon=1e-6) == -1e-6
    assert clamp_non_zero(2.5, epsilon=1e-6) == 2.5
    with pytest.raises(ValueError, match="positive"):
        clamp_non_zero(1.0, epsilon=0.0)


def test_is_even_int() -> None:
    assert is_even_int(4)
    assert not is_even_int(3)
    assert not is_even_int(False)
    assert not is_even_int(4.0)


def test_is_divisible_by_all() -> None:
    assert is_divisible_by_all(12, [2, 3, 4]) is True
    assert is_divisible_by_all(12, [2, 5]) is False
    assert is_divisible_by_all(12, [2, 0]) is False


def test_is_multiple_of_any() -> None:
    assert is_multiple_of_any(15, [2, 3, 4]) is True
    assert is_multiple_of_any(7, [2, 3, 0]) is False


def test_is_strictly_between() -> None:
    assert is_strictly_between(5, 1, 10) is True
    assert is_strictly_between(1, 1, 10) is False
    assert is_strictly_between(10, 1, 10) is False


def test_is_non_negative() -> None:
    assert is_non_negative(0) is True
    assert is_non_negative(3.5) is True
    assert is_non_negative(-0.1) is False


def test_is_divisible_by() -> None:
    assert is_divisible_by(12, 4) is True
    assert is_divisible_by(12, 5) is False
    assert is_divisible_by(12, 0) is False


def test_is_within_inclusive() -> None:
    assert is_within_inclusive(1, 1, 10) is True
    assert is_within_inclusive(10, 1, 10) is True
    assert is_within_inclusive(11, 1, 10) is False


def test_numbers_boundary_regressions() -> None:
    assert is_within_inclusive(-5, -10, 0) is True
    assert is_within_inclusive(-11, -10, 0) is False
    assert is_divisible_by(0, 5) is True
    assert is_divisible_by(0, 0) is False


def test_compound_interest() -> None:
    assert round(compound_interest(1000.0, 0.05, 2), 2) == 1102.50
    with pytest.raises(ValueError):
        compound_interest(1000.0, 0.05, -1)


def test_simple_interest() -> None:
    assert simple_interest(1000.0, 0.05, 3) == 150.0
    with pytest.raises(ValueError):
        simple_interest(1000.0, 0.05, -1)


def test_cagr() -> None:
    assert round(cagr(100.0, 121.0, 2), 4) == 0.1
    with pytest.raises(ValueError):
        cagr(0.0, 100.0, 2)


def test_matrix_trace() -> None:
    assert matrix_trace([[1, 2], [3, 4]]) == 5
    with pytest.raises(ValueError):
        matrix_trace([[1, 2, 3], [4, 5, 6]])


def test_matrix_transpose() -> None:
    assert matrix_transpose([[1, 2, 3], [4, 5, 6]]) == [[1, 4], [2, 5], [3, 6]]
    assert matrix_transpose([]) == []
    with pytest.raises(ValueError):
        matrix_transpose([[1, 2], [3]])


def test_variance_population() -> None:
    assert variance_population([2.0, 4.0, 4.0, 4.0, 5.0, 5.0, 7.0, 9.0]) == 4.0
    with pytest.raises(ValueError):
        variance_population([])


def test_discount_present_value() -> None:
    assert round(discount_present_value(1102.5, 0.05, 2), 2) == 1000.0
    with pytest.raises(ValueError):
        discount_present_value(100.0, 0.05, -1)


def test_matrix_identity() -> None:
    assert matrix_identity(2) == [[1.0, 0.0], [0.0, 1.0]]
    assert matrix_identity(0) == []
    with pytest.raises(ValueError):
        matrix_identity(-1)


def test_matrix_add() -> None:
    assert matrix_add([[1, 2], [3, 4]], [[5, 6], [7, 8]]) == [[6, 8], [10, 12]]
    with pytest.raises(ValueError):
        matrix_add([[1, 2]], [[1], [2]])


def test_matrix_scale() -> None:
    assert matrix_scale([[1, -2], [3, 0]], 2.0) == [[2.0, -4.0], [6.0, 0.0]]


def test_stddev_population() -> None:
    assert stddev_population([2.0, 4.0, 4.0, 4.0, 5.0, 5.0, 7.0, 9.0]) == 2.0
    with pytest.raises(ValueError):
        stddev_population([])


def test_matrix_multiply() -> None:
    assert matrix_multiply([[1, 2], [3, 4]], [[5, 6], [7, 8]]) == [[19, 22], [43, 50]]
    assert matrix_multiply([], []) == []
    with pytest.raises(ValueError):
        matrix_multiply([[1, 2]], [[1, 2]])


def test_matrix_determinant_2x2() -> None:
    assert matrix_determinant_2x2([[1, 2], [3, 4]]) == -2.0
    with pytest.raises(ValueError):
        matrix_determinant_2x2([[1]])


def test_net_present_value() -> None:
    assert round(net_present_value(0.1, [-100.0, 60.0, 60.0]), 2) == 4.13
    with pytest.raises(ValueError):
        net_present_value(-1.0, [100.0])


def test_z_score() -> None:
    assert z_score(12.0, 10.0, 2.0) == 1.0
    with pytest.raises(ValueError):
        z_score(10.0, 10.0, 0.0)


def test_covariance_population() -> None:
    assert covariance_population([1.0, 2.0, 3.0], [2.0, 4.0, 6.0]) == pytest.approx(4.0 / 3.0)
    with pytest.raises(ValueError):
        covariance_population([1.0], [1.0, 2.0])


def test_pearson_correlation() -> None:
    assert pearson_correlation([1.0, 2.0, 3.0], [2.0, 4.0, 6.0]) == pytest.approx(1.0)
    with pytest.raises(ValueError):
        pearson_correlation([1.0, 1.0], [2.0, 3.0])


def test_vector_norm() -> None:
    assert vector_norm([3.0, 4.0]) == 5.0
    assert vector_norm([]) == 0.0


def test_roi() -> None:
    assert roi(150.0, 100.0) == 0.5
    with pytest.raises(ValueError):
        roi(100.0, 0.0)


def test_break_even_units() -> None:
    assert break_even_units(1000.0, 50.0, 30.0) == 50.0
    with pytest.raises(ValueError):
        break_even_units(1000.0, 20.0, 30.0)


def test_gross_margin() -> None:
    assert gross_margin(200.0, 50.0) == 0.75
    with pytest.raises(ValueError):
        gross_margin(0.0, 50.0)


def test_moving_sum() -> None:
    assert moving_sum([1.0, 2.0, 3.0, 4.0], 2) == [3.0, 5.0, 7.0]
    assert moving_sum([1.0], 3) == []
    with pytest.raises(ValueError):
        moving_sum([1.0], 0)


def test_matrix_frobenius_norm() -> None:
    assert matrix_frobenius_norm([[1.0, 2.0], [2.0, 4.0]]) == 5.0
    assert matrix_frobenius_norm([]) == 0.0


def test_matrix_is_symmetric() -> None:
    assert matrix_is_symmetric([[1, 2], [2, 3]]) is True
    assert matrix_is_symmetric([[1, 2], [0, 3]]) is False
    assert matrix_is_symmetric([[1, 2, 3]]) is False


def test_triangle_area_heron() -> None:
    assert triangle_area_heron(3.0, 4.0, 5.0) == 6.0
    with pytest.raises(ValueError):
        triangle_area_heron(1.0, 2.0, 10.0)


def test_circle_area() -> None:
    assert circle_area(2.0) == pytest.approx(12.566370614359172)
    with pytest.raises(ValueError):
        circle_area(-1.0)


def test_circle_circumference() -> None:
    assert circle_circumference(2.0) == pytest.approx(12.566370614359172)
    with pytest.raises(ValueError):
        circle_circumference(-1.0)


def test_rule_of_72() -> None:
    assert rule_of_72(8.0) == 9.0
    with pytest.raises(ValueError):
        rule_of_72(0.0)


def test_deg_to_rad() -> None:
    assert deg_to_rad(180.0) == pytest.approx(3.141592653589793)


def test_rad_to_deg() -> None:
    assert rad_to_deg(3.141592653589793) == pytest.approx(180.0)


def test_shannon_entropy() -> None:
    assert shannon_entropy([0.5, 0.5]) == pytest.approx(1.0)
    assert shannon_entropy([1.0, 0.0]) == 0.0
    with pytest.raises(ValueError):
        shannon_entropy([-0.1, 1.1])


def test_softmax() -> None:
    probs = softmax([1.0, 2.0, 3.0])
    assert sum(probs) == pytest.approx(1.0)
    assert probs[2] > probs[1] > probs[0]
    assert softmax([]) == []


def test_cross_product_3d() -> None:
    assert cross_product_3d([1.0, 0.0, 0.0], [0.0, 1.0, 0.0]) == (0.0, 0.0, 1.0)
    with pytest.raises(ValueError):
        cross_product_3d([1.0, 0.0], [0.0, 1.0, 0.0])


def test_sphere_volume() -> None:
    assert sphere_volume(3.0) == pytest.approx(113.09733552923255)
    with pytest.raises(ValueError):
        sphere_volume(-1.0)


def test_sphere_surface_area() -> None:
    assert sphere_surface_area(2.0) == pytest.approx(50.26548245743669)
    with pytest.raises(ValueError):
        sphere_surface_area(-1.0)


def test_vector_normalize() -> None:
    assert vector_normalize([3.0, 4.0]) == pytest.approx([0.6, 0.8])
    with pytest.raises(ValueError):
        vector_normalize([0.0, 0.0])


def test_cylinder_volume() -> None:
    assert cylinder_volume(2.0, 5.0) == pytest.approx(62.83185307179586)
    with pytest.raises(ValueError):
        cylinder_volume(-1.0, 5.0)


def test_cone_volume() -> None:
    assert cone_volume(3.0, 4.0) == pytest.approx(37.69911184307752)
    with pytest.raises(ValueError):
        cone_volume(3.0, -1.0)


def test_angle_between_vectors() -> None:
    assert angle_between_vectors([1.0, 0.0], [0.0, 1.0]) == pytest.approx(1.5707963267948966)
    assert angle_between_vectors([1.0, 0.0], [2.0, 0.0]) == pytest.approx(0.0)


def test_angle_between_vectors_zero_vector_error() -> None:
    with pytest.raises(ValueError):
        angle_between_vectors([0.0, 0.0], [1.0, 0.0])


def test_geometry_3d_zero_dimensions() -> None:
    assert sphere_volume(0.0) == 0.0
    assert sphere_surface_area(0.0) == 0.0
    assert cylinder_volume(2.0, 0.0) == 0.0
    assert cone_volume(0.0, 5.0) == 0.0


def test_round_to_step_and_sign_value() -> None:
    assert round_to_step(1.37, 0.25) == pytest.approx(1.25)
    assert round_to_step(1.38, 0.25) == pytest.approx(1.50)
    with pytest.raises(ValueError):
        round_to_step(1.0, 0.0)
    assert sign_value(-5.0) == -1
    assert sign_value(0.0) == 0
    assert sign_value(3.2) == 1
