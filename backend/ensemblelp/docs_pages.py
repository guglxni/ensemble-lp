"""Same-host copies of the documents linked from the site footer.

The repository is private, so GitHub blob URLs 404 for a visitor. These routes
publish the same files from this process. Paths are an exact allowlist.
"""

from __future__ import annotations

import html
import re
from posixpath import dirname, normpath
from pathlib import Path

from fastapi.responses import HTMLResponse

# URL path under /docs/ -> repository path. Keep this aligned with frontend HOSTED_DOCS.
DOC_FILES: dict[str, str] = {
    "agents/NEXT-ENHANCEMENTS-CODING-GUIDE.md": "docs/agents/NEXT-ENHANCEMENTS-CODING-GUIDE.md",
    "agents/RESEARCH-STACK-IMPLEMENTATION-PLAN.md": "docs/agents/RESEARCH-STACK-IMPLEMENTATION-PLAN.md",
    "RESEARCH-STUDIO.md": "docs/RESEARCH-STUDIO.md",
    "JUDGE_GUIDE.md": "docs/JUDGE_GUIDE.md",
    "LIVE_SYSTEM.md": "docs/LIVE_SYSTEM.md",
    "TESTNET.md": "docs/TESTNET.md",
    "EVIDENCE.md": "docs/EVIDENCE.md",
    "REPRODUCE.md": "docs/REPRODUCE.md",
    "RESEARCH-FOUNDATIONS.md": "docs/RESEARCH-FOUNDATIONS.md",
    "RESEARCH-LINK-CHECK.md": "docs/RESEARCH-LINK-CHECK.md",
    "FRONTEND-BACKEND-MAPPING.md": "docs/FRONTEND-BACKEND-MAPPING.md",
    "development/API-CONTRACT.md": "docs/development/API-CONTRACT.md",
    "guides/README.md": "docs/README.md",
    "README.md": "README.md",
    "MATH.md": "MATH.md",
    "SECURITY.md": "SECURITY.md",
    "ARCHITECTURE.md": "ARCHITECTURE.md",
    "LICENSE": "LICENSE",
    "UI-UX.md": "UI-UX.md",
}

