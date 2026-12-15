"""Generate realistic multi-source IPL Sponsorship & Media Valuation raw datasets.

Creates reproducible CSV files in data/raw/:
- franchises.csv (10 IPL teams)
- asset_tiers.csv (6 sponsorship inventory tiers)
- sponsors.csv (28 brand contracts across 8 industry categories)
- matches.csv (74 season matches: 70 League + 4 Playoffs)
- exposure_logs.csv (Match x Sponsor broadcast, OTT, and social telemetry)
- fan_brand_survey.csv (Post-season brand recall & purchase intent lift survey)

Note: Calibrated synthetic benchmark dataset modeled on publicly reported IPL
commercial ranges for portfolio demonstration.
"""

from __future__ import annotations

import itertools
import numpy as np
import pandas as pd

from src.config import DATA_RAW_DIR, RANDOM_SEED


def build_franchises() -> pd.DataFrame:
    rows = [
        ("MI", "Mumbai Indians", "Legacy Mega-Brand", "Wankhede Stadium", 33100, 44.5, 1.32, 0),
        ("CSK", "Chennai Super Kings", "Legacy Mega-Brand", "MA Chidambaram Stadium", 38000, 46.2, 1.36, 0),
        ("RCB", "Royal Challengers Bengaluru", "Legacy Mega-Brand", "M. Chinnaswamy Stadium", 35000, 48.0, 1.38, 1),
        ("KKR", "Kolkata Knight Riders", "Challenger Contender", "Eden Gardens", 66000, 34.8, 1.18, 1),
        ("SRH", "Sunrisers Hyderabad", "Challenger Contender", "Rajiv Gandhi Intl. Stadium", 39000, 25.4, 1.12, 1),
        ("RR", "Rajasthan Royals", "Challenger Contender", "Sawai Mansingh Stadium", 28500, 23.1, 1.07, 1),
        ("GT", "Gujarat Titans", "Challenger Contender", "Narendra Modi Stadium", 92000, 21.8, 1.09, 0),
        ("LSG", "Lucknow Super Giants", "Emerging Value", "BRSABV Ekana Stadium", 47500, 16.5, 0.94, 0),
        ("DC", "Delhi Capitals", "Emerging Value", "Arun Jaitley Stadium", 35200, 19.2, 0.96, 0),
        ("PBKS", "Punjab Kings", "Emerging Value", "Maharaja Yadavindra Singh Stadium", 33000, 17.4, 0.91, 0),
    ]
    return pd.DataFrame(
        rows,
        columns=[
            "franchise_id",
            "franchise_name",
            "market_tier",
            "home_venue",
            "stadium_capacity",
            "social_followers_m",
            "broadcast_pull_index",
            "made_playoffs",
        ],
    )


def build_asset_tiers() -> pd.DataFrame:
    rows = [
        ("AT01", "Jersey Front (Principal)", "On-Jersey", 1.00, 0.91, 2.1, 0.78, 38.0),
        ("AT02", "Jersey Back (Lead)", "On-Jersey", 0.72, 0.80, 2.7, 0.74, 17.5),
        ("AT03", "Lead Arm / Sleeve", "On-Jersey", 0.60, 0.75, 3.2, 0.72, 10.5),
        ("AT04", "Helmet / Cap Front", "On-Jersey", 0.50, 0.69, 3.6, 0.70, 6.8),
        ("AT05", "Boundary LED Perimeter", "In-Stadia", 0.43, 0.64, 5.4, 0.84, 8.2),
        ("AT06", "Digital & Social Branded Content", "Digital Bundle", 0.84, 0.93, 1.3, 0.90, 5.5),
    ]
    return pd.DataFrame(
        rows,
        columns=[
            "asset_id",
            "asset_name",
            "asset_group",
            "prominence_weight",
            "base_clarity",
            "avg_clutter_count",
            "base_live_share",
            "benchmark_fee_cr",
        ],
    )


