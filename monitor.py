
"""MORI V1.1 - Official Recruitment Source Monitor."""

import json
import hashlib
import re
import urllib.request
import urllib.parse
import urllib.robotparser

from pathlib import Path
from datetime import datetime, timezone
from html.parser import HTMLParser

ROOT = Path(__file__).resolve().parent / "data"


class Links(HTMLParser):

    def __init__(self):
        super().__init__()
        self.links = []
        self.href = None
        self.parts = []

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self.href = dict(attrs).get("href")
            self.parts = []

    def handle_data(self, data):
        if self.href is not None:
            self.parts.append(data)

    def handle_endtag(self, tag):
        if tag == "a" and self.href is not None:
            title = " ".join(" ".join(self.parts).split())
            self.links.append((self.href, title))
            self.href = None


def candidates(html, base):

    p = Links()
    p.feed(html)
    out = {}

    keywords = re.compile(
        r"recruit|vacanc|advertisement|"
        r"result|admit.card|interview|"
        r"shortlist|apply|corrigendum|"
        r"notification|apprentice|trainee|"
        r"selection|examination|answer.key|"
        r"cut.off|scientific.officer|"
        r"executive.trainee|OCES|DGFS",
        re.I
    )

    ignored = re.compile(
        r"^(skip to main content|home|"
        r"about.*|contact.*|privacy.*|"
        r"sitemap|login|logout|a[+-]?|"
        r"back|careers|recruitment)$",
        re.I
    )

    for href, title in p.links:

        title = " ".join(title.split())

        if not href or not title:
            continue

        if ignored.fullmatch(title):
            continue

        if href.lower().startswith(
            ("#", "javascript:", "mailto:", "tel:")
        ):
            continue

        url = urllib.parse.urljoin(
            base, href
        ).split("#")[0]

        parsed = urllib.parse.urlsplit(url)

        if parsed.scheme != "https":
            continue

        if url.rstrip("/") == base.split("#")[0].rstrip("/"):
            continue

        filename = urllib.parse.unquote(
            parsed.path.rsplit("/", 1)[-1]
        )

        is_pdf = parsed.path.lower().endswith(".pdf")

        if not (
            keywords.search(title)
            or keywords.search(filename)
            or is_pdf
        ):
            continue

        key = hashlib.sha256(
            url.encode()
        ).hexdigest()[:20]

        out[key] = {
            "id": key,
            "title": title,
            "url": url,
            "status": "Needs review"
        }

    return list(out.values())


def main():

    ROOT.mkdir(parents=True, exist_ok=True)

    path = ROOT / "monitor.json"

    old = (
        json.loads(path.read_text())
        if path.exists()
        else {}
    )

    output = {}

    sources = json.loads(
        (ROOT / "sources.json").read_text()
    )

    for name, url in sources.items():

        now = datetime.now(timezone.utc).isoformat()
        previous = old.get(name, {})

        print(f"Checking {name}: {url}")

        try:

            robots = urllib.robotparser.RobotFileParser(
                urllib.parse.urljoin(url, "/robots.txt")
            )

            with urllib.request.urlopen(
                robots.url, timeout=15
            ) as response:

                robots.parse(
                    response.read(500000)
                    .decode("utf-8", "replace")
                    .splitlines()
                )

            if not robots.can_fetch("MORI-monitor", url):
                raise ValueError(
                    "robots.txt disallows fetch"
                )

            req = urllib.request.Request(
                url,
                headers={
                    "User-Agent": "MORI-monitor/1.1"
                }
            )

            with urllib.request.urlopen(
                req, timeout=25
            ) as response:

                html = response.read(2000000).decode(
                    "utf-8", "replace"
                )

            links = candidates(html, url)

            digest = hashlib.sha256(
                json.dumps(
                    links, sort_keys=True
                ).encode()
            ).hexdigest()

            output[name] = {
                "checked_at": now,
                "source": url,
                "digest": digest,
                "changed": digest != previous.get("digest"),
                "candidates": links,
                "status": "OK"
            }

            print(f"{name}: {len(links)} candidates found")

        except Exception as exc:

            output[name] = {
                **previous,
                "source": url,
                "checked_at": now,
                "status": "Fetch failed",
                "error": str(exc)
            }

            print(f"{name}: ERROR - {exc}")

    path.write_text(
        json.dumps(
            output,
            indent=2,
            ensure_ascii=False
        ) + "\n",
        encoding="utf-8"
    )

    print("MORI V1.1 monitoring completed.")


if __name__ == "__main__":
    main()
