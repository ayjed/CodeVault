from __future__ import annotations

import pytest

from codevault.strings import (
    abbreviate_words,
    collapse_blank_lines,
    collapse_char,
    collapse_whitespace,
    common_lines,
    common_prefix,
    common_suffix,
    count_alphabetic,
    count_char,
    count_consonants,
    count_digits,
    count_lines_nonempty,
    count_lowercase,
    count_substring,
    count_uppercase,
    count_vowels,
    count_words_unique,
    dedent_strip,
    diff_text,
    ellipsize_lines,
    ensure_prefix,
    ensure_suffix,
    ensure_trailing_newline,
    escape_markdown,
    extract_emails,
    extract_emails_plain,
    extract_hashtags,
    extract_integers,
    extract_ipv4_plain,
    extract_mentions,
    extract_numbers,
    extract_numbers_plain,
    extract_quoted_strings,
    extract_urls,
    extract_urls_plain,
    filter_lines,
    has_mixed_case,
    has_only_digits,
    has_only_letters,
    has_whitespace,
    hex_to_css_rgba,
    hex_to_rgb,
    hsl_to_rgb,
    indent_nonempty,
    is_ascii_alnum,
    is_ascii_alpha,
    is_blank,
    is_lowercase_ascii,
    is_palindrome,
    is_single_line,
    is_uppercase_ascii,
    keep_digits,
    levenshtein_distance,
    line_count,
    mask_email,
    mask_sensitive,
    normalize_newlines,
    pad_center,
    pad_left,
    pad_right,
    parse_key_value_lines,
    remove_affixes,
    remove_digits,
    repeat_str,
    reverse_words,
    rgb_to_css,
    rgb_to_grayscale,
    rgb_to_hex,
    rgb_to_hsl,
    similarity_ratio,
    slugify,
    soundex,
    split_camel_case,
    split_first_word,
    split_last_word,
    split_nonempty_lines,
    strip_accents,
    strip_ansi,
    strip_ansi_codes,
    strip_bom,
    strip_comments,
    strip_control_chars,
    strip_empty_lines,
    strip_html_tags,
    strip_leading_zeros,
    strip_markdown_links,
    strip_non_ascii,
    strip_prefix_ci,
    strip_prefixes,
    strip_suffix_ci,
    strip_suffixes,
    strip_trailing_digits,
    surround,
    template_render,
    title_words,
    to_camel_case,
    to_kebab_case,
    to_snake_case,
    truncate,
    unquote,
    word_count,
    words_alnum,
    wrap_code_block,
    wrap_quotes,
)


def test_slugify_basic_and_unicode() -> None:
    assert slugify("Hello, Café World! 2026") == "hello-cafe-world-2026"
    assert slugify("  Multiple   Spaces & Symbols!!  ") == "multiple-spaces-symbols"
    assert slugify("Keep_Case", separator="_", lowercase=False) == "Keep_Case"
    assert slugify("hello world test", max_length=11) == "hello-world"
    assert slugify("hello world test", max_length=6) == "hello"
    assert slugify("!!!") == ""


def test_slugify_invalid_args() -> None:
    with pytest.raises(ValueError, match="separator"):
        slugify("abc", separator="")
    with pytest.raises(ValueError, match="max_length"):
        slugify("abc", max_length=-1)


def test_truncate_variants() -> None:
    assert truncate("short", 10) == "short"
    assert truncate("exact", 5) == "exact"
    assert truncate("The quick brown fox", 10) == "The qui..."
    assert truncate("The quick brown fox", 12, preserve_words=True) == "The quick..."
    assert truncate("hello\nworld today", 12, preserve_words=True) == "hello..."
    assert truncate("hello world", 8, preserve_words=True) == "hello..."
    assert truncate("Superlongwordhere", 8, preserve_words=True) == "Super..."
    assert truncate("Hello world", 3, suffix="...") == "..."


def test_truncate_invalid_args() -> None:
    with pytest.raises(ValueError, match="non-negative"):
        truncate("abc", -1)
    with pytest.raises(ValueError, match="at least len"):
        truncate("abcdef", 2, suffix="...")


