# StreamPulse — OTT Streaming Analytics, Recommendation & Churn Pipeline

StreamPulse is an end-to-end data engineering, machine learning, and Power BI analytics project for OTT streaming telemetry. It models viewing events across multiple platforms and subscription tiers in a PostgreSQL star schema, computes content-based title recommendations using TF-IDF + cosine similarity, scores subscriber churn risk with a Random Forest classifier, and visualizes executive KPIs, A/B cohort lift, and retention watchlists in Power BI.

---

## Dashboard Pages & Visual Breakdown

All three report pages share a unified dark UI built with the custom **Stream Pulse Midnight Cinema** theme ([`powerbi/stream_pulse_theme.json`](powerbi/stream_pulse_theme.json)), a 3-tab page navigation bar, and global cross-filtering slicers for **Region**, **Platform Name**, **Content Type**, and **Full Date**.

### 1. Executive Overview
Provides a high-level pulse of platform reach, watch volume, genre demand, and seasonality across the streaming ecosystem.

![Executive Overview](screenshots/01_executive_overview.png)

- **Executive KPI Cards:**
  - **Total Watch Hours:** `12.1K` (`12,145.74` hrs) cumulative streaming duration across all sessions.
  - **Recommendation CTR %:** `49.77%` share of total playback events triggered from recommendations.
  - **Total Events:** `12K` (`12,000`) playback sessions across 600 subscribers and 80 titles.
  - **Avg Completion %:** `64.2%` (`64.16%`) average title watch-through rate.
  - **Highest Rated Title:** `Autumn in Jaipur`.
- **Total Watch Hours by Primary Genre (Column Chart):** Ranks genre consumption across *Thriller*, *Crime*, *Action*, *Drama*, *Comedy*, *Romance*, *Sci-Fi*, and *Documentary*, with *Thriller* leading watch-hour volume (~2K hrs).
- **Total Watch Hours by Month Name (Line Chart):** Tracks monthly viewing momentum from January through December (peaking in June above 1,100 hrs; December tapers because the simulated calendar ends `2026-12-03`).
- **Total Events by Platform Name (Donut Chart):** Displays event share across OTT platforms — **Netflix** (`4K`, `33.22%`), **JioHotstar** (`3K`, `22.6%`), **Disney+** (`3K`, `22.13%`), and **Prime Video** (`3K`, `22.05%`).
- **Total Events by Primary Genre and Region (Treemap):** Visualizes event density across genres nested by **North America**, **Europe**, and **APAC** to spotlight regional content preferences.

---

### 2. Recommendation & Engagement
Evaluates recommendation engine effectiveness, A/B experiment lift, device engagement, and binge-watching behavior.

![Recommendation & Engagement](screenshots/02_recommendation_and_engagement.png)

- **Engagement KPI Cards:**
  - **Recommendation CTR %:** `49.8%` overall click-through rate on recommended titles.
  - **Binge Session Rate %:** `20.1%` (`20.05%`) of sessions achieving high-completion binge thresholds (`completion_pct >= 85%`).
  - **Avg Completion %:** `64.2%` average completion across all playback events.
- **Total Events, Avg Completion % and Total Watch Hours by Title & Primary Genre (Bubble Scatter Plot):** Maps every catalog title by **Total Events** (X-axis) vs. **Avg Completion %** (Y-axis), sized by **Total Watch Hours** and color-coded by **Primary Genre** to surface standout high-retention titles vs. low-completion outliers.
- **Total Events by Device Type and Recommendation Click (Clustered Bar Chart):** Compares recommendation-driven (`True`) vs. organic (`False`) events across **Smart TV**, **Laptop**, **Mobile**, and **Tablet**, showing **Smart TV** as the highest-volume viewing surface.
- **Total Events by Content Type and Binge Session (Clustered Column Chart):** Breaks down binge (`True`) vs. non-binge (`False`) playback sessions across **Movie**, **Series**, and **Comedy**.
- **Recommendation CTR % by A/B Cohort (Column Chart):** Quantifies personalization impact — the **`Personalized_Reco`** cohort achieves **`64%`** (`64.02%`) recommendation CTR compared to **`36%`** (`35.56%`) in the **`Control`** cohort (alongside higher completion `66.64%` vs. `61.69%` and binge rate `23.17%` vs. `16.94%`).

---

### 3. Retention & Catalog
Connects Random Forest churn-risk predictions with subscriber inactivity diagnostics and TF-IDF content-based recommendations for retention workflows.

![Retention & Catalog](screenshots/03_retention_and_catalog.png)

- **Retention KPI Cards:**
  - **High Risk Users:** `14` subscribers flagged in the `High` churn-risk segment.
  - **Avg Churn Risk Score:** `0.02` portfolio-wide mean churn probability.
  - **Total Events:** `12K` total viewing events in scope.
  - **Highest Rated Title:** `Autumn in Jaipur`.
