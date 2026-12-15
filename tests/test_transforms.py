from __future__ import annotations

import math

import pytest

from codevault.transforms import (
    DictDiff,
    coerce_bool,
    coerce_float,
    coerce_int,
    count_missing_fields,
    deduplicate_records,
    diff_dicts,
    drop_null_fields,
    flatten_records,
    group_aggregate,
    map_values,
    normalize_record_keys,
    normalize_whitespace,
    pivot_counts,
    pivot_records,
    records_to_index,
    rename_keys,
    sanitize_record_strings,
    select_fields,
    unflatten_records,
)


def test_records_to_index() -> None:
    rows = [{"id": 1, "name": "Ada"}, {"id": 2, "name": "Grace"}]
    assert records_to_index(rows, "id") == {
        1: {"id": 1, "name": "Ada"},
        2: {"id": 2, "name": "Grace"},
    }
    with pytest.raises(KeyError, match="missing"):
        records_to_index([{"name": "NoID"}], "id")
    with pytest.raises(ValueError, match="Duplicate"):
        records_to_index([{"id": 1}, {"id": 1}], "id")
    assert records_to_index([{"id": 1, "v": 1}, {"id": 1, "v": 2}], "id", allow_overwrite=True) == {
        1: {"id": 1, "v": 2}
    }


def test_pivot_records() -> None:
    rows = [
        {"team": "core", "env": "dev", "count": 2},
        {"team": "core", "env": "prod", "count": 5},
        {"team": "core", "env": "dev", "count": 3},
    ]
    assert pivot_records(rows, index_key="team", column_key="env", value_key="count") == {
        "core": {"dev": 3, "prod": 5}
    }
    assert pivot_records(
        rows,
        index_key="team",
        column_key="env",
        value_key="count",
        aggregator=sum,
    ) == {"core": {"dev": 5, "prod": 5}}


def test_rename_keys() -> None:
    assert rename_keys({"old": 1, "keep": 2}, {"old": "new"}) == {"new": 1, "keep": 2}
    with pytest.raises(ValueError, match="collision"):
        rename_keys({"a": 1, "b": 2}, {"a": "b"})


def test_coerce_bool() -> None:
    for val in (True, 1, "true", "YES", "on", " 1 "):
        assert coerce_bool(val) is True
    for val in (False, 0, "false", "No", "OFF", " 0 "):
        assert coerce_bool(val) is False
    assert coerce_bool("maybe", default=False) is False
    with pytest.raises(ValueError, match="Cannot coerce"):
        coerce_bool("maybe")


def test_normalize_whitespace() -> None:
    assert normalize_whitespace("  hello \t  world \n ") == "hello world"


def test_diff_dicts() -> None:
    diff = diff_dicts({"a": 1, "b": 2, "same": 0}, {"b": 3, "c": 4, "same": 0})
    assert diff == DictDiff(added={"c": 4}, removed={"a": 1}, changed={"b": (2, 3)})


def test_map_values_and_select_fields() -> None:
    assert map_values({"a": 1, "b": 2}, lambda x: x * 10) == {"a": 10, "b": 20}
    assert select_fields([{"a": 1, "b": 2}, {"a": 3}], ["a", "c"]) == [{"a": 1}, {"a": 3}]


def test_group_aggregate() -> None:
    rows = [
        {"dept": "eng", "cost": 10},
        {"dept": "ops", "cost": 5},
        {"dept": "eng", "cost": 15},
    ]
    assert group_aggregate(rows, group_key="dept", value_key="cost") == {"eng": 25, "ops": 5}
    assert group_aggregate(rows, group_key="dept", value_key="cost", aggregator=len) == {
        "eng": 2,
        "ops": 1,
    }
    assert group_aggregate([], group_key="dept", value_key="cost") == {}


def test_coerce_int_and_float() -> None:
    assert coerce_int(10) == 10
    assert coerce_int(" -42 ") == -42
    assert coerce_int(5.0) == 5
    assert coerce_int(True, default=-1) == -1
    assert coerce_int(3.7, default=0) == 0
    assert coerce_int("abc", default=9) == 9
    with pytest.raises(ValueError, match="bool"):
        coerce_int(False)
    with pytest.raises(ValueError, match="Cannot coerce"):
        coerce_int("3.14")

    assert coerce_float(3) == 3.0
    assert coerce_float(" 2.5 ") == 2.5
    assert coerce_float(True, default=0.0) == 0.0
    assert coerce_float("nan", default=-1.0) == -1.0
    assert math.isnan(coerce_float("nan", allow_nan=True))
    assert coerce_float(object(), default=1.5) == 1.5
    with pytest.raises(ValueError, match="bool"):
        coerce_float(True)
    with pytest.raises(ValueError, match="Non-finite"):
        coerce_float("inf")
    with pytest.raises(ValueError, match="Cannot coerce"):
        coerce_float("bad")
    with pytest.raises(ValueError, match="Cannot coerce"):
        coerce_float(object())


def test_deduplicate_records_and_sanitize_strings() -> None:
    rows = [
        {"org": "a", "user": "1", "v": "first"},
        {"org": "a", "user": "1", "v": "dup"},
        {"org": "b", "user": "1", "v": "other"},
    ]
    assert deduplicate_records(rows, ["org", "user"]) == [
        {"org": "a", "user": "1", "v": "first"},
        {"org": "b", "user": "1", "v": "other"},
    ]
    with pytest.raises(ValueError, match="empty"):
        deduplicate_records(rows, [])

    cleaned = sanitize_record_strings({"name": "  Ada   Lovelace \n", "age": 36})
    assert cleaned == {"name": "Ada Lovelace", "age": 36}


def test_flatten_and_unflatten_records() -> None:
    nested = [{"user": {"name": "Ada"}, "id": 1}, {"user": {"name": "Grace"}, "id": 2}]
    flat = flatten_records(nested)
    assert flat == [{"user.name": "Ada", "id": 1}, {"user.name": "Grace", "id": 2}]
    assert unflatten_records(flat) == nested


def test_pivot_counts_and_normalize_record_keys() -> None:
    events = [
        {"service": "auth", "status": 200},
        {"service": "auth", "status": 200},
        {"service": "auth", "status": 401},
        {"service": "billing", "status": 500},
    ]
    assert pivot_counts(events, "service", "status") == {
        "auth": {200: 2, 401: 1},
        "billing": {500: 1},
    }
    assert pivot_counts([], "service", "status") == {}

    rows = [{"userId": 1, "MetaData": {"FirstName": "Ada"}}]
    assert normalize_record_keys(rows) == [{"user_id": 1, "meta_data": {"FirstName": "Ada"}}]
    assert normalize_record_keys(rows, case="lower", recursive=True) == [
        {"userid": 1, "metadata": {"firstname": "Ada"}}
    ]
    assert normalize_record_keys([{" a ": 1}], case="upper") == [{"A": 1}]
    with pytest.raises(ValueError, match="Unsupported case"):
        normalize_record_keys(rows, case="camel")  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="collision"):
        normalize_record_keys([{"userId": 1, "user_id": 2}])


def test_drop_null_fields() -> None:
    rows: list[dict[str, object]] = [{"a": 1, "b": None}, {"a": 0, "b": ""}]
    assert drop_null_fields(rows) == [{"a": 1}, {"a": 0, "b": ""}]
    assert drop_null_fields([]) == []


def test_count_missing_fields() -> None:
    rows: list[dict[str, object]] = [{"a": 1, "b": None}, {"a": 2}, {"a": 3, "b": "ok"}]
    assert count_missing_fields(rows, ["a", "b", "c"]) == {"a": 0, "b": 2, "c": 3}
