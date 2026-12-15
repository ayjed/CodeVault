"""Human-friendly display formatting utilities."""

from __future__ import annotations

import math
import re
import textwrap
from collections.abc import Iterable, Mapping, Sequence
from typing import Any, Literal


def format_bytes(size: int, *, binary: bool = False, decimals: int = 2) -> str:
    """Format a byte count into human-readable units (SI ``KB/MB`` or IEC ``KiB/MiB``).

    Raises:
        ValueError: If ``size < 0`` or ``decimals < 0``.

    Example:
        >>> format_bytes(1536, binary=True)
        '1.50 KiB'
    """
    if size < 0:
        raise ValueError("size must be non-negative")
    if decimals < 0:
        raise ValueError("decimals must be non-negative")
    if size < (1024 if binary else 1000):
        return f"{size} B"

    base = 1024.0 if binary else 1000.0
    units = (
        ("B", "KiB", "MiB", "GiB", "TiB", "PiB")
        if binary
        else ("B", "KB", "MB", "GB", "TB", "PB")
    )
    value = float(size)
    idx = 0
    while value >= base and idx < len(units) - 1:
        value /= base
        idx += 1
    return f"{value:.{decimals}f} {units[idx]}"


def format_number(
    value: int | float,
    *,
    decimals: int | None = None,
    thousands_sep: str = ",",
) -> str:
    """Format a number with a custom thousands separator and optional decimal places.

    Example:
        >>> format_number(1234567.891, decimals=2)
        '1,234,567.89'
    """
    if decimals is not None:
        if decimals < 0:
            raise ValueError("decimals must be non-negative")
        formatted = f"{value:,.{decimals}f}"
    else:
        formatted = f"{value:,}"
    if thousands_sep != ",":
        formatted = formatted.replace(",", thousands_sep)
    return formatted


def format_currency(
    amount: float,
    *,
    symbol: str = "$",
    decimals: int = 2,
    thousands_sep: str = ",",
) -> str:
    """Format a numeric monetary amount with sign before currency symbol.

    Example:
        >>> format_currency(-1234.5)
        '-$1,234.50'
    """
    if decimals < 0:
        raise ValueError("decimals must be non-negative")
    sign = "-" if amount < 0 else ""
    formatted = format_number(abs(amount), decimals=decimals, thousands_sep=thousands_sep)
    return f"{sign}{symbol}{formatted}"


def pluralize(
    count: int,
    singular: str,
    plural: str | None = None,
    *,
    include_count: bool = True,
) -> str:
    """Return singular or plural word form based on ``count``.

    Example:
        >>> pluralize(3, "item")
        '3 items'
        >>> pluralize(1, "child", "children")
        '1 child'
    """
    word = singular if abs(count) == 1 else (plural if plural is not None else f"{singular}s")
    return f"{count} {word}" if include_count else word


def format_table(
    rows: Iterable[Sequence[Any]],
    *,
    headers: Sequence[str] | None = None,
    markdown: bool = False,
) -> str:
    """Render tabular data as a clean aligned text or Markdown table.

    Example:
        >>> print(format_table([["Ada", 36]], headers=["Name", "Age"], markdown=True))
        | Name | Age |
        | ---- | --- |
        | Ada  | 36  |
    """
    str_rows = [[str(cell) for cell in row] for row in rows]
    str_headers = [str(h) for h in headers] if headers is not None else None

    col_count = max(
        [len(str_headers) if str_headers else 0, *(len(r) for r in str_rows)],
        default=0,
    )
    if col_count == 0:
        return ""

    padded_rows = [r + [""] * (col_count - len(r)) for r in str_rows]
    header_pad = [str_headers + [""] * (col_count - len(str_headers))] if str_headers else []
    all_rows = header_pad + padded_rows
    widths = [max(len(row[idx]) for row in all_rows) for idx in range(col_count)]

    def _fmt_row(row: list[str]) -> str:
        cells = [row[idx].ljust(widths[idx]) for idx in range(col_count)]
        if markdown:
            return "| " + " | ".join(cells) + " |"
        return " | ".join(cells)

    lines: list[str] = []
    if str_headers is not None:
        header_row = str_headers + [""] * (col_count - len(str_headers))
        lines.append(_fmt_row(header_row))
        sep_cells = ["-" * max(widths[idx], 3 if markdown else 1) for idx in range(col_count)]
        if markdown:
            lines.append("| " + " | ".join(sep_cells) + " |")
        else:
            lines.append("-+-".join(sep_cells))

    lines.extend(_fmt_row(row) for row in padded_rows)
    return "\n".join(lines)


