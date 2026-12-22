"""Filesystem and path manipulation utilities."""

from __future__ import annotations

import hashlib
import os
import re
import shutil
import tempfile
from collections.abc import Iterable, Iterator
from contextlib import contextmanager
from pathlib import Path

_UNSAFE_FILENAME_RE = re.compile(r'[<>:"/\\|?*\x00-\x1f]')
_WINDOWS_RESERVED_NAMES = frozenset(
    {
        "CON",
        "PRN",
        "AUX",
        "NUL",
        *(f"COM{i}" for i in range(1, 10)),
        *(f"LPT{i}" for i in range(1, 10)),
    }
)


def ensure_dir(path: str | Path) -> Path:
    """Create directory ``path`` and any missing parents idempotently, returning a ``Path``."""
    dir_path = Path(path)
    dir_path.mkdir(parents=True, exist_ok=True)
    return dir_path


def safe_join(base_dir: str | Path, *parts: str | Path) -> Path:
    """Join ``parts`` onto ``base_dir`` and ensure the resolved path stays inside ``base_dir``.

    Raises:
        ValueError: If any component attempts path traversal outside ``base_dir``.

    Example:
        >>> safe_join("/var/data", "uploads", "report.csv").name
        'report.csv'
    """
    base = Path(base_dir).resolve()
    candidate = base.joinpath(*parts).resolve()
    try:
        candidate.relative_to(base)
    except ValueError as exc:
        raise ValueError(f"Path traversal detected: {candidate} escapes {base}") from exc
    return candidate


def atomic_write_bytes(path: str | Path, data: bytes) -> Path:
    """Write ``data`` atomically via a same-directory temp file and ``os.replace``."""
    target = Path(path)
    ensure_dir(target.parent)
    fd, tmp_name = tempfile.mkstemp(prefix=f".{target.name}.", suffix=".tmp", dir=target.parent)
    tmp_path = Path(tmp_name)
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp_path, target)
    except BaseException:
        tmp_path.unlink(missing_ok=True)
        raise
    return target


def atomic_write_text(path: str | Path, text: str, *, encoding: str = "utf-8") -> Path:
    """Write ``text`` atomically to ``path`` using UTF-8 (or specified encoding)."""
    return atomic_write_bytes(path, text.encode(encoding))


def find_files(
    root: str | Path,
    *,
    pattern: str = "*",
    extensions: Iterable[str] | None = None,
    recursive: bool = True,
) -> list[Path]:
    """Find files under ``root`` matching ``pattern`` and optional ``extensions`` sorted by path.

    Args:
        root: Directory to search.
        pattern: Glob pattern (e.g. ``"*"``, ``"test_*.py"``).
        extensions: Optional case-insensitive extensions (with or without leading dot).
        recursive: Whether to search subdirectories recursively.
    """
    base = Path(root)
    if not base.exists():
        return []

    normalized_exts: set[str] | None = None
    if extensions is not None:
        normalized_exts = {
            ext.lower() if ext.startswith(".") else f".{ext.lower()}"
            for ext in extensions
        }

    iterator = base.rglob(pattern) if recursive else base.glob(pattern)
    matches = [
        p
        for p in iterator
        if p.is_file()
        and (normalized_exts is None or p.suffix.lower() in normalized_exts)
    ]
    return sorted(matches)


def sanitize_filename(
    filename: str,
    *,
    replacement: str = "_",
    max_length: int = 255,
) -> str:
    """Sanitize a filename by replacing unsafe characters and avoiding Windows reserved names.

    Raises:
        ValueError: If ``max_length <= 0``.
    """
    if max_length <= 0:
        raise ValueError("max_length must be positive")
    cleaned = _UNSAFE_FILENAME_RE.sub(replacement, filename).strip(" .")
    if not cleaned:
        cleaned = "untitled"

    stem, dot, ext = cleaned.partition(".")
    if stem.upper() in _WINDOWS_RESERVED_NAMES:
        stem = f"{stem}{replacement}file"
        cleaned = f"{stem}{dot}{ext}" if dot else stem

    if len(cleaned) > max_length:
        if dot and len(ext) < max_length - 1:
            keep = max_length - len(ext) - 1
            cleaned = f"{stem[:keep].rstrip(' .')}.{ext}"
        else:
            cleaned = cleaned[:max_length].rstrip(" .")
    return cleaned