_REPO_ROOT = Path(__file__).resolve().parents[2]
_BY_REPO_PATH = {relative: key for key, relative in DOC_FILES.items()}
_FENCE = re.compile(r"^```")
_HEADING = re.compile(r"^(#{1,6})\s+(.*)$")
_ORDERED = re.compile(r"^\d+\.\s+")
_TABLE_RULE = re.compile(r"^\|?\s*:?-{3,}")
_LINK = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)|`([^`]+)`|\*\*([^*]+)\*\*")


def repo_root() -> Path:
    return _REPO_ROOT


def strip_frontmatter(text: str) -> str:
    if text.startswith("---\n"):
        end = text.find("\n---\n", 4)
        if end != -1:
            return text[end + 5 :]
    return text


def rewrite_href(url: str, source_path: str = "") -> str | None:
    if url.startswith(("http://", "https://", "mailto:")):
        return url
    if url.startswith("#"):
        return url
    if url.startswith("/docs/") and url.removeprefix("/docs/").split("#", 1)[0] in DOC_FILES:
        return url
    path, _, fragment = url.partition("#")
    path = path.removeprefix("./")
    resolved = normpath(f"{dirname(source_path)}/{path}") if dirname(source_path) else normpath(path)
    key = _BY_REPO_PATH.get(resolved) or _BY_REPO_PATH.get(path) or (path if path in DOC_FILES else None)
    if key is None:
        return None
    suffix = f"#{fragment}" if fragment else ""
    return f"/docs/{key}{suffix}"


def inline(text: str, source_path: str = "") -> str:
    parts: list[str] = []
    last = 0
    for match in _LINK.finditer(text):
        parts.append(html.escape(text[last : match.start()]))
        if match.group(1) is not None:
            label = inline(match.group(1), source_path)
            href = rewrite_href(match.group(2), source_path)
            if href is None:
                parts.append(label)
            else:
                parts.append(f'<a href="{html.escape(href, quote=True)}">{label}</a>')
        elif match.group(3) is not None:
            parts.append(f"<code>{html.escape(match.group(3))}</code>")
        else:
            parts.append(f"<strong>{html.escape(match.group(4) or '')}</strong>")
        last = match.end()
    parts.append(html.escape(text[last:]))
    return "".join(parts)


def _cells(row: str) -> list[str]:
    body = row.strip().strip("|")
    return [cell.strip() for cell in body.split("|")]


def _table(header: list[str], rows: list[list[str]], source_path: str) -> str:
    head = "".join(f"<th>{inline(cell, source_path)}</th>" for cell in header)
    body = []
    for row in rows:
        body.append("<tr>" + "".join(f"<td>{inline(cell, source_path)}</td>" for cell in row) + "</tr>")
    return "<table><thead><tr>" + head + "</tr></thead><tbody>" + "".join(body) + "</tbody></table>"


def render_markdown(source: str, source_path: str = "") -> str:
    lines = strip_frontmatter(source).replace("\r\n", "\n").split("\n")
    parts: list[str] = []
    index = 0
    count = len(lines)
    while index < count:
        stripped = lines[index].strip()
        if stripped == "":
            index += 1
            continue
        if _FENCE.match(stripped):
            block: list[str] = []
            index += 1
            while index < count and not _FENCE.match(lines[index].strip()):
                block.append(lines[index])
                index += 1
            if index < count:
                index += 1
            parts.append("<pre><code>" + html.escape("\n".join(block)) + "</code></pre>")
            continue
        if stripped.startswith("|") and index + 1 < count and _TABLE_RULE.match(lines[index + 1].strip()):
            header = _cells(stripped)
            index += 2
            rows: list[list[str]] = []
            while index < count and lines[index].strip().startswith("|"):
                rows.append(_cells(lines[index].strip()))
                index += 1
            parts.append(_table(header, rows, source_path))
            continue
        heading = _HEADING.match(stripped)
        if heading:
            level = min(len(heading.group(1)), 3)
            parts.append(f"<h{level}>{inline(heading.group(2), source_path)}</h{level}>")
            index += 1
            continue
        if stripped.startswith(("- ", "* ")):
            items: list[str] = []
            while index < count and lines[index].strip().startswith(("- ", "* ")):
                items.append("<li>" + inline(lines[index].strip()[2:], source_path) + "</li>")
                index += 1
            parts.append("<ul>" + "".join(items) + "</ul>")
            continue
        if _ORDERED.match(stripped):
            items = []
            while index < count and _ORDERED.match(lines[index].strip()):
                items.append("<li>" + inline(_ORDERED.sub("", lines[index].strip()), source_path) + "</li>")
                index += 1
            parts.append("<ol>" + "".join(items) + "</ol>")
            continue
        paragraph = [stripped]
        index += 1
        while index < count:
            nxt = lines[index].strip()
            if (
                nxt == ""
                or nxt.startswith(("```", "#", "|", "- ", "* "))
                or _ORDERED.match(nxt)
            ):
                break
            paragraph.append(nxt)
            index += 1
        parts.append("<p>" + inline(" ".join(paragraph), source_path) + "</p>")
    return "\n".join(parts)


def _title(source: str, key: str) -> str:
    for line in strip_frontmatter(source).splitlines():
        heading = _HEADING.match(line.strip())
        if heading:
            return re.sub(r"[`*]", "", heading.group(2)).strip()
    return key


def document_html(key: str) -> HTMLResponse | None:
    relative = DOC_FILES.get(key)
    if relative is None or ".." in key:
        return None
    path = (_REPO_ROOT / relative).resolve()
    if not path.is_file() or _REPO_ROOT not in path.parents:
        return None
    source = path.read_text(encoding="utf-8")
    title = _title(source, key)
    body = render_markdown(source, relative)
    page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)} · EnsembleLP</title>
<style>
body {{ margin: 0; background: #0d1110; color: #e7efe9; font: 16px/1.55 "Segoe UI", sans-serif; }}
main {{ max-width: 78ch; margin: 0 auto; padding: 32px 20px 64px; }}
a {{ color: #c6f26d; }}
pre {{ overflow: auto; background: #161c1a; padding: 12px 14px; }}
table {{ border-collapse: collapse; width: 100%; }}
th, td {{ border: 1px solid #2a3330; padding: 6px 8px; text-align: left; vertical-align: top; }}
code {{ font-family: ui-monospace, SFMono-Regular, monospace; font-size: 0.92em; }}
</style>
</head>
<body>
<main>
<p><a href="/">EnsembleLP</a></p>
{body}
</main>
</body>
</html>
"""
    return HTMLResponse(page)