def test_case_conversions() -> None:
    assert to_snake_case("HTTPResponseCode") == "http_response_code"
    assert to_snake_case("userProfileID") == "user_profile_id"
    assert to_snake_case("hello-world test") == "hello_world_test"
    assert to_snake_case("   ") == ""

    assert to_kebab_case("userProfileID") == "user-profile-id"
    assert to_kebab_case("hello_world") == "hello-world"

    assert to_camel_case("hello_world_api") == "helloWorldApi"
    assert to_camel_case("hello_world_api", pascal=True) == "HelloWorldApi"
    assert to_camel_case("HTTPResponseCode") == "httpResponseCode"
    assert to_camel_case("") == ""


def test_strip_ansi() -> None:
    assert strip_ansi("\x1b[31mError\x1b[0m: \x1b[1;34mDetail\x1b[0m") == "Error: Detail"
    assert strip_ansi("\x1b]0;Window Title\x07Done") == "Done"
    assert strip_ansi("plain text") == "plain text"


def test_mask_sensitive() -> None:
    assert mask_sensitive("sk-1234567890", visible_start=3, visible_end=4) == "sk-******7890"
    assert mask_sensitive("secret", visible_start=0, visible_end=0) == "******"
    assert mask_sensitive("abcd", visible_start=2, visible_end=2) == "****"
    assert mask_sensitive("secret", visible_start=2, visible_end=0, mask_char="#") == "se####"
    assert mask_sensitive("") == ""


def test_mask_sensitive_invalid_args() -> None:
    with pytest.raises(ValueError, match="non-negative"):
        mask_sensitive("abc", visible_start=-1)
    with pytest.raises(ValueError, match="single character"):
        mask_sensitive("abc", mask_char="**")


def test_dedent_strip() -> None:
    raw = """
        line one
            indented
        line two
    """
    assert dedent_strip(raw) == "line one\n    indented\nline two"


def test_levenshtein_distance() -> None:
    assert levenshtein_distance("", "") == 0
    assert levenshtein_distance("abc", "") == 3
    assert levenshtein_distance("", "xyz") == 3
    assert levenshtein_distance("same", "same") == 0
    assert levenshtein_distance("kitten", "sitting") == 3
    assert levenshtein_distance("flaw", "lawn") == 2


def test_strip_accents() -> None:
    assert strip_accents("Café naïve résumé") == "Cafe naive resume"
    assert strip_accents("plain ascii") == "plain ascii"
    assert strip_accents("") == ""


def test_remove_affixes() -> None:
    assert remove_affixes("v0.1.0-alpha", prefix="v", suffix="-alpha") == "0.1.0"
    assert remove_affixes("hello.py", suffix=".py") == "hello"
    assert remove_affixes("hello.py", prefix="missing", suffix=".txt") == "hello.py"
    assert remove_affixes("abc", prefix="a", suffix="bc") == ""


def test_template_render() -> None:
    assert template_render("Hi {{name}}, count={{ count }}", {"name": "Ada", "count": 3}) == (
        "Hi Ada, count=3"
    )
    assert template_render("Hi {{ missing }}!", {}, strict=False, default="friend") == (
        "Hi friend!"
    )
    with pytest.raises(KeyError, match="missing"):
        template_render("Hi {{ missing }}!", {})


def test_word_and_line_count() -> None:
    assert word_count("") == 0
    assert word_count("  hello   world\tfoo\nbar  ") == 4
    assert line_count("") == 0
    assert line_count("a\n\nb\n") == 3
    assert line_count("a\n \nb\n", skip_empty=True) == 2


def test_extract_emails_and_urls() -> None:
    sample = (
        "Contact ada@example.com or dev+ops@sub.example.org (and ada@example.com). "
        "See https://github.com/ayjed/CodeVault, and http://example.org/docs?v=1."
    )
    assert extract_emails(sample) == ["ada@example.com", "dev+ops@sub.example.org"]
    assert len(extract_emails(sample, unique=False)) == 3
    assert extract_urls(sample) == [
        "https://github.com/ayjed/CodeVault",
        "http://example.org/docs?v=1",
    ]
    assert extract_urls("no links here") == []


def test_newline_helpers() -> None:
    assert normalize_newlines("a\r\nb\rc\n") == "a\nb\nc\n"
    assert normalize_newlines("a\nb", newline="\r\n") == "a\r\nb"
    assert ensure_trailing_newline("abc") == "abc\n"
    assert ensure_trailing_newline("abc\n") == "abc\n"
    assert ensure_trailing_newline("") == ""


def test_similarity_ratio() -> None:
    assert similarity_ratio("", "") == 1.0
    assert similarity_ratio("abc", "abc") == 1.0
    assert similarity_ratio("code", "core") == 0.75
    assert similarity_ratio("abc", "xyz") == 0.0


