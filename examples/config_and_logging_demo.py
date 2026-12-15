"""Executable example: configuration parsing, schema validation, and JSON logging."""

from __future__ import annotations

import json
import logging

from codevault import (
    JsonLogFormatter,
    Stopwatch,
    ensure_defaults,
    mask_url_credentials,
    parse_dotenv,
    parse_ini_str,
    validate_keys,
)


def run_config_demo() -> tuple[dict[str, object], dict[str, object]]:
    env_cfg = parse_dotenv(
        "APP_HOST=0.0.0.0\n"
        'DB_URL="https://admin:secret@db.internal:5432/prod" # redacted below\n'
    )
    validate_keys(env_cfg, required=["APP_HOST", "DB_URL"])

    ini_cfg = parse_ini_str("[server]\nworkers = 4\n")
    merged = ensure_defaults(
        {"server": ini_cfg["server"], "db_url": mask_url_credentials(env_cfg["DB_URL"])},
        {"server": {"workers": "2", "timeout": "30"}},
    )

    sw = Stopwatch().start()
    formatter = JsonLogFormatter()
    record = logging.LogRecord(
        name="codevault.demo",
        level=logging.INFO,
        pathname=__file__,
        lineno=1,
        msg="Loaded configuration for %s",
        args=(merged["db_url"],),
        exc_info=None,
    )
    log_entry = json.loads(formatter.format(record))
    _ = sw.lap()
    return merged, log_entry


def main() -> None:
    merged, log_entry = run_config_demo()
    print("Config:", merged)
    print("Log:", json.dumps(log_entry))


if __name__ == "__main__":
    main()
