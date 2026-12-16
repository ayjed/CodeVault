"""Classic searching, ordering, and graph algorithms."""

from __future__ import annotations

import heapq
import math
import random
import time
from collections import OrderedDict, deque
from collections.abc import Callable, Hashable, Iterable, Mapping, Sequence
from typing import Any, Generic, Protocol, TypeVar, cast


class _Comparable(Protocol):
    def __lt__(self, other: Any, /) -> bool: ...


T = TypeVar("T")
C = TypeVar("C", bound=_Comparable)
K = TypeVar("K", bound=Hashable)
V = TypeVar("V")


def lower_bound(
    items: Sequence[T],
    target: C,
    *,
    key: Callable[[T], C] | None = None,
) -> int:
    """Return the first index in sorted ``items`` whose value is ``>= target``.

    Returns ``len(items)`` if all elements are strictly less than ``target``.

    Example:
        >>> lower_bound([10, 20, 20, 30], 20)
        1
    """
    low = 0
    high = len(items)
    while low < high:
        mid = (low + high) // 2
        val: object = key(items[mid]) if key is not None else items[mid]
        if val < target:  # type: ignore[operator]
            low = mid + 1
        else:
            high = mid
    return low


def binary_search(
    items: Sequence[T],
    target: C,
    *,
    key: Callable[[T], C] | None = None,
) -> int:
    """Search sorted ``items`` for ``target`` and return its index, or ``-1`` if absent.

    Example:
        >>> binary_search([1, 3, 5, 7, 9], 5)
        2
        >>> binary_search([1, 3, 5, 7, 9], 4)
        -1
    """
    idx = lower_bound(items, target, key=key)
    if idx < len(items):
        val: object = key(items[idx]) if key is not None else items[idx]
        if val == target:
            return idx
    return -1


def topological_sort(dependencies: Mapping[K, Iterable[K]]) -> list[K]:
    """Return a topological ordering for ``dependencies`` (node -> prerequisites).

    Every prerequisite listed for a node appears before that node in the result.
    Nodes only appearing as prerequisites are automatically included.

    Raises:
        ValueError: If the dependency graph contains a cycle.

    Example:
        >>> topological_sort({"deploy": ["build", "test"], "test": ["build"], "build": []})
        ['build', 'test', 'deploy']
    """
    in_degree: dict[K, int] = {}
    dependents: dict[K, list[K]] = {}

    for node, prereqs in dependencies.items():
        in_degree.setdefault(node, 0)
        dependents.setdefault(node, [])
        seen_prereqs: set[K] = set()
        for prereq in prereqs:
            in_degree.setdefault(prereq, 0)
            dependents.setdefault(prereq, [])
            if prereq not in seen_prereqs:
                seen_prereqs.add(prereq)
                dependents[prereq].append(node)
                in_degree[node] += 1

    queue: deque[K] = deque(node for node, deg in in_degree.items() if deg == 0)
    ordered: list[K] = []
    while queue:
        current = queue.popleft()
        ordered.append(current)
        for nxt in dependents[current]:
            in_degree[nxt] -= 1
            if in_degree[nxt] == 0:
                queue.append(nxt)

    if len(ordered) != len(in_degree):
        raise ValueError("Dependency graph contains a cycle")
    return ordered


def bfs_shortest_path(
    graph: Mapping[K, Iterable[K]],
    start: K,
    goal: K,
) -> list[K] | None:
    """Find a shortest unweighted path from ``start`` to ``goal`` using BFS.

    Returns ``None`` if ``goal`` is not reachable from ``start`` (or missing).

    Example:
        >>> bfs_shortest_path({"A": ["B", "C"], "B": ["D"], "C": ["D"]}, "A", "D")
        ['A', 'B', 'D']
    """
    if start == goal:
        return [start] if start in graph else None

    visited: set[K] = {start}
    parent: dict[K, K] = {}
    queue: deque[K] = deque([start])

    while queue:
        node = queue.popleft()
        for neighbor in graph.get(node, ()):
            if neighbor in visited:
                continue
            visited.add(neighbor)
            parent[neighbor] = node
            if neighbor == goal:
                path = [goal]
                curr = goal
                while curr in parent:
                    curr = parent[curr]
                    path.append(curr)
                path.reverse()
                return path
            queue.append(neighbor)
    return None


