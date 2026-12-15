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
| `codevault.strings` | Text normalization & formatting | `slugify`, `truncate`, `to_snake_case`, `to_camel_case`, `to_kebab_case`, `strip_ansi`, `mask_sensitive`, `dedent_strip`, `levenshtein_distance`, `strip_accents`, `remove_affixes`, `template_render`, `word_count`, `line_count`, `extract_emails`, `extract_urls`, `normalize_newlines`, `ensure_trailing_newline`, `similarity_ratio`, `escape_markdown`, `strip_html_tags`, `common_prefix`, `common_suffix`, `diff_text`, `soundex`, `wrap_code_block`, `split_nonempty_lines`, `count_substring` |
| `codevault.numbers` | Numeric & math helpers | `clamp`, `clamp_unit`, `remap_range`, `safe_divide`, `round_half_up`, `percentage`, `moving_average`, `lerp`, `percentile`, `is_prime`, `is_even`, `is_odd`, `factorial`, `gcd`, `lcm`, `prime_factors`, `mean`, `median`, `geometric_mean`, `harmonic_mean`, `stddev`, `variance`, `weighted_average`, `normalize_range`, `human_int`, `parse_human_number`, `fibonacci`, `is_power_of_two`, `next_power_of_two`, `running_total`, `delta_series` |
| `codevault.algorithms` | Search, caching & graph traversal | `lower_bound`, `upper_bound`, `equal_range`, `binary_search`, `topological_sort`, `bfs_shortest_path`, `dijkstra_shortest_path`, `a_star_search`, `connected_components`, `merge_intervals`, `DisjointSet`, `PriorityQueue`, `PrefixTrie`, `LRUCache`, `TTLCache`, `rle_encode`, `rle_decode`, `reservoir_sample`, `kmp_search`, `jaccard_similarity`, `overlap_coefficient`, `cosine_similarity`, `longest_common_subsequence`, `top_k`, `bottom_k` |
| `codevault.collections` | List & collection transforms | `chunk`, `unique_ordered`, `flatten`, `group_by`, `partition`, `sliding_window`, `frequency_map`, `most_common`, `transpose_matrix`, `zip_dict`, `index_where`, `symmetric_diff`, `find_duplicates`, `count_by`, `compact_truthy`, `pluck_field`, `sort_by_keys`, `rotate_list`, `move_item`, `min_max_by`, `intersperse` |
| `codevault.dicts` | Nested dictionary operations | `deep_get`, `deep_set`, `deep_merge`, `deep_delete`, `deep_diff`, `deep_freeze`, `merge_dicts_with`, `invert_multi_dict`, `has_path`, `flatten_dict`, `unflatten_dict`, `pick`, `omit`, `invert_dict`, `map_keys`, `filter_dict`, `strip_none_values`, `ensure_defaults` |
| `codevault.dates` | Dates, durations & business days | `utc_now`, `parse_iso_datetime`, `format_duration`, `parse_duration`, `humanize_timedelta`, `is_weekend`, `is_business_day`, `add_business_days`, `business_days_between`, `date_range`, `start_of_day`, `end_of_day`, `start_of_week`, `end_of_week`, `next_weekday`, `previous_weekday`, `iter_months`, `quarter_of_date`, `quarter_bounds`, `month_bounds`, `is_leap_year`, `days_in_month`, `to_unix_timestamp`, `from_unix_timestamp`, `age_in_years` |
| `codevault.validation` | Input & format validation | `is_email`, `is_url`, `is_uuid`, `is_ipv4`, `is_ipv6`, `is_private_ip`, `is_loopback_ip`, `is_cidr`, `is_mac_address`, `is_cron_expr`, `is_iso_date`, `is_iso_datetime`, `is_json`, `is_base64`, `is_identifier`, `is_luhn`, `is_non_empty_str`, `is_semver`, `is_hex_color`, `is_slug`, `is_port`, `in_closed_range`, `validate_keys`, `require` |
| `codevault.formatting` | Display & CLI formatting | `format_bytes`, `format_number`, `format_currency`, `format_percentage`, `format_ratio`, `format_ordinal`, `format_list_oxford`, `format_kv_list`, `format_table`, `format_tree`, `align_columns`, `highlight_matches`, `pluralize`, `indent_lines`, `wrap_text`, `truncate_middle`, `progress_bar` |
| `codevault.serialization` | JSON, NDJSON, CSV, INI & `.env` | `safe_json_loads`, `pretty_json`, `read_json`, `write_json`, `ndjson_loads`, `ndjson_dumps`, `read_ndjson`, `write_ndjson`, `iter_ndjson`, `csv_to_dicts`, `dicts_to_csv`, `read_csv`, `write_csv`, `iter_csv_dicts`, `parse_dotenv`, `dump_dotenv`, `read_dotenv`, `write_dotenv`, `parse_ini_str`, `dump_ini_str` |
| `codevault.encoding` | Encoding, hashing & escaping | `b64_encode`, `b64_decode`, `base32_encode`, `base32_decode`, `base85_encode`, `base85_decode`, `hex_encode`, `hex_decode`, `sha256_hash`, `blake2b_hash`, `crc32_checksum`, `hmac_sign`, `verify_hmac_signature`, `constant_time_compare`, `html_escape`, `html_unescape`, `url_encode`, `url_decode`, `rot13`, `xor_bytes` |
| `codevault.urls` | URL & query string manipulation | `build_url`, `parse_query_params`, `update_query_params`, `canonicalize_query`, `join_url_paths`, `replace_url_path`, `resolve_url_join`, `strip_url_params`, `extract_domain`, `split_host_port`, `is_absolute_url`, `is_relative_url`, `is_same_origin`, `normalize_url`, `ensure_url_scheme`, `mask_url_credentials` |
| `codevault.paths` | Safe filesystem operations | `ensure_dir`, `ensure_parent_dir`, `safe_join`, `is_subpath`, `atomic_write_text`, `atomic_write_bytes`, `copy_file_atomic`, `touch_file`, `find_files`, `list_subdirs`, `sanitize_filename`, `file_sha256`, `read_text_lines`, `write_text_lines`, `dir_size_bytes`, `backup_file`, `temp_directory`, `remove_empty_dirs`, `split_all_extensions` |
| `codevault.iterators` | Lazy stream & iterator tools | `batched`, `take`, `first`, `nth_item`, `interleave`, `peekable`, `consume`, `pairwise_iter`, `window_iter`, `cycle_n`, `deduplicate_iter`, `split_before`, `split_after`, `pad_iter`, `accumulate_iter`, `count_iter`, `zip_longest_fill`, `drop_until` |
| `codevault.transforms` | Tabular & record transforms | `records_to_index`, `pivot_records`, `pivot_counts`, `group_aggregate`, `rename_keys`, `normalize_record_keys`, `coerce_bool`, `coerce_int`, `coerce_float`, `normalize_whitespace`, `diff_dicts`, `map_values`, `select_fields`, `deduplicate_records`, `sanitize_record_strings`, `flatten_records`, `unflatten_records` |
| `codevault.functional` | Composition, caching & retries | `compose`, `pipe`, `pipe_funcs`, `fan_out`, `coalesce_calls`, `memoize`, `memoize_ttl`, `retry`, `once`, `throttle`, `safe_call`, `identity`, `tap`, `negate`, `partial_right` |
| `codevault.devtools` | Timing, resilience & diagnostics | `Stopwatch`, `timed`, `RateLimiter`, `CircuitBreaker`, `CircuitOpenError`, `JsonLogFormatter`, `CapturedOutput`, `capture_output`, `get_env`, `get_env_prefix`, `temp_env`, `warn_once`, `memory_size_bytes`, `suppress_and_log`, `deprecated` |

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
- Runnable usage examples: [examples/quickstart.py](examples/quickstart.py), [examples/data_pipeline.py](examples/data_pipeline.py), [examples/graph_and_cache_demo.py](examples/graph_and_cache_demo.py), [examples/config_and_logging_demo.py](examples/config_and_logging_demo.py), [examples/search_and_similarity_demo.py](examples/search_and_similarity_demo.py), [examples/streaming_and_env_demo.py](examples/streaming_and_env_demo.py)
- Regenerate API docs from source docstrings:

```bash
python scripts/generate_docs.py
```

## Development & Verification

```bash
pytest --doctest-modules src tests
ruff check src tests scripts examples
mypy src tests scripts examples
python -m build
twine check dist/*
```

## License

Released under the [MIT License](LICENSE).
