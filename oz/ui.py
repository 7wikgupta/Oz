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


LANDING_CSS = f"""<style>
.oz-hero {{ padding:2.2rem 0 1.4rem; }}
.oz-eyebrow {{ font-family:'JetBrains Mono',monospace; font-size:.72rem; color:{BLUE}; letter-spacing:.06em;
  text-transform:uppercase; margin-bottom:.8rem; }}
.oz-h1 {{ font-size:3.4rem; font-weight:600; line-height:1.04; letter-spacing:-.035em; max-width:1000px; margin:0; }}
.oz-h1 span {{ font-family:'Instrument Serif',serif !important; font-style:italic; font-weight:400; color:{BLUE}; }}
.oz-sub {{ font-size:1.15rem; color:{MUTED}; max-width:760px; line-height:1.5; margin:1rem 0 1.4rem; }}
.oz-cta {{ display:inline-block; background:{INK}; color:#fff !important; padding:.7rem 1.2rem; border-radius:999px;
  font-weight:500; text-decoration:none; margin-right:.6rem; }}
.oz-cta2 {{ display:inline-block; border:1px solid {LINE}; background:#fff; color:{INK} !important; padding:.7rem 1.2rem;
  border-radius:999px; font-weight:500; text-decoration:none; }}
.oz-h2 {{ font-size:2rem; font-weight:600; letter-spacing:-.025em; margin:2.2rem 0 1rem; }}
.oz-h2 span {{ font-family:'Instrument Serif',serif !important; font-style:italic; font-weight:400; color:{BLUE}; }}
.oz-steps {{ display:grid; grid-template-columns:repeat(4,1fr); gap:.75rem; }}
.oz-steps .oz-tile p {{ font-size:.85rem; color:{MUTED}; margin:.3rem 0 0; line-height:1.45; }}
.oz-steps .oz-tile h5 {{ font-size:1.05rem; margin:.4rem 0 0; padding:0; font-weight:600; }}
.oz-num {{ font-family:'JetBrains Mono',monospace; font-size:.75rem; color:{BLUE}; }}
.oz-brief {{ border:1px solid {LINE}; border-radius:16px; background:#fff; padding:1.5rem 1.7rem; box-shadow:0 8px 30px rgba(46,35,27,.07); }}
.oz-brief .row {{ display:grid; grid-template-columns:repeat(3,1fr); gap:1.2rem; margin-top:1rem; }}
.oz-brief .big {{ font-size:2.3rem; font-weight:600; letter-spacing:-.03em; }}
</style>"""


def landing():
    st.markdown(LANDING_CSS, unsafe_allow_html=True)
    st.markdown(f"""<div class="oz-hero">
<div class="oz-eyebrow">For brand &amp; marketplace growth teams · India</div>
<h1 class="oz-h1">AI shopping agents now pick for your customers. <span>Find out why they pick your rival.</span></h1>
<div class="oz-sub">Oz asks a real AI shopping assistant what to buy, finds where your brand is <b>shortlisted but loses</b>,
then runs controlled tests to show which single change (price, returns, reviews or delivery) would win the pick.
Every number is sourced, re-checked and bias-tested.</div>
<a class="oz-cta" href="#oz-brief">See the running-shoes study ↓</a>
<a class="oz-cta2" href="https://github.com/7wikgupta/Oz" target="_blank">How the harness works</a>
</div>
<div class="oz-h2">From question <span>to a decision you can act on.</span></div>
<div class="oz-steps">
<div class="oz-tile"><div class="oz-num">01 · ASK</div><h5>Probe real AI answers</h5><p>Real shopper questions (budget,
use-case, comparison, gift) go to Gemini with live Google Search. We save every shortlist, reason and source.</p></div>
<div class="oz-tile"><div class="oz-num">02 · READ</div><h5>Shortlist vs pick</h5><p>Answers become structured data,
checked against the raw text. Each answer also says why its top pick beats the runner-up; those reasons are labelled (price, cushioning, durability and so on) and checked by a human.</p></div>
<div class="oz-tile"><div class="oz-num">03 · TEST</div><h5>What flips the pick</h5><p>Your product vs the usual winner.
We change one thing at a time, shuffle the order, run it 20 times and report confidence intervals.</p></div>
<div class="oz-tile"><div class="oz-num">04 · TRUST</div><h5>Verify &amp; guard</h5><p>Reruns flag unstable results as
"not sure", over-budget picks are flagged, persona swaps test for bias, and a human approves every spend.</p></div>
</div>
<div class="oz-h2">The harness, <span>in plain words.</span></div>
<div class="oz-steps">
<div class="oz-tile"><div class="oz-num">TOOLS</div><h5>What it can use</h5><p>Gemini with live Google Search to
answer like a real shopping assistant; a second strict call that turns answers into a table; a judge that tags reasons;
a stats module for confidence intervals.</p></div>
<div class="oz-tile"><div class="oz-num">MEMORY</div><h5>What it remembers</h5><p>Every call (prompt, answer, sources,
cost) goes into one append-only log. Re-running never pays twice, and every number on this page traces back to a call.</p></div>
<div class="oz-tile"><div class="oz-num">LOOP</div><h5>How it checks itself</h5><p>It tests on 3 questions before
spending on the rest, rejects any extracted brand that isn't in the raw answer, reruns questions and marks shaky ones
"not sure", and compares the judge with a human.</p></div>
<div class="oz-tile"><div class="oz-num">GUARDRAILS</div><h5>What stops it</h5><p>A cost estimate and a human "yes"
before every batch, a hard spending cap, a persona-swap bias test that fails out loud, and this page is read-only:
visitors can't make it spend.</p></div>
</div>""", unsafe_allow_html=True)


