"""Executable example: streaming NDJSON, .env files, record normalization, and temp_env."""

from __future__ import annotations

import os
from pathlib import Path

from codevault import (
    canonicalize_query,
    iter_ndjson,
    normalize_record_keys,
    pivot_counts,
    read_dotenv,
    temp_directory,
    temp_env,
    write_dotenv,
    write_ndjson,
)


def run_demo(workdir: Path) -> dict[str, object]:
    env_file = workdir / ".env"
    write_dotenv(env_file, {"APP_ENV": "staging", "API_PORT": "9090"})
    loaded_env = read_dotenv(env_file)

    with temp_env(loaded_env):
        active_env = os.environ["APP_ENV"]

    events_file = workdir / "events.ndjson"
    write_ndjson(
        events_file,
        [
            {"ServiceName": "auth", "StatusCode": 200},
            {"ServiceName": "auth", "StatusCode": 200},
            {"ServiceName": "billing", "StatusCode": 502},
        ],
    )
    normalized = normalize_record_keys(iter_ndjson(events_file))
    counts = pivot_counts(normalized, "service_name", "status_code")
    canonical = canonicalize_query("?z=9&env=staging&a=1")
    return {
        "active_env": active_env,
        "counts": counts,
        "canonical_query": canonical,
    }


def main() -> None:
    with temp_directory(prefix="codevault-demo-") as tmp:
        result = run_demo(tmp)
        print(
            f"env={result['active_env']} "
            f"counts={result['counts']} "
            f"query={result['canonical_query']}"
        )


if __name__ == "__main__":
    main()
