# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- `codevault.algorithms` module with `lower_bound`, `binary_search`, `topological_sort`, `bfs_shortest_path`, and `connected_components`.
- String utilities: `levenshtein_distance`, `strip_accents`, `remove_affixes`, and `template_render`.
- Math and statistics helpers: `gcd`, `lcm`, `prime_factors`, `mean`, `median`, `stddev`, `human_int`, and `parse_human_number`.
- Collection and dict helpers: `frequency_map`, `most_common`, `transpose_matrix`, `zip_dict`, `index_where`, `symmetric_diff`, `has_path`, `deep_delete`, `map_keys`, and `filter_dict`.
- Iterator and transform utilities: `pairwise_iter`, `window_iter`, `cycle_n`, `deduplicate_iter`, `group_aggregate`, `coerce_int`, and `coerce_float`.
- Date, validation, formatting, and encoding additions: `start_of_day`, `end_of_day`, `month_bounds`, `parse_duration`, `business_days_between`, `is_semver`, `is_hex_color`, `is_slug`, `is_port`, `in_closed_range`, `format_percentage`, `wrap_text`, `progress_bar`, `url_encode`, `url_decode`, `rot13`, `crc32_checksum`, `blake2b_hash`, `base32_encode`, and `base32_decode`.
- Serialization, URL, path, functional, and devtools additions: `ndjson_loads`, `ndjson_dumps`, `read_ndjson`, `write_ndjson`, `is_same_origin`, `normalize_url`, `read_text_lines`, `write_text_lines`, `dir_size_bytes`, `backup_file`, `negate`, `partial_right`, `CircuitBreaker`, `CircuitOpenError`, and `capture_output`.
- Executable example scripts under `examples/` with automated smoke tests.

### Changed

- Improved `flatten` to use an iterative stack rather than recursion, avoiding `RecursionError` on deeply nested structures.
- Improved `truncate(..., preserve_words=True)` to respect tabs and newlines in addition to spaces.
- Expanded `parse_iso_datetime` for Python 3.10 compatibility and fixed sub-millisecond rollover in `format_duration`.

## [0.1.0] - 2026-12-15

### Added

- Initial public release of `codevault` with zero runtime dependencies and full Python 3.10+ type annotations (`py.typed`).
- 15 utility modules covering strings, numbers, collections, dictionaries, dates/times, validation, formatting, JSON/CSV serialization, encoding/hashing, URLs, file paths, iterators, data transformations, functional composition/retry, and developer productivity tools.
- Comprehensive pytest unit test suite with doctests and >=90% branch coverage enforcement.
- Ruff linting, strict Mypy type checking, and Hatchling sdist/wheel packaging.
- Automated API reference generator (`scripts/generate_docs.py`) producing `docs/api.md`.
- GitHub Actions CI workflow testing Python 3.10–3.13 across Ubuntu and Windows.
