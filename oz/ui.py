"""Streamlit skin, matched to the landing site (docs/index.html): dark emerald palette, Inter Tight +
Instrument Serif + JetBrains Mono, rounded panels. CSS, Altair theme, and small HTML components."""
import html

import altair as alt
import streamlit as st

SITE_URL = "https://7wikgupta.github.io/Oz/"
REPO_URL = "https://github.com/7wikgupta/Oz"

BG, BG2, BG3 = "#06100C", "#0A1712", "#0F1F18"
LINE, LINE2 = "rgba(226,240,232,.09)", "rgba(226,240,232,.16)"
INK, INK2, MUTED, DIM = "#F1EFE7", "#C9CFC8", "#8C9D94", "#5C6E65"
EM, EM2 = "#34E39A", "#20B678"
AMBER, RED = "#F2B84B", "#FF6B5B"
# names the app imports: BLUE = accent, GRAY = neutral series, GREEN = ok
BLUE, GRAY, GREEN = EM, "#4A5C53", EM
PANEL = BG2

LOGO = (f'<svg viewBox="0 0 32 32" width="22" height="22" aria-hidden="true"><circle cx="16" cy="16" r="11" fill="none" '
        f'stroke="{EM}" stroke-width="3"/><circle cx="16" cy="16" r="3.4" fill="{EM}"/></svg>')

CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter+Tight:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&family=Instrument+Serif:ital@0;1&display=swap');
html, body, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {{ background:{BG} !important; color:{INK}; }}
[data-testid="stAppViewContainer"] {{
  background-image: radial-gradient(ellipse 60% 40% at 85% -5%, rgba(52,227,154,.12), transparent 70%),
    linear-gradient({LINE} 1px, transparent 1px), linear-gradient(90deg, {LINE} 1px, transparent 1px) !important;
  background-size: auto, 64px 64px, 64px 64px !important; background-attachment: fixed; }}
[data-testid="stHeader"] {{ background:transparent !important; }}
.block-container {{ padding-top: 1.2rem; max-width: 1320px; }}
html, body, p, li, label, input, textarea, button, [data-testid="stMarkdownContainer"], [data-testid="stCaptionContainer"],
.stTabs button, [data-baseweb="select"] {{ font-family:'Inter Tight', system-ui, sans-serif !important; }}
code, .mono, [data-testid="stMetricValue"], pre {{ font-family:'JetBrains Mono', monospace !important; }}
h1,h2,h3,h4,h5 {{ color:{INK} !important; letter-spacing:-.02em; font-family:'Inter Tight', sans-serif !important; }}
[data-testid="stMarkdownContainer"] p, [data-testid="stMarkdownContainer"] li {{ color:{INK2}; }}
[data-testid="stMarkdownContainer"] strong {{ color:{INK}; }}
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] p {{ color:{MUTED} !important; }}
::selection {{ background:{EM}; color:{BG}; }}

/* sidebar */
[data-testid="stSidebar"] {{ background:{BG2} !important; border-right:1px solid {LINE}; }}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {{ color:{MUTED}; }}

/* tabs as pills (Streamlit >=1.5x uses react-aria: [role=tablist] / [data-testid=stTab]) */
[role="tablist"] {{ gap:.4rem; border-bottom:none !important; flex-wrap:wrap; box-shadow:none !important; }}
[data-testid="stTab"], .stTabs [data-baseweb="tab"] {{ font-size:.86rem; font-weight:500; padding:.45rem 1rem !important;
  color:{MUTED}; background:rgba(255,255,255,.03) !important; border:1px solid {LINE}; border-radius:999px; height:auto;
  margin:0 !important; transition:all .2s; }}
[data-testid="stTab"] p {{ color:{MUTED}; font-size:.86rem; }}
[data-testid="stTab"]:hover {{ border-color:{LINE2}; }} [data-testid="stTab"]:hover p {{ color:{INK}; }}
[data-testid="stTab"][aria-selected="true"], .stTabs [aria-selected="true"] {{ background:{EM} !important; border-color:{EM};
  box-shadow:0 6px 24px -8px rgba(52,227,154,.6); }}
