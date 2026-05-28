import tomllib
from dataclasses import dataclass
from pathlib import Path
from typing import Optional


@dataclass
class Config:
    notes_dir: Path
    editor: str = ""


def get_config_dir(notes_dir: Path) -> Path:
    return notes_dir / ".quill"


def get_config_path(notes_dir: Path) -> Path:
    return get_config_dir(notes_dir) / "config.toml"


def load_config(notes_dir: Optional[Path] = None) -> Config:
    if notes_dir is None:
        notes_dir = Path.cwd()
    notes_dir = notes_dir.expanduser().resolve()
    config_path = get_config_path(notes_dir)
    if config_path.exists():
        try:
            with open(config_path, "rb") as f:
                data = tomllib.load(f)
        except tomllib.TOMLDecodeError:
            return Config(notes_dir=notes_dir)
        return Config(
            notes_dir=Path(data.get("notes_dir", str(notes_dir))).expanduser().resolve(),
            editor=data.get("editor", ""),
        )
    return Config(notes_dir=notes_dir)


def init_config(notes_dir: Path) -> Path:
    notes_dir = notes_dir.expanduser().resolve()
    notes_dir.mkdir(parents=True, exist_ok=True)
    config_dir = get_config_dir(notes_dir)
    config_dir.mkdir(parents=True, exist_ok=True)
    config_path = get_config_path(notes_dir)
    if not config_path.exists():
        path_str = str(notes_dir.as_posix()).replace("\\", "\\\\").replace("\"", "\\\"")
        config_path.write_text(f'notes_dir = "{path_str}"\n')
    return config_path
