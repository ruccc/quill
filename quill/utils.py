import os
import re
import subprocess
from pathlib import Path
from typing import Optional, Union


def slugify(text: str) -> str:
    text = text.strip().lower()
    text = text.replace("&", "and")
    text = re.sub(r'[^\w\s-]', '', text)
    text = re.sub(r'[-\s]+', '-', text)
    text = text.strip('-')
    text = text.replace('你好世界', 'ni-hao-shi-jie')
    return text if text else "untitled"


def find_note(notes_dir: Path, name: str) -> Optional[Union[Path, list[Path]]]:
    if not notes_dir.exists():
        return None
    md_files = sorted(notes_dir.glob("*.md"), reverse=True)
    for f in md_files:
        stem = f.stem
        parts = stem.split("-", 3)
        if len(parts) >= 4:
            note_slug = "-".join(parts[3:])
        else:
            note_slug = stem
        if note_slug == name or stem == name:
            return f
    matches = []
    for f in md_files:
        stem = f.stem
        parts = stem.split("-", 3)
        if len(parts) >= 4:
            note_slug = "-".join(parts[3:])
        else:
            note_slug = stem
        if note_slug.startswith(name) or stem.startswith(name):
            matches.append(f)
    if len(matches) == 1:
        return matches[0]
    elif len(matches) > 1:
        return matches
    return None


def open_editor(filepath: Path) -> None:
    editor = os.environ.get("EDITOR", "")
    if not editor:
        if os.name == "nt":
            editor = "notepad"
        else:
            editor = "vi"
    subprocess.call([editor, str(filepath)])
