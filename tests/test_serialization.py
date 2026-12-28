from __future__ import annotations

import csv
from datetime import date, datetime, timezone
from decimal import Decimal
from pathlib import Path
from uuid import UUID

import pytest

from codevault.serialization import (
    csv_to_dicts,
    dicts_to_csv,
    dump_dotenv,
    dump_ini_str,
    iter_csv_dicts,
    iter_ndjson,
    ndjson_dumps,
    ndjson_loads,
    parse_dotenv,
    parse_ini_str,
    pretty_json,
    read_csv,
    read_dotenv,
    read_json,
    read_ndjson,
    safe_json_loads,
    write_csv,
    write_dotenv,
    write_json,
    write_ndjson,
)


def test_safe_json_loads() -> None:
    assert safe_json_loads('{"ok": true}', expected_type=dict) == {"ok": True}
    assert safe_json_loads("[1, 2]", expected_type=dict, default={}) == {}
    assert safe_json_loads("{bad", default={"fallback": 1}) == {"fallback": 1}


def test_pretty_json_handles_extended_types() -> None:
    uid = UUID("550e8400-e29b-41d4-a716-446655440000")
    payload = {
        "b": 1,
        "a": Decimal("2.5"),
        "when": datetime(2026, 1, 1, 12, 0, tzinfo=timezone.utc),
        "day": date(2026, 1, 1),
        "path": Path("folder/file.txt"),
        "id": uid,
        "tags": {"b", "a"},
    }
    text = pretty_json(payload)
    assert '"a": 2.5' in text
    assert '"tags": [\n    "a",\n    "b"\n  ]' in text
    assert '"id": "550e8400-e29b-41d4-a716-446655440000"' in text

    with pytest.raises(TypeError, match="not JSON serializable"):
        pretty_json({"bad": object()})


def test_read_and_write_json(tmp_path: Path) -> None:
    target = tmp_path / "nested" / "config.json"
    write_json(target, {"env": "prod", "retries": 3})
    assert read_json(target) == {"env": "prod", "retries": 3}


def test_csv_helpers(tmp_path: Path) -> None:
    raw = "name, role \n Ada , engineer \nGrace, admiral\n"
    parsed = csv_to_dicts(raw, strip_whitespace=True)
    assert parsed == [
        {"name": "Ada", "role": "engineer"},
        {"name": "Grace", "role": "admiral"},
    ]
    assert csv_to_dicts("   ") == []
    assert dicts_to_csv([]) == ""

    csv_text = dicts_to_csv([{"a": 1, "b": 2}, {"a": 3, "c": 4}])
    assert csv_text == "a,b,c\n1,2,\n3,,4\n"

    csv_path = tmp_path / "users.csv"
    write_csv(csv_path, parsed, fieldnames=["name", "role"])
    assert read_csv(csv_path) == parsed


def test_ndjson_loads_and_dumps() -> None:
    items = [{"id": 1, "ok": True}, {"id": 2, "ok": False}]
    dumped = ndjson_dumps(items)
    assert dumped == '{"id": 1, "ok": true}\n{"id": 2, "ok": false}\n'
    assert ndjson_loads(dumped + "\n") == items
    assert ndjson_dumps([]) == ""
    assert ndjson_loads("  \n\n ") == []


def test_read_and_write_ndjson(tmp_path: Path) -> None:
    target = tmp_path / "events.ndjson"
    records = [{"event": "start", "seq": 1}, {"event": "stop", "seq": 2}]
    write_ndjson(target, records)
    assert read_ndjson(target) == records


def test_parse_and_dump_dotenv() -> None:
    raw = (
        "# comment\n"
        "export PORT=8080\n"
        'GREETING="hello world" # inline\n'
        "SINGLE='abc'\n"
        "PLAIN=ok # note\n"
        "INVALID_LINE\n"
        "=missing_key\n"
    )
    assert parse_dotenv(raw) == {
        "PORT": "8080",
        "GREETING": "hello world",
        "SINGLE": "abc",
        "PLAIN": "ok",
    }
    dumped = dump_dotenv({"PORT": 8080, "MSG": "hello world"})
    assert dumped == 'MSG="hello world"\nPORT=8080\n'
    assert dump_dotenv({}) == ""


def test_parse_and_dump_ini_str() -> None:
    sections = {"Server": {"Host": "127.0.0.1", "Port": "8080", "FMT": "%s"}}
    ini_text = dump_ini_str(sections)
    assert parse_ini_str(ini_text) == sections
    assert parse_ini_str("") == {}


