-- ============================================================================
-- IPL Sponsorship Value Analysis — Nielsen Sports-Style SQLite Schema & Views
-- ============================================================================

DROP VIEW IF EXISTS v_franchise_valuation;
DROP VIEW IF EXISTS v_sponsor_valuation_summary;
DROP VIEW IF EXISTS v_match_exposure_valuation;

DROP TABLE IF EXISTS fan_brand_survey;
DROP TABLE IF EXISTS exposure_logs;
DROP TABLE IF EXISTS matches;
DROP TABLE IF EXISTS sponsors;
DROP TABLE IF EXISTS asset_tiers;
DROP TABLE IF EXISTS franchises;

CREATE TABLE franchises (
    franchise_id TEXT PRIMARY KEY,
    franchise_name TEXT NOT NULL,
    market_tier TEXT NOT NULL,
    home_venue TEXT NOT NULL,
    stadium_capacity INTEGER NOT NULL,
    social_followers_m REAL NOT NULL,
    broadcast_pull_index REAL NOT NULL,
    made_playoffs INTEGER NOT NULL CHECK (made_playoffs IN (0, 1))
);

CREATE TABLE asset_tiers (
    asset_id TEXT PRIMARY KEY,
    asset_name TEXT NOT NULL,
    asset_group TEXT NOT NULL,
    prominence_weight REAL NOT NULL,
    base_clarity REAL NOT NULL,
    avg_clutter_count REAL NOT NULL,
    base_live_share REAL NOT NULL,
    benchmark_fee_cr REAL NOT NULL
);

CREATE TABLE sponsors (
    sponsor_id TEXT PRIMARY KEY,
    brand_name TEXT NOT NULL,
    category TEXT NOT NULL,
    franchise_id TEXT NOT NULL REFERENCES franchises(franchise_id),
    asset_id TEXT NOT NULL REFERENCES asset_tiers(asset_id),
    annual_fee_cr REAL NOT NULL,
    is_bundled_digital INTEGER NOT NULL CHECK (is_bundled_digital IN (0, 1)),
    primary_objective TEXT NOT NULL
);

CREATE TABLE matches (
    match_id TEXT PRIMARY KEY,
    match_number INTEGER NOT NULL,
    stage TEXT NOT NULL,
    home_team TEXT NOT NULL REFERENCES franchises(franchise_id),
    away_team TEXT NOT NULL REFERENCES franchises(franchise_id),
    venue TEXT NOT NULL,
    is_weekend INTEGER NOT NULL CHECK (is_weekend IN (0, 1)),
    is_playoff INTEGER NOT NULL CHECK (is_playoff IN (0, 1)),
    closeness_index REAL NOT NULL,
    tv_reach_millions REAL NOT NULL,
    ott_views_millions REAL NOT NULL,
    stadium_attendance INTEGER NOT NULL
);

CREATE TABLE exposure_logs (
    match_id TEXT NOT NULL REFERENCES matches(match_id),
    sponsor_id TEXT NOT NULL REFERENCES sponsors(sponsor_id),
    franchise_id TEXT NOT NULL REFERENCES franchises(franchise_id),
    asset_id TEXT NOT NULL REFERENCES asset_tiers(asset_id),
    raw_tv_seconds REAL NOT NULL,
    ott_brand_impressions_m REAL NOT NULL,
    clarity_score REAL NOT NULL,
    clutter_count INTEGER NOT NULL,
    live_play_share REAL NOT NULL,
    social_mentions_k REAL NOT NULL,
    social_engagements_k REAL NOT NULL,
    PRIMARY KEY (match_id, sponsor_id)
);

CREATE TABLE fan_brand_survey (
    sponsor_id TEXT PRIMARY KEY REFERENCES sponsors(sponsor_id),
    aided_recall_pct REAL NOT NULL,
    unaided_recall_pct REAL NOT NULL,
    brand_favorability_lift_pct REAL NOT NULL,
    purchase_intent_lift_pct REAL NOT NULL,
    primary_touchpoint TEXT NOT NULL,
    survey_sample_n INTEGER NOT NULL
);

-- ============================================================================
-- Derived Analytical Views (Reconciles 1:1 with Python & Excel Model)
-- ============================================================================

CREATE VIEW v_match_exposure_valuation AS
WITH base AS (
    SELECT
        e.match_id,
        m.match_number,
        m.stage,
        m.is_weekend,
        m.is_playoff,
        m.closeness_index,
        m.tv_reach_millions,
        m.ott_views_millions,
        e.sponsor_id,
        s.brand_name,
        s.category,
        s.annual_fee_cr,
        s.is_bundled_digital,
        e.franchise_id,
        f.franchise_name,
        f.market_tier,
        f.made_playoffs,
        e.asset_id,
        a.asset_name,
        a.asset_group,
        a.prominence_weight,
        e.raw_tv_seconds,
        e.ott_brand_impressions_m,
        e.clarity_score,
        e.clutter_count,
        e.live_play_share,
        e.social_mentions_k,
        e.social_engagements_k,
        (
            a.prominence_weight
            * e.clarity_score
            * (1.0 / (1.0 + 0.12 * (e.clutter_count - 1.0)))
            * (0.65 + 0.35 * e.live_play_share)
            * (0.85 + 0.30 * m.closeness_index + CASE WHEN m.is_playoff = 1 THEN 0.15 ELSE 0.0 END)
        ) AS raw_qi
    FROM exposure_logs e
    JOIN matches m ON e.match_id = m.match_id
    JOIN asset_tiers a ON e.asset_id = a.asset_id
    JOIN sponsors s ON e.sponsor_id = s.sponsor_id
    JOIN franchises f ON e.franchise_id = f.franchise_id
),
qi_calc AS (
    SELECT
        *,
        CASE
            WHEN raw_qi < 0.05 THEN 5.0
            WHEN raw_qi > 1.00 THEN 100.0
            ELSE raw_qi * 100.0
        END AS quality_index
    FROM base
)
SELECT
    *,
    (raw_tv_seconds / 30.0) * (quality_index / 100.0) * 0.245 * (tv_reach_millions / 35.0) AS tv_emv_cr,
    (ott_brand_impressions_m * (quality_index / 100.0) * 210.0) / 10000.0 AS ott_emv_cr,
    (social_engagements_k * 18.0) / 10000.0 AS social_emv_cr,
    (
        (raw_tv_seconds / 30.0) * (quality_index / 100.0) * 0.245 * (tv_reach_millions / 35.0)
        + (ott_brand_impressions_m * (quality_index / 100.0) * 210.0) / 10000.0
        + (social_engagements_k * 18.0) / 10000.0
    ) AS total_emv_cr,
    tv_reach_millions * (raw_tv_seconds / 45.0) * (quality_index / 100.0) AS tv_quality_impressions_m,
    ott_brand_impressions_m * (quality_index / 100.0) AS ott_quality_impressions_m,
    (
        tv_reach_millions * (raw_tv_seconds / 45.0) * (quality_index / 100.0)
        + ott_brand_impressions_m * (quality_index / 100.0)
        + social_mentions_k / 1000.0
    ) AS total_quality_impressions_m
