from __future__ import annotations

import pytest

from codevault.collections import (
    chunk,
    flatten,
    frequency_map,
    group_by,
    most_common,
    partition,
    sliding_window,
    unique_ordered,
)


def test_chunk() -> None:
    assert chunk([1, 2, 3, 4, 5], 2) == [[1, 2], [3, 4], [5]]
    assert chunk((x for x in range(4)), 2) == [[0, 1], [2, 3]]
    assert chunk([], 3) == []
    with pytest.raises(ValueError, match="positive"):
        chunk([1, 2], 0)


def test_unique_ordered() -> None:
    assert unique_ordered(["a", "b", "a", "c", "b"]) == ["a", "b", "c"]
    items = [{"id": 1, "n": "a"}, {"id": 2, "n": "b"}, {"id": 1, "n": "c"}]
    assert unique_ordered(items, key=lambda x: x["id"]) == [
        {"id": 1, "n": "a"},
        {"id": 2, "n": "b"},
    ]
    assert unique_ordered([]) == []


def test_flatten() -> None:
    assert flatten([1, [2, [3, 4]], 5]) == [1, 2, 3, 4, 5]
    assert flatten([1, [2, [3, 4]], 5], depth=1) == [1, 2, [3, 4], 5]
    assert flatten([1, [2, [3]]], depth=0) == [1, [2, [3]]]
    assert flatten(["ab", b"cd", [1, (2, 3)]]) == ["ab", b"cd", 1, 2, 3]
    with pytest.raises(ValueError, match="non-negative"):
        flatten([1, 2], depth=-1)


def test_group_by() -> None:
    assert group_by(["apple", "apricot", "banana"], lambda s: s[0]) == {
        "a": ["apple", "apricot"],
        "b": ["banana"],
    }
    assert group_by([], lambda x: x) == {}


def test_partition() -> None:
    evens, odds = partition([1, 2, 3, 4, 5], lambda x: x % 2 == 0)
    assert evens == [2, 4]
    assert odds == [1, 3, 5]


def test_sliding_window() -> None:
    assert sliding_window([1, 2, 3, 4], 3) == [(1, 2, 3), (2, 3, 4)]
    assert sliding_window([1, 2], 3) == []
    assert sliding_window((x for x in range(3)), 1) == [(0,), (1,), (2,)]
    with pytest.raises(ValueError, match="positive"):
        sliding_window([1, 2], 0)


def test_frequency_map_and_most_common() -> None:
    assert frequency_map(["a", "b", "a", "c", "a"]) == {"a": 3, "b": 1, "c": 1}
    assert frequency_map([]) == {}
    assert most_common(["x", "y", "x", "z", "x", "y"], 2) == [("x", 3), ("y", 2)]
    assert most_common(["a", "b"], 0) == []
    assert most_common(["a", "b", "a"]) == [("a", 2), ("b", 1)]
    with pytest.raises(ValueError, match="non-negative"):
        most_common(["a"], -1)
