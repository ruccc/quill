import pytest
from pathlib import Path
from quill.config import load_config, init_config, Config


def test_default_config_values(tmp_notes_dir):
    config = load_config(tmp_notes_dir)
    assert isinstance(config, Config)
    assert config.notes_dir == tmp_notes_dir.expanduser().resolve()


def test_init_config_creates_dir(tmp_notes_dir):
    cfg_path = tmp_notes_dir / ".quill" / "config.toml"
    assert not cfg_path.exists()
    init_config(tmp_notes_dir)
    assert cfg_path.exists()


def test_load_config_after_init(tmp_notes_dir):
    init_config(tmp_notes_dir)
    config = load_config(tmp_notes_dir)
    assert config.notes_dir == tmp_notes_dir.expanduser().resolve()
