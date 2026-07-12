"""
pages/1_Pricing.py

Public pricing page -- no login required, same as any real SaaS site
lets prospects see pricing before signing up.

Honest note kept in the page itself: these are illustrative tiers, not
live billing. No payment processor is wired up -- that requires a Stripe
(or similar) account, which is a business decision for the operator to
make, not something to fabricate here.
"""

import streamlit as st

from core.styles import inject, hero, section_label

st.set_page_config(page_title="Rada -- Pricing", layout="wide", page_icon="\U0001F4E1")
inject()
hero("Simple pricing for fleets of any size.", tag="pricing")

st.markdown(
    '<div class="rada-disclosure"><b>Note:</b> these tiers are illustrative, designed to show '
    'how the product would be packaged. No payment processing is live yet -- that requires '
    'connecting a real payment processor (e.g. Stripe), which is a business setup step, not a '
    'coding one. Reach out below to be onboarded manually in the meantime.</div>',
    unsafe_allow_html=True,
)

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown(
        """
        <div class="price-card">
          <div class="plan-name">Starter</div>
          <div class="plan-price">$0<span>/mo</span></div>
          <p style="color:var(--muted); font-size:0.88rem;">For evaluating Rada on your own data.</p>
          <ul>
            <li>1 workspace</li>
            <li>CSV upload only</li>
            <li>Up to 5,000 orders/month</li>
            <li>Courier Leaderboard &amp; Integrity Triage</li>
            <li>Community support</li>
          </ul>
        </div>
        """,
        unsafe_allow_html=True,
    )

with col2:
    st.markdown(
        """
        <div class="price-card featured">
          <span class="price-badge">MOST POPULAR</span>
          <div class="plan-name">Growth</div>
          <div class="plan-price">$79<span>/mo</span></div>
          <p style="color:var(--muted); font-size:0.88rem;">For an active courier operation.</p>
          <ul>
            <li>1 workspace, up to 10 users</li>
            <li>Live ingestion API</li>
            <li>Up to 100,000 orders/month</li>
            <li>All views + Map + Signals</li>
            <li>SMS/WhatsApp alerting (your Twilio account)</li>
            <li>Email support</li>
          </ul>
        </div>
        """,
        unsafe_allow_html=True,
    )

with col3:
    st.markdown(
        """
        <div class="price-card">
          <div class="plan-name">Enterprise</div>
          <div class="plan-price">Custom</div>
          <p style="color:var(--muted); font-size:0.88rem;">For multi-fleet or multi-country operators.</p>
          <ul>
            <li>Unlimited workspaces</li>
            <li>Unlimited orders</li>
            <li>SSO / custom auth</li>
            <li>Dedicated deployment</li>
            <li>SLA-backed support</li>
          </ul>
        </div>
        """,
        unsafe_allow_html=True,
    )

section_label("Questions")
st.markdown(
    "Reach out to discuss a pilot: **Suleiman Adam Machano** &middot; "
    "[GitHub](https://github.com/0x-Pulse)"
)
