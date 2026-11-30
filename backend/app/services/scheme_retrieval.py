"""Free, source-first discovery of Indian government scheme information.

Search uses DuckDuckGo's public HTML endpoint (no API key). Results are filtered
to Indian government domains first; institutional sources are a fallback only.
Fetched pages are treated as untrusted data and are never executed.
"""
from __future__ import annotations

import ipaddress
import re
import socket
import time
from datetime import UTC, datetime
from html.parser import HTMLParser
from threading import Lock
from urllib.parse import parse_qs, unquote, urljoin, urlparse

import httpx
import pymupdf

SEARCH_URL = "https://html.duckduckgo.com/html/"
SEARCH_TIMEOUT = 8.0
PAGE_TIMEOUT = 7.0
MAX_SEARCH_RESULTS = 8
MAX_FETCHED_SOURCES = 3
MAX_PAGE_CHARS = 4000
CACHE_TTL_SECONDS = 4 * 60 * 60
_FAILURE_TTL_SECONDS = 5 * 60
_CACHE: dict[str, tuple[float, list[dict]]] = {}
_CACHE_LOCK = Lock()

_SCHEME_TERMS = re.compile(
    r"\b(scheme|yojana|scholarships?|fellowships?|pension|subsidy|benefit|"
    r"government|sarkari|eligib|application|apply|deadline|documents|"
    r"financial assistance|welfare|kanyashree|lakshmir|svmcm|pm.?kisan|"
    r"ayushman|nsp|post.?matric|pre.?matric|sc.?st|obc|ews|widow|farmer)\b",
    re.I,
)


def sanitize_search_query(text: str) -> str:
    """Remove personal attributes and identifiers before any external search request."""
    value = text or ""

    # Contact details and direct identifiers.
    value = re.sub(r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}", " ", value)
    value = re.sub(r"(?<!\d)(?:\+?91[\s-]?)?[6-9]\d{9}(?!\d)", " ", value)
    value = re.sub(r"\b\d{4}[- ]?\d{4}[- ]?\d{4}\b", " ", value)
    value = re.sub(r"\b[A-Z]{5}\d{4}[A-Z]\b", " ", value, flags=re.I)

    # Age, gender and category are personal eligibility attributes, not search intent.
    value = re.sub(
        r"\b(?:i am|i'm|my age is|age is|aged)\s+\d{1,3}"
        r"(?:\s*[- ]?years?\s*old)?\b",
        " ", value, flags=re.I,
    )
    value = re.sub(
        r"\b(?:female|male|woman|man|girl|boy|non[- ]binary|transgender)\b",
        " ", value, flags=re.I,
    )
    value = re.sub(
        r"\b(?:obc(?:[- ]ncl)?|sc|st|ews|scheduled caste|scheduled tribe|"
        r"general category|minority category)\b",
        " ", value, flags=re.I,
    )

    # Personal/household income amounts, including Indian comma grouping.
    value = re.sub(
        r"\b(?:(?:my|our)\s+)?(?:(?:family|household)\s+)?(?:annual\s+)?income"
        r"(?:\s+is|\s+of|\s*:)?\s*(?:₹|rs\.?|inr)?\s*"
        r"[\d,]+(?:\.\d+)?"
        r"(?:\s*(?:rupees?|lakh|lac|lakhs|crore|per\s+(?:year|annum)|"
        r"annually|a\s+year))?",
        " ", value, flags=re.I,
    )

    # Identifiers and personal contact/address fields; remove their values too.
    value = re.sub(
        r"\b(?:aadhaar|aadhar|pan(?:\s+card)?|voter\s+id|"
        r"passport|bank\s+account|account\s+number|ifsc|"
        r"mobile\s+number|phone\s+number|date\s+of\s+birth|dob|"
        r"my\s+name\s+is|email|e-mail|address|residing\s+at|"
        r"living\s+at)\b[^,;.!?]*",
        " ", value, flags=re.I,
    )
    # Standalone long numeric strings are likely account/ID references, not scheme terms.
    value = re.sub(r"(?<!\d)\d{8,18}(?!\d)", " ", value)
    value = re.sub(r"\s+", " ", value).strip()
    return value[:500]

def should_retrieve(text: str) -> bool:
    return bool(_SCHEME_TERMS.search(text or ""))


def _normalise_url(raw: str) -> str | None:
    value = unquote(raw.strip())
    parsed = urlparse(value)
    if parsed.netloc.lower() in {"duckduckgo.com", "www.duckduckgo.com"}:
        target = parse_qs(parsed.query).get("uddg", [])
        if target:
            value = target[0]
            parsed = urlparse(value)
    elif parsed.netloc.lower() in {"google.com", "www.google.com"} and parsed.path == "/url":
        params = parse_qs(parsed.query)
        target = params.get("q", []) or params.get("url", [])
        if target:
            value = target[0]
            parsed = urlparse(value)
    if parsed.scheme != "https" or not parsed.hostname:
        return None
    host = parsed.hostname.lower().rstrip(".")
    try:
        ipaddress.ip_address(host)
        return None
    except ValueError:
        pass
    if host == "localhost" or host.endswith((".localhost", ".local", ".internal")):
        return None
    return parsed._replace(fragment="").geturl()


