"""Generate realistic, messy SaaS PLG telemetry, experiment, and billing datasets.

Produces raw CSVs in data/raw/ with realistic data-quality bugs (duplicate SDK pings,
QA/bot accounts, inconsistent UTM casing, orphan events, clock skew, and refunded/negative
billing rows) so the cleaning & SQL warehouse pipeline demonstrates real-world hygiene.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from src.config import (
    DATA_RAW_DIR,
    EXP_END_DATE,
    EXP_ID,
    EXP_START_DATE,
    PLANS,
    RANDOM_SEED,
    SIGNUP_END_DATE,
    START_DATE,
)


def _ensure_dirs() -> None:
    DATA_RAW_DIR.mkdir(parents=True, exist_ok=True)


def generate_raw_datasets(seed: int = RANDOM_SEED) -> dict[str, pd.DataFrame]:
    rng = np.random.default_rng(seed)
    _ensure_dirs()

    # ------------------------------------------------------------------
    # 1. Core Clean User Population (17,200 organic + paid PLG signups)
    # ------------------------------------------------------------------
    n_clean = 17_200
    start_ts = pd.Timestamp(START_DATE)
    end_ts = pd.Timestamp(SIGNUP_END_DATE) + pd.Timedelta(hours=23, minutes=59)
    total_sec = int((end_ts - start_ts).total_seconds())

    # Slight monthly growth trend from Jan to Jun
    u_time = rng.beta(1.15, 0.95, size=n_clean)
    signup_offsets = (u_time * total_sec).astype(int)
    signup_at = pd.to_datetime(start_ts) + pd.to_timedelta(signup_offsets, unit="s")

    channels = [
        "Organic / SEO",
        "Product-Led Viral",
        "Paid Search",
        "Paid Social",
        "Outbound Sales",
    ]
    channel_probs = [0.34, 0.20, 0.22, 0.17, 0.07]
    clean_channels = rng.choice(channels, size=n_clean, p=channel_probs)

    # Device mix varies slightly by channel (Paid Social skews heavily Mobile Web)
    devices = np.empty(n_clean, dtype=object)
    for i, ch in enumerate(clean_channels):
        p_mobile = 0.56 if ch == "Paid Social" else (0.22 if ch == "Outbound Sales" else 0.31)
        devices[i] = "Mobile Web" if rng.random() < p_mobile else "Desktop"

    company_sizes = rng.choice(
        ["1-10", "11-50", "51-250", "250+"],
        size=n_clean,
        p=[0.46, 0.31, 0.16, 0.07],
    )
    countries = rng.choice(
        ["US", "UK", "India", "Germany", "Canada", "Australia"],
        size=n_clean,
        p=[0.44, 0.15, 0.16, 0.09, 0.09, 0.07],
    )

    user_ids = np.array([f"USR-{100001 + i}" for i in range(n_clean)])
    domains = rng.choice(
        ["acme.io", "northstar.co", "gmail.com", "lumina.ai", "verve.dev", "outlook.com"],
        size=n_clean,
        p=[0.18, 0.16, 0.26, 0.15, 0.13, 0.12],
    )
    emails = np.array([f"user{100001 + i}@{domains[i]}" for i in range(n_clean)])

    # Messy channel formatting variations to simulate multi-UTM ingestion bugs
    channel_dirty_map = {
        "Organic / SEO": ["Organic / SEO", "organic", "SEO_Organic", "   Organic / SEO ", None],
        "Product-Led Viral": ["Product-Led Viral", "referral_viral", "viral_invite", "Product-Led Viral"],
        "Paid Search": ["Paid Search", "google_ads", "PAID-SEARCH", "paid_search"],
        "Paid Social": ["Paid Social", "paid_social", "FB/IG Ads", "linkedin_paid"],
        "Outbound Sales": ["Outbound Sales", "outbound", "SDR_Outbound"],
    }
    channel_dirty_weights = {
        "Organic / SEO": [0.76, 0.08, 0.07, 0.05, 0.04],
        "Product-Led Viral": [0.78, 0.10, 0.07, 0.05],
        "Paid Search": [0.76, 0.10, 0.08, 0.06],
        "Paid Social": [0.75, 0.10, 0.09, 0.06],
        "Outbound Sales": [0.80, 0.12, 0.08],
    }
    raw_channels = np.empty(n_clean, dtype=object)
    for i, ch in enumerate(clean_channels):
        raw_channels[i] = rng.choice(channel_dirty_map[ch], p=channel_dirty_weights[ch])

    clean_users = pd.DataFrame(
        {
            "user_id": user_ids,
            "email": emails,
            "signup_at": signup_at,
            "acquisition_channel_raw": raw_channels,
            "clean_channel": clean_channels,
            "device_type": devices,
            "company_size": company_sizes,
            "country": countries,
            "is_internal_flag": 0,
        }
    )

    # ------------------------------------------------------------------
    # 2. Experiment Assignment (EXP-2025-04: Apr 1 – May 31, 2025)
    # ------------------------------------------------------------------
    exp_mask = (clean_users["signup_at"] >= EXP_START_DATE) & (
        clean_users["signup_at"] <= pd.Timestamp(EXP_END_DATE) + pd.Timedelta(hours=23, minutes=59)
    )
    exp_users = clean_users.loc[exp_mask].copy()
    # True 50/50 Bernoulli randomization
    variants = rng.choice(["control", "treatment"], size=len(exp_users), p=[0.50, 0.50])
    exp_users["variant"] = variants
    variant_lookup = dict(zip(exp_users["user_id"], exp_users["variant"]))

    experiments_clean = pd.DataFrame(
        {
            "assignment_id": [f"ASN-{200001 + i}" for i in range(len(exp_users))],
            "experiment_id": EXP_ID,
            "user_id": exp_users["user_id"].values,
            "variant": exp_users["variant"].values,
            "assigned_at": (exp_users["signup_at"] + pd.to_timedelta(rng.integers(5, 45, size=len(exp_users)), unit="s")).values,
            "device_at_assignment": exp_users["device_type"].values,
        }
    )

    # ------------------------------------------------------------------
    # 3. Funnel Progression, Retention & Subscriptions (Calibrated Behavioral Model)
    # ------------------------------------------------------------------
    channel_quality = {
        "Product-Led Viral": 1.24,
        "Organic / SEO": 1.10,
        "Outbound Sales": 1.14,
        "Paid Search": 0.98,
        "Paid Social": 0.68,
    }
    size_quality = {"1-10": 0.88, "11-50": 1.05, "51-250": 1.18, "250+": 1.25}

    event_rows: list[dict] = []
    sub_rows: list[dict] = []
    ev_counter = 1
    sub_counter = 1

    obs_end_ts = pd.Timestamp("2025-07-31 23:59:59")

    # Pre-generate vectorized random draws for speed
    u_ws = rng.random(n_clean)
    u_act = rng.random(n_clean)
    u_inv = rng.random(n_clean)
    u_conv = rng.random(n_clean)
    u_sup = rng.random(n_clean)

    for idx in range(n_clean):
        uid = user_ids[idx]
        s_at = signup_at[idx]
        ch = clean_channels[idx]
        dev = devices[idx]
        csize = company_sizes[idx]
        var = variant_lookup.get(uid, "none")

        cq = channel_quality[ch]
        sq = size_quality[csize]
        dev_mult = 1.00 if dev == "Desktop" else 0.72

        # Step 2: Workspace Created (high completion ~78-86%, slightly lower on Paid Social/Mobile)
        p_ws = np.clip(0.84 * (0.94 if ch == "Paid Social" else 1.0) * (0.91 if dev == "Mobile Web" else 1.0), 0.15, 0.96)
        did_ws = u_ws[idx] < p_ws

        # Step 3: Activated (First Key Action) — main bottleneck!
        # Base rate ~50% of workspace creators on Desktop, ~35% on Mobile Web
        base_act = 0.50 * cq * (0.92 + 0.08 * sq) * dev_mult
        # Experiment EXP-2025-04 causal effect (Simpson's Paradox!)
        if var == "treatment":
            if dev == "Desktop":
                base_act += 0.115  # Strong +11.5 pp lift on Desktop
            else:
                base_act -= 0.065  # -6.5 pp drop on Mobile Web due to broken modal layout
        p_act = np.clip(base_act, 0.08, 0.92)
        did_act = did_ws and (u_act[idx] < p_act)

        # Step 4: Team Invite Sent ("Aha Moment")
        p_inv = np.clip(0.46 * cq * sq * (1.08 if var == "treatment" and dev == "Desktop" else 1.0), 0.10, 0.88)
        did_inv = did_act and (u_inv[idx] < p_inv)

        # Step 5: Trial-to-Paid Conversion
        # Inviting a teammate lifts conversion ~3.2x
        base_conv = 0.072 * cq * sq
        if did_inv:
            base_conv *= 3.15
        if var == "treatment":
            if dev == "Desktop":
                base_conv *= 1.18
            else:
                base_conv *= 0.84
        p_conv = np.clip(base_conv, 0.01, 0.72)
        did_conv = did_act and (u_conv[idx] < p_conv)

        # Guardrail: Support ticket within 14 days
        p_sup = 0.064
        if dev == "Mobile Web":
            p_sup = 0.082
        if var == "treatment":
            p_sup = 0.047 if dev == "Desktop" else 0.135
        did_sup = u_sup[idx] < p_sup

        # Log canonical funnel timestamps
        ws_at = s_at + pd.Timedelta(minutes=int(rng.integers(2, 95)))
        if did_ws:
            event_rows.append(
                {
                    "event_id": f"EVT-{ev_counter:07d}",
                    "user_id": uid,
                    "session_id": f"SES-{uid}-01",
                    "event_name": "workspace_created",
                    "event_timestamp": ws_at,
                    "device_type": dev,
                    "time_to_complete_sec": int(rng.integers(45, 420)),
                }
            )
            ev_counter += 1

        act_at = ws_at + pd.Timedelta(hours=float(rng.exponential(14.0)))
        if did_act and act_at <= obs_end_ts:
            ttc = int(rng.integers(90, 620))
            if var == "treatment" and dev == "Desktop":
                ttc = int(ttc * 0.68)  # Faster time-to-value on Desktop
            elif var == "treatment" and dev == "Mobile Web":
                ttc = int(ttc * 1.45)  # Friction on Mobile Web
            event_rows.append(
                {
                    "event_id": f"EVT-{ev_counter:07d}",
                    "user_id": uid,
                    "session_id": f"SES-{uid}-02",
                    "event_name": "first_key_action",
                    "event_timestamp": act_at,
                    "device_type": dev,
                    "time_to_complete_sec": ttc,
                }
            )
            ev_counter += 1

        inv_at = act_at + pd.Timedelta(hours=float(rng.uniform(0.5, 96.0)))
        if did_inv and inv_at <= obs_end_ts:
            event_rows.append(
                {
                    "event_id": f"EVT-{ev_counter:07d}",
                    "user_id": uid,
                    "session_id": f"SES-{uid}-03",
                    "event_name": "team_invite_sent",
                    "event_timestamp": inv_at,
                    "device_type": dev,
                    "time_to_complete_sec": int(rng.integers(25, 180)),
                }
            )
            ev_counter += 1

        if did_sup:
            sup_at = s_at + pd.Timedelta(hours=float(rng.uniform(1.0, 240.0)))
            if sup_at <= obs_end_ts:
                event_rows.append(
                    {
                        "event_id": f"EVT-{ev_counter:07d}",
                        "user_id": uid,
                        "session_id": f"SES-{uid}-SUP",
                        "event_name": "support_ticket_opened",
                        "event_timestamp": sup_at,
                        "device_type": dev,
                        "time_to_complete_sec": int(rng.integers(120, 480)),
                    }
                )
                ev_counter += 1

        # Retention activity pings across Day 1, 7, 14, 30, 60, 90
        # Driven strongly by Activation & Team Invite + Channel quality
        ret_strength = 0.16
        if did_ws:
            ret_strength += 0.12
        if did_act:
            ret_strength += 0.28
        if did_inv:
            ret_strength += 0.24
        if did_conv:
            ret_strength += 0.22
        ret_strength *= (0.76 if ch == "Paid Social" else (1.12 if ch == "Product-Led Viral" else 1.0))

        # Decay curve across checkpoints
        checkpoints = [(1, 0.92), (7, 0.72), (14, 0.58), (30, 0.44), (60, 0.34), (90, 0.27)]
        still_active = True
        for day_num, decay in checkpoints:
            ping_ts = s_at + pd.Timedelta(days=day_num, hours=int(rng.integers(1, 20)))
            if ping_ts > obs_end_ts:
                break
            p_keep = np.clip(ret_strength * decay, 0.02, 0.94)
            if still_active and (rng.random() < p_keep):
                event_rows.append(
                    {
                        "event_id": f"EVT-{ev_counter:07d}",
                        "user_id": uid,
                        "session_id": f"SES-{uid}-D{day_num}",
                        "event_name": "active_session",
                        "event_timestamp": ping_ts,
                        "device_type": dev,
                        "time_to_complete_sec": int(rng.integers(180, 1800)),
                    }
                )
                ev_counter += 1
            else:
                # Small resurrection probability if converted
                if not did_conv:
                    still_active = False

        # Subscription record if converted
        if did_conv:
            conv_at = max(act_at, s_at) + pd.Timedelta(days=int(rng.integers(2, 18)))
            if conv_at <= obs_end_ts:
                if csize == "250+":
                    tier_p = [0.05, 0.30, 0.65]
                elif csize == "51-250":
                    tier_p = [0.15, 0.45, 0.40]
                elif csize == "11-50":
                    tier_p = [0.35, 0.50, 0.15]
                else:
                    tier_p = [0.65, 0.30, 0.05]
                tier = rng.choice(["Starter", "Pro", "Team"], p=tier_p)
                mrr = PLANS[tier]["mrr"]
                billing = "annual" if rng.random() < (0.38 if tier != "Starter" else 0.16) else "monthly"

                # Monthly churn hazard depends on channel & Aha moment
                monthly_churn_p = 0.065 if did_inv else 0.135
                if ch == "Paid Social":
                    monthly_churn_p += 0.075
                elif ch == "Product-Led Viral":
                    monthly_churn_p -= 0.020
                if billing == "annual":
                    monthly_churn_p *= 0.45

                months_observed = max(1, int((obs_end_ts - conv_at).days / 30))
                churned_at = pd.NaT
                status = "active"
                for m_idx in range(1, months_observed + 1):
                    if rng.random() < monthly_churn_p:
                        c_ts = conv_at + pd.Timedelta(days=30 * m_idx - int(rng.integers(1, 15)))
                        if c_ts <= obs_end_ts:
                            churned_at = c_ts
                            status = "churned"
                        break

                event_rows.append(
                    {
                        "event_id": f"EVT-{ev_counter:07d}",
                        "user_id": uid,
                        "session_id": f"SES-{uid}-PAY",
                        "event_name": "trial_converted",
                        "event_timestamp": conv_at,
                        "device_type": dev,
                        "time_to_complete_sec": int(rng.integers(60, 300)),
                    }
                )
                ev_counter += 1

                sub_rows.append(
                    {
                        "subscription_id": f"SUB-{sub_counter:06d}",
                        "user_id": uid,
                        "plan_tier": tier,
                        "billing_cycle": billing,
                        "mrr_usd": mrr,
                        "started_at": conv_at,
                        "churned_at": churned_at,
                        "status": status,
                    }
                )
                sub_counter += 1

    events_clean = pd.DataFrame(event_rows)
    subs_clean = pd.DataFrame(sub_rows)

    # ------------------------------------------------------------------
    # 4. Inject Realistic Messy Telemetry Bugs into Raw Outputs
    # ------------------------------------------------------------------
    # A. 780 Bot / QA Internal Accounts
    n_bots = 780
    bot_ids = [f"USR-QA-{90001 + i}" for i in range(n_bots)]
    bot_signups = pd.to_datetime(start_ts) + pd.to_timedelta(
        rng.integers(0, total_sec, size=n_bots), unit="s"
    )
    bot_users = pd.DataFrame(
        {
            "user_id": bot_ids,
            "email": [
                f"qa_bot_{i}@internal-pulseflow.test" if i % 2 == 0 else f"loadtest+{i}@botmail.dev"
                for i in range(n_bots)
            ],
            "signup_at": bot_signups,
            "acquisition_channel_raw": rng.choice(["organic", "Paid Search", None], size=n_bots),
            "device_type": rng.choice(["Desktop", "Mobile Web"], size=n_bots, p=[0.85, 0.15]),
            "company_size": "1-10",
            "country": "US",
            "is_internal_flag": np.where(np.arange(n_bots) % 2 == 0, 1, 0),
        }
    )
    # Bots fire high-velocity bursts (15 events in 10 mins)
    bot_events = []
    for i, bid in enumerate(bot_ids[:220]):
        b_ts = bot_signups[i]
        for k in range(15):
            bot_events.append(
                {
                    "event_id": f"EVT-BOT-{i:04d}-{k:02d}",
                    "user_id": bid,
                    "session_id": f"SES-BOT-{i}",
                    "event_name": "active_session" if k > 0 else "workspace_created",
                    "event_timestamp": b_ts + pd.Timedelta(seconds=k * 12),
                    "device_type": "Desktop",
                    "time_to_complete_sec": 2,
                }
            )

    # B. Duplicate User Rows (115 webhook retry duplicates)
    dup_users = clean_users.drop(columns=["clean_channel"]).sample(115, random_state=seed)
    users_raw = pd.concat(
        [clean_users.drop(columns=["clean_channel"]), bot_users, dup_users],
        ignore_index=True,
    )

    # C. SDK Double-Fire Event Duplicates (4,200 events within 2 seconds)
    dup_events = events_clean.sample(4_200, random_state=seed).copy()
    dup_events["event_id"] = [f"EVT-DUP-{i:06d}" for i in range(len(dup_events))]
    dup_events["event_timestamp"] = dup_events["event_timestamp"] + pd.to_timedelta(
        rng.integers(1, 3, size=len(dup_events)), unit="s"
    )

    # D. Orphan / Pre-Signup Clock-Skew Events (520 rows)
    orphan_events = pd.DataFrame(
        {
            "event_id": [f"EVT-ORPH-{i:05d}" for i in range(520)],
            "user_id": [
                f"USR-UNLINKED-{i:04d}" if i < 280 else clean_users["user_id"].iloc[i]
                for i in range(520)
            ],
            "session_id": [f"SES-ORPH-{i:04d}" for i in range(520)],
            "event_name": rng.choice(["workspace_created", "active_session"], size=520),
            "event_timestamp": [
                pd.Timestamp("2025-02-14 10:00:00")
                if i < 280
                else clean_users["signup_at"].iloc[i] - pd.Timedelta(minutes=8)
                for i in range(520)
            ],
            "device_type": None,
            "time_to_complete_sec": 15,
        }
    )

    events_raw = pd.concat(
        [events_clean, pd.DataFrame(bot_events), dup_events, orphan_events],
        ignore_index=True,
    )
    # Null out 1.4% of event device_type randomly to simulate SDK drop
    null_dev_mask = rng.random(len(events_raw)) < 0.014
    events_raw.loc[null_dev_mask, "device_type"] = None

    # E. Pollute Experiment Table with QA/Bot assignments (65 rows) to verify cleaning
    bot_exp = pd.DataFrame(
        {
            "assignment_id": [f"ASN-BOT-{i:04d}" for i in range(65)],
            "experiment_id": EXP_ID,
            "user_id": bot_ids[:65],
            "variant": rng.choice(["control", "treatment"], size=65),
            "assigned_at": bot_signups[:65],
            "device_at_assignment": "Desktop",
        }
    )
    experiments_raw = pd.concat([experiments_clean, bot_exp], ignore_index=True)

    # F. Pollute Subscriptions with 42 Refunded / Negative Ledger Anomaly Rows
    refund_rows = subs_clean.sample(42, random_state=seed).copy()
    refund_rows["subscription_id"] = [f"SUB-REF-{i:04d}" for i in range(len(refund_rows))]
    refund_rows["mrr_usd"] = -refund_rows["mrr_usd"]
    refund_rows["status"] = "refunded"
    subs_raw = pd.concat([subs_clean, refund_rows], ignore_index=True)

    # Shuffle raw tables to mimic real log exports
    users_raw = users_raw.sample(frac=1.0, random_state=seed).reset_index(drop=True)
    events_raw = events_raw.sample(frac=1.0, random_state=seed + 1).reset_index(drop=True)
    experiments_raw = experiments_raw.sample(frac=1.0, random_state=seed + 2).reset_index(drop=True)
    subs_raw = subs_raw.sample(frac=1.0, random_state=seed + 3).reset_index(drop=True)

    # Save raw CSVs
    users_raw.to_csv(DATA_RAW_DIR / "users_raw.csv", index=False)
    events_raw.to_csv(DATA_RAW_DIR / "events_raw.csv", index=False)
    experiments_raw.to_csv(DATA_RAW_DIR / "experiments_raw.csv", index=False)
    subs_raw.to_csv(DATA_RAW_DIR / "subscriptions_raw.csv", index=False)

    print(
        f"Generated raw datasets -> users_raw: {len(users_raw):,}, "
        f"events_raw: {len(events_raw):,}, experiments_raw: {len(experiments_raw):,}, "
        f"subscriptions_raw: {len(subs_raw):,}"
    )
    return {
        "users_raw": users_raw,
        "events_raw": events_raw,
        "experiments_raw": experiments_raw,
        "subscriptions_raw": subs_raw,
    }


if __name__ == "__main__":
    generate_raw_datasets()