def connected_components(graph: Mapping[K, Iterable[K]]) -> list[set[K]]:
    """Return undirected connected components for an adjacency mapping.

    Treats every edge ``u -> v`` as bidirectional so disconnected or asymmetric
    input mappings still yield accurate components.

    Example:
        >>> sorted(len(c) for c in connected_components({"a": ["b"], "b": [], "c": []}))
        [1, 2]
    """
    undirected: dict[K, set[K]] = {}
    for node, neighbors in graph.items():
        undirected.setdefault(node, set())
        for neighbor in neighbors:
            undirected.setdefault(neighbor, set()).add(node)
            undirected[node].add(neighbor)

    visited: set[K] = set()
    components: list[set[K]] = []
    for node in undirected:
        if node in visited:
            continue
        component: set[K] = set()
        queue: deque[K] = deque([node])
        visited.add(node)
        while queue:
            curr = queue.popleft()
            component.add(curr)
            for neighbor in undirected[curr]:
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append(neighbor)
        components.append(component)
    return components


def dijkstra_shortest_path(
    graph: Mapping[K, Iterable[tuple[K, float]]],
    start: K,
    goal: K,
) -> tuple[float, list[K]] | None:
    """Find a minimum-cost path from ``start`` to ``goal`` using Dijkstra's algorithm.

    Each edge is ``(neighbor, weight)`` with ``weight >= 0``.
    Returns ``(total_cost, path)`` or ``None`` if unreachable.

    Raises:
        ValueError: If any traversed edge weight is negative.

    Example:
        >>> dijkstra_shortest_path({"A": [("B", 2), ("C", 5)], "B": [("C", 1)]}, "A", "C")
        (3.0, ['A', 'B', 'C'])
    """
    if start == goal:
        return (0.0, [start]) if start in graph else None

    dist: dict[K, float] = {start: 0.0}
    parent: dict[K, K] = {}
    counter = 0
    heap: list[tuple[float, int, K]] = [(0.0, counter, start)]
    visited: set[K] = set()

    while heap:
        cost, _, node = heapq.heappop(heap)
        if node in visited:
            continue
        visited.add(node)
        if node == goal:
            path = [goal]
            curr = goal
            while curr in parent:
                curr = parent[curr]
                path.append(curr)
            path.reverse()
            return cost, path

        for neighbor, weight in graph.get(node, ()):
            if weight < 0:
                raise ValueError(f"Negative edge weight {weight} is not supported")
            if neighbor in visited:
                continue
            new_cost = cost + float(weight)
            if new_cost < dist.get(neighbor, float("inf")):
                dist[neighbor] = new_cost
                parent[neighbor] = node
                counter += 1
                heapq.heappush(heap, (new_cost, counter, neighbor))
    return None


def merge_intervals(
    intervals: Iterable[tuple[C, C]],
    *,
    touch_merges: bool = True,
) -> list[tuple[C, C]]:
    """Merge overlapping (and optionally adjacent) closed intervals ``(start, end)``.

    Raises:
        ValueError: If any interval has ``start > end``.

    Example:
        >>> merge_intervals([(1, 3), (2, 6), (8, 10), (10, 12)])
        [(1, 6), (8, 12)]
    """
    items = list(intervals)
    for start, end in items:
        if end < start:
            raise ValueError(f"Invalid interval ({start!r}, {end!r}): start exceeds end")
    if not items:
        return []

    items.sort(key=lambda pair: (pair[0], pair[1]))
    merged: list[tuple[C, C]] = [items[0]]
    for start, end in items[1:]:
        prev_start, prev_end = merged[-1]
        overlaps = (not (prev_end < start)) if touch_merges else (start < prev_end)
        if overlaps:
            new_end = prev_end if end < prev_end else end
            merged[-1] = (prev_start, new_end)
        else:
            merged.append((start, end))
    return merged


