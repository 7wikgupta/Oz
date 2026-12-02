"""Dark ops-console skin for the Streamlit app: CSS, Altair theme, and small HTML components."""
import html

import altair as alt
import streamlit as st

BG, PANEL, LINE, INK, MUTED = "#faf7f2", "#ffffff", "#e8e0d6", "#2e231b", "#645950"
BLUE, GRAY, AMBER, RED, GREEN = "#c8553d", "#a89a8a", "#b7791f", "#b42318", "#2f7d4f"  # BLUE = terracotta accent

CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter+Tight:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&family=Instrument+Serif:ital@0;1&display=swap');
html, body, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {{ background:{BG} !important; color:{INK}; }}
[data-testid="stAppViewContainer"] {{ background-image: radial-gradient({LINE} 1px, transparent 1px); background-size: 22px 22px; }}
.block-container {{ padding-top: 1.4rem; max-width: 1400px; }}
* {{ font-family: 'Inter Tight', 'Inter', sans-serif; }}
code, .mono, [data-testid="stMetricValue"], pre {{ font-family: 'JetBrains Mono', monospace !important; }}
h1,h2,h3,h4 {{ color:{INK}; letter-spacing:-.01em; }}
[data-testid="stSidebar"] {{ background:#f4efe7; border-right:1px solid {LINE}; }}
.stTabs [data-baseweb="tab-list"] {{ gap:.35rem; border-bottom:none; flex-wrap:wrap; }}
.stTabs [data-baseweb="tab"] {{ font-size:.85rem; font-weight:500; padding:.4rem .9rem; color:{MUTED};
  background:{PANEL}; border:1px solid {LINE}; border-radius:999px; }}
.stTabs [aria-selected="true"] {{ color:#fff !important; background:{INK} !important; border-color:{INK}; }}
.stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"] {{ display:none; }}
[data-testid="stExpander"] {{ background:{PANEL}; border:1px solid {LINE}; border-radius:12px; }}
[data-testid="stAlert"] {{ border-radius:12px; }}
[data-testid="stDataFrame"] {{ border:1px solid {LINE}; border-radius:12px; overflow:hidden; }}
.oz-top {{ display:flex; align-items:center; justify-content:space-between; padding:.2rem 0 .8rem; border-bottom:1px solid {LINE}; margin-bottom:1.2rem; }}
.oz-brand {{ font-weight:700; font-size:1.15rem; letter-spacing:-.01em; }}
.oz-brand b {{ color:{BLUE}; }}
.oz-meta {{ font-family:'JetBrains Mono',monospace; font-size:.68rem; color:{MUTED}; }}
.oz-q {{ font-size:2.4rem; font-weight:600; line-height:1.12; letter-spacing:-.025em; margin:.3rem 0 1.3rem 0; max-width:1050px; }}
.oz-q span {{ font-family:'Instrument Serif', serif !important; font-style:italic; font-weight:400; color:{BLUE}; }}
.oz-grid {{ display:grid; gap:.75rem; margin-bottom:1rem; }}
.oz-tile {{ background:{PANEL}; padding:1rem 1.1rem; border:1px solid {LINE}; border-radius:12px; box-shadow:0 1px 2px rgba(46,35,27,.05); }}
.oz-k {{ font-size:.78rem; color:{MUTED}; }}
.oz-v {{ font-family:'Inter Tight',sans-serif; font-size:2rem; font-weight:600; letter-spacing:-.03em; color:{INK}; margin:.1rem 0 .15rem; }}
.oz-s {{ font-size:.76rem; color:{MUTED}; }}
.oz-chip {{ display:inline-block; font-family:'JetBrains Mono',monospace; font-size:.62rem; padding:.12rem .5rem;
  border:1px solid; border-radius:999px; margin-right:.3rem; background:#fff; }}
.oz-rail {{ display:grid; grid-template-columns: repeat(7, 1fr); gap:.6rem; margin-bottom:1.2rem; }}
.oz-step {{ background:{PANEL}; padding:.7rem .8rem; border:1px solid {LINE}; border-radius:12px; }}
.oz-step .n {{ font-family:'JetBrains Mono',monospace; font-size:.68rem; color:{MUTED}; display:flex; align-items:center; gap:.4rem; }}
.oz-step .t {{ font-size:.92rem; font-weight:600; margin-top:.2rem; }}
.oz-step .d {{ font-size:.72rem; color:{MUTED}; }}
.oz-step .bar {{ width:8px; height:8px; border-radius:50%; display:inline-block; }}
.oz-panel {{ border:1px solid {LINE}; background:{PANEL}; padding:1.1rem 1.25rem; margin-bottom:1rem; border-radius:12px;
  box-shadow:0 1px 2px rgba(46,35,27,.05); }}
.oz-panel h4 {{ font-family:'JetBrains Mono',monospace; font-size:.68rem; letter-spacing:.08em; text-transform:uppercase;
  color:{MUTED}; margin:0 0 .6rem 0; font-weight:500; padding:0; }}
.oz-verdict {{ font-size:1.5rem; line-height:1.3; letter-spacing:-.02em; font-weight:600; }}
.oz-verdict b {{ font-family:'Instrument Serif', serif !important; font-style:italic; font-weight:400; color:{BLUE}; font-size:1.15em; }}
.oz-log {{ font-family:'JetBrains Mono',monospace; font-size:.66rem; line-height:1.6; color:{MUTED}; max-height:300px; overflow:auto; }}
.oz-log .st {{ color:{INK}; display:inline-block; width:58px; }}
.oz-log .ok {{ color:{GREEN}; }} .oz-log .er {{ color:{RED}; }}
.oz-gauge {{ height:6px; background:{LINE}; margin-top:.5rem; border-radius:999px; overflow:hidden; }}
.oz-gauge div {{ height:6px; border-radius:999px; }}
</style>
"""


def inject():
    st.markdown(CSS, unsafe_allow_html=True)

    def theme():
        return {"config": {
            "background": "transparent",
            "view": {"stroke": "transparent"},
            "axis": {"domainColor": LINE, "gridColor": LINE, "tickColor": LINE, "labelColor": MUTED, "titleColor": MUTED,
                     "labelFont": "Inter Tight", "titleFont": "Inter Tight", "labelFontSize": 11, "titleFontSize": 10,
                     "titleFontWeight": 400},
            "legend": {"labelColor": MUTED, "titleColor": MUTED, "labelFont": "Inter Tight"},
            "text": {"color": INK, "font": "Inter Tight"},
        }}

    alt.themes.register("oz", theme)
    alt.themes.enable("oz")


def chip(text, color):
    return f'<span class="oz-chip" style="color:{color};border-color:{color}66">{html.escape(text)}</span>'


LIVE = lambda: chip("live probe", GREEN)  # noqa: E731
LAB = lambda: chip("lab estimate", AMBER)  # noqa: E731


def topbar(model, spent, cap, n_calls):
    st.markdown(f"""<div class="oz-top"><div class="oz-brand"><b>●</b> Oz <span class=\"oz-meta\">by Peeko</span></div>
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
        f'<div class="oz-step"><div class="n"><span class="bar" style="background:{col[s]}"></span>0{i+1}</div>'
        f'<div class="t">{html.escape(n.title())}</div><div class="d">{d}</div></div>'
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
