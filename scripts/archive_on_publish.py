#!/usr/bin/env python3
"""Archive a dated published edition when the homepage period changes."""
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
    raise SystemExit(0)
current = (root / "index.html").read_text(encoding="utf-8")
def title(document):
    m = re.search(r"<h1[^>]*>(.*?)</h1>", document, re.S)
    return re.sub(r"<[^>]+>", "", m.group(1)).strip() if m else ""
old_period, new_period = title(previous), title(current)
if not old_period or old_period == new_period:
    print("Reporting period unchanged; no archived issue needed")
    raise SystemExit(0)

issue = root / "issues" / ("snapshot-" + git("rev-parse", "HEAD^").strip()[:12] + ".html")
if not issue.exists():
    content = previous.replace('href="archive.html"', 'href="../archive.html"').replace('href="index.html"', 'href="../index.html"').replace('href="assets/radar.css"', 'href="../assets/radar.css"')
    issue.parent.mkdir(exist_ok=True)
    issue.write_text(content, encoding="utf-8")

archive_path = root / "archive.html"
archive = archive_path.read_text(encoding="utf-8")
uri = "issues/" + issue.name
if old_period in archive:
    print("Prior period already present in archive:", old_period)
    raise SystemExit(0)
entry = '<article class="archive-entry"><h2><a href="' + uri + '">' + html.escape(old_period) + '</a></h2><p>Предыдущий выпуск Fashion CRM Radar.</p></article>'
marker = '<section class="archive-list">'
if marker not in archive:
    raise SystemExit("Archive marker missing. Refusing to rewrite.")
archive = archive.replace(marker, marker + entry, 1)
archive_path.write_text(archive, encoding="utf-8")
print("Archived previous period:", old_period)
