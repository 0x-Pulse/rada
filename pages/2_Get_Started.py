"""
pages/2_Get_Started.py

Onboarding checklist -- concrete, copy-pasteable steps tied to the actual
API and app built in this repo, not generic placeholder text.
"""

import streamlit as st

from core.styles import inject, hero, section_label

st.set_page_config(page_title="Rada -- Get Started", layout="wide", page_icon="\U0001F4E1")
inject()
hero("From signup to live data in four steps.", tag="get started")


def step(n, title, body_markdown):
    st.markdown(f'<div class="step-card"><div class="step-num">{n}</div><div>', unsafe_allow_html=True)
    st.markdown(f'<div class="step-title">{title}</div>', unsafe_allow_html=True)
    st.markdown(body_markdown)
    st.markdown('</div></div>', unsafe_allow_html=True)


step(
    1, "Create your workspace",
    "Go to the main app page, open the **Create a workspace** tab, and sign up with your "
    "company name. This gives you a `tenant_id` -- your data is isolated to your workspace only, "
    "nobody else's login can see it.",
)

step(
    2, "Get real data flowing",
    "Two ways: **(a)** upload a CSV from the sidebar for a one-off look, or **(b)** POST live "
    "orders to the ingestion API as your order system generates them, so the dashboard updates "
    "automatically. Example for (b):",
)
st.code(
    '''curl -X POST https://your-deployment/api/v1/YOUR_TENANT_ID/orders \\
  -H "X-API-Key: YOUR_API_KEY" \\
  -H "Content-Type: application/json" \\
  -d '{
    "orders": [{
      "order_id": "ord_123",
      "courier_id": "courier_45",
      "city": "Dodoma",
      "depot_id": "depot_a",
      "receipt_time": "2026-07-12 08:00:00",
      "receipt_lat": -6.163, "receipt_lng": 35.752,
      "sign_time": "2026-07-12 08:31:00",
      "sign_lat": -6.161, "sign_lng": 35.749
    }]
  }' ''',
    language="bash",
)
st.caption(
    "API keys are set via the `RADA_API_KEYS` environment variable on the deployment "
    "(`tenant_a:key123,tenant_b:key456`) -- ask whoever deployed Rada for your key, "
    "or set it yourself if you're self-hosting (see the README)."
)

step(
    3, "Turn on alerting (optional)",
    "Rada can text or WhatsApp your dispatcher when a severe signal shows up. This requires "
    "**your own Twilio account** -- Rada can't send messages on your behalf without it. "
    "Set these three environment variables on your deployment:",
)
st.code(
    "TWILIO_ACCOUNT_SID=your_sid\nTWILIO_AUTH_TOKEN=your_token\nTWILIO_FROM_NUMBER=+1xxxxxxxxxx",
    language="bash",
)
st.caption("Without these set, the Alerts panel in the sidebar will say so plainly rather than pretending to send.")

step(
    4, "Set your SLA and start watching Signals",
    "In the sidebar, set your on-time SLA to match your real contract terms, then check the "
    "**Signals** tab first each session -- it's a plain-language summary of what changed, "
    "before you dig into any specific table.",
)

section_label("Self-hosting")
st.markdown(
    """
```bash
git clone https://github.com/0x-Pulse/rada.git
cd rada
docker compose up --build
```
This starts both the dashboard (port 8501) and the ingestion API (port 8000).
See `README.md` for the full deployment guide, including the GitHub Actions
CI workflow that runs the test suite on every push.
"""
)
