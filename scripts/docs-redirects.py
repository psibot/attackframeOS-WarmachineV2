#!/usr/bin/env python3
"""Build redirect pages for this repo's old docs address.

The docs in docs/ are published as part of the AttackFrame website, which
collects them from here. This writes one small page per doc to site/, sending
old links and bookmarks to the same page on the new site.

    python3 scripts/docs-redirects.py
"""
from pathlib import Path

NEW = "https://psibot.github.io/attackframeOS-scripts/os/"     # where these docs live now
OLD = "/attackframeOS-WarmachineV2/"     # path of the old site

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"

PAGE = """<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>These docs have moved</title>
<link rel="canonical" href="{url}">
<script>location.replace({target})</script>
<noscript><meta http-equiv="refresh" content="0; url={url}"></noscript>
<style>body{{font:1.1rem/1.6 system-ui,sans-serif;max-width:34rem;margin:20vh auto;padding:0 1.2rem;background:#080b14;color:#d3e2e8}}a{{color:#45e6f2}}</style>
<h1>These docs have moved</h1>
<p>They're now part of the AttackFrame website: <a href="{url}">{url}</a></p>
</html>
"""


def write(path, url, target):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(PAGE.format(url=url, target=target), "utf-8")


count = 0
for doc in sorted((ROOT / "docs").rglob("*.md")):
    rel = doc.relative_to(ROOT / "docs").with_suffix("")
    page = "" if rel.as_posix() == "index" else rel.as_posix().removesuffix("/index") + "/"
    # Keep #section links working.
    write(SITE / page / "index.html", NEW + page, f'"{NEW}{page}" + location.hash')
    count += 1

# Anything else (images, pages added or renamed since) goes to the same path.
write(SITE / "404.html", NEW,
      f'"{NEW}" + location.pathname.slice("{OLD}".length) + location.hash')
print(f"{count} redirects and a 404 page written to {SITE}")
