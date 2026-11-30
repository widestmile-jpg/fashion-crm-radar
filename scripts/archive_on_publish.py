#!/usr/bin/env python3
"""Preserve the previous published homepage before/after any future index update."""
from pathlib import Path
import subprocess
import re
import html

root = Path(__file__).resolve().parents[1]
def git(*args):
    return subprocess.check_output(["git", *args], cwd=root, text=True)
try:
    previous = git("show", "HEAD^:index.html")
except subprocess.CalledProcessError:
    raise SystemExit("No previous homepage to archive")
old_revision = git("rev-parse", "HEAD^").strip()
current = (root / "index.html").read_text(encoding="utf-8")
if previous == current:
    raise SystemExit(0)

issue = root / "issues" / ("snapshot-" + old_revision[:12] + ".html")
if not issue.exists():
    content = previous.replace('href="archive.html"', 'href="../archive.html"').replace('href="index.html"', 'href="../index.html"').replace('href="annual-audit.html">Годовой аудит</a>', '')
    issue.parent.mkdir(exist_ok=True)
    issue.write_text(content, encoding="utf-8")

archive_path = root / "archive.html"
archive = archive_path.read_text(encoding="utf-8")
uri = "issues/" + issue.name
if uri not in archive:
    dates = re.search(r'<p class="meta">([^<]+)</p>', previous)
    label = dates.group(1).strip() if dates else "Сохранённый выпуск " + old_revision[:8]
    entry = '<article><h2><a href="' + uri + '">' + html.escape(label) + '</a></h2><p>Предыдущая опубликованная версия Fashion CRM Radar.</p></article>'
    marker = '<section id="production-issues" aria-label="Выпуски">'
    if marker not in archive:
        raise SystemExit("Archive marker missing. Refusing to rewrite.")
    archive = archive.replace(marker, marker + entry, 1)
    archive_path.write_text(archive, encoding="utf-8")
print("Archived previous homepage:", uri)
