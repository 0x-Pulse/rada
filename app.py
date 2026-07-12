"""
app.py -- Rada: Courier Fleet Intelligence

Six views, each answering one question a dispatcher actually asks:
  Signals            -- what needs my attention this morning, in plain language
  Overview            -- how is the fleet doing right now
  Courier Leaderboard -- who needs coaching, who's excelling, drill into one
  Integrity Triage    -- which completed orders need a second look before payout
  Zone Efficiency      -- which depot/route is dragging on time
  Map                 -- where deliveries are happening, geographically
"""

import os

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from core.data import load_and_clean
from core.metrics import courier_leaderboard, zone_efficiency, fleet_summary, DEFAULT_SLA_MINUTES
from core.integrity import flag_integrity_issues, triage_queue, integrity_summary
from core.insights import generate_signals
from core.geo import delivery_points, city_centroids
from core.styles import inject, hero, kpi_card, section_label, empty_state, badge, signal

st.set_page_config(page_title="Rada -- Courier Fleet Intelligence", layout="wide", page_icon="\U0001F4E1")
inject()

# ------------------------------------------------------------------
# Sidebar: data input + settings
# ------------------------------------------------------------------
with st.sidebar:
    st.markdown("### Data")
    uploaded = st.file_uploader("Upload delivery CSV", type=["csv"])
    default_path = "data/delivery_five_cities_tanzania.csv"

    st.markdown("### Settings")
    sla = st.number_input(
        "On-time SLA (minutes)", min_value=10, max_value=600, value=DEFAULT_SLA_MINUTES, step=5,
        help="Fixed business threshold. Not derived from the data itself, so it stays comparable week over week.",
    )
    flag_pct = st.slider(
        "Integrity flag threshold (percentile)", 80, 99, 95, 1,
        help="Orders with a receipt-to-signoff trip distance above this percentile of the fleet get flagged for review.",
    ) / 100.0

    st.markdown("---")
    st.caption(
        "**Data note:** this dataset's schema matches a public last-mile "
        "logistics research dataset, city-relabeled for Tanzania as a "
        "proof of concept. Point Rada at a real operator feed to move "
        "beyond demonstration."
    )


@st.cache_data(show_spinner="Loading and cleaning delivery data...")
def _load(file_or_path):
    return load_and_clean(file_or_path)


df_raw = None
try:
    if uploaded is not None:
        df_raw = _load(uploaded)
    elif os.path.exists(default_path):
        df_raw = _load(default_path)
except Exception as e:
    st.error(f"Could not load data: {e}")

if df_raw is None:
    hero("Courier performance, GPS-integrity triage, and zone efficiency in one console.")
    empty_state(
        "No data loaded yet. Upload a delivery CSV in the sidebar to see the fleet dashboard.<br>"
        "Expected columns: order_id, delivery_user_id, from_city_name, from_dipan_id, "
        "receipt_time, receipt_lat/lng, sign_time, sign_lat/lng."
    )
    st.stop()

# ------------------------------------------------------------------
# Global filters (sidebar, applied to every tab below)
# ------------------------------------------------------------------
with st.sidebar:
    st.markdown("### Filters")
    min_d, max_d = df_raw["receipt_date"].min(), df_raw["receipt_date"].max()
    date_range = st.date_input("Date range", value=(min_d, max_d), min_value=min_d, max_value=max_d)
    cities = sorted(df_raw["from_city_name"].dropna().unique().tolist())
    city_sel = st.multiselect("Cities", cities, default=cities)

df = df_raw.copy()
if isinstance(date_range, tuple) and len(date_range) == 2:
    start, end = date_range
    df = df[(df["receipt_date"] >= start) & (df["receipt_date"] <= end)]
if city_sel:
    df = df[df["from_city_name"].isin(city_sel)]

if df.empty:
    hero("Courier performance, GPS-integrity triage, and zone efficiency in one console.")
    empty_state("No orders match the current filters. Widen the date range or city selection in the sidebar.")
    st.stop()

