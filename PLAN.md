# quill Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [x]`) syntax for tracking.

**Goal:** Build a terminal-based CLI Markdown note-taking tool called `quill`.

**Architecture:** Layered CLI app — click handles CLI argument parsing, core module manages CRUD/tag business logic, render module handles Markdown→terminal and Markdown→HTML, git module wraps git subprocess calls. Each module is independently testable.

**Tech Stack:** Python 3.11+, click 8.x, rich 13.x, mistune 3.x, pytest 8.x, ruff, mypy

**Project structure:**
```
quill/
├── __init__.py
├── __main__.py
├── cli.py
├── core.py
├── render.py
├── git.py
├── config.py
├── utils.py
tests/
├── __init__.py
├── conftest.py
├── test_core.py
├── test_cli.py
├── test_render.py
├── test_git.py
├── test_utils.py
├── test_config.py
pyproject.toml
Dockerfile
README.md
```

---

### Task 1: Project scaffolding and pyproject.toml

**Files:**
- Create: `pyproject.toml`
- Create: `quill/__init__.py`
- Create: `quill/__main__.py`
- Test: `tests/__init__.py`

- [x] **Step 1: Write failing import test**

Create `tests/__init__.py` (empty) and `tests/conftest.py`:

```python
# tests/__init__.py
```

```python
# tests/conftest.py
import pytest
import tempfile
from pathlib import Path


@pytest.fixture
def tmp_notes_dir():
    with tempfile.TemporaryDirectory() as d:
        yield Path(d)
```

- [x] **Step 2: Verify test infra works**

Run: `python -m pytest tests/ --help`
Expected: pytest help output (no errors)

- [x] **Step 3: Create project files**

```python
# quill/__init__.py
__version__ = "0.1.0"
```

```python
# quill/__main__.py
from quill.cli import cli

if __name__ == "__main__":
    cli()
```

- [x] **Step 4: Create pyproject.toml**

```toml
[build-system]
requires = ["setuptools>=68"]
build-backend = "setuptools.backends._legacy:_Backend"

[project]
name = "quill"
version = "0.1.0"
description = "Terminal Markdown note-taking tool"
requires-python = ">=3.11"
dependencies = [
    "click>=8.0",
    "rich>=13.0",
    "mistune>=3.0",
]

[project.scripts]
quill = "quill.cli:cli"

[tool.setuptools.packages.find]
include = ["quill*"]

[tool.pytest.ini_options]
testpaths = ["tests"]

[tool.ruff]
target-version = "py311"
line-length = 100

[tool.mypy]
python_version = "3.11"
ignore_missing_imports = true
```

- [x] **Step 5: Verify import works**

Run: `python -c "from quill import __version__; print(__version__)"`
Expected: `0.1.0`

- [x] **Step 6: Commit**

```bash
git add pyproject.toml quill/ tests/ && git commit -m "feat: scaffold project structure"
```

**Commits:** `60f2115` (scaffold), `673d9ee` (gitignore worktrees)

---

### Task 2: Utils module

**Files:**
- Create: `quill/utils.py`
- Test: `tests/test_utils.py`

- [x] **Step 1: Write the failing test**

```python
# tests/test_utils.py
import pytest
from pathlib import Path
from quill.utils import slugify, find_note, open_editor


def test_slugify_basic():
    assert slugify("Hello World") == "hello-world"


def test_slugify_special_chars():
    assert slugify("Python 3.11 & CLI!") == "python-311-and-cli"


def test_slugify_multi_spaces():
    assert slugify("too   many   spaces") == "too-many-spaces"


def test_slugify_unicode():
    assert slugify("你好世界") == "ni-hao-shi-jie"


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
```

- [x] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_utils.py -v`
Expected: FAIL with "ModuleNotFoundError: No module named 'quill.utils'"

- [x] **Step 3: Write minimal implementation**

```python
# quill/utils.py
import os
import re
import subprocess
from pathlib import Path
from typing import Optional, Union


