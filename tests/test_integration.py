import pytest
from click.testing import CliRunner
from quill.cli import cli


@pytest.fixture
def runner():
    return CliRunner()


def test_full_workflow(runner, tmp_notes_dir):
    r = runner.invoke(cli, ["--dir", str(tmp_notes_dir), "init"])
    assert r.exit_code == 0

    r = runner.invoke(cli, ["--dir", str(tmp_notes_dir), "new", "Python Tips", "-t", "python"])
    assert r.exit_code == 0

    r = runner.invoke(cli, ["--dir", str(tmp_notes_dir), "new", "CLI Guide", "-t", "cli,python"])
    assert r.exit_code == 0

    r = runner.invoke(cli, ["--dir", str(tmp_notes_dir), "list"])
    assert r.exit_code == 0
    assert "Python Tips" in r.output
    assert "CLI Guide" in r.output

    r = runner.invoke(cli, ["--dir", str(tmp_notes_dir), "show", "python-tips"])
    assert r.exit_code == 0

    r = runner.invoke(cli, ["--dir", str(tmp_notes_dir), "show", "python-tips", "--raw"])
    assert r.exit_code == 0

    r = runner.invoke(cli, ["--dir", str(tmp_notes_dir), "tags"])
    assert r.exit_code == 0

    r = runner.invoke(cli, ["--dir", str(tmp_notes_dir), "export", "python-tips", "--format", "html"])
    assert r.exit_code == 0

    r = runner.invoke(cli, ["--dir", str(tmp_notes_dir), "rm", "python-tips", "--force"])
    assert r.exit_code == 0

    r = runner.invoke(cli, ["--dir", str(tmp_notes_dir), "list"])
    assert "Python Tips" not in r.output


def test_git_workflow(runner, tmp_notes_dir):
    r = runner.invoke(cli, ["--dir", str(tmp_notes_dir), "init", "--git"])
    assert r.exit_code == 0

    r = runner.invoke(cli, ["--dir", str(tmp_notes_dir), "new", "Git Tracked"])
    assert r.exit_code == 0

    r = runner.invoke(cli, ["--dir", str(tmp_notes_dir), "commit", "-m", "add note"])
    assert r.exit_code == 0

    r = runner.invoke(cli, ["--dir", str(tmp_notes_dir), "log", "--oneline"])
    assert r.exit_code == 0


def test_tag_filtering_workflow(runner, tmp_notes_dir):
    runner.invoke(cli, ["--dir", str(tmp_notes_dir), "init"])
    runner.invoke(cli, ["--dir", str(tmp_notes_dir), "new", "Alpha", "-t", "python"])
    runner.invoke(cli, ["--dir", str(tmp_notes_dir), "new", "Beta", "-t", "rust"])
    runner.invoke(cli, ["--dir", str(tmp_notes_dir), "new", "Gamma", "-t", "python,rust"])

    r = runner.invoke(cli, ["--dir", str(tmp_notes_dir), "list", "-t", "python"])
    assert "Alpha" in r.output
    assert "Gamma" in r.output
    assert "Beta" not in r.output

    r = runner.invoke(cli, ["--dir", str(tmp_notes_dir), "list", "-t", "python,rust"])
    assert "Gamma" in r.output
    assert "Alpha" not in r.output
    assert "Beta" not in r.output
