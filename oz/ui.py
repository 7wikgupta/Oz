"""Dark ops-console skin for the Streamlit app: CSS, Altair theme, and small HTML components."""
import html

import altair as alt
import streamlit as st

BG, PANEL, LINE, INK, MUTED = "#0b0e12", "#11161c", "#1f2731", "#d7dde4", "#7d8a99"
BLUE, GRAY, AMBER, RED, GREEN = "#3987e5", "#5d6772", "#e0a03a", "#e5534b", "#3fb27f"

CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600&family=Inter:wght@400;500;600;700&display=swap');
html, body, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {{ background:{BG} !important; color:{INK}; }}
[data-testid="stAppViewContainer"] {{
  background-image: linear-gradient({LINE}55 1px, transparent 1px), linear-gradient(90deg, {LINE}55 1px, transparent 1px);
  background-size: 32px 32px; }}
.block-container {{ padding-top: 1.2rem; max-width: 1500px; }}
* {{ font-family: 'Inter', sans-serif; }}
code, .mono, [data-testid="stMetricValue"], .stDataFrame, pre {{ font-family: 'IBM Plex Mono', monospace !important; }}
h1,h2,h3,h4 {{ letter-spacing: .02em; color:{INK}; }}
[data-testid="stSidebar"] {{ background:{PANEL}; border-right:1px solid {LINE}; }}
.stTabs [data-baseweb="tab-list"] {{ gap:0; border-bottom:1px solid {LINE}; }}
.stTabs [data-baseweb="tab"] {{ font-family:'IBM Plex Mono',monospace; text-transform:uppercase; font-size:.72rem;
  letter-spacing:.12em; padding:.55rem 1rem; color:{MUTED}; border-right:1px solid {LINE}; background:{PANEL}; }}
