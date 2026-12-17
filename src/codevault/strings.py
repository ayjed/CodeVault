"""String and text manipulation utilities."""

from __future__ import annotations

import difflib
import re
import textwrap
import unicodedata
from collections.abc import Iterable, Mapping
from html.parser import HTMLParser
from typing import Any

_ANSI_ESCAPE_RE = re.compile(r"\x1b\[[0-9;]*[A-Za-z]|\x1b\][^\x07]*\x07")
_WORD_BOUNDARY_RE = re.compile(r"([A-Z]+)([A-Z][a-z])|([a-z\d])([A-Z])")
_NON_ALNUM_TOKEN_RE = re.compile(r"[^a-zA-Z0-9]+")
_PLACEHOLDER_RE = re.compile(r"\{\{\s*([a-zA-Z_][a-zA-Z0-9_]*)\s*\}\}")
_EMAIL_EXTRACT_RE = re.compile(
    r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+"
)
_URL_EXTRACT_RE = re.compile(r"https?://[^\s<>\"'\)\]]+")


def _split_words(text: str) -> list[str]:
    """Split camelCase, PascalCase, snake_case, kebab-case, and whitespace text into words."""
    normalized = _WORD_BOUNDARY_RE.sub(r"\1\3 \2\4", text)
    tokens = _NON_ALNUM_TOKEN_RE.split(normalized.strip())
    return [token for token in tokens if token]


def slugify(
    text: str,
    *,
    separator: str = "-",
    lowercase: bool = True,
    max_length: int | None = None,
) -> str:
    """Convert text into a URL-friendly slug.

    Normalizes Unicode characters to ASCII equivalents, replaces runs of
    non-alphanumeric characters with ``separator``, and strips leading or
    trailing separators.

    Args:
        text: Input string to slugify.
        separator: Word separator character or string. Defaults to ``"-"``.
        lowercase: Whether to lowercase the output. Defaults to ``True``.
        max_length: Optional maximum length of the resulting slug. Must be >= 0.

    Returns:
        A clean slug string.

    Raises:
        ValueError: If ``separator`` is empty or ``max_length`` is negative.

    Example:
        >>> slugify("Hello, Café World! 2026")
        'hello-cafe-world-2026'
    """
    if not separator:
        raise ValueError("separator must be a non-empty string")
    if max_length is not None and max_length < 0:
        raise ValueError("max_length must be non-negative")

    normalized = unicodedata.normalize("NFKD", text)
    ascii_text = normalized.encode("ascii", "ignore").decode("ascii")
    if lowercase:
        ascii_text = ascii_text.lower()

    escaped_sep = re.escape(separator)
    slug = re.sub(r"[^a-zA-Z0-9]+", separator, ascii_text)
    slug = re.sub(rf"(?:{escaped_sep})+", separator, slug).strip(separator)

    if max_length is not None:
        slug = slug[:max_length].rstrip(separator)
    return slug


def truncate(
    text: str,
    max_length: int,
    *,
    suffix: str = "...",
    preserve_words: bool = False,
) -> str:
    """Truncate ``text`` to at most ``max_length`` characters.

    Args:
        text: String to truncate.
        max_length: Maximum allowed length including ``suffix``.
        suffix: Ellipsis or trailing marker appended when truncated.
        preserve_words: Avoid cutting in the middle of a word when possible.

    Returns:
        The original text if it fits, otherwise a truncated string ending with ``suffix``.

    Raises:
        ValueError: If ``max_length`` is negative or smaller than ``len(suffix)`` when
            truncation is required.

    Example:
        >>> truncate("The quick brown fox", 12, preserve_words=True)
        'The quick...'
    """
    if max_length < 0:
        raise ValueError("max_length must be non-negative")
    if len(text) <= max_length:
        return text
    if len(suffix) > max_length:
        raise ValueError("max_length must be at least len(suffix) when truncating")

    cutoff = max_length - len(suffix)
    if cutoff == 0:
        return suffix

    candidate = text[:cutoff]
    if preserve_words and not text[cutoff].isspace():
        match = re.search(r"^(.*\S)\s+\S*$", candidate, flags=re.DOTALL)
        if match:
            candidate = match.group(1)

    return f"{candidate.rstrip()}{suffix}" if preserve_words else f"{candidate}{suffix}"


def to_snake_case(text: str) -> str:
    """Convert a string from camelCase, PascalCase, kebab-case, or prose to snake_case.

    Example:
        >>> to_snake_case("HTTPResponseCode")
        'http_response_code'
    """
    return "_".join(word.lower() for word in _split_words(text))


def to_kebab_case(text: str) -> str:
    """Convert a string to kebab-case.

    Example:
        >>> to_kebab_case("userProfileID")
        'user-profile-id'
    """
    return "-".join(word.lower() for word in _split_words(text))


