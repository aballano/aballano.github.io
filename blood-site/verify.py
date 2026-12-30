"""Check the generated site without a server or outbound requests."""

import json
import xml.etree.ElementTree as ET
from datetime import date
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit

import yaml

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "blood-site/target/dist"
ORIGIN = yaml.safe_load((ROOT / "_config.yml").read_text())["url"]


class Document(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.ids = set()
        self.urls = []
        self.classes = []
        self.canonical = None
        self.alternate = None
        self.feed(path.read_text())
        self.close()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            assert attrs["id"] not in self.ids, attrs["id"]
            self.ids.add(attrs["id"])
        self.classes.extend(attrs.get("class", "").split())
        for key in ("href", "src"):
            if key in attrs:
                self.urls.append(attrs[key])
        if attrs.get("rel") == "canonical":
            self.canonical = attrs["href"]
        if attrs.get("rel") == "alternate":
            self.alternate = attrs["href"]


manifest = json.loads((DIST / "build-manifest.json").read_text())
docs = {p["route"]: Document(DIST / p["file"]) for p in manifest["pages"]}
assert {"/", "/archive/", "/categories/", "/about/", "/search/", "/404.html"} <= docs.keys()
assert manifest["bytes"]["wasm"]["raw"] == 0
for route, doc in docs.items():
    assert doc.canonical == ORIGIN + route, route
    assert doc.alternate == "/feed.xml"
    for url in doc.urls:
        resolved = urlsplit(urljoin(ORIGIN + route, url))
        if resolved.netloc != urlsplit(ORIGIN).netloc:
            continue
        dest = resolved.path
        assert dest in docs or (DIST / dest.lstrip("/")).is_file(), (route, url)
        if resolved.fragment and dest in docs:
            assert resolved.fragment in docs[dest].ids, (route, url)

projects = yaml.safe_load((ROOT / "_data/projects.yml").read_text())
assert docs["/"].classes.count("card") == len(projects)
notes = json.loads((DIST / "search.json").read_text())
routes = [p["url"] for p in notes]
assert len(routes) == len(set(routes))
for i, route in enumerate(routes):
    assert route in docs["/"].urls and route in docs["/archive/"].urls
    assert route in docs["/categories/"].urls
    assert docs[route].classes.count("post-nav-item") == (i > 0) + (i + 1 < len(routes))
    for neighbor in (i - 1, i + 1):
        if 0 <= neighbor < len(routes):
            assert routes[neighbor] in docs[route].urls
for path in (ROOT / "_posts").glob("*.md"):
    header = yaml.safe_load(path.read_text().split("---", 2)[1])
    if header.get("published", True) and path.name[:10] <= date.today().isoformat():
        assert header.get("permalink", f"/{path.stem[11:]}/") in routes, path
feed = ET.parse(DIST / "feed.xml")
assert [n.text for n in feed.findall("{*}entry/{*}id")] == [ORIGIN + r.rstrip("/") for r in routes]
sitemap = ET.parse(DIST / "sitemap.xml")
assert {n.text for n in sitemap.findall("{*}url/{*}loc")} == {ORIGIN + r for r in docs if r != "/404.html"}
print(f"Verified {len(docs)} pages, {len(routes)} notes, {len(projects)} projects, links, feed and sitemap")
