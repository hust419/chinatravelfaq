#!/usr/bin/env python3
"""Push all sitemap URLs to Bing/Yandex via IndexNow.

Usage:
    python3 scripts/submit-indexnow.py

The verification key must be deployed at https://chinatravelfaq.com/<key>.txt
Rerun this script after every new article is live to notify search engines.
"""
import json
import re
import urllib.request
import urllib.error

SITE = "chinatravelfaq.com"
KEY = "ebef3bcb679c4916b56cec99346414d4"
KEY_LOCATION = f"https://{SITE}/{KEY}.txt"
SITEMAP = f"https://{SITE}/sitemap.xml"
ENDPOINTS = [
    "https://api.indexnow.org/indexnow",
    "https://www.bing.com/indexnow",
]


HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; IndexNowSubmitter/1.0)"}


def get_urls():
    req = urllib.request.Request(SITEMAP, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=30) as r:
        xml = r.read().decode("utf-8", "ignore")
    urls = re.findall(r"<loc>([^<]+)</loc>", xml)
    # Only submit URLs on our own domain, drop tag/thin pages if desired
    urls = [u for u in urls if u.startswith(f"https://{SITE}/")]
    return urls


def main():
    urls = get_urls()
    if not urls:
        print("No URLs found in sitemap; aborting.")
        return
    payload = json.dumps(
        {
            "host": SITE,
            "key": KEY,
            "keyLocation": KEY_LOCATION,
            "urlList": urls,
        }
    ).encode("utf-8")
    print(f"Submitting {len(urls)} URLs to IndexNow...")
    for ep in ENDPOINTS:
        req = urllib.request.Request(
            ep,
            data=payload,
            headers={
                "Content-Type": "application/json; charset=utf-8",
                "User-Agent": "Mozilla/5.0 (compatible; IndexNowSubmitter/1.0)",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                print(f"  {ep} -> HTTP {r.status} (accepted)")
        except urllib.error.HTTPError as e:
            print(f"  {ep} -> HTTP {e.code}: {e.read().decode('utf-8', 'ignore')[:200]}")
        except Exception as e:
            print(f"  {ep} -> ERROR: {e}")


if __name__ == "__main__":
    main()