def to_camel_case(text: str, *, pascal: bool = False) -> str:
    """Convert a string to camelCase or PascalCase.

    Args:
        text: Input string.
        pascal: If ``True``, capitalize the first word as well (PascalCase).

    Example:
        >>> to_camel_case("hello_world_api")
        'helloWorldApi'
        >>> to_camel_case("hello_world_api", pascal=True)
        'HelloWorldApi'
    """
    words = _split_words(text)
    if not words:
        return ""
    first = words[0].capitalize() if pascal else words[0].lower()
    rest = [word.capitalize() for word in words[1:]]
    return "".join([first, *rest])


def strip_ansi(text: str) -> str:
    """Remove ANSI escape sequences (colors, cursor codes) from ``text``.

    Example:
        >>> strip_ansi("\\x1b[31mError\\x1b[0m")
        'Error'
    """
    return _ANSI_ESCAPE_RE.sub("", text)


def mask_sensitive(
    text: str,
    *,
    visible_start: int = 2,
    visible_end: int = 2,
    mask_char: str = "*",
) -> str:
    """Mask sensitive characters while optionally keeping prefix/suffix characters visible.

    If ``len(text) <= visible_start + visible_end``, all characters are masked to avoid
    leaking the entire secret.

    Raises:
        ValueError: If ``visible_start`` or ``visible_end`` is negative, or
            ``len(mask_char) != 1``.

    Example:
        >>> mask_sensitive("sk-1234567890", visible_start=3, visible_end=4)
        'sk-******7890'
    """
    if visible_start < 0 or visible_end < 0:
        raise ValueError("visible_start and visible_end must be non-negative")
    if len(mask_char) != 1:
        raise ValueError("mask_char must be a single character")
    if not text:
        return ""
    if len(text) <= visible_start + visible_end:
        return mask_char * len(text)

    middle_len = len(text) - visible_start - visible_end
    start = text[:visible_start] if visible_start > 0 else ""
    end = text[-visible_end:] if visible_end > 0 else ""
    return f"{start}{mask_char * middle_len}{end}"


def dedent_strip(text: str) -> str:
    """Remove common leading indentation and strip outer whitespace/blank lines.

    Example:
        >>> dedent_strip(\"\"\"
        ...     line one
        ...     line two
        ... \"\"\")
        'line one\\nline two'
    """
    return textwrap.dedent(text).strip()


def levenshtein_distance(source: str, target: str) -> int:
    """Compute the Levenshtein edit distance between ``source`` and ``target``.

    Uses O(min(len(source), len(target))) space via two rolling rows.

    Example:
        >>> levenshtein_distance("kitten", "sitting")
        3
    """
    if source == target:
        return 0
    if len(source) < len(target):
        source, target = target, source
    if not target:
        return len(source)

    previous_row = list(range(len(target) + 1))
    for i, src_char in enumerate(source, start=1):
        current_row = [i]
        for j, tgt_char in enumerate(target, start=1):
            insert_cost = current_row[j - 1] + 1
            delete_cost = previous_row[j] + 1
            replace_cost = previous_row[j - 1] + (0 if src_char == tgt_char else 1)
            current_row.append(min(insert_cost, delete_cost, replace_cost))
        previous_row = current_row
    return previous_row[-1]


def strip_accents(text: str) -> str:
    """Remove Unicode diacritical marks while preserving base characters.

    Example:
        >>> strip_accents("Café naïve résumé")
        'Cafe naive resume'
    """
    normalized = unicodedata.normalize("NFKD", text)
    return "".join(ch for ch in normalized if unicodedata.category(ch) != "Mn")


def remove_affixes(
    text: str,
    *,
    prefix: str | None = None,
    suffix: str | None = None,
) -> str:
    """Remove an optional leading ``prefix`` and/or trailing ``suffix`` if present.

    Example:
        >>> remove_affixes("v0.1.0-alpha", prefix="v", suffix="-alpha")
        '0.1.0'
    """
    result = text.removeprefix(prefix) if prefix else text
    return result.removesuffix(suffix) if suffix else result


def template_render(
    template: str,
    context: Mapping[str, Any],
    *,
    strict: bool = True,
    default: str = "",
) -> str:
    """Safely render ``{{ key }}`` placeholders using ``context`` without code execution.

    Args:
        template: Template text containing ``{{ key }}`` placeholders.
        context: Mapping of placeholder names to replacement values.
        strict: Raise ``KeyError`` if a placeholder key is missing from ``context``.
        default: Fallback replacement used when ``strict`` is ``False``.

    Example:
        >>> template_render("Hello, {{ name }}!", {"name": "Ada"})
        'Hello, Ada!'
    """

    def _replace(match: re.Match[str]) -> str:
        key = match.group(1)
        if key in context:
            return str(context[key])
        if strict:
            raise KeyError(f"Missing template placeholder {key!r}")
        return default

    return _PLACEHOLDER_RE.sub(_replace, template)


def word_count(text: str) -> int:
    """Count whitespace-delimited words in ``text``.

    Example:
        >>> word_count("Hello,   world!\\nNew line")
        4
    """
    return len(text.split())


