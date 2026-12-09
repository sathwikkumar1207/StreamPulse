import os
from datetime import timedelta
from pathlib import Path

import numpy as np
import pandas as pd
from dotenv import load_dotenv
from faker import Faker
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

load_dotenv()
fake = Faker()
rng = np.random.default_rng(42)


def get_db_engine():
    host = os.getenv("DB_HOST", "localhost")
    port = int(os.getenv("DB_PORT", "5432"))
    db = os.getenv("DB_NAME", "stream_pulse_db")
    user = os.getenv("DB_USER", "postgres")
    password = os.getenv("DB_PASSWORD", "")
    db_url = URL.create(
        drivername="postgresql+psycopg2",
        username=user,
        password=password,
        host=host,
        port=port,
        database=db,
    )
    return create_engine(db_url)


def build_date_dim(start_date="2025-01-01", end_date="2026-12-03") -> pd.DataFrame:
    dates = pd.date_range(start=start_date, end=end_date, freq="D")
    df = pd.DataFrame({"full_date": dates})
    df["date_id"] = df["full_date"].dt.strftime("%Y%m%d").astype(int)
    df["year"] = df["full_date"].dt.year
    df["quarter"] = "Q" + df["full_date"].dt.quarter.astype(str)
    df["month_num"] = df["full_date"].dt.month
    df["month_name"] = df["full_date"].dt.month_name()
    df["day_of_week"] = df["full_date"].dt.day_name()
    df["is_weekend"] = df["full_date"].dt.day_of_week >= 5
    df["full_date"] = df["full_date"].dt.date
    return df[[
        "date_id", "full_date", "year", "quarter",
        "month_num", "month_name", "day_of_week", "is_weekend"
    ]]


def build_plan_dim() -> pd.DataFrame:
    rows = [
        ("PLN01", "Netflix", "Mobile / Ad-Lite", 4.99, 1),
        ("PLN02", "Netflix", "Standard HD", 10.99, 2),
        ("PLN03", "Netflix", "Ultra HD 4K", 15.99, 4),
        ("PLN04", "Prime Video", "Standard", 8.99, 2),
        ("PLN05", "Prime Video", "4K UHD", 12.99, 4),
        ("PLN06", "Disney+", "Basic Ad-Free", 9.99, 2),
        ("PLN07", "Disney+", "Premium 4K", 13.99, 4),
        ("PLN08", "JioHotstar", "Super", 7.99, 2),
        ("PLN09", "JioHotstar", "Premium", 11.99, 4),
    ]
    return pd.DataFrame(
        rows,
        columns=["plan_id", "platform_name", "plan_tier", "monthly_price_usd", "max_streams"]
    )


def build_title_dim(raw_dir: Path) -> pd.DataFrame:
    csv_files = list(raw_dir.glob("*.csv"))
    genres_pool = ["Thriller", "Sci-Fi", "Drama", "Action", "Comedy", "Documentary", "Crime", "Romance"]
    ratings_pool = ["TV-MA", "TV-14", "PG-13", "R", "TV-PG"]

    if csv_files:
        raw_df = pd.read_csv(csv_files[0])
        title_col = next((c for c in raw_df.columns if "title" in c.lower()), None)
        genre_col = next((c for c in raw_df.columns if "genre" in c.lower() or "listed" in c.lower()), None)
        year_col = next((c for c in raw_df.columns if "year" in c.lower()), None)
        type_col = next((c for c in raw_df.columns if "type" in c.lower()), None)

        if title_col:
            sample_df = raw_df.dropna(subset=[title_col]).head(120).copy()
            records = []
            for idx, row in sample_df.reset_index(drop=True).iterrows():
                raw_genre = str(row[genre_col]) if genre_col and pd.notna(row[genre_col]) else genres_pool[idx % len(genres_pool)]
                primary_genre = raw_genre.split(",")[0].strip()[:45]
                raw_type = str(row[type_col]).strip().title() if type_col and pd.notna(row[type_col]) else ("Series" if idx % 3 == 0 else "Movie")
                content_type = "Series" if "tv" in raw_type.lower() or "series" in raw_type.lower() else "Movie"
                rel_year = int(pd.to_numeric(row[year_col], errors="coerce")) if year_col and pd.notna(pd.to_numeric(row[year_col], errors="coerce")) else int(rng.integers(2016, 2026))
                runtime = int(rng.integers(35, 65)) if content_type == "Series" else int(rng.integers(85, 165))
                records.append({
                    "title_id": f"TTL{idx + 1:04d}",
                    "title_name": str(row[title_col]).strip()[:240],
                    "content_type": content_type,
                    "primary_genre": primary_genre or "Drama",
                    "release_year": rel_year,
                    "maturity_rating": ratings_pool[idx % len(ratings_pool)],
                    "runtime_minutes": runtime,
                    "imdb_score": round(float(rng.uniform(5.8, 9.3)), 1),
                })
            df = pd.DataFrame(records)
        else:
            df = _fallback_titles(genres_pool, ratings_pool)
    else:
        df = _fallback_titles(genres_pool, ratings_pool)

    # Content-based recommendation similarity using TF-IDF + cosine similarity
    corpus = (df["primary_genre"] + " " + df["content_type"] + " " + df["maturity_rating"]).tolist()
    vectorizer = TfidfVectorizer()
    tfidf_matrix = vectorizer.fit_transform(corpus)
    sim_matrix = cosine_similarity(tfidf_matrix)

    similar_titles = []
    for i in range(len(df)):
        scores = sim_matrix[i].copy()
        scores[i] = -1.0  # exclude self
        best_idx = int(np.argmax(scores))
        similar_titles.append(df.loc[best_idx, "title_name"])

    df["similar_title_reco"] = similar_titles
    return df[[
        "title_id", "title_name", "content_type", "primary_genre",
        "release_year", "maturity_rating", "runtime_minutes",
        "imdb_score", "similar_title_reco"
    ]]