def _domain_tier(url: str) -> int:
    host = (urlparse(url).hostname or "").lower()
    if host.endswith((".gov.in", ".nic.in", ".gov")) or host in {
        "india.gov.in", "myScheme.gov.in".lower(), "scholarships.gov.in",
        "pmkisan.gov.in", "pmjay.gov.in",
    }:
        return 1
    if host.endswith((".ac.in", ".edu.in")):
        return 2
    return 99


class _SearchParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.results: list[dict] = []
        self._anchor: dict | None = None
        self._snippet: dict | None = None

    def handle_starttag(self, tag: str, attrs):
        attrs = dict(attrs)
        classes = set((attrs.get("class") or "").split())
        if tag == "a" and "result__a" in classes:
            self._anchor = {"href": attrs.get("href", ""), "title": ""}
        if "result__snippet" in classes:
            self._snippet = {"text": ""}

    def handle_data(self, data: str):
        if self._anchor is not None:
            self._anchor["title"] += data
        if self._snippet is not None:
            self._snippet["text"] += data

    def handle_endtag(self, tag: str):
        if tag == "a" and self._anchor is not None:
            self.results.append(self._anchor)
            self._anchor = None
        if self._snippet is not None and tag in {"a", "div", "td"}:
            if self.results:
                self.results[-1]["snippet"] = self._snippet["text"].strip()
            self._snippet = None


