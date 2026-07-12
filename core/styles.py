"""
core/styles.py

Rada design system v2 — "night ops console with a signal."

v1 was dark-bg + single amber accent, which is close to one of the
default AI-generated looks (near-black + one bright accent) even though
it was deliberately chosen. This revision keeps the console feel — this
is a tool someone stares at all shift — but makes it a duotone system
(amber for attention/action, violet for data identity) with glass-panel
surfaces and a soft gradient glow, so it reads as a considered product
rather than a dark Streamlit default with CSS on top.

Token system
------------
Color:
  --bg          #070B14  base canvas, near-black navy
  --bg-glow-a   rgba(139,92,246,.16)  violet radial glow, header only
  --bg-glow-b   rgba(245,168,90,.12)  amber radial glow, header only
  --glass       rgba(255,255,255,.035) glass card fill
  --glass-brd   rgba(255,255,255,.09) glass card border
  --surface     #10152A  solid surface (tables, dataframes)
  --border      #232B45  hairline dividers
  --text        #F1F4FA  primary text
  --muted       #8D97B3  secondary text, labels
  --amber       #F5A85A  signature accent — attention, action, in-progress
  --violet      #8B7CF6  secondary accent — data identity, courier/route
  --teal        #35D6A8  positive / clean / on-time
  --red         #FF6B6B  severe / off-SLA

Type:
  Display : 'Space Grotesk' — headers, KPI numbers
  Body    : 'Inter' — labels, prose, table text
  Mono    : 'JetBrains Mono' — order IDs, coordinates, timestamps

Signature element: an aurora-glow header band (violet + amber radial
gradients bleeding into the dark canvas) behind the wordmark, appearing
exactly once at the top of the page — not repeated as a background trick
throughout, so it reads as a considered entrance rather than decoration.
"""

import streamlit as st

FONTS = """
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;600;700&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">
"""