.stTabs [aria-selected="true"] {{ color:{INK} !important; background:#16202b; box-shadow: inset 0 -2px 0 {BLUE}; }}
[data-testid="stExpander"] {{ background:{PANEL}; border:1px solid {LINE}; border-radius:2px; }}
[data-testid="stAlert"] {{ border-radius:2px; }}
.oz-top {{ display:flex; align-items:center; justify-content:space-between; border:1px solid {LINE}; background:{PANEL};
  padding:.6rem 1rem; margin-bottom:.8rem; }}
.oz-brand {{ font-family:'IBM Plex Mono',monospace; font-weight:600; letter-spacing:.3em; font-size:1.05rem; }}
.oz-brand b {{ color:{BLUE}; }}
.oz-meta {{ font-family:'IBM Plex Mono',monospace; font-size:.7rem; color:{MUTED}; letter-spacing:.08em; text-transform:uppercase; }}
.oz-q {{ font-size:1.55rem; font-weight:600; line-height:1.25; margin:.2rem 0 .9rem 0; }}
.oz-q span {{ color:{BLUE}; }}
.oz-grid {{ display:grid; gap:1px; background:{LINE}; border:1px solid {LINE}; margin-bottom:.9rem; }}
.oz-tile {{ background:{PANEL}; padding:.75rem .9rem; }}
.oz-k {{ font-family:'IBM Plex Mono',monospace; font-size:.64rem; color:{MUTED}; letter-spacing:.14em; text-transform:uppercase; }}
.oz-v {{ font-family:'IBM Plex Mono',monospace; font-size:1.7rem; font-weight:500; color:{INK}; margin-top:.15rem; }}
.oz-s {{ font-size:.72rem; color:{MUTED}; margin-top:.1rem; }}
.oz-chip {{ display:inline-block; font-family:'IBM Plex Mono',monospace; font-size:.62rem; letter-spacing:.1em;
  text-transform:uppercase; padding:.1rem .4rem; border:1px solid; border-radius:2px; margin-right:.3rem; }}
.oz-rail {{ display:grid; grid-template-columns: repeat(7, 1fr); gap:1px; background:{LINE}; border:1px solid {LINE}; margin-bottom:.9rem; }}
.oz-step {{ background:{PANEL}; padding:.55rem .7rem; position:relative; }}
.oz-step .n {{ font-family:'IBM Plex Mono',monospace; font-size:.6rem; color:{MUTED}; letter-spacing:.14em; }}
.oz-step .t {{ font-family:'IBM Plex Mono',monospace; font-size:.8rem; font-weight:600; letter-spacing:.1em; }}
.oz-step .d {{ font-size:.68rem; color:{MUTED}; }}
.oz-step .bar {{ position:absolute; left:0; top:0; bottom:0; width:3px; }}
.oz-panel {{ border:1px solid {LINE}; background:{PANEL}; padding:.8rem 1rem; margin-bottom:.9rem; }}
.oz-panel h4 {{ font-family:'IBM Plex Mono',monospace; font-size:.68rem; letter-spacing:.16em; text-transform:uppercase;
  color:{MUTED}; margin:0 0 .5rem 0; font-weight:500; }}
.oz-verdict {{ font-size:1.05rem; line-height:1.5; }}
.oz-verdict b {{ color:{BLUE}; }}
.oz-log {{ font-family:'IBM Plex Mono',monospace; font-size:.68rem; line-height:1.55; color:{MUTED}; max-height:300px; overflow:auto; }}
.oz-log .st {{ color:{INK}; display:inline-block; width:62px; }}
.oz-log .ok {{ color:{GREEN}; }} .oz-log .er {{ color:{RED}; }}
.oz-gauge {{ height:6px; background:{LINE}; margin-top:.4rem; }}
.oz-gauge div {{ height:6px; }}
</style>
"""


def inject():
    st.markdown(CSS, unsafe_allow_html=True)

    def theme():
        return {"config": {
            "background": "transparent",
            "view": {"stroke": "transparent"},
            "axis": {"domainColor": LINE, "gridColor": LINE, "tickColor": LINE, "labelColor": MUTED, "titleColor": MUTED,
                     "labelFont": "IBM Plex Mono", "titleFont": "IBM Plex Mono", "labelFontSize": 11, "titleFontSize": 10,
                     "titleFontWeight": 400},
            "legend": {"labelColor": MUTED, "titleColor": MUTED, "labelFont": "IBM Plex Mono"},
            "text": {"color": INK, "font": "IBM Plex Mono"},
        }}

    alt.themes.register("oz", theme)
    alt.themes.enable("oz")


def chip(text, color):
    return f'<span class="oz-chip" style="color:{color};border-color:{color}66">{html.escape(text)}</span>'


LIVE = lambda: chip("live probe", GREEN)  # noqa: E731
LAB = lambda: chip("lab estimate", AMBER)  # noqa: E731


def topbar(model, spent, cap, n_calls):
    st.markdown(f"""<div class="oz-top"><div class="oz-brand">◆ <b>OZ</b> / SHORTLIST·INTELLIGENCE</div>
<div class="oz-meta">market IN · category running shoes · ccy INR · model {html.escape(model)} · calls {n_calls} ·
spend ${spent:.2f}/{cap:.0f} · read-only console · roadtoycmu</div></div>""", unsafe_allow_html=True)


def tiles(rows, cols=None):
    cols = cols or len(rows)
    cells = "".join(f'<div class="oz-tile"><div class="oz-k">{html.escape(k)}</div><div class="oz-v">{v}</div>'
                    f'<div class="oz-s">{s}</div></div>' for k, v, s in rows)
    st.markdown(f'<div class="oz-grid" style="grid-template-columns:repeat({cols},1fr)">{cells}</div>',
                unsafe_allow_html=True)


def rail(steps):
    """steps: list of (name, detail, state) where state in ok|warn|fail|idle."""
    col = {"ok": GREEN, "warn": AMBER, "fail": RED, "idle": GRAY}
    cells = "".join(
        f'<div class="oz-step"><div class="bar" style="background:{col[s]}"></div><div class="n">0{i+1}</div>'
        f'<div class="t" style="color:{col[s] if s != "idle" else MUTED}">{html.escape(n)}</div><div class="d">{d}</div></div>'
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


def gauge(frac, color=BLUE):
    return f'<div class="oz-gauge"><div style="width:{min(frac, 1) * 100:.0f}%;background:{color}"></div></div>'