def upper_bound(
    items: Sequence[T],
    target: C,
    *,
    key: Callable[[T], C] | None = None,
) -> int:
    """Return the first index in sorted ``items`` whose value is strictly ``> target``.

    Example:
        >>> upper_bound([10, 20, 20, 30], 20)
        3
    """
    low = 0
    high = len(items)
    while low < high:
        mid = (low + high) // 2
        val: object = key(items[mid]) if key is not None else items[mid]
        if target < val:
            high = mid
        else:
            low = mid + 1
    return low


def equal_range(
    items: Sequence[T],
    target: C,
    *,
    key: Callable[[T], C] | None = None,
) -> tuple[int, int]:
    """Return ``(start, stop)`` slice indices for all occurrences of ``target`` in sorted ``items``.

    Example:
        >>> equal_range([10, 20, 20, 30], 20)
        (1, 3)
    """
    return lower_bound(items, target, key=key), upper_bound(items, target, key=key)


class _TrieNode:
    __slots__ = ("children", "is_end")

    def __init__(self) -> None:
        self.children: dict[str, _TrieNode] = {}
        self.is_end: bool = False


class PrefixTrie:
    """In-memory prefix tree (trie) supporting exact lookup and sorted autocomplete.

    Example:
        >>> trie = PrefixTrie(["code", "coder", "vault"])
        >>> trie.autocomplete("cod")
        ['code', 'coder']
    """

    def __init__(self, words: Iterable[str] = ()) -> None:
        self._root = _TrieNode()
        self._size = 0
        for word in words:
            self.insert(word)

    def __len__(self) -> int:
        return self._size

    def __contains__(self, word: object) -> bool:
        return isinstance(word, str) and self.contains(word)

    def insert(self, word: str) -> None:
        """Insert ``word`` into the trie."""
        node = self._root
        for ch in word:
            node = node.children.setdefault(ch, _TrieNode())
        if not node.is_end:
            node.is_end = True
            self._size += 1

    def _find_node(self, text: str) -> _TrieNode | None:
        node = self._root
        for ch in text:
            child = node.children.get(ch)
            if child is None:
                return None
            node = child
        return node

    def contains(self, word: str) -> bool:
        """Return ``True`` if ``word`` was inserted as a complete entry."""
        node = self._find_node(word)
        return node is not None and node.is_end

    def starts_with(self, prefix: str) -> bool:
        """Return ``True`` if at least one stored word starts with ``prefix``."""
        return self._find_node(prefix) is not None

    def autocomplete(self, prefix: str, *, limit: int | None = None) -> list[str]:
        """Return stored words starting with ``prefix`` in lexicographical order."""
        if limit is not None and limit < 0:
            raise ValueError("limit must be non-negative")
        start_node = self._find_node(prefix)
        if start_node is None or limit == 0:
            return []

        results: list[str] = []
        stack: list[tuple[_TrieNode, str]] = [(start_node, prefix)]
        while stack:
            node, current = stack.pop()
            if node.is_end:
                results.append(current)
                if limit is not None and len(results) >= limit:
                    break
            for ch in sorted(node.children.keys(), reverse=True):
                stack.append((node.children[ch], f"{current}{ch}"))
        return results


