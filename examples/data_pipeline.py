"""Executable example: record normalization, aggregation, and NDJSON/CSV export."""

from __future__ import annotations

import tempfile
from pathlib import Path

from codevault import (
    coerce_float,
    coerce_int,
    group_aggregate,
    normalize_whitespace,
    read_ndjson,
    write_csv,
    write_ndjson,
)


def run_pipeline(output_dir: Path) -> tuple[dict[str, float], Path, Path]:
    raw_events = [
        {"team": "  Core  Platform ", "requests": " 1200 ", "latency_ms": "12.5"},
        {"team": "Core Platform", "requests": "800", "latency_ms": "15.0"},
        {"team": "Data   Infra", "requests": "500", "latency_ms": "22.5"},
    ]

    cleaned = [
        {
            "team": normalize_whitespace(str(row["team"])),
            "requests": coerce_int(row["requests"]),
            "latency_ms": coerce_float(row["latency_ms"]),
        }
        for row in raw_events
    ]

    totals = group_aggregate(cleaned, group_key="team", value_key="requests")
    ndjson_path = write_ndjson(output_dir / "events.ndjson", cleaned)
    summary_rows = [{"team": k, "total": v} for k, v in totals.items()]
    csv_path = write_csv(output_dir / "summary.csv", summary_rows)
    _ = read_ndjson(ndjson_path)
    return totals, ndjson_path, csv_path


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        totals, ndjson_path, csv_path = run_pipeline(Path(tmp))
        print("Aggregated requests:", totals)
        print("Wrote:", ndjson_path.name, "and", csv_path.name)


if __name__ == "__main__":
    main()
