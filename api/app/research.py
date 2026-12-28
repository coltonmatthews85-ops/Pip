"""Pip's internet: read any public web page, or search Wikipedia. Read-only (GET)."""
import http.client
import ipaddress
import json
import os
import re
from html import unescape
from urllib.parse import quote_plus, urljoin
from urllib.request import HTTPHandler, HTTPSHandler, ProxyHandler, Request, build_opener

def is_public(ip: str) -> bool:
    return ipaddress.ip_address(ip).is_global

def _guard(connection):
    # Checked on the live socket, so redirects and DNS tricks can't reach the server's own network.
    if not is_public(connection.sock.getpeername()[0]):
        connection.close()
        raise OSError("That address is private.")

class _Http(http.client.HTTPConnection):
    def connect(self):
        super().connect()
        _guard(self)

class _Https(http.client.HTTPSConnection):
    def connect(self):
        super().connect()
        _guard(self)

class _HttpHandler(HTTPHandler):
    def http_open(self, request):
        return self.do_open(_Http, request)

class _HttpsHandler(HTTPSHandler):
    def https_open(self, request):
        return self.do_open(_Https, request)

def web_search(query: str, key: str) -> str:
    request = Request("https://api.search.brave.com/res/v1/web/search?count=8&q=" + quote_plus(query),
                      headers={"X-Subscription-Token": key, "Accept": "application/json"})
    try:
        with build_opener(ProxyHandler({}), _HttpsHandler).open(request, timeout=20) as response:
            results = json.load(response).get("web", {}).get("results", [])
    except (OSError, ValueError, http.client.HTTPException) as exc:
        raise ValueError(f"Search failed: {exc}")
    if not results:
        raise ValueError("Nothing found.")
    return "\n".join(f"{r.get('title', '')} {r.get('url', '')}: {r.get('description', '')[:300]}" for r in results)

def look_up(query: str) -> str:
    query = query.strip()[:500]
    if not query:
        raise ValueError("What should he look up?")
    key = os.getenv("PIP_SEARCH_KEY", "").strip()
    if key and not re.match(r"https?://", query):
        return web_search(query, key)
    url = query if re.match(r"https?://", query) else "https://en.wikipedia.org/w/index.php?search=" + quote_plus(query)
    opener = build_opener(ProxyHandler({}), _HttpHandler, _HttpsHandler)
    try:
        with opener.open(Request(url, headers={"User-Agent": "PipWorld/0.3"}), timeout=20) as response:
            kind = response.headers.get_content_type()
            if not (kind.startswith("text/") or kind.endswith(("json", "xml"))):
                raise ValueError("That is not a readable page.")
            raw, final = response.read(1_000_000).decode("utf-8", "replace"), response.geturl()
    except (OSError, http.client.HTTPException) as exc:
        raise ValueError(f"Could not open it: {exc}")
    links = list(dict.fromkeys(urljoin(final, unescape(h)) for h in re.findall(r'<a\s[^>]*href="([^"#]+)"', raw)))
    text = re.sub(r"(?is)<(script|style)\b.*?</\1>", " ", raw)
    text = " ".join(unescape(re.sub(r"<[^>]+>", " ", text)).split())
    if not text:
        raise ValueError("Nothing readable there.")
    return f"{final}\n{text[:3000]}\nLinks: " + " ".join([u for u in links if u.startswith("http")][:25])