FROM qi_calc;


CREATE VIEW v_sponsor_valuation_summary AS
WITH agg AS (
    SELECT
        sponsor_id,
        COUNT(*) AS matches_played,
        SUM(is_playoff) AS playoff_matches,
        ROUND(SUM(raw_tv_seconds), 1) AS total_raw_tv_sec,
        ROUND(AVG(quality_index), 2) AS avg_quality_index,
        ROUND(SUM(tv_quality_impressions_m), 2) AS tv_quality_impressions_m,
        ROUND(SUM(ott_quality_impressions_m), 2) AS ott_quality_impressions_m,
        ROUND(SUM(total_quality_impressions_m), 2) AS total_quality_impressions_m,
        ROUND(SUM(social_mentions_k), 1) AS social_mentions_k,
        ROUND(SUM(social_engagements_k), 1) AS social_engagements_k,
        ROUND(SUM(tv_emv_cr), 2) AS tv_emv_cr,
        ROUND(SUM(ott_emv_cr), 2) AS ott_emv_cr,
        ROUND(SUM(social_emv_cr), 2) AS social_emv_cr,
        ROUND(SUM(total_emv_cr), 2) AS total_emv_cr
    FROM v_match_exposure_valuation
    GROUP BY sponsor_id
)
SELECT
    s.sponsor_id,
    s.brand_name,
    s.category,
    s.franchise_id,
    f.franchise_name,
    f.market_tier,
    f.made_playoffs,
    s.asset_id,
    at.asset_name,
    at.asset_group,
    s.annual_fee_cr,
    s.is_bundled_digital,
    s.primary_objective,
    a.matches_played,
    a.playoff_matches,
    a.total_raw_tv_sec,
    a.avg_quality_index,
    a.total_quality_impressions_m,
    a.social_engagements_k,
    a.tv_emv_cr,
    a.ott_emv_cr,
    a.social_emv_cr,
    a.total_emv_cr,
    ROUND(a.total_emv_cr - s.annual_fee_cr, 2) AS net_value_surplus_cr,
    ROUND(a.total_emv_cr / s.annual_fee_cr, 2) AS roi_multiple,
    ROUND((s.annual_fee_cr * 10000.0) / a.total_quality_impressions_m, 1) AS blended_cpm_inr,
    ROUND((s.annual_fee_cr * 10000.0) / a.social_engagements_k, 1) AS cpe_inr,
    CASE
        WHEN (a.total_emv_cr / s.annual_fee_cr) >= 2.00 THEN 'High-ROI Bargain'
        WHEN (a.total_emv_cr / s.annual_fee_cr) >= 1.35 THEN 'Fair Market Value'
        ELSE 'Overpriced / Under-Leveraged'
    END AS deal_verdict,
    fb.aided_recall_pct,
    fb.unaided_recall_pct,
    fb.brand_favorability_lift_pct,
    fb.purchase_intent_lift_pct,
    fb.primary_touchpoint
FROM sponsors s
JOIN franchises f ON s.franchise_id = f.franchise_id
JOIN asset_tiers at ON s.asset_id = at.asset_id
JOIN agg a ON s.sponsor_id = a.sponsor_id
JOIN fan_brand_survey fb ON s.sponsor_id = fb.sponsor_id;


CREATE VIEW v_franchise_valuation AS
SELECT
    f.franchise_id,
    f.franchise_name,
    f.market_tier,
    f.made_playoffs,
    COUNT(s.sponsor_id) AS active_sponsors,
    ROUND(SUM(s.annual_fee_cr), 2) AS total_sponsorship_rev_cr,
    ROUND(SUM(s.total_emv_cr), 2) AS total_emv_delivered_cr,
    ROUND(SUM(s.total_emv_cr) / SUM(s.annual_fee_cr), 2) AS emv_to_fee_ratio,
    ROUND(AVG(s.blended_cpm_inr), 1) AS avg_blended_cpm_inr,
    ROUND(AVG(s.aided_recall_pct), 1) AS avg_aided_recall_pct,
    ROUND(AVG(s.purchase_intent_lift_pct), 1) AS avg_intent_lift_pct
FROM franchises f
JOIN v_sponsor_valuation_summary s ON f.franchise_id = s.franchise_id
GROUP BY f.franchise_id, f.franchise_name, f.market_tier, f.made_playoffs;
