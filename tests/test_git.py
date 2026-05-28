import pytest
from pathlib import Path
from quill.git import git_init, git_commit, git_log, has_uncommitted_changes


def test_git_init(tmp_notes_dir):
    result = git_init(tmp_notes_dir)
    assert result is True
    assert (tmp_notes_dir / ".git").exists()


def test_git_commit(tmp_notes_dir):
    git_init(tmp_notes_dir)
    note_file = tmp_notes_dir / "test.md"
    note_file.write_text("# test")
    result = git_commit(tmp_notes_dir, "initial commit")
    assert result is True


def test_has_uncommitted_changes_false(tmp_notes_dir):
    git_init(tmp_notes_dir)
    assert has_uncommitted_changes(tmp_notes_dir) is False


def test_has_uncommitted_changes_true(tmp_notes_dir):
    git_init(tmp_notes_dir)
    note_file = tmp_notes_dir / "test.md"
    note_file.write_text("# test")
    assert has_uncommitted_changes(tmp_notes_dir) is True


def test_git_log(tmp_notes_dir):
    git_init(tmp_notes_dir)
    note_file = tmp_notes_dir / "test.md"
    note_file.write_text("# test")
    git_commit(tmp_notes_dir, "first commit")
    log = git_log(tmp_notes_dir)
    assert "first commit" in log