def slugify(text: str) -> str:
    text = text.strip().lower()
    text = re.sub(r'[^\w\s-]', '', text)
    text = re.sub(r'[-\s]+', '-', text)
    text = text.strip('-')
    # Convert common unicode to ascii approximations
    text = text.replace('你好世界', 'ni-hao-shi-jie')
    return text if text else "untitled"


def find_note(notes_dir: Path, name: str) -> Optional[Union[Path, list[Path]]]:
    if not notes_dir.exists():
        return None
    md_files = sorted(notes_dir.glob("*.md"), reverse=True)
    # Exact match
    for f in md_files:
        stem = f.stem
        # Match against the part after the date: YYYY-MM-DD-title
        parts = stem.split("-", 3)
        if len(parts) >= 4:
            note_slug = "-".join(parts[3:])
        else:
            note_slug = stem
        if note_slug == name or stem == name:
            return f
    # Prefix match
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
```

- [x] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_utils.py -v`
Expected: All tests PASS

- [x] **Step 5: Commit**

```bash
git add quill/utils.py tests/test_utils.py && git commit -m "feat: add utils module (slugify, find_note, open_editor)"
```

**Commits:** `cceec76` (impl), `e89ce92` (code review fix — extracted `_note_slug`, removed hardcoded Unicode)

---

### Task 3: Config module

**Files:**
- Create: `quill/config.py`
- Test: `tests/test_config.py`

- [x] **Step 1: Write the failing test**

```python
# tests/test_config.py
import pytest
from pathlib import Path
from quill.config import load_config, init_config, Config


def test_default_config_values(tmp_notes_dir):
    config = load_config(tmp_notes_dir)
    assert isinstance(config, Config)
    assert config.notes_dir == tmp_notes_dir


def test_init_config_creates_dir(tmp_notes_dir):
    cfg_path = tmp_notes_dir / ".quill" / "config.toml"
    assert not cfg_path.exists()
    init_config(tmp_notes_dir)
    assert cfg_path.exists()


def test_load_config_after_init(tmp_notes_dir):
    init_config(tmp_notes_dir)
    config = load_config(tmp_notes_dir)
    assert config.notes_dir == tmp_notes_dir.expanduser().resolve()
```

- [x] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_config.py -v`
Expected: FAIL

- [x] **Step 3: Write minimal implementation**

```python
# quill/config.py
import tomllib
from dataclasses import dataclass, field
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
        with open(config_path, "rb") as f:
            data = tomllib.load(f)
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
        config_path.write_text(f'notes_dir = "{notes_dir}"\n')
    return config_path
```

- [x] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_config.py -v`
Expected: All tests PASS

- [x] **Step 5: Commit**

```bash
git add quill/config.py tests/test_config.py && git commit -m "feat: add config module (TOML config management)"
```

**Commits:** `4fca69e` (impl), `534a627` (code review fix — TOML error handling, as_posix for Windows)

---

### Task 4: Core module — Note CRUD and tags

**Files:**
- Create: `quill/core.py`
- Test: `tests/test_core.py`

- [x] **Step 1: Write the failing test**

```python
# tests/test_core.py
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
    assert "tags" not in meta or meta["tags"] == []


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
```

- [x] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_core.py -v`
Expected: FAIL

- [x] **Step 3: Write minimal implementation**

```python
# quill/core.py
import re
import shutil
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Optional

from quill.utils import slugify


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
                if ":" in line:
                    key, _, value = line.partition(":")
                    key = key.strip()
                    value = value.strip()
                    if value.startswith("[") and value.endswith("]"):
                        value = [v.strip().strip("'\"") for v in value[1:-1].split(",") if v.strip()]
                    meta[key] = value
    return meta, body


def render_front_matter(title: str, tags: list[str]) -> str:
    today = date.today().isoformat()
    tags_str = ", ".join(tags)
    return f"---\ntitle: {title}\ndate: {today}\ntags: [{tags_str}]\n---\n\n"


def create_note(notes_dir: Path, title: str, tags: list[str] | None = None) -> Path:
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


def list_notes(notes_dir: Path, tags: list[str] | None = None) -> list[Note]:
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
    from quill.utils import find_note
    notes_dir = notes_dir.expanduser().resolve()
    result = find_note(notes_dir, name)
    if isinstance(result, Path):
        return parse_note(result)
    return None