def line_count(text: str, *, skip_empty: bool = False) -> int:
    """Count lines in ``text``, optionally excluding blank/whitespace-only lines."""
    if not text:
        return 0
    lines = text.splitlines()
    if skip_empty:
        return sum(1 for line in lines if line.strip())
    return len(lines)


def extract_emails(text: str, *, unique: bool = True) -> list[str]:
    """Extract email-like tokens from ``text``, preserving first-seen order."""
    matches = _EMAIL_EXTRACT_RE.findall(text)
    return list(dict.fromkeys(matches)) if unique else matches


def extract_urls(text: str, *, unique: bool = True) -> list[str]:
    """Extract HTTP/HTTPS URLs from ``text``, stripping trailing sentence punctuation."""
    raw = [m.rstrip(".,;:!?") for m in _URL_EXTRACT_RE.findall(text)]
    return list(dict.fromkeys(raw)) if unique else raw


def normalize_newlines(text: str, *, newline: str = "\n") -> str:
    """Normalize CRLF (``\\r\\n``) and CR (``\\r``) line endings to ``newline``."""
    return text.replace("\r\n", "\n").replace("\r", "\n").replace("\n", newline)


def ensure_trailing_newline(text: str, *, newline: str = "\n") -> str:
    """Ensure non-empty ``text`` ends with ``newline`` without duplicating it."""
    if not text:
        return ""
    return text if text.endswith(newline) else f"{text}{newline}"


def similarity_ratio(source: str, target: str) -> float:
    """Return normalized Levenshtein similarity in ``[0.0, 1.0]``.

    Example:
        >>> similarity_ratio("code", "core")
        0.75
    """
    max_len = max(len(source), len(target))
    if max_len == 0:
        return 1.0
    return 1.0 - (levenshtein_distance(source, target) / max_len)


_MARKDOWN_SPECIAL_RE = re.compile(r"([\\`*_{}\[\]()#+\-.!|>~])")


def escape_markdown(text: str) -> str:
    """Escape Markdown formatting characters in ``text`` with backslashes."""
    return _MARKDOWN_SPECIAL_RE.sub(r"\\\1", text)


class _TextExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []

    def handle_data(self, data: str) -> None:
        self.parts.append(data)


def strip_html_tags(html_text: str) -> str:
    """Strip HTML tags and decode HTML character entities into plain text.

    Example:
        >>> strip_html_tags("<p>Hello <b>World</b> &amp; Co.</p>")
        'Hello World & Co.'
    """
    parser = _TextExtractor()
    parser.feed(html_text)
    parser.close()
    return "".join(parser.parts)


def common_prefix(strings: Iterable[str]) -> str:
    """Return the longest common leading substring across ``strings``.

    Example:
        >>> common_prefix(["prefix_a", "prefix_b", "pre_c"])
        'pre'
    """
    items = list(strings)
    if not items:
        return ""
    shortest = min(items, key=len)
    for idx, ch in enumerate(shortest):
        if any(s[idx] != ch for s in items):
            return shortest[:idx]
    return shortest


def common_suffix(strings: Iterable[str]) -> str:
    """Return the longest common trailing substring across ``strings``.

    Example:
        >>> common_suffix(["test_alpha.py", "run_alpha.py"])
        '_alpha.py'
    """
    items = list(strings)
    if not items:
        return ""
    shortest = min(items, key=len)
    for offset in range(1, len(shortest) + 1):
        ch = shortest[-offset]
        if any(s[-offset] != ch for s in items):
            return shortest[len(shortest) - offset + 1 :]
    return shortest


def diff_text(
    before: str,
    after: str,
    *,
    fromfile: str = "before",
    tofile: str = "after",
    context_lines: int = 3,
) -> str:
    """Return a unified diff between ``before`` and ``after`` (empty string if identical).

    Raises:
        ValueError: If ``context_lines`` is negative.

    Example:
        >>> "-old" in diff_text("old\\n", "new\\n")
        True
    """
    if context_lines < 0:
        raise ValueError(f"context_lines must be non-negative, got {context_lines}")
    diff_lines = difflib.unified_diff(
        before.splitlines(keepends=True),
        after.splitlines(keepends=True),
        fromfile=fromfile,
        tofile=tofile,
        n=context_lines,
    )
    return "".join(diff_lines)


_SOUNDEX_MAP = {
    **dict.fromkeys("BFPV", "1"),
    **dict.fromkeys("CGJKQSXZ", "2"),
    **dict.fromkeys("DT", "3"),
    "L": "4",
    **dict.fromkeys("MN", "5"),
    "R": "6",
}


