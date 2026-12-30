"""Convert the site's YAML and Markdown into typed inputs for Blood."""

import json
import re
import shutil
from datetime import date
from html import unescape
from urllib.parse import urlencode

from markdown_it import MarkdownIt
from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers.jvm import KotlinLexer
from pathlib import Path

import yaml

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
                minutes=max(1, len(text.split()) // 200), tweet="", bluesky="")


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
        post.update(day=str(day), tags=tags, updated=str(meta.get("last_modified_at", ""))[:10],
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
    yield page("/categories/", "Categories", kicker="notes // by topic")


def footer():
    links = config["footer-links"]
    for name, template in {"github": "https://github.com/{}", "x": "https://x.com/{}",
                           "bluesky": "https://bsky.app/profile/{}",
                           "linkedin": "https://www.linkedin.com/in/{}",
                           "itchio": "https://{}.itch.io"}.items():
        if links.get(name):
            yield dict(label="itch.io" if name == "itchio" else name, url=template.format(links[name]))


def main():
    TARGET.mkdir(exist_ok=True)
    public = TARGET / "public"
    if public.exists():
        shutil.rmtree(public)
    shutil.copytree(ROOT / "blood-site/public", public)
    shutil.copytree(ROOT / "images", public / "images")
    notes = list(posts())
    content = dict(projects=list(projects()), pages=list(pages()), posts=notes,
                   years=sorted({p["day"][:4] for p in notes}, reverse=True),
                   topics=sorted({tag for p in notes for tag in p["tags"]}),
                   year=str(date.today().year), links=list(footer()), origin=config["url"],
                   avatar=config["avatar"])
    (TARGET / "content.json").write_text(json.dumps(content, ensure_ascii=False))


if __name__ == "__main__":
    main()