CSS = """
<style>
:root {
  --bg: #070B14;
  --glass: rgba(255,255,255,0.035);
  --glass-brd: rgba(255,255,255,0.09);
  --surface: #10152A;
  --border: #232B45;
  --text: #F1F4FA;
  --muted: #8D97B3;
  --amber: #F5A85A;
  --violet: #8B7CF6;
  --teal: #35D6A8;
  --red: #FF6B6B;
}

html, body, .stApp { background: var(--bg) !important; color: var(--text); }
* { font-family: 'Inter', sans-serif; }
.block-container { padding-top: 0; padding-bottom: 3rem; max-width: 1220px; }

h1, h2, h3, .rada-display {
  font-family: 'Space Grotesk', sans-serif !important;
  letter-spacing: -0.01em; color: var(--text) !important;
}

/* ---------- Aurora header band (signature element, once) ---------- */
.rada-hero {
  position: relative; overflow: hidden;
  margin: 0 -1rem 1.8rem -1rem; padding: 2.2rem 1.6rem 1.6rem 1.6rem;
  border-bottom: 1px solid var(--border);
  background:
    radial-gradient(ellipse 70% 100% at 15% 0%, rgba(139,92,246,0.20), transparent 60%),
    radial-gradient(ellipse 60% 90% at 90% 10%, rgba(245,168,90,0.16), transparent 60%);
}
.rada-hero-inner { display: flex; align-items: flex-end; justify-content: space-between; flex-wrap: wrap; gap: 0.6rem; }
.rada-wordmark {
  font-family: 'Space Grotesk', sans-serif; font-weight: 700; font-size: 2rem;
  color: var(--text); display: flex; align-items: center; gap: 0.6rem; line-height: 1;
}
.rada-wordmark .dot {
  width: 11px; height: 11px; border-radius: 50%;
  background: linear-gradient(135deg, var(--amber), var(--violet));
  box-shadow: 0 0 0 0 rgba(245,168,90,0.55);
  animation: scanpulse 2.4s infinite;
}
.rada-sub { color: var(--muted); font-size: 0.92rem; margin-top: 0.35rem; max-width: 46ch; }
.rada-tag {
  color: var(--muted); font-size: 0.78rem; font-family: 'JetBrains Mono', monospace;
  border: 1px solid var(--glass-brd); border-radius: 999px; padding: 0.3rem 0.75rem;
  background: var(--glass);
}
@keyframes scanpulse {
  0%   { box-shadow: 0 0 0 0 rgba(245,168,90,0.5); }
  70%  { box-shadow: 0 0 0 12px rgba(245,168,90,0); }
  100% { box-shadow: 0 0 0 0 rgba(245,168,90,0); }
}

/* ---------- KPI glass cards ---------- */
.kpi-row { display: flex; gap: 0.9rem; margin-bottom: 1.7rem; flex-wrap: wrap; }
.kpi {
  flex: 1; min-width: 170px;
  background: var(--glass); border: 1px solid var(--glass-brd);
  backdrop-filter: blur(10px);
  border-radius: 14px; padding: 1.05rem 1.2rem;
  transition: border-color .15s ease, transform .15s ease;
}
.kpi:hover { border-color: rgba(245,168,90,0.35); transform: translateY(-1px); }
.kpi .label {
  font-size: 0.72rem; text-transform: uppercase; letter-spacing: 0.07em;
  color: var(--muted); margin-bottom: 0.4rem;
}
.kpi .value {
  font-family: 'Space Grotesk', sans-serif; font-weight: 600;
  font-size: 1.65rem; color: var(--text); line-height: 1;
}
.kpi .delta { font-size: 0.74rem; margin-top: 0.35rem; font-family: 'JetBrains Mono', monospace; }
.kpi .delta.up { color: var(--teal); }
.kpi .delta.down { color: var(--red); }
.kpi .value.amber { color: var(--amber); }
.kpi .value.teal { color: var(--teal); }
.kpi .value.red { color: var(--red); }
.kpi .value.violet { color: var(--violet); }

/* ---------- Section labels ---------- */
.rada-section {
  font-family: 'JetBrains Mono', monospace; font-size: 0.74rem;
  color: var(--muted); text-transform: uppercase; letter-spacing: 0.09em;
  margin: 1.6rem 0 0.65rem 0; border-left: 2px solid var(--amber);
  padding-left: 0.6rem; display: flex; align-items: center; justify-content: space-between;
}

/* ---------- Notices ---------- */
.rada-disclosure {
  background: var(--glass); border: 1px solid var(--glass-brd);
  border-left: 3px solid var(--violet); backdrop-filter: blur(8px);
  border-radius: 10px; padding: 0.9rem 1.1rem; font-size: 0.85rem;
  color: var(--muted); line-height: 1.55; margin-bottom: 1.3rem;
}
.rada-disclosure b { color: var(--text); }

.rada-signal {
  background: var(--glass); border: 1px solid var(--glass-brd);
  border-radius: 12px; padding: 0.95rem 1.15rem; margin-bottom: 0.7rem;
  display: flex; gap: 0.75rem; align-items: flex-start;
}
.rada-signal .icon { font-size: 1.1rem; line-height: 1.3; }
.rada-signal .body { font-size: 0.9rem; color: var(--text); line-height: 1.5; }
.rada-signal .body .muted { color: var(--muted); }

.rada-empty {
  text-align: center; padding: 2.4rem 1rem; color: var(--muted);
  border: 1px dashed var(--border); border-radius: 12px; font-size: 0.9rem;
}

/* ---------- Badges ---------- */
.badge {
  display: inline-block; padding: 0.16rem 0.6rem; border-radius: 999px;
  font-family: 'JetBrains Mono', monospace; font-size: 0.72rem; font-weight: 500;
}
.badge.severe { background: rgba(255,107,107,0.15); color: var(--red); }
.badge.review { background: rgba(245,168,90,0.15); color: var(--amber); }
.badge.clean  { background: rgba(53,214,168,0.15); color: var(--teal); }

/* ---------- Courier profile card ---------- */
.profile-card {
  background: var(--glass); border: 1px solid var(--glass-brd);
  backdrop-filter: blur(10px); border-radius: 16px; padding: 1.4rem 1.5rem;
  margin-bottom: 1.2rem;
}
.profile-id {
  font-family: 'JetBrains Mono', monospace; font-size: 0.82rem; color: var(--muted);
}
.profile-headline {
  font-family: 'Space Grotesk', sans-serif; font-size: 1.3rem; font-weight: 600;
  color: var(--text); margin: 0.2rem 0 0.8rem 0;
}

/* ---------- Misc ---------- */
[data-testid="stDataFrame"] { border: 1px solid var(--border); border-radius: 10px; }
button[data-baseweb="tab"] { font-family: 'Space Grotesk', sans-serif; font-weight: 500; }
section[data-testid="stSidebar"] { background: #0A0F1D; border-right: 1px solid var(--border); }
section[data-testid="stSidebar"] * { color: var(--text); }

.rada-footer {
  margin-top: 2.6rem; padding-top: 1rem; border-top: 1px solid var(--border);
  color: var(--muted); font-size: 0.78rem; font-family: 'JetBrains Mono', monospace;
  display: flex; justify-content: space-between; flex-wrap: wrap; gap: 0.4rem;
}
</style>
"""


def inject():
    st.markdown(FONTS, unsafe_allow_html=True)
    st.markdown(CSS, unsafe_allow_html=True)


def hero(subtitle: str = "", tag: str = "live triage"):
    st.markdown(
        f"""
        <div class="rada-hero">
          <div class="rada-hero-inner">
            <div>
              <div class="rada-wordmark"><span class="dot"></span>RADA</div>
              <div class="rada-sub">{subtitle}</div>
            </div>
            <div class="rada-tag">courier fleet intelligence · {tag}</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def kpi_card(label: str, value: str, tone: str = "", delta: str = "", delta_dir: str = "") -> str:
    tone_class = f" {tone}" if tone else ""
    delta_html = ""
    if delta:
        delta_html = f'<div class="delta {delta_dir}">{delta}</div>'
    return (
        f'<div class="kpi"><div class="label">{label}</div>'
        f'<div class="value{tone_class}">{value}</div>{delta_html}</div>'
    )


def section_label(text: str, right: str = "") -> None:
    right_html = f"<span>{right}</span>" if right else ""
    st.markdown(f'<div class="rada-section"><span>{text}</span>{right_html}</div>', unsafe_allow_html=True)


def empty_state(message: str) -> None:
    st.markdown(f'<div class="rada-empty">{message}</div>', unsafe_allow_html=True)


def badge(text: str, severity: str) -> str:
    return f'<span class="badge {severity}">{text}</span>'


def signal(icon: str, body_html: str) -> None:
    st.markdown(
        f'<div class="rada-signal"><div class="icon">{icon}</div><div class="body">{body_html}</div></div>',
        unsafe_allow_html=True,
    )
