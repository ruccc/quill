from rich.console import Console
from rich.markdown import Markdown
import mistune
from io import StringIO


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
    return body
