"""
core/styles.py

Rada design system v3 -- light, premium SaaS aesthetic.

v1/v2 were dark-console themes (justified at the time: "a tool a
dispatcher stares at all shift"). Moving to light on request, aiming for
the Stripe/Linear register: clean white surfaces, soft shadows instead of
borders-as-primary-structure, one confident color doing real work rather
than a muted palette apologizing for itself.

Token system
------------
Color:
  --bg          #F6F7FB  soft cool-white canvas (not pure white -- pure
                          white against white cards has no depth)
  --surface     #FFFFFF  card surface
  --surface-2   #FAFBFD  subtle raised surface (hover, nested panels)
  --border      #E6E8F0  hairline dividers
  --text        #14161F  primary text (near-black, not pure black)
  --muted       #6B7280  secondary text, labels
  --indigo      #4F46E5  primary accent -- actions, links, identity
  --coral       #FF6B4A  secondary accent -- attention, warmth, brand warmth
  --teal        #0EA5A0  positive / clean / on-time
  --red         #E23744  severe / off-SLA / danger
  --amber       #F5A524  review / caution (between clean and severe)

Type:
  Display : 'Space Grotesk' -- headers, KPI numbers
  Body    : 'Inter' -- labels, prose, table text
  Mono    : 'JetBrains Mono' -- order IDs, coordinates, timestamps

Signature element: a soft indigo-to-coral gradient bar under the wordmark
(a restrained nod to the old aurora glow, without a dark background to
carry it) plus a gentle drop-shadow system on cards instead of borders
doing all the work -- what actually reads as "considered" in a light UI.
"""

import streamlit as st

FONTS = """
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;600;700&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">
"""