class LRUCache(Generic[K, V]):
    """Capacity-bounded Least Recently Used (LRU) cache container.

    Raises:
        ValueError: If ``capacity < 1``.

    Example:
        >>> cache: LRUCache[str, int] = LRUCache(2)
        >>> cache.set("a", 1); cache.set("b", 2); _ = cache.get("a"); cache.set("c", 3)
        >>> "b" in cache
        False
    """

    def __init__(self, capacity: int) -> None:
        if capacity < 1:
            raise ValueError("capacity must be at least 1")
        self.capacity = capacity
        self._store: OrderedDict[K, V] = OrderedDict()

    def __len__(self) -> int:
        return len(self._store)

    def __contains__(self, key: object) -> bool:
        return key in self._store

    def get(self, key: K, default: V | None = None) -> V | None:
        """Return value for ``key`` and mark it most-recently used, or ``default``."""
        if key not in self._store:
            return default
        self._store.move_to_end(key)
        return self._store[key]

    def set(self, key: K, value: V) -> None:
        """Insert or update ``key`` with ``value``, evicting least-recently-used if full."""
        if key in self._store:
            self._store.move_to_end(key)
        self._store[key] = value
        if len(self._store) > self.capacity:
            self._store.popitem(last=False)

    def delete(self, key: K) -> bool:
        """Remove ``key`` if present, returning ``True`` if deleted."""
        if key in self._store:
            del self._store[key]
            return True
        return False

    def clear(self) -> None:
        """Remove all entries from the cache."""
        self._store.clear()

    def keys(self) -> list[K]:
        """Return cached keys ordered from least-recently to most-recently used."""
        return list(self._store.keys())