[data-testid="stTab"][aria-selected="true"] p, .stTabs [aria-selected="true"] p {{ color:#04120B !important; font-weight:600; }}
.react-aria-SelectionIndicator, .stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"] {{ display:none !important; }}
[role="tabpanel"] {{ padding-top:1.2rem; }}

/* native widgets */
[data-testid="stExpander"] details {{ background:{BG2}; border:1px solid {LINE} !important; border-radius:14px; }}
[data-testid="stExpander"] summary:hover {{ color:{EM}; }}
[data-testid="stAlert"] {{ border-radius:14px; }}
[data-testid="stDataFrame"] {{ border:1px solid {LINE}; border-radius:14px; overflow:hidden; }}
[data-testid="stMetric"] {{ background:{BG2}; border:1px solid {LINE}; border-radius:14px; padding:.9rem 1rem; }}
[data-testid="stForm"] {{ background:{BG2}; border:1px solid {LINE}; border-radius:16px; }}
.stButton button, [data-testid="stFormSubmitButton"] button {{ border-radius:999px; font-weight:600; }}
hr {{ border-color:{LINE} !important; }}

/* top bar */
.oz-top {{ display:flex; align-items:center; justify-content:space-between; gap:1rem; padding:.3rem 0 1rem;
  border-bottom:1px solid {LINE}; margin-bottom:1.6rem; flex-wrap:wrap; }}
.oz-brand {{ display:flex; align-items:center; gap:.55rem; font-weight:700; font-size:1.25rem; letter-spacing:-.03em; color:{INK}; }}
.oz-brand .tag {{ font-family:'JetBrains Mono',monospace; font-size:.66rem; font-weight:500; letter-spacing:.08em;
  text-transform:uppercase; color:{EM}; padding:.2rem .55rem; border-radius:999px; background:rgba(52,227,154,.08);
  border:1px solid rgba(52,227,154,.25); }}
.oz-meta {{ font-family:'JetBrains Mono',monospace; font-size:.68rem; color:{DIM}; }}
.oz-nav {{ display:flex; gap:.5rem; align-items:center; }}
.oz-link {{ font-size:.85rem; color:{INK2} !important; text-decoration:none !important; padding:.4rem .85rem;
  border-radius:999px; border:1px solid {LINE2}; background:rgba(255,255,255,.03); }}
.oz-link:hover {{ color:{INK} !important; background:rgba(255,255,255,.07); }}

/* type */
.oz-eyebrow {{ font-family:'JetBrains Mono',monospace; font-size:.72rem; color:{EM}; letter-spacing:.12em;
  text-transform:uppercase; display:flex; align-items:center; gap:.6rem; margin-bottom:.9rem; }}
.oz-eyebrow:before {{ content:""; width:22px; height:1px; background:{EM}; }}
.oz-h1 {{ font-size:clamp(2.3rem,4.4vw,3.7rem); font-weight:700; line-height:1.02; letter-spacing:-.045em; max-width:980px;
  margin:0; color:{INK}; }}
.oz-h1 em, .oz-h2 em {{ font-family:'Instrument Serif',serif !important; font-style:italic; font-weight:400; color:{EM};
  letter-spacing:-.01em; }}
.oz-sub {{ font-size:1.12rem; color:{INK2}; max-width:700px; line-height:1.5; margin:1rem 0 1.3rem; }}
.oz-h2 {{ font-size:clamp(1.6rem,2.6vw,2.2rem); font-weight:700; letter-spacing:-.035em; margin:2.6rem 0 1rem; color:{INK}; }}

/* tiles & panels */
.oz-grid {{ display:grid; gap:.75rem; margin-bottom:1rem; }}
.oz-tile {{ background:{BG2}; padding:1rem 1.1rem; border:1px solid {LINE}; border-radius:16px; }}
.oz-k {{ font-size:.78rem; color:{MUTED}; }}
.oz-v {{ font-size:2rem; font-weight:700; letter-spacing:-.04em; color:{INK}; margin:.1rem 0 .2rem; }}
.oz-s {{ font-size:.76rem; color:{MUTED}; }}
.oz-chip {{ display:inline-block; font-family:'JetBrains Mono',monospace; font-size:.62rem; padding:.14rem .55rem;
  border:1px solid; border-radius:999px; margin-right:.3rem; background:rgba(255,255,255,.02); }}
.oz-rail {{ display:grid; grid-template-columns: repeat(7, 1fr); gap:.6rem; margin:1.4rem 0 1.6rem; }}
.oz-step {{ background:{BG2}; padding:.75rem .85rem; border:1px solid {LINE}; border-radius:14px; }}
.oz-step .n {{ font-family:'JetBrains Mono',monospace; font-size:.68rem; color:{DIM}; display:flex; align-items:center; gap:.4rem; }}
.oz-step .t {{ font-size:.95rem; font-weight:600; margin-top:.25rem; color:{INK}; }}
.oz-step .d {{ font-size:.72rem; color:{MUTED}; }}
.oz-step .bar {{ width:8px; height:8px; border-radius:50%; display:inline-block; }}
.oz-panel {{ border:1px solid {LINE}; background:{BG2}; padding:1.1rem 1.25rem; margin-bottom:1rem; border-radius:16px; }}
.oz-panel h4 {{ font-family:'JetBrains Mono',monospace !important; font-size:.66rem; letter-spacing:.1em; text-transform:uppercase;
  color:{MUTED} !important; margin:0 0 .6rem 0; font-weight:500; padding:0; }}
.oz-verdict {{ font-size:1.45rem; line-height:1.3; letter-spacing:-.025em; font-weight:650; color:{INK}; }}
.oz-verdict b {{ font-family:'Instrument Serif', serif !important; font-style:italic; font-weight:400; color:{EM}; font-size:1.15em; }}
.oz-log {{ font-family:'JetBrains Mono',monospace; font-size:.64rem; line-height:1.65; color:{MUTED}; max-height:300px; overflow:auto; }}
.oz-log .st {{ color:{INK2}; display:inline-block; width:58px; }}
.oz-log .ok {{ color:{EM}; }} .oz-log .er {{ color:{RED}; }}
.oz-gauge {{ height:6px; background:rgba(255,255,255,.06); margin-top:.6rem; border-radius:999px; overflow:hidden; }}
.oz-gauge div {{ height:6px; border-radius:999px; background:linear-gradient(90deg,{EM2},{EM}); }}

/* hero + brief */
.oz-hero {{ padding:1.4rem 0 .6rem; }}
.oz-btn {{ display:inline-flex; align-items:center; gap:.5rem; padding:.7rem 1.2rem; border-radius:999px; font-weight:600;
  text-decoration:none !important; margin-right:.6rem; font-size:.95rem; }}
.oz-btn.em {{ background:{EM}; color:#04120B !important; box-shadow:0 8px 30px -8px rgba(52,227,154,.55); }}
.oz-btn.ghost {{ color:{INK} !important; background:rgba(255,255,255,.04); border:1px solid {LINE2}; }}
.oz-brief {{ border:1px solid {LINE2}; border-radius:22px; background:linear-gradient(180deg,{BG2},{BG}); padding:1.6rem 1.8rem;
  box-shadow:0 30px 80px -40px rgba(0,0,0,.9), 0 0 60px -30px rgba(52,227,154,.35); }}
.oz-brief .row {{ display:grid; grid-template-columns:repeat(3,1fr); gap:1.4rem; margin-top:1.2rem; }}
.oz-brief .big {{ font-size:2.6rem; font-weight:700; letter-spacing:-.05em; line-height:1.05; color:{INK}; }}
.oz-brief .big.red {{ color:{RED}; }}
.oz-brief .lever {{ font-size:.98rem; line-height:1.45; margin-top:.4rem; color:{INK2}; }}
.oz-brief .lever b {{ color:{INK}; }}
.oz-check {{ display:flex; gap:.7rem; padding:.5rem 0; border-top:1px solid {LINE}; align-items:baseline; }}
.oz-check .i {{ width:1.2rem; height:1.2rem; border-radius:50%; display:inline-grid; place-items:center; font-size:.68rem;
  font-weight:700; flex:none; }}
.oz-check .n {{ font-weight:600; min-width:270px; color:{INK}; font-size:.92rem; }}
.oz-banner {{ background:rgba(255,107,91,.08); border:1px solid rgba(255,107,91,.35); color:{RED}; border-radius:12px;
  padding:.7rem 1rem; margin:1.1rem 0 0; font-size:.9rem; }}
@media (max-width: 900px) {{
  .oz-rail {{ grid-template-columns: repeat(2, 1fr); }} .oz-brief .row {{ grid-template-columns:1fr; }}
  .oz-check {{ flex-wrap:wrap; }} .oz-check .n {{ min-width:0; }}
}}
</style>
"""


def inject():
    st.markdown(CSS, unsafe_allow_html=True)

    def theme():
        return {"config": {
            "background": "transparent",
            "view": {"stroke": "transparent"},
            "axis": {"domainColor": LINE2, "gridColor": LINE, "tickColor": LINE2, "labelColor": MUTED, "titleColor": DIM,
                     "labelFont": "Inter Tight", "titleFont": "JetBrains Mono", "labelFontSize": 12, "titleFontSize": 10, "labelLimit": 280,
                     "titleFontWeight": 400},
            "legend": {"labelColor": INK2, "titleColor": MUTED, "labelFont": "Inter Tight", "labelFontSize": 12},
            "text": {"color": INK, "font": "Inter Tight"},
            "title": {"color": INK, "font": "Inter Tight"},
        }}

    alt.themes.register("oz", theme)
    alt.themes.enable("oz")


def chip(text, color):
    return f'<span class="oz-chip" style="color:{color};border-color:{color}66">{html.escape(text)}</span>'


LIVE = lambda: chip("live probe", EM)  # noqa: E731
LAB = lambda: chip("lab estimate", AMBER)  # noqa: E731


def topbar(model, spent, cap, n_calls):
    st.markdown(f"""<div class="oz-top">
<div class="oz-brand">{LOGO} oz <span class="tag">live study</span></div>
<div class="oz-meta">running shoes · India · {html.escape(model)} + Google Search · {n_calls} calls · ${spent:.2f} of ${cap:.0f} cap · read-only</div>
<div class="oz-nav"><a class="oz-link" href="{SITE_URL}" target="_blank">What is Oz?</a>
<a class="oz-link" href="{REPO_URL}" target="_blank">Code</a></div>
</div>""", unsafe_allow_html=True)


def tiles(rows, cols=None):
    cells = "".join(f'<div class="oz-tile"><div class="oz-k">{html.escape(k)}</div><div class="oz-v">{v}</div>'
                    f'<div class="oz-s">{s}</div></div>' for k, v, s in rows)
    st.markdown(f'<div class="oz-grid" style="grid-template-columns:repeat(auto-fit,minmax(150px,1fr))">{cells}</div>',
                unsafe_allow_html=True)


def rail(steps):
    """steps: list of (name, detail, state) where state in ok|warn|fail|idle."""
    col = {"ok": EM, "warn": AMBER, "fail": RED, "idle": DIM}
    cells = "".join(
        f'<div class="oz-step"><div class="n"><span class="bar" style="background:{col[s]};box-shadow:0 0 8px {col[s]}88">'
        f'</span>0{i+1}</div><div class="t">{html.escape(n.title())}</div><div class="d">{d}</div></div>'
        for i, (n, d, s) in enumerate(steps))
    st.markdown(f'<div class="oz-rail">{cells}</div>', unsafe_allow_html=True)


def panel(title, body_html):
    st.markdown(f'<div class="oz-panel"><h4>{html.escape(title)}</h4>{body_html}</div>', unsafe_allow_html=True)


def log(recs, n=40):
    lines = []
    for r in reversed(recs[-n:]):
        ok = '<span class="er">ERR</span>' if r.get("error") else '<span class="ok">OK </span>'
        tag = r.get("meta", {}).get("qid") or r.get("meta", {}).get("bqid") or r.get("meta", {}).get("variant") or ""
        lines.append(f'{html.escape((r.get("ts") or "")[11:19])} {ok} <span class="st">{html.escape(r.get("stage", ""))}</span>'
                     f'{html.escape(str(tag))[:22]:<22} run={r.get("run", 0)} ${r.get("cost_usd") or 0:.4f} '
                     f'{"· replay-safe key " + r.get("key", "")[:8]}')
    return '<div class="oz-log">' + "<br>".join(lines) + "</div>"


def gauge(frac, color=EM):
    return f'<div class="oz-gauge"><div style="width:{min(frac, 1) * 100:.0f}%"></div></div>'


def landing():
    """Compact header: the marketing site (docs/) is the front door; this is the evidence room."""
    st.markdown(f"""<div class="oz-hero">
<div class="oz-eyebrow">The live study</div>
<h1 class="oz-h1">Every answer, source and test. <em>Behind the curtain.</em></h1>
<div class="oz-sub">This is the full evidence behind Oz's running-shoe study: the real AI answers, what Oz extracted and
checked, the lab experiments, and every check that passed or failed. Read-only: nothing here spends money.</div>
<a class="oz-btn em" href="#oz-brief">See the brief ↓</a>
<a class="oz-btn ghost" href="{SITE_URL}" target="_blank">What is Oz? →</a>
</div>""", unsafe_allow_html=True)


def brief(target, rival, short_share, pick_rate, rival_pick_rate, lever_html, gate):
    col = EM if gate["decision_grade"] else AMBER
    checks = "".join(
        f'<div class="oz-check"><span class="i" style="color:{EM if ok else RED};'
        f'background:{"rgba(52,227,154,.14)" if ok else "rgba(255,107,91,.12)"}">{"✓" if ok else "✕"}</span>'
        f'<span class="n">{html.escape(name)}</span><span class="oz-s" style="font-size:.84rem">{html.escape(detail)}</span></div>'
        for name, ok, detail in gate["checks"])
    banner = ""
    if gate["bias_failed"]:
        banner = ('<div class="oz-banner"><b>Bias gate failed.</b> Shortlists shift when only the shopper persona changes '
                  '(see checks below). Treat this brief as a lead, not a decision, until the gap is inside the noise floor.</div>')
    st.markdown(f"""<div class="oz-h2" id="oz-brief">Case study: <em>running shoes, India.</em></div>
<div class="oz-brief">
<div style="display:flex;justify-content:space-between;align-items:center;gap:1rem;flex-wrap:wrap"><div class="oz-eyebrow" style="margin:0">Decision brief · what a customer receives</div>
<span class="oz-chip" style="color:{col};border-color:{col};font-size:.7rem">{html.escape(gate["grade"])}</span></div>
<div class="oz-verdict" style="margin-top:.7rem">{html.escape(target)} makes the AI's shortlist, but <b>{html.escape(rival)}</b> gets the pick.</div>
<div class="row">
<div><div class="oz-k">{html.escape(target)} shortlisted in</div><div class="big">{short_share:.0%}</div><div class="oz-s">of AI answers {LIVE()}</div></div>
<div><div class="oz-k">…but picked #1 when shortlisted</div><div class="big red">{pick_rate:.0%}</div><div class="oz-s">vs {html.escape(rival)} at {rival_pick_rate:.0%} {LIVE()}</div></div>
<div><div class="oz-k">What flips it</div><div class="lever">{lever_html}</div><div class="oz-s" style="margin-top:.3rem">{LAB()}</div></div>
</div>{banner}
<div style="margin-top:1.3rem"><div class="oz-k" style="margin-bottom:.3rem">Gates this brief must pass</div>{checks}</div>
</div>
<div class="oz-h2">Explore <em>the evidence.</em></div>""", unsafe_allow_html=True)
