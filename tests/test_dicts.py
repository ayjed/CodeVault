from __future__ import annotations

import pytest

from codevault.dicts import (
    compact_dict,
    count_value_types,
    deep_count_keys,
    deep_count_leaves,
    deep_delete,
    deep_diff,
    deep_freeze,
    deep_get,
    deep_get_many,
    deep_has_all,
    deep_has_any,
    deep_merge,
    deep_set,
    deep_set_default,
    dict_difference,
    dict_has_only_keys,
    dict_intersection,
    dict_subset,
    ensure_defaults,
    filter_by_keys,
    filter_by_values,
    filter_dict,
    filter_keys,
    filter_values,
    flatten_dict,
    flatten_keys_list,
    get_first_present,
    get_nested_or,
    has_all_keys,
    has_any_key,
    has_path,
    invert_dict,
    invert_dict_sets,
    invert_multi_dict,
    invert_unique,
    keys_sorted_by_value,
    map_keys,
    merge_all_shallow,
    merge_dicts_with,
    merge_prefer_left,
    omit,
    omit_keys,
    partition_dict,
    pick,
    pick_keys,
    pop_keys,
    pop_many,
    rename_dict_keys,
    select_by_prefix,
    strip_none_values,
    swap_dict_keys,
    unflatten_dict,
    update_if_present,
    values_sorted_by_key,
)


def test_deep_get() -> None:
    data = {"a": {"b": {"c": 42}}, "x": None}
    assert deep_get(data, "a.b.c") == 42
    assert deep_get(data, ["a", "b", "c"]) == 42
    assert deep_get(data, "x", default="missing") is None
    assert deep_get(data, "a.b.missing", default="fallback") == "fallback"
    assert deep_get(data, "a.b.c.d", default="nope") == "nope"
    with pytest.raises(ValueError, match="empty"):
        deep_get(data, "")
    with pytest.raises(ValueError, match="empty"):
        deep_get(data, [])


def test_deep_set_is_non_mutating() -> None:
    original = {"a": {"b": 1}, "scalar": 10}
    updated = deep_set(original, "a.c.d", 99)
    assert updated == {"a": {"b": 1, "c": {"d": 99}}, "scalar": 10}
    assert original == {"a": {"b": 1}, "scalar": 10}

    overwritten = deep_set(original, "scalar.nested", True)
    assert overwritten["scalar"] == {"nested": True}


def test_deep_merge() -> None:
    base = {"a": {"x": 1, "nested": {"k": 1}}, "b": [1, 2]}
    override = {"a": {"y": 2, "nested": {"k": 2}}, "c": 3}
    merged = deep_merge(base, override)
    assert merged == {"a": {"x": 1, "y": 2, "nested": {"k": 2}}, "b": [1, 2], "c": 3}
    merged["b"].append(3)
    assert base["b"] == [1, 2]
    assert deep_merge({"a": 1}, {"a": {"b": 2}}) == {"a": {"b": 2}}


def test_flatten_and_unflatten_dict() -> None:
    nested = {"user": {"name": "Ada", "meta": {"role": "admin"}}, "empty": {}}
    flat = flatten_dict(nested)
    assert flat == {"user.name": "Ada", "user.meta.role": "admin", "empty": {}}
    assert unflatten_dict(flat) == nested

    assert flatten_dict({"a": {"b": 1}}, sep="/") == {"a/b": 1}
    assert unflatten_dict({"a/b": 1}, sep="/") == {"a": {"b": 1}}

    with pytest.raises(ValueError, match="sep"):
        flatten_dict({}, sep="")
    with pytest.raises(ValueError, match="sep"):
        unflatten_dict({}, sep="")
    with pytest.raises(ValueError, match="conflict"):
        unflatten_dict({"a": 1, "a.b": 2})
    with pytest.raises(ValueError, match="conflict"):
        unflatten_dict({"a.b": 2, "a": 1})


def test_pick_and_omit() -> None:
    data = {"a": 1, "b": 2, "c": 3}
    assert pick(data, ["a", "c", "z"]) == {"a": 1, "c": 3}
    assert omit(data, ["b", "z"]) == {"a": 1, "c": 3}