class _GoogleParser(HTMLParser):
    """Extract external links from Google result anchors; domain filtering happens later."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.results: list[dict] = []
        self._anchor: dict | None = None

    def handle_starttag(self, tag: str, attrs):
        if tag == "a":
            attrs = dict(attrs)
            href = attrs.get("href", "")
            if href:
                self._anchor = {"href": href, "title": ""}

    def handle_data(self, data: str):
        if self._anchor is not None:
            self._anchor["title"] += data

    def handle_endtag(self, tag: str):
        if tag == "a" and self._anchor is not None:
            title = self._anchor["title"].strip()
            if title:
                self.results.append(self._anchor)
            self._anchor = None


class _TextParser(HTMLParser):
    SKIP = {"script", "style", "noscript", "svg", "nav", "footer", "header"}
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self.skip = 0

    def handle_starttag(self, tag: str, attrs):
        if tag in self.SKIP:
            self.skip += 1

    def handle_endtag(self, tag: str):
        if tag in self.SKIP and self.skip:
            self.skip -= 1
        elif tag in {"p", "li", "h1", "h2", "h3", "tr", "br"} and not self.skip:
            self.parts.append("\n")

    def handle_data(self, data: str):
        if not self.skip:
            text = re.sub(r"\s+", " ", data).strip()
            if text:
                self.parts.append(text)

    def text(self) -> str:
        value = re.sub(r"[ \t]+", " ", " ".join(self.parts))
        value = re.sub(r"\n\s*\n+", "\n", value)
        return value.strip()[:MAX_PAGE_CHARS]


def _public_host(url: str) -> bool:
    host = urlparse(url).hostname or ""
    try:
        addresses = socket.getaddrinfo(host, 443, type=socket.SOCK_STREAM)
    except OSError:
        return False
    return bool(addresses) and all(
        not (ipaddress.ip_address(row[4][0]).is_private
             or ipaddress.ip_address(row[4][0]).is_loopback
             or ipaddress.ip_address(row[4][0]).is_link_local
             or ipaddress.ip_address(row[4][0]).is_reserved)
        for row in addresses
    )


async def _get(client: httpx.AsyncClient, url: str, timeout: float) -> httpx.Response | None:
    current = _normalise_url(url)
    for _ in range(4):
        if not current or _domain_tier(current) == 99 or not _public_host(current):
            return None
        try:
            response = await client.get(current, timeout=timeout, follow_redirects=False)
        except httpx.HTTPError:
            return None
        if response.status_code in {301, 302, 303, 307, 308}:
            location = response.headers.get("location")
            if not location:
                return None
            current = _normalise_url(urljoin(current, location))
            continue
        if response.status_code >= 400:
            return None
        return response
    return None


async def retrieve(query: str, *, transport: httpx.AsyncBaseTransport | None = None) -> list[dict]:
    """Return a small set of retrieved scheme sources, or [] on any retrieval failure."""
    original = re.sub(r"\s+", " ", (query or "")).strip()[:12000]
    if not original or not should_retrieve(original):
        return []
    # Privacy boundary: only this sanitized value may enter cache keys or provider params.
    clean = sanitize_search_query(original)
    if not clean:
        return []
    key = clean.lower()
    now = time.monotonic()
    with _CACHE_LOCK:
        cached = _CACHE.get(key)
        if cached and cached[0] > now:
            return [dict(item) for item in cached[1]]

    results: list[dict] = []
    try:
        async with httpx.AsyncClient(
            headers={"User-Agent": "FormSathi/1.0 (public-benefit information; contact: support@formsathi.in)",
                     "Accept": "text/html,application/xhtml+xml"},
            timeout=SEARCH_TIMEOUT,
            trust_env=False,
            transport=transport,
        ) as client:
            search_response = await client.get(
                SEARCH_URL,
                params={"q": f"{clean} India government official scheme eligibility site:gov.in OR site:nic.in"},
                timeout=SEARCH_TIMEOUT,
            )
            candidates = []
            seen = set()

            def collect(rows):
                for row in rows[:MAX_SEARCH_RESULTS]:
                    url = _normalise_url(row.get("href", ""))
                    tier = _domain_tier(url) if url else 99
                    if not url or url in seen or tier == 99:
                        continue
                    seen.add(url)
                    candidates.append({
                        "title": re.sub(r"\\s+", " ", row.get("title", "")).strip()[:180],
                        "url": url,
                        "snippet": re.sub(r"\\s+", " ", row.get("snippet", "")).strip()[:700],
                        "tier": tier,
                    })

            if search_response.status_code < 400:
                parser = _SearchParser()
                parser.feed(search_response.text)
                collect(parser.results)

            if not candidates:
                # Second independent free search provider; no key or paid API required.
                try:
                    google_response = await client.get(
                        "https://www.google.com/search",
                        params={"q": f"{clean} India government official scheme site:gov.in OR site:nic.in", "num": "8"},
                        timeout=SEARCH_TIMEOUT,
                    )
                    if google_response.status_code < 400:
                        parser = _GoogleParser()
                        parser.feed(google_response.text)
                        collect(parser.results)
                except httpx.HTTPError:
                    pass

            if not candidates:
                # Institutional fallback is attempted only when neither provider finds
                # an official government result. General blogs and SEO sites are rejected.
                try:
                    fallback = await client.get(
                        SEARCH_URL,
                        params={"q": f"{clean} India scheme university institutional source site:ac.in OR site:edu.in"},
                        timeout=SEARCH_TIMEOUT,
                    )
                    if fallback.status_code < 400:
                        parser = _SearchParser()
                        parser.feed(fallback.text)
                        collect(parser.results)
                except httpx.HTTPError:
                    pass
            candidates.sort(key=lambda item: (item["tier"], not bool(item["snippet"])))
            for candidate in candidates[:MAX_FETCHED_SOURCES]:
                page_response = await _get(client, candidate["url"], PAGE_TIMEOUT)
                page_text = ""
                if page_response is not None:
                    content_type = page_response.headers.get("content-type", "").lower()
                    if "pdf" in content_type or candidate["url"].lower().endswith(".pdf"):
                        if len(page_response.content) <= 5_000_000:
                            try:
                                with pymupdf.open(stream=page_response.content, filetype="pdf") as pdf:
                                    page_text = "\\n".join(
                                        f"[Page {number}] {pdf[number - 1].get_text()}"
                                        for number in range(1, min(len(pdf), 6) + 1)
                                    )[:MAX_PAGE_CHARS]
                            except (pymupdf.FileDataError, ValueError, RuntimeError):
                                page_text = ""
                    elif "html" in content_type:
                        page_parser = _TextParser()
                        page_parser.feed(page_response.text[:500_000])
                        page_text = page_parser.text()
                excerpt = page_text or candidate["snippet"]
                if not excerpt:
                    continue
                results.append({
                    "title": candidate["title"] or urlparse(candidate["url"]).hostname,
                    "official_url": candidate["url"],
                    "description": candidate["snippet"] or excerpt[:500],
                    "excerpt": excerpt[:MAX_PAGE_CHARS],
                    "source_type": (
                        ("official_government_page" if page_text else "official_search_snippet")
                        if candidate["tier"] == 1
                        else ("institutional_page" if page_text else "institutional_search_snippet")
                    ),
                    "is_official": candidate["tier"] == 1,
                    "page_accessed": bool(page_text),
                    "retrieved_at": datetime.now(UTC).isoformat(),
                })
    except (httpx.HTTPError, ValueError, TypeError, OSError):
        results = []

    with _CACHE_LOCK:
        fresh_ttl = 20 * 60 if re.search(r"deadline|date|amount|rate|eligib|document|apply|application|renewal", clean, re.I) else CACHE_TTL_SECONDS
        _CACHE[key] = (time.monotonic() + (fresh_ttl if results else _FAILURE_TTL_SECONDS),
                       [dict(item) for item in results])
    return results


def clear_cache() -> None:
    with _CACHE_LOCK:
        _CACHE.clear()
