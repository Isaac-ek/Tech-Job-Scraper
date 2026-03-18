"""Basic configuration for the Nigeria Tech Job Scraper."""

from dataclasses import dataclass
from typing import List


@dataclass
class JobBoardConfig:
    name: str
    base_url: str
    search_urls: List[str]


NIGERIA_JOB_BOARDS: List[JobBoardConfig] = [
    JobBoardConfig(
        name="MyJobMag",
        base_url="https://www.myjobmag.com",
        search_urls=[
            "https://www.myjobmag.com/search/jobs?q=software+developer&location=nigeria",
            "https://www.myjobmag.com/search/jobs?q=data+analyst&location=nigeria",
        ],
    ),
    JobBoardConfig(
        name="Jobberman",
        base_url="https://www.jobberman.com",
        search_urls=[
            "https://www.jobberman.com/jobs?query=software&location=nigeria",
            "https://www.jobberman.com/jobs?query=data&location=nigeria",
        ],
    ),
    # LinkedIn is intentionally not scraped directly due to stricter anti-bot and ToS constraints.
]

