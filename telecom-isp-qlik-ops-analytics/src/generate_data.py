"""Generate realistic, messy 6-table Telecom / ISP operational & billing datasets.

Seeds three real-world business/financial/operations system issues into raw CSVs:
1. Provisioning-to-Billing Sync Lag: Billing starts at Order Date rather than ONT_Provisioned,
   driving >3x billing disputes and >2x 90-day churn among delayed (>72h) installs.
2. Congested OLT Nodes & Duplicate CRM/Billing Credits: Top ~17% congested fiber nodes
   drive ~55% of downtime/SLA credits, compounded by duplicate manual credit notes.
3. Repeat P1/P2 Ticket Velocity: Subscribers with 2+ P1/P2 tickets in 30 days churn at ~4x baseline.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from src.config import (
    CIRCLES,
    DATA_RAW_DIR,
    OBS_END_DATE,
    ORDER_END_DATE,
    PLANS_CATALOG,
    RANDOM_SEED,
    START_DATE,
)


def generate_telecom_datasets(seed: int = RANDOM_SEED) -> dict[str, pd.DataFrame]:
    rng = np.random.default_rng(seed)
    DATA_RAW_DIR.mkdir(parents=True, exist_ok=True)

    # ------------------------------------------------------------------
    # 1. Dimension: Plans (5 plans)
    # ------------------------------------------------------------------
    dim_plans = pd.DataFrame(PLANS_CATALOG)

    # ------------------------------------------------------------------
    # 2. Dimension: Fiber OLT Nodes (48 nodes across 6 Telecom Circles)
    # ------------------------------------------------------------------
    node_rows = []
    # Designate 8 chronic congestion / legacy power nodes (hotspots)
    hotspot_indices = {2, 7, 11, 18, 23, 29, 36, 42}
    for i in range(48):
        circle = CIRCLES[i % len(CIRCLES)]
        is_hotspot = i in hotspot_indices
        util_pct = float(rng.uniform(84, 97) if is_hotspot else rng.uniform(38, 74))
        hw_gen = "Legacy-GPON-v1" if is_hotspot else rng.choice(["XGS-PON-v3", "GPON-v2"], p=[0.45, 0.55])
        node_rows.append(
            {
                "node_id": f"NOD-{101 + i}",
                "node_name": f"{circle[:3].upper()}-OLT-{i+1:02d}",
                "circle": circle,
                "hardware_gen": hw_gen,
                "capacity_util_pct": round(util_pct, 1),
                "is_hotspot_design": int(is_hotspot),
                "monthly_opex_usd": round(float(rng.uniform(1800, 3200)), 2),
            }
        )
    dim_nodes = pd.DataFrame(node_rows)

    # ------------------------------------------------------------------
    # 3. Network Incidents (Outages & Latency Events)
    # ------------------------------------------------------------------
    start_ts = pd.Timestamp(START_DATE)
    obs_end_ts = pd.Timestamp(OBS_END_DATE) + pd.Timedelta(hours=23, minutes=59)
    inc_span_sec = int((obs_end_ts - start_ts).total_seconds())

    inc_rows = []
    inc_counter = 1
    for _, nd in dim_nodes.iterrows():
        n_inc = int(rng.integers(95, 145) if nd["is_hotspot_design"] else rng.integers(24, 48))
        for _ in range(n_inc):
            o_start = start_ts + pd.Timedelta(seconds=int(rng.integers(0, inc_span_sec)))
            if nd["is_hotspot_design"]:
                sev = rng.choice(["P1-Critical", "P2-Major", "P3-Minor"], p=[0.34, 0.44, 0.22])
                cause = rng.choice(
                    ["OLT Power Fault", "Backhaul Congestion", "Fiber Cut", "Firmware Bug"],
                    p=[0.38, 0.37, 0.15, 0.10],
                )
                dur_mins = int(rng.integers(90, 480) if sev == "P1-Critical" else rng.integers(35, 190))
            else:
                sev = rng.choice(["P1-Critical", "P2-Major", "P3-Minor"], p=[0.10, 0.32, 0.58])
                cause = rng.choice(
                    ["OLT Power Fault", "Backhaul Congestion", "Fiber Cut", "Firmware Bug"],
                    p=[0.18, 0.22, 0.35, 0.25],
                )
                dur_mins = int(rng.integers(25, 160) if sev == "P1-Critical" else rng.integers(10, 75))

            o_end = min(obs_end_ts, o_start + pd.Timedelta(minutes=dur_mins))
            sla_breach = int((sev == "P1-Critical" and dur_mins > 60) or (sev == "P2-Major" and dur_mins > 120))
            inc_rows.append(
                {
                    "incident_id": f"INC-{inc_counter:06d}",
                    "node_id": nd["node_id"],
                    "circle": nd["circle"],
                    "severity": sev,
                    "root_cause": cause,
                    "outage_start": o_start,
                    "outage_end": o_end,
                    "downtime_mins": dur_mins,
                    "sla_breached_flag": sla_breach,
                }
            )
            inc_counter += 1

    incidents_clean = pd.DataFrame(inc_rows)

    # ------------------------------------------------------------------
    # 4. Subscribers (12,000 clean accounts)
    # ------------------------------------------------------------------
    n_subs = 12_000
    order_end_ts = pd.Timestamp(ORDER_END_DATE) + pd.Timedelta(hours=23, minutes=59)
    ord_span_sec = int((order_end_ts - start_ts).total_seconds())

    plan_probs = [0.36, 0.32, 0.16, 0.11, 0.05]
    plan_indices = rng.choice(len(PLANS_CATALOG), size=n_subs, p=plan_probs)
    node_indices = rng.integers(0, len(dim_nodes), size=n_subs)

    order_offsets = rng.integers(0, ord_span_sec, size=n_subs)
    order_dates = pd.to_datetime(start_ts) + pd.to_timedelta(order_offsets, unit="s")

    sub_rows = []
    ticket_rows = []
    ledger_rows = []
    tkt_counter = 1
    inv_counter = 1

    hotspot_node_set = set(dim_nodes.loc[dim_nodes["is_hotspot_design"] == 1, "node_id"])

    # Index incidents by node for realistic ticket correlation
    node_inc_counts = incidents_clean.groupby("node_id")["sla_breached_flag"].sum().to_dict()

    for i in range(n_subs):
        sid = f"SUB-{200001 + i}"
        pl = PLANS_CATALOG[plan_indices[i]]
        nd = dim_nodes.iloc[node_indices[i]]
        nid = nd["node_id"]
        is_hot = nid in hotspot_node_set
        ord_ts = order_dates[i]

        # Provisioning delay: ~21% experience >72h delay (higher in Metro South / East Corridor or Enterprise)
        p_delay = 0.28 if nd["circle"] in ("Metro South", "East Corridor") else 0.17
        if pl["segment"] in ("SME", "Enterprise"):
            p_delay += 0.07
        is_delayed_prov = rng.random() < p_delay
        prov_hrs = float(rng.uniform(74, 195) if is_delayed_prov else rng.uniform(14, 62))
        act_ts = ord_ts + pd.Timedelta(hours=prov_hrs)

        # System Bug #1: Billing starts on order_date instead of activation_date for ~88% of delayed installs
        billing_bug_active = is_delayed_prov and (rng.random() < 0.88)
        billing_start_ts = ord_ts if billing_bug_active else act_ts

        # Ticket propensity driven by provisioning bug + hotspot node outages
        n_tickets = 0
        # 1. Billing Dispute from premature billing bug
        if billing_bug_active and rng.random() < 0.62:
            t_ts = act_ts + pd.Timedelta(days=int(rng.integers(3, 28)))
            if t_ts <= obs_end_ts:
                res_hrs = float(rng.uniform(18, 96))
                # Agents manually issue unlinked credit note
                cred = round(float(pl["arpu_usd"] * rng.uniform(0.25, 0.70)), 2)
                ticket_rows.append(
                    {
                        "ticket_id": f"TKT-{tkt_counter:07d}",
                        "subscriber_id": sid,
                        "node_id": nid,
                        "created_at": t_ts,
                        "resolved_at": min(obs_end_ts, t_ts + pd.Timedelta(hours=res_hrs)),
                        "category_raw": rng.choice(["Billing Dispute", "billing_dispute", "BILLING DISPUTE"]),
                        "priority": "P2",
                        "resolution_hrs": round(res_hrs, 2),
                        "sla_breach_flag": int(res_hrs > 48),
                        "agent_credit_issued_usd": cred,
                    }
                )
                tkt_counter += 1
                n_tickets += 1
        elif (not is_delayed_prov) and rng.random() < 0.11:
            t_ts = act_ts + pd.Timedelta(days=int(rng.integers(5, 65)))
            if t_ts <= obs_end_ts:
                res_hrs = float(rng.uniform(6, 36))
                ticket_rows.append(
                    {
                        "ticket_id": f"TKT-{tkt_counter:07d}",
                        "subscriber_id": sid,
                        "node_id": nid,
                        "created_at": t_ts,
                        "resolved_at": min(obs_end_ts, t_ts + pd.Timedelta(hours=res_hrs)),
                        "category_raw": "Billing Dispute",
                        "priority": "P3",
                        "resolution_hrs": round(res_hrs, 2),
                        "sla_breach_flag": int(res_hrs > 48),
                        "agent_credit_issued_usd": 0.0,
                    }
                )
                tkt_counter += 1
                n_tickets += 1

        # 2. Outage / Speed tickets (especially on hotspot nodes; repeat velocity triggers churn!)
        p_outage_tkt = 0.52 if is_hot else 0.16
        repeat_p1_p2_30d = False
        if rng.random() < p_outage_tkt:
            # Generate 1 to 3 tickets; hotspot or unlucky SME/Ent get burst of 2-3 within 30d
            burst_cnt = int(rng.choice([1, 2, 3], p=[0.42, 0.40, 0.18] if is_hot else [0.80, 0.16, 0.04]))
            base_t = act_ts + pd.Timedelta(days=int(rng.integers(4, 70)))
            p1_p2_times = []
            for b in range(burst_cnt):
                t_ts = base_t + pd.Timedelta(days=int(b * rng.integers(3, 12)))
                if t_ts > obs_end_ts:
                    break
                prio = rng.choice(["P1", "P2", "P3"], p=[0.36, 0.46, 0.18] if is_hot else [0.15, 0.35, 0.50])
                cat = rng.choice(["Complete Outage", "Slow Speed / Packet Loss", "slow_speed"])
                res_hrs = float(rng.uniform(14, 72) if prio in ("P1", "P2") else rng.uniform(8, 32))
                sla_b = int((prio == "P1" and res_hrs > 12) or (prio == "P2" and res_hrs > 24))
                cred = round(float(pl["arpu_usd"] * 0.20), 2) if sla_b and rng.random() < 0.65 else 0.0
                ticket_rows.append(
                    {
                        "ticket_id": f"TKT-{tkt_counter:07d}",
                        "subscriber_id": sid,
                        "node_id": nid,
                        "created_at": t_ts,
                        "resolved_at": min(obs_end_ts, t_ts + pd.Timedelta(hours=res_hrs)),
                        "category_raw": cat,
                        "priority": prio,
                        "resolution_hrs": round(res_hrs, 2),
                        "sla_breach_flag": sla_b,
                        "agent_credit_issued_usd": cred,
                    }
                )
                tkt_counter += 1
                n_tickets += 1
                if prio in ("P1", "P2"):
                    p1_p2_times.append(t_ts)
            if len(p1_p2_times) >= 2 and (p1_p2_times[-1] - p1_p2_times[0]).days <= 30:
                repeat_p1_p2_30d = True

        # Churn propensity driven by the 3 systems defects
        churn_prob = 0.075
        if is_delayed_prov:
            churn_prob += 0.125  # Provisioning delay -> ~2.5x churn
        if is_hot:
            churn_prob += 0.070
        if repeat_p1_p2_30d:
            churn_prob += 0.240  # Repeat P1/P2 velocity -> massive churn spike
        if pl["segment"] == "Enterprise":
            churn_prob *= 0.78

        churn_prob = float(np.clip(churn_prob, 0.03, 0.68))
        did_churn = rng.random() < churn_prob

        churn_ts = pd.NaT
        churn_reason = None
        status = "Active"
        if did_churn:
            # Churn occurs 20–120 days after activation
            c_ts = act_ts + pd.Timedelta(days=int(rng.integers(20, 115)))
            if c_ts <= obs_end_ts:
                churn_ts = c_ts
                status = "Churned"
                if repeat_p1_p2_30d:
                    churn_reason = "Repeated Network Outages"
                elif billing_bug_active:
                    churn_reason = "Billing Dispute / Overcharge"
                else:
                    churn_reason = rng.choice(["Competitor Switch", "Price / Value", "Relocation"], p=[0.45, 0.35, 0.20])

        sub_rows.append(
            {
                "subscriber_id": sid,
                "email": f"acct_{200001 + i}@telecom-cust.net" if pl["segment"] == "Consumer" else f"it_ops_{200001 + i}@corp-client.com",
                "plan_id": pl["plan_id"],
                "plan_name": pl["plan_name"],
                "segment": pl["segment"],
                "node_id": nid,
                "circle": nd["circle"],
                "arpu_usd": pl["arpu_usd"],
                "order_date": ord_ts,
                "activation_date": act_ts,
                "billing_start_date": billing_start_ts,
                "provisioning_delay_hrs": round(prov_hrs, 2),
                "status": status,
                "churn_date": churn_ts,
                "churn_reason": churn_reason,
                "is_test_account": 0,
            }
        )

        # Monthly Billing Ledger Entries from billing_start_date to min(churn_date, obs_end_ts)
        end_bill_ts = churn_ts if pd.notna(churn_ts) else obs_end_ts
        m_cursor = billing_start_ts.to_period("M").to_timestamp()
        end_period = end_bill_ts.to_period("M").to_timestamp()
        m_idx = 0
        while m_cursor <= end_period:
            overcharge = 0.0
            if m_idx == 0 and billing_bug_active:
                # Overcharged for days between order_date and activation_date
                overcharge = round(pl["arpu_usd"] * (prov_hrs / (24.0 * 30.0)), 2)

            # System Bug #2: Unlinked CRM + Billing Credit Leakage
            sla_auto_credit = round(pl["arpu_usd"] * 0.15, 2) if (is_hot and rng.random() < 0.28) else 0.0
            # If subscriber also had agent credit on a hotspot node, ~35% chance of duplicate unlinked credit note!
            dup_credit_leak = round(pl["arpu_usd"] * 0.25, 2) if (sla_auto_credit > 0 and rng.random() < 0.35) else 0.0
            total_credit = round(sla_auto_credit + dup_credit_leak, 2)

            pay_status = "Paid"
            if status == "Churned" and m_cursor == end_period and rng.random() < 0.38:
                pay_status = rng.choice(["Disputed", "Written_Off"], p=[0.6, 0.4])
            elif billing_bug_active and m_idx == 0 and rng.random() < 0.35:
                pay_status = "Disputed"

            ledger_rows.append(
                {
                    "invoice_id": f"INV-{inv_counter:07d}",
                    "subscriber_id": sid,
                    "billing_month": m_cursor.strftime("%Y-%m"),
                    "billed_amount_usd": round(pl["arpu_usd"] + overcharge, 2),
                    "premature_overcharge_usd": overcharge,
                    "sla_auto_credit_usd": sla_auto_credit,
                    "duplicate_credit_leak_usd": dup_credit_leak,
                    "total_credit_note_usd": total_credit,
                    "net_collected_usd": round(max(0.0, pl["arpu_usd"] + overcharge - total_credit) if pay_status == "Paid" else 0.0, 2),
                    "payment_status": pay_status,
                }
            )
            inv_counter += 1
            m_idx += 1
            m_cursor = (m_cursor + pd.offsets.MonthBegin(1))

    subs_clean = pd.DataFrame(sub_rows)
    tickets_clean = pd.DataFrame(ticket_rows)
    ledger_clean = pd.DataFrame(ledger_rows)

    # ------------------------------------------------------------------
    # 5. Inject Messy Operational Ingestion Bugs into Raw CSVs
    # ------------------------------------------------------------------
    # A. 260 Internal NOC Test Accounts + 145 Duplicate Order Webhook Retries
    test_subs = subs_clean.sample(260, random_state=seed).copy()
    test_subs["subscriber_id"] = [f"SUB-TEST-{90001 + k}" for k in range(len(test_subs))]
    test_subs["email"] = [f"noc_probe_{k}@internal-noc.test" for k in range(len(test_subs))]
    test_subs["is_test_account"] = 1

    dup_subs = subs_clean.sample(145, random_state=seed + 1).copy()
    subs_raw = pd.concat([subs_clean, test_subs, dup_subs], ignore_index=True).sample(frac=1.0, random_state=seed).reset_index(drop=True)

    # B. Duplicate Incident Alerts (180 duplicate SNMP webhook alerts within 2 minutes)
    dup_inc = incidents_clean.sample(180, random_state=seed).copy()
    dup_inc["incident_id"] = [f"INC-DUP-{k:05d}" for k in range(len(dup_inc))]
    dup_inc["outage_start"] = dup_inc["outage_start"] + pd.to_timedelta(rng.integers(5, 90, size=len(dup_inc)), unit="s")
    incidents_raw = pd.concat([incidents_clean, dup_inc], ignore_index=True).sample(frac=1.0, random_state=seed + 2).reset_index(drop=True)

    # C. Duplicate Support Tickets & Test Account Tickets (320 dups + 110 test)
    dup_tkt = tickets_clean.sample(320, random_state=seed).copy()
    dup_tkt["ticket_id"] = [f"TKT-DUP-{k:05d}" for k in range(len(dup_tkt))]
    test_tkt = tickets_clean.sample(110, random_state=seed + 3).copy()
    test_tkt["ticket_id"] = [f"TKT-TST-{k:05d}" for k in range(len(test_tkt))]
    test_tkt["subscriber_id"] = [f"SUB-TEST-{90001 + (k % 260)}" for k in range(len(test_tkt))]
    tickets_raw = pd.concat([tickets_clean, dup_tkt, test_tkt], ignore_index=True).sample(frac=1.0, random_state=seed + 4).reset_index(drop=True)

    # D. Duplicate Payment-Retry Invoice Rows & Test Ledger Rows (460 retries + 150 test)
    dup_inv = ledger_clean.sample(460, random_state=seed).copy()
    dup_inv["invoice_id"] = [f"INV-RETRY-{k:05d}" for k in range(len(dup_inv))]
    test_inv = ledger_clean.sample(150, random_state=seed + 5).copy()
    test_inv["invoice_id"] = [f"INV-TST-{k:05d}" for k in range(len(test_inv))]
    test_inv["subscriber_id"] = [f"SUB-TEST-{90001 + (k % 260)}" for k in range(len(test_inv))]
    ledger_raw = pd.concat([ledger_clean, dup_inv, test_inv], ignore_index=True).sample(frac=1.0, random_state=seed + 6).reset_index(drop=True)

    # Save raw CSVs
    dim_plans.to_csv(DATA_RAW_DIR / "dim_plans.csv", index=False)
    dim_nodes.to_csv(DATA_RAW_DIR / "dim_nodes.csv", index=False)
    subs_raw.to_csv(DATA_RAW_DIR / "subscribers_raw.csv", index=False)
    incidents_raw.to_csv(DATA_RAW_DIR / "network_incidents_raw.csv", index=False)
    tickets_raw.to_csv(DATA_RAW_DIR / "support_tickets_raw.csv", index=False)
    ledger_raw.to_csv(DATA_RAW_DIR / "billing_ledger_raw.csv", index=False)

    print(
        f"Generated raw Telecom datasets -> plans: {len(dim_plans)}, nodes: {len(dim_nodes)}, "
        f"subscribers_raw: {len(subs_raw):,}, incidents_raw: {len(incidents_raw):,}, "
        f"tickets_raw: {len(tickets_raw):,}, ledger_raw: {len(ledger_raw):,}"
    )
    return {
        "dim_plans": dim_plans,
        "dim_nodes": dim_nodes,
        "subscribers_raw": subs_raw,
        "incidents_raw": incidents_raw,
        "tickets_raw": tickets_raw,
        "ledger_raw": ledger_raw,
    }


if __name__ == "__main__":
    generate_telecom_datasets()
