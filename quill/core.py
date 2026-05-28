import shutil
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Optional

from quill.utils import slugify, find_note


@dataclass
class Note:
    path: Path
    title: str
    date: date
    tags: list[str] = field(default_factory=list)
    body: str = ""


def parse_front_matter(content: str) -> tuple[dict, str]:
    meta = {}
    body = content
    if content.startswith("---"):
        parts = content.split("---", 2)
        if len(parts) >= 3:
            fm_text = parts[1].strip()
            body = parts[2].strip()
            for line in fm_text.split("\n"):
                line = line.strip()
                if not line or ":" not in line:
                    continue
                key, _, value = line.partition(":")
                key = key.strip()
                value = value.strip()
                if value.startswith("[") and value.endswith("]"):
                    inner = value[1:-1].strip()
                    if inner:
                        value = [v.strip().strip("'\"") for v in inner.split(",") if v.strip()]
                    else:
                        value = []
                meta[key] = value
    return meta, body


def render_front_matter(title: str, tags: list[str]) -> str:
    today = date.today().isoformat()
    tags_str = ", ".join(tags)
    return f"---\ntitle: {title}\ndate: {today}\ntags: [{tags_str}]\n---\n\n"


def create_note(notes_dir: Path, title: str, tags: Optional[list[str]] = None) -> Path:
    notes_dir = notes_dir.expanduser().resolve()
    notes_dir.mkdir(parents=True, exist_ok=True)
    tags = tags or []
    slug = slugify(title)
    today = date.today()
    filename = f"{today.isoformat()}-{slug}.md"
    filepath = notes_dir / filename
    if filepath.exists():
        counter = 2
        while filepath.exists():
            filepath = notes_dir / f"{today.isoformat()}-{slug}-{counter}.md"
            counter += 1
    content = render_front_matter(title, tags)
    filepath.write_text(content, encoding="utf-8")
    return filepath


def parse_note(filepath: Path) -> Optional[Note]:
    if not filepath.exists():
        return None
    content = filepath.read_text(encoding="utf-8")
    meta, body = parse_front_matter(content)
    title = meta.get("title", filepath.stem)
    note_date_str = meta.get("date", str(date.today()))
    try:
        note_date = date.fromisoformat(note_date_str)
    except ValueError:
        note_date = date.today()
    tags = meta.get("tags", [])
    if isinstance(tags, str):
        tags = [t.strip() for t in tags.split(",") if t.strip()]
    return Note(
        path=filepath,
        title=title,
        date=note_date,
        tags=tags,
        body=body,
    )


def list_notes(notes_dir: Path, tags: Optional[list[str]] = None) -> list[Note]:
    notes_dir = notes_dir.expanduser().resolve()
    if not notes_dir.exists():
        return []
    notes = []
    for f in sorted(notes_dir.glob("*.md"), reverse=True):
        note = parse_note(f)
        if note:
            if tags:
                if not all(t in note.tags for t in tags):
                    continue
            notes.append(note)
    return notes


def read_note(notes_dir: Path, name: str) -> Optional[Note]:
    notes_dir = notes_dir.expanduser().resolve()
    result = find_note(notes_dir, name)
    if isinstance(result, Path):
        return parse_note(result)
    return None


def delete_note(notes_dir: Path, name: str) -> bool:
    notes_dir = notes_dir.expanduser().resolve()
    result = find_note(notes_dir, name)
    if not isinstance(result, Path):
        return False
    trash_dir = notes_dir / ".trash"
    trash_dir.mkdir(parents=True, exist_ok=True)
    dest = trash_dir / result.name
    shutil.move(str(result), str(dest))
    return True


def get_all_tags(notes_dir: Path) -> dict[str, int]:
    tag_count: dict[str, int] = {}
    for note in list_notes(notes_dir):
        for tag in note.tags:
            tag_count[tag] = tag_count.get(tag, 0) + 1
    return tag_count
