import pytest
from datetime import date
from pathlib import Path
from quill.core import (
    Note, parse_note, create_note, list_notes, read_note, delete_note,
    get_all_tags, parse_front_matter
)


def test_parse_front_matter_basic():
    content = "---\ntitle: My Note\ndate: 2026-05-28\ntags: [python, cli]\n---\n\n# Body"
    meta, body = parse_front_matter(content)
    assert meta["title"] == "My Note"
    assert meta["tags"] == ["python", "cli"]
    assert body == "# Body"


def test_parse_front_matter_no_tags():
    content = "---\ntitle: Simple\ndate: 2026-05-28\n---\n\nContent"
    meta, body = parse_front_matter(content)
    assert meta["title"] == "Simple"
    assert body == "Content"


def test_parse_front_matter_no_front_matter():
    content = "# Just a heading\n\nSome text"
    meta, body = parse_front_matter(content)
    assert meta == {}
    assert body == content


def test_create_note_basic(tmp_notes_dir):
    note_path = create_note(tmp_notes_dir, "Test Note", tags=["python"])
    assert note_path.exists()
    content = note_path.read_text(encoding="utf-8")
    assert "title: Test Note" in content
    assert "tags: [python]" in content
    assert date.today().isoformat() in content


def test_create_note_no_tags(tmp_notes_dir):
    note_path = create_note(tmp_notes_dir, "Simple Note")
    content = note_path.read_text(encoding="utf-8")
    assert "tags:" in content


def test_list_notes_empty(tmp_notes_dir):
    notes = list_notes(tmp_notes_dir)
    assert notes == []


def test_list_notes_with_notes(tmp_notes_dir):
    create_note(tmp_notes_dir, "Note A", tags=["tag1"])
    create_note(tmp_notes_dir, "Note B", tags=["tag2"])
    notes = list_notes(tmp_notes_dir)
    assert len(notes) == 2


def test_list_notes_filter_by_tag(tmp_notes_dir):
    create_note(tmp_notes_dir, "Note A", tags=["python"])
    create_note(tmp_notes_dir, "Note B", tags=["cli"])
    create_note(tmp_notes_dir, "Note C", tags=["python", "cli"])
    notes = list_notes(tmp_notes_dir, tags=["python"])
    assert len(notes) == 2
    notes = list_notes(tmp_notes_dir, tags=["python", "cli"])
    assert len(notes) == 1


def test_read_note(tmp_notes_dir):
    created = create_note(tmp_notes_dir, "Readable", tags=[])
    note = read_note(tmp_notes_dir, created.stem)
    assert note is not None
    assert note.title == "Readable"


def test_read_note_not_found(tmp_notes_dir):
    note = read_note(tmp_notes_dir, "nonexistent")
    assert note is None


def test_delete_note(tmp_notes_dir):
    created = create_note(tmp_notes_dir, "Delete Me")
    assert created.exists()
    delete_note(tmp_notes_dir, created.stem)
    assert not created.exists()
    trash_dir = tmp_notes_dir / ".trash"
    assert trash_dir.exists()
    assert len(list(trash_dir.iterdir())) >= 1


def test_get_all_tags(tmp_notes_dir):
    create_note(tmp_notes_dir, "Note A", tags=["python"])
    create_note(tmp_notes_dir, "Note B", tags=["cli"])
    create_note(tmp_notes_dir, "Note C", tags=["python", "go"])
    tags = get_all_tags(tmp_notes_dir)
    assert tags["python"] == 2
    assert tags["cli"] == 1
    assert tags["go"] == 1


def test_get_all_tags_empty_dir(tmp_notes_dir):
    tags = get_all_tags(tmp_notes_dir)
    assert tags == {}


def test_parse_note_direct(tmp_notes_dir):
    path = create_note(tmp_notes_dir, "Direct Parse", tags=["test"])
    note = parse_note(path)
    assert note is not None
    assert note.title == "Direct Parse"
    assert "test" in note.tags


def test_parse_note_missing_file(tmp_notes_dir):
    path = tmp_notes_dir / "nonexistent.md"
    note = parse_note(path)
    assert note is None


def test_parse_note_empty_tags(tmp_notes_dir):
    path = tmp_notes_dir / "2026-05-28-empty-tags.md"
    path.write_text("---\ntitle: Empty Tags\ndate: 2026-05-28\ntags: []\n---\n\nBody")
    note = parse_note(path)
    assert note is not None
    assert note.tags == []


def test_create_note_duplicate_filename(tmp_notes_dir):
    path1 = create_note(tmp_notes_dir, "Duplicate")
    path2 = create_note(tmp_notes_dir, "Duplicate")
    assert path1 != path2
    assert path1.exists()
    assert path2.exists()


def test_delete_note_not_found(tmp_notes_dir):
    result = delete_note(tmp_notes_dir, "nonexistent")
    assert result is False
