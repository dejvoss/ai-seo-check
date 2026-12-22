"""ai-seo-check: quick, read-only checks for whether an online store is set up
to be found by AI answers (ChatGPT search) and Google's AI features.

It does not guarantee a store will be recommended. It flags the technical
things that get in the way. Based on public docs from OpenAI, Google and
Shopify (see README).

Usage:
    python ai_seo_check.py https://example.com
    python ai_seo_check.py https://example.com --product https://example.com/products/ring
"""
from __future__ import annotations
import argparse
import json
import re
import sys
from urllib.parse import urljoin, urlparse
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError

UA = "ai-seo-check/1.0 (+https://github.com/dejvoss/ai-seo-check)"
AI_BOTS = ("OAI-SearchBot", "GPTBot", "Google-Extended")


def fetch(url: str, timeout: int = 15) -> tuple[int, str]:
    req = Request(url, headers={"User-Agent": UA})
    try:
        with urlopen(req, timeout=timeout) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except HTTPError as e:
        return e.code, ""
    except (URLError, ValueError, TimeoutError):
        return 0, ""


def parse_robots(text: str) -> dict[str, list[str]]:
    """Return {user_agent_lower: [disallow paths]}."""
    groups: dict[str, list[str]] = {}
    current: list[str] = []
    for line in text.splitlines():
        line = line.split("#", 1)[0].strip()
        if not line or ":" not in line:
            continue
        field, _, value = line.partition(":")
        field = field.strip().lower()
        value = value.strip()
        if field == "user-agent":
            current = groups.setdefault(value.lower(), [])
        elif field == "disallow" and current is not None:
            current.append(value)
    return groups


def bot_blocked(groups: dict[str, list[str]], bot: str) -> bool:
    for key in (bot.lower(), "*"):
        if key in groups and any(d == "/" for d in groups[key]):
            return True
    return False


def find_jsonld(html: str) -> list[dict]:
    out = []
    for m in re.finditer(
        r'<script[^>]+type=["\']application/ld\+json["\'][^>]*>(.*?)</script>',
        html, re.I | re.S,
    ):
        try:
            data = json.loads(m.group(1).strip())
        except json.JSONDecodeError:
            continue
        out.extend(data if isinstance(data, list) else [data])
    return out


def has_type(node: dict, wanted: str) -> bool:
    t = node.get("@type", "")
    types = t if isinstance(t, list) else [t]
    return any(wanted.lower() == str(x).lower() for x in types)


def check(url: str, product: str | None) -> int:
    if not urlparse(url).scheme:
        url = "https://" + url
    origin = "{0.scheme}://{0.netloc}".format(urlparse(url))
    ok, warn, bad = "[ OK ]", "[WARN]", "[FAIL]"
    print(f"Checking {origin}\n")

    # 1. robots.txt and AI crawlers
    status, robots = fetch(urljoin(origin, "/robots.txt"))
    if status == 0:
        print(f"{warn} robots.txt could not be fetched")
        groups = {}
    elif status == 404:
        print(f"{ok}   no robots.txt (nothing is blocked)")
        groups = {}
    else:
        groups = parse_robots(robots)
        for bot in AI_BOTS:
            if bot_blocked(groups, bot):
                print(f"{bad} {bot} is blocked in robots.txt")
            else:
                print(f"{ok}   {bot} is not blocked")

    # 2. sitemap
    has_sitemap = bool(re.search(r"(?mi)^sitemap:", robots)) or \
        fetch(urljoin(origin, "/sitemap.xml"))[0] == 200
    print(f"{ok if has_sitemap else warn}   sitemap "
          f"{'found' if has_sitemap else 'not found'}")

    # 3. homepage title and description
    status, home = fetch(url)
    if status == 200:
        title = re.search(r"<title[^>]*>(.*?)</title>", home, re.I | re.S)
        desc = re.search(r'<meta[^>]+name=["\']description["\'][^>]+'
                         r'content=["\'](.*?)["\']', home, re.I | re.S)
        print(f"{ok if title else warn}   <title> "
              f"{'present' if title else 'missing'}")
        print(f"{ok if desc else warn}   meta description "
              f"{'present' if desc else 'missing'}")
    else:
        print(f"{warn} homepage returned status {status}")

    # 4. product structured data
    if product:
        status, phtml = fetch(product)
        prod = next((n for n in find_jsonld(phtml) if has_type(n, "Product")),
                    None)
        if not prod:
            print(f"{bad} no Product JSON-LD on the product page")
        else:
            offers = prod.get("offers", {})
            offers = offers[0] if isinstance(offers, list) and offers else offers
            price = offers.get("price") if isinstance(offers, dict) else None
            avail = offers.get("availability") if isinstance(offers, dict) else None
            print(f"{ok}   Product JSON-LD found")
            print(f"{ok if price else warn}   price "
                  f"{'present' if price else 'missing'} in structured data")
            print(f"{ok if avail else warn}   availability "
                  f"{'present' if avail else 'missing'} in structured data")
    else:
        print(f"{warn} no --product URL given, skipped structured-data check")

    print("\nThis is a starting point, not a guarantee. See the README.")
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Quick AI-search readiness checks "
                                            "for an online store.")
    p.add_argument("url", help="store URL, e.g. https://example.com")
    p.add_argument("--product", help="a product page URL to check for "
                                     "structured data")
    args = p.parse_args(argv)
    return check(args.url, args.product)


if __name__ == "__main__":
    raise SystemExit(main())