def soundex(text: str) -> str:
    """Compute the 4-character American Soundex code for an ASCII alphabetic word.

    Returns an empty string if ``text`` contains no ASCII letters.

    Example:
        >>> soundex("Robert"), soundex("Rupert")
        ('R163', 'R163')
    """
    letters = [ch for ch in strip_accents(text).upper() if "A" <= ch <= "Z"]
    if not letters:
        return ""

    first = letters[0]
    prev_code = _SOUNDEX_MAP.get(first, "")
    digits: list[str] = []
    for ch in letters[1:]:
        if ch in {"H", "W"}:
            continue
        code = _SOUNDEX_MAP.get(ch, "")
        if code and code != prev_code:
            digits.append(code)
            if len(digits) == 3:
                break
        prev_code = code

    return (first + "".join(digits)).ljust(4, "0")


def wrap_code_block(code: str, *, language: str = "", fence: str = "```") -> str:
    """Wrap ``code`` in a fenced Markdown code block, extending the fence if needed.

    Raises:
        ValueError: If ``fence`` is empty.

    Example:
        >>> wrap_code_block("print(1)", language="python")
        '```python\\nprint(1)\\n```'
    """
    if not fence:
        raise ValueError("fence must be a non-empty string")
    body = normalize_newlines(code).rstrip("\n")
    used_fence = fence
    fence_char = fence[0]
    while used_fence in body:
        used_fence += fence_char
    header = f"{used_fence}{language}"
    if not body:
        return f"{header}\n{used_fence}"
    return f"{header}\n{body}\n{used_fence}"


def split_nonempty_lines(text: str, *, strip_lines: bool = True) -> list[str]:
    """Split ``text`` into lines, dropping empty or whitespace-only entries.

    Example:
        >>> split_nonempty_lines(" a \\n\\n  \\n b ")
        ['a', 'b']
    """
    lines = [line.strip() if strip_lines else line for line in text.splitlines()]
    return [line for line in lines if line]


def count_substring(text: str, substring: str, *, overlapping: bool = False) -> int:
    """Count occurrences of ``substring`` in ``text``.

    Set ``overlapping=True`` to include overlapping matches.

    Raises:
        ValueError: If ``substring`` is empty.

    Example:
        >>> count_substring("aaaa", "aa", overlapping=True)
        3
    """
    if not substring:
        raise ValueError("substring must not be empty")
    if not overlapping:
        return text.count(substring)

    count = 0
    start = 0
    while (idx := text.find(substring, start)) != -1:
        count += 1
        start = idx + 1
    return count


def ellipsize_lines(text: str, max_width: int, *, suffix: str = "...") -> str:
    """Truncate each line in ``text`` to at most ``max_width`` characters.

    Example:
        >>> ellipsize_lines("short\\nvery long line", 8)
        'short\\nvery ...'
    """
    if not text:
        return ""
    return "\n".join(
        truncate(line, max_length=max_width, suffix=suffix) for line in text.splitlines()
    )


_INT_EXTRACT_RE = re.compile(r"-?\d+")
_NUM_EXTRACT_RE = re.compile(r"-?\d+(?:\.\d+)?")


def extract_integers(text: str) -> list[int]:
    """Extract all signed integers from ``text`` in order of appearance.

    Example:
        >>> extract_integers("port 8080, delta -5")
        [8080, -5]
    """
    return [int(tok) for tok in _INT_EXTRACT_RE.findall(text)]


def extract_numbers(text: str) -> list[float]:
    """Extract all signed integer or decimal numbers from ``text`` as floats.

    Example:
        >>> extract_numbers("temp: -2.5C, humidity: 80%")
        [-2.5, 80.0]
    """
    return [float(tok) for tok in _NUM_EXTRACT_RE.findall(text)]


def strip_comments(text: str, *, prefix: str = "#", drop_blank: bool = True) -> str:
    """Remove comments starting with ``prefix`` from each line of ``text``.

    Raises:
        ValueError: If ``prefix`` is empty.

    Example:
        >>> strip_comments("host=localhost # local\\n# full comment\\nport=8080")
        'host=localhost\\nport=8080'
    """
    if not prefix:
        raise ValueError("prefix must not be empty")
    lines: list[str] = []
    for line in text.splitlines():
        cleaned = line.split(prefix, 1)[0].rstrip()
        if drop_blank and not cleaned:
            continue
        lines.append(cleaned)
    return "\n".join(lines)


def surround(text: str, prefix: str, suffix: str | None = None) -> str:
    """Wrap ``text`` with ``prefix`` and ``suffix`` (defaults to ``prefix``)."""
    end = prefix if suffix is None else suffix
    return f"{prefix}{text}{end}"


def unquote(text: str) -> str:
    """Remove matching outer single or double quotes from ``text`` if present."""
    if len(text) >= 2 and text[0] == text[-1] and text[0] in ('"', "'"):
        return text[1:-1]
    return text