def test_escape_markdown_and_strip_html_tags() -> None:
    assert escape_markdown("*bold* [link](url) #1") == r"\*bold\* \[link\]\(url\) \#1"
    assert strip_html_tags("<p>Hello <b>World</b> &amp; Co.</p>") == "Hello World & Co."
    assert strip_html_tags("plain text") == "plain text"


def test_common_prefix_and_suffix() -> None:
    assert common_prefix(["prefix_a", "prefix_b", "pre_c"]) == "pre"
    assert common_prefix(["same", "same"]) == "same"
    assert common_prefix([]) == ""
    assert common_prefix(["abc", "xyz"]) == ""

    assert common_suffix(["test_alpha.py", "run_alpha.py"]) == "_alpha.py"
    assert common_suffix(["same", "same"]) == "same"
    assert common_suffix([]) == ""
    assert common_suffix(["abc", "xyz"]) == ""


def test_diff_text() -> None:
    assert diff_text("same\nline", "same\nline") == ""
    diff = diff_text("alpha\nbeta\n", "alpha\ngamma\n", fromfile="a.txt", tofile="b.txt")
    assert "--- a.txt" in diff
    assert "+++ b.txt" in diff
    assert "-beta" in diff
    assert "+gamma" in diff
    with pytest.raises(ValueError, match="non-negative"):
        diff_text("a", "b", context_lines=-1)


def test_soundex() -> None:
    assert soundex("Robert") == "R163"
    assert soundex("Rupert") == "R163"
    assert soundex("Rubin") == "R150"
    assert soundex("Ashcraft") == "A261"
    assert soundex("Tymczak") == "T522"
    assert soundex("Pfister") == "P236"
    assert soundex("123-!") == ""


def test_wrap_code_block() -> None:
    assert wrap_code_block("x = 1\n", language="py") == "```py\nx = 1\n```"
    assert wrap_code_block("") == "```\n```"
    assert wrap_code_block("nested ```block```") == "````\nnested ```block```\n````"
    with pytest.raises(ValueError, match="non-empty"):
        wrap_code_block("x", fence="")


def test_split_nonempty_lines_and_count_substring() -> None:
    assert split_nonempty_lines(" first \n\n  \n second\r\n") == ["first", "second"]
    assert split_nonempty_lines("  keep\n\n  ", strip_lines=False) == ["  keep", "  "]
    assert split_nonempty_lines("") == []

    assert count_substring("ababa", "aba") == 1
    assert count_substring("ababa", "aba", overlapping=True) == 2
    assert count_substring("hello", "z", overlapping=True) == 0
    with pytest.raises(ValueError, match="must not be empty"):
        count_substring("abc", "")


def test_ellipsize_lines() -> None:
    assert ellipsize_lines("ok\nhello world", 8) == "ok\nhello..."
    assert ellipsize_lines("", 10) == ""


def test_extract_integers_and_numbers() -> None:
    assert extract_integers("a=10, b=-3, c=0") == [10, -3, 0]
    assert extract_integers("none") == []
    assert extract_numbers("x=-1.25 y=42") == [-1.25, 42.0]
    assert extract_numbers("none") == []


def test_strip_comments() -> None:
    raw = "# header\nkey=val # inline\n\nother=1"
    assert strip_comments(raw) == "key=val\nother=1"
    assert strip_comments("a // b\n// c", prefix="//", drop_blank=False) == "a\n"
    with pytest.raises(ValueError, match="empty"):
        strip_comments("abc", prefix="")


def test_surround_and_unquote() -> None:
    assert surround("hi", '"') == '"hi"'
    assert surround("x", "[", "]") == "[x]"
    assert unquote('"hello"') == "hello"
    assert unquote("'hello'") == "hello"
    assert unquote('"hello') == '"hello'
    assert unquote("") == ""


def test_mask_email() -> None:
    assert mask_email("alice@example.com") == "a****@example.com"
    assert mask_email("a@example.com") == "*@example.com"
    with pytest.raises(ValueError, match="Invalid email"):
        mask_email("not-an-email")
    with pytest.raises(ValueError, match="Invalid email"):
        mask_email("@example.com")


def test_collapse_blank_lines() -> None:
    assert collapse_blank_lines("a\n\n   \n\nb") == "a\n\nb"
    assert collapse_blank_lines("a\n\n\nb", max_consecutive=0) == "a\nb"
    with pytest.raises(ValueError, match="non-negative"):
        collapse_blank_lines("a", max_consecutive=-1)


