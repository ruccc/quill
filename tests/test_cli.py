import pytest
from click.testing import CliRunner
from quill.cli import cli


@pytest.fixture
def runner():
    return CliRunner()


def test_version_command(runner):
    result = runner.invoke(cli, ["version"])
    assert result.exit_code == 0
    assert "0.1.0" in result.output


def test_init_command(runner, tmp_notes_dir):
    result = runner.invoke(cli, ["--dir", str(tmp_notes_dir), "init"])
    assert result.exit_code == 0
    assert "Initialized" in result.output


def test_new_command(runner, tmp_notes_dir):
    runner.invoke(cli, ["--dir", str(tmp_notes_dir), "init"])
    result = runner.invoke(cli, ["--dir", str(tmp_notes_dir), "new", "Hello World"])
    assert result.exit_code == 0


def test_list_command(runner, tmp_notes_dir):
    runner.invoke(cli, ["--dir", str(tmp_notes_dir), "init"])
    runner.invoke(cli, ["--dir", str(tmp_notes_dir), "new", "Note A"])
    runner.invoke(cli, ["--dir", str(tmp_notes_dir), "new", "Note B"])
    result = runner.invoke(cli, ["--dir", str(tmp_notes_dir), "list"])
    assert result.exit_code == 0
    assert "Note A" in result.output


def test_show_command(runner, tmp_notes_dir):
    runner.invoke(cli, ["--dir", str(tmp_notes_dir), "init"])
    runner.invoke(cli, ["--dir", str(tmp_notes_dir), "new", "Visible"])
    result = runner.invoke(cli, ["--dir", str(tmp_notes_dir), "show", "Visible"])
    assert result.exit_code == 0


def test_tags_command(runner, tmp_notes_dir):
    runner.invoke(cli, ["--dir", str(tmp_notes_dir), "init"])
    runner.invoke(cli, ["--dir", str(tmp_notes_dir), "new", "Tagged", "-t", "python,cli"])
    result = runner.invoke(cli, ["--dir", str(tmp_notes_dir), "tags"])
    assert result.exit_code == 0
    assert "python" in result.output


def test_rm_command(runner, tmp_notes_dir):
    runner.invoke(cli, ["--dir", str(tmp_notes_dir), "init"])
    runner.invoke(cli, ["--dir", str(tmp_notes_dir), "new", "Deletable"])
    result = runner.invoke(cli, ["--dir", str(tmp_notes_dir), "rm", "Deletable", "--force"])
    assert result.exit_code == 0


def test_export_command(runner, tmp_notes_dir):
    runner.invoke(cli, ["--dir", str(tmp_notes_dir), "init"])
    runner.invoke(cli, ["--dir", str(tmp_notes_dir), "new", "Exportable"])
    result = runner.invoke(cli, ["--dir", str(tmp_notes_dir), "export", "Exportable", "--format", "html"])
    assert result.exit_code == 0


def test_export_all_command(runner, tmp_notes_dir, tmp_path):
    runner.invoke(cli, ["--dir", str(tmp_notes_dir), "init"])
    runner.invoke(cli, ["--dir", str(tmp_notes_dir), "new", "Note1"])
    runner.invoke(cli, ["--dir", str(tmp_notes_dir), "new", "Note2"])
    out_dir = tmp_path / "export_out"
    result = runner.invoke(cli, ["--dir", str(tmp_notes_dir), "export", "--all", "--format", "html", "--output", str(out_dir)])
    assert result.exit_code == 0
    assert out_dir.exists()


def test_list_filter_by_tag(runner, tmp_notes_dir):
    runner.invoke(cli, ["--dir", str(tmp_notes_dir), "init"])
    runner.invoke(cli, ["--dir", str(tmp_notes_dir), "new", "Py Note", "-t", "python"])
    runner.invoke(cli, ["--dir", str(tmp_notes_dir), "new", "JS Note", "-t", "javascript"])
    result = runner.invoke(cli, ["--dir", str(tmp_notes_dir), "list", "-t", "python"])
    assert "Py Note" in result.output
    assert "JS Note" not in result.output
