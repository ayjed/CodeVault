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
