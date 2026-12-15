from __future__ import annotations

import importlib.util
from pathlib import Path

from codevault import capture_output

EXAMPLES_DIR = Path(__file__).resolve().parent.parent / "examples"


def _load_module(path: Path) -> object:
    spec = importlib.util.spec_from_file_location(path.stem, path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_quickstart_example() -> None:
    mod = _load_module(EXAMPLES_DIR / "quickstart.py")
    with capture_output() as out:
        mod.main()  # type: ignore[attr-defined]
    assert "| Feature" in out.stdout
    assert "build -> test -> release" in out.stdout


def test_data_pipeline_example(tmp_path: Path) -> None:
    mod = _load_module(EXAMPLES_DIR / "data_pipeline.py")
    totals, ndjson_path, csv_path = mod.run_pipeline(tmp_path)  # type: ignore[attr-defined]
    assert totals == {"Core Platform": 2000, "Data Infra": 500}
    assert ndjson_path.is_file()
    assert csv_path.is_file()

    with capture_output() as out:
        mod.main()  # type: ignore[attr-defined]
    assert "Core Platform" in out.stdout


def test_graph_and_cache_demo_example() -> None:
    mod = _load_module(EXAMPLES_DIR / "graph_and_cache_demo.py")
    res = mod.run_demo()  # type: ignore[attr-defined]
    assert res["shortest"] == (3.5, ["gateway", "auth", "db"])
    assert res["windows"] == [(1, 6), (8, 12)]
    assert res["suggestions"] == ["codec", "codevault", "compress"]
    assert res["lru_keys"] == ["k1", "k3"]
    assert res["expired_lookup"] is None

    with capture_output() as out:
        mod.main()  # type: ignore[attr-defined]
    assert "├── shortest:" in out.stdout


def test_config_and_logging_demo_example() -> None:
    mod = _load_module(EXAMPLES_DIR / "config_and_logging_demo.py")
    merged, log_entry = mod.run_config_demo()  # type: ignore[attr-defined]
    assert merged["db_url"] == "https://***@db.internal:5432/prod"
    assert merged["server"] == {"workers": "4", "timeout": "30"}
    assert log_entry["level"] == "INFO"
    assert "secret" not in log_entry["message"]

    with capture_output() as out:
        mod.main()  # type: ignore[attr-defined]
    assert "Config:" in out.stdout


def test_search_and_similarity_demo_example() -> None:
    mod = _load_module(EXAMPLES_DIR / "search_and_similarity_demo.py")
    res = mod.run_demo()  # type: ignore[attr-defined]
    assert res["route"] == (3.0, [(0, 0), (1, 0), (1, 1), (2, 0)])
    assert res["kmp_hits"] == [0, 7]
    assert res["jaccard"] == 0.5
    assert res["cosine"] == 0.8
    assert res["phonetic"] == ("R163", "R163")
    assert res["highlighted"] == "[CodeVault] utilities make Python safe"

    with capture_output() as out:
        mod.main()  # type: ignore[attr-defined]
    assert "[CodeVault]" in out.stdout
    assert "kmp_hits" in out.stdout


def test_streaming_and_env_demo_example(tmp_path: Path) -> None:
    mod = _load_module(EXAMPLES_DIR / "streaming_and_env_demo.py")
    res = mod.run_demo(tmp_path)  # type: ignore[attr-defined]
    assert res["active_env"] == "staging"
    assert res["counts"] == {"auth": {200: 2}, "billing": {502: 1}}
    assert res["canonical_query"] == "a=1&env=staging&z=9"

    with capture_output() as out:
        mod.main()  # type: ignore[attr-defined]
    assert "env=staging" in out.stdout
