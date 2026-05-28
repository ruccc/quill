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
| `quill show <name> [--raw]` | View a note |
| `quill edit <name>` | Edit a note |
| `quill rm <name> [--force]` | Delete a note |
| `quill tags` | List all tags |
| `quill export <name> --format html` | Export a note |
| `quill export --all --format html` | Export all notes |
| `quill commit -m <msg>` | Git commit |
| `quill log [--oneline]` | View git history |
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

## Project structure

```
quill/
├── cli.py          # Click CLI commands
├── core.py         # Note CRUD, tags, front matter parsing
├── render.py       # Markdown terminal + HTML rendering
├── git.py          # Git operations wrapper
├── config.py       # TOML config management
├── utils.py        # Utilities (slugify, find_note, open_editor)
tests/
├── test_cli.py
├── test_core.py
├── test_render.py
├── test_git.py
├── test_config.py
├── test_utils.py
├── test_integration.py
Dockerfile
```

## Tech Stack

Python 3.11+, click, rich (terminal rendering), mistune (HTML export), pytest

## License

MIT
