"""Classic searching, ordering, and graph algorithms."""

from __future__ import annotations

from collections import deque
from collections.abc import Callable, Hashable, Iterable, Mapping, Sequence
from typing import Any, Protocol, TypeVar


class _Comparable(Protocol):
    def __lt__(self, other: Any, /) -> bool: ...


T = TypeVar("T")
C = TypeVar("C", bound=_Comparable)
K = TypeVar("K", bound=Hashable)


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
