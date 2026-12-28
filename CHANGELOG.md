# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Fixed

- `strip_url_params` now preserves untouched query fields, repeated keys, literal
  flags, encoding and fragments when removing selected parameters.

### Added

- Reject mixed standard alphabet characters when decoding URL-safe Base64, with strict alphabet and padding regression tests.

- `codevault.algorithms` module with `lower_bound`, `upper_bound`, `equal_range`, `binary_search`, `topological_sort`, `bfs_shortest_path`, `dijkstra_shortest_path`, `connected_components`, `merge_intervals`, `PrefixTrie`, `LRUCache`, `TTLCache`, `rle_encode`, `rle_decode`, and `reservoir_sample`.
- String utilities: `levenshtein_distance`, `strip_accents`, `remove_affixes`, `template_render`, `word_count`, `line_count`, `extract_emails`, `extract_urls`, `normalize_newlines`, `ensure_trailing_newline`, `similarity_ratio`, `escape_markdown`, `strip_html_tags`, `common_prefix`, and `common_suffix`.
- Math and statistics helpers: `gcd`, `lcm`, `prime_factors`, `mean`, `median`, `stddev`, `variance`, `weighted_average`, `normalize_range`, `human_int`, `parse_human_number`, `fibonacci`, `is_power_of_two`, `next_power_of_two`, `running_total`, and `delta_series`.
- Collection and dict helpers: `frequency_map`, `most_common`, `transpose_matrix`, `zip_dict`, `index_where`, `symmetric_diff`, `find_duplicates`, `count_by`, `compact_truthy`, `pluck_field`, `sort_by_keys`, `has_path`, `deep_delete`, `deep_diff`, `map_keys`, `filter_dict`, `strip_none_values`, and `ensure_defaults`.
- Iterator and transform utilities: `pairwise_iter`, `window_iter`, `cycle_n`, `deduplicate_iter`, `nth_item`, `split_before`, `zip_longest_fill`, `drop_until`, `group_aggregate`, `coerce_int`, `coerce_float`, `deduplicate_records`, `sanitize_record_strings`, `flatten_records`, and `unflatten_records`.
- Date, validation, formatting, and encoding additions: `start_of_day`, `end_of_day`, `start_of_week`, `end_of_week`, `quarter_of_date`, `month_bounds`, `parse_duration`, `business_days_between`, `is_business_day`, `is_leap_year`, `days_in_month`, `to_unix_timestamp`, `from_unix_timestamp`, `age_in_years`, `is_semver`, `is_hex_color`, `is_slug`, `is_port`, `in_closed_range`, `is_cidr`, `is_mac_address`, `is_cron_expr`, `is_iso_date`, `is_iso_datetime`, `is_base64`, `is_identifier`, `validate_keys`, `format_percentage`, `format_ordinal`, `format_list_oxford`, `format_kv_list`, `format_tree`, `truncate_middle`, `wrap_text`, `progress_bar`, `url_encode`, `url_decode`, `rot13`, `crc32_checksum`, `blake2b_hash`, `base32_encode`, `base32_decode`, `base85_encode`, `base85_decode`, and `verify_hmac_signature`.
- Serialization, URL, path, functional, and devtools additions: `ndjson_loads`, `ndjson_dumps`, `read_ndjson`, `write_ndjson`, `parse_dotenv`, `dump_dotenv`, `parse_ini_str`, `dump_ini_str`, `is_same_origin`, `normalize_url`, `ensure_url_scheme`, `mask_url_credentials`, `is_absolute_url`, `replace_url_path`, `read_text_lines`, `write_text_lines`, `dir_size_bytes`, `backup_file`, `ensure_parent_dir`, `temp_directory`, `remove_empty_dirs`, `split_all_extensions`, `negate`, `partial_right`, `throttle`, `safe_call`, `fan_out`, `CircuitBreaker`, `CircuitOpenError`, `JsonLogFormatter`, `CapturedOutput`, `capture_output`, `get_env_prefix`, `Stopwatch.lap`, and `memory_size_bytes`.
- Executable example scripts under `examples/` with automated smoke tests.
- Algorithms & similarity: `DisjointSet`, `PriorityQueue`, `a_star_search`, `kmp_search`, `jaccard_similarity`, `overlap_coefficient`, `cosine_similarity`, `longest_common_subsequence`, `top_k`, and `bottom_k`.
- Strings, validation, numbers, collections, dicts & iterators: `diff_text`, `soundex`, `wrap_code_block`, `split_nonempty_lines`, `count_substring`, `is_luhn`, `is_private_ip`, `is_loopback_ip`, `clamp_unit`, `remap_range`, `is_even`, `is_odd`, `factorial`, `geometric_mean`, `harmonic_mean`, `rotate_list`, `move_item`, `min_max_by`, `intersperse`, `deep_freeze`, `merge_dicts_with`, `invert_multi_dict`, `pad_iter`, `split_after`, `accumulate_iter`, `count_iter`, `pivot_counts`, and `normalize_record_keys`.
- Dates, formatting, serialization, encoding, URLs, paths, functional & devtools: `next_weekday`, `previous_weekday`, `iter_months`, `quarter_bounds`, `format_ratio`, `align_columns`, `highlight_matches`, `iter_ndjson`, `iter_csv_dicts`, `read_dotenv`, `write_dotenv`, `xor_bytes`, `is_relative_url`, `resolve_url_join`, `split_host_port`, `canonicalize_query`, `copy_file_atomic`, `touch_file`, `list_subdirs`, `is_subpath`, `pipe_funcs`, `coalesce_calls`, `memoize_ttl`, `temp_env`, and `warn_once`.

### Changed

- Fixed `ensure_extension` to leave paths unchanged when given an empty extension.
- Expanded CI coverage and package classifiers through Python 3.15, including the stable Python 3.14 and 3.15 release lines.
- Made eager and lazy CSV parsing consistent. Missing cells become empty strings, quoted line endings are preserved, and both readers support optional trimming. Extra cells and duplicate headers (including collisions after trimming) raise `csv.Error`.
- Reject duplicate explicit CSV fields before writing, leaving any existing destination unchanged.
- Improved `flatten` to use an iterative stack rather than recursion, avoiding `RecursionError` on deeply nested structures.
- Improved `truncate(..., preserve_words=True)` to respect tabs and newlines in addition to spaces.
- Expanded `parse_iso_datetime` for Python 3.10 compatibility and fixed sub-millisecond rollover in `format_duration`.
- Fixed `sanitize_filename` to strip trailing spaces and dots left behind after `max_length` truncation.

## [0.1.0] - 2026-12-15

### Added

- Initial public release of `codevault` with zero runtime dependencies and full Python 3.10+ type annotations (`py.typed`).
- 15 utility modules covering strings, numbers, collections, dictionaries, dates/times, validation, formatting, JSON/CSV serialization, encoding/hashing, URLs, file paths, iterators, data transformations, functional composition/retry, and developer productivity tools.
- Comprehensive pytest unit test suite with doctests and >=90% branch coverage enforcement.
- Ruff linting, strict Mypy type checking, and Hatchling sdist/wheel packaging.
- Automated API reference generator (`scripts/generate_docs.py`) producing `docs/api.md`.
- GitHub Actions CI workflow testing Python 3.10–3.15 across Ubuntu and Windows.
