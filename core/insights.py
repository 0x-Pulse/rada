"""
core/insights.py

Turns the metric tables into plain-language signals a dispatcher can act
on without reading a dataframe. Every sentence here is generated from a
concrete number already computed elsewhere in the app — nothing here
infers or predicts anything; it just narrates the data.
"""

from __future__ import annotations

import pandas as pd

from core.metrics import courier_leaderboard, zone_efficiency, fleet_summary
from core.integrity import integrity_summary


def generate_signals(df: pd.DataFrame, sla_minutes: int) -> list[dict]:
    """Returns a list of {icon, text} signals, most important first."""
    signals: list[dict] = []

    summary = fleet_summary(df, sla_minutes=sla_minutes)
    isum = integrity_summary(df)
    board = courier_leaderboard(df, sla_minutes=sla_minutes)
    zones = zone_efficiency(df)

    # Fleet-level on-time signal
    if summary["on_time_rate"] < 50:
        signals.append({
            "icon": "🔴",
            "text": (
                f"Fleet-wide on-time rate is <b>{summary['on_time_rate']:.1f}%</b> against a "
                f"{sla_minutes}-minute SLA — fewer than half of orders are landing on time. "
                f"Worth checking whether the SLA is realistic for current routes before treating "
                f"this as a courier-performance problem."
            ),
        })
    elif summary["on_time_rate"] < 80:
        signals.append({
            "icon": "🟠",
            "text": (
                f"On-time rate is <b>{summary['on_time_rate']:.1f}%</b> — below a typical 80% "
                f"target. See the Courier Leaderboard tab for who's driving the gap."
            ),
        })
    else:
        signals.append({
            "icon": "🟢",
            "text": f"On-time rate is <b>{summary['on_time_rate']:.1f}%</b>, within a healthy range.",
        })

    # Worst courier
    if not board.empty:
        worst = board.iloc[0]
        signals.append({
            "icon": "🟠",
            "text": (
                f"Courier <b>{str(worst['delivery_user_id'])[:10]}…</b> has the lowest on-time rate "
                f"in the fleet at <b>{worst['on_time_rate']:.1f}%</b> across {int(worst['orders'])} "
                f"orders — a coaching candidate, not necessarily a discipline case at this volume."
            ),
        })

    # Integrity
    if isum["flag_rate"] > 0:
        signals.append({
            "icon": "🟡" if isum["flag_rate"] < 8 else "🔴",
            "text": (
                f"<b>{isum['flagged']:,}</b> orders (<b>{isum['flag_rate']:.1f}%</b>) have an "
                f"unusually long courier trip distance and are queued in Integrity Triage — "
                f"<b>{isum['severe']:,}</b> of those are in the top 1%."
            ),
        })

    # Zone/depot slowest
    if not zones.empty:
        slowest = zones.iloc[0]
        fastest = zones.iloc[-1]
        if slowest["median_minutes"] > 0 and fastest["median_minutes"] > 0:
            ratio = slowest["median_minutes"] / max(fastest["median_minutes"], 1)
            if ratio > 1.3:
                signals.append({
                    "icon": "🟣",
                    "text": (
                        f"Depot <b>{str(slowest['from_dipan_id'])[:10]}…</b> ({slowest['cities']}) "
                        f"has a median delivery time of <b>{slowest['median_minutes']:.0f} min</b>, "
                        f"{ratio:.1f}× slower than the fastest depot — worth a routing or staffing look."
                    ),
                })

    # Volume trend (last 7 vs prior 7 days, if enough range).
    # Guard against dataset-boundary artifacts: this dataset's last few
    # days trail off to near-zero orders (a collection cutoff, not a real
    # demand drop) — including them would produce a false "volume crashed"
    # signal. Only use days with at least 20% of the median daily volume.
    if "receipt_date" in df.columns:
        daily_counts = df.groupby("receipt_date").size()
        if len(daily_counts) > 0:
            floor = daily_counts.median() * 0.2
            core_dates = sorted(daily_counts[daily_counts >= floor].index)
            if len(core_dates) >= 14:
                last7 = df[df["receipt_date"].isin(core_dates[-7:])]
                prior7 = df[df["receipt_date"].isin(core_dates[-14:-7])]
                if len(prior7) > 0:
                    change = (len(last7) - len(prior7)) / len(prior7) * 100
                    if abs(change) > 15:
                        direction = "up" if change > 0 else "down"
                        icon = "🟢" if direction == "up" else "🟠"
                        signals.append({
                            "icon": icon,
                            "text": (
                                f"Order volume is <b>{direction} {abs(change):.0f}%</b> over the last "
                                f"7 active days vs. the prior 7 — {len(last7):,} vs {len(prior7):,} orders."
                            ),
                        })

    if not signals:
        signals.append({"icon": "🟢", "text": "No notable signals — fleet is operating within normal ranges."})

    return signals
