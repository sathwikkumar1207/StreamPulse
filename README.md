# StreamPulse — OTT Streaming Analytics, Recommendation & Churn Pipeline

StreamPulse is an end-to-end data engineering, machine learning, and Power BI analytics project for OTT streaming telemetry. It models viewing events across multiple platforms and subscription tiers in a PostgreSQL star schema, computes content-based title recommendations using TF-IDF + cosine similarity, scores subscriber churn risk with a Random Forest classifier, and visualizes executive KPIs, A/B cohort lift, and retention watchlists in Power BI.

---

## Dashboard Previews

### 1. Executive Overview
![Executive Overview](screenshots/01_executive_overview.png)

### 2. Recommendation & Engagement
![Recommendation & Engagement](screenshots/02_recommendation_and_engagement.png)

### 3. Retention & Catalog
![Retention & Catalog](screenshots/03_retention_and_catalog.png)

---

## Key Metrics (Current Dataset)

- **Total Streaming Events:** 12,000 across 600 users, 80 titles, and 9 subscription plans
- **Total Watch Hours:** 12,145.74 hrs
- **Average Completion Rate:** 64.16%
- **Recommendation CTR:** 49.77% overall (**64.02%** in `Personalized_Reco` cohort vs. **35.56%** in `Control`)
- **Binge Session Rate:** 20.05% overall (**23.17%** in `Personalized_Reco` vs. **16.94%** in `Control`)
- **Churn Segmentation:** 14 High-risk users (2.33%) and 586 Low-risk users (97.67%)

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