def build_sponsors() -> pd.DataFrame:
    # (sponsor_id, brand_name, category, franchise_id, asset_id, annual_fee_cr, is_bundled_digital, objective)
    # Calibrated so we observe realistic ROI dispersion:
    # - Legacy Jersey Front carries steep fee premiums (often 1.1x - 1.5x ROI)
    # - Playoff contenders + Sleeve/Back/Digital bundles deliver strong 2.2x - 3.6x ROI
    # - Cluttered Boundary LED deals on non-playoff teams can dip below 1.25x
    rows = [
        ("SP01", "Dream11", "Fantasy Gaming", "MI", "AT01", 62.0, 1, "Mass Acquisition"),
        ("SP02", "Jio Digital", "Telecom & OTT", "MI", "AT02", 24.5, 1, "Ecosystem Retention"),
        ("SP03", "Astral Pipes", "Building Materials", "MI", "AT05", 11.5, 0, "B2B & Mass Recall"),
        ("SP04", "TVS Eurogrip", "Auto & EV", "CSK", "AT01", 58.0, 0, "Pan-India Brand Equity"),
        ("SP05", "Gulf Oil", "Auto & EV", "CSK", "AT03", 14.5, 1, "Dealer & Fan Loyalty"),
        ("SP06", "Etihad Airways", "Travel & Mobility", "CSK", "AT02", 25.0, 0, "Premium Awareness"),
        ("SP07", "Qatar Airways", "Travel & Mobility", "RCB", "AT01", 64.0, 1, "Global Reach"),
        ("SP08", "Puma India", "Apparel & Footwear", "RCB", "AT03", 13.8, 1, "Youth & Merch Sales"),
        ("SP09", "KEI Wires", "Building Materials", "RCB", "AT04", 7.8, 0, "Trade Recall"),
        ("SP10", "My11Circle", "Fantasy Gaming", "KKR", "AT01", 34.0, 1, "User Signups"),
        ("SP11", "BKT Tires", "Auto & EV", "KKR", "AT02", 14.0, 1, "Global & Rural Recall"),
        ("SP12", "Lux Cozi", "Apparel & Footwear", "KKR", "AT03", 8.2, 0, "Mass Awareness"),
        ("SP13", "Campa Cola", "FMCG & Beverages", "SRH", "AT01", 29.0, 1, "Summer Distribution"),
        ("SP14", "Ather Energy", "Auto & EV", "SRH", "AT06", 5.2, 1, "EV Consideration"),
        ("SP15", "Bajaj Finserv", "Fintech & UPI", "SRH", "AT03", 9.0, 1, "App Installs"),
        ("SP16", "Luminous Power", "Consumer Tech & E-Comm", "RR", "AT01", 27.5, 0, "Seasonal Sales"),
        ("SP17", "Dollar Industries", "Apparel & Footwear", "RR", "AT02", 12.2, 0, "Tier-2 Penetration"),
        ("SP18", "PhonePe", "Fintech & UPI", "RR", "AT06", 4.8, 1, "UPI Habit Growth"),
        ("SP19", "Dream11 Gujarat", "Fantasy Gaming", "GT", "AT01", 38.0, 0, "Matchday Engagement"),
        ("SP20", "Acko Insurance", "Fintech & UPI", "GT", "AT04", 6.9, 1, "Digital Policy Quote"),
        ("SP21", "BKT Agri", "Auto & EV", "GT", "AT05", 9.8, 0, "Broad Visibility"),
        ("SP22", "My11Circle LSG", "Fantasy Gaming", "LSG", "AT01", 31.0, 0, "North India Share"),
        ("SP23", "Greenply", "Building Materials", "LSG", "AT05", 8.6, 0, "Regional Recall"),
        ("SP24", "Boat Lifestyle", "Consumer Tech & E-Comm", "LSG", "AT06", 4.2, 1, "Gen-Z Engagement"),
        ("SP25", "Hero FinCorp", "Fintech & UPI", "DC", "AT01", 33.5, 0, "Retail Loan Leads"),
        ("SP26", "DP World", "Travel & Mobility", "DC", "AT02", 16.5, 0, "Enterprise Presence"),
        ("SP27", "EbixCash", "Fintech & UPI", "PBKS", "AT01", 26.0, 0, "Brand Visibility"),
        ("SP28", "Campa Energy", "FMCG & Beverages", "PBKS", "AT03", 7.4, 1, "Youth Sampling"),
    ]
    return pd.DataFrame(
        rows,
        columns=[
            "sponsor_id",
            "brand_name",
            "category",
            "franchise_id",
            "asset_id",
            "annual_fee_cr",
            "is_bundled_digital",
            "primary_objective",
        ],
    )


