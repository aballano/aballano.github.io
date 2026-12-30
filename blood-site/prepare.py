"""Convert the site's YAML and Markdown into typed inputs for Blood."""

import json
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


if __name__ == "__main__":
    TARGET.mkdir(exist_ok=True)
    (TARGET / "content.json").write_text(json.dumps(dict(projects=list(projects())), ensure_ascii=False))
