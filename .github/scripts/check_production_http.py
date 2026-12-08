"""Verify that the production site serves the built pages and permits indexing."""

import argparse
from pathlib import Path
from urllib.request import Request, urlopen


def verify(root):
    origin = "https://schlosszwerge.com"
    paths = {
        "/": "index.html",
        "/aktuelles/": "aktuelles/index.html",
        "/einrichtung/vereinsgeschichte/": "einrichtung/vereinsgeschichte/index.html",
        "/robots.txt": "robots.txt",
        "/sitemap.xml": "sitemap.xml",
    }
    for route, filename in paths.items():
        request = Request(origin + route, headers={"Cache-Control": "no-cache"})
        with urlopen(request, timeout=20) as response:
            if response.url != origin + route:
                raise RuntimeError(f"{route}: unexpected redirect to {response.url}")
            if "noindex" in response.headers.get("X-Robots-Tag", "").lower():
                raise RuntimeError(f"{route}: unexpected noindex header")
            if response.read() != (root / filename).read_bytes():
                raise RuntimeError(f"{route}: response differs from the production build")
    print(f"Verified {len(paths)} production responses against the deployed files.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    verify(parser.parse_args().root)
