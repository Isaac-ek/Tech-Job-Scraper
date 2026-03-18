"""Scraping utilities for Nigerian tech job postings.

The scraping selectors here are intentionally simple and may need
small tweaks if any job board changes its HTML. The idea is to
demonstrate a realistic data engineering pipeline rather than to
perfectly mirror each site's structure over time.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional, Sequence

import requests
from bs4 import BeautifulSoup
from urllib.parse import quote_plus

from .config import JobBoardConfig, NIGERIA_JOB_BOARDS


HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9",
}


@dataclass
class JobPosting:
    source: str
    title: str
    company: Optional[str]
    location: Optional[str]
    link: Optional[str]
    description: Optional[str]


def fetch_html(url: str, timeout: int = 15) -> Optional[str]:
    try:
        resp = requests.get(url, headers=HEADERS, timeout=timeout)
        print(f"[fetch_html] GET {url} -> {resp.status_code}")
        if resp.status_code != 200:
            return None
        return resp.text
    except Exception as exc:
        print(f"[fetch_html:error] {url}: {exc}")
        return None


def parse_myjobmag(html: str, config: JobBoardConfig) -> List[JobPosting]:
    soup = BeautifulSoup(html, "html.parser")
    postings: List[JobPosting] = []
    seen_links: set[str] = set()

    # Fallback, selector-agnostic strategy: grab anchors that look like job links.
    for a in soup.find_all("a", href=True):
        title = a.get_text(strip=True)
        href = a["href"]
        if not title or len(title) < 8:
            continue
        if "job" not in href:
            continue

        link = href
        if link.startswith("/"):
            link = f"{config.base_url}{link}"

        if link in seen_links:
            continue
        seen_links.add(link)

        postings.append(
            JobPosting(
                source=config.name,
                title=title,
                company=None,
                location=None,
                link=link,
                description=None,
            )
        )

    return postings


def parse_jobberman(html: str, config: JobBoardConfig) -> List[JobPosting]:
    soup = BeautifulSoup(html, "html.parser")
    postings: List[JobPosting] = []
    seen_links: set[str] = set()

    for a in soup.find_all("a", href=True):
        title = a.get_text(strip=True)
        href = a["href"]
        if not title or len(title) < 8:
            continue
        # Jobberman job links usually live under /jobs/ or /listing/
        if "jobs" not in href and "listing" not in href and "job" not in href:
            continue

        link = href
        if link.startswith("/"):
            link = f"{config.base_url}{link}"

        if link in seen_links:
            continue
        seen_links.add(link)

        postings.append(
            JobPosting(
                source=config.name,
                title=title,
                company=None,
                location=None,
                link=link,
                description=None,
            )
        )

    return postings


def scrape_board(config: JobBoardConfig) -> List[JobPosting]:
    all_postings: List[JobPosting] = []

    for url in config.search_urls:
        html = fetch_html(url)
        if not html:
            continue

        if config.name == "MyJobMag":
            all_postings.extend(parse_myjobmag(html, config))
        elif config.name == "Jobberman":
            all_postings.extend(parse_jobberman(html, config))

    return all_postings


def scrape_all_boards(job_boards: Optional[List[JobBoardConfig]] = None) -> List[JobPosting]:
    configs = job_boards if job_boards is not None else NIGERIA_JOB_BOARDS
    postings: List[JobPosting] = []
    for cfg in configs:
        postings.extend(scrape_board(cfg))
    return postings


def build_job_boards_for_query(job_title: str, location: str) -> List[JobBoardConfig]:
    """Construct search URLs for a given title/location pair."""
    q = quote_plus(job_title.strip()) or "software+developer"
    loc = quote_plus(location.strip() or "nigeria")

    # These patterns follow how the sites build search URLs as of 2026.
    myjobmag_url = f"https://www.myjobmag.com/search/jobs?q={q}&l={loc}"
    jobberman_url = f"https://www.jobberman.com/jobs?q={q}&l={loc}"

    return [
        JobBoardConfig(
            name="MyJobMag",
            base_url="https://www.myjobmag.com",
            search_urls=[myjobmag_url],
        ),
        JobBoardConfig(
            name="Jobberman",
            base_url="https://www.jobberman.com",
            search_urls=[jobberman_url],
        ),
    ]


def enrich_with_descriptions(
    postings: Sequence[JobPosting],
    *,
    max_detail_pages: int = 60,
) -> List[JobPosting]:
    """Follow job links to fetch full job descriptions (deep dive step)."""
    enriched: List[JobPosting] = []
    count = 0

    for p in postings:
        if not p.link or count >= max_detail_pages:
            enriched.append(p)
            continue

        html = fetch_html(p.link)
        if not html:
            enriched.append(p)
            continue

        soup = BeautifulSoup(html, "html.parser")
        # Try common containers for job content
        main = soup.select_one(
            ".job-details, .job-detail, article, main, .content, .job-description"
        )
        text = main.get_text(" ", strip=True) if main else None

        enriched.append(
            JobPosting(
                source=p.source,
                title=p.title,
                company=p.company,
                location=p.location,
                link=p.link,
                description=text or p.description,
            )
        )
        count += 1

    return enriched


def scrape_for_query(job_title: str, location: str) -> List[JobPosting]:
    """High-level helper used by the API: build URLs, scrape, then deep-dive."""
    boards = build_job_boards_for_query(job_title, location)
    postings = scrape_all_boards(boards)
    if not postings:
        return []
    return enrich_with_descriptions(postings)