def _fallback_titles(genres_pool, ratings_pool) -> pd.DataFrame:
    sample_names = [
        ("Neon Horizon", "Series", "Sci-Fi"),
        ("Midnight Protocol", "Series", "Thriller"),
        ("Monsoon Diaries", "Movie", "Drama"),
        ("Iron Citadel", "Movie", "Action"),
        ("Late Night Cartel", "Comedy", "Comedy"),
        ("Deep Ocean Secrets", "Series", "Documentary"),
        ("Glass Alibi", "Movie", "Crime"),
        ("Autumn in Jaipur", "Movie", "Romance"),
        ("Signal Lost", "Series", "Sci-Fi"),
        ("Shadow Courier", "Movie", "Thriller"),
    ]
    rows = []
    for i in range(80):
        base_name, ctype, genre = sample_names[i % len(sample_names)]
        suffix = "" if i < len(sample_names) else f" Vol. {(i // len(sample_names)) + 1}"
        runtime = int(rng.integers(35, 60)) if ctype == "Series" else int(rng.integers(90, 160))
        rows.append({
            "title_id": f"TTL{i + 1:04d}",
            "title_name": f"{base_name}{suffix}",
            "content_type": ctype,
            "primary_genre": genre,
            "release_year": int(rng.integers(2018, 2026)),
            "maturity_rating": ratings_pool[i % len(ratings_pool)],
            "runtime_minutes": runtime,
            "imdb_score": round(float(rng.uniform(6.0, 9.2)), 1),
        })
    return pd.DataFrame(rows)


def build_user_dim(n_users=600) -> pd.DataFrame:
    regions = [
        ("APAC", "India"),
        ("APAC", "Singapore"),
        ("North America", "United States"),
        ("North America", "Canada"),
        ("Europe", "United Kingdom"),
        ("Europe", "Germany"),
    ]
    devices = ["Smart TV", "Mobile", "Laptop", "Tablet"]
    cohorts = ["Control", "Personalized_Reco"]
    start = pd.Timestamp("2024-06-01")
    end = pd.Timestamp("2026-10-01")
    day_span = (end - start).days

    rows = []
    for i in range(n_users):
        region, country = regions[int(rng.integers(0, len(regions)))]
        signup = start + timedelta(days=int(rng.integers(0, day_span)))
        rows.append({
            "user_id": f"USR{i + 1:05d}",
            "region": region,
            "country": country,
            "device_type": devices[int(rng.integers(0, len(devices)))] ,
            "signup_date": signup.date(),
            "ab_cohort": cohorts[i % 2],
        })
    return pd.DataFrame(rows)


