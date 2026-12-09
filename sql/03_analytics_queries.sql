-- StreamPulse Analytics & Business Intelligence Queries (PostgreSQL)
-- Matches KPIs and visual breakdowns in powerbi/DASHBOARD.pbix

-- 1. Executive KPI Summary
SELECT
    COUNT(*) AS total_events,
    ROUND(SUM(watch_minutes) / 60.0, 2) AS total_watch_hours,
    ROUND(AVG(completion_pct), 2) AS avg_completion_pct,
    ROUND(100.0 * AVG(CASE WHEN is_recommendation_click THEN 1 ELSE 0 END), 2) AS recommendation_ctr_pct,
    ROUND(100.0 * AVG(CASE WHEN is_binge_session THEN 1 ELSE 0 END), 2) AS binge_session_rate_pct
FROM fact_streaming_events;


-- 2. Monthly Watch Hours Trend
SELECT
    d.year,
    d.month_num,
    d.month_name,
    COUNT(*) AS total_events,
    ROUND(SUM(f.watch_minutes) / 60.0, 2) AS total_watch_hours
FROM fact_streaming_events f
JOIN dim_date d ON f.date_id = d.date_id
GROUP BY d.year, d.month_num, d.month_name
ORDER BY d.year, d.month_num;


-- 3. Watch Hours & Events by Primary Genre and Region
SELECT
    t.primary_genre,
    u.region,
    COUNT(*) AS total_events,
    ROUND(SUM(f.watch_minutes) / 60.0, 2) AS total_watch_hours,
    ROUND(AVG(f.completion_pct), 2) AS avg_completion_pct
FROM fact_streaming_events f
JOIN dim_title t ON f.title_id = t.title_id
JOIN dim_user u ON f.user_id = u.user_id
GROUP BY t.primary_genre, u.region
ORDER BY total_watch_hours DESC;


-- 4. Platform & Subscription Tier Performance
SELECT
    p.platform_name,
    p.plan_tier,
    p.monthly_price_usd,
    COUNT(*) AS total_events,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS event_share_pct,
    ROUND(SUM(f.watch_minutes) / 60.0, 2) AS total_watch_hours
FROM fact_streaming_events f
JOIN dim_plan p ON f.plan_id = p.plan_id
GROUP BY p.platform_name, p.plan_tier, p.monthly_price_usd
ORDER BY total_events DESC;


-- 5. A/B Test Cohort Lift Analysis (Personalized_Reco vs Control)
SELECT
    u.ab_cohort,
    COUNT(DISTINCT u.user_id) AS cohort_users,
    COUNT(*) AS total_events,
    ROUND(100.0 * AVG(CASE WHEN f.is_recommendation_click THEN 1 ELSE 0 END), 2) AS recommendation_ctr_pct,
    ROUND(AVG(f.completion_pct), 2) AS avg_completion_pct,
    ROUND(100.0 * AVG(CASE WHEN f.is_binge_session THEN 1 ELSE 0 END), 2) AS binge_session_rate_pct
FROM fact_streaming_events f
JOIN dim_user u ON f.user_id = u.user_id
GROUP BY u.ab_cohort
ORDER BY recommendation_ctr_pct DESC;


-- 6. Device-Type Engagement & Recommendation Click Breakdown
SELECT
    u.device_type,
    f.is_recommendation_click,
    COUNT(*) AS total_events,
    ROUND(SUM(f.watch_minutes) / 60.0, 2) AS total_watch_hours,
    ROUND(AVG(f.completion_pct), 2) AS avg_completion_pct
FROM fact_streaming_events f
JOIN dim_user u ON f.user_id = u.user_id
GROUP BY u.device_type, f.is_recommendation_click
ORDER BY u.device_type, f.is_recommendation_click DESC;


-- 7. Churn Risk Segment Summary
SELECT
    s.churn_segment,
    COUNT(*) AS user_count,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS user_share_pct,
    ROUND(AVG(s.total_watch_hours), 2) AS avg_watch_hours,
    ROUND(AVG(s.avg_completion_pct), 2) AS avg_completion_pct,
    ROUND(AVG(s.days_since_last_watch), 2) AS avg_days_inactive,
    ROUND(AVG(s.churn_risk_score), 2) AS avg_churn_risk_score
FROM user_engagement_scores s
GROUP BY s.churn_segment
ORDER BY avg_churn_risk_score DESC;


-- 8. High-Risk Churn Watchlist (Top 25 Users)
SELECT
    s.user_id,
    u.region,
    u.country,
    u.device_type,
    u.ab_cohort,
    s.days_since_last_watch,
    s.total_watch_hours,
    s.avg_completion_pct,
    s.reco_click_ratio,
    s.churn_risk_score,
    s.churn_segment
FROM user_engagement_scores s
JOIN dim_user u ON s.user_id = u.user_id
ORDER BY s.churn_risk_score DESC, s.days_since_last_watch DESC
LIMIT 25;


-- 9. Catalog Performance & Content-Based Similarity Recommendations
SELECT
    t.title_id,
    t.title_name,
    t.content_type,
    t.primary_genre,
    t.imdb_score,
    t.similar_title_reco,
    COUNT(f.event_id) AS total_events,
    ROUND(SUM(f.watch_minutes) / 60.0, 2) AS total_watch_hours,
    ROUND(AVG(f.completion_pct), 2) AS avg_completion_pct
FROM dim_title t
LEFT JOIN fact_streaming_events f ON t.title_id = f.title_id
GROUP BY
    t.title_id,
    t.title_name,
    t.content_type,
    t.primary_genre,
    t.imdb_score,
    t.similar_title_reco
ORDER BY total_watch_hours DESC;
