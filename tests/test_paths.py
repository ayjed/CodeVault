from __future__ import annotations

from pathlib import Path

import pytest

from codevault.paths import (
    atomic_write_bytes,
    atomic_write_text,
    backup_file,
    change_extension,
    copy_file_atomic,
    count_files,
    dir_size_bytes,
    ensure_dir,
    ensure_extension,
    ensure_parent_dir,
    file_extension,
    file_name_without_ext,
    file_sha256,
    file_size_bytes,
    file_stem,
    find_files,
    has_any_suffix,
    has_extension,
    has_parent_dir,
    is_absolute_path,
    is_dotfile,
    is_empty_dir,
    is_empty_file,
    is_existing_dir,
    is_existing_file,
    is_hidden_path,
    is_relative_path,
    is_relative_subpath,
    is_same_path,
    is_subpath,
    is_symlink_path,
    is_within_size_limit,
    list_subdirs,
    parent_dir_name,
    parent_path,
    path_depth,
    path_name,
    read_bytes_range,
    read_text_lines,
    relative_to_safe,
    remove_empty_dirs,
    safe_join,
    sanitize_filename,
    split_all_extensions,
    stem_name,
    temp_directory,
    touch_file,
    write_text_lines,
)


def test_ensure_dir(tmp_path: Path) -> None:
    nested = ensure_dir(tmp_path / "a" / "b" / "c")
    assert nested.is_dir()
    assert ensure_dir(nested) == nested


def test_safe_join(tmp_path: Path) -> None:
    base = ensure_dir(tmp_path / "sandbox")
    joined = safe_join(base, "sub", "file.txt")
    assert joined == (base / "sub" / "file.txt").resolve()

    with pytest.raises(ValueError, match="traversal"):
        safe_join(base, "..", "outside.txt")


def test_atomic_writes_and_sha256(tmp_path: Path) -> None:
    target = tmp_path / "dir" / "hello.txt"
    atomic_write_text(target, "hello world")
    assert target.read_text(encoding="utf-8") == "hello world"

    bin_target = tmp_path / "data.bin"
    atomic_write_bytes(bin_target, b"\x00\x01\x02")
    assert bin_target.read_bytes() == b"\x00\x01\x02"
    assert len(file_sha256(bin_target, chunk_size=2)) == 64

    with pytest.raises(ValueError, match="positive"):
        file_sha256(bin_target, chunk_size=0)


def test_find_files(tmp_path: Path) -> None:
    ensure_dir(tmp_path / "sub")
    f1 = tmp_path / "a.py"
    f2 = tmp_path / "b.txt"
    f3 = tmp_path / "sub" / "c.PY"
    for f in (f1, f2, f3):
        f.write_text("x", encoding="utf-8")

    assert find_files(tmp_path, extensions=["py"]) == sorted([f1, f3])
    assert find_files(tmp_path, extensions=[".txt"], recursive=False) == [f2]
    assert find_files(tmp_path / "nonexistent") == []


def test_sanitize_filename() -> None:
    assert sanitize_filename('  report: <2026>?.txt  ') == "report_ _2026__.txt"
    assert sanitize_filename("CON.txt") == "CON_file.txt"
    assert sanitize_filename("aux") == "aux_file"
    assert sanitize_filename("...") == "untitled"
    assert len(sanitize_filename("a" * 50 + ".log", max_length=10)) == 10
    assert sanitize_filename("a" * 50 + ".log", max_length=10).endswith(".log")
    assert len(sanitize_filename("a" * 50, max_length=10)) == 10
    assert sanitize_filename("hi   world", max_length=5) == "hi"
    assert sanitize_filename("a   .txt", max_length=6) == "a.txt"
    assert sanitize_filename("    .txt", max_length=4) == "txt"
    with pytest.raises(ValueError, match="positive"):
        sanitize_filename("abc", max_length=0)


def test_text_lines_and_dir_size(tmp_path: Path) -> None:
    target = tmp_path / "notes" / "lines.txt"
    write_text_lines(target, ["alpha", "", "beta"])
    assert read_text_lines(target) == ["alpha", "", "beta"]
    assert read_text_lines(target, strip_empty=True) == ["alpha", "beta"]

    empty = tmp_path / "empty.txt"
    write_text_lines(empty, [])
    assert empty.read_text(encoding="utf-8") == ""

    assert dir_size_bytes(tmp_path) == target.stat().st_size
    with pytest.raises(FileNotFoundError):
        dir_size_bytes(tmp_path / "missing")