def mask_email(email: str, *, mask_char: str = "*") -> str:
    """Mask the local part of ``email`` for safe logging while preserving its domain.

    Raises:
        ValueError: If ``email`` does not contain a non-empty local and domain part.

    Example:
        >>> mask_email("alice@example.com")
        'a****@example.com'
    """
    local, sep, domain = email.partition("@")
    if not sep or not local or not domain:
        raise ValueError(f"Invalid email address: {email!r}")
    if len(local) == 1:
        return f"{mask_char}@{domain}"
    return f"{local[0]}{mask_char * (len(local) - 1)}@{domain}"


def collapse_blank_lines(text: str, *, max_consecutive: int = 1) -> str:
    """Collapse runs of blank lines in ``text`` to at most ``max_consecutive`` empty lines.

    Raises:
        ValueError: If ``max_consecutive < 0``.

    Example:
        >>> collapse_blank_lines("a\\n\\n\\n\\nb")
        'a\\n\\nb'
    """
    if max_consecutive < 0:
        raise ValueError("max_consecutive must be non-negative")
    result: list[str] = []
    blank_run = 0
    for line in text.splitlines():
        if not line.strip():
            blank_run += 1
            if blank_run <= max_consecutive:
                result.append("")
        else:
            blank_run = 0
            result.append(line)
    return "\n".join(result)


def is_palindrome(
    text: str,
    *,
    ignore_case: bool = True,
    alnum_only: bool = False,
) -> bool:
    """Return ``True`` if ``text`` reads the same forwards and backwards."""
    cleaned = "".join(ch for ch in text if ch.isalnum()) if alnum_only else text
    if ignore_case:
        cleaned = cleaned.casefold()
    return cleaned == cleaned[::-1]


def reverse_words(text: str) -> str:
    """Reverse the order of whitespace-separated words in ``text``."""
    return " ".join(reversed(text.split()))


def strip_prefix_ci(text: str, prefix: str) -> str:
    """Remove ``prefix`` from ``text`` case-insensitively if present."""
    if prefix and text.casefold().startswith(prefix.casefold()):
        return text[len(prefix) :]
    return text


def strip_suffix_ci(text: str, suffix: str) -> str:
    """Remove ``suffix`` from ``text`` case-insensitively if present."""
    if suffix and text.casefold().endswith(suffix.casefold()):
        return text[: -len(suffix)]
    return text


_VOWELS = frozenset("aeiouAEIOU")


def count_vowels(text: str) -> int:
    """Count ASCII vowels (a, e, i, o, u) in ``text``."""
    return sum(1 for ch in text if ch in _VOWELS)


def count_consonants(text: str) -> int:
    """Count ASCII alphabetic consonants in ``text``."""
    return sum(1 for ch in text if ch.isascii() and ch.isalpha() and ch not in _VOWELS)


def collapse_char(text: str, char: str) -> str:
    """Collapse consecutive runs of single character ``char`` in ``text`` into one.

    Raises:
        ValueError: If ``len(char) != 1``.
    """
    if len(char) != 1:
        raise ValueError("char must be a single character")
    return re.sub(f"{re.escape(char)}+", char, text)


def is_uppercase_ascii(text: str) -> bool:
    """Return ``True`` if ``text`` is non-empty, ASCII, and all cased chars are uppercase."""
    return bool(text) and text.isascii() and text.isupper()


def is_lowercase_ascii(text: str) -> bool:
    """Return ``True`` if ``text`` is non-empty, ASCII, and all cased chars are lowercase."""
    return bool(text) and text.isascii() and text.islower()


def ensure_prefix(text: str, prefix: str) -> str:
    """Return ``text`` with ``prefix`` prepended if not already present."""
    return text if text.startswith(prefix) else f"{prefix}{text}"


def ensure_suffix(text: str, suffix: str) -> str:
    """Return ``text`` with ``suffix`` appended if not already present."""
    return text if text.endswith(suffix) else f"{text}{suffix}"


def is_blank(text: str) -> bool:
    """Return ``True`` if ``text`` is empty or contains only whitespace."""
    return not text.strip()


_WORD_ALNUM_RE = re.compile(r"[A-Za-z0-9]+")


def words_alnum(text: str) -> list[str]:
    """Extract contiguous ASCII alphanumeric word tokens from ``text``."""
    return _WORD_ALNUM_RE.findall(text)


def remove_digits(text: str) -> str:
    """Return ``text`` with all ASCII/Unicode decimal digits removed."""
    return "".join(ch for ch in text if not ch.isdigit())


def keep_digits(text: str) -> str:
    """Return only the digit characters from ``text``."""
    return "".join(ch for ch in text if ch.isdigit())


def title_words(text: str) -> str:
    """Capitalize the first character of each whitespace-separated word."""
    return " ".join(word[:1].upper() + word[1:].lower() for word in text.split())


def strip_bom(text: str) -> str:
    """Remove a leading UTF-8 BOM (``\ufeff``) from ``text`` if present."""
    return text.removeprefix("\ufeff")


