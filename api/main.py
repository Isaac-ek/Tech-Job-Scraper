from __future__ import annotations

from dataclasses import asdict
from typing import List

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from nigeria_tech_job_scraper import analyzer
from nigeria_tech_job_scraper.scraper import JobPosting, scrape_for_query


class AnalyzeRequest(BaseModel):
    job_title: str
    location: str


class SkillOut(BaseModel):
    skill: str
    count: int


class SourceOut(BaseModel):
    source: str
    count: int


class AnalyzeResponse(BaseModel):
    job_title: str
    location: str
    total_postings: int
    unique_postings: int
    top_skills: List[SkillOut]
    sources: List[SourceOut]


app = FastAPI(title="Nigeria Tech Job Analyzer API")

app.add_middleware(
    CORSMiddleware,
    # With the Next.js /api/analyze proxy, the browser no longer needs
    # to call this API cross-origin. Keep CORS conservative for safety.
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://192.168.0.178:3000",
    ],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.post("/analyze", response_model=AnalyzeResponse)
def analyze_jobs(payload: AnalyzeRequest) -> AnalyzeResponse:
    posts: List[JobPosting] = scrape_for_query(
        job_title=payload.job_title,
        location=payload.location,
    )

    df = analyzer.to_dataframe(posts)
    total = len(df)
    df = df.drop_duplicates(subset=["title", "company"])

    stats = analyzer.count_skills(df)
    top = analyzer.top_n_skills(stats, n=5)

    return AnalyzeResponse(
        job_title=payload.job_title,
        location=payload.location,
        total_postings=total,
        unique_postings=len(df),
        top_skills=[SkillOut(skill=s.skill, count=s.count) for s in top],
        sources=[
            SourceOut(source=name, count=int(cnt))
            for name, cnt in (
                df["source"].value_counts().to_dict().items()
                if not df.empty and "source" in df.columns
                else []
            )
        ],
    )


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}