def test_invert_dict() -> None:
    assert invert_dict({"a": 1, "b": 2}) == {1: "a", 2: "b"}
    with pytest.raises(ValueError, match="Duplicate"):
        invert_dict({"a": 1, "b": 1})
    assert invert_dict({"a": 1, "b": 1}, allow_overwrite=True) == {1: "b"}


def test_has_path_and_deep_delete() -> None:
    data = {"a": {"b": None, "c": 2}, "x": 10}
    assert has_path(data, "a.b") is True
    assert has_path(data, ["a", "c"]) is True
    assert has_path(data, "a.missing") is False
    assert has_path(data, "x.nested") is False

    deleted = deep_delete(data, "a.b")
    assert deleted == {"a": {"c": 2}, "x": 10}
    assert data == {"a": {"b": None, "c": 2}, "x": 10}
    assert deep_delete(data, "a.missing.nested") == data
    assert deep_delete(data, "x.nested") == data


def test_map_keys_and_filter_dict() -> None:
    assert map_keys({"a": 1, "b": 2}, str.upper) == {"A": 1, "B": 2}
    with pytest.raises(ValueError, match="collision"):
        map_keys({"a": 1, "A": 2}, str.lower)

    assert filter_dict({"a": 1, "b": 10, "c": 3}, lambda k, v: v >= 3 and k != "c") == {"b": 10}


def test_deep_diff() -> None:
    before = {"a": {"x": 1, "keep": 0}, "old": True}
    after = {"a": {"x": 2, "y": 3, "keep": 0}}
    assert deep_diff(before, after) == {
        "added": {"a.y": 3},
        "removed": {"old": True},
        "changed": {"a.x": (1, 2)},
    }
    assert deep_diff({"a": 1}, {"a": {"nested": 1}}) == {
        "added": {},
        "removed": {},
        "changed": {"a": (1, {"nested": 1})},
    }
    with pytest.raises(ValueError, match="sep"):
        deep_diff({}, {}, sep="")


def test_strip_none_values_and_ensure_defaults() -> None:
    raw = {"a": 1, "b": None, "nested": {"x": 2, "y": None}}
    assert strip_none_values(raw) == {"a": 1, "nested": {"x": 2, "y": None}}
    assert strip_none_values(raw, recursive=True) == {"a": 1, "nested": {"x": 2}}

    cfg = ensure_defaults({"db": {"host": "prod"}}, {"db": {"host": "localhost", "port": 5432}})
    assert cfg == {"db": {"host": "prod", "port": 5432}}


def test_deep_freeze() -> None:
    frozen = deep_freeze({"items": [1, {"x": 2}], "tags": {"a", "b"}, "label": "ok"})
    assert frozen["items"] == (1, {"x": 2})
    assert isinstance(frozen["tags"], frozenset)
    assert frozen["label"] == "ok"
    with pytest.raises(TypeError):
        frozen["label"] = "mutated"
    with pytest.raises(TypeError):
        frozen["items"][1]["x"] = 99


def test_merge_dicts_with() -> None:
    merged = merge_dicts_with(
        [{"a": [1], "b": [2]}, {"b": [3], "c": [4]}, {"b": [5]}],
        lambda x, y: [*x, *y],
    )
    assert merged == {"a": [1], "b": [2, 3, 5], "c": [4]}
    assert merge_dicts_with([], lambda x, y: x) == {}


def test_invert_multi_dict() -> None:
    assert invert_multi_dict({"a": 1, "b": 2, "c": 1}) == {1: ["a", "c"], 2: ["b"]}
    assert invert_multi_dict({}) == {}


def test_select_by_prefix() -> None:
    cfg = {"app_host": "0.0.0.0", "app_port": 8000, "db_url": "sqlite://"}
    assert select_by_prefix(cfg, "app_") == {"app_host": "0.0.0.0", "app_port": 8000}
    assert select_by_prefix(cfg, "app_", strip_prefix=True) == {"host": "0.0.0.0", "port": 8000}
    assert select_by_prefix(cfg, "missing_") == {}
    with pytest.raises(ValueError, match="empty"):
        select_by_prefix(cfg, "")


