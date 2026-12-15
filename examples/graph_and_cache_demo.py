"""Executable example: graph routing, interval merging, trie autocomplete, and caching."""

from __future__ import annotations

from codevault import (
    LRUCache,
    PrefixTrie,
    TTLCache,
    dijkstra_shortest_path,
    format_tree,
    merge_intervals,
)


def run_demo() -> dict[str, object]:
    routes = {
        "gateway": [("auth", 2.0), ("cache", 1.0)],
        "cache": [("db", 3.0)],
        "auth": [("db", 1.5)],
        "db": [],
    }
    shortest = dijkstra_shortest_path(routes, "gateway", "db")
    windows = merge_intervals([(1, 4), (3, 6), (8, 10), (10, 12)])

    trie = PrefixTrie(["codevault", "codec", "compress", "vault"])
    suggestions = trie.autocomplete("co")

    lru: LRUCache[str, str] = LRUCache(2)
    lru.set("k1", "v1")
    lru.set("k2", "v2")
    _ = lru.get("k1")
    lru.set("k3", "v3")

    now = 0.0
    ttl: TTLCache[str, int] = TTLCache(default_ttl=5.0, clock=lambda: now)
    ttl.set("session", 42)
    now = 6.0
    expired_lookup = ttl.get("session")

    tree = format_tree(
        {
            "shortest": shortest,
            "merged_windows": windows,
            "autocomplete": suggestions,
            "lru_keys": lru.keys(),
            "ttl_after_expiry": expired_lookup,
        },
        root_label="demo",
    )
    return {
        "shortest": shortest,
        "windows": windows,
        "suggestions": suggestions,
        "lru_keys": lru.keys(),
        "expired_lookup": expired_lookup,
        "tree": tree,
    }


def main() -> None:
    result = run_demo()
    print(result["tree"])


if __name__ == "__main__":
    main()
