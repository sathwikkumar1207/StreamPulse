-- Drop tables if rebuilding from scratch
DROP TABLE IF EXISTS fact_streaming_events CASCADE;
DROP TABLE IF EXISTS user_engagement_scores CASCADE;
DROP TABLE IF EXISTS dim_title CASCADE;
DROP TABLE IF EXISTS dim_user CASCADE;
DROP TABLE IF EXISTS dim_plan CASCADE;
DROP TABLE IF EXISTS dim_date CASCADE;

-- 1. Date Dimension
CREATE TABLE dim_date (
    date_id INT PRIMARY KEY,
    full_date DATE UNIQUE NOT NULL,
    year INT NOT NULL,
    quarter VARCHAR(6) NOT NULL,
    month_num INT NOT NULL,
    month_name VARCHAR(15) NOT NULL,
    day_of_week VARCHAR(15) NOT NULL,
    is_weekend BOOLEAN NOT NULL
);

-- 2. Title Dimension (Movies & Series)
CREATE TABLE dim_title (
    title_id VARCHAR(20) PRIMARY KEY,
    title_name VARCHAR(255) NOT NULL,
    content_type VARCHAR(20) NOT NULL,
    primary_genre VARCHAR(50) NOT NULL,
    release_year INT,
    maturity_rating VARCHAR(20),
    runtime_minutes INT NOT NULL,
    imdb_score NUMERIC(3,1),
    similar_title_reco VARCHAR(255)
);

-- 3. User Dimension
CREATE TABLE dim_user (
    user_id VARCHAR(20) PRIMARY KEY,
    region VARCHAR(50) NOT NULL,
    country VARCHAR(60) NOT NULL,
    device_type VARCHAR(30) NOT NULL,
    signup_date DATE NOT NULL,
    ab_cohort VARCHAR(20) NOT NULL
);

-- 4. Subscription Plan Dimension
CREATE TABLE dim_plan (
    plan_id VARCHAR(20) PRIMARY KEY,
    platform_name VARCHAR(40) NOT NULL,
    plan_tier VARCHAR(30) NOT NULL,
    monthly_price_usd NUMERIC(6,2) NOT NULL,
    max_streams INT NOT NULL
);

-- 5. Central Fact Table (Viewing & Cookie Telemetry)
CREATE TABLE fact_streaming_events (
    event_id VARCHAR(30) PRIMARY KEY,
    date_id INT REFERENCES dim_date(date_id),
    title_id VARCHAR(20) REFERENCES dim_title(title_id),
    user_id VARCHAR(20) REFERENCES dim_user(user_id),
    plan_id VARCHAR(20) REFERENCES dim_plan(plan_id),
    watch_minutes NUMERIC(6,1) NOT NULL,
    completion_pct NUMERIC(5,2) NOT NULL,
    is_recommendation_click BOOLEAN NOT NULL,
    is_binge_session BOOLEAN NOT NULL
);

-- 6. Python ML Output Table (Churn Risk & Affinity Scores)
CREATE TABLE user_engagement_scores (
    user_id VARCHAR(20) PRIMARY KEY REFERENCES dim_user(user_id),
    total_watch_hours NUMERIC(8,2) NOT NULL,
    avg_completion_pct NUMERIC(5,2) NOT NULL,
    reco_click_ratio NUMERIC(5,2) NOT NULL,
    days_since_last_watch INT NOT NULL,
    churn_risk_score NUMERIC(4,2) NOT NULL,
    churn_segment VARCHAR(15) NOT NULL
);