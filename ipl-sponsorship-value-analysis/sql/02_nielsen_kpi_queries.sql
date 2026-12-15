-- ============================================================================
-- Nielsen Sports Analytical SQL Queries — IPL Sponsorship Value Analysis
-- Covers: CPM, CPE, Share-of-Voice, Category Saturation, Playoff Uplift,
--         Undervalued vs Overpriced Deals, and Digital Bundling ROI
-- ============================================================================

-- Q1: Portfolio Executive Summary
SELECT
    COUNT(*) AS total_contracts,
    ROUND(SUM(annual_fee_cr), 2) AS total_spend_cr,
    ROUND(SUM(total_emv_cr), 2) AS total_emv_cr,
    ROUND(SUM(total_emv_cr) / SUM(annual_fee_cr), 2) AS portfolio_roi_multiple,
    ROUND((SUM(annual_fee_cr) * 10000.0) / SUM(total_quality_impressions_m), 1) AS weighted_blended_cpm_inr,
    ROUND((SUM(annual_fee_cr) * 10000.0) / SUM(social_engagements_k), 1) AS weighted_cpe_inr
FROM v_sponsor_valuation_summary;

-- Q2: Top 7 High-ROI Bargains vs Bottom 5 Overpriced / Under-Leveraged Deals
SELECT
    sponsor_id,
    brand_name,
    franchise_id,
    asset_name,
    annual_fee_cr,
    total_emv_cr,
    roi_multiple,
    blended_cpm_inr,
    cpe_inr,
    deal_verdict
FROM v_sponsor_valuation_summary
ORDER BY roi_multiple DESC
LIMIT 7;

SELECT
    sponsor_id,
    brand_name,
    franchise_id,
    asset_name,
    annual_fee_cr,
    total_emv_cr,
    roi_multiple,
    blended_cpm_inr,
    cpe_inr,
    deal_verdict
FROM v_sponsor_valuation_summary
ORDER BY roi_multiple ASC
LIMIT 5;

-- Q3: Asset Tier Economics (CPM, CPE, QI, ROI Multiple)
SELECT
    asset_id,
    asset_name,
    COUNT(*) AS contracts,
    ROUND(AVG(annual_fee_cr), 2) AS avg_fee_cr,
    ROUND(AVG(total_emv_cr), 2) AS avg_emv_cr,
    ROUND(AVG(avg_quality_index), 1) AS avg_qi,
    ROUND(AVG(roi_multiple), 2) AS avg_roi_multiple,
    ROUND(AVG(blended_cpm_inr), 1) AS avg_blended_cpm_inr,
    ROUND(AVG(cpe_inr), 1) AS avg_cpe_inr,
    ROUND(AVG(purchase_intent_lift_pct), 1) AS avg_intent_lift_pct
FROM v_sponsor_valuation_summary
GROUP BY asset_id, asset_name
ORDER BY avg_roi_multiple DESC;

-- Q4: Share-of-Voice & Category Saturation Analysis
WITH totals AS (
    SELECT
        SUM(annual_fee_cr) AS league_spend_cr,
        SUM(total_emv_cr) AS league_emv_cr
    FROM v_sponsor_valuation_summary
)
SELECT
    s.category,
    COUNT(*) AS brand_count,
    ROUND(SUM(s.annual_fee_cr), 2) AS category_spend_cr,
    ROUND(SUM(s.annual_fee_cr) * 100.0 / t.league_spend_cr, 1) AS spend_share_pct,
    ROUND(SUM(s.total_emv_cr) * 100.0 / t.league_emv_cr, 1) AS emv_sov_pct,
    ROUND(AVG(s.roi_multiple), 2) AS avg_roi_multiple,
    ROUND(AVG(s.aided_recall_pct), 1) AS avg_aided_recall_pct
FROM v_sponsor_valuation_summary s
CROSS JOIN totals t
GROUP BY s.category, t.league_spend_cr, t.league_emv_cr
ORDER BY category_spend_cr DESC;

-- Q5: Playoff Stage Uplift (League vs Qualifier/Eliminator vs Final)
SELECT
    CASE WHEN is_playoff = 1 THEN stage ELSE 'League Stage' END AS match_stage,
    COUNT(DISTINCT match_id) AS match_count,
    ROUND(AVG(tv_reach_millions), 2) AS avg_tv_reach_m,
    ROUND(AVG(ott_views_millions), 2) AS avg_ott_views_m,
    ROUND(AVG(quality_index), 2) AS avg_qi,
    ROUND(AVG(total_emv_cr), 2) AS avg_sponsor_emv_per_match_cr
FROM v_match_exposure_valuation
GROUP BY CASE WHEN is_playoff = 1 THEN stage ELSE 'League Stage' END
ORDER BY avg_sponsor_emv_per_match_cr DESC;

-- Q6: Digital-Bundled vs Unbundled Commercial Performance
SELECT
    CASE WHEN is_bundled_digital = 1 THEN 'Bundled w/ Digital Add-On' ELSE 'Unbundled Physical Only' END AS bundle_status,
    COUNT(*) AS contracts,
    ROUND(AVG(roi_multiple), 2) AS avg_roi_multiple,
    ROUND(AVG(blended_cpm_inr), 1) AS avg_blended_cpm_inr,
    ROUND(AVG(cpe_inr), 1) AS avg_cpe_inr,
    ROUND(AVG(aided_recall_pct), 1) AS avg_aided_recall_pct,
    ROUND(AVG(purchase_intent_lift_pct), 1) AS avg_intent_lift_pct
FROM v_sponsor_valuation_summary
GROUP BY is_bundled_digital
ORDER BY avg_roi_multiple DESC;

-- Q7: Franchise Commercial Yield Ranking (Rights Holder Perspective)
SELECT
    franchise_id,
    franchise_name,
    market_tier,
    made_playoffs,
    active_sponsors,
    total_sponsorship_rev_cr,
    total_emv_delivered_cr,
    emv_to_fee_ratio,
    avg_blended_cpm_inr,
    avg_intent_lift_pct
FROM v_franchise_valuation
ORDER BY emv_to_fee_ratio DESC;