def indent_lines(text: str, prefix: str = "    ", *, skip_empty: bool = True) -> str:
    """Indent lines of ``text`` with ``prefix``.

    Example:
        >>> indent_lines("a\\n\\nb", prefix="> ")
        '> a\\n\\n> b'
    """
    lines = text.splitlines()
    out = [
        prefix + line if (line or not skip_empty) else line
        for line in lines
    ]
    result = "\n".join(out)
    if text.endswith("\n"):
        result += "\n"
    return result


def format_percentage(
    value: float,
    *,
    decimals: int = 1,
    is_fraction: bool = True,
) -> str:
    """Format a fraction (``0.75``) or raw percentage (``75.0``) as ``'75.0%'``.

    Raises:
        ValueError: If ``decimals < 0``.

    Example:
        >>> format_percentage(0.875)
        '87.5%'
    """
    if decimals < 0:
        raise ValueError("decimals must be non-negative")
    pct = value * 100.0 if is_fraction else float(value)
    return f"{pct:.{decimals}f}%"


def wrap_text(text: str, width: int = 80, *, indent: str = "") -> str:
    """Wrap paragraphs in ``text`` to ``width`` characters preserving paragraph breaks.

    Raises:
        ValueError: If ``width <= len(indent)``.
    """
    if width <= len(indent):
        raise ValueError("width must be greater than len(indent)")
    paragraphs = text.splitlines()
    wrapped = [
        textwrap.fill(
            para,
            width=width,
            initial_indent=indent,
            subsequent_indent=indent,
        )
        if para.strip()
        else ""
        for para in paragraphs
    ]
    return "\n".join(wrapped)


def progress_bar(
    current: float,
    total: float,
    *,
    width: int = 20,
    fill: str = "#",
    empty: str = "-",
) -> str:
    """Render an ASCII progress bar string such as ``'[######--------------] 30.0%'``.

    Raises:
        ValueError: If ``total < 0``, ``width < 1``, or ``fill``/``empty`` are not 1-char strings.

    Example:
        >>> progress_bar(3, 10, width=10)
        '[###-------] 30.0%'
    """
    if total < 0:
        raise ValueError("total must be non-negative")
    if width < 1:
        raise ValueError("width must be at least 1")
    if len(fill) != 1 or len(empty) != 1:
        raise ValueError("fill and empty must be single characters")

    ratio = 1.0 if total == 0 else max(0.0, min(1.0, current / total))
    filled = round(ratio * width)
    bar = f"{fill * filled}{empty * (width - filled)}"
    return f"[{bar}] {ratio * 100.0:.1f}%"


def format_kv_list(items: Mapping[str, Any], *, sep: str = ": ") -> str:
    """Format a key-value mapping into aligned ``key: value`` lines."""
    if not items:
        return ""
    width = max(len(str(k)) for k in items)
    return "\n".join(f"{str(k).ljust(width)}{sep}{v}" for k, v in items.items())


def truncate_middle(text: str, max_length: int, *, placeholder: str = "...") -> str:
    """Truncate the middle of ``text`` while preserving both prefix and suffix.

    Example:
        >>> truncate_middle("abcdef123456uvwxyz", 11)
        'abcd...wxyz'
    """
    if max_length < 0:
        raise ValueError("max_length must be non-negative")
    if len(text) <= max_length:
        return text
    if len(placeholder) > max_length:
        raise ValueError("max_length must be at least len(placeholder)")
    keep = max_length - len(placeholder)
    if keep == 0:
        return placeholder
    left = (keep + 1) // 2
    right = keep - left
    end = text[-right:] if right > 0 else ""
    return f"{text[:left]}{placeholder}{end}"


