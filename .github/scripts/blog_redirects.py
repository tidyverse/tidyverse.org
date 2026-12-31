"""Generate static redirect pages because GitHub Pages doesn't read _redirects."""

import json
import re
from html import escape
from pathlib import Path


def write_redirects(redirects, destination):
    for source, target in redirects.items():
        if not re.fullmatch(r"/blog/\d{4}/\d{2}/[\w.-]+/", source) or (
            source.split("/")[-2] in {".", ".."}
        ):
            raise ValueError(f"Invalid blog redirect source: {source}")
        if not re.fullmatch(
            r"https://opensource\.posit\.co/blog/\d{4}-\d{2}-\d{2}_[\w.-]+/", target
        ):
            raise ValueError(f"Invalid blog redirect destination: {target}")

    # The redirect map defines which legacy URLs to publish, even if Hugo stops
    # rendering a post in a future build.
    for source, target in redirects.items():
        page = destination / source.strip("/") / "index.html"
        page.parent.mkdir(parents=True, exist_ok=True)
        url = escape(target, quote=True)
        page.write_text(
            '<!doctype html>\n<html lang="en">\n<head>\n'
            '<meta charset="utf-8">\n<title>Post moved</title>\n'
            f'<link rel="canonical" href="{url}">\n'
            f'<meta http-equiv="refresh" content="0; url={url}">\n'
            f'</head>\n<body><p>This post has moved to <a href="{url}">'
            'Posit Open Source</a>.</p></body>\n</html>\n',
            encoding="utf-8",
        )


if __name__ == "__main__":
    redirects_file = Path(__file__).with_name("blog_redirects.json")
    write_redirects(json.loads(redirects_file.read_text(encoding="utf-8")), Path("public"))