def test_iter_ndjson_and_iter_csv_dicts(tmp_path: Path) -> None:
    ndjson_file = tmp_path / "stream.ndjson"
    ndjson_file.write_text('{"id": 1}\n\n{"id": 2}\n', encoding="utf-8")
    assert list(iter_ndjson(ndjson_file)) == [{"id": 1}, {"id": 2}]

    csv_file = tmp_path / "users.csv"
    csv_file.write_text("name;role\nAda;admin\nGrace;eng\n", encoding="utf-8")
    assert list(iter_csv_dicts(csv_file, delimiter=";")) == [
        {"name": "Ada", "role": "admin"},
        {"name": "Grace", "role": "eng"},
    ]


def test_csv_parsers_normalize_short_rows_and_reject_extra_cells(tmp_path: Path) -> None:
    raw = "name, role\nAda\nGrace, engineer \n"
    expected = [
        {"name": "Ada", "role": ""},
        {"name": "Grace", "role": "engineer"},
    ]
    assert csv_to_dicts(raw, strip_whitespace=True) == expected

    path = tmp_path / "ragged.csv"
    path.write_text(raw, encoding="utf-8")
    assert list(iter_csv_dicts(path, strip_whitespace=True)) == expected

    malformed = "name\nAda,unexpected\n"
    path.write_text(malformed, encoding="utf-8")
    with pytest.raises(csv.Error, match="more fields than the header"):
        csv_to_dicts(malformed)
    with pytest.raises(csv.Error, match="more fields than the header"):
        list(iter_csv_dicts(path))


@pytest.mark.parametrize(
    ("raw", "delimiter", "strip"),
    [
        ("name,name\nAda,Grace\n", ",", False),
        ("name, name\nAda,Grace\n", ",", True),
        ('"a;b";other;"a;b"\r\n', ";", False),
        ("name,\u00a0name \n", ",", True),
        (",,\n", ",", False),
        ("\t\t\n", "\t", False),
    ],
)
def test_duplicate_headers_fail_before_yielding(
    tmp_path: Path, raw: str, delimiter: str, strip: bool
) -> None:
    path = tmp_path / "duplicate.csv"
    path.write_bytes(raw.encode())
    with pytest.raises(csv.Error, match="duplicate field names"):
        csv_to_dicts(raw, delimiter=delimiter, strip_whitespace=strip)
    with pytest.raises(csv.Error, match="duplicate field names"):
        read_csv(path, delimiter=delimiter, strip_whitespace=strip)
    with pytest.raises(csv.Error, match="duplicate field names"):
        next(iter_csv_dicts(path, delimiter=delimiter, strip_whitespace=strip))


def test_csv_preserves_distinct_quoted_headers_and_line_endings(tmp_path: Path) -> None:
    raw = '"a\r\nb","a\nb",name, name,Name\r"1\r\n2",3,Ada,Grace,Lin\r'
    expected = [{"a\r\nb": "1\r\n2", "a\nb": "3", "name": "Ada", " name": "Grace", "Name": "Lin"}]
    path = tmp_path / "distinct.csv"
    path.write_bytes(raw.encode())
    assert csv_to_dicts(raw) == expected
    assert read_csv(path) == expected
    assert list(iter_csv_dicts(path)) == expected


def test_duplicate_output_fields_do_not_replace_existing_file(tmp_path: Path) -> None:
    path = tmp_path / "existing.csv"
    original = b"id,value\r\n1,keep\r\n"
    path.write_bytes(original)
    with pytest.raises(csv.Error, match="duplicate field names"):
        dicts_to_csv([], fieldnames=("id", "id"))
    with pytest.raises(csv.Error, match="duplicate field names"):
        write_csv(path, [{"id": 2, "value": "new"}], fieldnames=["id", "id"])
    assert path.read_bytes() == original

    # Explicit projection and ordering remain supported.
    assert dicts_to_csv([{"a": 1, "b": 2, "c": 3}], fieldnames=("c", "a")) == "c,a\n3,1\n"


def test_read_and_write_dotenv(tmp_path: Path) -> None:
    env_path = tmp_path / ".env"
    write_dotenv(env_path, {"PORT": 8000, "APP_NAME": "Code Vault"})
    assert read_dotenv(env_path) == {"APP_NAME": "Code Vault", "PORT": "8000"}
    with pytest.raises(FileNotFoundError):
        read_dotenv(tmp_path / "missing.env")