def brief(target, rival, short_share, pick_rate, rival_pick_rate, lever_html, gate):
    col = GREEN if gate["decision_grade"] else AMBER
    checks = "".join(
        f'<div style="display:flex;gap:.6rem;padding:.35rem 0;border-top:1px solid {LINE}">'
        f'<span style="color:{GREEN if ok else RED};font-weight:700;width:1rem">{"✓" if ok else "✗"}</span>'
        f'<span style="font-weight:500;min-width:270px">{html.escape(name)}</span>'
        f'<span class="oz-s" style="font-size:.82rem">{html.escape(detail)}</span></div>'
        for name, ok, detail in gate["checks"])
    banner = ""
    if gate["bias_failed"]:
        banner = (f'<div style="background:#fdecea;border:1px solid #f5c2bd;color:{RED};border-radius:10px;'
                  f'padding:.6rem .9rem;margin:.9rem 0 0;font-size:.9rem"><b>Bias gate failed.</b> Shortlists shift when '
                  'only the shopper persona changes (see checks below). Treat this brief as a lead, not a decision, '
                  'until the gap is inside the noise floor.</div>')
    st.markdown(f"""<div class="oz-h2" id="oz-brief">Case study: <span>running shoes, India.</span></div>
<div class="oz-brief">
<div style="display:flex;justify-content:space-between;align-items:center"><div class="oz-eyebrow" style="margin:0">Decision brief · what a customer receives</div>
<span class="oz-chip" style="color:{col};border-color:{col};font-size:.7rem">{html.escape(gate["grade"])}</span></div>
<div class="oz-verdict" style="margin-top:.6rem"><b>{html.escape(target)}</b> makes the AI's shortlist, but <b>{html.escape(rival)}</b> gets the pick.</div>
<div class="row">
<div><div class="oz-k">{html.escape(target)} shortlisted in</div><div class="big">{short_share:.0%}</div><div class="oz-s">of AI answers {LIVE()}</div></div>
<div><div class="oz-k">…but picked #1 when shortlisted</div><div class="big">{pick_rate:.0%}</div><div class="oz-s">vs {html.escape(rival)} at {rival_pick_rate:.0%} {LIVE()}</div></div>
<div><div class="oz-k">What flips it</div><div style="font-size:1rem;line-height:1.45;margin-top:.4rem">{lever_html}</div><div class="oz-s">{LAB()}</div></div>
</div>{banner}
<div style="margin-top:1.1rem"><div class="oz-k" style="margin-bottom:.3rem">Gates this brief must pass</div>{checks}</div>
</div>
<div class="oz-h2">Explore <span>the evidence.</span></div>""", unsafe_allow_html=True)
