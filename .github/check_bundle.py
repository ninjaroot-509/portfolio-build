"""Check the committed site without loading remote assets or running its scripts."""
from html.parser import HTMLParser
import json
from pathlib import Path
from urllib.parse import unquote, urlsplit


class Assets(HTMLParser):
    def __init__(self):
        super().__init__()
        self.paths = set()

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if tag == "script" and values.get("src"):
            self.paths.add(values["src"])
        if tag == "link" and values.get("rel") in ("stylesheet", "manifest"):
            self.paths.add(values["href"])


page = Assets()
page.feed(Path("index.html").read_text())
manifest = Path("asset-manifest.json")
if manifest.is_file():
    files = json.loads(manifest.read_text())
    page.paths.update(files.get("entrypoints", []))
    page.paths.update(files.get("files", {}).values())
checked = 0
missing = []
for name in sorted(page.paths):
    url = urlsplit(name)
    if url.scheme or url.netloc:
        continue
    path = Path(unquote(url.path).lstrip("/"))
    if not path.resolve().is_relative_to(Path.cwd()) or not path.is_file() or not path.stat().st_size:
        missing.append(str(path))
    checked += 1
if missing or not checked:
    raise SystemExit(f"Checked {checked} local references. Missing or empty: {missing}")
print(f"Checked {checked} local references")