class TTLCache(Generic[K, V]):
    """In-memory key-value cache with per-entry time-to-live (TTL) expiration."""

    def __init__(
        self,
        default_ttl: float,
        *,
        max_size: int | None = None,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        if default_ttl <= 0:
            raise ValueError("default_ttl must be positive")
        if max_size is not None and max_size < 1:
            raise ValueError("max_size must be at least 1")
        self.default_ttl = default_ttl
        self.max_size = max_size
        self._clock = clock
        self._store: OrderedDict[K, tuple[V, float]] = OrderedDict()

    def purge_expired(self) -> int:
        """Remove all expired entries and return the number of evicted keys."""
        now = self._clock()
        expired = [k for k, (_, expires_at) in self._store.items() if now >= expires_at]
        for key in expired:
            del self._store[key]
        return len(expired)

    def __len__(self) -> int:
        self.purge_expired()
        return len(self._store)

    def __contains__(self, key: object) -> bool:
        self.purge_expired()
        return key in self._store

    def set(self, key: K, value: V, *, ttl: float | None = None) -> None:
        """Store ``key`` with ``value`` expiring after ``ttl`` (or ``default_ttl``) seconds."""
        effective_ttl = self.default_ttl if ttl is None else ttl
        if effective_ttl <= 0:
            raise ValueError("ttl must be positive")
        self.purge_expired()
        if key in self._store:
            self._store.move_to_end(key)
        self._store[key] = (value, self._clock() + effective_ttl)
        if self.max_size is not None and len(self._store) > self.max_size:
            self._store.popitem(last=False)

    def get(self, key: K, default: V | None = None) -> V | None:
        """Return non-expired value for ``key``, or ``default`` if absent/expired."""
        entry = self._store.get(key)
        if entry is None:
            return default
        value, expires_at = entry
        if self._clock() >= expires_at:
            del self._store[key]
            return default
        return value


def rle_encode(items: Iterable[T]) -> list[tuple[T, int]]:
    """Run-length encode consecutive equal items into ``(item, count)`` pairs.

    Example:
        >>> rle_encode("aaabbc")
        [('a', 3), ('b', 2), ('c', 1)]
    """
    runs: list[tuple[T, int]] = []
    for item in items:
        if runs and runs[-1][0] == item:
            runs[-1] = (item, runs[-1][1] + 1)
        else:
            runs.append((item, 1))
    return runs


def rle_decode(runs: Iterable[tuple[T, int]]) -> list[T]:
    """Decode ``(item, count)`` run-length pairs back into a flat list.

    Raises:
        ValueError: If any ``count`` is negative.
    """
    result: list[T] = []
    for item, count in runs:
        if count < 0:
            raise ValueError("Run count must be non-negative")
        result.extend([item] * count)
    return result


def reservoir_sample(
    items: Iterable[T],
    k: int,
    *,
    rng: random.Random | None = None,
) -> list[T]:
    """Uniformly sample up to ``k`` items from a stream of unknown length (Algorithm R).

    Raises:
        ValueError: If ``k < 0``.
    """
    if k < 0:
        raise ValueError("k must be non-negative")
    if k == 0:
        return []

    generator = rng if rng is not None else random
    reservoir: list[T] = []
    for idx, item in enumerate(items):
        if idx < k:
            reservoir.append(item)
        else:
            slot = generator.randint(0, idx)
            if slot < k:
                reservoir[slot] = item
    return reservoir


class DisjointSet(Generic[K]):
    """Union-Find (Disjoint Set Union) with path compression and union by rank.

    Example:
        >>> ds = DisjointSet(["a", "b", "c"])
        >>> ds.union("a", "b")
        True
        >>> ds.connected("a", "b")
        True
    """

    def __init__(self, items: Iterable[K] = ()) -> None:
        self._parent: dict[K, K] = {}
        self._rank: dict[K, int] = {}
        for item in items:
            self.add(item)

    def __len__(self) -> int:
        return len(self._parent)

    def __contains__(self, item: object) -> bool:
        return item in self._parent

    def add(self, item: K) -> None:
        """Register ``item`` as its own singleton set if not already present."""
        if item not in self._parent:
            self._parent[item] = item
            self._rank[item] = 0

    def find(self, item: K) -> K:
        """Return the canonical representative for ``item`` with path compression."""
        if item not in self._parent:
            raise KeyError(item)
        root = item
        while self._parent[root] != root:
            root = self._parent[root]
        curr = item
        while curr != root:
            nxt = self._parent[curr]
            self._parent[curr] = root
            curr = nxt
        return root

    def union(self, a: K, b: K) -> bool:
        """Merge the sets containing ``a`` and ``b``, returning ``True`` if merged."""
        self.add(a)
        self.add(b)
        root_a = self.find(a)
        root_b = self.find(b)
        if root_a == root_b:
            return False
        if self._rank[root_a] < self._rank[root_b]:
            root_a, root_b = root_b, root_a
        self._parent[root_b] = root_a
        if self._rank[root_a] == self._rank[root_b]:
            self._rank[root_a] += 1
        return True

    def connected(self, a: K, b: K) -> bool:
        """Return ``True`` if ``a`` and ``b`` belong to the same set."""
        return a in self._parent and b in self._parent and self.find(a) == self.find(b)

    def groups(self) -> list[set[K]]:
        """Return all disjoint sets as a list of sets."""
        buckets: dict[K, set[K]] = {}
        for item in self._parent:
            buckets.setdefault(self.find(item), set()).add(item)
        return list(buckets.values())


class PriorityQueue(Generic[T]):
    """Stable min-heap priority queue ordering items by ascending priority.

    Example:
        >>> pq: PriorityQueue[str] = PriorityQueue()
        >>> pq.push("low", priority=5)
        >>> pq.push("high", priority=1)
        >>> pq.pop()
        'high'
    """

    def __init__(self) -> None:
        self._heap: list[tuple[float, int, T]] = []
        self._counter = 0

    def push(self, item: T, priority: float = 0.0) -> None:
        """Push an item with a numeric priority (smaller pops first)."""
        heapq.heappush(self._heap, (priority, self._counter, item))
        self._counter += 1

    def pop(self) -> T:
        """Remove and return the lowest-priority item.

        Raises:
            IndexError: If the priority queue is empty.
        """
        if not self._heap:
            raise IndexError("pop from an empty PriorityQueue")
        _, _, item = heapq.heappop(self._heap)
        return item

    def peek(self) -> T:
        """Return the lowest-priority item without removing it.

        Raises:
            IndexError: If the priority queue is empty.
        """
        if not self._heap:
            raise IndexError("peek from an empty PriorityQueue")
        return self._heap[0][2]

    def clear(self) -> None:
        """Remove all items from the priority queue."""
        self._heap.clear()

    def __len__(self) -> int:
        return len(self._heap)

    def __bool__(self) -> bool:
        return bool(self._heap)


def a_star_search(
    graph: Mapping[K, Iterable[tuple[K, float]]],
    start: K,
    goal: K,
    heuristic: Callable[[K, K], float] | None = None,
) -> tuple[float, list[K]] | None:
    """Find a minimum-cost path from ``start`` to ``goal`` using A* search.

    Each edge is ``(neighbor, weight)`` with ``weight >= 0``.
    When ``heuristic`` is ``None``, a zero heuristic is used (equivalent to
    Dijkstra's algorithm). Returns ``(total_cost, path)`` or ``None`` if unreachable.

    Raises:
        ValueError: If any traversed edge weight is negative.

    Example:
        >>> graph = {"A": [("B", 1), ("C", 4)], "B": [("C", 2)], "C": []}
        >>> a_star_search(graph, "A", "C", lambda u, v: 0.0)
        (3.0, ['A', 'B', 'C'])
    """
    if start == goal:
        return (0.0, [start]) if start in graph else None

    h_fn = heuristic if heuristic is not None else (lambda _u, _v: 0.0)
    g_score: dict[K, float] = {start: 0.0}
    parent: dict[K, K] = {}
    counter = 0
    heap: list[tuple[float, float, int, K]] = [(float(h_fn(start, goal)), 0.0, counter, start)]
    closed: set[K] = set()

    while heap:
        _, g_curr, _, node = heapq.heappop(heap)
        if node in closed:
            continue
        closed.add(node)
        if node == goal:
            path = [goal]
            curr = goal
            while curr in parent:
                curr = parent[curr]
                path.append(curr)
            path.reverse()
            return g_curr, path

        for neighbor, weight in graph.get(node, ()):
            if weight < 0:
                raise ValueError(f"Negative edge weight {weight} is not supported")
            if neighbor in closed:
                continue
            tentative_g = g_curr + float(weight)
            if tentative_g < g_score.get(neighbor, float("inf")):
                g_score[neighbor] = tentative_g
                parent[neighbor] = node
                counter += 1
                f_score = tentative_g + float(h_fn(neighbor, goal))
                heapq.heappush(heap, (f_score, tentative_g, counter, neighbor))
    return None


def kmp_search(text: str, pattern: str) -> list[int]:
    """Return all starting indices of ``pattern`` in ``text`` using KMP.

    Supports overlapping matches. Returns an empty list if ``pattern`` is empty.

    Example:
        >>> kmp_search("ababa", "aba")
        [0, 2]
    """
    if not pattern or len(pattern) > len(text):
        return []

    lps = [0] * len(pattern)
    prefix_len = 0
    for i in range(1, len(pattern)):
        while prefix_len > 0 and pattern[i] != pattern[prefix_len]:
            prefix_len = lps[prefix_len - 1]
        if pattern[i] == pattern[prefix_len]:
            prefix_len += 1
            lps[i] = prefix_len

    matches: list[int] = []
    j = 0
    for i, ch in enumerate(text):
        while j > 0 and ch != pattern[j]:
            j = lps[j - 1]
        if ch == pattern[j]:
            j += 1
            if j == len(pattern):
                matches.append(i - len(pattern) + 1)
                j = lps[j - 1]
    return matches


def jaccard_similarity(a: Iterable[K], b: Iterable[K]) -> float:
    """Compute the Jaccard similarity coefficient ``|A & B| / |A | B|`` of two iterables.

    Returns ``1.0`` when both inputs are empty.

    Example:
        >>> jaccard_similarity(["a", "b", "c"], ["b", "c", "d"])
        0.5
    """
    set_a = set(a)
    set_b = set(b)
    if not set_a and not set_b:
        return 1.0
    union = set_a | set_b
    return len(set_a & set_b) / len(union)


def overlap_coefficient(a: Iterable[K], b: Iterable[K]) -> float:
    """Compute the Szymkiewicz-Simpson overlap coefficient ``|A & B| / min(|A|, |B|)``.

    Returns ``1.0`` when both inputs are empty and ``0.0`` when only one is empty.

    Example:
        >>> overlap_coefficient({1, 2}, {1, 2, 3, 4})
        1.0
    """
    set_a = set(a)
    set_b = set(b)
    if not set_a and not set_b:
        return 1.0
    min_len = min(len(set_a), len(set_b))
    if min_len == 0:
        return 0.0
    return len(set_a & set_b) / min_len


def cosine_similarity(a: Sequence[float], b: Sequence[float]) -> float:
    """Compute the cosine similarity between two numeric vectors.

    Returns ``0.0`` if either vector has zero magnitude.

    Raises:
        ValueError: If ``a`` and ``b`` have different lengths or are empty.

    Example:
        >>> cosine_similarity([1.0, 0.0], [1.0, 1.0])  # doctest: +ELLIPSIS
        0.707106...
    """
    if len(a) != len(b):
        raise ValueError(f"Vector lengths must match, got {len(a)} and {len(b)}")
    if not a:
        raise ValueError("Vectors must not be empty")

    dot = sum(x * y for x, y in zip(a, b, strict=True))
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(y * y for y in b))
    if norm_a == 0.0 or norm_b == 0.0:
        return 0.0
    return dot / (norm_a * norm_b)