def test_partition_dict() -> None:
    high, low = partition_dict({"a": 1, "b": 10, "c": 2}, lambda _k, v: v >= 5)
    assert high == {"b": 10}
    assert low == {"a": 1, "c": 2}
    assert partition_dict({}, lambda _k, _v: True) == ({}, {})


def test_rename_dict_keys() -> None:
    assert rename_dict_keys({"a": 1, "b": 2}, {"a": "x", "missing": "y"}) == {"x": 1, "b": 2}
    with pytest.raises(ValueError, match="collision"):
        rename_dict_keys({"a": 1, "b": 2}, {"a": "b"})


def test_pop_keys() -> None:
    data = {"a": 1, "b": 2, "c": 3}
    removed = pop_keys(data, ["a", "c", "z"])
    assert removed == {"a": 1, "c": 3}
    assert data == {"b": 2}


def test_dict_subset() -> None:
    assert dict_subset({"a": 1}, {"a": 1, "b": 2})
    assert dict_subset({}, {"a": 1})
    assert not dict_subset({"a": 2}, {"a": 1, "b": 2})
    assert not dict_subset({"c": 1}, {"a": 1})


def test_compact_dict() -> None:
    assert compact_dict({"a": 1, "b": 0, "c": "", "d": None, "e": "ok"}) == {"a": 1, "e": "ok"}
    assert compact_dict({}) == {}


def test_get_first_present() -> None:
    cfg = {"port": 8080, "host": "localhost"}
    assert get_first_present(cfg, ["missing", "port", "host"]) == 8080
    assert get_first_present(cfg, ["x", "y"], default=0) == 0


def test_count_value_types() -> None:
    assert count_value_types({"a": 1, "b": "x", "c": 2}) == {"int": 2, "str": 1}
    assert count_value_types({}) == {}


def test_update_if_present() -> None:
    base = {"a": 1, "b": 2}
    assert update_if_present(base, {"b": 20, "c": 30}) == {"a": 1, "b": 20}
    assert base == {"a": 1, "b": 2}


def test_swap_dict_keys() -> None:
    assert swap_dict_keys({"a": 1, "b": 2, "c": 3}, "a", "b") == {"a": 2, "b": 1, "c": 3}
    with pytest.raises(KeyError):
        swap_dict_keys({"a": 1}, "a", "missing")


def test_filter_keys_and_values() -> None:
    data = {"a": 1, "bb": 10, "ccc": 2}
    assert filter_keys(data, lambda k: len(k) > 1) == {"bb": 10, "ccc": 2}
    assert filter_values(data, lambda v: v >= 5) == {"bb": 10}


def test_flatten_keys_list() -> None:
    assert flatten_keys_list({"b": 1, "a": {"y": 2, "x": 3}}) == ["a.x", "a.y", "b"]
    assert flatten_keys_list({}) == []


def test_keys_sorted_by_value() -> None:
    scores = {"bob": 20, "alice": 50, "carol": 30}
    assert keys_sorted_by_value(scores) == ["bob", "carol", "alice"]
    assert keys_sorted_by_value(scores, reverse=True) == ["alice", "carol", "bob"]


def test_get_nested_or() -> None:
    assert get_nested_or({"a": {"b": 42}}, "a.b") == 42
    assert get_nested_or({"a": 1}, "a.b", default="fallback") == "fallback"


def test_has_all_keys() -> None:
    assert has_all_keys({"a": 1, "b": 2}, ["a", "b"])
    assert not has_all_keys({"a": 1}, ["a", "b"])


def test_has_any_key() -> None:
    assert has_any_key({"a": 1, "b": 2}, ["z", "b"])
    assert not has_any_key({"a": 1}, ["x", "y"])


