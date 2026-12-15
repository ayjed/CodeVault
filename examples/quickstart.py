"""Executable quickstart examples for CodeVault core utilities."""

from __future__ import annotations

from datetime import date

from codevault import (
    Stopwatch,
    bfs_shortest_path,
    build_url,
    business_days_between,
    chunk,
    deep_merge,
    format_bytes,
    format_table,
    human_int,
    levenshtein_distance,
    slugify,
    topological_sort,
)


def main() -> None:
    slug = slugify("CodeVault v0.2: Everyday Python Utilities!")
    dist = levenshtein_distance("codevault", "code-vault")
    merged = deep_merge({"api": {"timeout": 5}}, {"api": {"retries": 3}})
    batches = chunk(range(1, 8), 3)
    url = build_url("https://api.example.com/v1/", "/search", params={"q": slug, "page": 1})
    workdays = business_days_between(date(2026, 12, 14), date(2026, 12, 21))
    order = topological_sort({"release": ["test", "build"], "test": ["build"], "build": []})
    path = bfs_shortest_path({"A": ["B", "C"], "B": ["D"], "C": ["D"]}, "A", "D")

    with Stopwatch() as sw:
        summary = format_table(
            [
                ["Slug", slug],
                ["Edit distance", dist],
                ["Merged keys", sorted(merged["api"].keys())],
                ["Batches", batches],
                ["URL", url],
                ["Workdays", workdays],
                ["Build order", " -> ".join(order)],
                ["Shortest path", path],
                ["Compact int", human_int(1_250_000)],
                ["Payload size", format_bytes(1536, binary=True)],
            ],
            headers=["Feature", "Result"],
            markdown=True,
        )

    print(summary)
    print(f"Generated in {sw.elapsed:.6f}s")


if __name__ == "__main__":
    main()
