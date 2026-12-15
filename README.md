# CodeVault

[![CI](https://github.com/ayjed/CodeVault/actions/workflows/ci.yml/badge.svg)](https://github.com/ayjed/CodeVault/actions/workflows/ci.yml)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Typed](https://img.shields.io/badge/typing-typed-blueviolet.svg)](src/codevault/py.typed)

**CodeVault** is a lightweight, zero-dependency, strongly-typed Python 3.10+ utility library providing practical, battle-tested helpers for everyday software development.

## Features

- **Zero runtime dependencies** — built exclusively on the Python standard library.
- **Strictly typed** — full PEP 484 / PEP 561 type annotations (`py.typed` included).
- **15 focused modules** — clean, predictable, single-purpose functions with explicit error handling.
- **Thoroughly tested** — unit tests, edge-case coverage, doctests, and >=90% branch coverage.

## Installation

```bash
pip install codevault
```

For local development:

```bash
git clone https://github.com/ayjed/CodeVault.git
cd CodeVault
python -m venv .venv
.venv/Scripts/activate  # or: source .venv/bin/activate
pip install -e ".[dev]"
```

## Module Overview

| Module | Purpose | Key Utilities |
| --- | --- | --- |
| `codevault.strings` | Text normalization & formatting | `slugify`, `truncate`, `to_snake_case`, `to_camel_case`, `to_kebab_case`, `strip_ansi`, `mask_sensitive`, `dedent_strip` |
| `codevault.numbers` | Numeric & math helpers | `clamp`, `safe_divide`, `round_half_up`, `percentage`, `moving_average`, `lerp`, `percentile`, `is_prime` |
| `codevault.collections` | List & collection transforms | `chunk`, `unique_ordered`, `flatten`, `group_by`, `partition`, `sliding_window` |
| `codevault.dicts` | Nested dictionary operations | `deep_get`, `deep_set`, `deep_merge`, `flatten_dict`, `unflatten_dict`, `pick`, `omit`, `invert_dict` |
| `codevault.dates` | Dates, durations & business days | `utc_now`, `parse_iso_datetime`, `format_duration`, `humanize_timedelta`, `is_weekend`, `add_business_days`, `date_range` |
| `codevault.validation` | Input & format validation | `is_email`, `is_url`, `is_uuid`, `is_ipv4`, `is_ipv6`, `is_json`, `is_non_empty_str`, `require` |
| `codevault.formatting` | Display & CLI formatting | `format_bytes`, `format_number`, `format_currency`, `pluralize`, `format_table`, `indent_lines` |
| `codevault.serialization` | JSON & CSV helpers | `safe_json_loads`, `pretty_json`, `read_json`, `write_json`, `csv_to_dicts`, `dicts_to_csv`, `read_csv`, `write_csv` |
| `codevault.encoding` | Encoding, hashing & escaping | `b64_encode`, `b64_decode`, `hex_encode`, `hex_decode`, `sha256_hash`, `hmac_sign`, `constant_time_compare`, `html_escape`, `html_unescape` |
| `codevault.urls` | URL & query string manipulation | `build_url`, `parse_query_params`, `update_query_params`, `join_url_paths`, `strip_url_params`, `extract_domain` |
| `codevault.paths` | Safe filesystem operations | `ensure_dir`, `safe_join`, `atomic_write_text`, `atomic_write_bytes`, `find_files`, `sanitize_filename`, `file_sha256` |
| `codevault.iterators` | Lazy stream & iterator tools | `batched`, `take`, `first`, `interleave`, `peekable`, `consume` |
| `codevault.transforms` | Tabular & record transforms | `records_to_index`, `pivot_records`, `rename_keys`, `coerce_bool`, `normalize_whitespace`, `diff_dicts`, `map_values`, `select_fields` |
| `codevault.functional` | Composition, caching & retries | `compose`, `pipe`, `memoize`, `retry`, `once`, `identity`, `tap` |
| `codevault.devtools` | Timing, env & diagnostics | `Stopwatch`, `timed`, `RateLimiter`, `get_env`, `suppress_and_log`, `deprecated` |

## Usage Examples

### Strings, Collections & Dictionaries

```python
from codevault import chunk, deep_merge, slugify, to_snake_case

slug = slugify("Hello, Café World! 2026")
# 'hello-cafe-world-2026'

key = to_snake_case("HTTPResponseCode")
# 'http_response_code'

batches = chunk(range(5), 2)
# [[0, 1], [2, 3], [4]]

config = deep_merge({"db": {"host": "localhost", "port": 5432}}, {"db": {"port": 5433}})
# {'db': {'host': 'localhost', 'port': 5433}}
```

### Safe File Writes, JSON & URLs

```python
from codevault import build_url, safe_join, write_json

url = build_url("https://api.example.com/v1/", "/items", params={"page": 2, "tag": ["py", "oss"]})
# 'https://api.example.com/v1/items?page=2&tag=py&tag=oss'

target = safe_join("./data", "exports", "summary.json")
write_json(target, {"status": "ok", "count": 42})
```

### Functional Retries & Developer Productivity

```python
from codevault import RateLimiter, Stopwatch, get_env, retry

@retry(max_attempts=3, delay=0.2, backoff=2.0, exceptions=(TimeoutError,))
def fetch_status() -> str:
    return "ok"

limiter = RateLimiter(max_calls=5, period=1.0)
if limiter.allow():
    with Stopwatch() as sw:
        _ = fetch_status()
    print(f"Completed in {sw.elapsed:.4f}s")

port = get_env("PORT", default=8080, cast=int)
```

## Documentation

- Full auto-generated API reference: [docs/api.md](docs/api.md)
- Regenerate API docs from source docstrings:

```bash
python scripts/generate_docs.py
```

## Development & Verification

```bash
pytest --doctest-modules src tests
ruff check src tests scripts
mypy src tests scripts
python -m build
twine check dist/*
```

## License

Released under the [MIT License](LICENSE).
