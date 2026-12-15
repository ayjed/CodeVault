from __future__ import annotations

import pytest

from codevault.iterators import (
    accumulate_iter,
    batched,
    chunked_by_predicate,
    consume,
    count_iter,
    count_true,
    cycle_n,
    deduplicate_iter,
    drop_until,
    first,
    first_where,
    interleave,
    iter_non_empty_lines,
    nth_item,
    pad_iter,
    pairwise_iter,
    peekable,
    repeat_each,
    skip_none,
    split_after,
    split_before,
    take,
    take_every_n,
    window_iter,
    zip_longest_fill,
)


def test_batched() -> None:
    assert list(batched(range(5), 2)) == [(0, 1), (2, 3), (4,)]
    assert list(batched([], 3)) == []
    with pytest.raises(ValueError, match="at least one"):
        list(batched([1, 2], 0))


def test_take() -> None:
    assert take(range(10), 3) == [0, 1, 2]
    assert take(range(2), 5) == [0, 1]
    assert take(range(5), 0) == []
    with pytest.raises(ValueError, match="non-negative"):
        take(range(5), -1)


def test_first() -> None:
    assert first([1, 3, 4, 6], predicate=lambda x: x % 2 == 0) == 4
    assert first([1, 3, 5], predicate=lambda x: x % 2 == 0, default=-1) == -1
    assert first([], default=99) == 99
    assert first(["x", "y"]) == "x"


def test_interleave() -> None:
    assert list(interleave([1, 2, 3], [10, 20], [100])) == [1, 10, 100, 2, 20, 3]
    assert list(interleave()) == []


def test_consume() -> None:
    it = iter([1, 2, 3, 4, 5])
    consume(it, 2)
    assert list(it) == [3, 4, 5]

    it2 = iter([1, 2, 3])
    consume(it2)
    assert list(it2) == []

    with pytest.raises(ValueError, match="non-negative"):
        consume(iter([1]), -1)


def test_peekable() -> None:
    it = peekable([10, 20])
    assert bool(it) is True
    assert it.peek() == 10
    assert it.peek() == 10
    assert next(it) == 10
    assert it.peek() == 20
    assert next(it) == 20
    assert bool(it) is False
    assert it.peek(default="end") == "end"
    with pytest.raises(StopIteration):
        it.peek()


def test_pairwise_iter_and_window_iter() -> None:
    assert list(pairwise_iter([1, 2, 3, 4])) == [(1, 2), (2, 3), (3, 4)]
    assert list(pairwise_iter([1])) == []

    assert list(window_iter([1, 2, 3, 4], 2)) == [(1, 2), (2, 3), (3, 4)]
    assert list(window_iter([1, 2, 3, 4, 5], 3, step=2)) == [(1, 2, 3), (3, 4, 5)]
    assert list(window_iter([1, 2, 3, 4, 5, 6], 2, step=3)) == [(1, 2), (4, 5)]
    assert list(window_iter([1], 3)) == []
    with pytest.raises(ValueError, match="size"):
        list(window_iter([1, 2], 0))
    with pytest.raises(ValueError, match="step"):
        list(window_iter([1, 2], 2, step=0))


def test_cycle_n_and_deduplicate_iter() -> None:
    assert list(cycle_n((x for x in [1, 2]), 3)) == [1, 2, 1, 2, 1, 2]
    assert list(cycle_n([1, 2], 1)) == [1, 2]
    assert list(cycle_n([1, 2], 0)) == []
    with pytest.raises(ValueError, match="non-negative"):
        list(cycle_n([1], -1))

    assert list(deduplicate_iter([1, 2, 1, 3, 2])) == [1, 2, 3]
    assert list(deduplicate_iter(["A", "a", "B", "b"], key=str.lower)) == ["A", "B"]


def test_nth_item_and_split_before() -> None:
    assert nth_item((x * 10 for x in range(5)), 3) == 30
    assert nth_item([1, 2], 5, default=-1) == -1
    with pytest.raises(ValueError, match="non-negative"):
        nth_item([1], -1)

    assert list(split_before([1, 2, 0, 3, 0, 4], lambda x: x == 0)) == [
        [1, 2],
        [0, 3],
        [0, 4],
    ]
    assert list(split_before([0, 1, 2], lambda x: x == 0)) == [[0, 1, 2]]
    assert list(split_before([], lambda _: True)) == []


def test_zip_longest_fill_and_drop_until() -> None:
    assert list(zip_longest_fill([1, 2], ["a"], fillvalue="-")) == [(1, "a"), (2, "-")]
    assert list(drop_until([1, 2, 3, 4, 1], lambda x: x >= 3)) == [3, 4, 1]
    assert list(drop_until([1, 2], lambda x: x > 10)) == []


def test_pad_iter_and_split_after() -> None:
    assert list(pad_iter([1, 2], 4, fillvalue=0)) == [1, 2, 0, 0]
    assert list(pad_iter([1, 2, 3], 2, fillvalue=0)) == [1, 2, 3]
    assert list(pad_iter([], 2)) == [None, None]
    with pytest.raises(ValueError, match="non-negative"):
        list(pad_iter([1], -1))

    assert list(split_after([1, 0, 2, 3, 0, 4], lambda x: x == 0)) == [
        [1, 0],
        [2, 3, 0],
        [4],
    ]
    assert list(split_after([1, 0], lambda x: x == 0)) == [[1, 0]]
    assert list(split_after([], lambda _: True)) == []


def test_accumulate_iter_and_count_iter() -> None:
    assert list(accumulate_iter([1, 2, 3, 4])) == [1, 3, 6, 10]
    assert list(accumulate_iter([1, 2, 3], lambda a, b: a * b)) == [1, 2, 6]
    assert list(accumulate_iter([2, 3], initial=10)) == [10, 12, 15]
    assert list(accumulate_iter([2, 3], lambda a, b: a * b, initial=10)) == [10, 20, 60]

    assert count_iter(x for x in range(5)) == 5
    assert count_iter([1, 2, 3, 4, 5], lambda x: x > 3) == 2
    assert count_iter([]) == 0


def test_repeat_each() -> None:
    assert list(repeat_each(["a", "b"], 2)) == ["a", "a", "b", "b"]
    assert list(repeat_each(["a", "b"], 0)) == []
    with pytest.raises(ValueError, match="non-negative"):
        list(repeat_each([1], -1))


def test_chunked_by_predicate() -> None:
    assert list(chunked_by_predicate([1, 2, 0, 3, 4, 5, 0], lambda x: x > 0)) == [
        [1, 2],
        [3, 4, 5],
    ]
    assert list(chunked_by_predicate([0, 0], lambda x: x > 0)) == []


def test_skip_none() -> None:
    assert list(skip_none([1, None, 0, None, 2])) == [1, 0, 2]
    assert list(skip_none([None])) == []


def test_iter_non_empty_lines() -> None:
    assert list(iter_non_empty_lines([" a ", "", "  ", "b\n"])) == ["a", "b"]
    assert list(iter_non_empty_lines(["  ", "x"], strip=False)) == ["  ", "x"]


def test_count_true() -> None:
    assert count_true([0, 1, "", "ok", None, True]) == 3
    assert count_true([]) == 0


def test_take_every_n() -> None:
    assert list(take_every_n(range(7), 2)) == [0, 2, 4, 6]
    with pytest.raises(ValueError, match="at least 1"):
        list(take_every_n([1, 2], 0))


def test_first_where() -> None:
    assert first_where([1, 4, 6], lambda x: x > 3) == 4
    assert first_where([1, 2], lambda x: x > 5, default=-1) == -1
