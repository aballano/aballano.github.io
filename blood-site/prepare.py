"""Convert the site's YAML and Markdown into typed inputs for Blood."""

import json
import re
import shutil
import xml.etree.ElementTree as ET
from datetime import date
from html import unescape
from pathlib import Path
from urllib.parse import urlencode

import yaml
from markdown_it import MarkdownIt
from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers.jvm import KotlinLexer

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / "blood-site/target"


def projects():
    colors = {"active": "cyan", "experiment": "cyan", "paused": "amber", "shelved": "idle"}
    for item in yaml.safe_load((ROOT / "_data/projects.yml").read_text()):
        url = item.get("link_url", "")
        external = url.startswith(("https://", "http://"))
        if url and not external and (not url.startswith("/") or url.startswith("//")):
            raise ValueError(f"Unsupported project URL {url}")
        dot = item.get("dot", colors.get(item["status"], "emerald"))
        yield dict(title=item["title"], summary=item["summary"], category=item["category"],
                   status=item["status"], dot="dot " + dot + (" pulse" if item.get("pulse") else ""),
                   stat=item.get("stat", ""), tags=item.get("tags", []), url=url, external=external,
                   label=item.get("link_label", "open ↗" if external else "read more →"),
                   footnote=item.get("footnote", ""), restricted=item.get("private", False),
                   meta=str(item.get("meta", "")))


def highlight_code(code, language, _attrs):
    if language == "kotlin":
        return '<pre class="highlight"><code>' + highlight(code, KotlinLexer(), HtmlFormatter(nowrap=True)) + "</code></pre>"
    return ""


markdown = MarkdownIt("commonmark", {"highlight": highlight_code}).enable(["table", "strikethrough"])
config = yaml.safe_load((ROOT / "_config.yml").read_text())


def document(path):
    _, header, body = path.read_text().split("---", 2)
    return yaml.safe_load(header), body.replace("{{ site.baseurl }}", "").replace(
        "https://raw.githubusercontent.com/aballano/aballano.github.io/master/images/", "/images/"
    )