def test_is_palindrome() -> None:
    assert is_palindrome("Racecar")
    assert not is_palindrome("Racecar", ignore_case=False)
    assert is_palindrome("A man, a plan, a canal: Panama!", alnum_only=True)
    assert is_palindrome("")


def test_reverse_words() -> None:
    assert reverse_words("hello   world python") == "python world hello"
    assert reverse_words("   ") == ""


def test_strip_affixes_ci() -> None:
    assert strip_prefix_ci("HTTPS://example.com", "https://") == "example.com"
    assert strip_prefix_ci("example.com", "https://") == "example.com"
    assert strip_suffix_ci("Report.PDF", ".pdf") == "Report"
    assert strip_suffix_ci("Report.txt", ".pdf") == "Report.txt"


def test_count_vowels_and_consonants() -> None:
    assert count_vowels("CodeVault!") == 4
    assert count_consonants("CodeVault!") == 5
    assert count_vowels("") == 0


def test_collapse_char() -> None:
    assert collapse_char("a---b--c", "-") == "a-b-c"
    assert collapse_char("///a//b/", "/") == "/a/b/"
    with pytest.raises(ValueError, match="single character"):
        collapse_char("abc", "--")


def test_ascii_case_predicates() -> None:
    assert is_uppercase_ascii("ABC_1")
    assert not is_uppercase_ascii("AbC")
    assert not is_uppercase_ascii("")
    assert is_lowercase_ascii("abc_1")
    assert not is_lowercase_ascii("aBc")


def test_ensure_prefix_and_suffix() -> None:
    assert ensure_prefix("api/v1", "/") == "/api/v1"
    assert ensure_prefix("/api/v1", "/") == "/api/v1"
    assert ensure_suffix("notes", ".md") == "notes.md"
    assert ensure_suffix("notes.md", ".md") == "notes.md"


def test_is_blank() -> None:
    assert is_blank("")
    assert is_blank("  \t\n ")
    assert not is_blank(" x ")


def test_words_alnum() -> None:
    assert words_alnum("Hello, world! v2_0") == ["Hello", "world", "v2", "0"]
    assert words_alnum("...") == []


def test_remove_and_keep_digits() -> None:
    assert remove_digits("a1b2c3") == "abc"
    assert keep_digits("tel: (555) 123-4567") == "5551234567"


def test_title_words() -> None:
    assert title_words("don't stop BELIEVING") == "Don't Stop Believing"
    assert title_words("   ") == ""


def test_strip_bom() -> None:
    assert strip_bom("\ufeffhello") == "hello"
    assert strip_bom("hello") == "hello"


def test_abbreviate_words() -> None:
    assert abbreviate_words("one two three four", max_words=2) == "one two..."
    assert abbreviate_words("one two", max_words=5) == "one two"
    assert abbreviate_words("one two", max_words=0) == "..."
    with pytest.raises(ValueError, match="non-negative"):
        abbreviate_words("a", max_words=-1)


def test_filter_lines() -> None:
    raw = "INFO ok\n\nERROR fail\nINFO done"
    assert filter_lines(raw, contains="INFO") == "INFO ok\nINFO done"
    assert filter_lines(raw, exclude_empty=True) == "INFO ok\nERROR fail\nINFO done"


def test_is_ascii_alnum() -> None:
    assert is_ascii_alnum("abc123")
    assert not is_ascii_alnum("abc_123")
    assert not is_ascii_alnum("")


def test_repeat_str() -> None:
    assert repeat_str("ha", 3) == "hahaha"
    assert repeat_str("x", 3, sep="-") == "x-x-x"
    assert repeat_str("x", 0, sep="-") == ""
    with pytest.raises(ValueError, match="non-negative"):
        repeat_str("x", -1)


def test_is_single_line() -> None:
    assert is_single_line("hello world")
    assert not is_single_line("a\nb")
    assert not is_single_line("a\rb")


def test_count_case_chars() -> None:
    assert count_uppercase("CodeVault123") == 2
    assert count_lowercase("CodeVault123") == 7


def test_strip_non_ascii() -> None:
    assert strip_non_ascii("café 2026!") == "caf 2026!"
    assert strip_non_ascii("abc") == "abc"


def test_split_first_word() -> None:
    assert split_first_word("  hello   world again ") == ("hello", "world again")
    assert split_first_word("single") == ("single", "")
    assert split_first_word("   ") == ("", "")