def test_backup_file(tmp_path: Path) -> None:
    src = tmp_path / "config.toml"
    src.write_text("v1", encoding="utf-8")

    b1 = backup_file(src)
    assert b1 == tmp_path / "config.toml.bak"
    assert b1.read_text(encoding="utf-8") == "v1"

    src.write_text("v2", encoding="utf-8")
    b2 = backup_file(src)
    assert b2 == tmp_path / "config.toml.bak.1"
    assert b2.read_text(encoding="utf-8") == "v2"

    with pytest.raises(FileNotFoundError):
        backup_file(tmp_path / "missing.txt")
    with pytest.raises(ValueError, match="suffix"):
        backup_file(src, suffix="")


def test_ensure_parent_dir_and_temp_directory(tmp_path: Path) -> None:
    target = ensure_parent_dir(tmp_path / "a" / "b" / "file.txt")
    assert target.parent.is_dir()
    assert target == tmp_path / "a" / "b" / "file.txt"

    with temp_directory() as tmp:
        assert tmp.is_dir()
        probe = tmp / "sample.txt"
        probe.write_text("ok", encoding="utf-8")
        assert probe.is_file()
    assert not tmp.exists()


def test_remove_empty_dirs_and_split_extensions(tmp_path: Path) -> None:
    assert remove_empty_dirs(tmp_path / "missing") == 0
    ensure_dir(tmp_path / "empty_a" / "nested")
    keep = ensure_dir(tmp_path / "keep")
    (keep / "data.txt").write_text("hi", encoding="utf-8")

    assert remove_empty_dirs(tmp_path) == 2
    assert not (tmp_path / "empty_a").exists()
    assert keep.is_dir()

    assert split_all_extensions("backup/archive.tar.gz") == ("archive", ".tar.gz")
    assert split_all_extensions("README") == ("README", "")
    assert split_all_extensions(".gitignore") == (".gitignore", "")


def test_copy_file_atomic_and_touch_file(tmp_path: Path) -> None:
    src = tmp_path / "src.txt"
    src.write_text("payload", encoding="utf-8")
    dst = tmp_path / "nested" / "dst.txt"
    assert copy_file_atomic(src, dst) == dst
    assert dst.read_text(encoding="utf-8") == "payload"

    with pytest.raises(FileExistsError):
        copy_file_atomic(src, dst, overwrite=False)
    with pytest.raises(FileNotFoundError):
        copy_file_atomic(tmp_path / "missing.txt", dst)

    touched = touch_file(tmp_path / "deep" / "dir" / ".keep")
    assert touched.is_file()
    touch_file(touched, exist_ok=True)
    with pytest.raises(FileExistsError):
        touch_file(touched, exist_ok=False)


def test_list_subdirs_and_is_subpath(tmp_path: Path) -> None:
    sub_a = ensure_dir(tmp_path / "b" / "nested")
    sub_b = ensure_dir(tmp_path / "a")
    touch_file(tmp_path / "file.txt")

    assert list_subdirs(tmp_path) == [sub_b, tmp_path / "b"]
    assert list_subdirs(tmp_path, recursive=True) == [sub_b, tmp_path / "b", sub_a]
    assert list_subdirs(tmp_path / "missing") == []

    assert is_subpath(sub_a, tmp_path)
    assert is_subpath(tmp_path, tmp_path)
    assert not is_subpath(tmp_path / ".." / "outside", tmp_path)


def test_is_empty_dir_and_count_files(tmp_path: Path) -> None:
    empty = ensure_dir(tmp_path / "empty")
    assert is_empty_dir(empty)
    assert not is_empty_dir(tmp_path / "missing")

    touch_file(tmp_path / "a.py")
    touch_file(tmp_path / "sub" / "b.py")
    assert not is_empty_dir(tmp_path)
    assert count_files(tmp_path) == 2
    assert count_files(tmp_path, recursive=False) == 1


def test_read_bytes_range(tmp_path: Path) -> None:
    target = tmp_path / "data.bin"
    target.write_bytes(b"0123456789")
    assert read_bytes_range(target, 2, 4) == b"2345"
    assert read_bytes_range(target, 8, 10) == b"89"
    with pytest.raises(ValueError, match="non-negative"):
        read_bytes_range(target, -1, 4)
    with pytest.raises(ValueError, match="non-negative"):
        read_bytes_range(target, 0, -1)


def test_file_extension() -> None:
    assert file_extension("archive/Report.PDF") == ".pdf"
    assert file_extension("archive/Report.PDF", lowercase=False) == ".PDF"
    assert file_extension("README") == ""


def test_is_hidden_path() -> None:
    assert is_hidden_path(".gitignore")
    assert is_hidden_path("/tmp/.env")
    assert not is_hidden_path("notes.txt")
    assert not is_hidden_path(".")
    assert not is_hidden_path("..")


def test_file_stem() -> None:
    assert file_stem("dir/archive.tar.gz") == "archive.tar"
    assert file_stem("README") == "README"


