from pathlib import Path

import pytest

from diffman.sources import SourceReadError, read_source_path


def test_reads_absolute_file(tmp_path):
    source = tmp_path / "source.txt"
    source.write_text("hello\nworld", encoding="utf-8")

    result = read_source_path(str(source), 100)

    assert result.text == "hello\nworld"
    assert result.path == str(source)
    assert result.byte_count == 11


def test_rejects_relative_path():
    with pytest.raises(SourceReadError, match="absolute"):
        read_source_path("relative.txt", 100)


def test_rejects_directory(tmp_path):
    with pytest.raises(SourceReadError, match="regular file"):
        read_source_path(str(tmp_path), 100)


def test_rejects_oversized_file(tmp_path):
    source = tmp_path / "source.txt"
    source.write_text("abcdef", encoding="utf-8")

    with pytest.raises(SourceReadError, match="larger"):
        read_source_path(str(source), 3)


def test_invalid_utf8_uses_replacement_character(tmp_path):
    source = tmp_path / "source.bin"
    Path(source).write_bytes(b"a\xffb")

    result = read_source_path(str(source), 100)

    assert result.text == "a\ufffdb"
    assert result.replacement_characters == 1

