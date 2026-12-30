"""Command line: reon PAGE.html | reon - (stdin) | reon --url https://example.org"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.request

from reon.model import assess

USER_AGENT = "reon/1.0 (+https://github.com/repertwave/reon)"


def _fetch(url: str) -> str:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=20) as response:
        raw = response.read(2_000_000)
        charset = response.headers.get_content_charset() or "utf-8"
    return raw.decode(charset, errors="replace")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="reon", description="Does a website look outdated or modern? (REON 1.0)"
    )
    parser.add_argument("page", nargs="?", help="HTML file, or - for stdin")
    parser.add_argument("--url", help="fetch one page yourself and assess it")
    parser.add_argument("--json", action="store_true", help="print JSON")
    args = parser.parse_args(argv)
    if args.url:
        html = _fetch(args.url)
    elif args.page == "-":
        html = sys.stdin.read()
    elif args.page:
        with open(args.page, encoding="utf-8", errors="replace") as handle:
            html = handle.read()
    else:
        parser.print_help()
        return 2
    result = assess(html)
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=1))
        return 0
    probs = result["probabilities"]
    print(
        f"{result['verdict'] or 'no confident verdict'}  "
        f"(outdated {probs['outdated']:.0%}, modern {probs['modern']:.0%})"
    )
    for reason in result["reasons"]:
        print("  -", reason)
    return 0


if __name__ == "__main__":
    sys.exit(main())