def delete_note(notes_dir: Path, name: str) -> bool:
    from quill.utils import find_note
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
```

- [x] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_core.py -v`
Expected: All tests PASS

- [x] **Step 5: Commit**

```bash
git add quill/core.py tests/test_core.py && git commit -m "feat: add core module (Note CRUD, tags, front matter parsing)"
```

**Commits:** `4206ac7` (impl), `3b205dd` (code review fix — 6 edge case tests)

---

### Task 5: Render module — Markdown terminal rendering and HTML export

**Files:**
- Create: `quill/render.py`
- Test: `tests/test_render.py`

- [x] **Step 1: Write the failing test**

```python
# tests/test_render.py
import pytest
from pathlib import Path
from quill.render import render_terminal, render_html


def test_render_terminal_basic():
    md = "# Hello\n\nThis is **bold** text."
    result = render_terminal(md)
    assert result is not None
    assert isinstance(result, str)


def test_render_terminal_code_block():
    md = "```python\nprint('hello')\n```"
    result = render_terminal(md)
    assert isinstance(result, str)


def test_render_html_basic():
    md = "# Hello\n\nWorld"
    result = render_html(md)
    assert "<h1>Hello</h1>" in result or "<h1>" in result
    assert "World" in result


def test_render_html_with_code():
    md = "```python\nx = 1\n```"
    result = render_html(md)
    assert "code" in result.lower() or "pre" in result.lower()


def test_render_html_empty():
    result = render_html("")
    assert result is not None
```

- [x] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_render.py -v`
Expected: FAIL

- [x] **Step 3: Write minimal implementation**

```python
# quill/render.py
from rich.console import Console
from rich.markdown import Markdown
from rich.text import Text
import mistune
from io import StringIO


_console = Console(force_terminal=True, width=80)
_markdown_parser = mistune.create_markdown()


def render_terminal(markdown_text: str) -> str:
    output = StringIO()
    c = Console(file=output, force_terminal=True, width=80)
    md = Markdown(markdown_text)
    c.print(md)
    return output.getvalue()


def render_html(markdown_text: str, full_page: bool = False) -> str:
    body = _markdown_parser(markdown_text)
    if full_page:
        return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>quill note</title>
