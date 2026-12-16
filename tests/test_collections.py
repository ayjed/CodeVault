from __future__ import annotations

import pytest

from codevault.collections import (
    all_equal,
    all_indices_where,
    all_matching,
    all_same_type,
    all_truthy,
    all_unique,
    any_matching,
    any_truthy,
    argmax,
    argmin,
    chunk,
    chunk_by_size_bytes,
    circular_pairs,
    compact_truthy,
    count_by,
    count_distinct_by,
    count_falsy,
    count_greater_than,
    count_matching,
    count_none,
    count_occurrences,
    count_truthy,
    count_unique,
    dedupe_adjacent,
    drop_while_inclusive,
    filter_not_none,
    find_duplicates,
    find_last_index,
    first_index_of,
    first_or_default,
    flatten,
    frequencies_percent,
    frequencies_top_n,
    frequency_map,
    group_by,
    group_consecutive,
    has_duplicates,
    head,
    index_where,
    intersperse,
    is_disjoint_lists,
    is_sorted,
    is_strict_subset_list,
    is_subset_list,
    is_superset_list,
    last_index_of,
    last_index_where,
    last_or_default,
    last_where,
    min_max_by,
    most_common,
    move_item,
    none_match,
    none_matching,
    pad_list,
    partition,
    pluck_field,
    remove_at_indices,
    replace_where,
    rotate_left,
    rotate_list,
    second,
    slice_window,
    sliding_window,
    sort_by_keys,
    split_at_indices,
    swap_elements,
    symmetric_diff,
    symmetric_diff_count,
    tail,
    take_every,
    take_while_inclusive,
    transpose_matrix,
    unique_ordered,
    zip_dict,
    zip_strict,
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

    deep: object = 99
    for _ in range(1500):
        deep = [deep]
    assert flatten([deep]) == [99]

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


def test_transpose_matrix_and_zip_dict() -> None:
    assert transpose_matrix([[1, 2, 3], [4, 5, 6]]) == [[1, 4], [2, 5], [3, 6]]
    assert transpose_matrix([]) == []
    assert transpose_matrix([[], []]) == []
    with pytest.raises(ValueError, match="same length"):
        transpose_matrix([[1, 2], [3]])

    assert zip_dict(["a", "b"], [1, 2]) == {"a": 1, "b": 2}
    assert zip_dict(["a", "b"], [1], strict=False) == {"a": 1}
    with pytest.raises(ValueError):
        zip_dict(["a", "b"], [1])


def test_index_where_and_symmetric_diff() -> None:
    assert index_where([10, 25, 30], lambda x: x > 20) == 1
    assert index_where([1, 2, 3], lambda x: x > 10) == -1
    assert index_where([], lambda _: True) == -1

    assert symmetric_diff([1, 2, 2, 3], [3, 4, 4, 5]) == [1, 2, 4, 5]
    assert symmetric_diff([1, 2], [1, 2]) == []


def test_find_duplicates_and_count_by() -> None:
    assert find_duplicates([1, 2, 1, 3, 2, 1]) == [1, 2]
    assert find_duplicates(["a", "A", "b"], key=str.lower) == ["A"]
    assert find_duplicates([1, 2, 3]) == []

    assert count_by(["ant", "ape", "bat"], lambda s: s[0]) == {"a": 2, "b": 1}
    assert count_by([], lambda x: x) == {}


def test_compact_truthy_and_pluck_field() -> None:
    assert compact_truthy([0, 1, None, "", "ok", False]) == [1, "ok"]
    assert compact_truthy([0, 1, None, False], none_only=True) == [0, 1, False]

    rows: list[dict[str, object]] = [{"id": 1, "name": "Ada"}, {"id": 2}]
    assert pluck_field(rows, "name", default="anon") == ["Ada", "anon"]
    assert pluck_field(rows, "name", skip_missing=True) == ["Ada"]


def test_sort_by_keys() -> None:
    rows = [{"g": "b", "n": 1}, {"g": "a", "n": 2}, {"g": "a", "n": 10}]
    assert sort_by_keys(rows, ["g", ("n", True)]) == [
        {"g": "a", "n": 10},
        {"g": "a", "n": 2},
        {"g": "b", "n": 1},
    ]
    assert sort_by_keys([], ["g"]) == []


def test_rotate_list_and_move_item() -> None:
    assert rotate_list([1, 2, 3, 4], 1) == [4, 1, 2, 3]
    assert rotate_list([1, 2, 3, 4], -1) == [2, 3, 4, 1]
    assert rotate_list([1, 2, 3], 3) == [1, 2, 3]
    assert rotate_list([], 2) == []

    assert move_item(["a", "b", "c", "d"], 0, 2) == ["b", "c", "a", "d"]
    assert move_item(["a", "b", "c"], -1, 0) == ["c", "a", "b"]
    assert move_item([1, 2, 3], 1, 1) == [1, 2, 3]
    with pytest.raises(IndexError):
        move_item([1, 2], 5, 0)
    with pytest.raises(IndexError):
        move_item([1, 2], 0, -5)


def test_min_max_by() -> None:
    assert min_max_by([5, 2, 9, 1, 7]) == (1, 9)
    assert min_max_by(["aa", "b", "ccc", "d"], key=len) == ("b", "ccc")
    assert min_max_by([42]) == (42, 42)
    with pytest.raises(ValueError, match="empty"):
        min_max_by([])


def test_intersperse() -> None:
    assert intersperse([1, 2, 3], 0) == [1, 0, 2, 0, 3]
    assert intersperse(["only"], "-") == ["only"]
    assert intersperse([], "-") == []
    assert intersperse(("a", "b"), 0) == ["a", 0, "b"]


def test_take_every() -> None:
    assert take_every(range(6), 2) == [0, 2, 4]
    assert take_every(range(6), 2, offset=1) == [1, 3, 5]
    assert take_every([], 3) == []
    with pytest.raises(ValueError, match="at least 1"):
        take_every([1, 2], 0)
    with pytest.raises(ValueError, match="non-negative"):
        take_every([1, 2], 2, offset=-1)


def test_split_at_indices() -> None:
    assert split_at_indices([1, 2, 3, 4, 5], [2, 4]) == [[1, 2], [3, 4], [5]]
    assert split_at_indices([1, 2, 3], [0, 10]) == [[], [1, 2, 3], []]
    assert split_at_indices([], []) == [[]]
    with pytest.raises(ValueError, match="non-negative"):
        split_at_indices([1, 2], [-1])


def test_is_sorted() -> None:
    assert is_sorted([])
    assert is_sorted([42])
    assert is_sorted([1, 2, 2, 3])
    assert not is_sorted([1, 2, 2, 3], strict=True)
    assert is_sorted([3, 2, 1], reverse=True, strict=True)
    assert not is_sorted([3, 3, 1], reverse=True, strict=True)
    assert not is_sorted([1, 3, 2])


def test_all_equal_and_all_unique() -> None:
    assert all_equal([])
    assert all_equal([5, 5, 5])
    assert not all_equal([5, 5, 6])

    assert all_unique([])
    assert all_unique([1, 2, 3])
    assert not all_unique([1, 2, 1])


def test_swap_elements() -> None:
    assert swap_elements(["a", "b", "c"], 0, -1) == ["c", "b", "a"]
    assert swap_elements([1, 2], 1, 1) == [1, 2]
    with pytest.raises(IndexError):
        swap_elements([1, 2], 5, 0)
    with pytest.raises(IndexError):
        swap_elements([1, 2], 0, -5)


def test_find_last_index() -> None:
    assert find_last_index([1, 4, 2, 4, 3], lambda x: x == 4) == 3
    assert find_last_index([1, 2, 3], lambda x: x > 10) == -1
    assert find_last_index([], lambda _: True) == -1


def test_argmax_and_argmin() -> None:
    assert argmax([10, 50, 30, 50]) == 1
    assert argmin([10, 5, 30, 5]) == 1
    with pytest.raises(ValueError, match="empty"):
        argmax([])
    with pytest.raises(ValueError, match="empty"):
        argmin([])


def test_frequencies_percent() -> None:
    assert frequencies_percent(["a", "b", "a", "a"]) == {"a": 75.0, "b": 25.0}
    assert frequencies_percent([]) == {}


def test_circular_pairs() -> None:
    assert circular_pairs([1, 2, 3]) == [(1, 2), (2, 3), (3, 1)]
    assert circular_pairs([42]) == [(42, 42)]
    assert circular_pairs([]) == []


def test_count_truthy_and_falsy() -> None:
    data = [0, 1, "", "ok", None, False, True]
    assert count_truthy(data) == 3
    assert count_falsy(data) == 4


def test_remove_at_indices() -> None:
    assert remove_at_indices(["a", "b", "c", "d"], [1, -1]) == ["a", "c"]
    assert remove_at_indices([1, 2], [99]) == [1, 2]


def test_take_while_inclusive() -> None:
    assert take_while_inclusive([1, 2, 5, 3], lambda x: x < 4) == [1, 2, 5]
    assert take_while_inclusive([1, 2], lambda x: x < 10) == [1, 2]
    assert take_while_inclusive([], lambda _: True) == []


def test_has_duplicates() -> None:
    assert has_duplicates([1, 2, 1])
    assert not has_duplicates([1, 2, 3])
    assert not has_duplicates([])


def test_head_and_tail() -> None:
    assert head([1, 2, 3, 4], 2) == [1, 2]
    assert head([1, 2], 0) == []
    assert tail([1, 2, 3, 4], 2) == [3, 4]
    assert tail([1, 2], 0) == []
    with pytest.raises(ValueError, match="non-negative"):
        head([1], -1)
    with pytest.raises(ValueError, match="non-negative"):
        tail([1], -1)


def test_replace_where() -> None:
    assert replace_where([1, -2, 3, -4], lambda x: x < 0, 0) == [1, 0, 3, 0]
    assert replace_where([], lambda _: True, 1) == []


def test_zip_strict() -> None:
    assert zip_strict([1, 2], ["a", "b"]) == [(1, "a"), (2, "b")]
    with pytest.raises(ValueError):
        zip_strict([1, 2], ["a"])


def test_drop_while_inclusive() -> None:
    assert drop_while_inclusive([1, 2, 0, 3, 4], lambda x: x > 0) == [3, 4]
    assert drop_while_inclusive([1, 2], lambda x: x > 0) == []


def test_group_consecutive() -> None:
    assert group_consecutive([1, 1, 2, 2, 2, 1]) == [[1, 1], [2, 2, 2], [1]]
    assert group_consecutive(["aa", "ab", "ba"], key=lambda s: s[0]) == [
        ["aa", "ab"],
        ["ba"],
    ]
    assert group_consecutive([]) == []


def test_dedupe_adjacent() -> None:
    assert dedupe_adjacent([1, 1, 2, 3, 3, 3, 1]) == [1, 2, 3, 1]
    assert dedupe_adjacent([]) == []


def test_count_occurrences() -> None:
    assert count_occurrences([{"a": 1}, {"a": 2}, {"a": 1}], {"a": 1}) == 2
    assert count_occurrences([], 1) == 0


def test_pad_list() -> None:
    assert pad_list([1, 2], 4, fillvalue=0) == [1, 2, 0, 0]
    assert pad_list([1, 2, 3], 2, fillvalue=0) == [1, 2, 3]
    with pytest.raises(ValueError, match="non-negative"):
        pad_list([1], -1)


def test_first_or_default() -> None:
    assert first_or_default([10, 20]) == 10
    assert first_or_default([], default=-1) == -1


def test_last_or_default() -> None:
    assert last_or_default([10, 20]) == 20
    assert last_or_default([], default=-1) == -1


def test_is_subset_list() -> None:
    assert is_subset_list([1, 2], [3, 2, 1])
    assert not is_subset_list([1, 4], [1, 2, 3])


def test_rotate_left() -> None:
    assert rotate_left([1, 2, 3, 4], 1) == [2, 3, 4, 1]
    assert rotate_left([], 2) == []


def test_last_index_of() -> None:
    assert last_index_of(["a", "b", "a", "c"], "a") == 2
    assert last_index_of(["a", "b"], "z") == -1


def test_count_unique() -> None:
    assert count_unique([1, 2, 2, 3, 1]) == 3
    assert count_unique([]) == 0


def test_all_and_any_truthy() -> None:
    assert all_truthy([1, "ok", True])
    assert not all_truthy([1, 0])
    assert any_truthy([0, "", 1])
    assert not any_truthy([0, ""])


def test_slice_window() -> None:
    assert slice_window([10, 20, 30, 40], 1, 2) == [20, 30]
    with pytest.raises(ValueError, match="non-negative"):
        slice_window([1], -1, 1)


def test_filter_not_none() -> None:
    assert filter_not_none([0, None, "", None, 1]) == [0, "", 1]
    assert filter_not_none([None]) == []


def test_count_none() -> None:
    assert count_none([None, 0, False, None, ""]) == 2
    assert count_none([]) == 0


def test_second() -> None:
    assert second([10, 20, 30]) == 20
    assert second([10], default=-1) == -1
    assert second([]) is None


def test_all_same_type() -> None:
    assert all_same_type([1, 2, 3])
    assert not all_same_type([1, True])
    assert all_same_type([])


def test_chunk_by_size_bytes() -> None:
    assert chunk_by_size_bytes(["aa", "bb", "cc"], 4) == [["aa", "bb"], ["cc"]]
    assert chunk_by_size_bytes([], 4) == []
    with pytest.raises(ValueError, match="positive"):
        chunk_by_size_bytes(["a"], 0)
    with pytest.raises(ValueError, match="exceeds"):
        chunk_by_size_bytes(["toolong"], 3)


def test_frequencies_top_n() -> None:
    assert frequencies_top_n(["a", "b", "a", "c", "a", "b"], 2) == [("a", 3), ("b", 2)]
    assert frequencies_top_n(["a"], 0) == []
    with pytest.raises(ValueError, match="non-negative"):
        frequencies_top_n(["a"], -1)


def test_is_disjoint_lists() -> None:
    assert is_disjoint_lists([1, 2], [3, 4])
    assert not is_disjoint_lists([1, 2], [2, 3])


def test_symmetric_diff_count() -> None:
    assert symmetric_diff_count([1, 2, 3], [2, 3, 4]) == 2
    assert symmetric_diff_count([1], [1]) == 0


def test_count_matching() -> None:
    assert count_matching([1, 2, 3, 4], lambda x: x % 2 == 0) == 2
    assert count_matching([], lambda _: True) == 0


def test_any_matching() -> None:
    assert any_matching([1, 2, 3], lambda x: x > 2)
    assert not any_matching([1, 2], lambda x: x > 5)


def test_all_matching() -> None:
    assert all_matching([2, 4, 6], lambda x: x % 2 == 0)
    assert not all_matching([2, 3, 6], lambda x: x % 2 == 0)


def test_none_matching() -> None:
    assert none_matching([1, 3, 5], lambda x: x % 2 == 0)
    assert not none_matching([1, 2, 5], lambda x: x % 2 == 0)


def test_first_index_of() -> None:
    assert first_index_of(["a", "b", "a"], "a") == 0
    assert first_index_of(["a", "b"], "z") == -1


def test_count_distinct_by() -> None:
    assert count_distinct_by(["A", "a", "B"], str.lower) == 2
    assert count_distinct_by([], str.lower) == 0


def test_last_where() -> None:
    assert last_where([1, 4, 2, 6, 3], lambda x: x % 2 == 0) == 6
    assert last_where([1, 3], lambda x: x % 2 == 0, default=-1) == -1


def test_is_strict_subset_list() -> None:
    assert is_strict_subset_list([1, 2], [1, 2, 3])
    assert not is_strict_subset_list([1, 2], [1, 2])


def test_is_superset_list() -> None:
    assert is_superset_list([1, 2, 3], [2, 3])
    assert not is_superset_list([1, 2], [2, 3])


def test_count_greater_than() -> None:
    assert count_greater_than([1, 5, 10, 3], 3) == 2
    assert count_greater_than([], 0) == 0


def test_all_indices_where() -> None:
    assert all_indices_where([1, 4, 2, 6], lambda x: x > 3) == [1, 3]
    assert all_indices_where([1, 2], lambda x: x > 5) == []


def test_last_index_where() -> None:
    assert last_index_where([1, 4, 6, 2], lambda x: x > 3) == 2
    assert last_index_where([1, 2], lambda x: x > 5) is None


def test_none_match() -> None:
    assert none_match([1, 2, 3], lambda x: x > 5) is True
    assert none_match([1, 6, 3], lambda x: x > 5) is False


def test_collections_empty_and_single_element_edge_cases() -> None:
    assert none_match([], lambda x: True) is True
    assert all_indices_where([], lambda x: True) == []
    assert all_indices_where([42], lambda x: x == 42) == [0]
