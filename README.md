## Nigeria Tech Job Scraper & Analyzer

**Goal**: scrape Nigerian tech job postings, clean them into a small dataset, and find the **top in-demand skills** (with visuals) using a mini data-engineering pipeline.

### 1. Project Architecture

- **Ingestion (Scrapers)**
  - **Static HTML sites** like `MyJobMag`, `Jobberman`:
    - Implemented with `requests` + `BeautifulSoup` in `scraper.py`.
  - **Dynamic / JS-heavy sites** (e.g. modern `Jobberman`, LinkedIn-style pages):
    - Optional Playwright-based example in `dynamic_scraper.py` to show how you would ingest from SPAs while avoiding basic bot detection.
- **Transformation (Analyzer)**
  - **Pandas** used to normalize postings into a DataFrame and drop duplicates.
  - **Regex** over combined title + description to detect skills.
  - Skills are grouped into **2026 Nigerian market clusters**:
    - **Backend/Data**: Python, SQL, Node.js, FastAPI, Pandas, NumPy
    - **Frontend**: React, Tailwind CSS, TypeScript, JavaScript
    - **Cloud/DevOps**: AWS, Docker, Kubernetes
    - **Emerging**: AI, Prompt Engineering, Cybersecurity, Fintech Compliance
- **Visualization**
  - **Bar chart** for top N skills.
  - **Heatmap** (category × skill) using `seaborn` + `matplotlib`.

### 2. Setup

From inside the `Tech job scraper` directory:

```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Optional (for dynamic Playwright-based scraping):

```bash
pip install playwright
playwright install chromium
```

### 3. Running the Pipeline

From inside `Tech job scraper`:

```bash
python -m nigeria_tech_job_scraper.pipeline
```

This will:

- Scrape configured Nigerian job boards (see `config.py`).
- Convert results into a Pandas DataFrame and clean duplicates.
- Extract mention counts for the configured skills.
- Print the **top 5 skills** to the console.
- Show:
  - A **bar chart** of the top skills.
  - A **skills heatmap** grouped by category.

### 4. Customizing Skills or Boards

- **Skills & categories**:
  - Edit `SKILL_CATEGORIES` in `analyzer.py` to add/remove skills or change how they are grouped.
- **Job boards / search URLs**:
  - Edit `NIGERIA_JOB_BOARDS` in `config.py` to point at different queries (e.g. specific cities, roles like *Data Analyst* vs *Backend Engineer*).

### 5. How This Helps Your Portfolio

- Shows you can:
  - Ingest from **multiple real-world job boards**.
  - Use **Pandas + regex** to turn messy text into structured insights.
  - Focus your analysis on **Nigeria 2026 skill demand**.
  - Communicate results visually via **Matplotlib / Seaborn**.

