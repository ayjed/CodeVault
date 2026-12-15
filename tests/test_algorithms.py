from __future__ import annotations

from codevault.algorithms import binary_search, lower_bound


def test_lower_bound() -> None:
    data = [10, 20, 20, 30, 50]
    assert lower_bound(data, 5) == 0
    assert lower_bound(data, 20) == 1
    assert lower_bound(data, 25) == 3
    assert lower_bound(data, 60) == 5
    assert lower_bound([], 10) == 0


def test_binary_search() -> None:
    data = [1, 3, 5, 7, 9]
    assert binary_search(data, 1) == 0
    assert binary_search(data, 5) == 2
    assert binary_search(data, 9) == 4
    assert binary_search(data, 4) == -1
    assert binary_search([], 1) == -1

    records = [{"id": 10}, {"id": 20}, {"id": 30}]
    assert binary_search(records, 20, key=lambda r: r["id"]) == 1
    assert binary_search(records, 25, key=lambda r: r["id"]) == -1
