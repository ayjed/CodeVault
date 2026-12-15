from __future__ import annotations

import pytest

from codevault.formatting import (
    align_columns,
    bullet_list,
    format_bool,
    format_bytes,
    format_currency,
    format_duration_hms,
    format_duration_ms,
    format_kv_list,
    format_list_oxford,
    format_number,
    format_ordinal,
    format_percentage,
    format_ratio,
    format_table,
    format_tree,
    highlight_matches,
    indent_lines,
    numbered_list,
    pluralize,
    progress_bar,
    quote_str,
    truncate_middle,
    wrap_brackets,
    wrap_parens,
    wrap_text,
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


def test_format_percentage_and_wrap_text() -> None:
    assert format_percentage(0.875) == "87.5%"
    assert format_percentage(75, decimals=0, is_fraction=False) == "75%"
    with pytest.raises(ValueError, match="decimals"):
        format_percentage(0.5, decimals=-1)

    wrapped = wrap_text("hello world test\n\nanother line here", width=12, indent="  ")
    assert wrapped == "  hello\n  world test\n\n  another\n  line here"
    with pytest.raises(ValueError, match="width"):
        wrap_text("hi", width=2, indent="   ")


def test_progress_bar() -> None:
    assert progress_bar(3, 10, width=10) == "[###-------] 30.0%"
    assert progress_bar(15, 10, width=5) == "[#####] 100.0%"
    assert progress_bar(-2, 10, width=5) == "[-----] 0.0%"
    assert progress_bar(0, 0, width=4) == "[####] 100.0%"
    with pytest.raises(ValueError, match="total"):
        progress_bar(1, -1)
    with pytest.raises(ValueError, match="width"):
        progress_bar(1, 10, width=0)
    with pytest.raises(ValueError, match="single characters"):
        progress_bar(1, 10, fill="==")


def test_format_kv_list_and_truncate_middle() -> None:
    assert format_kv_list({"env": "prod", "timeout": 30}) == "env    : prod\ntimeout: 30"
    assert format_kv_list({}) == ""

    assert truncate_middle("short", 10) == "short"
    assert truncate_middle("abcdef123456uvwxyz", 11) == "abcd...wxyz"
    assert truncate_middle("abcdef", 3, placeholder="...") == "..."
    assert truncate_middle("abcdef", 4, placeholder="...") == "a..."
    with pytest.raises(ValueError, match="non-negative"):
        truncate_middle("abc", -1)
    with pytest.raises(ValueError, match="at least len"):
        truncate_middle("abcdef", 2, placeholder="...")


def test_format_tree() -> None:
    rendered = format_tree(
        {"src": {"app.py": None, "ver": "1.0"}, "README.md": None},
        root_label="project",
    )
    assert rendered == (
        "project\n"
        "├── src\n"
        "│   ├── app.py\n"
        "│   └── ver: 1.0\n"
        "└── README.md"
    )
    assert format_tree({}) == ""


def test_format_ordinal_and_oxford() -> None:
    assert [format_ordinal(n) for n in (1, 2, 3, 4, 11, 12, 13, 21, -2)] == [
        "1st",
        "2nd",
        "3rd",
        "4th",
        "11th",
        "12th",
        "13th",
        "21st",
        "-2nd",
    ]
    assert format_list_oxford([]) == ""
    assert format_list_oxford(["one"]) == "one"
    assert format_list_oxford(["one", "two"]) == "one and two"
    assert format_list_oxford(["a", "b", "c"], conjunction="or") == "a, b, or c"


def test_format_ratio_and_align_columns() -> None:
    assert format_ratio(1920, 1080) == "16:9"
    assert format_ratio(4, 2, separator="/") == "2/1"
    with pytest.raises(ValueError, match="positive"):
        format_ratio(0, 5)
    with pytest.raises(ValueError, match="positive"):
        format_ratio(5, -1)

    rendered = align_columns(
        [["name", "qty", "tag"], ["tea", 5], ["coffee", 120, "hot"]],
        alignments=["left", "right", "center"],
    )
    assert rendered == "name    qty  tag\ntea       5\ncoffee  120  hot"
    assert align_columns([]) == ""
    assert align_columns([[]]) == ""
    with pytest.raises(ValueError, match="Unsupported alignment"):
        align_columns([["a"]], alignments=["justify"])  # type: ignore[list-item]


def test_highlight_matches() -> None:
    assert highlight_matches("Hello hello", "hello") == "[Hello] [hello]"
    assert (
        highlight_matches("Hello hello", "hello", before="**", after="**", ignore_case=False)
        == "Hello **hello**"
    )
    assert highlight_matches("a+b=c", "a+b") == "[a+b]=c"
    with pytest.raises(ValueError, match="must not be empty"):
        highlight_matches("abc", "")


def test_format_duration_ms() -> None:
    assert format_duration_ms(0) == "0ms"
    assert format_duration_ms(450) == "450ms"
    assert format_duration_ms(1250) == "1.25s"
    assert format_duration_ms(90_000) == "1.50m"
    with pytest.raises(ValueError, match="non-negative"):
        format_duration_ms(-1)


def test_bullet_list() -> None:
    assert bullet_list(["a", "b"]) == "- a\n- b"
    assert bullet_list([1, 2], bullet="*", indent=2) == "  * 1\n  * 2"
    assert bullet_list([]) == ""
    with pytest.raises(ValueError, match="non-negative"):
        bullet_list(["a"], indent=-1)


def test_format_duration_hms() -> None:
    assert format_duration_hms(0) == "00:00:00"
    assert format_duration_hms(3661.9) == "01:01:01"
    with pytest.raises(ValueError, match="non-negative"):
        format_duration_hms(-1)


def test_numbered_list() -> None:
    assert numbered_list(["a", "b"]) == "1. a\n2. b"
    assert numbered_list(["x"], start=3, indent=2) == "  3. x"
    assert numbered_list([]) == ""
    with pytest.raises(ValueError, match="non-negative"):
        numbered_list(["a"], indent=-1)


def test_quote_str() -> None:
    assert quote_str('say "hi"') == '"say \\"hi\\""'
    assert quote_str("it's", quote="'") == "'it\\'s'"


def test_format_bool() -> None:
    assert format_bool(True) == "yes"
    assert format_bool(False) == "no"
    assert format_bool(True, true_text="enabled", false_text="disabled") == "enabled"


def test_wrap_parens_and_brackets() -> None:
    assert wrap_parens("abc") == "(abc)"
    assert wrap_brackets("abc") == "[abc]"