def longest_common_subsequence(a: Sequence[T], b: Sequence[T]) -> list[T]:
    """Compute one longest common subsequence of two sequences using dynamic programming.

    Example:
        >>> longest_common_subsequence("ABCBDAB", "BDCABA")
        ['B', 'D', 'A', 'B']
    """
    m, n = len(a), len(b)
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(m - 1, -1, -1):
        for j in range(n - 1, -1, -1):
            if a[i] == b[j]:
                dp[i][j] = 1 + dp[i + 1][j + 1]
            else:
                dp[i][j] = max(dp[i + 1][j], dp[i][j + 1])

    result: list[T] = []
    i = j = 0
    while i < m and j < n:
        if a[i] == b[j]:
            result.append(a[i])
            i += 1
            j += 1
        elif dp[i + 1][j] >= dp[i][j + 1]:
            i += 1
        else:
            j += 1
    return result


def _select_k(
    items: Iterable[T],
    k: int,
    *,
    largest: bool,
    key: Callable[[T], C] | None = None,
) -> list[T]:
    if k < 0:
        raise ValueError(f"k must be non-negative, got {k}")
    if k == 0:
        return []
    if key is None:
        raw = (
            heapq.nlargest(k, cast(Iterable[Any], items))
            if largest
            else heapq.nsmallest(k, cast(Iterable[Any], items))
        )
        return cast(list[T], raw)
    return heapq.nlargest(k, items, key=key) if largest else heapq.nsmallest(k, items, key=key)


