# CodeVault

[![CI](https://github.com/ayjed/CodeVault/actions/workflows/ci.yml/badge.svg)](https://github.com/ayjed/CodeVault/actions/workflows/ci.yml)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Typed](https://img.shields.io/badge/typing-typed-blueviolet.svg)](src/codevault/py.typed)

**CodeVault** is a lightweight, zero-dependency, strongly-typed Python 3.10+ utility library providing practical, battle-tested helpers for everyday software development.

## Features

- **Zero runtime dependencies** — built exclusively on the Python standard library.
- **Strictly typed** — full PEP 484 / PEP 561 type annotations (`py.typed` included).
- **16 focused modules** — clean, predictable, single-purpose functions with explicit error handling.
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
| `codevault.strings` | Text normalization & formatting | `slugify`, `truncate`, `to_snake_case`, `to_camel_case`, `to_kebab_case`, `strip_ansi`, `mask_sensitive`, `dedent_strip`, `levenshtein_distance`, `strip_accents`, `remove_affixes`, `template_render` |
| `codevault.numbers` | Numeric & math helpers | `clamp`, `safe_divide`, `round_half_up`, `percentage`, `moving_average`, `lerp`, `percentile`, `is_prime`, `gcd`, `lcm`, `prime_factors`, `mean`, `median`, `stddev`, `human_int`, `parse_human_number` |
| `codevault.algorithms` | Search, ordering & graph traversal | `lower_bound`, `binary_search`, `topological_sort`, `bfs_shortest_path`, `connected_components` |
| `codevault.collections` | List & collection transforms | `chunk`, `unique_ordered`, `flatten`, `group_by`, `partition`, `sliding_window`, `frequency_map`, `most_common`, `transpose_matrix`, `zip_dict`, `index_where`, `symmetric_diff` |
| `codevault.dicts` | Nested dictionary operations | `deep_get`, `deep_set`, `deep_merge`, `flatten_dict`, `unflatten_dict`, `pick`, `omit`, `invert_dict`, `has_path`, `deep_delete`, `map_keys`, `filter_dict` |
| `codevault.dates` | Dates, durations & business days | `utc_now`, `parse_iso_datetime`, `format_duration`, `parse_duration`, `humanize_timedelta`, `is_weekend`, `add_business_days`, `business_days_between`, `date_range`, `start_of_day`, `end_of_day`, `month_bounds` |
| `codevault.validation` | Input & format validation | `is_email`, `is_url`, `is_uuid`, `is_ipv4`, `is_ipv6`, `is_json`, `is_non_empty_str`, `is_semver`, `is_hex_color`, `is_slug`, `is_port`, `in_closed_range`, `require` |
| `codevault.formatting` | Display & CLI formatting | `format_bytes`, `format_number`, `format_currency`, `format_percentage`, `pluralize`, `format_table`, `indent_lines`, `wrap_text`, `progress_bar` |
| `codevault.serialization` | JSON, NDJSON & CSV helpers | `safe_json_loads`, `pretty_json`, `read_json`, `write_json`, `ndjson_loads`, `ndjson_dumps`, `read_ndjson`, `write_ndjson`, `csv_to_dicts`, `dicts_to_csv`, `read_csv`, `write_csv` |
| `codevault.encoding` | Encoding, hashing & escaping | `b64_encode`, `b64_decode`, `base32_encode`, `base32_decode`, `hex_encode`, `hex_decode`, `sha256_hash`, `blake2b_hash`, `crc32_checksum`, `hmac_sign`, `constant_time_compare`, `html_escape`, `html_unescape`, `url_encode`, `url_decode`, `rot13` |
| `codevault.urls` | URL & query string manipulation | `build_url`, `parse_query_params`, `update_query_params`, `join_url_paths`, `strip_url_params`, `extract_domain`, `is_same_origin`, `normalize_url` |
| `codevault.paths` | Safe filesystem operations | `ensure_dir`, `safe_join`, `atomic_write_text`, `atomic_write_bytes`, `find_files`, `sanitize_filename`, `file_sha256`, `read_text_lines`, `write_text_lines`, `dir_size_bytes`, `backup_file` |
| `codevault.iterators` | Lazy stream & iterator tools | `batched`, `take`, `first`, `interleave`, `peekable`, `consume`, `pairwise_iter`, `window_iter`, `cycle_n`, `deduplicate_iter` |
| `codevault.transforms` | Tabular & record transforms | `records_to_index`, `pivot_records`, `group_aggregate`, `rename_keys`, `coerce_bool`, `coerce_int`, `coerce_float`, `normalize_whitespace`, `diff_dicts`, `map_values`, `select_fields` |
| `codevault.functional` | Composition, caching & retries | `compose`, `pipe`, `memoize`, `retry`, `once`, `identity`, `tap`, `negate`, `partial_right` |
| `codevault.devtools` | Timing, resilience & diagnostics | `Stopwatch`, `timed`, `RateLimiter`, `CircuitBreaker`, `CircuitOpenError`, `capture_output`, `get_env`, `suppress_and_log`, `deprecated` |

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
- Runnable usage examples: [examples/quickstart.py](examples/quickstart.py), [examples/data_pipeline.py](examples/data_pipeline.py)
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