def page(route, title, section="notes", kicker="", body=""):
    tokens = markdown.parse(body)
    ids = set()
    for i, token in enumerate(tokens):
        if token.type == "heading_open":
            label = "".join(t.content for t in tokens[i + 1].children)
            base = re.sub(r"[^\w -]", "", label.lower()).replace(" ", "-")
            anchor = base
            suffix = 0
            while anchor in ids:
                suffix += 1
                anchor = f"{base}-{suffix}"
            ids.add(anchor)
            token.attrSet("id", anchor)
    html = markdown.renderer.render(tokens, markdown.options, {})
    text = " ".join(unescape(re.sub("<[^>]+>", " ", html)).split())
    return dict(route=route, title=title, section=section, kicker=kicker, html=html,
                description=text[:160] or config["description"], day="", updated="", tags=[],
                minutes=max(1, len(text.split()) // 200), tweet="", bluesky="", keywords="", display_date="")


def posts():
    for path in sorted((ROOT / "_posts").glob("*.md"), reverse=True):
        meta, body = document(path)
        day = date.fromisoformat(path.name[:10])
        if not meta.get("published", True) or day > date.today():
            continue
        route = meta.get("permalink", f"/{path.stem[11:]}/")
        title = meta["title"]
        link = config["url"] + route
        tags = [tag.lower() for tag in meta.get("categories", [])]
        message = f"{title} by @{config['footer-links']['bluesky']} {link}"
        if "gamedev" in tags:
            message += " #godot #gamedev"
        post = page(route, title, body=body)
        post.update(categories=meta.get("categories", []), keywords=" ".join([title.lower(), *tags]),
                    display_date=day.strftime("%B %e, %Y"), day=str(day), tags=tags, updated=str(meta.get("last_modified_at", ""))[:10],
                    tweet="https://x.com/intent/tweet?" + urlencode(dict(text=title, url=link)),
                    bluesky="https://bsky.app/intent/compose?" + urlencode(dict(text=message)))
        yield post


def pages():
    yield page("/", config["author"], "bench")
    for path in [ROOT / "_pages/about.md", ROOT / "404.md"]:
        meta, body = document(path)
        route = "/404.html" if path.name == "404.md" else meta["permalink"]
        yield page(route, meta["title"], "about" if route == "/about/" else "bench",
                   meta.get("kicker", meta["title"].lower()), body)
    yield page("/archive/", "Notes Archive", kicker="notes // chronological index",
               body="Browse by [categories](/categories/) or [search](/search/).")
    yield page("/search/", "Search", "search", "notes // instant filter")
    yield page("/categories/", "Categories", kicker="notes // by topic")


def footer():
    links = config["footer-links"]
    for name, template in {"github": "https://github.com/{}", "x": "https://x.com/{}",
                           "bluesky": "https://bsky.app/profile/{}",
                           "linkedin": "https://www.linkedin.com/in/{}",
                           "itchio": "https://{}.itch.io"}.items():
        if links.get(name):
            yield dict(label="itch.io" if name == "itchio" else name, url=template.format(links[name]))


def write_indexes(public, notes):
    search = [dict(title=p["title"], url=p["route"], category=", ".join(p["categories"]),
                   date=p["display_date"]) for p in notes]
    (public / "search.json").write_text(json.dumps(search, ensure_ascii=False))

    origin = config["url"]
    url = origin + "/feed.xml"
    feed = ET.Element("feed", xmlns="http://www.w3.org/2005/Atom")
    ET.SubElement(feed, "id").text = url
    ET.SubElement(feed, "title").text = config["name"]
    ET.SubElement(feed, "subtitle").text = config["description"]
    ET.SubElement(ET.SubElement(feed, "author"), "name").text = config["author"]
    ET.SubElement(feed, "link", href=url, rel="self", type="application/atom+xml")
    ET.SubElement(feed, "link", href=origin + "/", rel="alternate")
    latest = max((p["updated"] or p["day"] for p in notes), default=str(date.today()))
    ET.SubElement(feed, "updated").text = latest + "T00:00:00Z"
    for post in notes:
        entry = ET.SubElement(feed, "entry")
        link = origin + post["route"]
        # Keep Jekyll's entry IDs stable for existing subscribers.
        ET.SubElement(entry, "id").text = link.rstrip("/")
        ET.SubElement(entry, "title").text = post["title"]
        ET.SubElement(entry, "link", href=link, rel="alternate")
        ET.SubElement(entry, "published").text = post["day"] + "T00:00:00Z"
        ET.SubElement(entry, "updated").text = (post["updated"] or post["day"]) + "T00:00:00Z"
        for tag in post["categories"]:
            ET.SubElement(entry, "category", term=tag)
        ET.SubElement(entry, "content", {"type": "html", "xml:base": link}).text = post["html"]
    ET.ElementTree(feed).write(public / "feed.xml", encoding="utf-8", xml_declaration=True)


def structured_data(item):
    data = {
        "@context": "https://schema.org",
        "@type": "WebSite" if item["route"] == "/" else "WebPage",
        "url": config["url"] + item["route"],
        "headline": item["title"],
        "description": item["description"],
        "author": {"@type": "Person", "name": config["author"]},
    }
    if item["day"]:
        data["@type"] = "BlogPosting"
        data["datePublished"] = item["day"]
        data["dateModified"] = item["updated"] or item["day"]
    # The head renderer writes script bodies verbatim.
    return json.dumps(data, ensure_ascii=False).replace("<", r"\u003c")


def main():
    TARGET.mkdir(exist_ok=True)
    public = TARGET / "public"
    if public.exists():
        shutil.rmtree(public)
    shutil.copytree(ROOT / "blood-site/public", public)
    shutil.copytree(ROOT / "images", public / "images")
    notes = list(posts())
    write_indexes(public, notes)
    for post in notes:
        del post["categories"]
    content = dict(projects=list(projects()), pages=list(pages()), posts=notes,
                   years=sorted({p["day"][:4] for p in notes}, reverse=True),
                   topics=sorted({tag for p in notes for tag in p["tags"]}),
                   year=str(date.today().year), links=list(footer()), origin=config["url"],
                   avatar=config["avatar"], analytics=config["google_analytics_ga4"])
    for item in content["pages"] + notes:
        item["schema_json"] = structured_data(item)
    (TARGET / "content.json").write_text(json.dumps(content, ensure_ascii=False))


if __name__ == "__main__":
    main()