def format_tree(tree: Mapping[str, Any], *, root_label: str | None = None) -> str:
    """Render a nested mapping into an ASCII/Unicode directory-style tree.

    Leaf nodes use ``None`` or empty mappings as values; any non-mapping value
    is displayed inline as ``key: value``.
    """
    lines: list[str] = [root_label] if root_label is not None else []

    def _walk(node: Mapping[str, Any], prefix: str) -> None:
        entries = list(node.items())
        for idx, (label, child) in enumerate(entries):
            is_last = idx == len(entries) - 1
            connector = "└── " if is_last else "├── "
            if isinstance(child, Mapping):
                lines.append(f"{prefix}{connector}{label}")
                extension = "    " if is_last else "│   "
                _walk(child, prefix + extension)
            elif child is None:
                lines.append(f"{prefix}{connector}{label}")
            else:
                lines.append(f"{prefix}{connector}{label}: {child}")

    _walk(tree, "")
    return "\n".join(lines)


def format_ordinal(n: int) -> str:
    """Format an integer with its English ordinal suffix (e.g. ``1 -> '1st'``, ``11 -> '11th'``)."""
    abs_n = abs(n)
    suffix = (
        "th"
        if 11 <= (abs_n % 100) <= 13
        else {1: "st", 2: "nd", 3: "rd"}.get(abs_n % 10, "th")
    )
    return f"{n}{suffix}"


def format_list_oxford(items: Iterable[Any], *, conjunction: str = "and") -> str:
    """Join ``items`` with commas and an Oxford comma before ``conjunction``.

    Example:
        >>> format_list_oxford(["apples", "bananas", "cherries"])
        'apples, bananas, and cherries'
    """
    strs = [str(item) for item in items]
    if not strs:
        return ""
    if len(strs) == 1:
        return strs[0]
    if len(strs) == 2:
        return f"{strs[0]} {conjunction} {strs[1]}"
    return f"{', '.join(strs[:-1])}, {conjunction} {strs[-1]}"


def format_ratio(numerator: int, denominator: int, *, separator: str = ":") -> str:
    """Format integers ``numerator`` and ``denominator`` as a simplified ratio (e.g. ``'16:9'``).

    Raises:
        ValueError: If either value is not positive.

    Example:
        >>> format_ratio(1920, 1080)
        '16:9'
    """
    if numerator <= 0 or denominator <= 0:
        raise ValueError("numerator and denominator must both be positive")
    divisor = math.gcd(numerator, denominator)
    return f"{numerator // divisor}{separator}{denominator // divisor}"


_ALIGN_METHODS = {"left": str.ljust, "right": str.rjust, "center": str.center}


def align_columns(
    rows: Iterable[Sequence[Any]],
    *,
    alignments: Sequence[Literal["left", "right", "center"]] | None = None,
    sep: str = "  ",
) -> str:
    """Render ``rows`` as space-padded aligned columns without borders.

    Raises:
        ValueError: If an unsupported alignment specifier is given.

    Example:
        >>> align_columns([["a", 1], ["longer", 20]], alignments=["left", "right"])
        'a        1\\nlonger  20'
    """
    str_rows = [[str(cell) for cell in row] for row in rows]
    if not str_rows:
        return ""
    col_count = max((len(r) for r in str_rows), default=0)
    if col_count == 0:
        return "\n".join("" for _ in str_rows)

    widths = [
        max((len(r[idx]) if idx < len(r) else 0) for r in str_rows)
        for idx in range(col_count)
    ]
    align_specs: list[str] = []
    for idx in range(col_count):
        spec = alignments[idx] if alignments and idx < len(alignments) else "left"
        if spec not in _ALIGN_METHODS:
            raise ValueError(f"Unsupported alignment {spec!r}; expected left, right, or center")
        align_specs.append(spec)

    lines: list[str] = []
    for row in str_rows:
        padded = [
            _ALIGN_METHODS[align_specs[idx]](
                row[idx] if idx < len(row) else "",
                widths[idx],
            )
            for idx in range(col_count)
        ]
        lines.append(sep.join(padded).rstrip())
    return "\n".join(lines)