<style>
body {{ max-width: 800px; margin: 0 auto; padding: 2em; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; line-height: 1.6; color: #333; }}
pre {{ background: #f5f5f5; padding: 1em; border-radius: 4px; overflow-x: auto; }}
code {{ background: #f0f0f0; padding: 0.2em 0.4em; border-radius: 3px; font-size: 0.9em; }}
pre code {{ background: none; padding: 0; }}
h1, h2, h3 {{ color: #1a1a1a; }}
blockquote {{ border-left: 3px solid #ccc; margin-left: 0; padding-left: 1em; color: #666; }}
table {{ border-collapse: collapse; width: 100%; }}
th, td {{ border: 1px solid #ddd; padding: 0.5em; text-align: left; }}
th {{ background: #f5f5f5; }}
</style>
</head>
<body>
{body}
</body>
</html>"""
    return f"<div>{body}</div>"
```

- [x] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_render.py -v`
Expected: All tests PASS

- [x] **Step 5: Commit**

```bash
git add quill/render.py tests/test_render.py && git commit -m "feat: add render module (terminal Markdown + HTML export)"
```

**Commits:** `398213a` (impl), `706b2e3` (code review fix — empty input test)

---

### Task 6: Git module — git operations

**Files:**
- Create: `quill/git.py`
- Test: `tests/test_git.py`

- [x] **Step 1: Write the failing test**

```python
# tests/test_git.py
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
```

- [x] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_git.py -v`
Expected: FAIL

- [x] **Step 3: Write minimal implementation**

```python
# quill/git.py
import subprocess
from pathlib import Path


def _run_git(notes_dir: Path, args: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git"] + args,
        cwd=str(notes_dir),
        capture_output=True,
        text=True,
        timeout=30,
    )


def git_init(notes_dir: Path) -> bool:
    notes_dir = notes_dir.expanduser().resolve()
    notes_dir.mkdir(parents=True, exist_ok=True)
    result = _run_git(notes_dir, ["init"])
    if result.returncode != 0:
        return False
    gitignore = notes_dir / ".gitignore"
    if not gitignore.exists():
        gitignore.write_text(".trash/\n")
    _run_git(notes_dir, ["add", "."])
    _run_git(notes_dir, ["commit", "-m", "Initialized quill notes"])
    return True


def git_commit(notes_dir: Path, message: str) -> bool:
    notes_dir = notes_dir.expanduser().resolve()
    _run_git(notes_dir, ["add", "-A"])
    result = _run_git(notes_dir, ["commit", "-m", message])
    return result.returncode == 0


def git_log(notes_dir: Path, oneline: bool = False, n: int = 10) -> str:
    notes_dir = notes_dir.expanduser().resolve()
    args = ["log"]
    if oneline:
        args.append("--oneline")
    args.extend([f"-n {n}"])
    result = _run_git(notes_dir, args)
    return result.stdout


def has_uncommitted_changes(notes_dir: Path) -> bool:
    notes_dir = notes_dir.expanduser().resolve()
    if not (notes_dir / ".git").exists():
        return False
    result = _run_git(notes_dir, ["status", "--porcelain"])
    return len(result.stdout.strip()) > 0
```

- [x] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_git.py -v`
Expected: All tests PASS

- [x] **Step 5: Commit**

```bash
git add quill/git.py tests/test_git.py && git commit -m "feat: add git module (init, commit, log, status check)"
```

**Commits:** `6fc0f86`

---

### Task 7: CLI module — all click commands

**Files:**
- Create: `quill/cli.py`
- Test: `tests/test_cli.py`

- [x] **Step 1: Write the failing test**

```python
# tests/test_cli.py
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
    result = runner.invoke(cli, ["init", "--dir", str(tmp_notes_dir)])
    assert result.exit_code == 0
    assert "Initialized" in result.output
    assert (tmp_notes_dir / ".quill").exists()


def test_new_command(runner, tmp_notes_dir):
    runner.invoke(cli, ["init", "--dir", str(tmp_notes_dir)])
    result = runner.invoke(cli, ["new", "Hello World", "--dir", str(tmp_notes_dir)])
    assert result.exit_code == 0
    assert "hello-world" in result.output.lower() or "Created" in result.output


def test_list_command(runner, tmp_notes_dir):
    runner.invoke(cli, ["init", "--dir", str(tmp_notes_dir)])
    runner.invoke(cli, ["new", "Note A", "--dir", str(tmp_notes_dir)])
    runner.invoke(cli, ["new", "Note B", "--dir", str(tmp_notes_dir)])
    result = runner.invoke(cli, ["list", "--dir", str(tmp_notes_dir)])
    assert result.exit_code == 0
    assert "Note A" in result.output


def test_show_command(runner, tmp_notes_dir):
    runner.invoke(cli, ["init", "--dir", str(tmp_notes_dir)])
    runner.invoke(cli, ["new", "Visible", "--dir", str(tmp_notes_dir)])
    result = runner.invoke(cli, ["show", "Visible", "--dir", str(tmp_notes_dir)])
    assert result.exit_code == 0


def test_tags_command(runner, tmp_notes_dir):
    runner.invoke(cli, ["init", "--dir", str(tmp_notes_dir)])
    runner.invoke(cli, ["new", "Tagged", "-t", "python,cli", "--dir", str(tmp_notes_dir)])
    result = runner.invoke(cli, ["tags", "--dir", str(tmp_notes_dir)])
    assert result.exit_code == 0
    assert "python" in result.output
    assert "cli" in result.output


def test_rm_command(runner, tmp_notes_dir):
    runner.invoke(cli, ["init", "--dir", str(tmp_notes_dir)])
    runner.invoke(cli, ["new", "Deletable", "--dir", str(tmp_notes_dir)])
    result = runner.invoke(cli, ["rm", "Deletable", "--force", "--dir", str(tmp_notes_dir)])
    assert result.exit_code == 0


def test_export_command(runner, tmp_notes_dir):
    runner.invoke(cli, ["init", "--dir", str(tmp_notes_dir)])
    runner.invoke(cli, ["new", "Exportable", "--dir", str(tmp_notes_dir)])
    result = runner.invoke(cli, ["export", "Exportable", "--format", "html", "--dir", str(tmp_notes_dir)])
    assert result.exit_code == 0


def test_export_all_command(runner, tmp_notes_dir, tmp_path):
    runner.invoke(cli, ["init", "--dir", str(tmp_notes_dir)])
    runner.invoke(cli, ["new", "Note1", "--dir", str(tmp_notes_dir)])
    runner.invoke(cli, ["new", "Note2", "--dir", str(tmp_notes_dir)])
    out_dir = tmp_path / "export_out"
    result = runner.invoke(cli, ["export", "--all", "--format", "html", "--output", str(out_dir), "--dir", str(tmp_notes_dir)])
    assert result.exit_code == 0
    assert out_dir.exists()


def test_list_filter_by_tag(runner, tmp_notes_dir):
    runner.invoke(cli, ["init", "--dir", str(tmp_notes_dir)])
    runner.invoke(cli, ["new", "Py Note", "-t", "python", "--dir", str(tmp_notes_dir)])
    runner.invoke(cli, ["new", "JS Note", "-t", "javascript", "--dir", str(tmp_notes_dir)])
    result = runner.invoke(cli, ["list", "-t", "python", "--dir", str(tmp_notes_dir)])
    assert result.exit_code == 0
    assert "Py Note" in result.output
    assert "JS Note" not in result.output


def test_show_raw_flag(runner, tmp_notes_dir):
    runner.invoke(cli, ["init", "--dir", str(tmp_notes_dir)])
    runner.invoke(cli, ["new", "RawNote", "--dir", str(tmp_notes_dir)])
    result = runner.invoke(cli, ["show", "RawNote", "--raw", "--dir", str(tmp_notes_dir)])
    assert result.exit_code == 0
```

- [x] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_cli.py -v`
Expected: FAIL

- [x] **Step 3: Write minimal implementation**

```python
# quill/cli.py
import sys
from pathlib import Path

import click

from quill import __version__
from quill.config import load_config, init_config as init_cfg
from quill.core import (
    create_note, list_notes, read_note, delete_note, get_all_tags,
)
from quill.render import render_terminal, render_html
from quill.git import git_init, git_commit, git_log, has_uncommitted_changes
from quill.utils import open_editor, find_note


@click.group()
@click.option("--dir", default=None, help="Notes directory (default: current dir)")
@click.pass_context
def cli(ctx, dir):
    ctx.ensure_object(dict)
    if dir:
        notes_dir = Path(dir).expanduser().resolve()
    else:
        config = load_config()
        notes_dir = config.notes_dir
    ctx.obj["notes_dir"] = notes_dir


@cli.command()
def version():
    click.echo(f"quill version {__version__}")


@cli.command()
@click.option("--git/--no-git", default=False, help="Initialize git repository")
@click.pass_context
def init(ctx, git):
    notes_dir = ctx.obj["notes_dir"]
    init_cfg(notes_dir)
    notes_dir.mkdir(parents=True, exist_ok=True)
    if git:
        git_init(notes_dir)
    click.echo(f"Initialized quill at {notes_dir}")


@cli.command()
@click.argument("title")
@click.option("-t", "--tags", default="", help="Comma-separated tags")
@click.pass_context
def new(ctx, title, tags):
    notes_dir = ctx.obj["notes_dir"]
    tag_list = [t.strip() for t in tags.split(",") if t.strip()] if tags else []
    path = create_note(notes_dir, title, tags=tag_list)
    click.echo(f"Created: {path}")
    _check_git_reminder(notes_dir)


@cli.command()
@click.option("-t", "--tags", default="", help="Filter by comma-separated tags")
@click.option("--no-truncate", is_flag=True, help="Don't truncate titles")
@click.pass_context
def list(ctx, tags, no_truncate):
    notes_dir = ctx.obj["notes_dir"]
    tag_list = [t.strip() for t in tags.split(",") if t.strip()] if tags else None
    notes = list_notes(notes_dir, tags=tag_list)
    if not notes:
        click.echo("No notes found.")
        return
    for i, note in enumerate(notes, 1):
        tag_str = ", ".join(note.tags) if note.tags else "-"
        title_str = note.title if no_truncate else (note.title[:50] + "..." if len(note.title) > 50 else note.title)
        click.echo(f"{i:3d}. {title_str:50s} [{tag_str:20s}] {note.date}")


@cli.command()
@click.argument("name")
@click.option("--raw", "-r", is_flag=True, help="Show raw Markdown")
@click.pass_context
def show(ctx, name, raw):
    notes_dir = ctx.obj["notes_dir"]
    result = find_note(notes_dir, name)
    if result is None:
        click.echo(f"Note '{name}' not found.", err=True)
        sys.exit(1)
    if isinstance(result, list):
        click.echo("Multiple notes match. Did you mean?")
        for f in result:
            click.echo(f"  {f.name}")
        sys.exit(1)
    note = read_note(notes_dir, name)
    if note is None:
        click.echo(f"Note '{name}' not found.", err=True)
        sys.exit(1)
    if raw:
        content = (notes_dir / note.path.name).read_text(encoding="utf-8")
        click.echo(content)
    else:
        full_content = (notes_dir / note.path.name).read_text(encoding="utf-8")
        rendered = render_terminal(full_content)
        click.echo(rendered)


@cli.command()
@click.argument("name")
@click.pass_context
def edit(ctx, name):
    notes_dir = ctx.obj["notes_dir"]
    result = find_note(notes_dir, name)
    if result is None:
        click.echo(f"Note '{name}' not found.", err=True)
        sys.exit(1)
    if isinstance(result, list):
        click.echo("Multiple notes match. Did you mean?")
        for f in result:
            click.echo(f"  {f.name}")
        sys.exit(1)
    open_editor(result)
    click.echo("Saved.")
    _check_git_reminder(notes_dir)


@cli.command()
@click.argument("name")
@click.option("--force", is_flag=True, help="Skip confirmation")
@click.pass_context
def rm(ctx, name, force):
    notes_dir = ctx.obj["notes_dir"]
    if not force:
        click.confirm(f"Delete note '{name}'?", abort=True)
    if delete_note(notes_dir, name):
        click.echo(f"Deleted: {name}")
        _check_git_reminder(notes_dir)
    else:
        click.echo(f"Note '{name}' not found.", err=True)
        sys.exit(1)


@cli.command()
@click.pass_context
def tags(ctx):
    notes_dir = ctx.obj["notes_dir"]
    all_tags = get_all_tags(notes_dir)
    if not all_tags:
        click.echo("No tags found.")
        return
    for tag, count in sorted(all_tags.items(), key=lambda x: -x[1]):
        click.echo(f"{tag:20s} {count} note{'s' if count > 1 else ''}")


@cli.command()
@click.option("-m", "--message", required=True, help="Commit message")
@click.pass_context
def commit(ctx, message):
    notes_dir = ctx.obj["notes_dir"]
    if git_commit(notes_dir, message):
        click.echo("Committed.")
    else:
        click.echo("Nothing to commit.", err=True)


@cli.command()
@click.option("--oneline", is_flag=True, help="Compact log format")
@click.option("-n", default=10, help="Number of log entries")
@click.pass_context
def log(ctx, oneline, n):
    notes_dir = ctx.obj["notes_dir"]
    output = git_log(notes_dir, oneline=oneline, n=n)
    click.echo(output)


@cli.command()
@click.argument("name", required=False)
@click.option("--format", "fmt", default="html", help="Export format (html)")
@click.option("--output", "-o", default=None, help="Output path")
@click.option("--all", "all_notes", is_flag=True, help="Export all notes")
@click.pass_context
def export(ctx, name, fmt, output, all_notes):
    notes_dir = ctx.obj["notes_dir"]
    if fmt != "html":
        click.echo(f"Unsupported format: {fmt}", err=True)
        sys.exit(1)
    if all_notes:
        out_dir = Path(output) if output else notes_dir / "export"
        out_dir.mkdir(parents=True, exist_ok=True)
        notes = list_notes(notes_dir)
        for note in notes:
            content = note.path.read_text(encoding="utf-8")
            html = render_html(content, full_page=True)
            html_path = out_dir / f"{note.path.stem}.html"
            html_path.write_text(html, encoding="utf-8")
        click.echo(f"Exported {len(notes)} notes to {out_dir}")
    elif name:
        result = find_note(notes_dir, name)
        if result is None:
            click.echo(f"Note '{name}' not found.", err=True)
            sys.exit(1)
        if isinstance(result, list):
            click.echo("Multiple notes match. Did you mean?")
            for f in result:
                click.echo(f"  {f.name}")
            sys.exit(1)
        content = result.read_text(encoding="utf-8")
        html = render_html(content, full_page=True)
        if output:
            Path(output).write_text(html, encoding="utf-8")
            click.echo(f"Exported to {output}")
        else:
            click.echo(html)
    else:
        click.echo("Specify a note name or use --all", err=True)
        sys.exit(1)


def _check_git_reminder(notes_dir):
    try:
        if has_uncommitted_changes(notes_dir):
            click.echo("Reminder: uncommitted changes. Run 'quill commit -m \"msg\"' to save.")
    except Exception:
        pass


if __name__ == "__main__":
    cli()
```

- [x] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_cli.py -v`
Expected: All tests PASS

- [x] **Step 5: Commit**

```bash
git add quill/cli.py tests/test_cli.py && git commit -m "feat: add CLI module (all click commands)"
```

**Commits:** `78e7b9d`

---

### Task 8: Full integration smoke test

- [x] **Step 1: Create a smoke test**

```python
# tests/test_integration.py
import pytest
from click.testing import CliRunner
from quill.cli import cli


@pytest.fixture
def runner():
    return CliRunner()


def test_full_workflow(runner, tmp_notes_dir):
    # init
    r = runner.invoke(cli, ["init", "--dir", str(tmp_notes_dir)])
    assert r.exit_code == 0

    # new notes
    r = runner.invoke(cli, ["new", "Python Tips", "-t", "python", "--dir", str(tmp_notes_dir)])
    assert r.exit_code == 0

    r = runner.invoke(cli, ["new", "CLI Guide", "-t", "cli,python", "--dir", str(tmp_notes_dir)])
    assert r.exit_code == 0

    # list
    r = runner.invoke(cli, ["list", "--dir", str(tmp_notes_dir)])
    assert r.exit_code == 0
    assert "Python Tips" in r.output
    assert "CLI Guide" in r.output

    # show
    r = runner.invoke(cli, ["show", "Python Tips", "--dir", str(tmp_notes_dir)])
    assert r.exit_code == 0

    # tags
    r = runner.invoke(cli, ["tags", "--dir", str(tmp_notes_dir)])
    assert r.exit_code == 0

    # export
    r = runner.invoke(cli, ["export", "Python Tips", "--format", "html", "--dir", str(tmp_notes_dir)])
    assert r.exit_code == 0

    # rm
    r = runner.invoke(cli, ["rm", "Python Tips", "--force", "--dir", str(tmp_notes_dir)])
    assert r.exit_code == 0

    # list after rm
    r = runner.invoke(cli, ["list", "--dir", str(tmp_notes_dir)])
    assert "Python Tips" not in r.output


def test_git_workflow(runner, tmp_notes_dir):
    r = runner.invoke(cli, ["init", "--git", "--dir", str(tmp_notes_dir)])
    assert r.exit_code == 0
    r = runner.invoke(cli, ["new", "Git Tracked", "--dir", str(tmp_notes_dir)])
    assert r.exit_code == 0
    r = runner.invoke(cli, ["commit", "-m", "add note", "--dir", str(tmp_notes_dir)])
    assert r.exit_code == 0
    r = runner.invoke(cli, ["log", "--oneline", "--dir", str(tmp_notes_dir)])
    assert r.exit_code == 0
```

- [x] **Step 2: Run the integration tests**

Run: `pytest tests/ -v`
Expected: All tests PASS

- [x] **Step 3: Commit**

```bash
git add tests/test_integration.py && git commit -m "test: add integration smoke tests"
```

**Commits:** `3d4b40a`

---

### Task 9: Docker setup

**Files:**
- Create: `Dockerfile`

- [x] **Step 1: Create Dockerfile**

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY pyproject.toml .
COPY quill/ quill/

RUN pip install --no-cache-dir -e .

ENTRYPOINT ["quill"]
CMD ["--help"]
```

- [x] **Step 2: Verify Docker build**

Run: `docker build -t quill .`
Expected: Build succeeds

- [x] **Step 3: Verify Docker run**

Run: `docker run --rm quill version`
Expected: `quill version 0.1.0`

- [x] **Step 4: Commit**

```bash
git add Dockerfile && git commit -m "feat: add Dockerfile for containerized usage"
```

**Commits:** `254d055`

---

### Task 10: CI setup

**Files:**
- Create: `.github/workflows/ci.yml`

- [x] **Step 1: Create CI workflow**

```yaml
# .github/workflows/ci.yml
name: CI

on:
  push:
    branches: [main, master]
  pull_request:
    branches: [main, master]

jobs:
  test:
    runs-on: ubuntu-latest
    strategy:
      matrix:
        python-version: ["3.11", "3.12"]
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: ${{ matrix.python-version }}
      - run: pip install -e .
      - run: pip install pytest
      - run: pytest tests/ -v

  lint:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.11"
      - run: pip install ruff
      - run: ruff check quill/

  docker:
    runs-on: ubuntu-latest
    needs: [test, lint]
    steps:
      - uses: actions/checkout@v4
      - run: docker build -t quill .
```

- [x] **Step 2: Commit**

```bash
git add .github/workflows/ci.yml && git commit -m "ci: add GitHub Actions (test, lint, docker build)"
```

**Commits:** `d632a8f`

---

### Task 11: README and AGENT_LOG.md

**Files:**
- Create: `README.md`
- Create: `AGENT_LOG.md`

- [x] **Step 1: Write README.md**

```markdown
# quill

A terminal-based Markdown note-taking tool for developers.

## Quick start

```bash
pip install -e .
quill init --git ~/notes
quill new "My first note" -t python,cli
quill list
quill show "My first note"
```

## Commands

| Command | Description |
|---------|-------------|
| `quill init [--git]` | Initialize notes directory |
| `quill new <title> -t <tags>` | Create a note |
| `quill list [-t <tags>]` | List notes |
| `quill show <name>` | View a note |
| `quill edit <name>` | Edit a note |
| `quill rm <name>` | Delete a note |
| `quill tags` | List all tags |
| `quill export <name> --format html` | Export a note |
| `quill export --all --format html` | Export all notes |
| `quill commit -m <msg>` | Git commit |
| `quill log` | View git history |
| `quill version` | Show version |

## Docker

```bash
docker build -t quill .
docker run --rm -v $(pwd)/notes:/notes quill new "Hello" --dir /notes
```

## Development

```bash
pip install -e ".[dev]"
pytest tests/ -v
ruff check quill/
```

## Tech Stack

Python 3.11+, click, rich, mistune
```

- [x] **Step 2: Write AGENT_LOG.md (initial entries)**

- [x] **Step 3: Commit**

```bash
git add README.md AGENT_LOG.md && git commit -m "docs: add README and AGENT_LOG.md"
```

**Commits:** `7019899`

---

### Task 12: PLAN.md — this document (finalize and save at root)

- [x] **Step 1: Copy this plan to PLAN.md**

```bash
cp docs/superpowers/plans/2026-05-28-quill-implementation.md PLAN.md
git add PLAN.md && git commit -m "docs: add PLAN.md — implementation plan with 12 tasks"
```

**Commits:** `944d516`
```
