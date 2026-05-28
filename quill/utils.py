import os
import re
import subprocess
from pathlib import Path
from typing import Optional, Union


def _note_slug(stem: str) -> str:
    parts = stem.split("-", 3)
    if len(parts) >= 4:
        return "-".join(parts[3:])
    return stem


def slugify(text: str) -> str:
    text = text.strip().lower()
    text = text.replace("&", "and")
    text = re.sub(r'[^\w\s-]', '', text)
    text = re.sub(r'[-\s]+', '-', text)
    text = text.strip('-')
    return text


def find_note(notes_dir: Path, name: str) -> Optional[Union[Path, list[Path]]]:
    if not notes_dir.exists():
        return None
    md_files = sorted(notes_dir.glob("*.md"), reverse=True)
    matches = []
    exact = None
    for f in md_files:
        stem = f.stem
        note_slug = _note_slug(stem)
        if note_slug.lower() == name.lower() or stem.lower() == name.lower():
            exact = f
            break
        if note_slug.lower().startswith(name.lower()) or stem.lower().startswith(name.lower()):
            matches.append(f)
    if exact:
        return exact
    if len(matches) == 1:
        return matches[0]
    if len(matches) > 1:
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