def build_matches(franchises_df: pd.DataFrame, rng: np.random.Generator) -> pd.DataFrame:
    teams = franchises_df["franchise_id"].tolist()
    pull_map = franchises_df.set_index("franchise_id")["broadcast_pull_index"].to_dict()
    venue_map = franchises_df.set_index("franchise_id")["home_venue"].to_dict()
    cap_map = franchises_df.set_index("franchise_id")["stadium_capacity"].to_dict()

    # Create a 70-match league schedule (14 matches per team: 7 home, 7 away)
    # Using cyclic round-robin (9 rounds * 5 matches = 45) + 25 reverse fixtures = 70
    # More simply: take double round-robin (90 matches) and trim 2 balanced home-away pairs per team,
    # or build a clean 14-round balanced schedule. Let's construct an exact 14-match-per-team schedule:
    # Two groups of 5 teams: play own group twice (4*2=8) + other group once (5) + 1 rivalry match (1) = 14!
    #Wait: let's verify!
    # Group A: MI, CSK, KKR, RR, DC (5 teams)
    # Group B: RCB, SRH, GT, LSG, PBKS (5 teams)
    # Pairings:
    # 1) Within Group A double round robin: 5*4 = 20 matches (4H, 4A each)
    # 2) Within Group B double round robin: 5*4 = 20 matches (4H, 4A each)
    # 3) Cross-group: every A vs every B once = 25 matches (let's alternate H/A cleanly: 12 or 13 H/A -> wait if 5 cross matches, let's balance with the rivalry match!)
    # Actually let's use exact bipartite matching + 1 extra paired round so every team has 7H and 7A!
    group_a = ["MI", "CSK", "KKR", "RR", "DC"]
    group_b = ["RCB", "SRH", "GT", "LSG", "PBKS"]
    fixtures: list[tuple[str, str]] = []

    for grp in (group_a, group_b):
        for t1, t2 in itertools.combinations(grp, 2):
            fixtures.append((t1, t2))
            fixtures.append((t2, t1))

    # Cross-group: 5x5 = 25 matches. Assign home so A[i] hosts B[j] when (j - i) % 5 in {0, 1, 2}, else B[j] hosts A[i]
    # Wait: then each A gets 3H, 2A; each B gets 2H, 3A.
    # Add 5 rivalry matches where B[i] hosts A[i] -> each A gets 3H+0H = 3H, 3A cross; wait:
    # If each A gets 3H,2A in cross, and B[i] hosts A[i] in rivalry (so A gets +1A, B gets +1H):
    # Then each A has 3H + 3A = 6 cross+rivalry (+ 4H + 4A intra = 7H, 7A)!
    # And each B has 2H+1H=3H, 3A cross+rivalry (+ 4H + 4A intra = 7H, 7A)!
    for i, a in enumerate(group_a):
        for j, b in enumerate(group_b):
            if (j - i) % 5 in (0, 1, 2):
                fixtures.append((a, b))
            else:
                fixtures.append((b, a))
    for a, b in zip(group_a, group_b):
        fixtures.append((b, a))

    assert len(fixtures) == 70
    rng.shuffle(fixtures)

    match_rows = []
    for idx, (home, away) in enumerate(fixtures, start=1):
        is_weekend = 1 if idx % 7 in (5, 6, 0) else 0
        avg_pull = (pull_map[home] + pull_map[away]) / 2.0
        closeness = float(np.clip(rng.normal(0.68, 0.16), 0.32, 0.99))
        tv_reach = float(
            np.clip(
                31.0 * avg_pull * (1.12 if is_weekend else 0.96) * (0.90 + 0.22 * closeness)
                + rng.normal(0, 2.2),
                18.0,
                68.0,
            )
        )
        ott_views = float(
            np.clip(
                tv_reach * rng.uniform(1.18, 1.42) + rng.normal(0, 2.5),
                22.0,
                92.0,
            )
        )
        attendance = int(np.clip(cap_map[home] * rng.uniform(0.84, 0.99), 20000, cap_map[home]))
        match_rows.append(
            (
                f"M{idx:02d}",
                idx,
                "League",
                home,
                away,
                venue_map[home],
                is_weekend,
                0,
                round(closeness, 3),
                round(tv_reach, 2),
                round(ott_views, 2),
                attendance,
            )
        )

    # 4 Playoff Matches among KKR, SRH, RR, RCB
    playoffs = [
        ("M71", 71, "Qualifier 1", "KKR", "SRH", "Narendra Modi Stadium", 92000),
        ("M72", 72, "Eliminator", "RR", "RCB", "Narendra Modi Stadium", 92000),
        ("M73", 73, "Qualifier 2", "SRH", "RR", "MA Chidambaram Stadium", 38000),
        ("M74", 74, "Final", "KKR", "SRH", "MA Chidambaram Stadium", 38000),
    ]
    for m_id, m_num, stage, home, away, venue, cap in playoffs:
        avg_pull = (pull_map[home] + pull_map[away]) / 2.0
        stage_mult = 1.45 if stage == "Final" else 1.24
        closeness = float(np.clip(rng.normal(0.86, 0.08), 0.70, 0.99))
        tv_reach = float(np.clip(44.0 * avg_pull * stage_mult + rng.normal(0, 2.0), 42.0, 96.0))
        ott_views = float(np.clip(tv_reach * rng.uniform(1.35, 1.55), 55.0, 140.0))
        match_rows.append(
            (
                m_id,
                m_num,
                stage,
                home,
                away,
                venue,
                1,
                1,
                round(closeness, 3),
                round(tv_reach, 2),
                round(ott_views, 2),
                int(cap * 0.99),
            )
        )

    return pd.DataFrame(
        match_rows,
        columns=[
            "match_id",
            "match_number",
            "stage",
            "home_team",
            "away_team",
            "venue",
            "is_weekend",
            "is_playoff",
            "closeness_index",
            "tv_reach_millions",
            "ott_views_millions",
            "stadium_attendance",
        ],
    )