CSS = """
<style>
:root {
  --bg: #F6F7FB;
  --surface: #FFFFFF;
  --surface-2: #FAFBFD;
  --border: #E6E8F0;
  --text: #14161F;
  --muted: #6B7280;
  --indigo: #4F46E5;
  --coral: #FF6B4A;
  --teal: #0EA5A0;
  --red: #E23744;
  --amber: #F5A524;
  --shadow-sm: 0 1px 2px rgba(20,22,31,0.04), 0 1px 3px rgba(20,22,31,0.06);
  --shadow-md: 0 4px 10px rgba(20,22,31,0.06), 0 2px 4px rgba(20,22,31,0.04);
}

html, body, .stApp { background: var(--bg) !important; color: var(--text); }
* { font-family: 'Inter', sans-serif; }
.block-container { padding-top: 0; padding-bottom: 3rem; max-width: 1220px; }

h1, h2, h3, .rada-display {
  font-family: 'Space Grotesk', sans-serif !important;
  letter-spacing: -0.01em; color: var(--text) !important;
}

/* ---------- Hero header ---------- */
.rada-hero {
  margin: 0 -1rem 1.8rem -1rem; padding: 2rem 1.6rem 1.5rem 1.6rem;
  background: var(--surface);
  border-bottom: 1px solid var(--border);
}
.rada-hero-inner { display: flex; align-items: flex-end; justify-content: space-between; flex-wrap: wrap; gap: 0.6rem; }
.rada-wordmark {
  font-family: 'Space Grotesk', sans-serif; font-weight: 700; font-size: 2rem;
  color: var(--text); display: flex; align-items: center; gap: 0.6rem; line-height: 1;
}
.rada-wordmark .dot {
  width: 11px; height: 11px; border-radius: 50%;
  background: linear-gradient(135deg, var(--coral), var(--indigo));
  box-shadow: 0 0 0 0 rgba(255,107,74,0.45);
  animation: scanpulse 2.4s infinite;
}
.rada-gradient-bar {
  height: 3px; width: 64px; border-radius: 3px; margin-top: 0.55rem;
  background: linear-gradient(90deg, var(--indigo), var(--coral));
}
.rada-sub { color: var(--muted); font-size: 0.92rem; margin-top: 0.5rem; max-width: 48ch; }
.rada-tag {
  color: var(--muted); font-size: 0.78rem; font-family: 'JetBrains Mono', monospace;
  border: 1px solid var(--border); border-radius: 999px; padding: 0.3rem 0.75rem;
  background: var(--surface-2);
}
@keyframes scanpulse {
  0%   { box-shadow: 0 0 0 0 rgba(255,107,74,0.4); }
  70%  { box-shadow: 0 0 0 10px rgba(255,107,74,0); }
  100% { box-shadow: 0 0 0 0 rgba(255,107,74,0); }
}

/* ---------- KPI cards ---------- */
.kpi-row { display: flex; gap: 0.9rem; margin-bottom: 1.7rem; flex-wrap: wrap; }
.kpi {
  flex: 1; min-width: 170px;
  background: var(--surface); border: 1px solid var(--border);
  box-shadow: var(--shadow-sm);
  border-radius: 14px; padding: 1.05rem 1.2rem;
  transition: box-shadow .15s ease, transform .15s ease;
}
.kpi:hover { box-shadow: var(--shadow-md); transform: translateY(-1px); }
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
.kpi .value.violet { color: var(--indigo); }

/* ---------- Section labels ---------- */
.rada-section {
  font-family: 'JetBrains Mono', monospace; font-size: 0.74rem;
  color: var(--muted); text-transform: uppercase; letter-spacing: 0.09em;
  margin: 1.6rem 0 0.65rem 0; border-left: 2px solid var(--coral);
  padding-left: 0.6rem; display: flex; align-items: center; justify-content: space-between;
}

/* ---------- Notices ---------- */
.rada-disclosure {
  background: var(--surface-2); border: 1px solid var(--border);
  border-left: 3px solid var(--indigo);
  border-radius: 10px; padding: 0.9rem 1.1rem; font-size: 0.85rem;
  color: var(--muted); line-height: 1.55; margin-bottom: 1.3rem;
}
.rada-disclosure b { color: var(--text); }

.rada-signal {
  background: var(--surface); border: 1px solid var(--border);
  box-shadow: var(--shadow-sm);
  border-radius: 12px; padding: 0.95rem 1.15rem; margin-bottom: 0.7rem;
  display: flex; gap: 0.75rem; align-items: flex-start;
}
.rada-signal .icon { font-size: 1.1rem; line-height: 1.3; }
.rada-signal .body { font-size: 0.9rem; color: var(--text); line-height: 1.5; }
.rada-signal .body .muted { color: var(--muted); }

.rada-empty {
  text-align: center; padding: 2.4rem 1rem; color: var(--muted);
  border: 1px dashed var(--border); border-radius: 12px; font-size: 0.9rem;
  background: var(--surface-2);
}

/* ---------- Badges ---------- */
.badge {
  display: inline-block; padding: 0.16rem 0.6rem; border-radius: 999px;
  font-family: 'JetBrains Mono', monospace; font-size: 0.72rem; font-weight: 500;
}
.badge.severe { background: rgba(226,55,68,0.10); color: var(--red); }
.badge.review { background: rgba(245,165,36,0.14); color: #B4740B; }
.badge.clean  { background: rgba(14,165,160,0.12); color: var(--teal); }

/* ---------- Profile card ---------- */
.profile-card {
  background: var(--surface); border: 1px solid var(--border);
  box-shadow: var(--shadow-sm);
  border-radius: 16px; padding: 1.4rem 1.5rem;
  margin-bottom: 1.2rem;
}
.profile-id {
  font-family: 'JetBrains Mono', monospace; font-size: 0.82rem; color: var(--muted);
}
.profile-headline {
  font-family: 'Space Grotesk', sans-serif; font-size: 1.3rem; font-weight: 600;
  color: var(--text); margin: 0.2rem 0 0.8rem 0;
}

/* ---------- Pricing cards ---------- */
.price-card {
  background: var(--surface); border: 1px solid var(--border);
  box-shadow: var(--shadow-sm); border-radius: 18px; padding: 1.8rem 1.6rem;
  height: 100%;
}
.price-card.featured { border: 2px solid var(--indigo); box-shadow: var(--shadow-md); position: relative; }
.price-card .plan-name { font-family: 'Space Grotesk', sans-serif; font-weight: 600; font-size: 1.15rem; }
.price-card .plan-price { font-family: 'Space Grotesk', sans-serif; font-weight: 700; font-size: 2.1rem; margin: 0.4rem 0; }
.price-card .plan-price span { font-size: 0.95rem; color: var(--muted); font-weight: 500; }
.price-card ul { padding-left: 1.1rem; color: var(--text); font-size: 0.9rem; line-height: 1.9; }
.price-badge {
  position: absolute; top: -12px; right: 20px; background: var(--indigo); color: white;
  font-size: 0.7rem; font-family: 'JetBrains Mono', monospace; padding: 0.25rem 0.7rem; border-radius: 999px;
}

/* ---------- Onboarding checklist ---------- */
.step-card {
  display: flex; gap: 0.9rem; align-items: flex-start;
  background: var(--surface); border: 1px solid var(--border);
  box-shadow: var(--shadow-sm); border-radius: 14px; padding: 1.1rem 1.3rem; margin-bottom: 0.8rem;
}
.step-num {
  flex-shrink: 0; width: 28px; height: 28px; border-radius: 50%;
  background: linear-gradient(135deg, var(--indigo), var(--coral));
  color: white; display: flex; align-items: center; justify-content: center;
  font-family: 'Space Grotesk', sans-serif; font-weight: 600; font-size: 0.85rem;
}
.step-title { font-weight: 600; color: var(--text); margin-bottom: 0.2rem; }
.step-body { color: var(--muted); font-size: 0.87rem; line-height: 1.5; }

/* ---------- Misc ---------- */
[data-testid="stDataFrame"] { border: 1px solid var(--border); border-radius: 10px; }
button[data-baseweb="tab"] { font-family: 'Space Grotesk', sans-serif; font-weight: 500; }
section[data-testid="stSidebar"] { background: var(--surface); border-right: 1px solid var(--border); }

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
              <div class="rada-gradient-bar"></div>
              <div class="rada-sub">{subtitle}</div>
            </div>
            <div class="rada-tag">courier fleet intelligence &middot; {tag}</div>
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
