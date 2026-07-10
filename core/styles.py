"""
core/styles.py

Rada design system. Dark operations-console aesthetic: this is a tool a
dispatcher keeps open all shift, not a marketing page. One signature accent
(radar amber) carries all "needs attention" signals; a cool teal is used
narrowly for "clean/verified" states so the two never compete.

Token system
------------
Color:
  --bg        #0B1220  base canvas, near-black navy
  --surface   #141B2D  card surface
  --surface-2 #1B2438  raised surface / hover
  --border    #263047  hairline dividers
  --text      #E7ECF5  primary text
  --muted     #8592AD  secondary text, labels
  --amber     #F0A75A  signature accent — attention, in-progress, review
  --teal      #3ECF8E  clean / on-time / verified
  --red       #F2545B  severe / off-SLA

Type:
  Display : 'Space Grotesk' — headers, KPI numbers (geometric, distinct)
  Body    : 'Inter' — labels, prose, table text
  Mono    : 'JetBrains Mono' — order IDs, coordinates, timestamps

Signature element: the "scan" pulse — a slow radial ping on the integrity
badge, used exactly once per view, echoing the radar concept without
turning the whole UI into a motion demo.
"""

import streamlit as st

FONTS = """
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;600;700&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">
"""

CSS = """
<style>
:root {
  --bg: #0B1220;
  --surface: #141B2D;
  --surface-2: #1B2438;
  --border: #263047;
  --text: #E7ECF5;
  --muted: #8592AD;
  --amber: #F0A75A;
  --teal: #3ECF8E;
  --red: #F2545B;
}

html, body, .stApp { background: var(--bg) !important; color: var(--text); }
* { font-family: 'Inter', sans-serif; }

.block-container { padding-top: 1.6rem; padding-bottom: 3rem; max-width: 1200px; }

h1, h2, h3, .rada-display {
  font-family: 'Space Grotesk', sans-serif !important;
  letter-spacing: -0.01em;
  color: var(--text) !important;
}

/* Header band */
.rada-header {
  display: flex; align-items: baseline; justify-content: space-between;
  border-bottom: 1px solid var(--border);
  padding-bottom: 1.1rem; margin-bottom: 1.6rem;
}
.rada-wordmark {
  font-family: 'Space Grotesk', sans-serif;
  font-weight: 700; font-size: 1.5rem; color: var(--text);
  display: flex; align-items: center; gap: 0.5rem;
}
.rada-wordmark .dot {
  width: 9px; height: 9px; border-radius: 50%;
  background: var(--amber);
  box-shadow: 0 0 0 0 rgba(240,167,90,0.6);
  animation: scanpulse 2.4s infinite;
}
.rada-tag { color: var(--muted); font-size: 0.85rem; font-family: 'JetBrains Mono', monospace; }

@keyframes scanpulse {
  0%   { box-shadow: 0 0 0 0 rgba(240,167,90,0.55); }
  70%  { box-shadow: 0 0 0 10px rgba(240,167,90,0); }
  100% { box-shadow: 0 0 0 0 rgba(240,167,90,0); }
}

/* KPI cards */
.kpi-row { display: flex; gap: 0.9rem; margin-bottom: 1.6rem; flex-wrap: wrap; }
.kpi {
  flex: 1; min-width: 160px;
  background: var(--surface); border: 1px solid var(--border);
  border-radius: 10px; padding: 0.95rem 1.1rem;
}
.kpi .label {
  font-size: 0.72rem; text-transform: uppercase; letter-spacing: 0.06em;
  color: var(--muted); margin-bottom: 0.35rem;
}
.kpi .value {
  font-family: 'Space Grotesk', sans-serif; font-weight: 600;
  font-size: 1.55rem; color: var(--text);
}
.kpi .value.amber { color: var(--amber); }
.kpi .value.teal { color: var(--teal); }
.kpi .value.red { color: var(--red); }

/* Section labels */
.rada-section {
  font-family: 'JetBrains Mono', monospace; font-size: 0.75rem;
  color: var(--muted); text-transform: uppercase; letter-spacing: 0.08em;
  margin: 1.5rem 0 0.6rem 0; border-left: 2px solid var(--amber);
  padding-left: 0.55rem;
}

/* Disclosure / notice banners */
.rada-disclosure {
  background: var(--surface-2); border: 1px solid var(--border);
  border-left: 3px solid var(--amber);
  border-radius: 8px; padding: 0.85rem 1.05rem; font-size: 0.85rem;
  color: var(--muted); line-height: 1.5; margin-bottom: 1.2rem;
}
.rada-disclosure b { color: var(--text); }

.rada-empty {
  text-align: center; padding: 2.2rem 1rem; color: var(--muted);
  border: 1px dashed var(--border); border-radius: 10px; font-size: 0.9rem;
}

/* Severity badges */
.badge {
  display: inline-block; padding: 0.15rem 0.55rem; border-radius: 999px;
  font-family: 'JetBrains Mono', monospace; font-size: 0.72rem; font-weight: 500;
}
.badge.severe { background: rgba(242,84,91,0.15); color: var(--red); }
.badge.review { background: rgba(240,167,90,0.15); color: var(--amber); }
.badge.clean  { background: rgba(62,207,142,0.15); color: var(--teal); }

/* Dataframe / table tone-down */
[data-testid="stDataFrame"] { border: 1px solid var(--border); border-radius: 8px; }

/* Tabs */
button[data-baseweb="tab"] { font-family: 'Space Grotesk', sans-serif; font-weight: 500; }

/* Footer */
.rada-footer {
  margin-top: 2.5rem; padding-top: 1rem; border-top: 1px solid var(--border);
  color: var(--muted); font-size: 0.78rem; font-family: 'JetBrains Mono', monospace;
}
</style>
"""


def inject():
    st.markdown(FONTS, unsafe_allow_html=True)
    st.markdown(CSS, unsafe_allow_html=True)


def header():
    st.markdown(
        """
        <div class="rada-header">
          <div class="rada-wordmark"><span class="dot"></span>RADA</div>
          <div class="rada-tag">courier fleet intelligence · live triage</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def kpi_card(label: str, value: str, tone: str = "") -> str:
    tone_class = f" {tone}" if tone else ""
    return f"""<div class="kpi"><div class="label">{label}</div><div class="value{tone_class}">{value}</div></div>"""


def section_label(text: str) -> None:
    st.markdown(f'<div class="rada-section">{text}</div>', unsafe_allow_html=True)


def empty_state(message: str) -> None:
    st.markdown(f'<div class="rada-empty">{message}</div>', unsafe_allow_html=True)


def badge(text: str, severity: str) -> str:
    return f'<span class="badge {severity}">{text}</span>'
