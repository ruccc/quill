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


@cli.command(name="list")
@click.option("-t", "--tags", default="", help="Filter by comma-separated tags")
@click.pass_context
def list_cmd(ctx, tags):
    notes_dir = ctx.obj["notes_dir"]
    tag_list = [t.strip() for t in tags.split(",") if t.strip()] if tags else None
    notes = list_notes(notes_dir, tags=tag_list)
    if not notes:
        click.echo("No notes found.")
        return
    for i, note in enumerate(notes, 1):
        tag_str = ", ".join(note.tags) if note.tags else "-"
        click.echo(f"{i:3d}. {note.title:50s} [{tag_str:20s}] {note.date}")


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
        content = result.read_text(encoding="utf-8")
        click.echo(content)
    else:
        content = result.read_text(encoding="utf-8")
        rendered = render_terminal(content)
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