def abbreviate_words(text: str, *, max_words: int, suffix: str = "...") -> str:
    """Truncate ``text`` to at most ``max_words`` whitespace-separated words.

    Raises:
        ValueError: If ``max_words < 0``.
    """
    if max_words < 0:
        raise ValueError("max_words must be non-negative")
    words = text.split()
    if len(words) <= max_words:
        return " ".join(words)
    if max_words == 0:
        return suffix if words else ""
    return f"{' '.join(words[:max_words])}{suffix}"


def filter_lines(
    text: str,
    *,
    contains: str | None = None,
    exclude_empty: bool = False,
) -> str:
    """Filter lines of ``text`` by substring containment and/or non-emptiness."""
    lines = text.splitlines()
    out: list[str] = []
    for line in lines:
        if exclude_empty and not line.strip():
            continue
        if contains is not None and contains not in line:
            continue
        out.append(line)
    return "\n".join(out)


def is_ascii_alnum(text: str) -> bool:
    """Return ``True`` if ``text`` is non-empty and contains only ASCII letters/digits."""
    return bool(text) and text.isascii() and text.isalnum()


def repeat_str(text: str, times: int, *, sep: str = "") -> str:
    """Repeat ``text`` ``times`` times joined by ``sep``.

    Raises:
        ValueError: If ``times < 0``.
    """
    if times < 0:
        raise ValueError("times must be non-negative")
    return sep.join([text] * times)


def is_single_line(text: str) -> bool:
    """Return ``True`` if ``text`` contains no line breaks (``\n`` or ``\r``)."""
    return "\n" not in text and "\r" not in text


def count_uppercase(text: str) -> int:
    """Count uppercase characters in ``text``."""
    return sum(1 for ch in text if ch.isupper())


def count_lowercase(text: str) -> int:
    """Count lowercase characters in ``text``."""
    return sum(1 for ch in text if ch.islower())


def strip_non_ascii(text: str) -> str:
    """Remove all non-ASCII characters from ``text``."""
    return "".join(ch for ch in text if ch.isascii())


def split_first_word(text: str) -> tuple[str, str]:
    """Split ``text`` into ``(first_word, rest)`` stripped of leading/trailing spaces."""
    parts = text.strip().split(None, 1)
    if not parts:
        return ("", "")
    if len(parts) == 1:
        return (parts[0], "")
    return (parts[0], parts[1])


def strip_control_chars(text: str) -> str:
    """Remove ASCII control characters (``0x00..0x1f`` and ``0x7f``) from ``text``."""
    return "".join(ch for ch in text if ord(ch) >= 32 and ord(ch) != 127)


def split_last_word(text: str) -> tuple[str, str]:
    """Split ``text`` into ``(prefix, last_word)`` stripped of outer whitespace."""
    parts = text.strip().rsplit(None, 1)
    if not parts:
        return ("", "")
    if len(parts) == 1:
        return ("", parts[0])
    return (parts[0], parts[1])


def count_words_unique(text: str, *, ignore_case: bool = True) -> int:
    """Count distinct whitespace-separated words in ``text``."""
    words = text.casefold().split() if ignore_case else text.split()
    return len(set(words))


def pad_center(text: str, width: int, *, fillchar: str = " ") -> str:
    """Center ``text`` within ``width`` characters using ``fillchar``.

    Raises:
        ValueError: If ``len(fillchar) != 1``.
    """
    if len(fillchar) != 1:
        raise ValueError("fillchar must be a single character")
    return text.center(width, fillchar)


def count_lines_nonempty(text: str) -> int:
    """Count lines in ``text`` that contain at least one non-whitespace character."""
    return sum(1 for line in text.splitlines() if line.strip())


def strip_leading_zeros(text: str) -> str:
    """Strip leading ``'0'`` characters, preserving a single ``'0'`` if all zeros."""
    if not text:
        return ""
    stripped = text.lstrip("0")
    return stripped if stripped else "0"


_QUOTED_STR_RE = re.compile(r'"([^"]*)"' + r"|'([^']*)'")


def extract_quoted_strings(text: str) -> list[str]:
    """Extract substrings enclosed in matching double or single quotes."""
    return [d or s for d, s in _QUOTED_STR_RE.findall(text)]


def common_lines(a: str, b: str) -> list[str]:
    """Return sorted unique non-empty lines present in both ``a`` and ``b``."""
    lines_a = {line for line in a.splitlines() if line}
    lines_b = {line for line in b.splitlines() if line}
    return sorted(lines_a & lines_b)


def strip_empty_lines(text: str) -> str:
    """Remove empty or whitespace-only lines from ``text``."""
    return "\n".join(line for line in text.splitlines() if line.strip())


def wrap_quotes(text: str, *, single: bool = False) -> str:
    """Wrap ``text`` in double quotes (or single quotes when ``single=True``)."""
    q = "'" if single else '"'
    return f"{q}{text}{q}"


