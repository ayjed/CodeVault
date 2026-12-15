"""Executable example: A* pathfinding, KMP matching, vector/set similarity, and highlighting."""

from __future__ import annotations

from codevault import (
    a_star_search,
    align_columns,
    cosine_similarity,
    highlight_matches,
    jaccard_similarity,
    kmp_search,
    soundex,
)


def run_demo() -> dict[str, object]:
    grid = {
        (0, 0): [((1, 0), 1.0), ((0, 1), 2.0)],
        (1, 0): [((1, 1), 1.0), ((2, 0), 4.0)],
        (0, 1): [((1, 1), 1.0)],
        (1, 1): [((2, 0), 1.0)],
        (2, 0): [],
    }
    route = a_star_search(
        grid,
        (0, 0),
        (2, 0),
        heuristic=lambda a, b: float(abs(a[0] - b[0]) + abs(a[1] - b[1])),
    )
    kmp_hits = kmp_search("abracadabra", "abra")
    jaccard = round(jaccard_similarity(["python", "cli", "oss"], ["python", "sdk", "oss"]), 4)
    cosine = round(cosine_similarity([1.0, 2.0, 0.0], [2.0, 1.0, 0.0]), 4)
    phonetic = (soundex("Robert"), soundex("Rupert"))
    highlighted = highlight_matches("CodeVault utilities make Python safe", "codevault")
    table = align_columns(
        [
            ["Metric", "Value"],
            ["a_star_cost", route[0] if route else None],
            ["kmp_hits", kmp_hits],
            ["jaccard", jaccard],
            ["cosine", cosine],
            ["soundex", phonetic],
        ],
        alignments=["left", "right"],
    )
    return {
        "route": route,
        "kmp_hits": kmp_hits,
        "jaccard": jaccard,
        "cosine": cosine,
        "phonetic": phonetic,
        "highlighted": highlighted,
        "table": table,
    }


def main() -> None:
    res = run_demo()
    print(res["highlighted"])
    print(res["table"])


if __name__ == "__main__":
    main()