def top_k(
    items: Iterable[T],
    k: int,
    *,
    key: Callable[[T], C] | None = None,
) -> list[T]:
    """Return the ``k`` largest elements from ``items`` in descending order.

    Raises:
        ValueError: If ``k`` is negative.

    Example:
        >>> top_k([3, 1, 5, 2, 4], 3)
        [5, 4, 3]
    """
    return _select_k(items, k, largest=True, key=key)


def bottom_k(
    items: Iterable[T],
    k: int,
    *,
    key: Callable[[T], C] | None = None,
) -> list[T]:
    """Return the ``k`` smallest elements from ``items`` in ascending order.

    Raises:
        ValueError: If ``k`` is negative.

    Example:
        >>> bottom_k([3, 1, 5, 2, 4], 3)
        [1, 2, 3]
    """
    return _select_k(items, k, largest=False, key=key)


def hamming_distance(a: Sequence[Any], b: Sequence[Any]) -> int:
    """Return the Hamming distance between two equal-length sequences.

    Raises:
        ValueError: If ``a`` and ``b`` have different lengths.

    Example:
        >>> hamming_distance("karolin", "kathrin")
        3
    """
    if len(a) != len(b):
        raise ValueError(f"Sequences must have equal length, got {len(a)} and {len(b)}")
    return sum(1 for x, y in zip(a, b, strict=True) if x != y)


