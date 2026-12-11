"""Copy feastorg.github.io's theme into a docs source tree, so this site looks like it.

It takes the hub's _sass (the `feast` colour scheme and its styles) and the two
includes that draw the light/dark switch. The hub's footer is left out: its
links point at hub pages this site does not have.

The files come from a fixed hub commit, so the site only changes when HUB_COMMIT
is bumped. It uses the same just-the-docs release as this site's Gemfile.

Usage: feast_theme.py DEST_DIR   (the staged docs tree `just docs` builds)
"""
import io
import shutil
import sys
import tarfile
import urllib.request
from pathlib import Path

HUB_COMMIT = "a67acc171e92ec8a27a10eba07eaba0fc4f409f8"  # feastorg.github.io main, 2026-12-11
URL = f"https://codeload.github.com/feastorg/feastorg.github.io/tar.gz/{HUB_COMMIT}"
WANTED = ("_sass/", "_includes/head_custom.html", "_includes/header_custom.html")


def main(dest: Path) -> None:
    with urllib.request.urlopen(URL, timeout=60) as r:
        data = r.read()
    copied = 0
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as tar:
        for m in tar.getmembers():
            if not m.isfile():
                continue
            rel = m.name.split("/", 1)[1]  # drop the "feastorg.github.io-<sha>/" prefix
            if not rel.startswith(WANTED) or ".." in Path(rel).parts:
                continue
            out = dest / rel
            out.parent.mkdir(parents=True, exist_ok=True)
            with tar.extractfile(m) as src, open(out, "wb") as dst:
                shutil.copyfileobj(src, dst)
            copied += 1
    if not (dest / "_sass/color_schemes/feast.scss").is_file():
        sys.exit("feast_theme: _sass/color_schemes/feast.scss not found in the hub archive")
    print(f"feast_theme: copied {copied} files from feastorg.github.io@{HUB_COMMIT[:7]}")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
