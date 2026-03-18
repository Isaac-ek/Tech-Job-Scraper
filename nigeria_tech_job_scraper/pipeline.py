"""End-to-end Nigeria Tech Job scraping & analysis pipeline.

This script ties together:
    1. Ingestion  -> scrape static job boards (and optionally dynamic ones)
    2. Transform  -> clean into a DataFrame and extract skills with regex
    3. Visualize  -> bar chart of top skills + category heatmap
"""

from __future__ import annotations

from typing import List

from . import analyzer
from .scraper import JobPosting, scrape_all_boards


def run_pipeline(max_skills: int = 5) -> None:
    print("📥 Ingestion: scraping Nigerian tech job boards (static HTML)...")
    postings: List[JobPosting] = scrape_all_boards()
    print(f"  -> collected {len(postings)} postings")
    if not postings:
        print("No postings scraped; check your internet connection or selectors.")
        return

    print("🧹 Transformation: normalizing into a DataFrame and extracting skills...")
    df = analyzer.to_dataframe(postings)
    # Simple de-duplication by title + company
    before = len(df)
    df = df.drop_duplicates(subset=["title", "company"])
    after = len(df)
    print(f"  -> removed {before - after} duplicate rows (now {after})")

    stats = analyzer.count_skills(df)
    top = analyzer.top_n_skills(stats, n=max_skills)
    print(f"\n📊 Top {max_skills} skills in Nigerian tech job postings:")
    for s in top:
        print(f"  - {s.skill}: {s.count} postings")

    print("\n📈 Visualization: showing bar chart of top skills...")
    analyzer.plot_top_skills(stats, n=max_skills)

    print("\n🔥 Visualization: skills heatmap by category...")
    analyzer.plot_skill_heatmap(stats)


if __name__ == "__main__":
    run_pipeline()

