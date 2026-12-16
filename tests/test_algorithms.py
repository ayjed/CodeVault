from __future__ import annotations

import random

import pytest

from codevault.algorithms import (
    DisjointSet,
    LRUCache,
    PrefixTrie,
    PriorityQueue,
    TTLCache,
    a_star_search,
    bfs_shortest_path,
    binary_search,
    bottom_k,
    connected_components,
    cosine_similarity,
    dijkstra_shortest_path,
    equal_range,
    graph_degrees,
    hamming_distance,
    has_cycle_directed,
    is_bipartite,
    jaccard_similarity,
    kmp_search,
    longest_common_subsequence,
    lower_bound,
    merge_intervals,
    overlap_coefficient,
    quickselect,
    reservoir_sample,
    rle_decode,
    rle_encode,
    shortest_path_unweighted,
    top_k,
    topological_sort,
    topological_sort_kahn,
    upper_bound,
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


def test_dijkstra_shortest_path() -> None:
    graph = {
        "A": [("B", 2.0), ("C", 5.0)],
        "B": [("C", 1.0), ("D", 4.0)],
        "C": [("D", 1.0)],
        "D": [],
    }
    assert dijkstra_shortest_path(graph, "A", "D") == (4.0, ["A", "B", "C", "D"])
    assert dijkstra_shortest_path(graph, "A", "A") == (0.0, ["A"])
    assert dijkstra_shortest_path(graph, "D", "A") is None
    assert dijkstra_shortest_path({}, "A", "A") is None
    with pytest.raises(ValueError, match="Negative"):
        dijkstra_shortest_path({"A": [("B", -1.0)]}, "A", "B")


def test_merge_intervals() -> None:
    assert merge_intervals([]) == []
    assert merge_intervals([(5, 7), (1, 3), (2, 6), (8, 10), (10, 12)]) == [(1, 7), (8, 12)]
    assert merge_intervals([(1, 3), (3, 5)], touch_merges=False) == [(1, 3), (3, 5)]
    assert merge_intervals([(1, 10), (2, 4)]) == [(1, 10)]
    with pytest.raises(ValueError, match="Invalid interval"):
        merge_intervals([(5, 2)])


def test_upper_bound_and_equal_range() -> None:
    data = [10, 20, 20, 20, 30]
    assert upper_bound(data, 5) == 0
    assert upper_bound(data, 20) == 4
    assert upper_bound(data, 30) == 5
    assert equal_range(data, 20) == (1, 4)
    assert equal_range(data, 25) == (4, 4)

    records = [{"k": 1}, {"k": 2}, {"k": 2}, {"k": 5}]
    assert equal_range(records, 2, key=lambda r: r["k"]) == (1, 3)


def test_prefix_trie() -> None:
    trie = PrefixTrie(["coder", "code", "cat", "code", "vault"])
    assert len(trie) == 4
    assert "code" in trie
    assert "cod" not in trie
    assert trie.starts_with("cod")
    assert not trie.starts_with("xyz")
    assert trie.autocomplete("c") == ["cat", "code", "coder"]
    assert trie.autocomplete("c", limit=2) == ["cat", "code"]
    assert trie.autocomplete("c", limit=0) == []
    assert trie.autocomplete("missing") == []
    with pytest.raises(ValueError, match="non-negative"):
        trie.autocomplete("c", limit=-1)


def test_lru_cache() -> None:
    cache: LRUCache[str, int] = LRUCache(2)
    cache.set("a", 1)
    cache.set("b", 2)
    assert cache.get("a") == 1
    cache.set("a", 10)
    cache.set("c", 3)
    assert "b" not in cache
    assert cache.keys() == ["a", "c"]
    assert cache.get("missing", -1) == -1
    assert cache.delete("a") is True
    assert cache.delete("a") is False
    cache.clear()
    assert len(cache) == 0
    with pytest.raises(ValueError, match="at least 1"):
        LRUCache(0)


def test_ttl_cache() -> None:
    now = 100.0
    cache: TTLCache[str, int] = TTLCache(default_ttl=10.0, max_size=2, clock=lambda: now)
    cache.set("a", 1)
    cache.set("b", 2, ttl=5.0)
    assert cache.get("a") == 1
    assert "b" in cache

    now = 105.0
    assert cache.get("b") is None
    assert len(cache) == 1

    cache.set("c", 3)
    cache.set("d", 4)
    assert "a" not in cache
    assert cache.get("d") == 4

    with pytest.raises(ValueError, match="default_ttl"):
        TTLCache(0.0)
    with pytest.raises(ValueError, match="max_size"):
        TTLCache(1.0, max_size=0)
    with pytest.raises(ValueError, match="ttl"):
        cache.set("x", 9, ttl=0.0)


def test_rle_encode_and_decode() -> None:
    runs = rle_encode("aaabbc")
    assert runs == [("a", 3), ("b", 2), ("c", 1)]
    assert rle_decode(runs) == ["a", "a", "a", "b", "b", "c"]
    assert rle_encode([]) == []
    assert rle_decode([("x", 0)]) == []
    with pytest.raises(ValueError, match="non-negative"):
        rle_decode([("x", -1)])


def test_reservoir_sample() -> None:
    rng1 = random.Random(42)
    rng2 = random.Random(42)
    s1 = reservoir_sample(range(100), 5, rng=rng1)
    s2 = reservoir_sample(range(100), 5, rng=rng2)
    assert s1 == s2
    assert len(s1) == 5
    assert len(set(s1)) == 5
    assert reservoir_sample([1, 2], 5) == [1, 2]
    assert reservoir_sample([1, 2, 3], 0) == []
    with pytest.raises(ValueError, match="non-negative"):
        reservoir_sample([1, 2], -1)


def test_disjoint_set() -> None:
    ds = DisjointSet(["a", "b", "c"])
    assert len(ds) == 3
    assert "a" in ds
    assert ds.union("a", "b") is True
    assert ds.union("a", "b") is False
    assert ds.connected("a", "b") is True
    assert ds.connected("a", "c") is False
    assert ds.union("c", "d") is True
    assert ds.union("b", "d") is True
    assert ds.connected("a", "d") is True
    assert ds.groups() == [{"a", "b", "c", "d"}]
    with pytest.raises(KeyError):
        ds.find("missing")


def test_priority_queue() -> None:
    pq: PriorityQueue[str] = PriorityQueue()
    assert not pq
    assert len(pq) == 0
    pq.push("later", priority=2)
    pq.push("first", priority=1)
    pq.push("tie-2", priority=1)
    assert bool(pq)
    assert len(pq) == 3
    assert pq.peek() == "first"
    assert pq.pop() == "first"
    assert pq.pop() == "tie-2"
    pq.clear()
    assert not pq
    with pytest.raises(IndexError):
        pq.pop()
    with pytest.raises(IndexError):
        pq.peek()


def test_a_star_search() -> None:
    coords = {
        (0, 0): [((1, 0), 1.0), ((0, 1), 1.0)],
        (1, 0): [((1, 1), 1.0), ((2, 0), 5.0)],
        (0, 1): [((1, 1), 3.0)],
        (1, 1): [((2, 0), 1.0)],
        (2, 0): [],
    }

    def manhattan(a: tuple[int, int], b: tuple[int, int]) -> float:
        return float(abs(a[0] - b[0]) + abs(a[1] - b[1]))

    assert a_star_search(coords, (0, 0), (2, 0), manhattan) == (
        3.0,
        [(0, 0), (1, 0), (1, 1), (2, 0)],
    )
    assert a_star_search(coords, (0, 0), (0, 0)) == (0.0, [(0, 0)])
    assert a_star_search(coords, (9, 9), (9, 9)) is None
    assert a_star_search(coords, (2, 0), (0, 0)) is None
    with pytest.raises(ValueError, match="Negative edge weight"):
        a_star_search({"A": [("B", -1.0)]}, "A", "B")


def test_kmp_search() -> None:
    assert kmp_search("ababa", "aba") == [0, 2]
    assert kmp_search("aaaa", "aa") == [0, 1, 2]
    assert kmp_search("hello world", "world") == [6]
    assert kmp_search("hello", "xyz") == []
    assert kmp_search("hello", "") == []
    assert kmp_search("ab", "abcd") == []


def test_set_similarities() -> None:
    assert jaccard_similarity([1, 2, 2], [2, 3]) == pytest.approx(1 / 3)
    assert jaccard_similarity([], []) == 1.0
    assert jaccard_similarity([1], []) == 0.0
    assert overlap_coefficient([1, 2], [1, 2, 3, 4]) == 1.0
    assert overlap_coefficient([1, 2], [2, 3, 4]) == 0.5
    assert overlap_coefficient([], []) == 1.0
    assert overlap_coefficient([1], []) == 0.0


def test_cosine_similarity() -> None:
    assert cosine_similarity([1.0, 0.0], [1.0, 0.0]) == pytest.approx(1.0)
    assert cosine_similarity([1.0, 0.0], [0.0, 1.0]) == pytest.approx(0.0)
    assert cosine_similarity([1.0, 0.0], [-1.0, 0.0]) == pytest.approx(-1.0)
    assert cosine_similarity([0.0, 0.0], [1.0, 2.0]) == 0.0
    with pytest.raises(ValueError, match="lengths must match"):
        cosine_similarity([1.0], [1.0, 2.0])
    with pytest.raises(ValueError, match="must not be empty"):
        cosine_similarity([], [])


def test_longest_common_subsequence() -> None:
    assert longest_common_subsequence([1, 3, 4, 1, 2], [3, 4, 1, 2, 1]) == [3, 4, 1, 2]
    assert longest_common_subsequence("ABC", "DEF") == []
    assert longest_common_subsequence([], [1, 2]) == []
    assert longest_common_subsequence([1, 2], [1, 2]) == [1, 2]


def test_top_k_and_bottom_k() -> None:
    words = ["pear", "fig", "apple", "banana"]
    assert top_k([10, 4, 7, 1, 9], 2) == [10, 9]
    assert bottom_k([10, 4, 7, 1, 9], 2) == [1, 4]
    assert top_k(words, 2, key=len) == ["banana", "apple"]
    assert bottom_k(words, 2, key=len) == ["fig", "pear"]
    assert top_k(words, 0) == []
    assert bottom_k([], 3) == []
    with pytest.raises(ValueError, match="non-negative"):
        top_k([1], -1)
    with pytest.raises(ValueError, match="non-negative"):
        bottom_k([1], -1)


def test_hamming_distance() -> None:
    assert hamming_distance("karolin", "kathrin") == 3
    assert hamming_distance([1, 0, 1], [1, 1, 0]) == 2
    assert hamming_distance("", "") == 0
    with pytest.raises(ValueError, match="equal length"):
        hamming_distance("ab", "abc")


def test_quickselect() -> None:
    data = [9, 1, 5, 3, 7, 3]
    assert [quickselect(data, i) for i in range(len(data))] == sorted(data)
    assert data == [9, 1, 5, 3, 7, 3]
    with pytest.raises(IndexError):
        quickselect([], 0)
    with pytest.raises(IndexError):
        quickselect(data, -1)
    with pytest.raises(IndexError):
        quickselect(data, 6)


def test_graph_degrees() -> None:
    assert graph_degrees({"a": ["b", "c"], "b": ["a"], "c": []}) == {"a": 2, "b": 1, "c": 0}


def test_is_bipartite() -> None:
    assert is_bipartite({1: [2], 2: [1, 3], 3: [2]}) is True
    assert is_bipartite({1: [2, 3], 2: [1, 3], 3: [1, 2]}) is False


def test_has_cycle_directed() -> None:
    assert has_cycle_directed({1: [2], 2: [3], 3: [1]}) is True
    assert has_cycle_directed({1: [2], 2: [3], 3: []}) is False


def test_shortest_path_unweighted() -> None:
    g = {1: [2, 3], 2: [4], 3: [4], 4: []}
    assert shortest_path_unweighted(g, 1, 4) in ([1, 2, 4], [1, 3, 4])
    assert shortest_path_unweighted(g, 4, 1) is None
    assert shortest_path_unweighted(g, 1, 1) == [1]


def test_topological_sort_kahn() -> None:
    order = topological_sort_kahn({"a": ["b", "c"], "b": ["d"], "c": ["d"], "d": []})
    assert order.index("a") < order.index("b") < order.index("d")
    with pytest.raises(ValueError):
        topological_sort_kahn({1: [2], 2: [1]})


def test_graph_missing_and_disconnected_cases() -> None:
    assert shortest_path_unweighted({1: [2], 2: []}, 99, 99) is None
    assert topological_sort_kahn({1: [], 2: []}) == [1, 2]