def build_exposure_logs(
    matches_df: pd.DataFrame,
    sponsors_df: pd.DataFrame,
    asset_tiers_df: pd.DataFrame,
    franchises_df: pd.DataFrame,
    rng: np.random.Generator,
) -> pd.DataFrame:
    asset_map = asset_tiers_df.set_index("asset_id").to_dict("index")
    fran_map = franchises_df.set_index("franchise_id").to_dict("index")

    logs = []
    for _, m in matches_df.iterrows():
        playing = (m["home_team"], m["away_team"])
        match_sponsors = sponsors_df[sponsors_df["franchise_id"].isin(playing)]
        playoff_boost = 1.22 if m["is_playoff"] == 1 else 1.0
        closeness_boost = 0.85 + 0.30 * m["closeness_index"]

        for _, sp in match_sponsors.iterrows():
            at = asset_map[sp["asset_id"]]
            fr = fran_map[sp["franchise_id"]]
            asset_id = sp["asset_id"]

            # Raw TV exposure seconds per match varies by asset type
            if asset_id == "AT01":  # Jersey Front
                base_sec = 410.0
            elif asset_id == "AT02":  # Jersey Back
                base_sec = 250.0
            elif asset_id == "AT03":  # Lead Arm / Sleeve
                base_sec = 215.0
            elif asset_id == "AT04":  # Helmet / Cap
                base_sec = 165.0
            elif asset_id == "AT05":  # Boundary LED
                base_sec = 320.0
            else:  # AT06 Digital & Social Branded Content (fewer linear TV seconds, massive OTT/social)
                base_sec = 42.0

            raw_tv_sec = float(
                np.clip(
                    base_sec * closeness_boost * (1.10 if m["is_playoff"] else 1.0) * rng.normal(1.0, 0.11),
                    25.0,
                    720.0,
                )
            )

            # Clarity, clutter, live play share
            clarity = float(np.clip(at["base_clarity"] + rng.normal(0, 0.04), 0.45, 0.98))
            clutter = int(np.clip(round(at["avg_clutter_count"] + rng.normal(0, 0.6)), 1, 8))
            live_share = float(np.clip(at["base_live_share"] + rng.normal(0, 0.05), 0.50, 0.98))

            # OTT quality-adjusted impressions (Millions) driven by match OTT views, asset visibility & digital bundling
            bundle_mult = 1.38 if sp["is_bundled_digital"] == 1 else 0.92
            if asset_id == "AT06":
                ott_imp_factor = 0.29
            elif asset_id == "AT01":
                ott_imp_factor = 0.34
            elif asset_id == "AT02":
                ott_imp_factor = 0.24
            elif asset_id == "AT03":
                ott_imp_factor = 0.21
            elif asset_id == "AT05":
                ott_imp_factor = 0.18
            else:
                ott_imp_factor = 0.16

            ott_impr_m = float(
                np.clip(
                    m["ott_views_millions"] * ott_imp_factor * bundle_mult * rng.normal(1.0, 0.10),
                    2.5,
                    65.0,
                )
            )

            # Social mentions & engagements (Thousands)
            social_base = (fr["social_followers_m"] * 1.55) * playoff_boost * closeness_boost
            if asset_id == "AT06":
                social_asset_mult = 1.75
            elif asset_id == "AT01":
                social_asset_mult = 1.35
            elif asset_id in ("AT02", "AT03"):
                social_asset_mult = 0.88
            else:
                social_asset_mult = 0.48

            social_bundle_mult = 1.45 if sp["is_bundled_digital"] == 1 else 0.85
            social_mentions_k = float(
                np.clip(social_base * social_asset_mult * social_bundle_mult * rng.normal(1.0, 0.14), 5.0, 450.0)
            )
            eng_rate = rng.uniform(2.6, 3.8) if (asset_id == "AT06" or sp["is_bundled_digital"] == 1) else rng.uniform(1.6, 2.5)
            social_engagements_k = float(round(social_mentions_k * eng_rate, 1))

            logs.append(
                (
                    m["match_id"],
                    sp["sponsor_id"],
                    sp["franchise_id"],
                    asset_id,
                    round(raw_tv_sec, 1),
                    round(ott_impr_m, 2),
                    round(clarity, 3),
                    clutter,
                    round(live_share, 3),
                    round(social_mentions_k, 1),
                    social_engagements_k,
                )
            )

    return pd.DataFrame(
        logs,
        columns=[
            "match_id",
            "sponsor_id",
            "franchise_id",
            "asset_id",
            "raw_tv_seconds",
            "ott_brand_impressions_m",
            "clarity_score",
            "clutter_count",
            "live_play_share",
            "social_mentions_k",
            "social_engagements_k",
        ],
    )