def test_merge_all_shallow() -> None:
    assert merge_all_shallow([{"a": 1, "b": 2}, {"b": 3, "c": 4}]) == {"a": 1, "b": 3, "c": 4}
    assert merge_all_shallow([]) == {}


def test_values_sorted_by_key() -> None:
    assert values_sorted_by_key({"b": 2, "a": 1, "c": 3}) == [1, 2, 3]
    assert values_sorted_by_key({"b": 2, "a": 1}, reverse=True) == [2, 1]


def test_dict_difference() -> None:
    assert dict_difference({"a": 1, "b": 2}, {"b": 9, "c": 3}) == {"a": 1}


def test_dict_intersection() -> None:
    assert dict_intersection({"a": 1, "b": 2}, {"b": 9, "c": 3}) == {"b": 2}


def test_dict_has_only_keys() -> None:
    assert dict_has_only_keys({"a": 1}, ["a", "b"])
    assert not dict_has_only_keys({"a": 1, "c": 2}, ["a", "b"])


def test_deep_has_all() -> None:
    cfg = {"db": {"host": "localhost", "port": 5432}}
    assert deep_has_all(cfg, ["db.host", "db.port"])
    assert not deep_has_all(cfg, ["db.host", "db.user"])


def test_deep_count_leaves() -> None:
    assert deep_count_leaves({"a": 1, "b": {"c": 2, "d": {"e": 3}}}) == 3
    assert deep_count_leaves({}) == 0


def test_deep_count_keys() -> None:
    assert deep_count_keys({"a": 1, "b": {"c": 2}}) == 3
    assert deep_count_keys({}) == 0


def test_deep_has_any() -> None:
    cfg = {"db": {"host": "localhost"}}
    assert deep_has_any(cfg, ["db.user", "db.host"])
    assert not deep_has_any(cfg, ["db.user", "db.port"])


def test_invert_dict_sets() -> None:
    assert invert_dict_sets({"a": 1, "b": 2, "c": 1}) == {1: {"a", "c"}, 2: {"b"}}


def test_deep_get_many() -> None:
    cfg = {"db": {"host": "localhost", "port": 5432}}
    assert deep_get_many(cfg, ["db.host", "db.user"], default="anon") == {
        "db.host": "localhost",
        "db.user": "anon",
    }


def test_deep_set_default() -> None:
    cfg: dict[str, object] = {"db": {"host": "localhost"}}
    assert deep_set_default(cfg, "db.host", "other") == {"db": {"host": "localhost"}}
    assert deep_set_default(cfg, "db.port", 5432) == {"db": {"host": "localhost", "port": 5432}}


def test_merge_prefer_left() -> None:
    assert merge_prefer_left({"a": 1}, {"a": 9, "b": 2}) == {"a": 1, "b": 2}


def test_pop_many() -> None:
    data = {"a": 1, "b": 2, "c": 3}
    assert pop_many(data, ["a", "c", "z"]) == {"a": 1, "c": 3}
    assert data == {"b": 2}


def test_invert_unique() -> None:
    assert invert_unique({"a": 1, "b": 2}) == {1: "a", 2: "b"}
    with pytest.raises(ValueError):
        invert_unique({"a": 1, "b": 1})


def test_filter_by_keys() -> None:
    assert filter_by_keys({"a": 1, "ab": 2, "c": 3}, lambda k: len(k) == 1) == {"a": 1, "c": 3}


def test_filter_by_values() -> None:
    assert filter_by_values({"a": 1, "b": 4, "c": 2}, lambda v: v >= 2) == {"b": 4, "c": 2}


def test_dicts_filter_empty_and_disjoint_regressions() -> None:
    assert filter_by_keys({}, lambda k: True) == {}
    assert filter_by_values({}, lambda v: True) == {}
    assert filter_by_keys({"a": 1}, lambda k: k == "z") == {}


def test_pick_keys_and_omit_keys() -> None:
    data = {"a": 1, "b": 2, "c": 3}
    assert pick_keys(data, ["a", "c", "z"]) == {"a": 1, "c": 3}
    assert omit_keys(data, ["b", "z"]) == {"a": 1, "c": 3}
