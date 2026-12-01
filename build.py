#!/usr/bin/env python3
"""Render the Veins documentation with Asciidoctor and the local theme."""

from __future__ import annotations

import html
import json
import re
import shutil
import subprocess
import sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "docs"
THEME = ROOT / "theme"
OUTPUT = ROOT / "build" / "site"

PAGES_BY_SECTION = [
    (
        "Start",
        [
            ("index", "Veins"),
            ("install", "Install"),
            ("quickstart", "Quick start"),
        ],
    ),
    (
        "Fundamentals",
        [
            ("concepts", "How Veins works"),
            ("changes", "Managing changes"),
            ("history", "History and revisions"),
            ("bookmarks", "Bookmarks and tags"),
        ],
    ),
    (
        "Everyday work",
        [
            ("files", "Files and ignores"),
            ("conflicts", "Merging and conflicts"),
            ("remotes", "Remotes and collaboration"),
            ("git", "Git interoperability"),
        ],
    ),
    (
        "Reference",
        [
            ("commands", "Command reference"),
            ("configuration", "Configuration"),
            ("internals", "Repository internals"),
            ("performance", "Performance"),
            ("recovery", "Repair and recovery"),
        ],
    ),
]

PAGES = [entry for _, pages in PAGES_BY_SECTION for entry in pages]

HEADING_RE = re.compile(r'<(h2|h3) id="([^"]+)"[^>]*>(.*?)</\1>', re.DOTALL)
TAG_RE = re.compile(r"<[^>]+>")


class TextExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self.skip = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in ("script", "style"):
            self.skip += 1
        elif tag in ("p", "li", "h1", "h2", "h3", "h4", "pre", "td", "th", "br"):
            self.parts.append(" ")

    def handle_endtag(self, tag: str) -> None:
        if tag in ("script", "style") and self.skip:
            self.skip -= 1
        elif tag in ("p", "li", "h1", "h2", "h3", "h4", "pre", "td", "th"):
            self.parts.append(" ")

    def handle_data(self, data: str) -> None:
        if not self.skip:
            self.parts.append(data)


def page_text(body: str) -> str:
    extractor = TextExtractor()
    extractor.feed(body)
    return re.sub(r"\s+", " ", " ".join(extractor.parts)).strip()


def description(source: str) -> str:
    match = re.search(r"^:description:\s*(.+)$", source, re.MULTILINE)
    return match.group(1).strip() if match else ""


def page_headings(body: str) -> list[tuple[str, str, str]]:
    headings = []
    for tag, anchor, text in HEADING_RE.findall(body):
        title = html.unescape(TAG_RE.sub("", text)).strip()
        headings.append((tag, anchor, title))
    return headings


def navigation(current: str, body: str) -> str:
    headings = page_headings(body) if current else []
    sections = []
    for section, pages in PAGES_BY_SECTION:
        links = []
        for slug, title in pages:
            active = ' class="active"' if slug == current else ""
            links.append(f'<a href="{slug}.html"{active}>{html.escape(title)}</a>')
            if slug == current and headings:
                sub = []
                for tag, anchor, heading in headings:
                    sub_class = "nav-sub-link nav-sub-deep" if tag == "h3" else "nav-sub-link"
                    sub.append(
                        f'<a class="{sub_class}" href="#{anchor}">{html.escape(heading)}</a>'
                    )
                links.append('<div class="nav-sub">' + "".join(sub) + "</div>")
        sections.append(
            '<div class="nav-section">'
            f'<div class="nav-title">{html.escape(section)}</div>'
            '<div class="nav-links">' + "".join(links) + "</div>"
            "</div>"
        )
    return "".join(sections)


def render_page(slug: str, title: str) -> dict[str, str]:
    source_path = SOURCE / f"{slug}.adoc"
    if not source_path.is_file():
        raise SystemExit(f"missing source page: {source_path}")
    source = source_path.read_text(encoding="utf-8")
    result = subprocess.run(
        [
            "asciidoctor",
            "--no-header-footer",
            "-a",
            f"doctitle={title}",
            "-o",
            "-",
            str(source_path),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    body = result.stdout
    desc = description(source)
    template = (THEME / "page.html").read_text(encoding="utf-8")
    rendered = (
        template.replace("{{TITLE}}", html.escape(title))
        .replace(
            "{{DESCRIPTION_META}}",
            f'<meta name="description" content="{html.escape(desc, quote=True)}" />'
            if desc
            else "",
        )
        .replace("{{LEDE}}", f'<p class="lede">{html.escape(desc)}</p>' if desc else "")
        .replace("{{NAV}}", navigation(slug, body))
        .replace("{{CONTENT}}", body)
    )
    (OUTPUT / f"{slug}.html").write_text(rendered, encoding="utf-8")
    return {
        "title": title,
        "url": f"{slug}.html",
        "text": page_text(body),
    }


def main() -> int:
    if not shutil.which("asciidoctor"):
        print("asciidoctor is required to build the documentation", file=sys.stderr)
        return 1
    shutil.rmtree(OUTPUT, ignore_errors=True)
    OUTPUT.mkdir(parents=True, exist_ok=True)
    (OUTPUT / "fonts").mkdir(parents=True, exist_ok=True)
    for name in ("veins.css", "search.js", "veins.png"):
        shutil.copy2(THEME / name, OUTPUT / name)
    for font in (THEME / "fonts").glob("*.woff2"):
        shutil.copy2(font, OUTPUT / "fonts" / font.name)
    search = []
    for slug, title in PAGES:
        search.append(render_page(slug, title))
    (OUTPUT / "search-index.js").write_text(
        "window.VEINS_SEARCH = " + json.dumps(search, ensure_ascii=False) + ";\n",
        encoding="utf-8",
    )
    print(f"wrote {len(search)} pages to {OUTPUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
