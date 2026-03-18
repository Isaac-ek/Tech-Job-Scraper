"use client";

import { FormEvent, useState } from "react";

type Skill = {
  skill: string;
  count: number;
};

type Source = {
  source: string;
  count: number;
};

type AnalysisResult = {
  job_title: string;
  location: string;
  total_postings: number;
  unique_postings: number;
  top_skills: Skill[];
  sources: Source[];
};

export default function Home() {
  const [jobTitle, setJobTitle] = useState("Data Analyst");
  const [location, setLocation] = useState("Lagos");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<AnalysisResult | null>(null);

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    setError(null);
    setResult(null);
    setLoading(true);

    try {
      const res = await fetch("/api/analyze", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          job_title: jobTitle,
          location,
        }),
      });

      if (!res.ok) {
        throw new Error(`Backend error: ${res.status}`);
      }

      const data = (await res.json()) as AnalysisResult;
      setResult(data);
    } catch (err: any) {
      console.error(err);
      setError(
        "Could not reach the analyzer API. Make sure the Python backend is running on http://localhost:8000."
      );
    } finally {
      setLoading(false);
    }
  }
  return (
    <div className="min-h-screen bg-gradient-to-b from-slate-950 via-slate-900 to-slate-950 text-slate-50">
      <main className="mx-auto flex min-h-screen max-w-5xl flex-col gap-10 px-6 py-10 md:px-10">
        <header className="space-y-3">
          <p className="inline-flex items-center rounded-full bg-emerald-500/10 px-3 py-1 text-xs font-semibold uppercase tracking-wide text-emerald-300 ring-1 ring-emerald-500/40">
            Nigeria Tech Job Intelligence · 2026
          </p>
          <h1 className="text-3xl font-semibold leading-tight sm:text-4xl md:text-5xl">
            Discover the skills Nigerian tech employers are hiring for.
          </h1>
          <p className="max-w-2xl text-sm text-slate-300 sm:text-base">
            Enter a role and location. The backend scraper (Python + BeautifulSoup + Pandas)
            collects job ads from Nigerian boards, then the analyzer extracts and ranks
            trending skills across Backend/Data, Frontend, Cloud/DevOps, and Emerging domains.
          </p>
        </header>

        <section className="grid gap-8 md:grid-cols-[minmax(0,2fr),minmax(0,3fr)]">
          <div className="space-y-6 rounded-2xl border border-slate-800 bg-slate-900/60 p-6 shadow-lg shadow-emerald-500/10">
            <h2 className="text-lg font-medium">Start a new analysis</h2>
            <p className="text-sm text-slate-300">
              This form calls your FastAPI backend, which runs the Python scraper & analyzer
              for the role and location you specify.
            </p>

            <form className="space-y-4" onSubmit={handleSubmit}>
              <div className="space-y-1.5">
                <label className="text-xs font-medium uppercase tracking-wide text-slate-300">
                  Job title
                </label>
                <input
                  className="w-full rounded-xl border border-slate-700 bg-slate-900 px-3 py-2 text-sm outline-none ring-emerald-500/40 transition focus:border-emerald-500 focus:ring-2"
                  placeholder="e.g. Data Analyst, Backend Engineer, Product Designer"
                  value={jobTitle}
                  onChange={(e) => setJobTitle(e.target.value)}
                />
              </div>

              <div className="space-y-1.5">
                <label className="text-xs font-medium uppercase tracking-wide text-slate-300">
                  Location
                </label>
                <input
                  className="w-full rounded-xl border border-slate-700 bg-slate-900 px-3 py-2 text-sm outline-none ring-emerald-500/40 transition focus:border-emerald-500 focus:ring-2"
                  placeholder="e.g. Lagos, Abuja, Remote in Nigeria"
                  value={location}
                  onChange={(e) => setLocation(e.target.value)}
                />
              </div>

              <button
                type="submit"
                className="mt-2 inline-flex w-full items-center justify-center gap-2 rounded-xl bg-emerald-500 px-4 py-2.5 text-sm font-semibold text-slate-950 shadow-lg shadow-emerald-500/30 transition hover:bg-emerald-400 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-emerald-400/70 disabled:cursor-not-allowed disabled:opacity-70"
                disabled={loading}
              >
                {loading ? "Running analysis..." : "Run skills analysis"}
              </button>

              {error && (
                <p className="text-xs text-rose-300">
                  {error}
                </p>
              )}
              {!error && (
                <p className="text-xs text-slate-400">
                  Tip: ensure the Python backend is running with{" "}
                  <span className="font-mono text-emerald-300">
                    source .venv/bin/activate && uvicorn api.main:app --reload --port 8000
                  </span>
                  .
                </p>
              )}
            </form>
          </div>

          <div className="space-y-4">
            <div className="rounded-2xl border border-slate-800 bg-slate-900/70 p-5">
              <h2 className="text-sm font-semibold uppercase tracking-wide text-slate-300">
                {result ? "Live analysis" : "Analysis output"}
              </h2>
              <p className="mt-1 text-xs text-slate-400">
                {result
                  ? "These numbers are coming from your Python scraper & analyzer."
                  : "Run an analysis on the left to see real skill counts from Nigerian job postings."}
              </p>

              <div className="mt-4 space-y-4 text-xs">
                {result && (
                  <div className="flex flex-wrap items-center gap-3 rounded-xl bg-slate-950/40 px-3 py-2">
                    <span className="rounded-full bg-emerald-500/15 px-3 py-1 text-[11px] font-medium text-emerald-300">
                      {result.job_title} · {result.location}
                    </span>
                    <span className="text-[11px] text-slate-300">
                      {result.unique_postings} unique postings analyzed
                      {result.total_postings !== result.unique_postings &&
                        ` (${result.total_postings} raw scraped)`}
                    </span>
                    {result.sources && result.sources.length > 0 && (
                      <span className="text-[11px] text-slate-400">
                        Sources:
                        {result.sources.map((s) => ` ${s.source}`).join(",")}
                      </span>
                    )}
                  </div>
                )}

                {result && result.sources && result.sources.length > 0 && (
                  <div className="space-y-2">
                    <h3 className="font-medium text-slate-100">
                      Listings scraped per site
                    </h3>
                    <div className="flex flex-wrap gap-2">
                      {result.sources.map((s) => (
                        <span
                          key={s.source}
                          className="inline-flex items-center rounded-full bg-slate-950/60 px-3 py-1 text-[11px] text-slate-200 ring-1 ring-slate-700"
                        >
                          <span className="mr-1 font-medium">{s.source}</span>
                          <span className="rounded-full bg-emerald-500/15 px-2 py-0.5 text-[10px] font-semibold text-emerald-300">
                            {s.count} listings
                          </span>
                        </span>
                      ))}
                    </div>
                    <table className="mt-2 w-full table-fixed border-separate border-spacing-y-1 text-[11px]">
                      <thead className="text-slate-400">
                        <tr>
                          <th className="w-1/2 px-2 text-left font-normal">
                            Source site
                          </th>
                          <th className="w-1/2 px-2 text-right font-normal">
                            Listings scraped
                          </th>
                        </tr>
                      </thead>
                      <tbody>
                        {result.sources.map((s) => (
                          <tr
                            key={s.source + "-row"}
                            className="rounded-xl bg-slate-950/40"
                          >
                            <td className="px-2 py-1.5 text-slate-200">
                              {s.source}
                            </td>
                            <td className="px-2 py-1.5 text-right text-slate-100">
                              {s.count}
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                )}

                <div className="space-y-2">
                  <h3 className="font-medium text-slate-100">Top skills (overall)</h3>
                  <ul className="space-y-1 rounded-xl bg-slate-950/40 p-3">
                    {result && result.top_skills.length > 0 ? (
                      result.top_skills.map((s) => (
                        <li
                          key={s.skill}
                          className="flex items-center justify-between gap-4"
                        >
                          <span className="text-slate-200">{s.skill}</span>
                          <span className="rounded-full bg-emerald-500/10 px-2 py-0.5 text-[10px] font-semibold text-emerald-300">
                            {s.count} postings
                          </span>
                        </li>
                      ))
                    ) : (
                      <li className="text-[11px] text-slate-400">
                        No data yet. Run an analysis to populate this section.
                      </li>
                    )}
                  </ul>
                </div>
              </div>
            </div>
          </div>
        </section>
      </main>
    </div>
  );
}