def test_has_extension() -> None:
    assert has_extension("Report.PDF", "pdf", ".txt")
    assert not has_extension("README", "md")
    assert not has_extension("data.csv", "json")


def test_parent_dir_name() -> None:
    assert parent_dir_name("a/b/c.txt") == "b"
    assert parent_dir_name("file.txt") == ""


def test_is_symlink_path(tmp_path: Path) -> None:
    target = touch_file(tmp_path / "real.txt")
    assert not is_symlink_path(target)
    assert not is_symlink_path(tmp_path / "missing")


def test_file_name_without_ext() -> None:
    assert file_name_without_ext("backup/archive.tar.gz") == "archive"
    assert file_name_without_ext("README") == "README"


def test_path_depth() -> None:
    assert path_depth("a/b/c.txt") == 3
    assert path_depth("file.txt") == 1


def test_file_size_bytes(tmp_path: Path) -> None:
    f = tmp_path / "sample.bin"
    f.write_bytes(b"12345")
    assert file_size_bytes(f) == 5
    with pytest.raises(FileNotFoundError):
        file_size_bytes(tmp_path / "missing.bin")


def test_has_parent_dir() -> None:
    assert has_parent_dir("dir/file.txt")
    assert not has_parent_dir("file.txt")


def test_is_existing_file_and_dir(tmp_path: Path) -> None:
    f = touch_file(tmp_path / "f.txt")
    assert is_existing_file(f)
    assert not is_existing_file(tmp_path)
    assert is_existing_dir(tmp_path)
    assert not is_existing_dir(f)


def test_path_name() -> None:
    assert path_name("a/b/report.csv") == "report.csv"
    assert path_name("") == ""


def test_is_within_size_limit(tmp_path: Path) -> None:
    f = tmp_path / "data.bin"
    f.write_bytes(b"12345")
    assert is_within_size_limit(f, 5)
    assert not is_within_size_limit(f, 4)
    assert not is_within_size_limit(tmp_path / "missing", 10)
    with pytest.raises(ValueError, match="non-negative"):
        is_within_size_limit(f, -1)


def test_is_relative_path(tmp_path: Path) -> None:
    assert is_relative_path("a/b/c.txt")
    assert not is_relative_path(tmp_path)


def test_ensure_extension() -> None:
    assert ensure_extension("README", "") == Path("README")
    assert ensure_extension("report.txt", "") == Path("report.txt")
    assert ensure_extension("report", "pdf") == Path("report.pdf")
    assert ensure_extension("report.PDF", ".pdf") == Path("report.PDF")


def test_is_same_path(tmp_path: Path) -> None:
    assert is_same_path(tmp_path / "a" / ".." / "b", tmp_path / "b")
    assert not is_same_path(tmp_path / "a", tmp_path / "b")


def test_is_empty_file(tmp_path: Path) -> None:
    empty = touch_file(tmp_path / "empty.txt")
    nonempty = tmp_path / "data.txt"
    nonempty.write_text("x", encoding="utf-8")
    assert is_empty_file(empty)
    assert not is_empty_file(nonempty)
    assert not is_empty_file(tmp_path / "missing.txt")


def test_change_extension() -> None:
    assert change_extension("report.txt", "md") == Path("report.md")
    assert change_extension("report.txt", "") == Path("report")


def test_parent_path() -> None:
    assert parent_path("a/b/c.txt") == Path("a/b")


def test_is_relative_subpath() -> None:
    assert is_relative_subpath("a/b/c.txt", "a/b") is True
    assert is_relative_subpath("a/c.txt", "a/b") is False
    assert is_relative_subpath("a/../outside.txt", "a") is False


def test_stem_name() -> None:
    assert stem_name("dir/archive.tar.gz") == "archive.tar"
    assert stem_name("report.pdf") == "report"


def test_has_any_suffix() -> None:
    assert has_any_suffix("file.txt") is True
    assert has_any_suffix("README") is False


def test_is_dotfile() -> None:
    assert is_dotfile(".env") is True
    assert is_dotfile("dir/.gitignore") is True
    assert is_dotfile("dir/file.txt") is False


def test_is_absolute_path() -> None:
    assert is_absolute_path("relative/path.txt") is False
    assert is_absolute_path(Path.cwd()) is True


def test_paths_subpath_and_dotfile_edge_cases() -> None:
    assert is_relative_subpath("a/b", "a/b") is True
    assert is_dotfile(".") is False
    assert is_dotfile("..") is False


def test_relative_to_safe(tmp_path: Path) -> None:
    sub = tmp_path / "a" / "b.txt"
    assert relative_to_safe(sub, tmp_path) == Path("a") / "b.txt"
    assert relative_to_safe(tmp_path.parent, tmp_path) is None
