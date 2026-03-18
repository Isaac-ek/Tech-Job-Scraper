"""Dynamic site scraping utilities (Jobberman, LinkedIn-style pages).

This module is optional and demonstrates how you *would* scrape
JavaScript-heavy Nigerian job boards using Playwright. It is kept
separate from the static HTML scraper so that the core project
still runs with just `requests` + `BeautifulSoup`.

To enable:
    pip install playwright
    playwright install chromium
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional

from .config import JobBoardConfig

try:
    from playwright.sync_api import sync_playwright
except Exception:  # pragma: no cover - optional dependency
    sync_playwright = None  # type: ignore[assignment]


@dataclass
class DynamicJobPosting:
    source: str
    title: str
    company: Optional[str]
    location: Optional[str]
    link: Optional[str]
    description: Optional[str]


def scrape_dynamic_board(config: JobBoardConfig) -> List[DynamicJobPosting]:
    """Scrape a JavaScript-heavy job board using Playwright.

    This is intentionally simple and may need selector updates if
    Jobberman/LinkedIn change their markup. The goal is to show a
    modern ingestion pattern, not to perfectly mirror production bots.
    """
    if sync_playwright is None:
        raise RuntimeError(
            "Playwright is not installed. Run `pip install playwright` "
            "and `playwright install chromium` to enable dynamic scraping."
        )

    postings: List[DynamicJobPosting] = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={"width": 1280, "height": 720})
        page = context.new_page()

        for url in config.search_urls:
            page.goto(url, wait_until="networkidle")
            # Example selectors; adjust to real site as needed.
            cards = page.query_selector_all("article, div.job-card")
            for card in cards:
                title_el = card.query_selector("h3 a, h2 a")
                if not title_el:
                    continue
                title = (title_el.inner_text() or "").strip()
                link = title_el.get_attribute("href")
                if link and link.startswith("/"):
                    link = f"{config.base_url}{link}"

                company_el = card.query_selector(".company, .job-company")
                company = company_el.inner_text().strip() if company_el else None

                location_el = card.query_selector(".location")
                location = location_el.inner_text().strip() if location_el else None

                desc_el = card.query_selector(".description, p")
                description = desc_el.inner_text().strip() if desc_el else None

                postings.append(
                    DynamicJobPosting(
                        source=config.name,
                        title=title,
                        company=company,
                        location=location,
                        link=link,
                        description=description,
                    )
                )

        browser.close()

    return postings