def test_strip_control_chars() -> None:
    assert strip_control_chars("ab\x00c\n\x7fd") == "abcd"


def test_split_last_word() -> None:
    assert split_last_word("  one two three ") == ("one two", "three")
    assert split_last_word("only") == ("", "only")
    assert split_last_word("  ") == ("", "")


def test_count_words_unique() -> None:
    assert count_words_unique("Go go GO fast") == 2
    assert count_words_unique("Go go", ignore_case=False) == 2


def test_pad_center() -> None:
    assert pad_center("hi", 6, fillchar="-") == "--hi--"
    with pytest.raises(ValueError, match="single character"):
        pad_center("hi", 4, fillchar="--")


def test_count_lines_nonempty() -> None:
    assert count_lines_nonempty("a\n\n  \nb\n") == 2
    assert count_lines_nonempty("") == 0


def test_strip_leading_zeros() -> None:
    assert strip_leading_zeros("00042") == "42"
    assert strip_leading_zeros("000") == "0"
    assert strip_leading_zeros("") == ""


def test_extract_quoted_strings() -> None:
    assert extract_quoted_strings('say "hello" and \'world\'') == ["hello", "world"]
    assert extract_quoted_strings("plain text") == []


def test_common_lines() -> None:
    assert common_lines("a\nb\nc", "c\na\nd") == ["a", "c"]
    assert common_lines("x", "y") == []


def test_strip_empty_lines() -> None:
    assert strip_empty_lines("a\n\n  \nb") == "a\nb"
    assert strip_empty_lines("   ") == ""


def test_wrap_quotes() -> None:
    assert wrap_quotes("hello") == '"hello"'
    assert wrap_quotes("hello", single=True) == "'hello'"


def test_indent_nonempty() -> None:
    assert indent_nonempty("a\n\nb", spaces=2) == "  a\n\n  b"
    with pytest.raises(ValueError, match="non-negative"):
        indent_nonempty("a", spaces=-1)


def test_strip_suffixes() -> None:
    assert strip_suffixes("archive.tar.gz", [".zip", ".tar.gz"]) == "archive"
    assert strip_suffixes("readme.md", [".txt"]) == "readme.md"


def test_strip_prefixes() -> None:
    assert strip_prefixes("https://example.com", ["http://", "https://"]) == "example.com"
    assert strip_prefixes("example.com", ["https://"]) == "example.com"


def test_pad_left() -> None:
    assert pad_left("42", 5, fillchar="0") == "00042"
    with pytest.raises(ValueError, match="single character"):
        pad_left("42", 5, fillchar="00")


def test_count_char() -> None:
    assert count_char("banana", "a") == 3
    with pytest.raises(ValueError, match="single character"):
        count_char("abc", "ab")


def test_pad_right() -> None:
    assert pad_right("hi", 5, fillchar=".") == "hi..."
    with pytest.raises(ValueError, match="single character"):
        pad_right("hi", 5, fillchar="..")


def test_is_ascii_alpha() -> None:
    assert is_ascii_alpha("CodeVault")
    assert not is_ascii_alpha("Code1")
    assert not is_ascii_alpha("")


def test_count_digits() -> None:
    assert count_digits("v2.0.16") == 4
    assert count_digits("abc") == 0


def test_count_alphabetic() -> None:
    assert count_alphabetic("CodeVault 2026!") == 9
    assert count_alphabetic("123") == 0


def test_strip_trailing_digits() -> None:
    assert strip_trailing_digits("item_042") == "item_"
    assert strip_trailing_digits("abc") == "abc"


def test_has_mixed_case() -> None:
    assert has_mixed_case("Hello") is True
    assert has_mixed_case("hello") is False
    assert has_mixed_case("HELLO") is False


def test_strip_ansi_codes() -> None:
    assert strip_ansi_codes("\x1b[31merror\x1b[0m") == "error"
    assert strip_ansi_codes("plain") == "plain"


def test_has_whitespace() -> None:
    assert has_whitespace("a b") is True
    assert has_whitespace("ab\n") is True
    assert has_whitespace("abc") is False


def test_has_only_digits() -> None:
    assert has_only_digits("12345") is True
    assert has_only_digits("") is False
    assert has_only_digits("12a") is False


def test_has_only_letters() -> None:
    assert has_only_letters("HelloWorld") is True
    assert has_only_letters("") is False
    assert has_only_letters("abc1") is False