def quickselect(items: Sequence[C], k: int) -> C:
    """Return the 0-based ``k``-th smallest element from ``items`` without mutating ``items``.

    Raises:
        IndexError: If ``items`` is empty or ``k`` is outside ``0 <= k < len(items)``.

    Example:
        >>> quickselect([7, 2, 5, 1, 9], 2)
        5
    """
    if not 0 <= k < len(items):
        raise IndexError(f"k={k} out of range for sequence of length {len(items)}")
    arr = list(items)
    low, high = 0, len(arr) - 1
    while low <= high:
        pivot = arr[(low + high) // 2]
        lt = low
        i = low
        gt = high
        while i <= gt:
            if arr[i] < pivot:
                arr[lt], arr[i] = arr[i], arr[lt]
                lt += 1
                i += 1
            elif arr[i] > pivot:
                arr[i], arr[gt] = arr[gt], arr[i]
                gt -= 1
            else:
                i += 1
        if k < lt:
            high = lt - 1
        elif k > gt:
            low = gt + 1
        else:
            return arr[k]
    raise AssertionError("unreachable")  # pragma: no cover


def graph_degrees(adj: Mapping[T, Iterable[T]]) -> dict[T, int]:
    """Return the out-degree (or degree) of each node in adjacency mapping *adj*."""
    return {node: len(list(neighbors)) for node, neighbors in adj.items()}


def is_bipartite(adj: Mapping[T, Iterable[T]]) -> bool:
    """Return True if undirected graph *adj* is 2-colorable (bipartite)."""
    color: dict[T, int] = {}
    for start in adj:
        if start in color:
            continue
        color[start] = 0
        queue: deque[T] = deque([start])
        while queue:
            node = queue.popleft()
            for nb in adj.get(node, ()):
                if nb not in color:
                    color[nb] = 1 - color[node]
                    queue.append(nb)
                elif color[nb] == color[node]:
                    return False
    return True


def has_cycle_directed(adj: Mapping[T, Iterable[T]]) -> bool:
    """Return True if directed graph *adj* contains a cycle."""
    state: dict[T, int] = {}  # 0=visiting, 1=visited

    def _dfs(node: T) -> bool:
        state[node] = 0
        for nb in adj.get(node, ()):
            if state.get(nb) == 0:
                return True
            if nb not in state and _dfs(nb):
                return True
        state[node] = 1
        return False

    return any(_dfs(node) for node in adj if node not in state)


def shortest_path_unweighted(adj: Mapping[T, Iterable[T]], start: T, goal: T) -> list[T] | None:
    """Return a shortest path from *start* to *goal* in unweighted graph *adj*, or None."""
    if start == goal:
        return [start] if start in adj else None
    parent: dict[T, T] = {}
    visited: set[T] = {start}
    queue: deque[T] = deque([start])
    while queue:
        node = queue.popleft()
        for nb in adj.get(node, ()):
            if nb not in visited:
                visited.add(nb)
                parent[nb] = node
                if nb == goal:
                    path = [goal]
                    cur = goal
                    while cur != start:
                        cur = parent[cur]
                        path.append(cur)
                    path.reverse()
                    return path
                queue.append(nb)
    return None


def topological_sort_kahn(adj: Mapping[T, Iterable[T]]) -> list[T]:
    """Return a topological ordering of DAG *adj* using Kahn's algorithm."""
    indeg: dict[T, int] = {node: 0 for node in adj}
    for node in adj:
        for nb in adj[node]:
            indeg[nb] = indeg.get(nb, 0) + 1
    queue: deque[T] = deque(n for n, d in indeg.items() if d == 0)
    order: list[T] = []
    while queue:
        node = queue.popleft()
        order.append(node)
        for nb in adj.get(node, ()):
            indeg[nb] -= 1
            if indeg[nb] == 0:
                queue.append(nb)
    if len(order) != len(indeg):
        raise ValueError("graph contains a cycle")
    return order
