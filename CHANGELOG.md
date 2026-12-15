# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-12-15

### Added

- Initial public release of `codevault` with zero runtime dependencies and full Python 3.10+ type annotations (`py.typed`).
- 15 utility modules covering strings, numbers, collections, dictionaries, dates/times, validation, formatting, JSON/CSV serialization, encoding/hashing, URLs, file paths, iterators, data transformations, functional composition/retry, and developer productivity tools.
- Comprehensive pytest unit test suite with doctests and >=90% branch coverage enforcement.
- Ruff linting, strict Mypy type checking, and Hatchling sdist/wheel packaging.
- Automated API reference generator (`scripts/generate_docs.py`) producing `docs/api.md`.
- GitHub Actions CI workflow testing Python 3.10–3.13 across Ubuntu and Windows.