df = flag_integrity_issues(df, review_percentile=flag_pct)

hero(
    f"{len(df):,} orders · {df['delivery_user_id'].nunique():,} couriers · "
    f"{df['receipt_date'].min()} to {df['receipt_date'].max()}"
)

# ------------------------------------------------------------------
tab_signals, tab_overview, tab_couriers, tab_triage, tab_zones, tab_map = st.tabs(
    ["Signals", "Overview", "Courier Leaderboard", "Integrity Triage", "Zone Efficiency", "Map"]
)

# ---------------- SIGNALS ----------------
with tab_signals:
    section_label("What needs attention", right=f"{len(df):,} orders in view")
    st.caption("Auto-generated from the metrics in the other tabs -- every sentence traces back to a computed number, nothing here is predicted.")
    for s in generate_signals(df, sla_minutes=sla):
        signal(s["icon"], s["text"])

# ---------------- OVERVIEW ----------------
with tab_overview:
    summary = fleet_summary(df, sla_minutes=sla)
    isum = integrity_summary(df)

    kpis = "".join([
        kpi_card("Total orders", f"{summary['total_orders']:,}"),
        kpi_card("Active couriers", f"{summary['active_couriers']:,}", tone="violet"),
        kpi_card("Median delivery time", f"{summary['median_minutes']:.0f} min"),
        kpi_card("On-time rate", f"{summary['on_time_rate']:.1f}%",
                 tone="teal" if summary["on_time_rate"] >= 80 else "amber"),
        kpi_card("Integrity flags", f"{isum['flag_rate']:.1f}%",
                 tone="red" if isum["flag_rate"] > 10 else "amber" if isum["flag_rate"] > 3 else "teal"),
    ])
    st.markdown(f'<div class="kpi-row">{kpis}</div>', unsafe_allow_html=True)

    section_label("Daily order volume")
    daily = df.groupby("receipt_date").size().reset_index(name="orders")
    fig = px.area(daily, x="receipt_date", y="orders")
    fig.update_traces(line_color="#F5A85A", fillcolor="rgba(245,168,90,0.15)")
    fig.update_layout(
        template="plotly_dark", plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=10, r=10, t=10, b=10), height=280,
    )
    st.plotly_chart(fig, use_container_width=True)

    col1, col2 = st.columns(2)
    with col1:
        section_label("Delivery time distribution")
        fig2 = px.histogram(df, x="delivery_time_minutes", nbins=50)
        fig2.add_vline(x=sla, line_dash="dash", line_color="#F5A85A",
                        annotation_text="SLA", annotation_font_color="#F5A85A")
        fig2.update_traces(marker_color="#8B7CF6")
        fig2.update_layout(
            template="plotly_dark", plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=10, r=10, t=10, b=10), height=280,
        )
        st.plotly_chart(fig2, use_container_width=True)
    with col2:
        section_label("Trip distance distribution (receipt -> sign-off)")
        review_cut = df["trip_distance_km"].quantile(flag_pct)
        fig3 = px.histogram(df, x="trip_distance_km", nbins=50)
        fig3.add_vline(x=review_cut, line_dash="dash", line_color="#FF6B6B",
                        annotation_text=f"p{int(flag_pct*100)} flag threshold", annotation_font_color="#FF6B6B")
        fig3.update_traces(marker_color="#F5A85A")
        fig3.update_layout(
            template="plotly_dark", plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=10, r=10, t=10, b=10), height=280,
        )
        st.plotly_chart(fig3, use_container_width=True)