- **Subscriber Churn Watchlist (Left Table):** Lists individual users sorted by **Churn Score** descending (`User Id`, `Region`, `Days Inactive`, `Completion %`, `Churn Score`, `Churn Segment`), surfacing high-risk subscribers (scores `0.69`–`0.97` with extended inactivity) for targeted re-engagement campaigns.
- **Catalog & Content Recommendations Table (Center Table):** Combines catalog metadata (`Title Name`, `Primary Genre`, `Imdb Score`), the **TF-IDF + cosine similarity** **`Similar Title Reco`** generated by [`src/pipeline.py`](src/pipeline.py), and **`Total Watch Hours`** (totalling `12,145.74` hrs).
- **Watch Hours vs. Inactivity by Risk (Clustered Column Chart):** Contrasts cumulative watch hours against total inactive days across `Low` and `High` risk groups, highlighting how inactivity spikes while watch hours collapse in the high-risk cohort.
- **Subscribers by Churn Risk (Donut Chart):** Summarizes the 600-user subscriber base — **586 (`97.67%`)** `Low` risk vs. **14 (`2.33%`)** `High` risk.

---

## Key Metrics Summary

| Metric | Value | Notes |
| :--- | :--- | :--- |
| **Total Streaming Events** | `12,000` | Across 600 users, 80 titles, and 9 subscription plans |
| **Total Watch Hours** | `12,145.74 hrs` | Displayed as `12.1K` in Executive Overview |
| **Average Completion Rate** | `64.16%` | Displayed as `64.2%` across dashboard cards |
| **Recommendation CTR** | `49.77%` | `64.02%` (`Personalized_Reco`) vs. `35.56%` (`Control`) |
| **Binge Session Rate** | `20.05%` | `23.17%` (`Personalized_Reco`) vs. `16.94%` (`Control`) |
| **Churn Segmentation** | `14 High` / `586 Low` | `2.33%` High risk, `97.67%` Low risk |

---

## Project Structure

```text
stream-pulse/
├── .env.example                    # Environment variable template for PostgreSQL
├── .gitignore                      # Git ignore rules (.env, .venv, __pycache__, OS files)
├── README.md                       # Project documentation
├── requirements.txt                # Python dependencies
├── data/
│   ├── raw/                        # Optional raw catalog CSV input for pipeline.py
│   └── processed/                  # Staging/processed data directory
├── powerbi/
│   ├── DASHBOARD.pbix              # Power BI Desktop report
│   ├── DASHBOARD.pdf               # Exported PDF version of the dashboard
│   └── stream_pulse_theme.json     # Custom "Stream Pulse Midnight Cinema" JSON theme
├── screenshots/
│   ├── 01_executive_overview.png
│   ├── 02_recommendation_and_engagement.png
│   └── 03_retention_and_catalog.png
├── sql/
│   ├── 01_schemas.sql              # PostgreSQL star-schema & ML output DDL
│   ├── 02_seed_data.sql            # Full reproducible dataset (13,991 rows across 6 tables)
│   └── 03_analytics_queries.sql    # Business intelligence & KPI SQL queries
├── src/
│   ├── __init__.py
│   ├── db.py                       # PostgreSQL connection helper
│   └── pipeline.py                 # ETL + TF-IDF recommender + Random Forest churn pipeline
└── tests/
    ├── __init__.py
    └── test_db.py                  # Database connectivity verification script
```

---

## Data Model (PostgreSQL)

Defined in [`sql/01_schemas.sql`](sql/01_schemas.sql):

| Table | Type | Description | Rows |
| :--- | :--- | :--- | ---: |
| `dim_date` | Dimension | Calendar attributes (`2025-01-01` to `2026-12-03`) | 702 |
| `dim_plan` | Dimension | Streaming platforms, tiers, pricing, and max streams | 9 |
| `dim_title` | Dimension | Catalog metadata + TF-IDF `similar_title_reco` | 80 |
| `dim_user` | Dimension | User region, country, device, signup date, and A/B cohort | 600 |
| `fact_streaming_events` | Fact | Viewing minutes, completion %, reco clicks, binge flags | 12,000 |
| `user_engagement_scores` | ML Output | Per-user engagement aggregates, churn score, and segment | 600 |

---

## Getting Started

### 1. Configure Environment & Database

Copy `.env.example` to `.env` and fill in your PostgreSQL credentials:

```bash
cp .env.example .env
```

Create the target database (`stream_pulse_db`) in PostgreSQL and initialize the schema:

```bash
psql -U postgres -d stream_pulse_db -f sql/01_schemas.sql
```

### 2. Load Data (SQL Seed or Python Pipeline)

**Option A — Load the exact dashboard dataset via SQL:**

```bash
psql -U postgres -d stream_pulse_db -f sql/02_seed_data.sql
```

**Option B — Run the Python ETL & ML pipeline:**

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
pip install -r requirements.txt

python tests/test_db.py
python src/pipeline.py
```

If you place a titles CSV inside `data/raw/`, `src/pipeline.py` will automatically ingest it for `dim_title`; otherwise, it generates a synthetic catalog and computes TF-IDF + cosine similarity recommendations and Random Forest churn scores before upserting all tables into PostgreSQL.

### 3. Run Analytics Queries & Explore Power BI

- Run the SQL queries in [`sql/03_analytics_queries.sql`](sql/03_analytics_queries.sql) against `stream_pulse_db`.
- Open [`powerbi/DASHBOARD.pbix`](powerbi/DASHBOARD.pbix) in Power BI Desktop (or view [`powerbi/DASHBOARD.pdf`](powerbi/DASHBOARD.pdf)).
