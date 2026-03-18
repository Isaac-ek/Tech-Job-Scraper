"""Analyze scraped Nigerian tech job postings to find top skills."""

from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass
from typing import Dict, Iterable, List, Mapping, Sequence, Tuple

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

from .scraper import JobPosting


# Focus on 2026 Nigerian market clusters
SKILL_CATEGORIES: Mapping[str, List[str]] = {
    "Backend/Data": [
        "python",
        "sql",
        "node.js",
        "fastapi",
        "pandas",
        "numpy",
    ],
    "Frontend": [
        "react",
        "tailwind css",
        "typescript",
        "javascript",
    ],
    "Cloud/DevOps": [
        "aws",
        "docker",
        "kubernetes",
    ],
    "Emerging": [
        "ai",
        "prompt engineering",
        "cybersecurity",
        "fintech compliance",
    ],
}

DEFAULT_SKILLS = [s for skills in SKILL_CATEGORIES.values() for s in skills]


@dataclass
class SkillStats:
    skill: str
    count: int


def to_dataframe(posts: Sequence[JobPosting]) -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "source": p.source,
                "title": p.title,
                "company": p.company,
                "location": p.location,
                "link": p.link,
                "description": p.description,
            }
            for p in posts
        ]
    )


def _normalize_text(parts: Iterable[str | None]) -> str:
    text = " ".join(p or "" for p in parts)
    text = text.lower()
    text = re.sub(r"[^a-z0-9+#.\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def count_skills(
    df: pd.DataFrame,
    skills: Sequence[str] | None = None,
    text_columns: Sequence[str] = ("title", "description"),
) -> List[SkillStats]:
    skills = [s.lower() for s in (skills or DEFAULT_SKILLS)]
    skill_patterns = {s: re.compile(rf"\b{re.escape(s)}\b") for s in skills}

    counts: Counter[str] = Counter()

    for _, row in df.iterrows():
        text = _normalize_text([str(row.get(col, "")) for col in text_columns])
        for skill, pattern in skill_patterns.items():
            if pattern.search(text):
                counts[skill] += 1

    return [SkillStats(skill=k, count=v) for k, v in counts.most_common()]


def top_n_skills(
    stats: Sequence[SkillStats],
    n: int = 5,
) -> List[SkillStats]:
    return list(stats[:n])


def plot_top_skills(
    stats: Sequence[SkillStats],
    n: int = 5,
    *,
    title: str = "Top Tech Skills in Nigerian Job Postings",
) -> None:
    top = top_n_skills(stats, n=n)
    if not top:
        print("No skills to plot.")
        return

    labels = [s.skill for s in top]
    counts = [s.count for s in top]

    plt.figure(figsize=(8, 4))
    bars = plt.bar(labels, counts, color="#1f77b4")
    plt.title(title)
    plt.ylabel("Number of job postings mentioning skill")
    plt.xticks(rotation=30, ha="right")

    # Add labels on top of bars
    for bar, c in zip(bars, counts):
        plt.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height(),
            str(c),
            ha="center",
            va="bottom",
        )

    plt.tight_layout()
    plt.show()


def summarize_top_skills(
    stats: Sequence[SkillStats],
    n: int = 5,
) -> List[Tuple[str, int]]:
    return [(s.skill, s.count) for s in top_n_skills(stats, n=n)]


def skill_category_table(
    stats: Sequence[SkillStats],
    categories: Mapping[str, List[str]] | None = None,
) -> pd.DataFrame:
    """Aggregate individual skills into high-level categories."""
    categories = categories or SKILL_CATEGORIES

    # Map each skill to its category (first match wins if overlaps)
    skill_to_cat: Dict[str, str] = {}
    for cat, skills in categories.items():
        for s in skills:
            skill_to_cat.setdefault(s.lower(), cat)

    rows: List[Tuple[str, str, int]] = []
    for s in stats:
        cat = skill_to_cat.get(s.skill.lower(), "Other")
        rows.append((cat, s.skill, s.count))

    df = pd.DataFrame(rows, columns=["category", "skill", "count"])
    return df


def plot_skill_heatmap(
    stats: Sequence[SkillStats],
    categories: Mapping[str, List[str]] | None = None,
    *,
    title: str = "Skills Heatmap - Nigerian Tech Jobs",
) -> None:
    """Plot a category × skill heatmap for demand intensity."""
    df = skill_category_table(stats, categories=categories)
    if df.empty:
        print("No skills to plot in heatmap.")
        return

    pivot = df.pivot_table(
        index="category",
        columns="skill",
        values="count",
        aggfunc="sum",
        fill_value=0,
    )

    plt.figure(figsize=(10, 4))
    sns.heatmap(pivot, annot=True, fmt="d", cmap="Blues")
    plt.title(title)
    plt.xlabel("Skill")
    plt.ylabel("Category")
    plt.tight_layout()
    plt.show()

