"""Automatically generate Markdown API documentation from CodeVault modules."""

from __future__ import annotations

import importlib
import inspect
import pkgutil
from pathlib import Path

import codevault

ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "docs" / "api.md"


def _format_signature(obj: object) -> str:
    try:
        sig = inspect.signature(obj)  # type: ignore[arg-type]
        return str(sig)
    except (ValueError, TypeError):
        return "()"


def generate_api_docs() -> str:
    """Introspect public modules in ``codevault`` and return Markdown API reference."""
    lines: list[str] = [
        "# CodeVault API Reference",
        "",
        (
            f"Auto-generated from `codevault` v{codevault.__version__} "
            "docstrings and type annotations."
        ),
        "",
    ]

    module_names = sorted(
        mod.name
        for mod in pkgutil.iter_modules(codevault.__path__)
        if not mod.name.startswith("_")
    )

    lines.append("## Modules")
    lines.append("")
    for mod_name in module_names:
        module = importlib.import_module(f"codevault.{mod_name}")
        summary = (inspect.getdoc(module) or "").splitlines()[0] if inspect.getdoc(module) else ""
        lines.append(f"- [`codevault.{mod_name}`](#codevault{mod_name}): {summary}")
    lines.append("")

    for mod_name in module_names:
        module = importlib.import_module(f"codevault.{mod_name}")
        mod_doc = inspect.getdoc(module) or ""
        lines.append(f"## `codevault.{mod_name}`")
        lines.append("")
        if mod_doc:
            lines.append(mod_doc)
            lines.append("")

        members: list[tuple[str, object]] = []
        for name, obj in inspect.getmembers(module):
            if name.startswith("_"):
                continue
            if getattr(obj, "__module__", None) != module.__name__:
                continue
            if inspect.isfunction(obj) or inspect.isclass(obj):
                members.append((name, obj))

        for name, obj in members:
            kind = "class" if inspect.isclass(obj) else "def"
            sig = _format_signature(obj)
            lines.append(f"### `{kind} {name}{sig}`")
            lines.append("")
            doc = inspect.getdoc(obj)
            if doc:
                lines.append(doc)
                lines.append("")

            if inspect.isclass(obj):
                for m_name, m_obj in inspect.getmembers(obj):
                    if m_name.startswith("_"):
                        continue
                    if inspect.isfunction(m_obj) or isinstance(
                        inspect.getattr_static(obj, m_name), property
                    ):
                        m_doc = inspect.getdoc(m_obj)
                        if isinstance(inspect.getattr_static(obj, m_name), property):
                            lines.append(f"- **property `{m_name}`**: {m_doc or ''}".rstrip())
                        else:
                            sig_str = _format_signature(m_obj)
                            entry = f"- **`{m_name}{sig_str}`**: {m_doc or ''}".rstrip()
                            lines.append(entry)
                lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def main() -> None:
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT.open("w", encoding="utf-8", newline="\n") as handle:
        handle.write(generate_api_docs())
    print(f"Generated {OUTPUT}")


if __name__ == "__main__":
    main()
