"""Verify the release, API, bundled frontend and same-host guides over HTTP."""
import argparse
import json
import time
from html.parser import HTMLParser
from urllib.parse import urljoin, urlsplit
from urllib.request import urlopen


class EntryAssets(HTMLParser):
    def __init__(self):
        super().__init__()
        self.modules = []
        self.styles = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "script" and attrs.get("type") == "module" and attrs.get("src"):
            self.modules.append(attrs["src"])
        if tag == "link" and attrs.get("rel") == "stylesheet" and attrs.get("href"):
            self.styles.append(attrs["href"])


def check(origin, revision, fetch):
    def get(path):
        url = urljoin(origin, path)
        if urlsplit(url).netloc != urlsplit(origin).netloc:
            raise ValueError("Expected a same-host build asset")
        return fetch(url)

    if json.loads(get("/release.json")[1]).get("revision") != revision:
        raise ValueError("Ingress has not served the requested revision")
    health = json.loads(get("/api/v1/health")[1])
    if (health.get("status"), health.get("mode")) != ("ok", "WALLET_DEMO"):
        raise ValueError("Unexpected hosted health response")
    if not json.loads(get("/api/v1/demo")[1]).get("fixture"):
        raise ValueError("Demo fixture unavailable")
    entry = EntryAssets()
    entry.feed(get("/")[1].decode())
    if not entry.modules or not entry.styles:
        raise ValueError("Entrypoint missing module or stylesheet")
    for paths, kind in [(entry.modules, "javascript"), (entry.styles, "text/css")]:
        for path in paths:
            mime, body = get(path)
            if kind not in mime or not body:
                raise ValueError("Missing built asset " + path)
    for path, heading in [
        ("/docs/JUDGE_GUIDE.md", b"Judge"),
        ("/docs/RESEARCH-STUDIO.md", b"Operator and cohort transactions"),
        ("/docs/agents/RESEARCH-STACK-IMPLEMENTATION-PLAN.md", b"EnsembleLP research and multichain implementation plan"),
        ("/docs/agents/NEXT-ENHANCEMENTS-CODING-GUIDE.md", b"EnsembleLP next enhancements and coding-agent guide"),
    ]:
        mime, content = get(path)
        if "text/html" not in mime or heading not in content:
            raise ValueError("Missing published guide " + path)


def fetch(url):
    with urlopen(url, timeout=12) as response:
        return response.headers.get_content_type(), response.read()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("origin")
    parser.add_argument("revision")
    parser.add_argument("--wait-seconds", type=int, default=180)
    args = parser.parse_args()
    deadline = time.monotonic() + args.wait_seconds
    while True:
        try:
            check(args.origin, args.revision, fetch)
            print("Verified hosted wallet demo at revision", args.revision)
            return
        except (ValueError, OSError):
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise
            time.sleep(min(remaining, 4))


if __name__ == "__main__":
    main()