def build_events_and_churn(
    dim_date: pd.DataFrame,
    dim_title: pd.DataFrame,
    dim_user: pd.DataFrame,
    dim_plan: pd.DataFrame,
    n_events=12000
):
    date_ids = dim_date["date_id"].to_numpy()
    full_dates = pd.to_datetime(dim_date["full_date"])
    max_date = full_dates.max()

    title_ids = dim_title["title_id"].to_numpy()
    runtimes = dim_title.set_index("title_id")["runtime_minutes"].to_dict()
    user_ids = dim_user["user_id"].to_numpy()
    user_cohorts = dim_user.set_index("user_id")["ab_cohort"].to_dict()
    plan_ids = dim_plan["plan_id"].to_numpy()

    chosen_date_idx = rng.integers(0, len(date_ids), size=n_events)
    chosen_dates = date_ids[chosen_date_idx]
    chosen_titles = rng.choice(title_ids, size=n_events)
    chosen_users = rng.choice(user_ids, size=n_events)
    chosen_plans = rng.choice(plan_ids, size=n_events)

    reco_clicks = []
    watch_mins = []
    comp_pcts = []
    binge_flags = []

    for u, t in zip(chosen_users, chosen_titles):
        is_reco = bool(rng.random() < (0.64 if user_cohorts[u] == "Personalized_Reco" else 0.36))
        comp = float(np.clip(rng.normal(0.74 if is_reco else 0.56, 0.22), 0.05, 1.0))
        w_min = round(float(runtimes[t] * comp), 1)
        reco_clicks.append(is_reco)
        watch_mins.append(w_min)
        comp_pcts.append(round(comp * 100.0, 2))
        binge_flags.append(bool(comp >= 0.85))

    events_df = pd.DataFrame({
        "event_id": [f"EVT{i + 1:07d}" for i in range(n_events)],
        "date_id": chosen_dates,
        "title_id": chosen_titles,
        "user_id": chosen_users,
        "plan_id": chosen_plans,
        "watch_minutes": watch_mins,
        "completion_pct": comp_pcts,
        "is_recommendation_click": reco_clicks,
        "is_binge_session": binge_flags,
    })

    # Compute per-user engagement features & Random Forest churn risk score
    date_lookup = dict(zip(dim_date["date_id"], full_dates))
    events_df["event_dt"] = events_df["date_id"].map(date_lookup)

    user_agg = events_df.groupby("user_id").agg(
        total_watch_mins=("watch_minutes", "sum"),
        avg_completion_pct=("completion_pct", "mean"),
        reco_click_ratio=("is_recommendation_click", "mean"),
        last_watch_dt=("event_dt", "max"),
    ).reindex(user_ids)

    user_agg["total_watch_mins"] = user_agg["total_watch_mins"].fillna(0.0)
    user_agg["avg_completion_pct"] = user_agg["avg_completion_pct"].fillna(20.0)
    user_agg["reco_click_ratio"] = user_agg["reco_click_ratio"].fillna(0.1)
    user_agg["days_since_last_watch"] = (
        (max_date - user_agg["last_watch_dt"]).dt.days.fillna(60).astype(int)
    )
    user_agg["total_watch_hours"] = (user_agg["total_watch_mins"] / 60.0).round(2)

    # Label synthetic training target from low engagement + high inactivity
    heuristic_churn = (
        (user_agg["days_since_last_watch"] > 35) & (user_agg["avg_completion_pct"] < 55)
    ).astype(int)

    features = user_agg[["total_watch_hours", "avg_completion_pct", "reco_click_ratio", "days_since_last_watch"]]
    clf = RandomForestClassifier(n_estimators=120, max_depth=6, random_state=42)
    clf.fit(features, heuristic_churn)
    churn_probs = clf.predict_proba(features)[:, 1]

    def segment_risk(score: float) -> str:
        if score >= 0.65:
            return "High"
        if score >= 0.35:
            return "Medium"
        return "Low"

    scores_df = pd.DataFrame({
        "user_id": user_ids,
        "total_watch_hours": user_agg["total_watch_hours"].to_numpy(),
        "avg_completion_pct": user_agg["avg_completion_pct"].round(2).to_numpy(),
        "reco_click_ratio": user_agg["reco_click_ratio"].round(2).to_numpy(),
        "days_since_last_watch": user_agg["days_since_last_watch"].to_numpy(),
        "churn_risk_score": np.round(churn_probs, 2),
    })
    scores_df["churn_segment"] = scores_df["churn_risk_score"].apply(segment_risk)

    events_clean = events_df.drop(columns=["event_dt"])
    return events_clean, scores_df


def upsert_dataframe(engine, df: pd.DataFrame, table_name: str, pk_col: str):
    staging_name = f"_stg_{table_name}"
    cols = list(df.columns)
    col_list = ", ".join(cols)
    update_list = ", ".join([f"{c} = EXCLUDED.{c}" for c in cols if c != pk_col])

    with engine.begin() as conn:
        df.to_sql(staging_name, conn, if_exists="replace", index=False, method="multi", chunksize=1000)
        sql = f"""
            INSERT INTO {table_name} ({col_list})
            SELECT {col_list} FROM {staging_name}
            ON CONFLICT ({pk_col}) DO UPDATE SET {update_list};
            DROP TABLE IF EXISTS {staging_name};
        """
        conn.execute(text(sql))


def main():
    base_dir = Path(__file__).resolve().parent.parent
    raw_dir = base_dir / "data" / "raw"

    dim_date = build_date_dim()
    dim_plan = build_plan_dim()
    dim_title = build_title_dim(raw_dir)
    dim_user = build_user_dim(n_users=600)
    fact_events, user_scores = build_events_and_churn(dim_date, dim_title, dim_user, dim_plan, n_events=12000)

    engine = get_db_engine()
    upsert_dataframe(engine, dim_date, "dim_date", "date_id")
    upsert_dataframe(engine, dim_plan, "dim_plan", "plan_id")
    upsert_dataframe(engine, dim_title, "dim_title", "title_id")
    upsert_dataframe(engine, dim_user, "dim_user", "user_id")
    upsert_dataframe(engine, fact_events, "fact_streaming_events", "event_id")
    upsert_dataframe(engine, user_scores, "user_engagement_scores", "user_id")

    print("Stream Pulse pipeline completed successfully!")
    print(f"Titles loaded: {len(dim_title)} | Users loaded: {len(dim_user)} | Events loaded: {len(fact_events)}")


if __name__ == "__main__":
    main()