def file_sha256(path: str | Path, *, chunk_size: int = 65_536) -> str:
    """Compute the hexadecimal SHA-256 digest of a file using streaming reads."""
    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive")
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        while block := handle.read(chunk_size):
            digest.update(block)
    return digest.hexdigest()


def read_text_lines(
    path: str | Path,
    *,
    strip_empty: bool = False,
    encoding: str = "utf-8",
) -> list[str]:
    """Read lines from ``path`` without trailing newlines, optionally dropping blank lines."""
    lines = Path(path).read_text(encoding=encoding).splitlines()
    if strip_empty:
        return [line for line in lines if line.strip()]
    return lines


def write_text_lines(
    path: str | Path,
    lines: Iterable[str],
    *,
    encoding: str = "utf-8",
) -> Path:
    """Atomically write ``lines`` separated by newlines (with trailing newline if non-empty)."""
    line_list = list(lines)
    content = "\n".join(line_list) + ("\n" if line_list else "")
    return atomic_write_text(path, content, encoding=encoding)


def dir_size_bytes(root: str | Path, *, follow_symlinks: bool = False) -> int:
    """Compute total byte size of all regular files recursively inside ``root``."""
    base = Path(root)
    if not base.exists():
        raise FileNotFoundError(f"Directory does not exist: {base}")
    total = 0
    for entry in base.rglob("*"):
        if (follow_symlinks or not entry.is_symlink()) and entry.is_file():
            total += entry.stat().st_size
    return total


def backup_file(path: str | Path, *, suffix: str = ".bak") -> Path:
    """Create a collision-safe backup copy of ``path`` preserving metadata.

    If ``<name><suffix>`` already exists, appends ``.1``, ``.2``, etc.

    Raises:
        FileNotFoundError: If ``path`` does not exist or is not a file.
        ValueError: If ``suffix`` is empty.
    """
    if not suffix:
        raise ValueError("suffix must not be empty")
    source = Path(path)
    if not source.is_file():
        raise FileNotFoundError(f"Source file not found: {source}")

    candidate = Path(f"{source}{suffix}")
    counter = 1
    while candidate.exists():
        candidate = Path(f"{source}{suffix}.{counter}")
        counter += 1
    shutil.copy2(source, candidate)
    return candidate


def ensure_parent_dir(file_path: str | Path) -> Path:
    """Create parent directories for ``file_path`` if missing and return ``Path(file_path)``."""
    target = Path(file_path)
    ensure_dir(target.parent)
    return target


@contextmanager
def temp_directory(*, prefix: str = "codevault-") -> Iterator[Path]:
    """Create a temporary directory as a ``Path`` and remove it on context exit."""
    with tempfile.TemporaryDirectory(prefix=prefix) as tmp:
        yield Path(tmp)


def remove_empty_dirs(root: str | Path, *, remove_root: bool = False) -> int:
    """Recursively remove empty subdirectories under ``root`` bottom-up, returning count."""
    base = Path(root)
    if not base.exists():
        return 0
    removed = 0
    for dirpath, _, _ in os.walk(base, topdown=False):
        current = Path(dirpath)
        if current == base and not remove_root:
            continue
        try:
            if not any(current.iterdir()):
                current.rmdir()
                removed += 1
        except OSError:
            continue
    return removed


def split_all_extensions(path: str | Path) -> tuple[str, str]:
    """Split filename stem and full compound extension (e.g. ``'a.tar.gz' -> ('a', '.tar.gz')``).

    Example:
        >>> split_all_extensions("backup/archive.tar.gz")
        ('archive', '.tar.gz')
    """
    name = Path(path).name
    suffixes = Path(name).suffixes
    if not suffixes:
        return name, ""
    ext = "".join(suffixes)
    stem = name[: -len(ext)]
    return stem, ext