def highlight_matches(
    text: str,
    query: str,
    *,
    before: str = "[",
    after: str = "]",
    ignore_case: bool = True,
) -> str:
    """Wrap all occurrences of ``query`` in ``text`` with ``before`` and ``after`` markers.

    Preserves the original casing of matched substrings.

    Raises:
        ValueError: If ``query`` is empty.

    Example:
        >>> highlight_matches("CodeVault vault", "vault")
        'Code[Vault] [vault]'
    """
    if not query:
        raise ValueError("query must not be empty")
    flags = re.IGNORECASE if ignore_case else 0
    pattern = re.compile(re.escape(query), flags)
    return pattern.sub(lambda match: f"{before}{match.group(0)}{after}", text)


def format_duration_ms(milliseconds: float) -> str:
    """Format a non-negative duration in milliseconds into ``ms``, ``s``, or ``m``.

    Raises:
        ValueError: If ``milliseconds < 0``.

    Example:
        >>> format_duration_ms(450), format_duration_ms(1250)
        ('450ms', '1.25s')
    """
    if milliseconds < 0:
        raise ValueError("milliseconds must be non-negative")
    if milliseconds < 1000:
        return f"{milliseconds:.0f}ms"
    if milliseconds < 60_000:
        return f"{milliseconds / 1000:.2f}s"
    return f"{milliseconds / 60_000:.2f}m"


def bullet_list(items: Iterable[Any], *, bullet: str = "-", indent: int = 0) -> str:
    """Format ``items`` as a bulleted list with optional leading ``indent`` spaces.

    Raises:
        ValueError: If ``indent < 0``.

    Example:
        >>> bullet_list(["one", "two"])
        '- one\\n- two'
    """
    if indent < 0:
        raise ValueError("indent must be non-negative")
    prefix = " " * indent
    return "\n".join(f"{prefix}{bullet} {item}" for item in items)


def format_duration_hms(seconds: float) -> str:
    """Format non-negative ``seconds`` as ``HH:MM:SS``.

    Raises:
        ValueError: If ``seconds < 0``.
    """
    if seconds < 0:
        raise ValueError("seconds must be non-negative")
    total = int(seconds)
    hours, rem = divmod(total, 3600)
    minutes, secs = divmod(rem, 60)
    return f"{hours:02d}:{minutes:02d}:{secs:02d}"


def numbered_list(items: Iterable[Any], *, start: int = 1, indent: int = 0) -> str:
    """Format ``items`` as a numbered list starting at ``start``.

    Raises:
        ValueError: If ``indent < 0``.
    """
    if indent < 0:
        raise ValueError("indent must be non-negative")
    prefix = " " * indent
    return "\n".join(f"{prefix}{idx}. {item}" for idx, item in enumerate(items, start=start))


def quote_str(text: str, *, quote: str = '"') -> str:
    """Wrap ``text`` in ``quote`` characters, escaping internal occurrences."""
    escaped = text.replace("\\", "\\\\").replace(quote, f"\\{quote}")
    return f"{quote}{escaped}{quote}"


def format_bool(
    value: bool,
    *,
    true_text: str = "yes",
    false_text: str = "no",
) -> str:
    """Format a boolean ``value`` as human-readable text."""
    return true_text if value else false_text


def wrap_parens(text: str) -> str:
    """Wrap ``text`` in parentheses ``(...)``."""
    return f"({text})"


def wrap_brackets(text: str) -> str:
    """Wrap ``text`` in square brackets ``[...]``."""
    return f"[{text}]"