def test_strings_ascii_boundary_regressions() -> None:
    assert has_only_letters("é") is False
    assert has_only_digits("²") is False
    assert has_only_digits("0") is True


def test_rgb_to_hex() -> None:
    assert rgb_to_hex(255, 128, 0) == "#FF8000"
    with pytest.raises(ValueError):
        rgb_to_hex(256, 0, 0)


def test_hex_to_rgb() -> None:
    assert hex_to_rgb("#FF8000") == (255, 128, 0)
    assert hex_to_rgb("00ff10") == (0, 255, 16)
    with pytest.raises(ValueError):
        hex_to_rgb("#FFF")


def test_parse_key_value_lines() -> None:
    raw = "# comment\nHOST = localhost\nPORT=8080\n\nINVALID"
    assert parse_key_value_lines(raw) == {"HOST": "localhost", "PORT": "8080"}


def test_extract_hashtags() -> None:
    assert extract_hashtags("Hello #Python and #code_vault!") == ["Python", "code_vault"]
    assert extract_hashtags("no tags here") == []


def test_rgb_to_css() -> None:
    assert rgb_to_css(10, 20, 30) == "rgb(10, 20, 30)"
    assert rgb_to_css(10, 20, 30, 0.5) == "rgba(10, 20, 30, 0.5)"
    with pytest.raises(ValueError):
        rgb_to_css(10, 20, 30, 1.5)


def test_extract_mentions() -> None:
    assert extract_mentions("Hi @alice and @bob_1!") == ["alice", "bob_1"]
    assert extract_mentions("email@example.com") == []


def test_strip_markdown_links() -> None:
    assert strip_markdown_links("See [docs](https://example.com) now.") == "See docs now."


def test_hex_to_css_rgba() -> None:
    assert hex_to_css_rgba("#FF8000", 0.5) == "rgba(255, 128, 0, 0.5)"


def test_extract_urls_plain() -> None:
    assert extract_urls_plain("Visit https://example.com/a and http://test.org.") == [
        "https://example.com/a",
        "http://test.org.",
    ]


def test_rgb_to_hsl() -> None:
    assert rgb_to_hsl(255, 0, 0) == (0.0, 100.0, 50.0)
    assert rgb_to_hsl(0, 0, 0) == (0.0, 0.0, 0.0)
    with pytest.raises(ValueError):
        rgb_to_hsl(-1, 0, 0)


def test_extract_emails_plain() -> None:
    assert extract_emails_plain("Contact a@b.com or c.d@sub.org.") == ["a@b.com", "c.d@sub.org"]


def test_hsl_to_rgb() -> None:
    assert hsl_to_rgb(0.0, 100.0, 50.0) == (255, 0, 0)
    assert hsl_to_rgb(0.0, 0.0, 0.0) == (0, 0, 0)


def test_extract_ipv4_plain() -> None:
    assert extract_ipv4_plain("Server 192.168.1.1 -> 10.0.0.2") == ["192.168.1.1", "10.0.0.2"]


def test_rgb_to_grayscale() -> None:
    assert rgb_to_grayscale(255, 255, 255) == 255
    assert rgb_to_grayscale(0, 0, 0) == 0
    with pytest.raises(ValueError):
        rgb_to_grayscale(300, 0, 0)


def test_extract_numbers_plain() -> None:
    assert extract_numbers_plain("a -3.5 b 42 c") == ["-3.5", "42"]


def test_hsl_color_conversion_all_sectors() -> None:
    assert rgb_to_hsl(0, 255, 0) == (120.0, 100.0, 50.0)
    assert rgb_to_hsl(0, 0, 255) == (240.0, 100.0, 50.0)
    assert hsl_to_rgb(120.0, 100.0, 50.0) == (0, 255, 0)
    assert hsl_to_rgb(240.0, 100.0, 25.0) == (0, 0, 128)


def test_rgb_to_css_invalid_channel_error() -> None:
    with pytest.raises(ValueError):
        rgb_to_css(256, 0, 0)
    with pytest.raises(ValueError):
        rgb_to_css(0, -1, 0)


def test_collapse_whitespace_and_split_camel_case() -> None:
    assert collapse_whitespace("  hello \t  world \n ") == "hello world"
    assert collapse_whitespace("   ") == ""
    assert split_camel_case("parseHTTPResponse2") == ["parse", "HTTP", "Response", "2"]
    assert split_camel_case("") == []