def copy_file_atomic(
    src: str | Path,
    dst: str | Path,
    *,
    overwrite: bool = True,
) -> Path:
    """Atomically copy file ``src`` to ``dst`` via a temporary file in ``dst``'s directory.

    Raises:
        FileNotFoundError: If ``src`` does not exist or is not a file.
        FileExistsError: If ``dst`` exists and ``overwrite=False``.
    """
    source = Path(src)
    if not source.is_file():
        raise FileNotFoundError(f"Source file not found: {source}")
    target = Path(dst)
    if not overwrite and target.exists():
        raise FileExistsError(f"Destination already exists: {target}")

    ensure_dir(target.parent)
    fd, tmp_name = tempfile.mkstemp(prefix=f".{target.name}.", suffix=".tmp", dir=target.parent)
    os.close(fd)
    tmp_path = Path(tmp_name)
    try:
        shutil.copy2(source, tmp_path)
        os.replace(tmp_path, target)
    except BaseException:
        tmp_path.unlink(missing_ok=True)
        raise
    return target


def touch_file(path: str | Path, *, exist_ok: bool = True) -> Path:
    """Create parent directories if missing and touch ``path``, returning a ``Path``."""
    target = ensure_parent_dir(path)
    target.touch(exist_ok=exist_ok)
    return target


def list_subdirs(root: str | Path, *, recursive: bool = False) -> list[Path]:
    """Return sorted subdirectory paths under ``root`` (or ``[]`` if ``root`` is not a dir)."""
    base = Path(root)
    if not base.is_dir():
        return []
    iterator = base.rglob("*") if recursive else base.iterdir()
    return sorted(p for p in iterator if p.is_dir())


def is_subpath(child: str | Path, parent: str | Path) -> bool:
    """Return ``True`` if ``child`` resolves to ``parent`` or a descendant path inside it.

    Example:
        >>> is_subpath("/var/log/app/out.log", "/var/log")
        True
    """
    return Path(child).resolve().is_relative_to(Path(parent).resolve())


def is_empty_dir(path: str | Path) -> bool:
    """Return ``True`` if ``path`` is an existing directory containing no entries."""
    target = Path(path)
    return target.is_dir() and not any(target.iterdir())


def count_files(
    root: str | Path,
    *,
    pattern: str = "*",
    recursive: bool = True,
) -> int:
    """Count files under ``root`` matching ``pattern``."""
    return len(find_files(root, pattern=pattern, recursive=recursive))


def read_bytes_range(path: str | Path, start: int, length: int) -> bytes:
    """Read up to ``length`` bytes from ``path`` starting at byte offset ``start``.

    Raises:
        ValueError: If ``start < 0`` or ``length < 0``.
    """
    if start < 0 or length < 0:
        raise ValueError("start and length must be non-negative")
    with Path(path).open("rb") as handle:
        handle.seek(start)
        return handle.read(length)


def file_extension(path: str | Path, *, lowercase: bool = True) -> str:
    """Return the final file extension (including leading dot) for ``path``."""
    suffix = Path(path).suffix
    return suffix.lower() if lowercase else suffix


def is_hidden_path(path: str | Path) -> bool:
    """Return ``True`` if ``path``'s filename starts with a dot (excluding ``.`` and ``..``)."""
    name = Path(path).name
    return name.startswith(".") and name not in {".", ".."}


def file_stem(path: str | Path) -> str:
    """Return the final path component without its last suffix."""
    return Path(path).stem


def has_extension(path: str | Path, *extensions: str) -> bool:
    """Return ``True`` if ``path`` ends with any of ``extensions`` (case-insensitive)."""
    suffix = Path(path).suffix.lower()
    if not suffix:
        return False
    normalized = {ext.lower() if ext.startswith(".") else f".{ext.lower()}" for ext in extensions}
    return suffix in normalized


def parent_dir_name(path: str | Path) -> str:
    """Return the name of the immediate parent directory of ``path``."""
    return Path(path).parent.name


def is_symlink_path(path: str | Path) -> bool:
    """Return ``True`` if ``path`` exists as a symbolic link."""
    return Path(path).is_symlink()