def indent_nonempty(text: str, spaces: int = 4) -> str:
    """Indent non-blank lines in ``text`` by ``spaces`` spaces, leaving blank lines empty.

    Raises:
        ValueError: If ``spaces < 0``.
    """
    if spaces < 0:
        raise ValueError("spaces must be non-negative")
    pad = " " * spaces
    return "\n".join(f"{pad}{line}" if line.strip() else "" for line in text.splitlines())


def strip_suffixes(text: str, suffixes: Iterable[str]) -> str:
    """Strip the first matching suffix from ``suffixes`` off the end of ``text``."""
    for suffix in suffixes:
        if suffix and text.endswith(suffix):
            return text[: -len(suffix)]
    return text


def strip_prefixes(text: str, prefixes: Iterable[str]) -> str:
    """Strip the first matching prefix from ``prefixes`` off the start of ``text``."""
    for prefix in prefixes:
        if prefix and text.startswith(prefix):
            return text[len(prefix) :]
    return text


def pad_left(text: str, width: int, *, fillchar: str = " ") -> str:
    """Right-align ``text`` within ``width`` characters using ``fillchar``.

    Raises:
        ValueError: If ``len(fillchar) != 1``.
    """
    if len(fillchar) != 1:
        raise ValueError("fillchar must be a single character")
    return text.rjust(width, fillchar)


def count_char(text: str, char: str) -> int:
    """Count occurrences of single character ``char`` in ``text``.

    Raises:
        ValueError: If ``len(char) != 1``.
    """
    if len(char) != 1:
        raise ValueError("char must be a single character")
    return text.count(char)


def pad_right(text: str, width: int, *, fillchar: str = " ") -> str:
    """Left-align ``text`` within ``width`` characters using ``fillchar``.

    Raises:
        ValueError: If ``len(fillchar) != 1``.
    """
    if len(fillchar) != 1:
        raise ValueError("fillchar must be a single character")
    return text.ljust(width, fillchar)


def is_ascii_alpha(text: str) -> bool:
    """Return ``True`` if ``text`` is non-empty and contains only ASCII letters."""
    return bool(text) and text.isascii() and text.isalpha()


def count_digits(text: str) -> int:
    """Count digit characters in ``text``."""
    return sum(1 for ch in text if ch.isdigit())


def count_alphabetic(text: str) -> int:
    """Count alphabetic characters in ``text``."""
    return sum(1 for ch in text if ch.isalpha())


def strip_trailing_digits(text: str) -> str:
    """Remove trailing ASCII digits ``0-9`` from ``text``."""
    return text.rstrip("0123456789")


def has_mixed_case(text: str) -> bool:
    """Return True if *text* contains both uppercase and lowercase letters."""
    return any(ch.isupper() for ch in text) and any(ch.islower() for ch in text)


def strip_ansi_codes(text: str) -> str:
    """Remove ANSI escape sequences from *text*."""
    return re.sub(r"\x1b\[[0-9;]*[a-zA-Z]", "", text)


def has_whitespace(text: str) -> bool:
    """Return True if *text* contains any whitespace character."""
    return any(ch.isspace() for ch in text)


def has_only_digits(text: str) -> bool:
    """Return True if *text* is non-empty and contains only ASCII digits."""
    return bool(text) and all("0" <= ch <= "9" for ch in text)


def has_only_letters(text: str) -> bool:
    """Return True if *text* is non-empty and contains only ASCII letters."""
    return bool(text) and all(("a" <= ch <= "z") or ("A" <= ch <= "Z") for ch in text)


def rgb_to_hex(r: int, g: int, b: int) -> str:
    """Convert 8-bit RGB channels (0..255) to an uppercase ``#RRGGBB`` hex string."""
    for ch in (r, g, b):
        if not (0 <= ch <= 255):
            raise ValueError("RGB channels must be in 0..255")
    return f"#{r:02X}{g:02X}{b:02X}"


def hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    """Convert a ``#RRGGBB`` (or ``RRGGBB``) hex color string to an ``(r, g, b)`` tuple."""
    cleaned = hex_color.lstrip("#")
    if len(cleaned) != 6:
        raise ValueError("hex_color must be 6 hex digits")
    return (int(cleaned[0:2], 16), int(cleaned[2:4], 16), int(cleaned[4:6], 16))


def parse_key_value_lines(text: str, *, sep: str = "=") -> dict[str, str]:
    """Parse non-empty ``key=value`` lines (ignoring ``#`` comments) into a dict."""
    result: dict[str, str] = {}
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or sep not in line:
            continue
        key, val = line.split(sep, 1)
        result[key.strip()] = val.strip()
    return result


def extract_hashtags(text: str) -> list[str]:
    """Extract ``#hashtag`` tokens (without leading ``#``) from *text*."""
    return re.findall(r"(?<!\w)#([A-Za-z0-9_]+)", text)