# ---------------- COURIER LEADERBOARD ----------------
with tab_couriers:
    st.caption("Couriers with fewer than 5 orders are excluded -- not enough volume for a reliable signal.")
    board = courier_leaderboard(df, sla_minutes=sla)

    if board.empty:
        empty_state("No couriers meet the minimum order volume yet.")
    else:
        section_label(f"Needs attention first", right=f"{len(board)} couriers ranked")
        worst = board.head(10).copy()
        fig = go.Figure(go.Bar(
            x=worst["on_time_rate"], y=worst["delivery_user_id"].astype(str).str.slice(0, 10) + "\u2026",
            orientation="h", marker_color="#F5A85A",
        ))
        fig.update_layout(
            template="plotly_dark", plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=10, r=10, t=10, b=10), height=340,
            xaxis_title="On-time rate (%)", yaxis=dict(autorange="reversed"),
        )
        st.plotly_chart(fig, use_container_width=True)

        section_label("Full leaderboard")
        st.dataframe(
            board.rename(columns={
                "delivery_user_id": "Courier ID", "orders": "Orders",
                "median_minutes": "Median (min)", "on_time_rate": "On-time %",
                "avg_trip_distance_km": "Avg trip distance (km)",
                "integrity_flag_rate": "Integrity flag %",
            }),
            use_container_width=True, hide_index=True,
        )
        st.download_button(
            "Export leaderboard (CSV)", data=board.to_csv(index=False).encode("utf-8"),
            file_name="courier_leaderboard.csv",
        )

        section_label("Courier drill-down")
        courier_ids = board["delivery_user_id"].astype(str).tolist()
        picked = st.selectbox("Select a courier", courier_ids)
        if picked:
            cdf = df[df["delivery_user_id"].astype(str) == picked]
            crow = board[board["delivery_user_id"].astype(str) == picked].iloc[0]

            st.markdown(
                f"""
                <div class="profile-card">
                  <div class="profile-id">{picked}</div>
                  <div class="profile-headline">{int(crow['orders'])} orders &middot; {crow['on_time_rate']:.1f}% on-time &middot; {crow['median_minutes']:.0f} min median</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            c1, c2 = st.columns(2)
            with c1:
                daily_c = cdf.groupby("receipt_date").agg(
                    orders=("order_id", "count"), median_minutes=("delivery_time_minutes", "median")
                ).reset_index()
                figc = px.line(daily_c, x="receipt_date", y="median_minutes", markers=True)
                figc.add_hline(y=sla, line_dash="dash", line_color="#F5A85A", annotation_text="SLA")
                figc.update_traces(line_color="#8B7CF6")
                figc.update_layout(
                    template="plotly_dark", plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                    margin=dict(l=10, r=10, t=30, b=10), height=260,
                    title="Daily median delivery time",
                )
                st.plotly_chart(figc, use_container_width=True)
            with c2:
                cflagged = cdf[cdf["integrity_flag"] == True]  # noqa: E712
                st.metric("Flagged orders for this courier", len(cflagged))
                if not cflagged.empty:
                    st.dataframe(
                        cflagged[["order_id", "receipt_time", "trip_distance_km", "integrity_severity"]]
                        .sort_values("trip_distance_km", ascending=False)
                        .rename(columns={
                            "order_id": "Order", "receipt_time": "Received",
                            "trip_distance_km": "Trip (km)", "integrity_severity": "Severity",
                        }),
                        use_container_width=True, hide_index=True, height=210,
                    )
                else:
                    empty_state("No flagged orders for this courier.")

# ---------------- INTEGRITY TRIAGE ----------------
with tab_triage:
    isum = integrity_summary(df)
    kpis = "".join([
        kpi_card("Flagged orders", f"{isum['flagged']:,}", tone="amber"),
        kpi_card("Flag rate", f"{isum['flag_rate']:.2f}%",
                 tone="red" if isum["flag_rate"] > 10 else "amber"),
        kpi_card("Severe cases", f"{isum['severe']:,}", tone="red"),
    ])
    st.markdown(f'<div class="kpi-row">{kpis}</div>', unsafe_allow_html=True)

    st.markdown(
        '<div class="rada-disclosure"><b>What this flags:</b> orders where the courier\'s recorded trip '
        '(receipt point to sign-off point) is unusually long compared to the rest of the fleet, based on '
        'this dataset\'s own distribution -- not a comparison to a labeled delivery address, since this '
        'dataset\'s delivery-point coordinates turned out to be unreliable on inspection (see README). '
        'A long trip doesn\'t prove an issue on its own, but it is the most defensible signal available '
        'here for prioritizing which completed orders a dispatcher reviews before payout or a dispute. '
        'Point this at a real operator feed with trustworthy delivery-point data to sharpen it further.</div>',
        unsafe_allow_html=True,
    )

    queue = triage_queue(df, limit=100)
    if queue.empty:
        empty_state("No orders exceed the integrity flag threshold at the current setting.")
    else:
        section_label(f"Triage queue", right=f"top {len(queue)} by trip distance")
        display = queue.copy()
        display["trip_distance_km"] = display["trip_distance_km"].round(2)
        display["delivery_time_minutes"] = display["delivery_time_minutes"].round(1)
        st.dataframe(
            display.rename(columns={
                "order_id": "Order", "delivery_user_id": "Courier",
                "from_city_name": "City", "from_dipan_id": "Depot",
                "receipt_time": "Received", "sign_time": "Signed",
                "trip_distance_km": "Trip distance (km)", "integrity_severity": "Severity",
                "delivery_time_minutes": "Delivery (min)",
            }),
            use_container_width=True, hide_index=True,
        )
        st.download_button(
            "Export triage queue (CSV)", data=queue.to_csv(index=False).encode("utf-8"),
            file_name="integrity_triage_queue.csv",
        )

# ---------------- ZONE EFFICIENCY ----------------
with tab_zones:
    zones = zone_efficiency(df)
    if zones.empty:
        empty_state("No depots meet the minimum order volume yet.")
    else:
        section_label("Depot median delivery time", right="slowest first")
        top = zones.head(15)
        fig = go.Figure(go.Bar(
            x=top["median_minutes"], y=top["from_dipan_id"].astype(str).str.slice(0, 10) + "\u2026",
            orientation="h", marker_color="#8B7CF6",
        ))
        fig.update_layout(
            template="plotly_dark", plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=10, r=10, t=10, b=10), height=420,
            xaxis_title="Median delivery time (min)", yaxis=dict(autorange="reversed"),
        )
        st.plotly_chart(fig, use_container_width=True)

        section_label("Full depot table")
        st.dataframe(
            zones.rename(columns={
                "from_dipan_id": "Depot ID", "orders": "Orders",
                "median_minutes": "Median (min)", "avg_trip_distance_km": "Avg trip distance (km)",
                "cities": "City",
            }),
            use_container_width=True, hide_index=True,
        )
        st.download_button(
            "Export zone table (CSV)", data=zones.to_csv(index=False).encode("utf-8"),
            file_name="zone_efficiency.csv",
        )

# ---------------- MAP ----------------
with tab_map:
    section_label("Delivery density", right=f"sampled up to 8,000 points")
    points = delivery_points(df)
    if points.empty:
        empty_state("No geolocated deliveries in the current filter.")
    else:
        color_map = {"clean": "#35D6A8", "review": "#F5A85A", "severe": "#FF6B6B"}
        points["severity_str"] = points["integrity_severity"].astype(str)
        fig = px.scatter_map(
            points, lat="lat", lon="lng", color="severity_str",
            color_discrete_map=color_map,
            hover_data={"from_city_name": True, "delivery_time_minutes": True, "severity_str": False},
            zoom=5, height=560,
        )
        fig.update_layout(
            map_style="carto-darkmatter",
            margin=dict(l=0, r=0, t=0, b=0),
            legend_title_text="Integrity",
            paper_bgcolor="rgba(0,0,0,0)",
        )
        st.plotly_chart(fig, use_container_width=True)
        st.caption(
            "Plotting sign-off coordinates. poi_lat/poi_lng are excluded -- see README for why."
        )

# ------------------------------------------------------------------
st.markdown(
    '<div class="rada-footer">'
    '<span>Rada &middot; courier fleet intelligence &middot; Suleiman Adam Machano (0x-Pulse)</span>'
    '<span>Proof-of-concept dataset &middot; ready for a live operator feed</span>'
    '</div>',
    unsafe_allow_html=True,
)
