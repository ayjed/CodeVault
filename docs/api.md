# CodeVault API Reference

Auto-generated from `codevault` v0.1.0 docstrings and type annotations.

## Modules

- [`codevault.algorithms`](#codevaultalgorithms): Classic searching, ordering, and graph algorithms.
- [`codevault.collections`](#codevaultcollections): List and collection manipulation utilities.
- [`codevault.dates`](#codevaultdates): Date, time, and duration helper utilities.
- [`codevault.devtools`](#codevaultdevtools): Developer productivity, timing, configuration, and diagnostic utilities.
- [`codevault.dicts`](#codevaultdicts): Dictionary inspection and transformation utilities.
- [`codevault.encoding`](#codevaultencoding): Encoding, decoding, hashing, and escaping utilities.
- [`codevault.formatting`](#codevaultformatting): Human-friendly display formatting utilities.
- [`codevault.functional`](#codevaultfunctional): Functional programming and higher-order control-flow utilities.
- [`codevault.iterators`](#codevaultiterators): Lazy iterator and stream processing utilities.
- [`codevault.numbers`](#codevaultnumbers): Numeric and mathematical helper utilities.
- [`codevault.paths`](#codevaultpaths): Filesystem and path manipulation utilities.
- [`codevault.serialization`](#codevaultserialization): JSON and CSV serialization helpers.
- [`codevault.strings`](#codevaultstrings): String and text manipulation utilities.
- [`codevault.transforms`](#codevaulttransforms): Data transformation and normalization utilities.
- [`codevault.urls`](#codevaulturls): URL construction, inspection, and query-parameter utilities.
- [`codevault.validation`](#codevaultvalidation): Input and data validation utilities.

## `codevault.algorithms`

Classic searching, ordering, and graph algorithms.

### `class DisjointSet(items: 'Iterable[K]' = ()) -> 'None'`

Union-Find (Disjoint Set Union) with path compression and union by rank.

Example:
    >>> ds = DisjointSet(["a", "b", "c"])
    >>> ds.union("a", "b")
    True
    >>> ds.connected("a", "b")
    True

- **`add(self, item: 'K') -> 'None'`**: Register ``item`` as its own singleton set if not already present.
- **`connected(self, a: 'K', b: 'K') -> 'bool'`**: Return ``True`` if ``a`` and ``b`` belong to the same set.
- **`find(self, item: 'K') -> 'K'`**: Return the canonical representative for ``item`` with path compression.
- **`groups(self) -> 'list[set[K]]'`**: Return all disjoint sets as a list of sets.
- **`union(self, a: 'K', b: 'K') -> 'bool'`**: Merge the sets containing ``a`` and ``b``, returning ``True`` if merged.

### `class LRUCache(capacity: 'int') -> 'None'`

Capacity-bounded Least Recently Used (LRU) cache container.

Raises:
    ValueError: If ``capacity < 1``.

Example:
    >>> cache: LRUCache[str, int] = LRUCache(2)
    >>> cache.set("a", 1); cache.set("b", 2); _ = cache.get("a"); cache.set("c", 3)
    >>> "b" in cache
    False

- **`clear(self) -> 'None'`**: Remove all entries from the cache.
- **`delete(self, key: 'K') -> 'bool'`**: Remove ``key`` if present, returning ``True`` if deleted.
- **`get(self, key: 'K', default: 'V | None' = None) -> 'V | None'`**: Return value for ``key`` and mark it most-recently used, or ``default``.
- **`keys(self) -> 'list[K]'`**: Return cached keys ordered from least-recently to most-recently used.
- **`set(self, key: 'K', value: 'V') -> 'None'`**: Insert or update ``key`` with ``value``, evicting least-recently-used if full.

### `class PrefixTrie(words: 'Iterable[str]' = ()) -> 'None'`

In-memory prefix tree (trie) supporting exact lookup and sorted autocomplete.

Example:
    >>> trie = PrefixTrie(["code", "coder", "vault"])
    >>> trie.autocomplete("cod")
    ['code', 'coder']

- **`autocomplete(self, prefix: 'str', *, limit: 'int | None' = None) -> 'list[str]'`**: Return stored words starting with ``prefix`` in lexicographical order.
- **`contains(self, word: 'str') -> 'bool'`**: Return ``True`` if ``word`` was inserted as a complete entry.
- **`insert(self, word: 'str') -> 'None'`**: Insert ``word`` into the trie.
- **`starts_with(self, prefix: 'str') -> 'bool'`**: Return ``True`` if at least one stored word starts with ``prefix``.

### `class PriorityQueue() -> 'None'`

Stable min-heap priority queue ordering items by ascending priority.

Example:
    >>> pq: PriorityQueue[str] = PriorityQueue()
    >>> pq.push("low", priority=5)
    >>> pq.push("high", priority=1)
    >>> pq.pop()
    'high'

- **`clear(self) -> 'None'`**: Remove all items from the priority queue.
- **`peek(self) -> 'T'`**: Return the lowest-priority item without removing it.

Raises:
    IndexError: If the priority queue is empty.
- **`pop(self) -> 'T'`**: Remove and return the lowest-priority item.

Raises:
    IndexError: If the priority queue is empty.
- **`push(self, item: 'T', priority: 'float' = 0.0) -> 'None'`**: Push an item with a numeric priority (smaller pops first).

### `class TTLCache(default_ttl: 'float', *, max_size: 'int | None' = None, clock: 'Callable[[], float]' = <built-in function monotonic>) -> 'None'`

In-memory key-value cache with per-entry time-to-live (TTL) expiration.

- **`get(self, key: 'K', default: 'V | None' = None) -> 'V | None'`**: Return non-expired value for ``key``, or ``default`` if absent/expired.
- **`purge_expired(self) -> 'int'`**: Remove all expired entries and return the number of evicted keys.
- **`set(self, key: 'K', value: 'V', *, ttl: 'float | None' = None) -> 'None'`**: Store ``key`` with ``value`` expiring after ``ttl`` (or ``default_ttl``) seconds.

### `def a_star_search(graph: 'Mapping[K, Iterable[tuple[K, float]]]', start: 'K', goal: 'K', heuristic: 'Callable[[K, K], float] | None' = None) -> 'tuple[float, list[K]] | None'`

Find a minimum-cost path from ``start`` to ``goal`` using A* search.

Each edge is ``(neighbor, weight)`` with ``weight >= 0``.
When ``heuristic`` is ``None``, a zero heuristic is used (equivalent to
Dijkstra's algorithm). Returns ``(total_cost, path)`` or ``None`` if unreachable.

Raises:
    ValueError: If any traversed edge weight is negative.

Example:
    >>> graph = {"A": [("B", 1), ("C", 4)], "B": [("C", 2)], "C": []}
    >>> a_star_search(graph, "A", "C", lambda u, v: 0.0)
    (3.0, ['A', 'B', 'C'])

### `def bfs_shortest_path(graph: 'Mapping[K, Iterable[K]]', start: 'K', goal: 'K') -> 'list[K] | None'`

Find a shortest unweighted path from ``start`` to ``goal`` using BFS.

Returns ``None`` if ``goal`` is not reachable from ``start`` (or missing).

Example:
    >>> bfs_shortest_path({"A": ["B", "C"], "B": ["D"], "C": ["D"]}, "A", "D")
    ['A', 'B', 'D']

### `def binary_search(items: 'Sequence[T]', target: 'C', *, key: 'Callable[[T], C] | None' = None) -> 'int'`

Search sorted ``items`` for ``target`` and return its index, or ``-1`` if absent.

Example:
    >>> binary_search([1, 3, 5, 7, 9], 5)
    2
    >>> binary_search([1, 3, 5, 7, 9], 4)
    -1

### `def bottom_k(items: 'Iterable[T]', k: 'int', *, key: 'Callable[[T], C] | None' = None) -> 'list[T]'`

Return the ``k`` smallest elements from ``items`` in ascending order.

Raises:
    ValueError: If ``k`` is negative.

Example:
    >>> bottom_k([3, 1, 5, 2, 4], 3)
    [1, 2, 3]

### `def connected_components(graph: 'Mapping[K, Iterable[K]]') -> 'list[set[K]]'`

Return undirected connected components for an adjacency mapping.

Treats every edge ``u -> v`` as bidirectional so disconnected or asymmetric
input mappings still yield accurate components.

Example:
    >>> sorted(len(c) for c in connected_components({"a": ["b"], "b": [], "c": []}))
    [1, 2]

### `def cosine_similarity(a: 'Sequence[float]', b: 'Sequence[float]') -> 'float'`

Compute the cosine similarity between two numeric vectors.

Returns ``0.0`` if either vector has zero magnitude.

Raises:
    ValueError: If ``a`` and ``b`` have different lengths or are empty.

Example:
    >>> cosine_similarity([1.0, 0.0], [1.0, 1.0])  # doctest: +ELLIPSIS
    0.707106...

### `def dijkstra_shortest_path(graph: 'Mapping[K, Iterable[tuple[K, float]]]', start: 'K', goal: 'K') -> 'tuple[float, list[K]] | None'`

Find a minimum-cost path from ``start`` to ``goal`` using Dijkstra's algorithm.

Each edge is ``(neighbor, weight)`` with ``weight >= 0``.
Returns ``(total_cost, path)`` or ``None`` if unreachable.

Raises:
    ValueError: If any traversed edge weight is negative.

Example:
    >>> dijkstra_shortest_path({"A": [("B", 2), ("C", 5)], "B": [("C", 1)]}, "A", "C")
    (3.0, ['A', 'B', 'C'])

### `def equal_range(items: 'Sequence[T]', target: 'C', *, key: 'Callable[[T], C] | None' = None) -> 'tuple[int, int]'`

Return ``(start, stop)`` slice indices for all occurrences of ``target`` in sorted ``items``.

Example:
    >>> equal_range([10, 20, 20, 30], 20)
    (1, 3)

### `def graph_degrees(adj: 'Mapping[T, Iterable[T]]') -> 'dict[T, int]'`

Return the out-degree (or degree) of each node in adjacency mapping *adj*.

### `def hamming_distance(a: 'Sequence[Any]', b: 'Sequence[Any]') -> 'int'`

Return the Hamming distance between two equal-length sequences.

Raises:
    ValueError: If ``a`` and ``b`` have different lengths.

Example:
    >>> hamming_distance("karolin", "kathrin")
    3

### `def has_cycle_directed(adj: 'Mapping[T, Iterable[T]]') -> 'bool'`

Return True if directed graph *adj* contains a cycle.

### `def is_bipartite(adj: 'Mapping[T, Iterable[T]]') -> 'bool'`

Return True if undirected graph *adj* is 2-colorable (bipartite).

### `def jaccard_similarity(a: 'Iterable[K]', b: 'Iterable[K]') -> 'float'`

Compute the Jaccard similarity coefficient ``|A & B| / |A | B|`` of two iterables.

Returns ``1.0`` when both inputs are empty.

Example:
    >>> jaccard_similarity(["a", "b", "c"], ["b", "c", "d"])
    0.5

### `def kmp_search(text: 'str', pattern: 'str') -> 'list[int]'`

Return all starting indices of ``pattern`` in ``text`` using KMP.

Supports overlapping matches. Returns an empty list if ``pattern`` is empty.

Example:
    >>> kmp_search("ababa", "aba")
    [0, 2]

### `def longest_common_subsequence(a: 'Sequence[T]', b: 'Sequence[T]') -> 'list[T]'`

Compute one longest common subsequence of two sequences using dynamic programming.

Example:
    >>> longest_common_subsequence("ABCBDAB", "BDCABA")
    ['B', 'D', 'A', 'B']

### `def lower_bound(items: 'Sequence[T]', target: 'C', *, key: 'Callable[[T], C] | None' = None) -> 'int'`

Return the first index in sorted ``items`` whose value is ``>= target``.

Returns ``len(items)`` if all elements are strictly less than ``target``.

Example:
    >>> lower_bound([10, 20, 20, 30], 20)
    1

### `def merge_intervals(intervals: 'Iterable[tuple[C, C]]', *, touch_merges: 'bool' = True) -> 'list[tuple[C, C]]'`

Merge overlapping (and optionally adjacent) closed intervals ``(start, end)``.

Raises:
    ValueError: If any interval has ``start > end``.

Example:
    >>> merge_intervals([(1, 3), (2, 6), (8, 10), (10, 12)])
    [(1, 6), (8, 12)]

### `def overlap_coefficient(a: 'Iterable[K]', b: 'Iterable[K]') -> 'float'`

Compute the Szymkiewicz-Simpson overlap coefficient ``|A & B| / min(|A|, |B|)``.

Returns ``1.0`` when both inputs are empty and ``0.0`` when only one is empty.

Example:
    >>> overlap_coefficient({1, 2}, {1, 2, 3, 4})
    1.0

### `def quickselect(items: 'Sequence[C]', k: 'int') -> 'C'`

Return the 0-based ``k``-th smallest element from ``items`` without mutating ``items``.

Raises:
    IndexError: If ``items`` is empty or ``k`` is outside ``0 <= k < len(items)``.

Example:
    >>> quickselect([7, 2, 5, 1, 9], 2)
    5

### `def reservoir_sample(items: 'Iterable[T]', k: 'int', *, rng: 'random.Random | None' = None) -> 'list[T]'`

Uniformly sample up to ``k`` items from a stream of unknown length (Algorithm R).

Raises:
    ValueError: If ``k < 0``.

### `def rle_decode(runs: 'Iterable[tuple[T, int]]') -> 'list[T]'`

Decode ``(item, count)`` run-length pairs back into a flat list.

Raises:
    ValueError: If any ``count`` is negative.

### `def rle_encode(items: 'Iterable[T]') -> 'list[tuple[T, int]]'`

Run-length encode consecutive equal items into ``(item, count)`` pairs.

Example:
    >>> rle_encode("aaabbc")
    [('a', 3), ('b', 2), ('c', 1)]

### `def shortest_path_unweighted(adj: 'Mapping[T, Iterable[T]]', start: 'T', goal: 'T') -> 'list[T] | None'`

Return a shortest path from *start* to *goal* in unweighted graph *adj*, or None.

### `def top_k(items: 'Iterable[T]', k: 'int', *, key: 'Callable[[T], C] | None' = None) -> 'list[T]'`

Return the ``k`` largest elements from ``items`` in descending order.

Raises:
    ValueError: If ``k`` is negative.

Example:
    >>> top_k([3, 1, 5, 2, 4], 3)
    [5, 4, 3]

### `def topological_sort(dependencies: 'Mapping[K, Iterable[K]]') -> 'list[K]'`

Return a topological ordering for ``dependencies`` (node -> prerequisites).

Every prerequisite listed for a node appears before that node in the result.
Nodes only appearing as prerequisites are automatically included.

Raises:
    ValueError: If the dependency graph contains a cycle.

Example:
    >>> topological_sort({"deploy": ["build", "test"], "test": ["build"], "build": []})
    ['build', 'test', 'deploy']

### `def topological_sort_kahn(adj: 'Mapping[T, Iterable[T]]') -> 'list[T]'`

Return a topological ordering of DAG *adj* using Kahn's algorithm.

### `def upper_bound(items: 'Sequence[T]', target: 'C', *, key: 'Callable[[T], C] | None' = None) -> 'int'`

Return the first index in sorted ``items`` whose value is strictly ``> target``.

Example:
    >>> upper_bound([10, 20, 20, 30], 20)
    3

## `codevault.collections`

List and collection manipulation utilities.

### `def all_equal(items: 'Iterable[Any]') -> 'bool'`

Return ``True`` if all elements in ``items`` are equal (or ``items`` is empty).

### `def all_indices_where(items: 'Sequence[T]', predicate: 'Callable[[T], bool]') -> 'list[int]'`

Return all 0-based indices in *items* where *predicate* holds.

### `def all_matching(items: 'Iterable[T]', predicate: 'Callable[[T], bool]') -> 'bool'`

Return ``True`` if every element in ``items`` satisfies ``predicate``.

### `def all_same_type(items: 'Iterable[Any]') -> 'bool'`

Return ``True`` if all elements in ``items`` have the exact same ``type``.

### `def all_truthy(items: 'Iterable[Any]') -> 'bool'`

Return ``True`` if every item in ``items`` is truthy (or ``items`` is empty).

### `def all_unique(items: 'Iterable[Hashable]') -> 'bool'`

Return ``True`` if all elements in ``items`` are distinct.

### `def any_matching(items: 'Iterable[T]', predicate: 'Callable[[T], bool]') -> 'bool'`

Return ``True`` if at least one element in ``items`` satisfies ``predicate``.

### `def any_truthy(items: 'Iterable[Any]') -> 'bool'`

Return ``True`` if at least one item in ``items`` is truthy.

### `def argmax(items: 'Sequence[Any]') -> 'int'`

Return the index of the maximum element in non-empty ``items``.

Raises:
    ValueError: If ``items`` is empty.

### `def argmin(items: 'Sequence[Any]') -> 'int'`

Return the index of the minimum element in non-empty ``items``.

Raises:
    ValueError: If ``items`` is empty.

### `def chunk(items: 'Iterable[T]', size: 'int') -> 'list[list[T]]'`

Split ``items`` into consecutive lists of up to ``size`` elements.

Raises:
    ValueError: If ``size <= 0``.

Example:
    >>> chunk([1, 2, 3, 4, 5], 2)
    [[1, 2], [3, 4], [5]]

### `def chunk_by_size_bytes(items: 'Iterable[str]', max_bytes: 'int', *, encoding: 'str' = 'utf-8') -> 'list[list[str]]'`

Group strings into batches whose total encoded byte length is ``<= max_bytes``.

Raises:
    ValueError: If ``max_bytes <= 0`` or a single item exceeds ``max_bytes``.

### `def circular_pairs(items: 'Sequence[T]') -> 'list[tuple[T, T]]'`

Return consecutive pairs ``(items[i], items[(i + 1) % n])`` wrapping around.

### `def compact_truthy(items: 'Iterable[T | None]', *, none_only: 'bool' = False) -> 'list[T]'`

Filter out falsy values (or only ``None`` when ``none_only=True``).

Example:
    >>> compact_truthy([0, 1, None, "", "ok", False])
    [1, 'ok']

### `def count_by(items: 'Iterable[T]', key: 'Callable[[T], K]') -> 'dict[K, int]'`

Count items grouped by ``key(item)`` preserving first-seen key order.

Example:
    >>> count_by(["ant", "ape", "bat"], lambda s: s[0])
    {'a': 2, 'b': 1}

### `def count_distinct_by(items: 'Iterable[T]', key: 'Callable[[T], Hashable]') -> 'int'`

Count distinct elements in ``items`` using projection ``key``.

### `def count_falsy(items: 'Iterable[Any]') -> 'int'`

Count elements in ``items`` that evaluate to ``False``.

### `def count_greater_than(items: 'Iterable[float]', threshold: 'float') -> 'int'`

Count numeric elements in ``items`` strictly greater than ``threshold``.

### `def count_matching(items: 'Iterable[T]', predicate: 'Callable[[T], bool]') -> 'int'`

Count elements in ``items`` for which ``predicate(item)`` is true.

### `def count_none(items: 'Iterable[Any]') -> 'int'`

Count how many elements in ``items`` are ``None``.

### `def count_occurrences(items: 'Iterable[T]', target: 'T') -> 'int'`

Count how many elements in ``items`` equal ``target`` (works on unhashable items).

### `def count_truthy(items: 'Iterable[Any]') -> 'int'`

Count elements in ``items`` that evaluate to ``True``.

### `def count_unique(items: 'Iterable[K]') -> 'int'`

Return the number of distinct hashable elements in ``items``.

### `def dedupe_adjacent(items: 'Iterable[T]') -> 'list[T]'`

Collapse consecutive equal elements in ``items`` into a single element.

### `def drop_while_inclusive(items: 'Iterable[T]', predicate: 'Callable[[T], bool]') -> 'list[T]'`

Drop items while ``predicate(item)`` holds and also drop the first failing item.

### `def filter_not_none(items: 'Iterable[T | None]') -> 'list[T]'`

Return a list of all elements in ``items`` that are not ``None``.

### `def find_duplicates(items: 'Iterable[T]', *, key: 'Callable[[T], Hashable] | None' = None) -> 'list[T]'`

Return the first repeated element for each duplicated item/key in order.

Example:
    >>> find_duplicates([1, 2, 1, 3, 2, 1])
    [1, 2]

### `def find_last_index(items: 'Sequence[T]', predicate: 'Callable[[T], bool]') -> 'int'`

Return the last 0-based index in ``items`` satisfying ``predicate``, or ``-1``.

Example:
    >>> find_last_index([1, 4, 2, 4, 3], lambda x: x == 4)
    3

### `def first_index_of(items: 'Sequence[T]', target: 'T') -> 'int'`

Return the first 0-based index of ``target`` in ``items``, or ``-1`` if absent.

### `def first_or_default(items: 'Iterable[T]', default: 'V | None' = None) -> 'T | V | None'`

Return the first element of ``items``, or ``default`` if ``items`` is empty.

### `def flatten(items: 'Iterable[Any]', *, depth: 'int | None' = None) -> 'list[Any]'`

Flatten nested iterables up to ``depth`` levels (strings/bytes are treated as atoms).

Args:
    items: Nested iterable to flatten.
    depth: Maximum depth to flatten. ``None`` flattens arbitrarily deep.

Raises:
    ValueError: If ``depth`` is negative.

Example:
    >>> flatten([1, [2, [3, 4]], 5])
    [1, 2, 3, 4, 5]

### `def frequencies_percent(items: 'Iterable[K]') -> 'dict[K, float]'`

Return percentage share (0..100) for each distinct item in ``items``.

### `def frequencies_top_n(items: 'Iterable[K]', n: 'int') -> 'list[tuple[K, int]]'`

Return the ``n`` most frequent items as ``(item, count)`` pairs.

Raises:
    ValueError: If ``n < 0``.

### `def frequency_map(items: 'Iterable[K]') -> 'dict[K, int]'`

Count occurrences of each hashable item in ``items`` preserving first-seen key order.

Example:
    >>> frequency_map(["a", "b", "a", "c", "a"])
    {'a': 3, 'b': 1, 'c': 1}

### `def group_by(items: 'Iterable[T]', key: 'Callable[[T], K]') -> 'dict[K, list[T]]'`

Group elements of ``items`` into a dictionary keyed by ``key(item)``.

Example:
    >>> group_by(["apple", "apricot", "banana"], lambda s: s[0])
    {'a': ['apple', 'apricot'], 'b': ['banana']}

### `def group_consecutive(items: 'Iterable[T]', *, key: 'Callable[[T], Any] | None' = None) -> 'list[list[T]]'`

Group consecutive elements of ``items`` that share the same key.

### `def has_duplicates(items: 'Iterable[Hashable]') -> 'bool'`

Return ``True`` if ``items`` contains any repeated element.

### `def head(items: 'Iterable[T]', n: 'int' = 1) -> 'list[T]'`

Return the first ``n`` elements of ``items``.

Raises:
    ValueError: If ``n < 0``.

### `def index_where(items: 'Iterable[T]', predicate: 'Callable[[T], bool]') -> 'int'`

Return the 0-based index of the first item satisfying ``predicate``, or ``-1``.

Example:
    >>> index_where([10, 25, 30], lambda x: x > 20)
    1

### `def intersperse(items: 'Iterable[T]', separator: 'V') -> 'list[T | V]'`

Insert ``separator`` between adjacent elements of ``items``.

Example:
    >>> intersperse([1, 2, 3], 0)
    [1, 0, 2, 0, 3]

### `def is_disjoint_lists(a: 'Iterable[K]', b: 'Iterable[K]') -> 'bool'`

Return ``True`` if ``a`` and ``b`` share no common elements.

### `def is_sorted(items: 'Iterable[Any]', *, reverse: 'bool' = False, strict: 'bool' = False) -> 'bool'`

Return ``True`` if ``items`` are sorted (optionally descending or strictly).

Example:
    >>> is_sorted([1, 2, 2, 3]), is_sorted([1, 2, 2, 3], strict=True)
    (True, False)

### `def is_strict_subset_list(subset: 'Iterable[K]', superset: 'Iterable[K]') -> 'bool'`

Return ``True`` if unique elements of ``subset`` form a strict subset of ``superset``.

### `def is_subset_list(subset: 'Iterable[K]', superset: 'Iterable[K]') -> 'bool'`

Return ``True`` if every unique element in ``subset`` appears in ``superset``.

### `def is_superset_list(superset: 'Iterable[K]', subset: 'Iterable[K]') -> 'bool'`

Return ``True`` if ``superset`` contains every unique element of ``subset``.

### `def last_index_of(items: 'Sequence[T]', target: 'T') -> 'int'`

Return the last 0-based index of ``target`` in ``items``, or ``-1`` if absent.

### `def last_index_where(items: 'Sequence[T]', predicate: 'Callable[[T], bool]') -> 'int | None'`

Return the last index matching *predicate*, or None.

### `def last_or_default(items: 'Sequence[T]', default: 'V | None' = None) -> 'T | V | None'`

Return the last element of ``items``, or ``default`` if ``items`` is empty.

### `def last_where(items: 'Sequence[T]', predicate: 'Callable[[T], bool]', *, default: 'T | None' = None) -> 'T | None'`

Return the last element in ``items`` matching ``predicate``, or ``default``.

### `def min_max_by(items: 'Iterable[T]', key: 'Callable[[T], Any] | None' = None) -> 'tuple[T, T]'`

Return ``(minimum, maximum)`` from ``items`` in a single pass.

When multiple items share an extreme key value, the earliest seen is returned.

Raises:
    ValueError: If ``items`` is empty.

Example:
    >>> min_max_by(["pear", "fig", "banana"], key=len)
    ('fig', 'banana')

### `def most_common(items: 'Iterable[K]', n: 'int | None' = None) -> 'list[tuple[K, int]]'`

Return the ``n`` most frequent items as ``(item, count)`` tuples in descending order.

Raises:
    ValueError: If ``n`` is negative.

Example:
    >>> most_common(["x", "y", "x", "z", "x", "y"], 2)
    [('x', 3), ('y', 2)]

### `def move_item(items: 'Sequence[T]', src_index: 'int', dst_index: 'int') -> 'list[T]'`

Return a copy of ``items`` with the item at ``src_index`` moved to ``dst_index``.

Supports negative indices matching Python sequences.

Raises:
    IndexError: If ``src_index`` or ``dst_index`` is out of bounds.

Example:
    >>> move_item(["a", "b", "c", "d"], 0, 2)
    ['b', 'c', 'a', 'd']

### `def none_match(items: 'Iterable[T]', predicate: 'Callable[[T], bool]') -> 'bool'`

Return True if no item in *items* satisfies *predicate*.

### `def none_matching(items: 'Iterable[T]', predicate: 'Callable[[T], bool]') -> 'bool'`

Return ``True`` if no element in ``items`` satisfies ``predicate``.

### `def pad_list(items: 'Sequence[T]', length: 'int', *, fillvalue: 'V | None' = None) -> 'list[T | V | None]'`

Return a copy of ``items`` padded with ``fillvalue`` to at least ``length``.

Raises:
    ValueError: If ``length < 0``.

### `def partition(items: 'Iterable[T]', predicate: 'Callable[[T], bool]') -> 'tuple[list[T], list[T]]'`

Split ``items`` into ``(matching, non_matching)`` based on ``predicate``.

Example:
    >>> partition([1, 2, 3, 4], lambda x: x % 2 == 0)
    ([2, 4], [1, 3])

### `def pluck_field(records: 'Iterable[Mapping[str, Any]]', field: 'str', *, default: 'Any' = None, skip_missing: 'bool' = False) -> 'list[Any]'`

Extract ``field`` from each mapping in ``records``.

### `def remove_at_indices(items: 'Sequence[T]', indices: 'Iterable[int]') -> 'list[T]'`

Return a copy of ``items`` with elements at 0-based ``indices`` removed.

### `def replace_where(items: 'Iterable[T]', predicate: 'Callable[[T], bool]', replacement: 'T') -> 'list[T]'`

Return a list replacing every item matching ``predicate`` with ``replacement``.

### `def rotate_left(items: 'Sequence[T]', steps: 'int' = 1) -> 'list[T]'`

Return a copy of ``items`` rotated left by ``steps`` positions.

### `def rotate_list(items: 'Sequence[T]', steps: 'int' = 1) -> 'list[T]'`

Return a copy of ``items`` rotated by ``steps`` (right if positive, left if negative).

Example:
    >>> rotate_list([1, 2, 3, 4], 1)
    [4, 1, 2, 3]

### `def second(items: 'Iterable[T]', *, default: 'T | None' = None) -> 'T | None'`

Return the second element of ``items``, or ``default`` if fewer than 2 items.

### `def slice_window(items: 'Sequence[T]', start: 'int', count: 'int') -> 'list[T]'`

Return up to ``count`` elements from ``items`` starting at index ``start``.

Raises:
    ValueError: If ``start < 0`` or ``count < 0``.

### `def sliding_window(items: 'Iterable[T]', size: 'int') -> 'list[tuple[T, ...]]'`

Generate overlapping fixed-size tuples across ``items``.

Raises:
    ValueError: If ``size <= 0``.

Example:
    >>> sliding_window([1, 2, 3, 4], 3)
    [(1, 2, 3), (2, 3, 4)]

### `def sort_by_keys(records: 'Iterable[Mapping[str, Any]]', keys: 'Sequence[str | tuple[str, bool]]') -> 'list[dict[str, Any]]'`

Stably sort mappings by multiple ``keys`` (field name or ``(field, descending)``).

Example:
    >>> rows = [{"g": "b", "n": 1}, {"g": "a", "n": 2}, {"g": "a", "n": 10}]
    >>> sort_by_keys(rows, ["g", ("n", True)])
    [{'g': 'a', 'n': 10}, {'g': 'a', 'n': 2}, {'g': 'b', 'n': 1}]

### `def split_at_indices(items: 'Sequence[T]', indices: 'Iterable[int]') -> 'list[list[T]]'`

Split ``items`` into slices at the sorted 0-based ``indices``.

Raises:
    ValueError: If any index is negative.

Example:
    >>> split_at_indices([1, 2, 3, 4, 5], [2, 4])
    [[1, 2], [3, 4], [5]]

### `def swap_elements(items: 'Sequence[T]', i: 'int', j: 'int') -> 'list[T]'`

Return a copy of ``items`` with elements at ``i`` and ``j`` swapped.

Raises:
    IndexError: If ``i`` or ``j`` is out of bounds.

### `def symmetric_diff(left: 'Iterable[K]', right: 'Iterable[K]') -> 'list[K]'`

Return unique elements present in either ``left`` or ``right`` but not both.

Preserves first-seen order (``left`` items followed by ``right`` items).

Example:
    >>> symmetric_diff([1, 2, 3], [3, 4, 5])
    [1, 2, 4, 5]

### `def symmetric_diff_count(a: 'Iterable[K]', b: 'Iterable[K]') -> 'int'`

Return the number of unique elements present in either ``a`` or ``b`` but not both.

### `def tail(items: 'Sequence[T]', n: 'int' = 1) -> 'list[T]'`

Return the last ``n`` elements of ``items``.

Raises:
    ValueError: If ``n < 0``.

### `def take_every(items: 'Iterable[T]', step: 'int', *, offset: 'int' = 0) -> 'list[T]'`

Return every ``step``-th element from ``items`` starting at index ``offset``.

Raises:
    ValueError: If ``step < 1`` or ``offset < 0``.

Example:
    >>> take_every([10, 20, 30, 40, 50], 2, offset=1)
    [20, 40]

### `def take_while_inclusive(items: 'Iterable[T]', predicate: 'Callable[[T], bool]') -> 'list[T]'`

Collect items while ``predicate(item)`` holds, including the first failing item.

### `def transpose_matrix(rows: 'Sequence[Sequence[T]]') -> 'list[list[T]]'`

Transpose a rectangular 2D sequence of rows into columns.

Raises:
    ValueError: If rows have uneven lengths.

Example:
    >>> transpose_matrix([[1, 2, 3], [4, 5, 6]])
    [[1, 4], [2, 5], [3, 6]]

### `def unique_ordered(items: 'Iterable[T]', *, key: 'Callable[[T], Hashable] | None' = None) -> 'list[T]'`

Deduplicate ``items`` while preserving first-seen order.

Example:
    >>> unique_ordered(["a", "b", "a", "c", "b"])
    ['a', 'b', 'c']

### `def zip_dict(keys: 'Iterable[K]', values: 'Iterable[V]', *, strict: 'bool' = True) -> 'dict[K, V]'`

Build a dictionary by pairing ``keys`` with ``values``.

Args:
    keys: Iterable of dictionary keys.
    values: Iterable of corresponding values.
    strict: If ``True`` (default), raise ``ValueError`` when lengths differ.

Example:
    >>> zip_dict(["a", "b"], [1, 2])
    {'a': 1, 'b': 2}

### `def zip_strict(left: 'Iterable[T]', right: 'Iterable[V]') -> 'list[tuple[T, V]]'`

Zip ``left`` and ``right`` into pairs, raising ``ValueError`` on length mismatch.

## `codevault.dates`

Date, time, and duration helper utilities.

### `def add_business_days(start: 'date', days: 'int') -> 'date'`

Add (or subtract if negative) ``days`` Monday-through-Friday business days to ``start``.

Example:
    >>> add_business_days(date(2026, 12, 18), 1)
    datetime.date(2026, 12, 21)

### `def add_months(day: 'date', months: 'int') -> 'date'`

Shift ``day`` by ``months`` calendar months, clamping day-of-month if needed.

Example:
    >>> add_months(date(2026, 1, 31), 1)
    datetime.date(2026, 2, 28)

### `def age_in_years(birth_date: 'date', *, reference: 'date | None' = None) -> 'int'`

Calculate completed whole years from ``birth_date`` to ``reference`` (default today UTC).

Raises:
    ValueError: If ``birth_date`` is after ``reference``.

### `def business_days_between(start: 'date', end: 'date', *, inclusive: 'bool' = False) -> 'int'`

Count Monday-through-Friday business days between ``start`` and ``end`` in O(1) time.

Returns a negative count if ``start > end`` (with ``inclusive=False``). When ``inclusive=True``,
counts the number of weekdays in the closed interval ``[min(start, end), max(start, end)]``
(signed negatively if ``start > end``).

Example:
    >>> business_days_between(date(2026, 12, 18), date(2026, 12, 21))
    1

### `def date_range(start: 'date', end: 'date', *, step_days: 'int' = 1, inclusive: 'bool' = True) -> 'list[date]'`

Generate a list of ``date`` objects from ``start`` to ``end``.

Raises:
    ValueError: If ``step_days == 0`` or direction mismatches ``start`` and ``end``.

Example:
    >>> date_range(date(2026, 1, 1), date(2026, 1, 3))
    [datetime.date(2026, 1, 1), datetime.date(2026, 1, 2), datetime.date(2026, 1, 3)]

### `def days_in_month(year: 'int', month: 'int') -> 'int'`

Return the number of days in ``month`` (1-12) of ``year``.

### `def days_in_year(year: 'int') -> 'int'`

Return ``366`` for leap years and ``365`` for common years.

### `def days_left_in_month(day: 'date | datetime') -> 'int'`

Return the number of days remaining in ``day``'s month after ``day``.

### `def days_since(past: 'date', *, reference: 'date | None' = None) -> 'int'`

Return signed day count from ``past`` to ``reference`` (default today UTC).

### `def days_until(target: 'date', *, reference: 'date | None' = None) -> 'int'`

Return signed day count from ``reference`` (default today UTC) to ``target``.

### `def end_of_day(value: 'date | datetime') -> 'datetime'`

Return the last microsecond (``23:59:59.999999``) for ``value``, preserving timezone.

### `def end_of_month(day: 'date | datetime') -> 'date'`

Return the last calendar date of ``day``'s month.

### `def end_of_week(day: 'date | datetime', *, week_start: 'int' = 0) -> 'date'`

Return the last ``date`` of the week containing ``day``.

### `def format_duration(seconds: 'float', *, compact: 'bool' = True) -> 'str'`

Format a duration in seconds into a human-readable string.

Args:
    seconds: Non-negative duration in seconds.
    compact: Use compact labels (``1h 2m 3s``) vs verbose labels (``1 hour 2 minutes``).

Raises:
    ValueError: If ``seconds`` is negative.

Example:
    >>> format_duration(3665)
    '1h 1m 5s'

### `def from_unix_timestamp(timestamp: 'float') -> 'datetime'`

Convert a Unix timestamp in seconds into a timezone-aware UTC ``datetime``.

### `def humanize_timedelta(delta: 'timedelta') -> 'str'`

Convert a ``timedelta`` into a relative phrase (e.g. ``'5 minutes ago'``).

Positive deltas represent future intervals; negative deltas represent past intervals.

Example:
    >>> humanize_timedelta(timedelta(minutes=-5))
    '5 minutes ago'

### `def is_afternoon(dt: 'datetime') -> 'bool'`

Return ``True`` if ``dt``'s hour is 12:00 or later.

### `def is_business_day(day: 'date | datetime', *, holidays: 'Iterable[date]' = ()) -> 'bool'`

Return ``True`` if ``day`` is a weekday and not in ``holidays``.

### `def is_dst_active(dt: 'datetime') -> 'bool'`

Return ``True`` if Daylight Saving Time is active on ``dt``.

### `def is_end_of_quarter(day: 'date | datetime') -> 'bool'`

Return ``True`` if ``day`` is the final calendar day of its quarter.

### `def is_first_day_of_month(day: 'date | datetime') -> 'bool'`

Return ``True`` if ``day`` falls on the 1st of its month.

### `def is_first_day_of_year(d: 'date') -> 'bool'`

Return True if *d* is January 1st.

### `def is_future_date(day: 'date', *, reference: 'date | None' = None) -> 'bool'`

Return ``True`` if ``day`` is strictly after ``reference`` (default today UTC).

### `def is_last_day_of_month(day: 'date | datetime') -> 'bool'`

Return ``True`` if ``day`` falls on the final day of its month.

### `def is_last_day_of_year(d: 'date') -> 'bool'`

Return True if *d* is December 31st.

### `def is_leap_day(day: 'date | datetime') -> 'bool'`

Return ``True`` if ``day`` is February 29.

### `def is_leap_year(year: 'int') -> 'bool'`

Return ``True`` if ``year`` is a Gregorian leap year.

### `def is_leap_year_date(day: 'date | datetime') -> 'bool'`

Return ``True`` if ``day`` falls in a Gregorian leap year.

### `def is_morning(dt: 'datetime') -> 'bool'`

Return ``True`` if ``dt``'s hour is before 12:00.

### `def is_past_date(day: 'date', *, reference: 'date | None' = None) -> 'bool'`

Return ``True`` if ``day`` is strictly before ``reference`` (default today UTC).

### `def is_same_day(a: 'date | datetime', b: 'date | datetime') -> 'bool'`

Return ``True`` if ``a`` and ``b`` fall on the same calendar date.

### `def is_same_decade(a: 'date | datetime', b: 'date | datetime') -> 'bool'`

Return ``True`` if ``a`` and ``b`` fall in the same 10-year calendar decade.

### `def is_same_month(a: 'date | datetime', b: 'date | datetime') -> 'bool'`

Return ``True`` if ``a`` and ``b`` fall in the same ``(year, month)``.

### `def is_same_month_and_day(a: 'date | datetime', b: 'date | datetime') -> 'bool'`

Return ``True`` if ``a`` and ``b`` share the same month and day (ignoring year).

### `def is_same_quarter(a: 'date | datetime', b: 'date | datetime') -> 'bool'`

Return ``True`` if ``a`` and ``b`` fall in the same calendar year and quarter.

### `def is_same_week(a: 'date | datetime', b: 'date | datetime') -> 'bool'`

Return ``True`` if ``a`` and ``b`` fall in the same ISO-8601 week.

### `def is_same_year(a: 'date | datetime', b: 'date | datetime') -> 'bool'`

Return ``True`` if ``a`` and ``b`` fall in the same calendar year.

### `def is_start_of_quarter(day: 'date | datetime') -> 'bool'`

Return ``True`` if ``day`` is the first calendar day of its quarter.

### `def is_valid_date_parts(year: 'int', month: 'int', day: 'int') -> 'bool'`

Return ``True`` if ``(year, month, day)`` forms a valid Gregorian calendar date.

### `def is_valid_iso_date_str(value: 'str') -> 'bool'`

Return ``True`` if ``value`` parses as an ISO-8601 ``YYYY-MM-DD`` date.

### `def is_weekday(day: 'date | datetime') -> 'bool'`

Return ``True`` if ``day`` falls on Monday through Friday.

### `def is_weekend(day: 'date | datetime') -> 'bool'`

Return ``True`` if ``day`` falls on Saturday or Sunday.

Example:
    >>> is_weekend(date(2026, 12, 19))
    True

### `def is_weekend_or_holiday(day: 'date | datetime', *, holidays: 'Iterable[date]' = ()) -> 'bool'`

Return ``True`` if ``day`` is a weekend or appears in ``holidays``.

### `def iso_week_bounds(year: 'int', week: 'int') -> 'tuple[date, date]'`

Return inclusive ``(Monday, Sunday)`` dates for ISO-8601 ``(year, week)``.

### `def iter_months(start: 'date', end: 'date') -> 'Iterator[tuple[int, int]]'`

Yield inclusive ``(year, month)`` pairs from ``start``'s month through ``end``'s month.

Raises:
    ValueError: If ``(start.year, start.month) > (end.year, end.month)``.

Example:
    >>> list(iter_months(date(2025, 11, 15), date(2026, 2, 1)))
    [(2025, 11), (2025, 12), (2026, 1), (2026, 2)]

### `def iter_weekdays(start: 'date', end: 'date') -> 'Iterator[date]'`

Yield inclusive Monday-through-Friday dates from ``start`` to ``end``.

Raises:
    ValueError: If ``start > end``.

### `def month_bounds(year: 'int', month: 'int') -> 'tuple[date, date]'`

Return ``(first_day, last_day)`` dates for the given ``year`` and ``month``.

Example:
    >>> month_bounds(2024, 2)
    (datetime.date(2024, 2, 1), datetime.date(2024, 2, 29))

### `def next_month_start(day: 'date | datetime') -> 'date'`

Return the first day of the calendar month following ``day``.

### `def next_weekday(day: 'date | datetime', weekday: 'int', *, inclusive: 'bool' = False) -> 'date'`

Return the next ``date`` falling on ``weekday`` (``0=Monday`` .. ``6=Sunday``).

Raises:
    ValueError: If ``weekday`` is outside ``0..6``.

Example:
    >>> next_weekday(date(2026, 12, 14), 4)
    datetime.date(2026, 12, 18)

### `def parse_duration(text: 'str') -> 'timedelta'`

Parse a compact duration string (e.g. ``'1h 30m 500ms'``) into a ``timedelta``.

Supports units ``w``, ``d``, ``h``, ``m``, ``s``, and ``ms``.

Raises:
    ValueError: If ``text`` is empty, contains invalid tokens, or exceeds the
        range supported by :class:`datetime.timedelta`.

Example:
    >>> parse_duration("1h 30m").total_seconds()
    5400.0

### `def parse_iso_datetime(value: 'str', *, assume_utc: 'bool' = False) -> 'datetime'`

Parse an ISO-8601 datetime string, including trailing ``Z`` UTC markers.

Args:
    value: ISO-8601 formatted datetime string.
    assume_utc: Attach ``timezone.utc`` if the parsed datetime is naive.

Raises:
    ValueError: If ``value`` is not a valid ISO-8601 datetime string.

Example:
    >>> parse_iso_datetime("2026-03-01T12:30:00Z").tzinfo
    datetime.timezone.utc

### `def previous_month_start(day: 'date | datetime') -> 'date'`

Return the first day of the calendar month preceding ``day``.

### `def previous_weekday(day: 'date | datetime', weekday: 'int', *, inclusive: 'bool' = False) -> 'date'`

Return the previous ``date`` falling on ``weekday`` (``0=Monday`` .. ``6=Sunday``).

Raises:
    ValueError: If ``weekday`` is outside ``0..6``.

Example:
    >>> previous_weekday(date(2026, 12, 18), 0)
    datetime.date(2026, 12, 14)

### `def quarter_bounds(year: 'int', quarter: 'int') -> 'tuple[date, date]'`

Return inclusive ``(start_date, end_date)`` for ``quarter`` (1-4) in ``year``.

Raises:
    ValueError: If ``quarter`` is not between 1 and 4.

Example:
    >>> quarter_bounds(2026, 2)
    (datetime.date(2026, 4, 1), datetime.date(2026, 6, 30))

### `def quarter_of_date(day: 'date | datetime') -> 'int'`

Return the calendar quarter (``1`` to ``4``) for ``day``.

### `def start_of_day(value: 'date | datetime') -> 'datetime'`

Return midnight (``00:00:00``) for ``value``, preserving timezone if ``datetime``.

### `def start_of_month(day: 'date | datetime') -> 'date'`

Return the first calendar date of ``day``'s month.

### `def start_of_week(day: 'date | datetime', *, week_start: 'int' = 0) -> 'date'`

Return the first ``date`` of the week containing ``day`` (``0=Monday .. 6=Sunday``).

### `def to_unix_timestamp(dt: 'datetime', *, assume_utc: 'bool' = True) -> 'float'`

Convert ``dt`` to a UTC Unix timestamp in seconds.

If ``dt`` is naive and ``assume_utc=True``, treats ``dt`` as UTC rather than local time.

### `def utc_now() -> 'datetime'`

Return the current timezone-aware UTC ``datetime``.

Example:
    >>> dt = utc_now()
    >>> dt.tzinfo is timezone.utc
    True

### `def week_of_year(day: 'date | datetime') -> 'int'`

Return the ISO-8601 week number (1..53) for ``day``.

### `def weekday_name(day: 'date | datetime', *, short: 'bool' = False) -> 'str'`

Return the English weekday name for ``day`` (full or 3-letter abbreviation).

### `def year_bounds(year: 'int') -> 'tuple[date, date]'`

Return inclusive ``(Jan 1, Dec 31)`` dates for ``year``.

## `codevault.devtools`

Developer productivity, timing, configuration, and diagnostic utilities.

### `class CapturedOutput(_stdout: 'io.StringIO' = <factory>, _stderr: 'io.StringIO' = <factory>) -> None`

Buffers captured by :func:`capture_output`.

- **property `stderr`**: Captured standard error text.
- **property `stdout`**: Captured standard output text.

### `class CircuitBreaker(failure_threshold: 'int' = 3, recovery_timeout: 'float' = 30.0, *, clock: 'Callable[[], float]' = <built-in function monotonic>) -> 'None'`

Lightweight circuit breaker with ``closed``, ``open``, and ``half_open`` states.

Args:
    failure_threshold: Consecutive failures before tripping to ``open``.
    recovery_timeout: Seconds to wait in ``open`` state before probing via ``half_open``.
    clock: Monotonic clock callable for deterministic testing.

- **`call(self, func: 'Callable[P, R]', *args: 'P.args', **kwargs: 'P.kwargs') -> 'R'`**: Execute ``func(*args, **kwargs)`` under circuit-breaker protection.
- **`reset(self) -> 'None'`**: Reset failure counter and close the circuit.
- **property `state`**: Return current circuit state: ``'closed'``, ``'open'``, or ``'half_open'``.

### `class CircuitOpenError()`

Raised when a call is rejected because the ``CircuitBreaker`` is open.


### `class JsonLogFormatter(fmt=None, datefmt=None, style='%', validate=True, *, defaults=None)`

Structured single-line JSON formatter for Python :mod:`logging` records.

- **`format(self, record: 'logging.LogRecord') -> 'str'`**: Format the specified record as text.

The record's attribute dictionary is used as the operand to a
string formatting operation which yields the returned string.
Before formatting the dictionary, a couple of preparatory steps
are carried out. The message attribute of the record is computed
using LogRecord.getMessage(). If the formatting string uses the
time (as determined by a call to usesTime(), formatTime() is
called to format the event time. If there is exception information,
it is formatted using formatException() and appended to the message.
- **`formatException(self, ei)`**: Format and return the specified exception information as a string.

This default implementation just uses
traceback.print_exception()
- **`formatMessage(self, record)`**:
- **`formatStack(self, stack_info)`**: This method is provided as an extension point for specialized
formatting of stack information.

The input data is a string as returned from a call to
:func:`traceback.print_stack`, but with the last trailing newline
removed.

The base implementation just returns the value passed in.
- **`formatTime(self, record, datefmt=None)`**: Return the creation time of the specified LogRecord as formatted text.

This method should be called from format() by a formatter which
wants to make use of a formatted time. This method can be overridden
in formatters to provide for any specific requirement, but the
basic behaviour is as follows: if datefmt (a string) is specified,
it is used with time.strftime() to format the creation time of the
record. Otherwise, an ISO8601-like (or RFC 3339-like) format is used.
The resulting string is returned. This function uses a user-configurable
function to convert the creation time to a tuple. By default,
time.localtime() is used; to change this for a particular formatter
instance, set the 'converter' attribute to a function with the same
signature as time.localtime() or time.gmtime(). To change it for all
formatters, for example if you want all logging times to be shown in GMT,
set the 'converter' attribute in the Formatter class.
- **`usesTime(self)`**: Check if the format uses the creation time of the record.

### `class RateLimiter(max_calls: 'int', period: 'float', *, clock: 'Callable[[], float]' = <built-in function monotonic>) -> 'None'`

Token-bucket rate limiter supporting deterministic clock injection.

Args:
    max_calls: Maximum calls allowed per ``period`` seconds.
    period: Time window in seconds.
    clock: Monotonic clock callable returning seconds.

- **`allow(self) -> 'bool'`**: Record a call if capacity remains and return ``True``, else ``False``.
- **`remaining(self) -> 'int'`**: Return remaining calls available in the current window.

### `class Stopwatch(*, clock: 'Callable[[], float]' = <built-in function perf_counter>) -> 'None'`

High-resolution stopwatch usable manually or as a context manager.

Example:
    >>> with Stopwatch() as sw:
    ...     _ = sum(range(100))
    >>> sw.elapsed >= 0
    True

- **property `elapsed`**: Return elapsed seconds (live if still running, final if stopped).
- **`lap(self) -> 'float'`**: Return seconds elapsed since start or previous ``lap()`` call.
- **`start(self) -> 'Stopwatch'`**: Start or restart the stopwatch.
- **`stop(self) -> 'float'`**: Stop the stopwatch and return elapsed seconds.

### `def capture_output() -> 'Iterator[CapturedOutput]'`

Capture ``sys.stdout`` and ``sys.stderr`` inside a ``with`` block.

### `def deprecated(reason: 'str' = '', *, replacement: 'str | None' = None) -> 'Callable[[Callable[P, R]], Callable[P, R]]'`

Mark a function as deprecated, emitting a ``DeprecationWarning`` on each call.

### `def env_bool_or_none(name: 'str') -> 'bool | None'`

Parse boolean environment variable ``name``, returning ``None`` if unset.

### `def env_flag(name: 'str', *, default: 'bool' = False) -> 'bool'`

Parse boolean environment variable ``name``, returning ``default`` if unset.

### `def env_float(name: 'str', *, default: 'float | None' = None) -> 'float'`

Parse float environment variable ``name``, or return ``default`` if unset.

Raises:
    RuntimeError: If ``name`` is unset and ``default is None``.
    ValueError: If the environment value is not a finite float.

### `def env_int(name: 'str', *, default: 'int | None' = None) -> 'int'`

Parse integer environment variable ``name``, or return ``default`` if unset.

Raises:
    RuntimeError: If ``name`` is unset and ``default is None``.
    ValueError: If the environment value is not a valid base-10 integer.

### `def env_list(name: 'str', *, sep: 'str' = ',', default: 'list[str] | None' = None) -> 'list[str]'`

Parse delimited environment variable ``name`` into stripped non-empty strings.

### `def env_or_default(name: 'str', default: 'str' = '') -> 'str'`

Return environment variable ``name`` if set and non-empty, else ``default``.

### `def env_or_none(name: 'str') -> 'str | None'`

Return stripped environment variable ``name`` if non-empty, else ``None``.

### `def format_elapsed(seconds: 'float') -> 'str'`

Format elapsed ``seconds`` concisely as ``ms``, ``s``, or ``Xm Ys``.

Raises:
    ValueError: If ``seconds < 0``.

### `def format_exception_short(exc: 'BaseException') -> 'str'`

Format ``exc`` concisely as ``'ExceptionType: message'`` (or just type name).

### `def get_env(name: 'str', default: 'Any' = None, *, cast: 'type[Any]' = <class 'str'>, required: 'bool' = False) -> 'Any'`

Read an env var and cast it to ``str``, ``int``, ``float``, ``bool``, or ``list``.

Raises:
    KeyError: If ``required`` is ``True`` and ``name`` is missing or empty.
    ValueError: If casting fails.

### `def get_env_prefix(prefix: 'str', *, strip_prefix: 'bool' = True, lowercase_keys: 'bool' = False) -> 'dict[str, str]'`

Return environment variables whose names start with ``prefix``.

### `def is_ci_env() -> 'bool'`

Return ``True`` if common CI environment variables (``CI``, ``GITHUB_ACTIONS``) are set.

### `def is_debug_env() -> 'bool'`

Return ``True`` if ``DEBUG`` is truthy or ``ENV`` is ``dev``/``development``/``debug``.

### `def is_debugger_attached() -> 'bool'`

Return True if a Python trace function (debugger) is currently active.

### `def is_env_set(name: 'str') -> 'bool'`

Return ``True`` if environment variable ``name`` is set and non-empty.

### `def is_frozen_binary() -> 'bool'`

Return True if running inside a frozen executable (e.g. PyInstaller).

### `def is_interactive_tty() -> 'bool'`

Return ``True`` if both ``sys.stdin`` and ``sys.stdout`` are attached to a TTY.

### `def is_linux_os() -> 'bool'`

Return ``True`` if running on Linux (``sys.platform.startswith('linux')``).

### `def is_linux_platform() -> 'bool'`

Return True if the current OS platform is Linux.

### `def is_macos_os() -> 'bool'`

Return ``True`` if running on macOS (``sys.platform == 'darwin'``).

### `def is_macos_platform() -> 'bool'`

Return True if the current OS platform is macOS (Darwin).

### `def is_posix_os() -> 'bool'`

Return ``True`` if running on a POSIX operating system (``os.name == 'posix'``).

### `def is_windows_os() -> 'bool'`

Return ``True`` if running on Windows (``sys.platform == 'win32'``).

### `def is_windows_platform() -> 'bool'`

Return True if the current OS platform is Windows.

### `def memory_size_bytes(obj: 'object') -> 'int'`

Recursively estimate the in-memory footprint in bytes for containers and objects.

### `def python_major_minor() -> 'tuple[int, int]'`

Return the running Python interpreter ``(major, minor)`` version tuple.

### `def python_version_tuple() -> 'tuple[int, int, int]'`

Return the running Python interpreter version as ``(major, minor, micro)``.

### `def require_env(name: 'str') -> 'str'`

Return non-empty environment variable ``name`` or raise ``RuntimeError``.

### `def suppress_and_log(*exceptions: 'type[BaseException]', logger: 'logging.Logger | None' = None, message: 'str' = 'Suppressed exception') -> 'Iterator[list[BaseException]]'`

Suppress matching exceptions while logging and capturing them into a returned list.

### `def temp_env(updates: 'Mapping[str, str | None]') -> 'Iterator[None]'`

Temporarily apply environment variable ``updates`` inside a ``with`` block.

Keys mapped to ``None`` are temporarily unset; original values are restored on exit.

### `def timed(reporter: 'Callable[[str, float], None] | None' = None) -> 'Callable[[Callable[P, R]], Callable[P, R]]'`

Measure execution duration and pass ``(func_name, elapsed_sec)`` to ``reporter``.

### `def warn_once(message: 'str', *, category: 'type[Warning]' = <class 'UserWarning'>, stacklevel: 'int' = 2) -> 'bool'`

Emit ``warnings.warn`` at most once per ``(category, message)`` pair.

Returns ``True`` when the warning is emitted and ``False`` when suppressed.

## `codevault.dicts`

Dictionary inspection and transformation utilities.

### `def compact_dict(mapping: 'Mapping[K, Any]') -> 'dict[K, Any]'`

Return a copy of ``mapping`` with falsy values removed.

### `def count_value_types(mapping: 'Mapping[Any, Any]') -> 'dict[str, int]'`

Count values in ``mapping`` grouped by their type name.

### `def deep_count_keys(mapping: 'Mapping[str, Any]') -> 'int'`

Count all keys recursively across ``mapping`` and any nested mappings.

### `def deep_count_leaves(mapping: 'Mapping[str, Any]') -> 'int'`

Count all non-mapping leaf values recursively in ``mapping``.

### `def deep_delete(mapping: 'Mapping[str, Any]', path: 'str | Sequence[str]', *, sep: 'str' = '.') -> 'dict[str, Any]'`

Return a deep copy of ``mapping`` with the key at ``path`` removed if present.

Example:
    >>> deep_delete({"a": {"b": 1, "c": 2}}, "a.b")
    {'a': {'c': 2}}

### `def deep_diff(before: 'Mapping[str, Any]', after: 'Mapping[str, Any]', *, sep: 'str' = '.') -> 'dict[str, Any]'`

Recursively diff two nested mappings into ``added``, ``removed``, and ``changed`` paths.

Example:
    >>> deep_diff({"a": {"x": 1}}, {"a": {"x": 2, "y": 3}})
    {'added': {'a.y': 3}, 'removed': {}, 'changed': {'a.x': (1, 2)}}

### `def deep_freeze(value: 'Any') -> 'Any'`

Recursively freeze mappings (to ``MappingProxyType``), sequences (to ``tuple``), and sets.

Strings and bytes are returned unchanged.

Example:
    >>> frozen = deep_freeze({"nums": [1, 2], "meta": {"ok": True}})
    >>> frozen["nums"]
    (1, 2)

### `def deep_get(mapping: 'Mapping[str, Any]', path: 'str | Sequence[str]', default: 'Any' = None, *, sep: 'str' = '.') -> 'Any'`

Retrieve a nested value from ``mapping`` via a delimited path or key sequence.

Example:
    >>> deep_get({"a": {"b": {"c": 42}}}, "a.b.c")
    42

### `def deep_get_many(mapping: 'Mapping[str, Any]', paths: 'Iterable[str]', *, default: 'Any' = None, sep: 'str' = '.') -> 'dict[str, Any]'`

Extract a dict mapping each dotted path in ``paths`` to its value or ``default``.

### `def deep_has_all(mapping: 'Mapping[str, Any]', paths: 'Iterable[str]', *, sep: 'str' = '.') -> 'bool'`

Return ``True`` if every dotted path in ``paths`` exists in ``mapping``.

### `def deep_has_any(mapping: 'Mapping[str, Any]', paths: 'Iterable[str]', *, sep: 'str' = '.') -> 'bool'`

Return ``True`` if at least one dotted path in ``paths`` exists in ``mapping``.

### `def deep_merge(*mappings: 'Mapping[str, Any]') -> 'dict[str, Any]'`

Recursively merge multiple mappings from left to right without mutating inputs.

Later mappings take precedence. Nested mappings are merged recursively;
non-mapping values are deep-copied and overwritten.

Example:
    >>> deep_merge({"a": {"x": 1}}, {"a": {"y": 2}, "b": 3})
    {'a': {'x': 1, 'y': 2}, 'b': 3}

### `def deep_set(mapping: 'Mapping[str, Any]', path: 'str | Sequence[str]', value: 'Any', *, sep: 'str' = '.') -> 'dict[str, Any]'`

Return a deep copy of ``mapping`` with ``value`` set at ``path``.

Intermediate dictionaries are created as needed. Existing non-mapping values
along the path are replaced with dictionaries.

Example:
    >>> deep_set({"a": {"b": 1}}, "a.c", 2)
    {'a': {'b': 1, 'c': 2}}

### `def deep_set_default(mapping: 'Mapping[str, Any]', path: 'str | Sequence[str]', default: 'Any', *, sep: 'str' = '.') -> 'dict[str, Any]'`

Return a copy of ``mapping`` setting ``path`` to ``default`` only if missing.

### `def dict_difference(left: 'Mapping[K, V]', right: 'Mapping[K, Any]') -> 'dict[K, V]'`

Return entries from ``left`` whose keys are not present in ``right``.

### `def dict_has_only_keys(mapping: 'Mapping[Any, Any]', allowed: 'Iterable[Any]') -> 'bool'`

Return ``True`` if every key in ``mapping`` is contained in ``allowed``.

### `def dict_intersection(left: 'Mapping[K, V]', right: 'Mapping[K, Any]') -> 'dict[K, V]'`

Return entries from ``left`` whose keys are also present in ``right``.

### `def dict_subset(subset: 'Mapping[Any, Any]', superset: 'Mapping[Any, Any]') -> 'bool'`

Return ``True`` if every key-value pair in ``subset`` matches ``superset``.

### `def ensure_defaults(mapping: 'Mapping[str, Any]', defaults: 'Mapping[str, Any]') -> 'dict[str, Any]'`

Return a new dict containing ``mapping`` with missing keys populated from ``defaults``.

### `def filter_by_keys(mapping: 'Mapping[K, V]', predicate: 'Callable[[K], bool]') -> 'dict[K, V]'`

Return a new dict containing entries whose keys satisfy *predicate*.

### `def filter_by_values(mapping: 'Mapping[K, V]', predicate: 'Callable[[V], bool]') -> 'dict[K, V]'`

Return a new dict containing entries whose values satisfy *predicate*.

### `def filter_dict(mapping: 'Mapping[K, V]', predicate: 'Callable[[K, V], bool]') -> 'dict[K, V]'`

Return a new dictionary containing items for which ``predicate(key, value)`` is true.

Example:
    >>> filter_dict({"a": 1, "b": 10, "c": 3}, lambda _k, v: v >= 3)
    {'b': 10, 'c': 3}

### `def filter_keys(mapping: 'Mapping[K, V]', predicate: 'Callable[[K], bool]') -> 'dict[K, V]'`

Return a copy of ``mapping`` keeping entries whose keys satisfy ``predicate``.

### `def filter_values(mapping: 'Mapping[K, V]', predicate: 'Callable[[V], bool]') -> 'dict[K, V]'`

Return a copy of ``mapping`` keeping entries whose values satisfy ``predicate``.

### `def flatten_dict(mapping: 'Mapping[str, Any]', *, sep: 'str' = '.', prefix: 'str' = '') -> 'dict[str, Any]'`

Flatten a nested mapping into a single-level dict with delimited keys.

Empty nested mappings are preserved as ``{}`` under their prefix key.

Example:
    >>> flatten_dict({"user": {"name": "Ada", "age": 30}})
    {'user.name': 'Ada', 'user.age': 30}

### `def flatten_keys_list(mapping: 'Mapping[str, Any]', *, sep: 'str' = '.') -> 'list[str]'`

Return sorted dotted leaf key paths from nested ``mapping``.

### `def get_first_present(mapping: 'Mapping[K, V]', keys: 'Iterable[K]', *, default: 'V | None' = None) -> 'V | None'`

Return the value for the first key in ``keys`` found in ``mapping``, or ``default``.

### `def get_nested_or(mapping: 'Mapping[str, Any]', path: 'str', default: 'Any' = None, *, sep: 'str' = '.') -> 'Any'`

Safely look up dotted ``path`` in ``mapping``, returning ``default`` if missing.

### `def has_all_keys(mapping: 'Mapping[K, Any]', keys: 'Iterable[K]') -> 'bool'`

Return ``True`` if every key in ``keys`` is present in ``mapping``.

### `def has_any_key(mapping: 'Mapping[K, Any]', keys: 'Iterable[K]') -> 'bool'`

Return ``True`` if at least one key in ``keys`` is present in ``mapping``.

### `def has_path(mapping: 'Mapping[str, Any]', path: 'str | Sequence[str]', *, sep: 'str' = '.') -> 'bool'`

Return ``True`` if the nested ``path`` exists in ``mapping`` (even if its value is ``None``).

Example:
    >>> has_path({"a": {"b": None}}, "a.b")
    True

### `def invert_dict(mapping: 'Mapping[K, VHash]', *, allow_overwrite: 'bool' = False) -> 'dict[VHash, K]'`

Invert keys and values of ``mapping``.

Raises:
    ValueError: If duplicate values exist and ``allow_overwrite`` is ``False``.

Example:
    >>> invert_dict({"a": 1, "b": 2})
    {1: 'a', 2: 'b'}

### `def invert_dict_sets(mapping: 'Mapping[K, VHash]') -> 'dict[VHash, set[K]]'`

Invert ``mapping`` into ``{value: {keys...}}``.

### `def invert_multi_dict(mapping: 'Mapping[K, VHash]') -> 'dict[VHash, list[K]]'`

Invert ``mapping`` into ``{value: [keys...]}``, preserving insertion order.

Example:
    >>> invert_multi_dict({"a": 1, "b": 2, "c": 1})
    {1: ['a', 'c'], 2: ['b']}

### `def invert_unique(mapping: 'Mapping[K, V]') -> 'dict[V, K]'`

Invert *mapping*, raising ValueError if duplicate values exist.

### `def keys_sorted_by_value(mapping: 'Mapping[K, Any]', *, reverse: 'bool' = False) -> 'list[K]'`

Return keys from ``mapping`` sorted by their corresponding values.

### `def map_keys(mapping: 'Mapping[K, V]', transform: 'Callable[[K], K2]') -> 'dict[K2, V]'`

Return a new dictionary with ``transform`` applied to every key.

Raises:
    ValueError: If two distinct keys map to the same transformed key.

Example:
    >>> map_keys({"a": 1, "b": 2}, str.upper)
    {'A': 1, 'B': 2}

### `def merge_all_shallow(mappings: 'Iterable[Mapping[K, V]]') -> 'dict[K, V]'`

Shallow-merge ``mappings`` left-to-right, with later keys overwriting earlier ones.

### `def merge_dicts_with(mappings: 'Iterable[Mapping[K, V]]', resolver: 'Callable[[V, V], V]') -> 'dict[K, V]'`

Merge ``mappings`` left-to-right, combining colliding values with ``resolver``.

Example:
    >>> merge_dicts_with([{"a": 1, "b": 2}, {"b": 3, "c": 4}], lambda x, y: x + y)
    {'a': 1, 'b': 5, 'c': 4}

### `def merge_prefer_left(left: 'Mapping[K, V]', right: 'Mapping[K, V]') -> 'dict[K, V]'`

Shallow-merge ``left`` and ``right``, keeping ``left``'s value on key collisions.

### `def omit(mapping: 'Mapping[K, V]', keys: 'Iterable[K]') -> 'dict[K, V]'`

Return a new dict excluding the specified ``keys``.

Example:
    >>> omit({"a": 1, "b": 2, "c": 3}, ["b"])
    {'a': 1, 'c': 3}

### `def omit_keys(mapping: 'Mapping[K, V]', keys: 'Iterable[K]') -> 'dict[K, V]'`

Return a new dict excluding any entries whose keys appear in ``keys``.

### `def partition_dict(mapping: 'Mapping[K, V]', predicate: 'Callable[[K, V], bool]') -> 'tuple[dict[K, V], dict[K, V]]'`

Split ``mapping`` into ``(matching, non_matching)`` dicts using ``predicate(key, value)``.

Example:
    >>> partition_dict({"a": 1, "b": 10, "c": 2}, lambda _k, v: v >= 5)
    ({'b': 10}, {'a': 1, 'c': 2})

### `def pick(mapping: 'Mapping[K, V]', keys: 'Iterable[K]') -> 'dict[K, V]'`

Return a new dict containing only the specified ``keys`` present in ``mapping``.

Example:
    >>> pick({"a": 1, "b": 2, "c": 3}, ["a", "c"])
    {'a': 1, 'c': 3}

### `def pick_keys(mapping: 'Mapping[K, V]', keys: 'Iterable[K]') -> 'dict[K, V]'`

Return a new dict containing only the entries whose keys appear in ``keys``.

### `def pop_keys(mapping: 'dict[K, V]', keys: 'Iterable[K]') -> 'dict[K, V]'`

Remove any present ``keys`` from ``mapping`` in-place and return them as a dict.

Example:
    >>> d = {"a": 1, "b": 2, "c": 3}
    >>> pop_keys(d, ["a", "c", "missing"])
    {'a': 1, 'c': 3}

### `def pop_many(mapping: 'dict[K, V]', keys: 'Iterable[K]') -> 'dict[K, V]'`

Remove and return a dict of *keys* present in *mapping*.

### `def rename_dict_keys(mapping: 'Mapping[K, V]', key_map: 'Mapping[K, K2]') -> 'dict[K | K2, V]'`

Return a copy of ``mapping`` with keys translated via ``key_map``.

Raises:
    ValueError: If renaming causes a key collision.

Example:
    >>> rename_dict_keys({"old": 1, "keep": 2}, {"old": "new"})
    {'new': 1, 'keep': 2}

### `def select_by_prefix(mapping: 'Mapping[str, V]', prefix: 'str', *, strip_prefix: 'bool' = False) -> 'dict[str, V]'`

Return a dict of entries whose keys start with ``prefix``.

Raises:
    ValueError: If ``prefix`` is empty.

Example:
    >>> select_by_prefix({"db_host": "localhost", "api_port": 80}, "db_", strip_prefix=True)
    {'host': 'localhost'}

### `def strip_none_values(mapping: 'Mapping[str, Any]', *, recursive: 'bool' = False) -> 'dict[str, Any]'`

Return a copy of ``mapping`` with ``None`` values removed.

When ``recursive=True``, nested mappings are also stripped recursively.

### `def swap_dict_keys(mapping: 'Mapping[K, V]', a: 'K', b: 'K') -> 'dict[K, V]'`

Return a copy of ``mapping`` with the values at keys ``a`` and ``b`` swapped.

Raises:
    KeyError: If either ``a`` or ``b`` is not in ``mapping``.

### `def unflatten_dict(mapping: 'Mapping[str, Any]', *, sep: 'str' = '.') -> 'dict[str, Any]'`

Reconstruct a nested dictionary from a flattened key-value mapping.

Raises:
    ValueError: If ``sep`` is empty or conflicting nested/scalar paths collide.

Example:
    >>> unflatten_dict({"user.name": "Ada", "user.age": 30})
    {'user': {'name': 'Ada', 'age': 30}}

### `def update_if_present(mapping: 'Mapping[K, V]', updates: 'Mapping[K, V]') -> 'dict[K, V]'`

Return a copy of ``mapping`` updating only keys that already exist in ``mapping``.

### `def values_sorted_by_key(mapping: 'Mapping[Any, V]', *, reverse: 'bool' = False) -> 'list[V]'`

Return values from ``mapping`` ordered by their keys.

## `codevault.encoding`

Encoding, decoding, hashing, and escaping utilities.

### `def ascii85_decode(token: 'str | bytes', *, as_bytes: 'bool' = False, encoding: 'str' = 'utf-8', adobe: 'bool' = False) -> 'str | bytes'`

Decode an Ascii85 string or bytes into a UTF-8 string or raw ``bytes``.

### `def ascii85_encode(data: 'str | bytes', *, encoding: 'str' = 'utf-8', adobe: 'bool' = False) -> 'str'`

Encode ``data`` as an Ascii85 string.

### `def b64_decode(token: 'str | bytes', *, urlsafe: 'bool' = False, as_bytes: 'bool' = False, encoding: 'str' = 'utf-8') -> 'str | bytes'`

Decode standard or URL-safe Base64 into a UTF-8 string or raw ``bytes``.

When ``urlsafe=True``, only the URL-safe ``-`` and ``_`` alphabet is accepted;
standard ``+`` and ``/`` characters are rejected instead of being mixed in.

Example:
    >>> b64_decode("aGVsbG8=")
    'hello'

### `def b64_encode(data: 'str | bytes', *, urlsafe: 'bool' = False, encoding: 'str' = 'utf-8') -> 'str'`

Encode string or bytes to Base64 ASCII text.

Example:
    >>> b64_encode("hello")
    'aGVsbG8='

### `def base32_decode(token: 'str | bytes', *, as_bytes: 'bool' = False, encoding: 'str' = 'utf-8') -> 'str | bytes'`

Decode Base32 data into a UTF-8 string or raw ``bytes``.

### `def base32_encode(data: 'str | bytes', *, encoding: 'str' = 'utf-8') -> 'str'`

Encode string or bytes to uppercase Base32 ASCII text.

### `def base85_decode(token: 'str | bytes', *, as_bytes: 'bool' = False, encoding: 'str' = 'utf-8') -> 'str | bytes'`

Decode Base85 ASCII data into a UTF-8 string or raw ``bytes``.

### `def base85_encode(data: 'str | bytes', *, encoding: 'str' = 'utf-8') -> 'str'`

Encode string or bytes using RFC 1924 / Python Base85 encoding.

### `def blake2b_hash(data: 'str | bytes', *, digest_size: 'int' = 32, encoding: 'str' = 'utf-8') -> 'str'`

Compute a lowercase hexadecimal BLAKE2b digest with ``digest_size`` bytes (1-64).

Raises:
    ValueError: If ``digest_size`` is outside ``1..64``.

### `def constant_time_compare(a: 'str | bytes', b: 'str | bytes', *, encoding: 'str' = 'utf-8') -> 'bool'`

Compare two secrets in constant time to mitigate timing attacks.

### `def crc32_checksum(data: 'str | bytes', *, encoding: 'str' = 'utf-8') -> 'str'`

Compute the 8-character lowercase hexadecimal CRC32 checksum of ``data``.

### `def hex_decode(hex_str: 'str', *, as_bytes: 'bool' = False, encoding: 'str' = 'utf-8') -> 'str | bytes'`

Decode a hexadecimal string into ``str`` or ``bytes``.

### `def hex_encode(data: 'str | bytes', *, encoding: 'str' = 'utf-8') -> 'str'`

Encode string or bytes into lowercase hexadecimal characters.

### `def hmac_sign(key: 'str | bytes', message: 'str | bytes', *, encoding: 'str' = 'utf-8') -> 'str'`

Compute a lowercase hexadecimal HMAC-SHA256 signature.

### `def html_escape(text: 'str', *, quote: 'bool' = True) -> 'str'`

Escape HTML special characters (``&``, ``<``, ``>``, quotes).

### `def html_unescape(text: 'str') -> 'str'`

Unescape HTML character references back into Unicode text.

### `def md5_hash(data: 'str | bytes', *, encoding: 'str' = 'utf-8') -> 'str'`

Return the lowercase hexadecimal MD5 digest of ``data`` (non-cryptographic).

### `def rot13(text: 'str') -> 'str'`

Apply symmetric ROT13 letter substitution to ASCII alphabetic characters.

### `def rot47(text: 'str') -> 'str'`

Apply symmetric ROT47 substitution to printable ASCII characters (33..126).

### `def sha1_hash(data: 'str | bytes', *, encoding: 'str' = 'utf-8') -> 'str'`

Return the lowercase hexadecimal SHA-1 digest of ``data`` (non-cryptographic).

### `def sha224_hash(data: 'str | bytes', *, encoding: 'str' = 'utf-8') -> 'str'`

Return the lowercase hexadecimal SHA-224 digest of ``data``.

### `def sha256_hash(data: 'str | bytes', *, encoding: 'str' = 'utf-8') -> 'str'`

Compute the lowercase hexadecimal SHA-256 digest of ``data``.

### `def sha384_hash(data: 'str | bytes', *, encoding: 'str' = 'utf-8') -> 'str'`

Return the lowercase hexadecimal SHA-384 digest of ``data``.

### `def sha512_hash(data: 'str | bytes', *, encoding: 'str' = 'utf-8') -> 'str'`

Return the lowercase hexadecimal SHA-512 digest of ``data``.

### `def url_decode(text: 'str', *, plus_spaces: 'bool' = False) -> 'str'`

Decode percent-encoded URL text (or ``+`` as space when ``plus_spaces=True``).

### `def url_encode(text: 'str', *, plus_spaces: 'bool' = False, safe: 'str' = '') -> 'str'`

Percent-encode ``text`` for URLs (or form query strings when ``plus_spaces=True``).

### `def verify_hmac_signature(key: 'str | bytes', message: 'str | bytes', signature: 'str', *, encoding: 'str' = 'utf-8') -> 'bool'`

Verify an HMAC-SHA256 hex ``signature`` in constant time.

### `def xor_bytes(data: 'bytes | bytearray', key: 'bytes | bytearray') -> 'bytes'`

XOR ``data`` with repeating ``key`` bytes.

Raises:
    ValueError: If ``key`` is empty.

Example:
    >>> xor_bytes(b"hello", b"\x00")
    b'hello'

## `codevault.formatting`

Human-friendly display formatting utilities.

### `def align_columns(rows: 'Iterable[Sequence[Any]]', *, alignments: "Sequence[Literal['left', 'right', 'center']] | None" = None, sep: 'str' = '  ') -> 'str'`

Render ``rows`` as space-padded aligned columns without borders.

Raises:
    ValueError: If an unsupported alignment specifier is given.

Example:
    >>> align_columns([["a", 1], ["longer", 20]], alignments=["left", "right"])
    'a        1\nlonger  20'

### `def bullet_list(items: 'Iterable[Any]', *, bullet: 'str' = '-', indent: 'int' = 0) -> 'str'`

Format ``items`` as a bulleted list with optional leading ``indent`` spaces.

Raises:
    ValueError: If ``indent < 0``.

Example:
    >>> bullet_list(["one", "two"])
    '- one\n- two'

### `def format_bool(value: 'bool', *, true_text: 'str' = 'yes', false_text: 'str' = 'no') -> 'str'`

Format a boolean ``value`` as human-readable text.

### `def format_bytes(size: 'int', *, binary: 'bool' = False, decimals: 'int' = 2) -> 'str'`

Format a byte count into human-readable units (SI ``KB/MB`` or IEC ``KiB/MiB``).

Raises:
    ValueError: If ``size < 0`` or ``decimals < 0``.

Example:
    >>> format_bytes(1536, binary=True)
    '1.50 KiB'

### `def format_currency(amount: 'float', *, symbol: 'str' = '$', decimals: 'int' = 2, thousands_sep: 'str' = ',') -> 'str'`

Format a numeric monetary amount with sign before currency symbol.

Example:
    >>> format_currency(-1234.5)
    '-$1,234.50'

### `def format_duration_hms(seconds: 'float') -> 'str'`

Format non-negative ``seconds`` as ``HH:MM:SS``.

Raises:
    ValueError: If ``seconds < 0``.

### `def format_duration_ms(milliseconds: 'float') -> 'str'`

Format a non-negative duration in milliseconds into ``ms``, ``s``, or ``m``.

Raises:
    ValueError: If ``milliseconds < 0``.

Example:
    >>> format_duration_ms(450), format_duration_ms(1250)
    ('450ms', '1.25s')

### `def format_kv_list(items: 'Mapping[str, Any]', *, sep: 'str' = ': ') -> 'str'`

Format a key-value mapping into aligned ``key: value`` lines.

### `def format_list_oxford(items: 'Iterable[Any]', *, conjunction: 'str' = 'and') -> 'str'`

Join ``items`` with commas and an Oxford comma before ``conjunction``.

Example:
    >>> format_list_oxford(["apples", "bananas", "cherries"])
    'apples, bananas, and cherries'

### `def format_number(value: 'int | float', *, decimals: 'int | None' = None, thousands_sep: 'str' = ',') -> 'str'`

Format a number with a custom thousands separator and optional decimal places.

Example:
    >>> format_number(1234567.891, decimals=2)
    '1,234,567.89'

### `def format_ordinal(n: 'int') -> 'str'`

Format an integer with its English ordinal suffix (e.g. ``1 -> '1st'``, ``11 -> '11th'``).

### `def format_percentage(value: 'float', *, decimals: 'int' = 1, is_fraction: 'bool' = True) -> 'str'`

Format a fraction (``0.75``) or raw percentage (``75.0``) as ``'75.0%'``.

Raises:
    ValueError: If ``decimals < 0``.

Example:
    >>> format_percentage(0.875)
    '87.5%'

### `def format_ratio(numerator: 'int', denominator: 'int', *, separator: 'str' = ':') -> 'str'`

Format integers ``numerator`` and ``denominator`` as a simplified ratio (e.g. ``'16:9'``).

Raises:
    ValueError: If either value is not positive.

Example:
    >>> format_ratio(1920, 1080)
    '16:9'

### `def format_table(rows: 'Iterable[Sequence[Any]]', *, headers: 'Sequence[str] | None' = None, markdown: 'bool' = False) -> 'str'`

Render tabular data as a clean aligned text or Markdown table.

Example:
    >>> print(format_table([["Ada", 36]], headers=["Name", "Age"], markdown=True))
    | Name | Age |
    | ---- | --- |
    | Ada  | 36  |

### `def format_tree(tree: 'Mapping[str, Any]', *, root_label: 'str | None' = None) -> 'str'`

Render a nested mapping into an ASCII/Unicode directory-style tree.

Leaf nodes use ``None`` or empty mappings as values; any non-mapping value
is displayed inline as ``key: value``.

### `def highlight_matches(text: 'str', query: 'str', *, before: 'str' = '[', after: 'str' = ']', ignore_case: 'bool' = True) -> 'str'`

Wrap all occurrences of ``query`` in ``text`` with ``before`` and ``after`` markers.

Preserves the original casing of matched substrings.

Raises:
    ValueError: If ``query`` is empty.

Example:
    >>> highlight_matches("CodeVault vault", "vault")
    'Code[Vault] [vault]'

### `def indent_lines(text: 'str', prefix: 'str' = '    ', *, skip_empty: 'bool' = True) -> 'str'`

Indent lines of ``text`` with ``prefix``.

Example:
    >>> indent_lines("a\n\nb", prefix="> ")
    '> a\n\n> b'

### `def numbered_list(items: 'Iterable[Any]', *, start: 'int' = 1, indent: 'int' = 0) -> 'str'`

Format ``items`` as a numbered list starting at ``start``.

Raises:
    ValueError: If ``indent < 0``.

### `def pluralize(count: 'int', singular: 'str', plural: 'str | None' = None, *, include_count: 'bool' = True) -> 'str'`

Return singular or plural word form based on ``count``.

Example:
    >>> pluralize(3, "item")
    '3 items'
    >>> pluralize(1, "child", "children")
    '1 child'

### `def progress_bar(current: 'float', total: 'float', *, width: 'int' = 20, fill: 'str' = '#', empty: 'str' = '-') -> 'str'`

Render an ASCII progress bar string such as ``'[######--------------] 30.0%'``.

Raises:
    ValueError: If ``total < 0``, ``width < 1``, or ``fill``/``empty`` are not 1-char strings.

Example:
    >>> progress_bar(3, 10, width=10)
    '[###-------] 30.0%'

### `def quote_str(text: 'str', *, quote: 'str' = '"') -> 'str'`

Wrap ``text`` in ``quote`` characters, escaping internal occurrences.

### `def truncate_middle(text: 'str', max_length: 'int', *, placeholder: 'str' = '...') -> 'str'`

Truncate the middle of ``text`` while preserving both prefix and suffix.

Example:
    >>> truncate_middle("abcdef123456uvwxyz", 11)
    'abcd...wxyz'

### `def wrap_brackets(text: 'str') -> 'str'`

Wrap ``text`` in square brackets ``[...]``.

### `def wrap_parens(text: 'str') -> 'str'`

Wrap ``text`` in parentheses ``(...)``.

### `def wrap_text(text: 'str', width: 'int' = 80, *, indent: 'str' = '') -> 'str'`

Wrap paragraphs in ``text`` to ``width`` characters preserving paragraph breaks.

Raises:
    ValueError: If ``width <= len(indent)``.

## `codevault.functional`

Functional programming and higher-order control-flow utilities.

### `def always(value: 'T') -> 'Callable[..., T]'`

Return a function that always returns ``value`` regardless of arguments.

Example:
    >>> get_zero = always(0)
    >>> get_zero("ignored", key="also_ignored")
    0

### `def apply_if(value: 'T', condition: 'bool | Callable[[T], bool]', func: 'Callable[[T], T]') -> 'T'`

Apply ``func(value)`` if ``condition`` is true (or ``condition(value)`` is true).

### `def call_with(value: 'T', func: 'Callable[[T], R]') -> 'R'`

Invoke ``func(value)`` and return its result.

### `def coalesce_calls(*callables: 'Callable[[], T | None]') -> 'T | None'`

Invoke zero-argument ``callables`` lazily in order and return the first non-``None`` result.

Example:
    >>> coalesce_calls(lambda: None, lambda: "fallback", lambda: "ignored")
    'fallback'

### `def compose(*functions: 'Callable[[Any], Any]') -> 'Callable[[Any], Any]'`

Compose ``functions`` from right to left: ``compose(f, g)(x) == f(g(x))``.

Example:
    >>> compose(str.upper, str.strip)("  hello ")
    'HELLO'

### `def fan_out(value: 'T', *functions: 'Callable[[T], Any]') -> 'list[Any]'`

Apply each function in ``functions`` to ``value`` and return the list of results.

Example:
    >>> fan_out("Ada", str.lower, str.upper, len)
    ['ada', 'ADA', 3]

### `def identity(value: 'T') -> 'T'`

Return ``value`` unchanged.

### `def memoize(maxsize: 'int | None' = 128) -> 'Callable[[Callable[P, R]], Callable[P, R]]'`

Typed LRU memoization decorator wrapping ``functools.lru_cache``.

Example:
    >>> @memoize(maxsize=64)
    ... def fib(n: int) -> int:
    ...     return n if n < 2 else fib(n - 1) + fib(n - 2)

### `def memoize_ttl(ttl_seconds: 'float', *, clock: 'Callable[[], float]' = <built-in function monotonic>) -> 'Callable[[Callable[P, R]], Callable[P, R]]'`

Cache hashable function calls for ``ttl_seconds`` seconds.

Raises:
    ValueError: If ``ttl_seconds <= 0``.

### `def negate(predicate: 'Callable[P, bool]') -> 'Callable[P, bool]'`

Return a predicate returning the logical negation of ``predicate(*args, **kwargs)``.

Example:
    >>> is_odd = negate(lambda x: x % 2 == 0)
    >>> is_odd(3)
    True

### `def once(func: 'Callable[P, R]') -> 'Callable[P, R]'`

Ensure ``func`` runs at most once, caching and returning its first result.

### `def partial_right(func: 'Callable[..., R]', *right_args: 'Any', **right_kwargs: 'Any') -> 'Callable[..., R]'`

Bind trailing positional arguments and keyword arguments to ``func``.

Example:
    >>> sub_from = partial_right(lambda a, b: a - b, 3)
    >>> sub_from(10)
    7

### `def pipe(value: 'Any', *functions: 'Callable[[Any], Any]') -> 'Any'`

Pass ``value`` sequentially through ``functions`` from left to right.

Example:
    >>> pipe("  hello ", str.strip, str.upper)
    'HELLO'

### `def pipe_funcs(*functions: 'Callable[[Any], Any]') -> 'Callable[[Any], Any]'`

Return a reusable callable passing a value through ``functions`` left to right.

Example:
    >>> clean = pipe_funcs(str.strip, str.lower)
    >>> clean("  CodeVault  ")
    'codevault'

### `def retry(*, max_attempts: 'int' = 3, delay: 'float' = 0.1, backoff: 'float' = 2.0, jitter: 'float' = 0.0, exceptions: 'type[BaseException] | tuple[type[BaseException], ...]' = <class 'Exception'>, sleep_fn: 'Callable[[float], None]' = <built-in function sleep>) -> 'Callable[[Callable[P, R]], Callable[P, R]]'`

Retry a callable on specified exceptions with exponential backoff and optional jitter.

Raises:
    ValueError: If ``max_attempts < 1``, ``delay < 0``, ``backoff < 1``, or ``jitter < 0``.

### `def safe_call(func: 'Callable[P, R]', *, default: 'R | None' = None, exceptions: 'type[BaseException] | tuple[type[BaseException], ...]' = <class 'Exception'>) -> 'Callable[P, R | None]'`

Wrap ``func`` so matching ``exceptions`` return ``default`` instead of propagating.

### `def tap(value: 'T', side_effect: 'Callable[[T], Any]') -> 'T'`

Invoke ``side_effect(value)`` and return ``value`` for fluent pipelines.

### `def throttle(min_interval: 'float', *, clock: 'Callable[[], float]' = <built-in function monotonic>) -> 'Callable[[Callable[P, R]], Callable[P, R | None]]'`

Limit calls to at most once per ``min_interval`` seconds, returning ``None`` if skipped.

Raises:
    ValueError: If ``min_interval <= 0``.

## `codevault.iterators`

Lazy iterator and stream processing utilities.

### `def accumulate_iter(iterable: 'Iterable[T]', func: 'Callable[[Any, T], Any] | None' = None, *, initial: 'Any' = <UNSET>) -> 'Iterator[Any]'`

Yield accumulated results over ``iterable`` using ``func`` (defaulting to addition).

Example:
    >>> list(accumulate_iter([1, 2, 3, 4]))
    [1, 3, 6, 10]

### `def batched(iterable: 'Iterable[T]', n: 'int') -> 'Iterator[tuple[T, ...]]'`

Yield successive ``n``-sized tuples from ``iterable`` (Python 3.10+ compatible).

Raises:
    ValueError: If ``n < 1``.

Example:
    >>> list(batched(range(5), 2))
    [(0, 1), (2, 3), (4,)]

### `def chunked_by_predicate(iterable: 'Iterable[T]', predicate: 'Callable[[T], bool]') -> 'Iterator[list[T]]'`

Yield consecutive non-empty lists of items where ``predicate(item)`` is true.

### `def consume(iterable: 'Iterable[T]', n: 'int | None' = None) -> 'None'`

Advance ``iterable`` by ``n`` items, or exhaust it completely if ``n is None``.

### `def count_iter(iterable: 'Iterable[T]', predicate: 'Callable[[T], bool] | None' = None) -> 'int'`

Count items in ``iterable`` (or items matching ``predicate``) in constant memory.

Example:
    >>> count_iter(range(10), lambda x: x % 2 == 0)
    5

### `def count_true(iterable: 'Iterable[Any]') -> 'int'`

Count truthy items in ``iterable`` in constant memory.

### `def cycle_n(iterable: 'Iterable[T]', n: 'int') -> 'Iterator[T]'`

Lazily repeat ``iterable`` ``n`` times (works safely on single-use generators).

Raises:
    ValueError: If ``n < 0``.

Example:
    >>> list(cycle_n((x for x in [1, 2]), 3))
    [1, 2, 1, 2, 1, 2]

### `def deduplicate_iter(iterable: 'Iterable[T]', *, key: 'Callable[[T], Hashable] | None' = None) -> 'Iterator[T]'`

Lazily yield items from ``iterable``, skipping previously seen keys.

Example:
    >>> list(deduplicate_iter([1, 2, 1, 3, 2]))
    [1, 2, 3]

### `def drop_until(iterable: 'Iterable[T]', predicate: 'Callable[[T], bool]') -> 'Iterator[T]'`

Skip items until ``predicate(item)`` becomes true, then yield that item and all remaining.

### `def first(iterable: 'Iterable[T]', *, predicate: 'Callable[[T], bool] | None' = None, default: 'T | None' = None) -> 'T | None'`

Return the first element of ``iterable`` matching ``predicate``, or ``default``.

### `def first_where(iterable: 'Iterable[T]', predicate: 'Callable[[T], bool]', *, default: 'T | None' = None) -> 'T | None'`

Return the first item in ``iterable`` matching ``predicate``, or ``default``.

### `def interleave(*iterables: 'Iterable[T]') -> 'Iterator[T]'`

Yield elements from ``iterables`` in round-robin order until all are exhausted.

Example:
    >>> list(interleave([1, 2, 3], [10, 20]))
    [1, 10, 2, 20, 3]

### `def iter_non_empty_lines(lines: 'Iterable[str]', *, strip: 'bool' = True) -> 'Iterator[str]'`

Lazily yield non-empty lines from ``lines``, optionally stripping whitespace.

### `def nth_item(iterable: 'Iterable[T]', n: 'int', *, default: 'T | None' = None) -> 'T | None'`

Return the 0-based ``n``-th element of ``iterable``, or ``default`` if shorter.

Raises:
    ValueError: If ``n < 0``.

### `def pad_iter(iterable: 'Iterable[T]', min_length: 'int', *, fillvalue: 'U | None' = None) -> 'Iterator[T | U | None]'`

Yield items from ``iterable`` and pad with ``fillvalue`` to at least ``min_length``.

Raises:
    ValueError: If ``min_length < 0``.

Example:
    >>> list(pad_iter([1, 2], 4, fillvalue=0))
    [1, 2, 0, 0]

### `def pairwise_iter(iterable: 'Iterable[T]') -> 'Iterator[tuple[T, T]]'`

Yield successive overlapping pairs ``(a, b), (b, c), ...`` from ``iterable``.

Example:
    >>> list(pairwise_iter([1, 2, 3, 4]))
    [(1, 2), (2, 3), (3, 4)]

### `class peekable(iterable: 'Iterable[T]') -> 'None'`

Iterator wrapper allowing single-step or multi-step lookahead without advancing.

Example:
    >>> it = peekable([1, 2, 3])
    >>> it.peek()
    1
    >>> list(it)
    [1, 2, 3]

- **`peek(self, default: 'object' = <UNSET>) -> 'T | object'`**: Return the next item without consuming it, or ``default`` if exhausted.

### `def repeat_each(iterable: 'Iterable[T]', times: 'int') -> 'Iterator[T]'`

Lazily yield each item from ``iterable`` repeated ``times`` times.

Raises:
    ValueError: If ``times < 0``.

Example:
    >>> list(repeat_each(["a", "b"], 2))
    ['a', 'a', 'b', 'b']

### `def skip_none(iterable: 'Iterable[T | None]') -> 'Iterator[T]'`

Lazily yield items from ``iterable`` that are not ``None``.

### `def split_after(iterable: 'Iterable[T]', predicate: 'Callable[[T], bool]') -> 'Iterator[list[T]]'`

Split ``iterable`` into sublists, ending each group immediately after ``predicate`` matches.

Example:
    >>> list(split_after([1, 0, 2, 3, 0, 4], lambda x: x == 0))
    [[1, 0], [2, 3, 0], [4]]

### `def split_before(iterable: 'Iterable[T]', predicate: 'Callable[[T], bool]') -> 'Iterator[list[T]]'`

Split ``iterable`` into sublists, starting a new group before ``predicate`` matches.

Example:
    >>> list(split_before([1, 2, 0, 3, 0, 4], lambda x: x == 0))
    [[1, 2], [0, 3], [0, 4]]

### `def take(iterable: 'Iterable[T]', n: 'int') -> 'list[T]'`

Return the first ``n`` items from ``iterable`` as a list.

Raises:
    ValueError: If ``n < 0``.

### `def take_every_n(iterable: 'Iterable[T]', n: 'int') -> 'Iterator[T]'`

Lazily yield every ``n``-th item from ``iterable`` starting at index 0.

Raises:
    ValueError: If ``n < 1``.

### `def window_iter(iterable: 'Iterable[T]', size: 'int', *, step: 'int' = 1) -> 'Iterator[tuple[T, ...]]'`

Lazily yield overlapping or strided tuples of ``size`` elements with stride ``step``.

Raises:
    ValueError: If ``size < 1`` or ``step < 1``.

Example:
    >>> list(window_iter([1, 2, 3, 4, 5], 3, step=2))
    [(1, 2, 3), (3, 4, 5)]

### `def zip_longest_fill(*iterables: 'Iterable[Any]', fillvalue: 'Any' = None) -> 'Iterator[tuple[Any, ...]]'`

Zip ``iterables`` until the longest is exhausted, padding shorter ones with ``fillvalue``.

## `codevault.numbers`

Numeric and mathematical helper utilities.

### `def angle_between_vectors(a: 'Sequence[float]', b: 'Sequence[float]') -> 'float'`

Return the angle in radians between non-zero vectors *a* and *b*.

### `def approx_equal(a: 'float', b: 'float', *, rel_tol: 'float' = 1e-09, abs_tol: 'float' = 0.0) -> 'bool'`

Return ``True`` if ``a`` and ``b`` are close using ``math.isclose``.

### `def average_or_zero(values: 'Iterable[float]') -> 'float'`

Return the arithmetic mean of ``values``, or ``0.0`` if ``values`` is empty.

### `def break_even_units(fixed_cost: 'float', price_per_unit: 'float', variable_cost_per_unit: 'float') -> 'float'`

Return the break-even sales volume in units.

### `def cagr(start_value: 'float', end_value: 'float', periods: 'int') -> 'float'`

Return the compound annual growth rate over *periods*.

### `def chebyshev_distance(a: 'Sequence[float]', b: 'Sequence[float]') -> 'float'`

Compute the L-infinity (Chebyshev) distance between two equal-length sequences.

Raises:
    ValueError: If ``a`` and ``b`` have different lengths.

### `def circle_area(radius: 'float') -> 'float'`

Return the area of a circle with non-negative *radius*.

### `def circle_circumference(radius: 'float') -> 'float'`

Return the circumference of a circle with non-negative *radius*.

### `def clamp(value: 'TNum', min_value: 'TNum', max_value: 'TNum') -> 'TNum'`

Clamp ``value`` to the inclusive interval ``[min_value, max_value]``.

Raises:
    ValueError: If ``min_value > max_value``.

Example:
    >>> clamp(15, 0, 10)
    10

### `def clamp_angle_360(degrees: 'float') -> 'float'`

Normalize any angle in degrees into the half-open interval ``[0.0, 360.0)``.

### `def clamp_max(value: 'TNum', maximum: 'TNum') -> 'TNum'`

Return ``value`` if ``value <= maximum``, otherwise ``maximum``.

### `def clamp_min(value: 'TNum', minimum: 'TNum') -> 'TNum'`

Return ``value`` if ``value >= minimum``, otherwise ``minimum``.

### `def clamp_non_negative(value: 'TNum') -> 'TNum'`

Return ``value`` if ``>= 0``, otherwise zero of the same numeric type.

### `def clamp_non_zero(value: 'float', *, epsilon: 'float' = 1e-12) -> 'float'`

Return ``value`` if ``abs(value) >= epsilon``, else ``copysign(epsilon, value)``.

Raises:
    ValueError: If ``epsilon <= 0``.

### `def clamp_unit(value: 'float') -> 'float'`

Clamp ``value`` to the closed unit interval ``[0.0, 1.0]``.

Example:
    >>> clamp_unit(1.25), clamp_unit(-0.5)
    (1.0, 0.0)

### `def clamp_unit_signed(value: 'float') -> 'float'`

Clamp ``value`` to the closed signed unit interval ``[-1.0, 1.0]``.

### `def combinations_count(n: 'int', k: 'int') -> 'int'`

Return the binomial coefficient ``n choose k``.

Raises:
    ValueError: If ``n < 0`` or ``k < 0``.

Example:
    >>> combinations_count(5, 2)
    10

### `def compound_interest(principal: 'float', rate: 'float', periods: 'int') -> 'float'`

Return final amount after *periods* compounding intervals at *rate*.

### `def cone_volume(radius: 'float', height: 'float') -> 'float'`

Return the volume of a right circular cone.

### `def covariance_population(xs: 'Sequence[float]', ys: 'Sequence[float]') -> 'float'`

Return the population covariance of equal-length sequences *xs* and *ys*.

### `def cross_product_3d(a: 'Sequence[float]', b: 'Sequence[float]') -> 'tuple[float, float, float]'`

Return the 3D cross product of 3-element vectors *a* and *b*.

### `def cube_root(value: 'float') -> 'float'`

Return the real cube root of ``value``, preserving negative signs.

### `def cylinder_volume(radius: 'float', height: 'float') -> 'float'`

Return the volume of a right circular cylinder.

### `def deg_to_rad(degrees: 'float') -> 'float'`

Convert *degrees* to radians.

### `def degrees_to_radians(degrees: 'float') -> 'float'`

Convert an angle from degrees to radians.

### `def delta_series(values: 'Sequence[float]') -> 'list[float]'`

Return consecutive differences ``[values[i] - values[i - 1]]`` for ``i >= 1``.

Example:
    >>> delta_series([10, 15, 12, 20])
    [5.0, -3.0, 8.0]

### `def digital_root(n: 'int') -> 'int'`

Return the single-digit digital root of non-negative integer ``n``.

Raises:
    ValueError: If ``n < 0``.

### `def discount_present_value(future_value: 'float', rate: 'float', periods: 'int') -> 'float'`

Return the present value of *future_value* discounted over *periods* at *rate*.

### `def dot_product(a: 'Sequence[float]', b: 'Sequence[float]') -> 'float'`

Compute the dot product of two equal-length numeric sequences.

Raises:
    ValueError: If ``a`` and ``b`` have different lengths.

Example:
    >>> dot_product([1, 2, 3], [4, 5, 6])
    32.0

### `def euclidean_distance(a: 'Sequence[float]', b: 'Sequence[float]') -> 'float'`

Compute the Euclidean distance between two equal-length numeric sequences.

Raises:
    ValueError: If ``a`` and ``b`` have different lengths.

Example:
    >>> euclidean_distance([0, 0], [3, 4])
    5.0

### `def factorial(n: 'int') -> 'int'`

Compute ``n!`` for a non-negative integer ``n``.

Raises:
    ValueError: If ``n`` is negative.

Example:
    >>> factorial(5)
    120

### `def fibonacci(n: 'int') -> 'int'`

Return the ``n``-th Fibonacci number iteratively (``fibonacci(0) == 0``).

Raises:
    ValueError: If ``n < 0``.

### `def gcd(*values: 'int') -> 'int'`

Compute the greatest common divisor of one or more integers.

Raises:
    ValueError: If no integers are provided.

Example:
    >>> gcd(24, 36, 60)
    12

### `def geometric_mean(values: 'Iterable[float]') -> 'float'`

Return the geometric mean of positive numbers in ``values``.

Raises:
    ValueError: If ``values`` is empty or contains non-positive numbers.

Example:
    >>> geometric_mean([4.0, 9.0])
    6.0

### `def geometric_series_sum(first: 'float', ratio: 'float', terms: 'int') -> 'float'`

Return the sum of the first ``terms`` of a geometric series.

Raises:
    ValueError: If ``terms < 0``.

### `def gross_margin(revenue: 'float', cost: 'float') -> 'float'`

Return the gross margin ratio ``(revenue - cost) / revenue``.

### `def harmonic_mean(values: 'Iterable[float]') -> 'float'`

Return the harmonic mean of non-negative numbers in ``values``.

Raises:
    ValueError: If ``values`` is empty or contains negative numbers.

Example:
    >>> harmonic_mean([2.0, 6.0])
    3.0

### `def harmonic_series(n: 'int') -> 'float'`

Return the ``n``-th harmonic number ``sum(1 / k for k in 1..n)``.

Raises:
    ValueError: If ``n < 0``.

### `def human_int(value: 'int', *, decimals: 'int' = 1) -> 'str'`

Format an integer in compact notation (e.g. ``1500 -> '1.5K'``).

Raises:
    ValueError: If ``decimals < 0``.

Example:
    >>> human_int(1500)
    '1.5K'

### `def iqr(values: 'Iterable[float]') -> 'float'`

Return the interquartile range (Q3 - Q1) of ``values``.

Raises:
    ValueError: If ``values`` is empty.

Example:
    >>> iqr([1, 2, 3, 4, 5])
    2.0

### `def is_between_exclusive(value: 'float', low: 'float', high: 'float') -> 'bool'`

Return ``True`` if ``low < value < high``.

### `def is_close_zero(value: 'float', *, abs_tol: 'float' = 1e-09) -> 'bool'`

Return ``True`` if ``abs(value) <= abs_tol``.

Raises:
    ValueError: If ``abs_tol < 0``.

### `def is_coprime(a: 'int', b: 'int') -> 'bool'`

Return ``True`` if integers ``a`` and ``b`` are coprime (``gcd(|a|, |b|) == 1``).

### `def is_divisible(n: 'int', divisor: 'int') -> 'bool'`

Return ``True`` if ``n`` is evenly divisible by ``divisor`` (false for ``0``).

### `def is_divisible_by(value: 'int', divisor: 'int') -> 'bool'`

Return True if *divisor* is non-zero and *value* is divisible by *divisor*.

### `def is_divisible_by_all(value: 'int', divisors: 'Iterable[int]') -> 'bool'`

Return True if *value* is divisible by every divisor in *divisors*.

### `def is_even(n: 'int') -> 'bool'`

Return ``True`` if integer ``n`` is divisible by 2.

### `def is_even_int(value: 'object') -> 'bool'`

Return ``True`` if ``value`` is an even ``int`` (excluding ``bool``).

### `def is_finite_number(value: 'object') -> 'bool'`

Return ``True`` if ``value`` is a finite ``int`` or ``float`` (excluding ``bool``).

### `def is_integer_value(value: 'object') -> 'bool'`

Return ``True`` if ``value`` is an ``int`` (non-bool) or finite whole ``float``.

### `def is_multiple_of_any(value: 'int', divisors: 'Iterable[int]') -> 'bool'`

Return True if *value* is divisible by any non-zero divisor in *divisors*.

### `def is_non_negative(value: 'float') -> 'bool'`

Return True if *value* >= 0.

### `def is_non_positive(value: 'object') -> 'bool'`

Return ``True`` if ``value`` is a finite ``int`` or ``float`` <= 0 (excluding ``bool``).

### `def is_odd(n: 'int') -> 'bool'`

Return ``True`` if integer ``n`` is not divisible by 2.

### `def is_odd_or_negative(n: 'int') -> 'bool'`

Return ``True`` if integer ``n`` is odd or strictly negative.

### `def is_perfect_cube(n: 'int') -> 'bool'`

Return ``True`` if integer ``n`` is a perfect cube (including negative cubes).

### `def is_perfect_square(n: 'int') -> 'bool'`

Return ``True`` if ``n`` is a non-negative perfect square.

### `def is_power_of_ten(n: 'int') -> 'bool'`

Return ``True`` if positive integer ``n`` is an exact power of 10.

### `def is_power_of_two(n: 'int') -> 'bool'`

Return ``True`` if positive integer ``n`` is an exact power of two.

### `def is_prime(n: 'int') -> 'bool'`

Return ``True`` if integer ``n`` is prime, ``False`` otherwise.

Example:
    >>> is_prime(17)
    True

### `def is_strictly_between(value: 'float', low: 'float', high: 'float') -> 'bool'`

Return True if *low* < *value* < *high*.

### `def is_strictly_positive(value: 'object') -> 'bool'`

Return ``True`` if ``value`` is a finite ``int`` or ``float`` > 0 (excluding ``bool``).

### `def is_within_inclusive(value: 'float', low: 'float', high: 'float') -> 'bool'`

Return True if *low* <= *value* <= *high*.

### `def is_within_percent(actual: 'float', expected: 'float', percent: 'float') -> 'bool'`

Return ``True`` if ``actual`` is within ``percent``% of ``expected``.

Raises:
    ValueError: If ``percent < 0``.

### `def is_within_tolerance(actual: 'float', expected: 'float', tolerance: 'float') -> 'bool'`

Return ``True`` if ``abs(actual - expected) <= tolerance``.

Raises:
    ValueError: If ``tolerance < 0``.

### `def lcm(*values: 'int') -> 'int'`

Compute the least common multiple of one or more integers.

Raises:
    ValueError: If no integers are provided.

Example:
    >>> lcm(4, 6, 10)
    60

### `def lerp(start: 'float', end: 'float', t: 'float', *, clamp_t: 'bool' = False) -> 'float'`

Linearly interpolate between ``start`` and ``end`` at factor ``t``.

Example:
    >>> lerp(10.0, 20.0, 0.25)
    12.5

### `def linear_interpolate_series(values: 'Sequence[float]', steps: 'int') -> 'list[float]'`

Insert ``steps`` evenly spaced points between each consecutive pair in ``values``.

Raises:
    ValueError: If ``steps < 0``.

### `def manhattan_distance(a: 'Sequence[float]', b: 'Sequence[float]') -> 'float'`

Compute the L1 (Manhattan) distance between two equal-length numeric sequences.

Raises:
    ValueError: If ``a`` and ``b`` have different lengths.

### `def matrix_add(a: 'Sequence[Sequence[float]]', b: 'Sequence[Sequence[float]]') -> 'list[list[float]]'`

Return the element-wise sum of two same-shaped 2D matrices.

### `def matrix_determinant_2x2(matrix: 'Sequence[Sequence[float]]') -> 'float'`

Return the determinant of a 2x2 *matrix*.

### `def matrix_frobenius_norm(matrix: 'Sequence[Sequence[float]]') -> 'float'`

Return the Frobenius norm of a 2D *matrix*.

### `def matrix_identity(size: 'int') -> 'list[list[float]]'`

Return a *size* x *size* identity matrix.

### `def matrix_is_symmetric(matrix: 'Sequence[Sequence[float]]') -> 'bool'`

Return True if square 2D *matrix* equals its transpose.

### `def matrix_multiply(a: 'Sequence[Sequence[float]]', b: 'Sequence[Sequence[float]]') -> 'list[list[float]]'`

Return the matrix product of 2D matrices *a* and *b*.

### `def matrix_scale(matrix: 'Sequence[Sequence[float]]', scalar: 'float') -> 'list[list[float]]'`

Return *matrix* multiplied element-wise by *scalar*.

### `def matrix_trace(matrix: 'Sequence[Sequence[float]]') -> 'float'`

Return the sum of the main diagonal of a square 2D *matrix*.

### `def matrix_transpose(matrix: 'Sequence[Sequence[float]]') -> 'list[list[float]]'`

Return the transpose of a rectangular 2D *matrix*.

### `def mean(values: 'Sequence[float]') -> 'float'`

Return the arithmetic mean of ``values``.

Raises:
    ValueError: If ``values`` is empty.

Example:
    >>> mean([2, 4, 6])
    4.0

### `def mean_absolute_deviation(values: 'Iterable[float]') -> 'float'`

Return the mean absolute deviation around the arithmetic mean.

Raises:
    ValueError: If ``values`` is empty.

### `def median(values: 'Sequence[float]') -> 'float'`

Return the median (middle value) of ``values``.

Raises:
    ValueError: If ``values`` is empty.

Example:
    >>> median([10, 30, 20, 40])
    25.0

### `def midrange(values: 'Iterable[float]') -> 'float'`

Return ``(min(values) + max(values)) / 2``.

Raises:
    ValueError: If ``values`` is empty.

### `def moving_average(values: 'Sequence[float]', window: 'int') -> 'list[float]'`

Compute the simple moving average over ``values`` with window size ``window``.

Raises:
    ValueError: If ``window <= 0`` or ``window > len(values)`` (when ``values`` is non-empty).

Example:
    >>> moving_average([1, 2, 3, 4, 5], 3)
    [2.0, 3.0, 4.0]

### `def moving_median(values: 'Sequence[float]', window: 'int') -> 'list[float]'`

Return sliding-window medians of size ``window`` over ``values``.

Raises:
    ValueError: If ``window < 1`` or ``window > len(values)``.

### `def moving_sum(values: 'Sequence[float]', window: 'int') -> 'list[float]'`

Return sliding-window sums of *values* with window size *window*.

### `def net_present_value(rate: 'float', cashflows: 'Sequence[float]') -> 'float'`

Return the Net Present Value (NPV) of *cashflows* at discount *rate*.

### `def next_power_of_two(n: 'int') -> 'int'`

Return the smallest power of two ``>= n`` (minimum ``1``).

### `def normalize_l2(values: 'Sequence[float]') -> 'list[float]'`

Return the L2-normalized unit vector for ``values``.

Raises:
    ValueError: If ``values`` is empty or has zero norm.

### `def normalize_range(values: 'Sequence[float]', *, low: 'float' = 0.0, high: 'float' = 1.0) -> 'list[float]'`

Scale ``values`` linearly into ``[low, high]`` using min-max normalization.

Constant sequences map all items to ``low``.

Raises:
    ValueError: If ``low > high``.

Example:
    >>> normalize_range([10, 20, 30])
    [0.0, 0.5, 1.0]

### `def parse_human_number(text: 'str') -> 'float'`

Parse a compact number string such as ``'1.5K'`` or ``'2M'`` into a float.

Raises:
    ValueError: If ``text`` does not match a valid compact number format.

Example:
    >>> parse_human_number("2.5M")
    2500000.0

### `def pearson_correlation(xs: 'Sequence[float]', ys: 'Sequence[float]') -> 'float'`

Return the Pearson correlation coefficient of *xs* and *ys*.

### `def percent_change(old: 'float', new: 'float') -> 'float'`

Return percentage change ``((new - old) / abs(old)) * 100``.

Raises:
    ValueError: If ``old == 0``.

### `def percentage(part: 'float', whole: 'float', *, decimals: 'int' = 2, default: 'float' = 0.0) -> 'float'`

Calculate ``(part / whole) * 100`` rounded to ``decimals`` places.

Returns ``default`` when ``whole`` is zero.

Example:
    >>> percentage(3, 8)
    37.5

### `def percentile(values: 'Sequence[float]', q: 'float') -> 'float'`

Compute the ``q``-th percentile (0 <= q <= 100) using linear interpolation.

Raises:
    ValueError: If ``values`` is empty or ``q`` is outside ``[0, 100]``.

Example:
    >>> percentile([10, 20, 30, 40], 50)
    25.0

### `def permutations_count(n: 'int', k: 'int') -> 'int'`

Return the number of ``k``-permutations of ``n`` items.

Raises:
    ValueError: If ``n < 0`` or ``k < 0``.

Example:
    >>> permutations_count(5, 2)
    20

### `def prime_factors(n: 'int') -> 'list[int]'`

Return the prime factorization of integer ``n >= 1`` in ascending order.

Raises:
    ValueError: If ``n < 1``.

Example:
    >>> prime_factors(360)
    [2, 2, 2, 3, 3, 5]

### `def product(values: 'Iterable[float]') -> 'float'`

Return the product of all numbers in ``values`` (``1.0`` for empty).

### `def rad_to_deg(radians: 'float') -> 'float'`

Convert *radians* to degrees.

### `def radians_to_degrees(radians: 'float') -> 'float'`

Convert an angle from radians to degrees.

### `def reciprocal(value: 'float') -> 'float'`

Return ``1.0 / value``, raising ``ValueError`` if ``value == 0``.

### `def remap_range(value: 'float', in_min: 'float', in_max: 'float', out_min: 'float', out_max: 'float', *, clamped: 'bool' = False) -> 'float'`

Linearly map ``value`` from ``[in_min, in_max]`` to ``[out_min, out_max]``.

Set ``clamped=True`` to clamp the interpolation factor to ``[0.0, 1.0]``.

Raises:
    ValueError: If ``in_min == in_max``.

Example:
    >>> remap_range(5.0, 0.0, 10.0, 100.0, 200.0)
    150.0

### `def rms(values: 'Iterable[float]') -> 'float'`

Return the root mean square of ``values``.

Raises:
    ValueError: If ``values`` is empty.

### `def roi(gain: 'float', cost: 'float') -> 'float'`

Return Return on Investment ``(gain - cost) / cost``.

### `def round_half_up(value: 'int | float | Decimal', decimals: 'int' = 0) -> 'Decimal'`

Round a number using standard half-up rounding via ``Decimal``.

Args:
    value: Numeric value to round.
    decimals: Number of decimal places (can be negative for tens, hundreds, etc.).

Example:
    >>> round_half_up(2.345, 2)
    Decimal('2.35')

### `def round_to_nearest(value: 'float', step: 'float') -> 'float'`

Round ``value`` to the nearest multiple of positive ``step``.

Raises:
    ValueError: If ``step <= 0``.

### `def round_to_step(value: 'float', step: 'float') -> 'float'`

Snap ``value`` to the nearest multiple of positive ``step``.

### `def rule_of_72(annual_rate_pct: 'float') -> 'float'`

Estimate years to double an investment at *annual_rate_pct* (e.g. 8 for 8%).

### `def running_total(values: 'Iterable[float]') -> 'list[float]'`

Return cumulative prefix sums for ``values`` as floats.

Example:
    >>> running_total([1, 2, 3, 4])
    [1.0, 3.0, 6.0, 10.0]

### `def safe_divide(numerator: 'float', denominator: 'float', *, default: 'float' = 0.0) -> 'float'`

Divide ``numerator`` by ``denominator``, returning ``default`` if denominator is zero.

Example:
    >>> safe_divide(10, 0, default=-1.0)
    -1.0

### `def shannon_entropy(probabilities: 'Sequence[float]') -> 'float'`

Return Shannon entropy (base 2) of a discrete probability distribution.

### `def sign(value: 'float') -> 'int'`

Return ``-1`` if ``value < 0``, ``1`` if ``value > 0``, or ``0`` if ``value == 0``.

Raises:
    ValueError: If ``value`` is NaN.

Example:
    >>> sign(-3.5), sign(0.0), sign(42)
    (-1, 0, 1)

### `def sign_changes(values: 'Sequence[float]') -> 'int'`

Count how many times non-zero values in ``values`` flip sign.

Zeros are ignored when tracking sign transitions.

Example:
    >>> sign_changes([1, -2, 0, -3, 4])
    2

### `def sign_value(value: 'float') -> 'int'`

Return ``-1`` if ``value < 0``, ``1`` if ``value > 0``, else ``0``.

### `def simple_interest(principal: 'float', rate: 'float', periods: 'int') -> 'float'`

Return simple interest earned over *periods* at *rate*.

### `def softmax(values: 'Sequence[float]') -> 'list[float]'`

Return numerically stable softmax probabilities for *values*.

### `def sphere_surface_area(radius: 'float') -> 'float'`

Return the surface area of a sphere with non-negative *radius*.

### `def sphere_volume(radius: 'float') -> 'float'`

Return the volume of a sphere with non-negative *radius*.

### `def stddev(values: 'Sequence[float]', *, sample: 'bool' = True) -> 'float'`

Return the sample (or population when ``sample=False``) standard deviation.

Raises:
    ValueError: If ``values`` is empty or has fewer than 2 items when ``sample=True``.

Example:
    >>> round(stddev([2, 4, 4, 4, 5, 5, 7, 9], sample=False), 2)
    2.0

### `def stddev_population(values: 'Sequence[float]') -> 'float'`

Return the population standard deviation of *values*.

### `def sum_of_squares(values: 'Iterable[float]') -> 'float'`

Return the sum of squares of all numbers in ``values``.

### `def sum_positives(values: 'Iterable[float]') -> 'float'`

Return the sum of all strictly positive numbers in ``values``.

### `def triangle_area_heron(a: 'float', b: 'float', c: 'float') -> 'float'`

Return the area of a triangle with side lengths *a*, *b*, *c* using Heron's formula.

### `def triangular_number(n: 'int') -> 'int'`

Return the ``n``-th triangular number ``n * (n + 1) // 2``.

Raises:
    ValueError: If ``n < 0``.

### `def variance(values: 'Sequence[float]', *, sample: 'bool' = True) -> 'float'`

Return sample (or population when ``sample=False``) variance of ``values``.

### `def variance_population(values: 'Sequence[float]') -> 'float'`

Return the population variance of *values*.

### `def vector_norm(values: 'Sequence[float]') -> 'float'`

Return the Euclidean L2 norm of *values*.

### `def vector_normalize(values: 'Sequence[float]') -> 'list[float]'`

Return the unit vector in the direction of *values*.

### `def weighted_average(values: 'Sequence[float]', weights: 'Sequence[float]') -> 'float'`

Compute the weighted arithmetic mean of ``values`` using ``weights``.

Raises:
    ValueError: If lengths mismatch, inputs are empty, or weight sum is zero.

Example:
    >>> weighted_average([80, 90], [0.25, 0.75])
    87.5

### `def weighted_sum(values: 'Sequence[float]', weights: 'Sequence[float]') -> 'float'`

Compute the weighted sum of ``values`` and ``weights``.

Raises:
    ValueError: If ``values`` and ``weights`` have different lengths.

### `def wrap_int_range(value: 'int', low: 'int', high: 'int') -> 'int'`

Wrap integer ``value`` modularly into the inclusive interval ``[low, high]``.

Raises:
    ValueError: If ``low > high``.

### `def z_score(value: 'float', mean: 'float', stddev: 'float') -> 'float'`

Return the standard z-score of *value* given *mean* and *stddev*.

## `codevault.paths`

Filesystem and path manipulation utilities.

### `def atomic_write_bytes(path: 'str | Path', data: 'bytes') -> 'Path'`

Write ``data`` atomically via a same-directory temp file and ``os.replace``.

### `def atomic_write_text(path: 'str | Path', text: 'str', *, encoding: 'str' = 'utf-8') -> 'Path'`

Write ``text`` atomically to ``path`` using UTF-8 (or specified encoding).

### `def backup_file(path: 'str | Path', *, suffix: 'str' = '.bak') -> 'Path'`

Create a collision-safe backup copy of ``path`` preserving metadata.

If ``<name><suffix>`` already exists, appends ``.1``, ``.2``, etc.

Raises:
    FileNotFoundError: If ``path`` does not exist or is not a file.
    ValueError: If ``suffix`` is empty.

### `def change_extension(path: 'str | Path', new_extension: 'str') -> 'Path'`

Return ``Path(path)`` with its final suffix replaced by ``new_extension``.

### `def copy_file_atomic(src: 'str | Path', dst: 'str | Path', *, overwrite: 'bool' = True) -> 'Path'`

Atomically copy file ``src`` to ``dst`` via a temporary file in ``dst``'s directory.

Raises:
    FileNotFoundError: If ``src`` does not exist or is not a file.
    FileExistsError: If ``dst`` exists and ``overwrite=False``.

### `def count_files(root: 'str | Path', *, pattern: 'str' = '*', recursive: 'bool' = True) -> 'int'`

Count files under ``root`` matching ``pattern``.

### `def dir_size_bytes(root: 'str | Path', *, follow_symlinks: 'bool' = False) -> 'int'`

Compute total byte size of all regular files recursively inside ``root``.

### `def ensure_dir(path: 'str | Path') -> 'Path'`

Create directory ``path`` and any missing parents idempotently, returning a ``Path``.

### `def ensure_extension(path: 'str | Path', extension: 'str') -> 'Path'`

Return ``Path(path)`` with ``extension`` appended if its suffix differs.

### `def ensure_parent_dir(file_path: 'str | Path') -> 'Path'`

Create parent directories for ``file_path`` if missing and return ``Path(file_path)``.

### `def file_extension(path: 'str | Path', *, lowercase: 'bool' = True) -> 'str'`

Return the final file extension (including leading dot) for ``path``.

### `def file_name_without_ext(path: 'str | Path') -> 'str'`

Return the filename stem with all compound extensions removed.

### `def file_sha256(path: 'str | Path', *, chunk_size: 'int' = 65536) -> 'str'`

Compute the hexadecimal SHA-256 digest of a file using streaming reads.

### `def file_size_bytes(path: 'str | Path') -> 'int'`

Return the size in bytes of file ``path``.

Raises:
    FileNotFoundError: If ``path`` does not exist or is not a file.

### `def file_stem(path: 'str | Path') -> 'str'`

Return the final path component without its last suffix.

### `def find_files(root: 'str | Path', *, pattern: 'str' = '*', extensions: 'Iterable[str] | None' = None, recursive: 'bool' = True) -> 'list[Path]'`

Find files under ``root`` matching ``pattern`` and optional ``extensions`` sorted by path.

Args:
    root: Directory to search.
    pattern: Glob pattern (e.g. ``"*"``, ``"test_*.py"``).
    extensions: Optional case-insensitive extensions (with or without leading dot).
    recursive: Whether to search subdirectories recursively.

### `def has_any_suffix(path: 'str | Path') -> 'bool'`

Return True if *path* has a non-empty file suffix.

### `def has_extension(path: 'str | Path', *extensions: 'str') -> 'bool'`

Return ``True`` if ``path`` ends with any of ``extensions`` (case-insensitive).

### `def has_parent_dir(path: 'str | Path') -> 'bool'`

Return ``True`` if ``path`` includes an explicit parent directory component.

### `def is_absolute_path(path: 'str | Path') -> 'bool'`

Return True if *path* is an absolute filesystem path.

### `def is_dotfile(path: 'str | Path') -> 'bool'`

Return True if *path* has a filename starting with a dot (excluding ``.`` and ``..``).

### `def is_empty_dir(path: 'str | Path') -> 'bool'`

Return ``True`` if ``path`` is an existing directory containing no entries.

### `def is_empty_file(path: 'str | Path') -> 'bool'`

Return ``True`` if ``path`` exists as a regular file with 0 bytes.

### `def is_existing_dir(path: 'str | Path') -> 'bool'`

Return ``True`` if ``path`` exists and is a directory.

### `def is_existing_file(path: 'str | Path') -> 'bool'`

Return ``True`` if ``path`` exists and is a regular file.

### `def is_hidden_path(path: 'str | Path') -> 'bool'`

Return ``True`` if ``path``'s filename starts with a dot (excluding ``.`` and ``..``).

### `def is_relative_path(path: 'str | Path') -> 'bool'`

Return ``True`` if ``path`` is a relative filesystem path.

### `def is_relative_subpath(path: 'str | Path', base: 'str | Path') -> 'bool'`

Return True if the resolved *path* is located inside resolved *base*.

### `def is_same_path(a: 'str | Path', b: 'str | Path') -> 'bool'`

Return ``True`` if ``a`` and ``b`` resolve to the same filesystem path.

### `def is_subpath(child: 'str | Path', parent: 'str | Path') -> 'bool'`

Return ``True`` if ``child`` resolves to ``parent`` or a descendant path inside it.

Example:
    >>> is_subpath("/var/log/app/out.log", "/var/log")
    True

### `def is_symlink_path(path: 'str | Path') -> 'bool'`

Return ``True`` if ``path`` exists as a symbolic link.

### `def is_within_size_limit(path: 'str | Path', max_bytes: 'int') -> 'bool'`

Return ``True`` if ``path`` is an existing file with size ``<= max_bytes``.

Raises:
    ValueError: If ``max_bytes < 0``.

### `def list_subdirs(root: 'str | Path', *, recursive: 'bool' = False) -> 'list[Path]'`

Return sorted subdirectory paths under ``root`` (or ``[]`` if ``root`` is not a dir).

### `def parent_dir_name(path: 'str | Path') -> 'str'`

Return the name of the immediate parent directory of ``path``.

### `def parent_path(path: 'str | Path') -> 'Path'`

Return the parent directory ``Path`` of ``path``.

### `def path_depth(path: 'str | Path') -> 'int'`

Return the number of components in ``path``.

### `def path_name(path: 'str | Path') -> 'str'`

Return the final filename or directory component of ``path``.

### `def read_bytes_range(path: 'str | Path', start: 'int', length: 'int') -> 'bytes'`

Read up to ``length`` bytes from ``path`` starting at byte offset ``start``.

Raises:
    ValueError: If ``start < 0`` or ``length < 0``.

### `def read_text_lines(path: 'str | Path', *, strip_empty: 'bool' = False, encoding: 'str' = 'utf-8') -> 'list[str]'`

Read lines from ``path`` without trailing newlines, optionally dropping blank lines.

### `def relative_to_safe(path: 'str | Path', base: 'str | Path') -> 'Path | None'`

Return ``path`` relative to ``base``, or ``None`` if ``path`` is outside ``base``.

### `def remove_empty_dirs(root: 'str | Path', *, remove_root: 'bool' = False) -> 'int'`

Recursively remove empty subdirectories under ``root`` bottom-up, returning count.

### `def safe_join(base_dir: 'str | Path', *parts: 'str | Path') -> 'Path'`

Join ``parts`` onto ``base_dir`` and ensure the resolved path stays inside ``base_dir``.

Raises:
    ValueError: If any component attempts path traversal outside ``base_dir``.

Example:
    >>> safe_join("/var/data", "uploads", "report.csv").name
    'report.csv'

### `def sanitize_filename(filename: 'str', *, replacement: 'str' = '_', max_length: 'int' = 255) -> 'str'`

Sanitize a filename by replacing unsafe characters and avoiding Windows reserved names.

Raises:
    ValueError: If ``max_length <= 0``.

### `def split_all_extensions(path: 'str | Path') -> 'tuple[str, str]'`

Split filename stem and full compound extension (e.g. ``'a.tar.gz' -> ('a', '.tar.gz')``).

Example:
    >>> split_all_extensions("backup/archive.tar.gz")
    ('archive', '.tar.gz')

### `def stem_name(path: 'str | Path') -> 'str'`

Return the final path component without its last suffix.

### `def temp_directory(*, prefix: 'str' = 'codevault-') -> 'Iterator[Path]'`

Create a temporary directory as a ``Path`` and remove it on context exit.

### `def touch_file(path: 'str | Path', *, exist_ok: 'bool' = True) -> 'Path'`

Create parent directories if missing and touch ``path``, returning a ``Path``.

### `def write_text_lines(path: 'str | Path', lines: 'Iterable[str]', *, encoding: 'str' = 'utf-8') -> 'Path'`

Atomically write ``lines`` separated by newlines (with trailing newline if non-empty).

## `codevault.serialization`

JSON and CSV serialization helpers.

### `def csv_to_dicts(text: 'str', *, delimiter: 'str' = ',', strip_whitespace: 'bool' = False) -> 'list[dict[str, str]]'`

Parse CSV text with a header row into a list of dictionaries.

Missing cells are returned as empty strings. Rows with more cells than the
header or duplicate header names raise ``csv.Error`` rather than returning
an invalid dictionary. When ``strip_whitespace`` is true, duplicate names
are checked after trimming.

Example:
    >>> csv_to_dicts("name,age\nAda,36\n")
    [{'name': 'Ada', 'age': '36'}]

### `def dicts_to_csv(rows: 'Sequence[Mapping[str, Any]]', *, fieldnames: 'Sequence[str] | None' = None, delimiter: 'str' = ',', lineterminator: 'str' = '\n') -> 'str'`

Serialize a sequence of mappings into a CSV string.

If ``fieldnames`` is omitted, keys are discovered in order of first appearance.
Explicit field names select columns in order and must be unique. Repeated
names raise ``csv.Error`` even when there are no rows.

### `def dump_dotenv(values: 'Mapping[str, Any]', *, sort_keys: 'bool' = True) -> 'str'`

Serialize a key-value mapping into ``.env`` format.

### `def dump_ini_str(sections: 'Mapping[str, Mapping[str, Any]]') -> 'str'`

Serialize ``{section: {key: value}}`` into INI configuration text.

### `def iter_csv_dicts(path: 'str | Path', *, delimiter: 'str' = ',', encoding: 'str' = 'utf-8', strip_whitespace: 'bool' = False) -> 'Iterator[dict[str, str]]'`

Lazily yield CSV rows as dictionaries using the header row.

Missing cells become empty strings. Extra cells or duplicate header names
raise ``csv.Error``. When ``strip_whitespace`` is true, surrounding
whitespace is removed from keys and values, matching :func:`csv_to_dicts`.

### `def iter_ndjson(path: 'str | Path', *, encoding: 'str' = 'utf-8') -> 'Iterator[Any]'`

Lazily yield parsed JSON values line-by-line from a newline-delimited JSON file.

### `def ndjson_dumps(items: 'Iterable[Any]', *, sort_keys: 'bool' = True) -> 'str'`

Serialize ``items`` as newline-delimited JSON (NDJSON) text with trailing newline.

### `def ndjson_loads(text: 'str') -> 'list[Any]'`

Parse newline-delimited JSON (NDJSON) text, skipping blank lines.

Example:
    >>> ndjson_loads('{"id": 1}\n{"id": 2}\n')
    [{'id': 1}, {'id': 2}]

### `def parse_dotenv(text: 'str') -> 'dict[str, str]'`

Parse ``KEY=VALUE`` lines from a ``.env`` configuration string.

Supports ``#`` comments, optional ``export `` prefixes, and quoted values.

Example:
    >>> parse_dotenv('APP_ENV=prod\nMSG="hello world" # comment')
    {'APP_ENV': 'prod', 'MSG': 'hello world'}

### `def parse_ini_str(text: 'str') -> 'dict[str, dict[str, str]]'`

Parse INI configuration text into ``{section: {key: value}}`` preserving key case.

### `def pretty_json(data: 'Any', *, indent: 'int' = 2, sort_keys: 'bool' = True) -> 'str'`

Serialize ``data`` to formatted JSON (supports ``datetime``, ``Path``, ``UUID``, etc.).

Example:
    >>> pretty_json({"b": 1, "a": 2}, indent=2)
    '{\n  "a": 2,\n  "b": 1\n}'

### `def read_csv(path: 'str | Path', *, delimiter: 'str' = ',', strip_whitespace: 'bool' = False, encoding: 'str' = 'utf-8') -> 'list[dict[str, str]]'`

Read CSV dictionaries, preserving line endings inside quoted fields.

Duplicate header names raise ``csv.Error``, including collisions after
trimming when ``strip_whitespace`` is enabled.

### `def read_dotenv(path: 'str | Path', *, encoding: 'str' = 'utf-8') -> 'dict[str, str]'`

Read and parse a ``.env`` file from ``path`` into a dictionary.

### `def read_json(path: 'str | Path', *, encoding: 'str' = 'utf-8') -> 'Any'`

Read and parse a JSON file from ``path``.

### `def read_ndjson(path: 'str | Path', *, encoding: 'str' = 'utf-8') -> 'list[Any]'`

Read and parse a newline-delimited JSON (NDJSON) file from ``path``.

### `def safe_json_loads(raw: 'str', *, default: 'Any' = None, expected_type: 'type[Any] | tuple[type[Any], ...] | None' = None) -> 'Any'`

Parse JSON safely, returning ``default`` on decode or type mismatch errors.

Example:
    >>> safe_json_loads('{"ok": true}', expected_type=dict)
    {'ok': True}
    >>> safe_json_loads("not json", default={})
    {}

### `def write_csv(path: 'str | Path', rows: 'Sequence[Mapping[str, Any]]', *, fieldnames: 'Sequence[str] | None' = None, delimiter: 'str' = ',', encoding: 'str' = 'utf-8') -> 'Path'`

Atomically write ``rows`` to ``path`` as a CSV file.

Duplicate field names raise ``csv.Error`` before the destination is changed.

### `def write_dotenv(path: 'str | Path', values: 'Mapping[str, Any]', *, sort_keys: 'bool' = True, encoding: 'str' = 'utf-8') -> 'Path'`

Atomically write ``values`` in ``.env`` format to ``path``.

### `def write_json(path: 'str | Path', data: 'Any', *, indent: 'int' = 2, sort_keys: 'bool' = True, encoding: 'str' = 'utf-8') -> 'Path'`

Atomically write ``data`` as pretty JSON to ``path``.

### `def write_ndjson(path: 'str | Path', items: 'Iterable[Any]', *, sort_keys: 'bool' = True, encoding: 'str' = 'utf-8') -> 'Path'`

Atomically write ``items`` to ``path`` in newline-delimited JSON format.

## `codevault.strings`

String and text manipulation utilities.

### `def abbreviate_words(text: 'str', *, max_words: 'int', suffix: 'str' = '...') -> 'str'`

Truncate ``text`` to at most ``max_words`` whitespace-separated words.

Raises:
    ValueError: If ``max_words < 0``.

### `def collapse_blank_lines(text: 'str', *, max_consecutive: 'int' = 1) -> 'str'`

Collapse runs of blank lines in ``text`` to at most ``max_consecutive`` empty lines.

Raises:
    ValueError: If ``max_consecutive < 0``.

Example:
    >>> collapse_blank_lines("a\n\n\n\nb")
    'a\n\nb'

### `def collapse_char(text: 'str', char: 'str') -> 'str'`

Collapse consecutive runs of single character ``char`` in ``text`` into one.

Raises:
    ValueError: If ``len(char) != 1``.

### `def collapse_whitespace(text: 'str') -> 'str'`

Collapse runs of whitespace to single spaces and strip leading/trailing space.

### `def common_lines(a: 'str', b: 'str') -> 'list[str]'`

Return sorted unique non-empty lines present in both ``a`` and ``b``.

### `def common_prefix(strings: 'Iterable[str]') -> 'str'`

Return the longest common leading substring across ``strings``.

Example:
    >>> common_prefix(["prefix_a", "prefix_b", "pre_c"])
    'pre'

### `def common_suffix(strings: 'Iterable[str]') -> 'str'`

Return the longest common trailing substring across ``strings``.

Example:
    >>> common_suffix(["test_alpha.py", "run_alpha.py"])
    '_alpha.py'

### `def count_alphabetic(text: 'str') -> 'int'`

Count alphabetic characters in ``text``.

### `def count_char(text: 'str', char: 'str') -> 'int'`

Count occurrences of single character ``char`` in ``text``.

Raises:
    ValueError: If ``len(char) != 1``.

### `def count_consonants(text: 'str') -> 'int'`

Count ASCII alphabetic consonants in ``text``.

### `def count_digits(text: 'str') -> 'int'`

Count digit characters in ``text``.

### `def count_lines_nonempty(text: 'str') -> 'int'`

Count lines in ``text`` that contain at least one non-whitespace character.

### `def count_lowercase(text: 'str') -> 'int'`

Count lowercase characters in ``text``.

### `def count_substring(text: 'str', substring: 'str', *, overlapping: 'bool' = False) -> 'int'`

Count occurrences of ``substring`` in ``text``.

Set ``overlapping=True`` to include overlapping matches.

Raises:
    ValueError: If ``substring`` is empty.

Example:
    >>> count_substring("aaaa", "aa", overlapping=True)
    3

### `def count_uppercase(text: 'str') -> 'int'`

Count uppercase characters in ``text``.

### `def count_vowels(text: 'str') -> 'int'`

Count ASCII vowels (a, e, i, o, u) in ``text``.

### `def count_words_unique(text: 'str', *, ignore_case: 'bool' = True) -> 'int'`

Count distinct whitespace-separated words in ``text``.

### `def dedent_strip(text: 'str') -> 'str'`

Remove common leading indentation and strip outer whitespace/blank lines.

Example:
    >>> dedent_strip("""
    ...     line one
    ...     line two
    ... """)
    'line one\nline two'

### `def diff_text(before: 'str', after: 'str', *, fromfile: 'str' = 'before', tofile: 'str' = 'after', context_lines: 'int' = 3) -> 'str'`

Return a unified diff between ``before`` and ``after`` (empty string if identical).

Raises:
    ValueError: If ``context_lines`` is negative.

Example:
    >>> "-old" in diff_text("old\n", "new\n")
    True

### `def ellipsize_lines(text: 'str', max_width: 'int', *, suffix: 'str' = '...') -> 'str'`

Truncate each line in ``text`` to at most ``max_width`` characters.

Example:
    >>> ellipsize_lines("short\nvery long line", 8)
    'short\nvery ...'

### `def ensure_prefix(text: 'str', prefix: 'str') -> 'str'`

Return ``text`` with ``prefix`` prepended if not already present.

### `def ensure_suffix(text: 'str', suffix: 'str') -> 'str'`

Return ``text`` with ``suffix`` appended if not already present.

### `def ensure_trailing_newline(text: 'str', *, newline: 'str' = '\n') -> 'str'`

Ensure non-empty ``text`` ends with ``newline`` without duplicating it.

### `def escape_markdown(text: 'str') -> 'str'`

Escape Markdown formatting characters in ``text`` with backslashes.

### `def extract_emails(text: 'str', *, unique: 'bool' = True) -> 'list[str]'`

Extract email-like tokens from ``text``, preserving first-seen order.

### `def extract_emails_plain(text: 'str') -> 'list[str]'`

Extract email-like ``local@domain.tld`` substrings from *text*.

### `def extract_hashtags(text: 'str') -> 'list[str]'`

Extract ``#hashtag`` tokens (without leading ``#``) from *text*.

### `def extract_integers(text: 'str') -> 'list[int]'`

Extract all signed integers from ``text`` in order of appearance.

Example:
    >>> extract_integers("port 8080, delta -5")
    [8080, -5]

### `def extract_ipv4_plain(text: 'str') -> 'list[str]'`

Extract IPv4-like dotted-quad substrings from *text*.

### `def extract_mentions(text: 'str') -> 'list[str]'`

Extract ``@mention`` usernames (without leading ``@``) from *text*.

### `def extract_numbers(text: 'str') -> 'list[float]'`

Extract all signed integer or decimal numbers from ``text`` as floats.

Example:
    >>> extract_numbers("temp: -2.5C, humidity: 80%")
    [-2.5, 80.0]

### `def extract_numbers_plain(text: 'str') -> 'list[str]'`

Extract integer and decimal number substrings from *text*.

### `def extract_quoted_strings(text: 'str') -> 'list[str]'`

Extract substrings enclosed in matching double or single quotes.

### `def extract_urls(text: 'str', *, unique: 'bool' = True) -> 'list[str]'`

Extract HTTP/HTTPS URLs from ``text``, stripping trailing sentence punctuation.

### `def extract_urls_plain(text: 'str') -> 'list[str]'`

Extract ``http://`` and ``https://`` URLs from plain *text*.

### `def filter_lines(text: 'str', *, contains: 'str | None' = None, exclude_empty: 'bool' = False) -> 'str'`

Filter lines of ``text`` by substring containment and/or non-emptiness.

### `def has_mixed_case(text: 'str') -> 'bool'`

Return True if *text* contains both uppercase and lowercase letters.

### `def has_only_digits(text: 'str') -> 'bool'`

Return True if *text* is non-empty and contains only ASCII digits.

### `def has_only_letters(text: 'str') -> 'bool'`

Return True if *text* is non-empty and contains only ASCII letters.

### `def has_whitespace(text: 'str') -> 'bool'`

Return True if *text* contains any whitespace character.

### `def hex_to_css_rgba(hex_color: 'str', alpha: 'float' = 1.0) -> 'str'`

Convert ``#RRGGBB`` and *alpha* to a CSS ``rgba(...)`` string.

### `def hex_to_rgb(hex_color: 'str') -> 'tuple[int, int, int]'`

Convert a ``#RRGGBB`` (or ``RRGGBB``) hex color string to an ``(r, g, b)`` tuple.

### `def hsl_to_rgb(h_deg: 'float', s_pct: 'float', l_pct: 'float') -> 'tuple[int, int, int]'`

Convert HSL (*h_deg* in 0..360, *s_pct* and *l_pct* in 0..100) to 8-bit RGB.

### `def indent_nonempty(text: 'str', spaces: 'int' = 4) -> 'str'`

Indent non-blank lines in ``text`` by ``spaces`` spaces, leaving blank lines empty.

Raises:
    ValueError: If ``spaces < 0``.

### `def is_ascii_alnum(text: 'str') -> 'bool'`

Return ``True`` if ``text`` is non-empty and contains only ASCII letters/digits.

### `def is_ascii_alpha(text: 'str') -> 'bool'`

Return ``True`` if ``text`` is non-empty and contains only ASCII letters.

### `def is_blank(text: 'str') -> 'bool'`

Return ``True`` if ``text`` is empty or contains only whitespace.

### `def is_lowercase_ascii(text: 'str') -> 'bool'`

Return ``True`` if ``text`` is non-empty, ASCII, and all cased chars are lowercase.

### `def is_palindrome(text: 'str', *, ignore_case: 'bool' = True, alnum_only: 'bool' = False) -> 'bool'`

Return ``True`` if ``text`` reads the same forwards and backwards.

### `def is_single_line(text: 'str') -> 'bool'`

Return ``True`` if ``text`` contains no line breaks (``
`` or ````).

### `def is_uppercase_ascii(text: 'str') -> 'bool'`

Return ``True`` if ``text`` is non-empty, ASCII, and all cased chars are uppercase.

### `def keep_digits(text: 'str') -> 'str'`

Return only the digit characters from ``text``.

### `def levenshtein_distance(source: 'str', target: 'str') -> 'int'`

Compute the Levenshtein edit distance between ``source`` and ``target``.

Uses O(min(len(source), len(target))) space via two rolling rows.

Example:
    >>> levenshtein_distance("kitten", "sitting")
    3

### `def line_count(text: 'str', *, skip_empty: 'bool' = False) -> 'int'`

Count lines in ``text``, optionally excluding blank/whitespace-only lines.

### `def mask_email(email: 'str', *, mask_char: 'str' = '*') -> 'str'`

Mask the local part of ``email`` for safe logging while preserving its domain.

Raises:
    ValueError: If ``email`` does not contain a non-empty local and domain part.

Example:
    >>> mask_email("alice@example.com")
    'a****@example.com'

### `def mask_sensitive(text: 'str', *, visible_start: 'int' = 2, visible_end: 'int' = 2, mask_char: 'str' = '*') -> 'str'`

Mask sensitive characters while optionally keeping prefix/suffix characters visible.

If ``len(text) <= visible_start + visible_end``, all characters are masked to avoid
leaking the entire secret.

Raises:
    ValueError: If ``visible_start`` or ``visible_end`` is negative, or
        ``len(mask_char) != 1``.

Example:
    >>> mask_sensitive("sk-1234567890", visible_start=3, visible_end=4)
    'sk-******7890'

### `def normalize_newlines(text: 'str', *, newline: 'str' = '\n') -> 'str'`

Normalize CRLF (``\r\n``) and CR (``\r``) line endings to ``newline``.

### `def pad_center(text: 'str', width: 'int', *, fillchar: 'str' = ' ') -> 'str'`

Center ``text`` within ``width`` characters using ``fillchar``.

Raises:
    ValueError: If ``len(fillchar) != 1``.

### `def pad_left(text: 'str', width: 'int', *, fillchar: 'str' = ' ') -> 'str'`

Right-align ``text`` within ``width`` characters using ``fillchar``.

Raises:
    ValueError: If ``len(fillchar) != 1``.

### `def pad_right(text: 'str', width: 'int', *, fillchar: 'str' = ' ') -> 'str'`

Left-align ``text`` within ``width`` characters using ``fillchar``.

Raises:
    ValueError: If ``len(fillchar) != 1``.

### `def parse_key_value_lines(text: 'str', *, sep: 'str' = '=') -> 'dict[str, str]'`

Parse non-empty ``key=value`` lines (ignoring ``#`` comments) into a dict.

### `def remove_affixes(text: 'str', *, prefix: 'str | None' = None, suffix: 'str | None' = None) -> 'str'`

Remove an optional leading ``prefix`` and/or trailing ``suffix`` if present.

Example:
    >>> remove_affixes("v0.1.0-alpha", prefix="v", suffix="-alpha")
    '0.1.0'

### `def remove_digits(text: 'str') -> 'str'`

Return ``text`` with all ASCII/Unicode decimal digits removed.

### `def repeat_str(text: 'str', times: 'int', *, sep: 'str' = '') -> 'str'`

Repeat ``text`` ``times`` times joined by ``sep``.

Raises:
    ValueError: If ``times < 0``.

### `def reverse_words(text: 'str') -> 'str'`

Reverse the order of whitespace-separated words in ``text``.

### `def rgb_to_css(r: 'int', g: 'int', b: 'int', alpha: 'float | None' = None) -> 'str'`

Format 8-bit RGB(A) channels as a CSS ``rgb(...)`` or ``rgba(...)`` string.

### `def rgb_to_grayscale(r: 'int', g: 'int', b: 'int') -> 'int'`

Convert 8-bit RGB to perceived luminance (0..255) using Rec. 601 weights.

### `def rgb_to_hex(r: 'int', g: 'int', b: 'int') -> 'str'`

Convert 8-bit RGB channels (0..255) to an uppercase ``#RRGGBB`` hex string.

### `def rgb_to_hsl(r: 'int', g: 'int', b: 'int') -> 'tuple[float, float, float]'`

Convert 8-bit RGB (0..255) to ``(h_deg, s_pct, l_pct)`` rounded to 1 decimal.

### `def similarity_ratio(source: 'str', target: 'str') -> 'float'`

Return normalized Levenshtein similarity in ``[0.0, 1.0]``.

Example:
    >>> similarity_ratio("code", "core")
    0.75

### `def slugify(text: 'str', *, separator: 'str' = '-', lowercase: 'bool' = True, max_length: 'int | None' = None) -> 'str'`

Convert text into a URL-friendly slug.

Normalizes Unicode characters to ASCII equivalents, replaces runs of
non-alphanumeric characters with ``separator``, and strips leading or
trailing separators.

Args:
    text: Input string to slugify.
    separator: Word separator character or string. Defaults to ``"-"``.
    lowercase: Whether to lowercase the output. Defaults to ``True``.
    max_length: Optional maximum length of the resulting slug. Must be >= 0.

Returns:
    A clean slug string.

Raises:
    ValueError: If ``separator`` is empty or ``max_length`` is negative.

Example:
    >>> slugify("Hello, Café World! 2026")
    'hello-cafe-world-2026'

### `def soundex(text: 'str') -> 'str'`

Compute the 4-character American Soundex code for an ASCII alphabetic word.

Returns an empty string if ``text`` contains no ASCII letters.

Example:
    >>> soundex("Robert"), soundex("Rupert")
    ('R163', 'R163')

### `def split_camel_case(text: 'str') -> 'list[str]'`

Split a camelCase or PascalCase identifier into its constituent words.

### `def split_first_word(text: 'str') -> 'tuple[str, str]'`

Split ``text`` into ``(first_word, rest)`` stripped of leading/trailing spaces.

### `def split_last_word(text: 'str') -> 'tuple[str, str]'`

Split ``text`` into ``(prefix, last_word)`` stripped of outer whitespace.

### `def split_nonempty_lines(text: 'str', *, strip_lines: 'bool' = True) -> 'list[str]'`

Split ``text`` into lines, dropping empty or whitespace-only entries.

Example:
    >>> split_nonempty_lines(" a \n\n  \n b ")
    ['a', 'b']

### `def strip_accents(text: 'str') -> 'str'`

Remove Unicode diacritical marks while preserving base characters.

Example:
    >>> strip_accents("Café naïve résumé")
    'Cafe naive resume'

### `def strip_ansi(text: 'str') -> 'str'`

Remove ANSI escape sequences (colors, cursor codes) from ``text``.

Example:
    >>> strip_ansi("\x1b[31mError\x1b[0m")
    'Error'

### `def strip_ansi_codes(text: 'str') -> 'str'`

Remove ANSI escape sequences from *text*.

### `def strip_bom(text: 'str') -> 'str'`

Remove a leading UTF-8 BOM (``﻿``) from ``text`` if present.

### `def strip_comments(text: 'str', *, prefix: 'str' = '#', drop_blank: 'bool' = True) -> 'str'`

Remove comments starting with ``prefix`` from each line of ``text``.

Raises:
    ValueError: If ``prefix`` is empty.

Example:
    >>> strip_comments("host=localhost # local\n# full comment\nport=8080")
    'host=localhost\nport=8080'

### `def strip_control_chars(text: 'str') -> 'str'`

Remove ASCII control characters (``0x00..0x1f`` and ``0x7f``) from ``text``.

### `def strip_empty_lines(text: 'str') -> 'str'`

Remove empty or whitespace-only lines from ``text``.

### `def strip_html_tags(html_text: 'str') -> 'str'`

Strip HTML tags and decode HTML character entities into plain text.

Example:
    >>> strip_html_tags("<p>Hello <b>World</b> &amp; Co.</p>")
    'Hello World & Co.'

### `def strip_leading_zeros(text: 'str') -> 'str'`

Strip leading ``'0'`` characters, preserving a single ``'0'`` if all zeros.

### `def strip_markdown_links(text: 'str') -> 'str'`

Replace Markdown ``[label](url)`` links in *text* with ``label``.

### `def strip_non_ascii(text: 'str') -> 'str'`

Remove all non-ASCII characters from ``text``.

### `def strip_prefix_ci(text: 'str', prefix: 'str') -> 'str'`

Remove ``prefix`` from ``text`` case-insensitively if present.

### `def strip_prefixes(text: 'str', prefixes: 'Iterable[str]') -> 'str'`

Strip the first matching prefix from ``prefixes`` off the start of ``text``.

### `def strip_suffix_ci(text: 'str', suffix: 'str') -> 'str'`

Remove ``suffix`` from ``text`` case-insensitively if present.

### `def strip_suffixes(text: 'str', suffixes: 'Iterable[str]') -> 'str'`

Strip the first matching suffix from ``suffixes`` off the end of ``text``.

### `def strip_trailing_digits(text: 'str') -> 'str'`

Remove trailing ASCII digits ``0-9`` from ``text``.

### `def surround(text: 'str', prefix: 'str', suffix: 'str | None' = None) -> 'str'`

Wrap ``text`` with ``prefix`` and ``suffix`` (defaults to ``prefix``).

### `def template_render(template: 'str', context: 'Mapping[str, Any]', *, strict: 'bool' = True, default: 'str' = '') -> 'str'`

Safely render ``{{ key }}`` placeholders using ``context`` without code execution.

Args:
    template: Template text containing ``{{ key }}`` placeholders.
    context: Mapping of placeholder names to replacement values.
    strict: Raise ``KeyError`` if a placeholder key is missing from ``context``.
    default: Fallback replacement used when ``strict`` is ``False``.

Example:
    >>> template_render("Hello, {{ name }}!", {"name": "Ada"})
    'Hello, Ada!'

### `def title_words(text: 'str') -> 'str'`

Capitalize the first character of each whitespace-separated word.

### `def to_camel_case(text: 'str', *, pascal: 'bool' = False) -> 'str'`

Convert a string to camelCase or PascalCase.

Args:
    text: Input string.
    pascal: If ``True``, capitalize the first word as well (PascalCase).

Example:
    >>> to_camel_case("hello_world_api")
    'helloWorldApi'
    >>> to_camel_case("hello_world_api", pascal=True)
    'HelloWorldApi'

### `def to_kebab_case(text: 'str') -> 'str'`

Convert a string to kebab-case.

Example:
    >>> to_kebab_case("userProfileID")
    'user-profile-id'

### `def to_snake_case(text: 'str') -> 'str'`

Convert a string from camelCase, PascalCase, kebab-case, or prose to snake_case.

Example:
    >>> to_snake_case("HTTPResponseCode")
    'http_response_code'

### `def truncate(text: 'str', max_length: 'int', *, suffix: 'str' = '...', preserve_words: 'bool' = False) -> 'str'`

Truncate ``text`` to at most ``max_length`` characters.

Args:
    text: String to truncate.
    max_length: Maximum allowed length including ``suffix``.
    suffix: Ellipsis or trailing marker appended when truncated.
    preserve_words: Avoid cutting in the middle of a word when possible.

Returns:
    The original text if it fits, otherwise a truncated string ending with ``suffix``.

Raises:
    ValueError: If ``max_length`` is negative or smaller than ``len(suffix)`` when
        truncation is required.

Example:
    >>> truncate("The quick brown fox", 12, preserve_words=True)
    'The quick...'

### `def unquote(text: 'str') -> 'str'`

Remove matching outer single or double quotes from ``text`` if present.

### `def word_count(text: 'str') -> 'int'`

Count whitespace-delimited words in ``text``.

Example:
    >>> word_count("Hello,   world!\nNew line")
    4

### `def words_alnum(text: 'str') -> 'list[str]'`

Extract contiguous ASCII alphanumeric word tokens from ``text``.

### `def wrap_code_block(code: 'str', *, language: 'str' = '', fence: 'str' = '```') -> 'str'`

Wrap ``code`` in a fenced Markdown code block, extending the fence if needed.

Raises:
    ValueError: If ``fence`` is empty.

Example:
    >>> wrap_code_block("print(1)", language="python")
    '```python\nprint(1)\n```'

### `def wrap_quotes(text: 'str', *, single: 'bool' = False) -> 'str'`

Wrap ``text`` in double quotes (or single quotes when ``single=True``).

## `codevault.transforms`

Data transformation and normalization utilities.

### `class DictDiff(added: 'dict[str, Any]', removed: 'dict[str, Any]', changed: 'dict[str, tuple[Any, Any]]') -> None`

Structured difference between two mappings.


### `def coerce_bool(value: 'object', *, default: 'bool | None' = None) -> 'bool'`

Strictly parse common boolean representations (bool, int 0/1, yes/no, true/false, on/off).

Raises:
    ValueError: If ``value`` cannot be interpreted as a boolean and ``default is None``.

### `def coerce_float(value: 'object', *, allow_nan: 'bool' = False, default: 'float | None' = None) -> 'float'`

Strictly parse ``value`` into a ``float``, rejecting booleans and non-finite values.

Raises:
    ValueError: If ``value`` cannot be parsed cleanly and ``default is None``.

Example:
    >>> coerce_float("3.14")
    3.14

### `def coerce_int(value: 'object', *, default: 'int | None' = None) -> 'int'`

Strictly parse ``value`` into an ``int``, rejecting booleans and lossy floats.

Raises:
    ValueError: If ``value`` cannot be parsed cleanly and ``default is None``.

Example:
    >>> coerce_int(" 42 ")
    42

### `def count_missing_fields(records: 'Iterable[Mapping[str, Any]]', fields: 'Iterable[str]') -> 'dict[str, int]'`

Count how many records in ``records`` are missing or have ``None`` for each field.

### `def deduplicate_records(records: 'Iterable[Mapping[str, Any]]', key_fields: 'Sequence[str]') -> 'list[dict[str, Any]]'`

Deduplicate record mappings by tuple of ``key_fields``, keeping first occurrence.

Raises:
    ValueError: If ``key_fields`` is empty.

### `def diff_dicts(before: 'Mapping[str, Any]', after: 'Mapping[str, Any]') -> 'DictDiff'`

Compute added, removed, and changed keys between ``before`` and ``after``.

### `def drop_null_fields(records: 'Iterable[Mapping[str, Any]]') -> 'list[dict[str, Any]]'`

Return copies of each mapping in ``records`` with ``None`` values removed.

### `def flatten_records(records: 'Iterable[Mapping[str, Any]]', *, sep: 'str' = '.') -> 'list[dict[str, Any]]'`

Flatten every nested mapping in ``records`` using ``sep``.

### `def group_aggregate(records: 'Iterable[Mapping[str, Any]]', *, group_key: 'str', value_key: 'str', aggregator: 'Callable[[list[Any]], Any]' = <built-in function sum>) -> 'dict[Any, Any]'`

Group records by ``group_key`` and aggregate ``value_key`` values per group.

Example:
    >>> rows = [{"dept": "eng", "cost": 10}, {"dept": "eng", "cost": 15}]
    >>> group_aggregate(rows, group_key="dept", value_key="cost")
    {'eng': 25}

### `def map_values(mapping: 'Mapping[K, V]', transform: 'Callable[[V], Any]') -> 'dict[K, Any]'`

Return a new dict with ``transform`` applied to every value in ``mapping``.

### `def normalize_record_keys(records: 'Iterable[Mapping[str, Any]]', *, case: "Literal['snake', 'lower', 'upper']" = 'snake', recursive: 'bool' = False) -> 'list[dict[str, Any]]'`

Normalize string keys in each record mapping according to ``case``.

Raises:
    ValueError: If ``case`` is unsupported or normalization causes a key collision.

Example:
    >>> normalize_record_keys([{"First Name": "Ada", "userId": 1}])
    [{'first_name': 'Ada', 'user_id': 1}]

### `def normalize_whitespace(text: 'str') -> 'str'`

Trim outer whitespace and collapse internal runs of whitespace to a single space.

### `def pivot_counts(records: 'Iterable[Mapping[str, Any]]', row_field: 'str', col_field: 'str') -> 'dict[Any, dict[Any, int]]'`

Count occurrences of ``(row_field, col_field)`` pairs as a nested table.

Example:
    >>> rows = [{"env": "prod", "ok": True}, {"env": "prod", "ok": True}]
    >>> pivot_counts(rows, "env", "ok")
    {'prod': {True: 2}}

### `def pivot_records(records: 'Iterable[Mapping[str, Any]]', *, index_key: 'str', column_key: 'str', value_key: 'str', aggregator: 'Callable[[list[Any]], Any] | None' = None) -> 'dict[Any, dict[Any, Any]]'`

Pivot tabular records into ``{row_key: {col_key: value}}``.

When multiple records share ``(row_key, col_key)``, ``aggregator`` combines
the collected values (defaulting to keeping the last value).

### `def records_to_index(records: 'Iterable[Mapping[str, Any]]', key_field: 'str', *, allow_overwrite: 'bool' = False) -> 'dict[Any, dict[str, Any]]'`

Index a sequence of record mappings by ``key_field``.

Raises:
    KeyError: If a record is missing ``key_field``.
    ValueError: If duplicate key values exist and ``allow_overwrite`` is ``False``.

Example:
    >>> records_to_index([{"id": 1, "name": "Ada"}], "id")
    {1: {'id': 1, 'name': 'Ada'}}

### `def rename_keys(mapping: 'Mapping[str, V]', key_map: 'Mapping[str, str]') -> 'dict[str, V]'`

Return a copy of ``mapping`` with keys renamed according to ``key_map``.

Raises:
    ValueError: If renaming creates a collision with an existing key.

### `def sanitize_record_strings(mapping: 'Mapping[str, Any]') -> 'dict[str, Any]'`

Normalize whitespace on every string value in ``mapping``, leaving other types intact.

### `def select_fields(records: 'Sequence[Mapping[str, Any]]', fields: 'Iterable[str]') -> 'list[dict[str, Any]]'`

Project each mapping in ``records`` to only the specified ``fields``.

### `def unflatten_records(records: 'Iterable[Mapping[str, Any]]', *, sep: 'str' = '.') -> 'list[dict[str, Any]]'`

Expand every flattened mapping in ``records`` back into nested dictionaries.

## `codevault.urls`

URL construction, inspection, and query-parameter utilities.

### `def build_url(base_url: 'str', *path_segments: 'str', params: 'Mapping[str, Any] | None' = None, fragment: 'str | None' = None) -> 'str'`

Construct a full URL from ``base_url``, optional path segments, and query parameters.

Parameters with ``None`` values are omitted; sequence values are expanded via ``doseq=True``.

Example:
    >>> build_url("https://api.example.com/v1/", "/items", params={"page": 2, "tag": "a"})
    'https://api.example.com/v1/items?page=2&tag=a'

### `def canonicalize_query(query: 'str', *, keep_blank_values: 'bool' = False) -> 'str'`

Normalize a URL query string by sorting ``(key, value)`` pairs lexicographically.

Leading ``'?'`` is stripped before canonicalization.

Example:
    >>> canonicalize_query("?b=2&a=2&a=1")
    'a=1&a=2&b=2'

### `def ensure_url_scheme(url: 'str', *, scheme: 'str' = 'https') -> 'str'`

Ensure ``url`` includes an explicit scheme (defaulting to ``https``).

### `def extract_domain(url: 'str', *, strip_www: 'bool' = False) -> 'str'`

Extract the lowercase hostname from ``url``, optionally stripping a leading ``www.``.

### `def get_url_extension(url: 'str') -> 'str'`

Return the lowercase file extension from ``url``'s path, or ``''`` if none.

Example:
    >>> get_url_extension("https://example.com/data/Report.CSV?v=1")
    '.csv'

### `def get_url_host(url: 'str') -> 'str'`

Return the lowercase hostname of ``url``, or ``''`` if absent.

### `def get_url_path(url: 'str') -> 'str'`

Return the path component of ``url``.

### `def get_url_port(url: 'str') -> 'int | None'`

Return the explicit port number from ``url``, or ``None`` if absent or invalid.

### `def get_url_scheme(url: 'str') -> 'str'`

Return the lowercase URL scheme of ``url`` (or ``''`` if absent).

### `def has_query_param(url: 'str', name: 'str') -> 'bool'`

Return ``True`` if query parameter ``name`` is present in ``url``.

### `def has_query_string(url: 'str') -> 'bool'`

Return ``True`` if ``url`` contains a non-empty query string.

### `def has_url_credentials(url: 'str') -> 'bool'`

Return ``True`` if ``url`` contains a username or password.

### `def has_url_fragment(url: 'str') -> 'bool'`

Return ``True`` if ``url`` contains a non-empty ``#fragment``.

### `def is_absolute_url(url: 'str') -> 'bool'`

Return ``True`` if ``url`` has both a scheme and network location.

### `def is_data_url(url: 'str') -> 'bool'`

Return ``True`` if ``url`` uses the ``data:`` URI scheme.

### `def is_ftp_url(url: 'str') -> 'bool'`

Return ``True`` if ``url`` uses ``ftp`` or ``ftps`` and has a host.

### `def is_http_url(url: 'str') -> 'bool'`

Return ``True`` if ``url`` uses ``http`` or ``https`` and has a host.

### `def is_https_url(url: 'str') -> 'bool'`

Return ``True`` if ``url`` uses the ``https`` scheme and has a host.

### `def is_localhost_url(url: 'str') -> 'bool'`

Return ``True`` if ``url``'s hostname is ``localhost``, ``127.0.0.1``, or ``::1``.

### `def is_mailto_url(url: 'str') -> 'bool'`

Return ``True`` if ``url`` uses the ``mailto:`` scheme with a recipient.

### `def is_relative_url(url: 'str') -> 'bool'`

Return ``True`` if ``url`` is non-empty and has no URL scheme.

Example:
    >>> is_relative_url("/docs/guide"), is_relative_url("https://example.com")
    (True, False)

### `def is_same_origin(url_a: 'str', url_b: 'str') -> 'bool'`

Return ``True`` if ``url_a`` and ``url_b`` share scheme, host, and effective port.

Example:
    >>> is_same_origin("https://Example.COM:443/a", "https://example.com/b")
    True

### `def is_ssh_url(url: 'str') -> 'bool'`

Return True if *url* uses the ``ssh`` scheme.

### `def is_tel_url(url: 'str') -> 'bool'`

Return ``True`` if ``url`` uses the ``tel:`` scheme with a non-empty number.

### `def is_urn(url: 'str') -> 'bool'`

Return ``True`` if ``url`` uses the ``urn:`` scheme with a non-empty identifier.

### `def is_ws_url(url: 'str') -> 'bool'`

Return ``True`` if ``url`` uses ``ws`` or ``wss`` and has a host.

### `def join_url_paths(*segments: 'str') -> 'str'`

Join URL path segments without creating duplicate or missing slashes.

Example:
    >>> join_url_paths("/api/", "/v1/", "users/42/")
    '/api/v1/users/42/'

### `def mask_url_credentials(url: 'str', *, mask: 'str' = '***') -> 'str'`

Redact username and password credentials from ``url`` for safe logging.

Example:
    >>> mask_url_credentials("https://admin:s3cr3t@db.example.com/app")
    'https://***@db.example.com/app'

### `def normalize_url(url: 'str', *, sort_query: 'bool' = True, strip_trailing_slash: 'bool' = False, strip_fragment: 'bool' = False) -> 'str'`

Normalize scheme/host casing, remove default ports, and optionally canonicalize query/path.

Example:
    >>> normalize_url("HTTPS://Example.COM:443/docs/?b=2&a=1", strip_trailing_slash=True)
    'https://example.com/docs?a=1&b=2'

### `def parse_query_params(url_or_query: 'str', *, multi: 'bool' = False) -> 'dict[str, str] | dict[str, list[str]]'`

Parse query parameters from a full URL or raw query string.

Args:
    url_or_query: Full URL (e.g. ``https://x.com?a=1``) or query string (``a=1&b=2``).
    multi: If ``True``, return ``dict[str, list[str]]``; otherwise return last value per key.

### `def replace_url_host(url: 'str', new_host: 'str') -> 'str'`

Replace the hostname in ``url`` with ``new_host`` while preserving port and auth.

### `def replace_url_path(url: 'str', *segments: 'str') -> 'str'`

Replace the path component of ``url`` with joined ``segments``.

### `def resolve_url_join(base_url: 'str', relative_url: 'str') -> 'str'`

Resolve ``relative_url`` against ``base_url`` using RFC 3986 resolution rules.

Example:
    >>> resolve_url_join("https://example.com/docs/intro/", "../api/ref")
    'https://example.com/docs/api/ref'

### `def split_host_port(address: 'str', *, default_port: 'int | None' = None) -> 'tuple[str, int | None]'`

Split ``host[:port]`` (including bracketed IPv6 ``[::1]:8080``) into ``(host, port)``.

Raises:
    ValueError: If ``address`` is empty, malformed, or has an invalid port outside ``1..65535``.

Example:
    >>> split_host_port("[::1]:8080")
    ('::1', 8080)

### `def strip_tracking_params(url: 'str', *, extra_params: 'Iterable[str]' = ()) -> 'str'`

Remove common tracking query parameters (``utm_*``, ``fbclid``, ``gclid``) from ``url``.

### `def strip_url_fragment(url: 'str') -> 'str'`

Return ``url`` without its ``#fragment`` component.

Example:
    >>> strip_url_fragment("https://example.com/docs?q=1#top")
    'https://example.com/docs?q=1'

### `def strip_url_params(url: 'str', keys: 'Iterable[str] | None' = None, *, strip_fragment: 'bool' = False) -> 'str'`

Remove query fields by name, or the entire query if ``keys is None``.

Compare names case-sensitively after one form decoding pass (``+`` means
space). Malformed percent escapes stay literal and invalid UTF-8 is decoded
with replacement. Kept fields retain their order, duplicates, bare names,
empty segments and original encoding. A missing match leaves the URL intact.
Set ``strip_fragment=True`` to remove the fragment independently.

### `def strip_url_port(url: 'str') -> 'str'`

Remove any explicit ``:port`` from ``url`` while preserving host and credentials.

### `def strip_url_query(url: 'str') -> 'str'`

Return ``url`` with its ``?query`` component removed.

### `def update_query_params(url: 'str', updates: 'Mapping[str, Any]', *, remove: 'Iterable[str]' = ()) -> 'str'`

Return ``url`` with query parameters updated, added, or removed.

Keys mapped to ``None`` in ``updates`` or listed in ``remove`` are deleted.

## `codevault.validation`

Input and data validation utilities.

### `def in_closed_range(value: 'TNum', min_value: 'TNum', max_value: 'TNum') -> 'bool'`

Return ``True`` if ``min_value <= value <= max_value``.

Raises:
    ValueError: If ``min_value > max_value``.

### `def is_alnum_underscore(value: 'str') -> 'bool'`

Return ``True`` if ``value`` is non-empty and contains only ASCII alphanumerics or ``_``.

### `def is_ascii(value: 'str') -> 'bool'`

Return ``True`` if all characters in ``value`` are ASCII (U+0000..U+007F).

### `def is_base64(value: 'str', *, urlsafe: 'bool' = False) -> 'bool'`

Return ``True`` if ``value`` is valid non-empty Base64 (or URL-safe Base64) text.

### `def is_cidr(value: 'str', *, strict: 'bool' = True) -> 'bool'`

Return ``True`` if ``value`` is a valid IPv4 or IPv6 CIDR network block.

Example:
    >>> is_cidr("192.168.1.0/24")
    True

### `def is_cron_expr(value: 'str') -> 'bool'`

Validate a standard 5-field cron expression (``min hour dom month dow``).

Example:
    >>> is_cron_expr("*/15 9-17 * * 1-5")
    True

### `def is_email(value: 'str') -> 'bool'`

Validate whether ``value`` looks like a well-formed email address.

Example:
    >>> is_email("ada@example.com")
    True

### `def is_hex_color(value: 'str', *, allow_alpha: 'bool' = True) -> 'bool'`

Return ``True`` if ``value`` is a valid CSS hex color (``#RGB``, ``#RRGGBB``, etc.).

Example:
    >>> is_hex_color("#ff8800")
    True

### `def is_hex_string(value: 'str') -> 'bool'`

Return ``True`` if ``value`` is a non-empty hexadecimal string.

### `def is_identifier(value: 'str', *, allow_keyword: 'bool' = False) -> 'bool'`

Return ``True`` if ``value`` is a valid Python identifier (excluding keywords by default).

### `def is_ipv4(value: 'str') -> 'bool'`

Return ``True`` if ``value`` is a valid IPv4 address.

### `def is_ipv6(value: 'str') -> 'bool'`

Return ``True`` if ``value`` is a valid IPv6 address.

### `def is_iso_date(value: 'str') -> 'bool'`

Return ``True`` if ``value`` is a valid ``YYYY-MM-DD`` calendar date.

### `def is_iso_datetime(value: 'str', *, allow_date_only: 'bool' = False) -> 'bool'`

Return ``True`` if ``value`` is a valid ISO-8601 datetime string.

### `def is_json(value: 'str') -> 'bool'`

Return ``True`` if ``value`` parses cleanly as JSON.

### `def is_loopback_ip(value: 'str') -> 'bool'`

Return ``True`` if ``value`` is a valid loopback IPv4 or IPv6 address.

Example:
    >>> is_loopback_ip("127.0.0.1"), is_loopback_ip("::1")
    (True, True)

### `def is_luhn(value: 'str') -> 'bool'`

Return ``True`` if ``value`` passes the Luhn mod-10 checksum.

Spaces and hyphens are ignored before validation; empty or single-digit
inputs and non-digit characters return ``False``.

Example:
    >>> is_luhn("79927398713")
    True

### `def is_mac_address(value: 'str') -> 'bool'`

Return ``True`` if ``value`` matches standard colon, hyphen, or dot MAC formats.

Example:
    >>> is_mac_address("aa:bb:cc:dd:ee:ff")
    True

### `def is_md5(value: 'str') -> 'bool'`

Return ``True`` if ``value`` is a 32-character hexadecimal MD5 digest.

### `def is_non_empty_bytes(value: 'Any') -> 'bool'`

Return ``True`` if ``value`` is a non-empty ``bytes`` instance.

### `def is_non_empty_bytes_or_str(value: 'Any') -> 'bool'`

Return ``True`` if ``value`` is a non-empty ``str`` or ``bytes``.

### `def is_non_empty_dict(value: 'Any') -> 'bool'`

Return ``True`` if ``value`` is a non-empty ``dict``.

### `def is_non_empty_frozenset(value: 'Any') -> 'bool'`

Return ``True`` if ``value`` is a non-empty ``frozenset``.

### `def is_non_empty_list(value: 'Any') -> 'bool'`

Return ``True`` if ``value`` is a non-empty ``list``.

### `def is_non_empty_mapping(value: 'Any') -> 'bool'`

Return ``True`` if ``value`` is a non-empty ``Mapping``.

### `def is_non_empty_sequence(value: 'Any') -> 'bool'`

Return ``True`` if ``value`` is a non-empty list or tuple (excluding strings/bytes).

### `def is_non_empty_set(value: 'Any') -> 'bool'`

Return ``True`` if ``value`` is a non-empty ``set``.

### `def is_non_empty_set_or_frozenset(value: 'Any') -> 'bool'`

Return ``True`` if ``value`` is a non-empty ``set`` or ``frozenset``.

### `def is_non_empty_str(value: 'object') -> 'bool'`

Return ``True`` if ``value`` is a ``str`` containing non-whitespace characters.

### `def is_non_empty_tuple(value: 'Any') -> 'bool'`

Return ``True`` if ``value`` is a non-empty ``tuple``.

### `def is_non_negative_int(value: 'Any') -> 'bool'`

Return ``True`` if ``value`` is a non-negative ``int`` (excluding ``bool``).

### `def is_numeric_str(value: 'str') -> 'bool'`

Return ``True`` if ``value`` is a non-empty string of ASCII digits.

### `def is_percentage(value: 'float') -> 'bool'`

Return ``True`` if ``value`` is a finite number in ``[0.0, 100.0]``.

### `def is_port(value: 'object', *, allow_privileged: 'bool' = True) -> 'bool'`

Return ``True`` if ``value`` is a valid TCP/UDP port number (1-65535).

Rejects booleans and non-integer inputs.

### `def is_positive_float(value: 'Any') -> 'bool'`

Return ``True`` if ``value`` is a finite int/float strictly greater than 0.

### `def is_positive_int(value: 'Any') -> 'bool'`

Return ``True`` if ``value`` is a strictly positive ``int`` (excluding ``bool``).

### `def is_printable_ascii(value: 'str') -> 'bool'`

Return ``True`` if all characters in ``value`` are printable ASCII (0x20..0x7E).

### `def is_private_ip(value: 'str') -> 'bool'`

Return ``True`` if ``value`` is a valid private IPv4 or IPv6 address.

Example:
    >>> is_private_ip("192.168.1.10"), is_private_ip("8.8.8.8")
    (True, False)

### `def is_semver(value: 'str') -> 'bool'`

Return ``True`` if ``value`` conforms to Semantic Versioning 2.0.0.

Example:
    >>> is_semver("1.2.3-alpha.1+build.42")
    True

### `def is_sha256(value: 'str') -> 'bool'`

Return ``True`` if ``value`` is a 64-character hexadecimal SHA-256 digest.

### `def is_slug(value: 'str', *, separator: 'str' = '-') -> 'bool'`

Return ``True`` if ``value`` is a valid lowercase ASCII slug.

Raises:
    ValueError: If ``separator`` is empty.

Example:
    >>> is_slug("hello-world-2026")
    True

### `def is_strictly_decreasing(values: 'Iterable[float]') -> 'bool'`

Return ``True`` if each element in ``values`` is strictly less than the previous.

### `def is_strictly_increasing(values: 'Iterable[float]') -> 'bool'`

Return ``True`` if each element in ``values`` is strictly greater than the previous.

### `def is_url(value: 'str', *, schemes: 'Iterable[str]' = ('http', 'https')) -> 'bool'`

Validate whether ``value`` is a well-formed URL with an allowed scheme and host.

Example:
    >>> is_url("https://github.com/ayjed/CodeVault")
    True

### `def is_uuid(value: 'str', *, version: 'int | None' = None) -> 'bool'`

Validate whether ``value`` is a valid UUID string, optionally checking version.

Example:
    >>> is_uuid("550e8400-e29b-41d4-a716-446655440000", version=4)
    True

### `def is_valid_blake2b_hex(value: 'str') -> 'bool'`

Return True if *value* is a 128-character hexadecimal BLAKE2b digest.

### `def is_valid_crc32(value: 'str') -> 'bool'`

Return True if *value* is an 8-character hexadecimal CRC32 checksum.

### `def is_valid_email_list(values: 'Iterable[str]') -> 'bool'`

Return ``True`` if every string in ``values`` is a valid email address.

### `def is_valid_ipv4_cidr(value: 'str') -> 'bool'`

Return ``True`` if ``value`` is a valid IPv4 CIDR network (e.g. ``10.0.0.0/8``).

### `def is_valid_ipv6_cidr(value: 'str') -> 'bool'`

Return ``True`` if ``value`` is a valid IPv6 CIDR network (e.g. ``fe80::/64``).

### `def is_valid_json_object(text: 'str') -> 'bool'`

Return ``True`` if ``text`` is valid JSON decoding to a JSON object (``dict``).

### `def is_valid_port_or_zero(value: 'Any') -> 'bool'`

Return ``True`` if ``value`` is an ``int`` (non-bool) in ``0..65535``.

### `def is_valid_port_range(start: 'int', end: 'int') -> 'bool'`

Return ``True`` if ``1 <= start <= end <= 65535``.

### `def is_valid_port_str(value: 'str') -> 'bool'`

Return ``True`` if ``value`` is an ASCII integer string in ``1..65535``.

### `def is_valid_semver(value: 'str') -> 'bool'`

Return True if *value* is a valid Semantic Versioning 2.0.0 string.

### `def is_valid_sha1(value: 'str') -> 'bool'`

Return ``True`` if ``value`` is a 40-character hexadecimal SHA-1 digest.

### `def is_valid_sha256(value: 'str') -> 'bool'`

Return True if *value* is a 64-character hexadecimal SHA-256 digest.

### `def is_valid_sha384(value: 'str') -> 'bool'`

Return True if *value* is a 96-character hexadecimal SHA-384 digest.

### `def is_valid_sha512(value: 'str') -> 'bool'`

Return True if *value* is a 128-character hexadecimal SHA-512 digest.

### `def is_valid_slug(value: 'str') -> 'bool'`

Return True if *value* is a lowercase hyphen-separated ASCII slug.

### `def is_valid_uuid_v4(value: 'str') -> 'bool'`

Return ``True`` if ``value`` is a valid version-4 UUID string.

### `def require(value: 'T | None', message: 'str' = 'Value must not be None') -> 'T'`

Ensure ``value`` is not ``None``, raising ``ValueError`` otherwise.

Example:
    >>> require("token", "API token is required")
    'token'

### `def validate_keys(mapping: 'Mapping[str, Any]', *, required: 'Iterable[str]' = (), allowed: 'Iterable[str] | None' = None) -> 'None'`

Validate required and allowed keys on ``mapping``, raising ``ValueError`` on mismatch.

Example:
    >>> validate_keys({"host": "localhost", "port": 8080}, required=["host"])