def rgb_to_css(r: int, g: int, b: int, alpha: float | None = None) -> str:
    """Format 8-bit RGB(A) channels as a CSS ``rgb(...)`` or ``rgba(...)`` string."""
    for ch in (r, g, b):
        if not (0 <= ch <= 255):
            raise ValueError("RGB channels must be in 0..255")
    if alpha is None:
        return f"rgb({r}, {g}, {b})"
    if not (0.0 <= alpha <= 1.0):
        raise ValueError("alpha must be in 0.0..1.0")
    return f"rgba({r}, {g}, {b}, {alpha:g})"


def extract_mentions(text: str) -> list[str]:
    """Extract ``@mention`` usernames (without leading ``@``) from *text*."""
    return re.findall(r"(?<!\w)@([A-Za-z0-9_]+)", text)


def strip_markdown_links(text: str) -> str:
    """Replace Markdown ``[label](url)`` links in *text* with ``label``."""
    return re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)


def hex_to_css_rgba(hex_color: str, alpha: float = 1.0) -> str:
    """Convert ``#RRGGBB`` and *alpha* to a CSS ``rgba(...)`` string."""
    r, g, b = hex_to_rgb(hex_color)
    return rgb_to_css(r, g, b, alpha)


def extract_urls_plain(text: str) -> list[str]:
    """Extract ``http://`` and ``https://`` URLs from plain *text*."""
    return re.findall(r"https?://[^\s<>'\)]+", text)


def rgb_to_hsl(r: int, g: int, b: int) -> tuple[float, float, float]:
    """Convert 8-bit RGB (0..255) to ``(h_deg, s_pct, l_pct)`` rounded to 1 decimal."""
    for ch in (r, g, b):
        if not (0 <= ch <= 255):
            raise ValueError("RGB channels must be in 0..255")
    rf, gf, bf = r / 255.0, g / 255.0, b / 255.0
    hi, lo = max(rf, gf, bf), min(rf, gf, bf)
    l_val = (hi + lo) / 2.0
    if hi == lo:
        return (0.0, 0.0, round(l_val * 100.0, 1))
    d = hi - lo
    s_val = d / (2.0 - hi - lo) if l_val > 0.5 else d / (hi + lo)
    if hi == rf:
        h_val = (gf - bf) / d + (6.0 if gf < bf else 0.0)
    elif hi == gf:
        h_val = (bf - rf) / d + 2.0
    else:
        h_val = (rf - gf) / d + 4.0
    return (round(h_val * 60.0, 1), round(s_val * 100.0, 1), round(l_val * 100.0, 1))


def extract_emails_plain(text: str) -> list[str]:
    """Extract email-like ``local@domain.tld`` substrings from *text*."""
    return re.findall(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", text)


def hsl_to_rgb(h_deg: float, s_pct: float, l_pct: float) -> tuple[int, int, int]:
    """Convert HSL (*h_deg* in 0..360, *s_pct* and *l_pct* in 0..100) to 8-bit RGB."""
    h = (h_deg % 360.0) / 360.0
    s = max(0.0, min(100.0, s_pct)) / 100.0
    l_val = max(0.0, min(100.0, l_pct)) / 100.0
    if s == 0.0:
        v = round(l_val * 255)
        return (v, v, v)
    q = l_val * (1.0 + s) if l_val < 0.5 else l_val + s - l_val * s
    p = 2.0 * l_val - q

    def _hue_to_rgb(t: float) -> float:
        t = t % 1.0
        if t < 1.0 / 6.0:
            return p + (q - p) * 6.0 * t
        if t < 0.5:
            return q
        if t < 2.0 / 3.0:
            return p + (q - p) * (2.0 / 3.0 - t) * 6.0
        return p

    return (
        round(_hue_to_rgb(h + 1.0 / 3.0) * 255),
        round(_hue_to_rgb(h) * 255),
        round(_hue_to_rgb(h - 1.0 / 3.0) * 255),
    )


def extract_ipv4_plain(text: str) -> list[str]:
    """Extract IPv4-like dotted-quad substrings from *text*."""
    return re.findall(r"\b(?:\d{1,3}\.){3}\d{1,3}\b", text)


def rgb_to_grayscale(r: int, g: int, b: int) -> int:
    """Convert 8-bit RGB to perceived luminance (0..255) using Rec. 601 weights."""
    for ch in (r, g, b):
        if not (0 <= ch <= 255):
            raise ValueError("RGB channels must be in 0..255")
    return round(0.299 * r + 0.587 * g + 0.114 * b)


def extract_numbers_plain(text: str) -> list[str]:
    """Extract integer and decimal number substrings from *text*."""
    return re.findall(r"-?\d+(?:\.\d+)?", text)


def collapse_whitespace(text: str) -> str:
    """Collapse runs of whitespace to single spaces and strip leading/trailing space."""
    return " ".join(text.split())


def split_camel_case(text: str) -> list[str]:
    """Split a camelCase or PascalCase identifier into its constituent words."""
    if not text:
        return []
    return re.findall(r"[A-Z]+(?=[A-Z][a-z]|\b)|[A-Z]?[a-z]+|[0-9]+", text)
