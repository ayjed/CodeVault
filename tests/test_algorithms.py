from __future__ import annotations

import pytest

from codevault.algorithms import (
    bfs_shortest_path,
    binary_search,
    connected_components,
    lower_bound,
    topological_sort,
)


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


def test_topological_sort() -> None:
    graph = {"deploy": ["build", "test"], "test": ["build"], "build": []}
    assert topological_sort(graph) == ["build", "test", "deploy"]

    # Implicit node ("init") and duplicate edge handling
    order = topological_sort({"b": ["a", "a"], "c": ["b", "init"]})
    assert order.index("a") < order.index("b") < order.index("c")
    assert order.index("init") < order.index("c")
    assert topological_sort({}) == []

    with pytest.raises(ValueError, match="cycle"):
        topological_sort({"a": ["b"], "b": ["a"]})


def test_bfs_shortest_path() -> None:
    graph = {"A": ["B", "C"], "B": ["D"], "C": ["D", "E"], "D": ["F"], "E": ["F"]}
    assert bfs_shortest_path(graph, "A", "F") == ["A", "B", "D", "F"]
    assert bfs_shortest_path(graph, "A", "A") == ["A"]
    assert bfs_shortest_path(graph, "F", "A") is None
    assert bfs_shortest_path({}, "A", "A") is None


def test_connected_components() -> None:
    graph = {"a": ["b"], "b": ["c"], "c": [], "x": ["y"], "z": []}
    comps = connected_components(graph)
    assert sorted(sorted(c) for c in comps) == [["a", "b", "c"], ["x", "y"], ["z"]]
    assert connected_components({}) == []
