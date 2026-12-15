from __future__ import annotations

import pytest

from codevault.formatting import (
    format_bytes,
    format_currency,
    format_number,
    format_table,
    indent_lines,
    pluralize,
)


def test_format_bytes() -> None:
    assert format_bytes(512) == "512 B"
    assert format_bytes(1500) == "1.50 KB"
    assert format_bytes(1536, binary=True) == "1.50 KiB"
    assert format_bytes(1024 * 1024, binary=True, decimals=0) == "1 MiB"
    with pytest.raises(ValueError, match="size"):
        format_bytes(-1)
    with pytest.raises(ValueError, match="decimals"):
        format_bytes(100, decimals=-1)


def test_format_number_and_currency() -> None:
    assert format_number(1234567) == "1,234,567"
    assert format_number(1234567.891, decimals=2) == "1,234,567.89"
    assert format_number(1234567, thousands_sep="_") == "1_234_567"
    assert format_currency(1234.5) == "$1,234.50"
    assert format_currency(-1234.5, symbol="€") == "-€1,234.50"
    with pytest.raises(ValueError, match="decimals"):
        format_number(1, decimals=-1)
    with pytest.raises(ValueError, match="decimals"):
        format_currency(1, decimals=-1)


def test_pluralize() -> None:
    assert pluralize(1, "item") == "1 item"
    assert pluralize(0, "item") == "0 items"
    assert pluralize(3, "item") == "3 items"
    assert pluralize(2, "child", "children") == "2 children"
    assert pluralize(1, "child", "children", include_count=False) == "child"


def test_format_table() -> None:
    md = format_table([["Ada", 36], ["Grace", 85]], headers=["Name", "Age"], markdown=True)
    assert md == (
        "| Name  | Age |\n"
        "| ----- | --- |\n"
        "| Ada   | 36  |\n"
        "| Grace | 85  |"
    )
    plain = format_table([["a", "b"]], headers=["H1", "H2"])
    assert "H1 | H2" in plain
    assert "--+--" in plain
    assert format_table([]) == ""


def test_indent_lines() -> None:
    assert indent_lines("a\n\nb\n", prefix="> ") == "> a\n\n> b\n"
    assert indent_lines("a\n\nb", prefix="  ", skip_empty=False) == "  a\n  \n  b"
