"""Fail if a page of the built site links to a page or file the site does not have.

It checks every href and src on every HTML page that points inside the site:
relative paths, and absolute paths under the site's base URL. Links off the site
are not followed.

Usage: check_site.py SITE_DIR BASEURL   (e.g. site /KiCad-RPi-HAT)
"""
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

ATTR = re.compile(r'<(?:a|img|link|script|source)\b[^>]*?\b(?:href|src)="([^"]+)"', re.I)
SKIP = ("#", "mailto:", "tel:", "data:", "javascript:")


def target(site: Path, base: str, page: Path, url: str) -> Path | None:
    parts = urlsplit(url)
    if parts.scheme or parts.netloc or url.startswith(SKIP):
        return None
    path = unquote(parts.path)
    if not path:
        return None
    if path.startswith("/"):
        if not (path + "/").startswith(base + "/"):
            return None  # elsewhere on feastorg.github.io
        t = site / path[len(base):].lstrip("/")
    else:
        t = page.parent / path
    return t / "index.html" if path.endswith("/") or t.is_dir() else t


def main(site: Path, base: str) -> int:
    pages = sorted(site.rglob("*.html"))
    if not pages:
        print(f"check_site: {site} has no HTML pages; build the site first")
        return 1
    broken = 0
    for page in pages:
        for url in sorted(set(ATTR.findall(page.read_text(errors="ignore")))):
            t = target(site, base.rstrip("/"), page, url)
            if t is not None and not t.exists():
                print(f"{page.relative_to(site)}: broken link {url}")
                broken += 1
    print(f"check_site: {len(pages)} pages, {broken} broken links")
    return 1 if broken else 0


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1]), sys.argv[2]))
