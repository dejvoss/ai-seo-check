# ai-seo-check

A small, read-only command-line tool that checks whether an online store is set
up to be found by AI answers, mainly ChatGPT search and Google's AI features.

It does not guarantee that a store will be recommended. It flags the technical
things that get in the way, so you know what to fix first. Everything it reports
is based on public documentation from OpenAI, Google and Shopify (see Sources).

## What it checks

- **AI crawlers in robots.txt** - whether `OAI-SearchBot`, `GPTBot` or
  `Google-Extended` are blocked. A store that blocks `OAI-SearchBot` is left out
  of ChatGPT's search answers.
- **Sitemap** - whether a sitemap is declared or reachable.
- **Homepage basics** - `<title>` and meta description.
- **Product structured data** - whether a product page has `Product` JSON-LD
  with a price and availability that machines can read.

## Install

No third-party dependencies. You need Python 3.9 or newer.

```bash
git clone https://github.com/dejvoss/ai-seo-check
cd ai-seo-check
```

## Usage

```bash
python ai_seo_check.py https://example.com
python ai_seo_check.py https://example.com --product https://example.com/products/ring
```

Example output:

```
Checking https://example.com

[ OK ]   OAI-SearchBot is not blocked
[ OK ]   GPTBot is not blocked
[FAIL] Google-Extended is blocked in robots.txt
[ OK ]   sitemap found
[ OK ]   <title> present
[WARN]   meta description missing
[ OK ]   Product JSON-LD found
[ OK ]   price present in structured data
[WARN]   availability missing in structured data

This is a starting point, not a guarantee. See the README.
```

## How to read the result

`[FAIL]` is something that actively keeps you out of AI answers, like a blocked
crawler. `[WARN]` is something worth improving. `[ OK ]` means that one check
passed, not that you will be recommended.

Structured data is not strictly required for Google's AI answers, but Google
recommends it and ChatGPT uses product metadata, so it is worth having.

## Sources

- OpenAI, Overview of OpenAI crawlers: https://developers.openai.com/api/docs/bots
- OpenAI, Shopping with ChatGPT search: https://help.openai.com/en/articles/11128490
- Google, Optimizing for AI features: https://developers.google.com/search/docs/fundamentals/ai-optimization-guide
- Shopify, ChatGPT shopping: https://www.shopify.com/blog/chatgpt-shopping

These rules change often. Check the sources before relying on a result.

## License

MIT. See LICENSE.

---

Built by Dawid Osiecki. I automate business processes and work on SEO and AI
search visibility. More at https://deos.work