def build_fan_survey(
    sponsors_df: pd.DataFrame,
    franchises_df: pd.DataFrame,
    asset_tiers_df: pd.DataFrame,
    rng: np.random.Generator,
) -> pd.DataFrame:
    fran_map = franchises_df.set_index("franchise_id").to_dict("index")
    asset_map = asset_tiers_df.set_index("asset_id").to_dict("index")
    cat_counts = sponsors_df["category"].value_counts().to_dict()

    rows = []
    for _, sp in sponsors_df.iterrows():
        fr = fran_map[sp["franchise_id"]]
        at = asset_map[sp["asset_id"]]
        sat = cat_counts[sp["category"]]  # higher category clutter slightly dampens recall lift

        prominence = at["prominence_weight"]
        bundle_lift = 7.5 if sp["is_bundled_digital"] == 1 else 0.0
        playoff_lift = 4.2 if fr["made_playoffs"] == 1 else 0.0
        saturation_penalty = max(0.0, (sat - 2) * 1.8)

        aided_recall = float(
            np.clip(
                28.0 + 30.0 * prominence + bundle_lift + playoff_lift - saturation_penalty + rng.normal(0, 3.2),
                24.0,
                84.0,
            )
        )
        unaided_recall = float(np.clip(aided_recall * rng.uniform(0.36, 0.50), 8.0, 44.0))
        favorability_lift = float(
            np.clip(
                6.0 + 10.5 * prominence + (3.8 if sp["is_bundled_digital"] else 0.0) - saturation_penalty * 0.4 + rng.normal(0, 1.5),
                4.5,
                26.0,
            )
        )
        intent_lift = float(np.clip(favorability_lift * rng.uniform(0.58, 0.78), 3.0, 20.0))

        if sp["asset_id"] == "AT06":
            touchpoint = "OTT & Social"
        elif sp["is_bundled_digital"] == 1:
            touchpoint = "Multi-Platform (TV+OTT+Social)"
        elif sp["asset_id"] == "AT05":
            touchpoint = "Linear TV & In-Stadia"
        else:
            touchpoint = "Linear TV + OTT"

        rows.append(
            (
                sp["sponsor_id"],
                round(aided_recall, 1),
                round(unaided_recall, 1),
                round(favorability_lift, 1),
                round(intent_lift, 1),
                touchpoint,
                int(rng.integers(1400, 2200)),
            )
        )

    return pd.DataFrame(
        rows,
        columns=[
            "sponsor_id",
            "aided_recall_pct",
            "unaided_recall_pct",
            "brand_favorability_lift_pct",
            "purchase_intent_lift_pct",
            "primary_touchpoint",
            "survey_sample_n",
        ],
    )


