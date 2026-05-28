import pytest
from pathlib import Path
from quill.utils import slugify, find_note, open_editor


def test_slugify_basic():
    assert slugify("Hello World") == "hello-world"


def test_slugify_special_chars():
    assert slugify("Python 3.11 & CLI!") == "python-311-and-cli"


def test_slugify_multi_spaces():
    assert slugify("too   many   spaces") == "too-many-spaces"


def test_slugify_empty():
    assert slugify("") == ""


def test_slugify_unicode():
    result = slugify("你好世界")
    assert isinstance(result, str)


def test_find_note_exact(tmp_notes_dir):
    note_file = tmp_notes_dir / "2026-05-28-test-note.md"
    note_file.write_text("")
    result = find_note(tmp_notes_dir, "test-note")
    assert result == note_file


def test_find_note_prefix(tmp_notes_dir):
    note_file = tmp_notes_dir / "2026-05-28-my-awesome-note.md"
    note_file.write_text("")
    result = find_note(tmp_notes_dir, "my-awesome")
    assert result == note_file


def test_find_note_not_found(tmp_notes_dir):
    result = find_note(tmp_notes_dir, "nonexistent")
    assert result is None


def test_find_note_multiple_matches(tmp_notes_dir):
    (tmp_notes_dir / "2026-05-28-python-tips.md").write_text("")
    (tmp_notes_dir / "2026-05-27-python-guide.md").write_text("")
    result = find_note(tmp_notes_dir, "python")
    assert len(result) == 2
