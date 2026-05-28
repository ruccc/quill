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
    assert "<h1>" in result
    assert "World" in result


def test_render_html_full_page():
    md = "# Hello"
    result = render_html(md, full_page=True)
    assert "<!DOCTYPE html>" in result
    assert "<html" in result


def test_render_html_with_code():
    md = "```python\nx = 1\n```"
    result = render_html(md)
    assert "code" in result.lower() or "pre" in result.lower()


def test_render_terminal_empty():
    result = render_terminal("")
    assert result is not None


def test_render_html_empty():
    result = render_html("")
    assert result is not None
