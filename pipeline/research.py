"""Stage 1 — Research: search the web (free, no API key) and extract article text.

Uses DuckDuckGo via the `ddgs` package: general web search for curriculum
channels, news search (restricted to the past week) for news-mode channels.
`trafilatura` extracts clean article text, capped per source to keep LLM
input costs minimal.
"""
import re
from dataclasses import dataclass

import trafilatura
from ddgs import DDGS

from channels import Channel
from config import MAX_CHARS_PER_SOURCE, MAX_SOURCES

# Social media, event, and promo platforms — never useful as lesson sources.
BLOCKED_DOMAINS = (
    "pinterest.", "tiktok.com", "linkedin.com", "facebook.com",
    "instagram.com", "youtube.com", "x.com", "twitter.com",
    "eventbrite.", "quora.com", "medium.com/tag", "amazon.",
)


@dataclass
class Source:
    title: str
    url: str
    text: str
    date: str = ""


def _search(topic: str, channel: Channel, num_results: int = 20) -> list[dict]:
    query = f"{topic} {channel.search_suffix}".strip()
    with DDGS() as ddgs:
        if channel.news_mode:
            # timelimit="w" = past week, keeps briefings fresh
            return list(ddgs.news(query, timelimit="w", max_results=num_results))
        return list(ddgs.text(query, max_results=num_results))


def _url_of(r: dict) -> str:
    # ddgs.text() uses "href"; ddgs.news() uses "url"
    return r.get("href") or r.get("url") or ""


def _on_site(url: str, sites: tuple) -> bool:
    """Match whole site names, so "x.com" does not also match "vox.com".

    An entry ending in a dot ("amazon.") matches every country version.
    """
    return any(
        re.match(rf"https?://([^/?#]*\.)?{re.escape(site)}" + ("" if site.endswith(".") else r"([/?#:]|$)"), url, re.I)
        for site in sites
    )


def _rank(results: list[dict], channel: Channel) -> list[dict]:
    """Drop blocked domains; channel's preferred domains first otherwise."""
    results = [r for r in results if not _on_site(_url_of(r), BLOCKED_DOMAINS)]

    def score(r: dict) -> int:
        return 0 if _on_site(_url_of(r), channel.preferred_domains) else 1

    return sorted(results, key=score)


def _fetch_text(url: str) -> str | None:
    try:
        downloaded = trafilatura.fetch_url(url)
        if not downloaded:
            return None
        text = trafilatura.extract(downloaded, include_comments=False)
        return text.strip() if text else None
    except Exception:
        return None


def gather_sources(topic: str, channel: Channel) -> list[Source]:
    """Search, rank, and fetch up to MAX_SOURCES readable articles."""
    mode = "recent news" if channel.news_mode else "the web"
    print(f"  Searching {mode} for: {topic}")
    results = _rank(_search(topic, channel), channel)

    sources: list[Source] = []
    for r in results:
        if len(sources) >= MAX_SOURCES:
            break
        url = _url_of(r)
        text = _fetch_text(url)
        if text and len(text) > 500:  # skip thin/blocked pages
            sources.append(Source(
                title=r.get("title", url),
                url=url,
                text=text[:MAX_CHARS_PER_SOURCE],
                date=r.get("date", ""),
            ))
            print(f"  [ok] {url}")
        else:
            print(f"  [skip] {url}")
    return sources