def file_name_without_ext(path: str | Path) -> str:
    """Return the filename stem with all compound extensions removed."""
    return split_all_extensions(path)[0]


def path_depth(path: str | Path) -> int:
    """Return the number of components in ``path``."""
    return len(Path(path).parts)


def file_size_bytes(path: str | Path) -> int:
    """Return the size in bytes of file ``path``.

    Raises:
        FileNotFoundError: If ``path`` does not exist or is not a file.
    """
    target = Path(path)
    if not target.is_file():
        raise FileNotFoundError(f"File not found: {target}")
    return target.stat().st_size


def has_parent_dir(path: str | Path) -> bool:
    """Return ``True`` if ``path`` includes an explicit parent directory component."""
    return Path(path).parent != Path(".")


def is_existing_file(path: str | Path) -> bool:
    """Return ``True`` if ``path`` exists and is a regular file."""
    return Path(path).is_file()


def is_existing_dir(path: str | Path) -> bool:
    """Return ``True`` if ``path`` exists and is a directory."""
    return Path(path).is_dir()


def path_name(path: str | Path) -> str:
    """Return the final filename or directory component of ``path``."""
    return Path(path).name


def is_within_size_limit(path: str | Path, max_bytes: int) -> bool:
    """Return ``True`` if ``path`` is an existing file with size ``<= max_bytes``.

    Raises:
        ValueError: If ``max_bytes < 0``.
    """
    if max_bytes < 0:
        raise ValueError("max_bytes must be non-negative")
    target = Path(path)
    return target.is_file() and target.stat().st_size <= max_bytes


def is_relative_path(path: str | Path) -> bool:
    """Return ``True`` if ``path`` is a relative filesystem path."""
    return not Path(path).is_absolute()


def ensure_extension(path: str | Path, extension: str) -> Path:
    """Return ``Path(path)`` with ``extension`` appended if its suffix differs."""
    if not extension:
        return Path(path)
    ext = extension if extension.startswith(".") else f".{extension}"
    target = Path(path)
    if target.suffix.lower() == ext.lower():
        return target
    return Path(f"{target}{ext}")


def is_same_path(a: str | Path, b: str | Path) -> bool:
    """Return ``True`` if ``a`` and ``b`` resolve to the same filesystem path."""
    return Path(a).resolve() == Path(b).resolve()


def is_empty_file(path: str | Path) -> bool:
    """Return ``True`` if ``path`` exists as a regular file with 0 bytes."""
    target = Path(path)
    return target.is_file() and target.stat().st_size == 0


def change_extension(path: str | Path, new_extension: str) -> Path:
    """Return ``Path(path)`` with its final suffix replaced by ``new_extension``."""
    ext = (
        new_extension
        if not new_extension or new_extension.startswith(".")
        else f".{new_extension}"
    )
    return Path(path).with_suffix(ext)


def parent_path(path: str | Path) -> Path:
    """Return the parent directory ``Path`` of ``path``."""
    return Path(path).parent


def is_relative_subpath(path: str | Path, base: str | Path) -> bool:
    """Return True if the resolved *path* is located inside resolved *base*."""
    return Path(path).resolve().is_relative_to(Path(base).resolve())


def stem_name(path: str | Path) -> str:
    """Return the final path component without its last suffix."""
    return Path(path).stem


def has_any_suffix(path: str | Path) -> bool:
    """Return True if *path* has a non-empty file suffix."""
    return bool(Path(path).suffix)


def is_dotfile(path: str | Path) -> bool:
    """Return True if *path* has a filename starting with a dot (excluding ``.`` and ``..``)."""
    name = Path(path).name
    return name.startswith(".") and name not in {".", ".."}


def is_absolute_path(path: str | Path) -> bool:
    """Return True if *path* is an absolute filesystem path."""
    return Path(path).is_absolute()


def relative_to_safe(path: str | Path, base: str | Path) -> Path | None:
    """Return ``path`` relative to ``base``, or ``None`` if ``path`` is outside ``base``."""
    try:
        return Path(path).resolve().relative_to(Path(base).resolve())
    except ValueError:
        return None