def main() -> None:
    DATA_RAW_DIR.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(RANDOM_SEED)

    franchises_df = build_franchises()
    asset_tiers_df = build_asset_tiers()
    sponsors_df = build_sponsors()
    matches_df = build_matches(franchises_df, rng)
    exposure_logs_df = build_exposure_logs(matches_df, sponsors_df, asset_tiers_df, franchises_df, rng)
    fan_survey_df = build_fan_survey(sponsors_df, franchises_df, asset_tiers_df, rng)

    franchises_df.to_csv(DATA_RAW_DIR / "franchises.csv", index=False)
    asset_tiers_df.to_csv(DATA_RAW_DIR / "asset_tiers.csv", index=False)
    sponsors_df.to_csv(DATA_RAW_DIR / "sponsors.csv", index=False)
    matches_df.to_csv(DATA_RAW_DIR / "matches.csv", index=False)
    exposure_logs_df.to_csv(DATA_RAW_DIR / "exposure_logs.csv", index=False)
    fan_survey_df.to_csv(DATA_RAW_DIR / "fan_brand_survey.csv", index=False)

    print("Generated raw datasets in", DATA_RAW_DIR)
    print(f"  franchises: {len(franchises_df)} rows")
    print(f"  asset_tiers: {len(asset_tiers_df)} rows")
    print(f"  sponsors: {len(sponsors_df)} rows")
    print(f"  matches: {len(matches_df)} rows")
    print(f"  exposure_logs: {len(exposure_logs_df)} rows")
    print(f"  fan_brand_survey: {len(fan_survey_df)} rows")


if __name__ == "__main__":
    main()
