"""Local preview server for Quartz output.

Quartz emits extensionless links (e.g. /note) while writing note.html.
GitHub Pages handles this via Quartz's 404.html SPA fallback; this
server mimics that behaviour so local preview matches production.
"""
import http.server
import os
import sys
from urllib.parse import unquote

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "public")


class QuartzHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=ROOT, **kwargs)

    def translate_path(self, path):
        path = unquote(path.split("?", 1)[0].split("#", 1)[0])
        rel = path.lstrip("/").replace("/", os.sep)
        candidate = os.path.join(ROOT, rel)

        if os.path.isfile(candidate):
            return candidate
        if os.path.isfile(candidate + ".html"):
            return candidate + ".html"
        if os.path.isfile(os.path.join(candidate, "index.html")):
            return os.path.join(candidate, "index.html")
        fallback = os.path.join(ROOT, "404.html")
        if os.path.isfile(fallback):
            return fallback
        return candidate


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8080
    server = http.server.ThreadingHTTPServer(("127.0.0.1", port), QuartzHandler)
    print(f"Quartz preview: http://localhost:{port}/", flush=True)
    server.serve_forever()
