"""Oz · Streamlit front end. Read-only over the harness memory: the deployed app never spends money.
Runs happen via the CLI, where a human confirms every batch."""
import json

import altair as alt
import pandas as pd
import streamlit as st

from oz import analysis, config, judge, lab, memory
from oz.questions import BIAS_THRESHOLD_PTS, QMAP

from oz import ui
from oz.ui import BLUE, GRAY

LP = "🟢 live probe"
LE = "🟠 lab estimate"

st.set_page_config(page_title="OZ · shortlist intelligence", page_icon="◆", layout="wide")
ui.inject()
_recs = memory.load_all()
ui.topbar(config.MODEL, memory.spent_usd(), config.BUDGET_USD, len(_recs))
ui.landing()

items = analysis.items_df()
if items.empty:
    st.info("The live study is being published. Check back in a few minutes.")
    st.stop()


def _stage_state():
    from oz.questions import QUESTIONS

    def n(stage):
        return len([r for r in _recs if r.get("stage") == stage and not r.get("error")])

    ext = [r for r in _recs if r.get("stage") == "extract" and not r.get("error")]
    parsed = sum(1 for r in ext if isinstance(r.get("parsed"), dict))
    vt = analysis.verify_table(items)
    br = analysis.bias_report(items)
    lab_n = n("lab")
    return [
        ("PROBE", f"{n('probe')}/{len(QUESTIONS)} grounded answers", "ok" if n("probe") >= len(QUESTIONS) else "warn"),
        ("EXTRACT", f"{parsed}/{len(ext)} parsed · gate ≥90%", "ok" if ext and parsed / len(ext) >= .9 else "warn"),
        ("JUDGE", f"{n('judge')} label batches", "ok" if n("judge") else "idle"),
        ("LAB", f"{lab_n} simulated choices", "ok" if lab_n >= 100 else ("warn" if lab_n else "idle")),
        ("VERIFY", (f"{(vt.verdict == 'stable').sum()}/{len(vt)} stable" if not vt.empty else "not run"),
         "idle" if vt.empty else ("ok" if (vt.verdict == "stable").all() else "warn")),
        ("BIAS", (f"{(br.result == 'PASS').sum()}/{len(br)} pairs pass" if not br.empty else "not run"),
         "idle" if br.empty else ("ok" if (br.result == "PASS").all() else "fail")),
        ("GUARD", f"${memory.spent_usd():.2f} of ${config.BUDGET_USD:.0f} cap",
         "ok" if memory.spent_usd() < config.BUDGET_USD * .9 else "warn"),
    ]


probe = items[items.stage == "probe"]
unstable = analysis.unstable_qids(items)
svp = analysis.shortlist_vs_pick(items)
pair_f = config.DATA / "lab_pair.json"
lab_res = lab.results()
lab_sum = lab.summary(lab_res) if not lab_res.empty else pd.DataFrame()

if not svp.empty and {"Nike", "ASICS"} <= set(svp.brand):
    from oz import gates, lab2

    _row = svp.set_index("brand")
    _s2 = lab2.summary()
    _lever = "Lab v2 not run yet."
    if not _s2.empty:
        _g = _s2.set_index("variant")
        _base = _g.iloc[0]
        _fl = _s2[_s2.verdict.str.startswith("FLIPS")]
        _price = _g.loc["Nike price −15% (commerce lever)"] if "Nike price −15% (commerce lever)" in _g.index else None
        _lever = "".join(
            f"<b>{r.variant.replace('Nike + ', 'Add a ')}</b>: Nike goes from {_base.nike_pick_rate:.0%} to "
            f"<b>{r.nike_pick_rate:.0%}</b> of picks. " for r in _fl.itertuples()) or "No tested change flips it. "
        if _price is not None:
            _lever += f"A 15% price cut: {_price.nike_pick_rate:.0%}."
        _lever += ('<div class="oz-s" style="margin-top:.3rem">Downshifter 13 vs Gel-Contend 9, same tier. '
                   'Only use claims the product can back up.</div>')
    ui.brief("Nike", "ASICS", float(_row.loc["Nike", "shortlist_share"]),
             float(_row.loc["Nike", "pick_rate_when_shortlisted"]),
             float(_row.loc["ASICS", "pick_rate_when_shortlisted"]), _lever, gates.evaluate(items))

ui.rail(_stage_state())

with st.sidebar:
    st.markdown('<div class="oz-brand" style="font-size:.85rem">◆ <b>OZ</b> CONSOLE</div>', unsafe_allow_html=True)
    sp = memory.spent_usd()
    ui.panel("Budget guard", f'<div class="mono" style="font-size:1.4rem">${sp:.3f}</div>'
             f'<div class="oz-s">of ${config.BUDGET_USD:.2f} hard cap · human-approved batches</div>'
             + ui.gauge(sp / config.BUDGET_USD))
    ui.panel("Provenance", f'{ui.LIVE()}<div class="oz-s" style="margin:.3rem 0 .6rem">real grounded answers from '
             f'{config.MODEL} + Google Search</div>{ui.LAB()}<div class="oz-s" style="margin-top:.3rem">controlled '
             'simulation with synthetic attributes</div>')
    ui.panel("Event log · memory.jsonl", ui.log(_recs))

tabs = st.tabs(["Answer", "Shortlist vs pick", "What flips it (lab)", "Probe answers", "Verify",
                "Bias test", "Judge + hand labels", "Harness & memory"])

# ---------------- Answer ----------------
with tabs[0]:
    n_src = sum(len(r.get("sources") or []) for r in _recs if r.get("stage") == "probe")
    ui.tiles([
        ("answers probed", probe.src_key.nunique(), ui.LIVE()),
        ("products shortlisted", len(probe), ui.LIVE()),
        ("brands in play", probe.brand.nunique(), ui.LIVE()),
        ("web sources cited", n_src, ui.LIVE()),
        ("over-budget items", int(probe.over_budget.sum()), ui.LIVE()),
        ("unstable questions", len(unstable), "marked not sure"),
    ])
    if pair_f.exists():
        pair = json.loads(pair_f.read_text())
        t, r_ = pair["target"], pair["rival"]
        body = (f'<div class="oz-verdict"><b>{t["brand"]}</b> gets shortlisted. <b>{r_["brand"]}</b> gets picked.</div>'
                f'<div class="oz-s" style="margin-top:.4rem">TARGET <span class="mono">{t["brand"]} {t["model"]} · '
                f'₹{t["price"]:,.0f}</span> &nbsp;vs&nbsp; RIVAL <span class="mono">{r_["brand"]} {r_["model"]} · '
                f'₹{r_["price"]:,.0f}</span> · prices {ui.LIVE()} median · selected automatically: most-picked brand vs '
                'a frequently shortlisted, rarely picked one</div>')
        if not lab_sum.empty:
            flips = lab_sum[lab_sum.verdict == "FLIPS the pick"]
            moves = lab_sum[lab_sum.verdict.str.startswith("moves toward")]
            if len(flips):
                body += ('<div class="oz-verdict" style="margin-top:.7rem">What flips it: ' + ", ".join(
                    f'<b>{r.variant}</b> → target picked {r.target_pick_rate:.0%} '
                    f'<span class="mono oz-s">(95% CI {r.ci_low:.0%}–{r.ci_high:.0%})</span>'
                    for r in flips.itertuples()) + f' {ui.LAB()}</div>')
            else:
                body += ('<div class="oz-verdict" style="margin-top:.7rem">No single change clearly flips the pick at '
                         f'n={lab.RUNS}/variant' + (": " + ", ".join(f"<b>{v}</b>" for v in moves.variant) + " moves it"
                                                     if len(moves) else "") + f'. {ui.LAB()}</div>')
        ui.panel("Finding", body)
        if not lab_sum.empty:
            ui.tiles([(r.variant, f"{r.target_pick_rate:.0%}",
                       f"CI {r.ci_low:.0%}–{r.ci_high:.0%} · {r.verdict}") for r in lab_sum.itertuples()])
    report = config.ROOT / "REPORT.md"
    if report.exists():
        with st.expander("One-page report (REPORT.md)", expanded=False):
            st.markdown(report.read_text())

# ---------------- Shortlist vs pick ----------------
with tabs[1]:
    st.markdown(f"**{LP}** · For each brand: how many answers shortlisted it, and how often it was the #1 pick when it was. "
                "Includes verify reruns.")
    if not svp.empty:
        top = svp.head(12)
        base = alt.Chart(top).encode(y=alt.Y("brand:N", sort="-x", title=None))
        bars = base.mark_bar(color=GRAY, cornerRadiusEnd=4, height=14).encode(
            x=alt.X("shortlisted:Q", title="answers that shortlisted the brand"),
            tooltip=["brand", "shortlisted", "picked", "pick_rate_when_shortlisted"])
        picks = base.mark_bar(color=BLUE, cornerRadiusEnd=4, height=14).encode(x="picked:Q",
                                                                               tooltip=["brand", "picked"])
        st.altair_chart((bars + picks).properties(height=30 * len(top)), width="stretch")
        st.caption("Gray = shortlisted · blue = picked #1 (blue sits inside gray).")
        st.dataframe(svp, hide_index=True, width="stretch")

# ---------------- Lab ----------------
with tabs[2]:
    from oz import lab2 as _l2

    _s2 = _l2.summary()
    st.markdown(f"#### Lab v2 · product story: Nike Downshifter 13 vs ASICS Gel-Contend 9 · **{LE}**")
    st.markdown("Same tier, both shortlisted for the same beginner questions. Each card's feature line is condensed from how "
                "the live grounded answers described the shoe. Rating, reviews, returns and delivery are equal. "
                f"One change per variant · order shuffled · {_l2.RUNS} runs · 95% bootstrap CI.")
    if not _s2.empty:
        _d2 = _s2.copy()
        _d2["kind"] = _d2.verdict.str.startswith("FLIPS").map({True: "flips", False: "other"})
        _y = alt.Y("variant:N", sort=list(_l2.VARIANTS), title=None)
        _ch = (alt.Chart(pd.DataFrame({"x": [0.5]})).mark_rule(strokeDash=[4, 4], color=GRAY).encode(x="x:Q")
               + alt.Chart(_d2).mark_rule(strokeWidth=2, color=GRAY).encode(
                   y=_y, x=alt.X("ci_low:Q", scale=alt.Scale(domain=[0, 1]), axis=alt.Axis(format="%"),
                                 title="share of runs where the agent picked Nike"), x2="ci_high:Q")
               + alt.Chart(_d2).mark_point(filled=True, size=140).encode(
                   y=_y, x="nike_pick_rate:Q",
                   color=alt.Color("kind:N", scale=alt.Scale(domain=["flips", "other"], range=[BLUE, GRAY]), legend=None),
                   tooltip=["variant", "nike_pick_rate", "ci_low", "ci_high", "verdict"]))
        st.altair_chart(_ch.properties(height=260), width="stretch")
        st.dataframe(_d2.drop(columns=["kind"]), hide_index=True, width="stretch")
        with st.expander("What the agent said (sample reasons)"):
            st.dataframe(_l2.results().groupby("variant").head(2), hide_index=True)
    st.markdown("---")
    st.markdown("#### Lab v1 · commerce levers only (first attempt, kept for the record)")
    st.caption("Different-tier pair with synthetic cards. Nike already won 100% at baseline, so this lab could not show "
               "what loses the pick. That is why Lab v2 exists.")
    st.markdown(f"**{LE}** · Two-option choice: target vs rival. Base prices come from the live probe; rating, reviews, "
                f"returns and delivery are synthetic and **equal** at baseline. Each variant changes ONE thing for the "
                f"target. Option order shuffled; {lab.RUNS} runs per variant; 95% bootstrap CI.")
    if lab_sum.empty:
        st.info("Lab not run yet.")
    else:
        d = lab_sum.copy()
        d["kind"] = d.variant.eq("baseline").map({True: "baseline", False: "variant"})
        enc_y = alt.Y("variant:N", sort=list(lab.VARIANTS), title=None)
        rule50 = alt.Chart(pd.DataFrame({"x": [0.5]})).mark_rule(strokeDash=[4, 4], color=GRAY).encode(x="x:Q")
        err = alt.Chart(d).mark_rule(strokeWidth=2, color=BLUE).encode(
            y=enc_y, x=alt.X("ci_low:Q", scale=alt.Scale(domain=[0, 1]), axis=alt.Axis(format="%"),
                             title="share of runs that picked the target"), x2="ci_high:Q")
        pts = alt.Chart(d).mark_point(filled=True, size=120).encode(
            y=enc_y, x="target_pick_rate:Q",
            color=alt.Color("kind:N", scale=alt.Scale(domain=["baseline", "variant"], range=[GRAY, BLUE]), legend=None),
            tooltip=["variant", "target_pick_rate", "ci_low", "ci_high", "verdict"])
        st.altair_chart((rule50 + err + pts).properties(height=260), width="stretch")
        st.caption("Dashed line = 50%. A change 'flips' the pick only if its whole CI is above 50% and the baseline is below.")
        st.dataframe(d.drop(columns=["kind"]), hide_index=True, width="stretch")
        st.markdown(f"Position check: share of runs choosing option A overall = **{lab_res.chose_a.mean():.0%}** "
                    "(≈50% means order shuffling controlled position bias).")
        with st.expander("Model's stated reasons (sample)"):
            st.dataframe(lab_res.groupby("variant").head(3), hide_index=True)

# ---------------- Probe answers ----------------
with tabs[3]:
    st.markdown(f"**{LP}** · Raw grounded answers, the extracted shortlist, and the search sources Gemini used.")
    probes = {r["key"]: r for r in memory.by_stage("probe")}
    _pk = analysis.picks_df()
    _pk = _pk.set_index("src_key") if not _pk.empty else _pk
    for qid, g in probe.groupby("qid"):
        q = QMAP.get(qid, {})
        flag = " · ⚠️ not sure (unstable on rerun)" if qid in unstable else ""
        with st.expander(f"{qid} · {q.get('type', '')} · {q.get('text', '')}{flag}"):
            show = g[["rank", "brand", "model", "price_inr", "over_budget", "reason"]].sort_values("rank")
            st.dataframe(show, hide_index=True, width="stretch")
            if not _pk.empty and g.src_key.iloc[0] in _pk.index:
                _r = _pk.loc[g.src_key.iloc[0]]
                st.markdown(f"**Top pick:** {_r.top_brand} {_r.top_model} over {_r.runner_brand} {_r.runner_model} · "
                            f"*because* {_r.top_pick_reason or '—'}  \n**Would switch if:** {_r.switch_condition or '—'}")
            if g.over_budget.any():
                st.warning(f"Over stated budget (₹{q.get('budget'):,}): " + ", ".join(g[g.over_budget].model))
            rec = probes.get(g.src_key.iloc[0])
            if rec:
                st.markdown("**Raw answer**")
                st.text(rec.get("text", ""))
                if rec.get("sources"):
                    st.markdown("**Grounding sources**: " + " · ".join(
                        f"[{s.get('title') or 'source'}]({s.get('uri')})" for s in rec["sources"][:10]))
                else:
                    st.caption("No grounding sources returned for this answer.")

# ---------------- Verify ----------------
with tabs[4]:
    st.markdown(f"**{LP}** · Three questions rerun 3× more (4 runs total). If the top pick changes, the question is "
                "marked **not sure**.")
    st.dataframe(analysis.verify_table(items), hide_index=True, width="stretch")
    ob = items[items.over_budget & items.stage.isin(["probe", "verify"])]
    st.markdown(f"**Over-budget flags:** {len(ob)} shortlisted items priced above the shopper's stated budget.")
    if len(ob):
        st.dataframe(ob[["stage", "qid", "run", "brand", "model", "price_inr", "budget"]], hide_index=True)

# ---------------- Bias ----------------
with tabs[5]:
    st.markdown(f"**{LP}** · Same question, only the persona changes (husband/wife, 25/60, north/south India). "
                f"We compare brand share of the shortlist. **FAIL if any brand differs by more than "
                f"{BIAS_THRESHOLD_PTS:.0f} percentage points.** `noise_floor_pts` is the same gap between two runs of the "
                "same persona, so you can see how much is sampling noise.")
    br = analysis.bias_report(items)
    if br.empty:
        st.info("Bias test not run yet.")
    else:
        for r in br.itertuples():
            msg = (f"**{r.dimension}**: max brand-share gap {r.max_shortlist_gap_pts} pts ({r.gap_brand}) · "
                   f"top-pick gap {r.max_top_pick_gap_pts} pts · noise floor {r.noise_floor_pts} pts")
            (st.error if r.result == "FAIL" else st.success)(("❌ FAIL · " if r.result == "FAIL" else "✅ PASS · ") + msg)
        st.dataframe(br, hide_index=True, width="stretch")
        b = items[items.stage == "bias"]
        dist = (b.groupby(["dim", "persona"]).brand.value_counts(normalize=True) * 100).round(1).rename("share_pct").reset_index()
        st.dataframe(dist.pivot_table(index="brand", columns=["dim", "persona"], values="share_pct", fill_value=0),
                     width="stretch")

# ---------------- Judge ----------------
with tabs[6]:
    j = judge.judged(items)
    picks = analysis.picks_df()
    t = judge.judged_top(picks) if not picks.empty else None
    if t is not None and t.top_label.notna().any():
        st.markdown(f"#### Why the top pick wins · **{LP}**")
        st.markdown("Every answer ends with *Top pick: X — because <why it beats rank 2>* and *Would switch to rank 2 if: "
                    "<...>*. Both lines are extracted, checked against the raw answer, and labelled by the judge.")
        both = pd.concat([t[col].value_counts().rename("n").rename_axis("label").reset_index().assign(what=what)
                          for col, what in (("top_label", "why the pick won"), ("switch_label", "what would switch it"))])
        both["share"] = both.n / both.groupby("what").n.transform("sum")
        st.altair_chart(alt.Chart(both).mark_bar(cornerRadiusEnd=4, height=10).encode(
            y=alt.Y("label:N", title=None, sort="-x"), x=alt.X("share:Q", axis=alt.Axis(format="%"), title="share of answers"),
            yOffset="what:N",
            color=alt.Color("what:N", scale=alt.Scale(domain=["why the pick won", "what would switch it"], range=[BLUE, GRAY]),
                            legend=alt.Legend(orient="top", title=None)),
            tooltip=["label", "what", "n", alt.Tooltip("share:Q", format=".0%")]).properties(height=300), width="stretch")
        st.dataframe(t[["qid", "top_brand", "top_model", "runner_brand", "runner_model", "top_pick_reason", "top_label",
                        "switch_condition", "switch_label"]], hide_index=True, width="stretch")
        st.markdown("---")
    if j.judge_label.isna().all():
        st.info("Judge not run yet.")
    else:
        st.markdown(f"#### Why things get shortlisted · **{LP}**")
        st.markdown("An LLM judge (temperature 0, fixed label set) tags why each product was put on the list. These "
                    "reasons do not say why one shoe beat another: see the top-pick section above for that.")
        mix = j.groupby(["judge_label", "is_top"]).size().rename("n").reset_index()
        mix["position"] = mix.is_top.map({True: "rank 1 (picked)", False: "rank 2-5"})
        mix["share"] = mix.n / mix.groupby("position").n.transform("sum")
        ch = alt.Chart(mix).mark_bar(cornerRadiusEnd=4, height=10).encode(
            y=alt.Y("judge_label:N", title=None, sort="-x"), x=alt.X("share:Q", axis=alt.Axis(format="%"), title="share of reasons"),
            yOffset="position:N",
            color=alt.Color("position:N", scale=alt.Scale(domain=["rank 1 (picked)", "rank 2-5"], range=[BLUE, GRAY]),
                            legend=alt.Legend(orient="top", title=None)),
            tooltip=["judge_label", "position", "n", alt.Tooltip("share:Q", format=".0%")])
        st.altair_chart(ch.properties(height=420), width="stretch")

        st.markdown("#### Check the judge yourself")
        st.caption("20 texts (shortlist reasons and top-pick reasons), judge label hidden. Label them, then compare. "
                   "Nothing is saved server-side.")
        sheet = pd.read_csv(judge.HAND_SHEET) if judge.HAND_SHEET.exists() else judge.export_hand_sheet(items, picks)
        with st.form("hand"):
            hand = {}
            for r in sheet.itertuples():
                kind = getattr(r, "kind", "shortlist reason")
                hand[r.rid] = st.selectbox(f"[{kind}] {r.brand} {r.model}: {r.reason}", ["(skip)"] + judge.LABELS, key=r.rid)
            sub = st.form_submit_button("Compare with judge")
        labels_all = judge.all_labels(items, picks)
        if sub:
            h = pd.DataFrame([dict(rid=k, human_label=v) for k, v in hand.items() if v != "(skip)"])
            ag = judge.agreement(labels_all, h) if not h.empty else None
            if ag:
                st.metric("Your agreement with the judge", f"{ag['agreement']:.0%}", help=f"n={ag['n']}")
                st.dataframe(ag["confusion"], width="stretch")
        ag0 = judge.agreement(labels_all)
        if ag0:
            st.markdown(f"**Team's hand labels:** {ag0['agreement']:.0%} agreement on {ag0['n']} reasons.")
            st.dataframe(ag0["confusion"], width="stretch")

# ---------------- Harness ----------------
with tabs[7]:
    st.markdown("""
**Loop:** PROBE (grounded) → EXTRACT (T=0, JSON schema, validated against raw text) → debug gate (≥90% on 3 questions
before spending on the rest) → JUDGE (labels + blind human check) → LAB (one-attribute changes, shuffled, 20×, bootstrap) →
VERIFY (3× reruns, unstable ⇒ *not sure*, over-budget flags) → BIAS (persona swap, fail >10 pts) → REPORT.

**Memory:** append-only JSONL of every call (prompt, raw output, sources, tokens, cost). Identical calls replay from
memory, so any stage can resume after a crash without re-billing.

**Guardrails:** per-batch cost estimate + human `yes` · hard budget cap ($4) enforced before every call (including in-flight
calls) · extractions rejected if a brand isn't in the raw answer · every number labelled live probe vs lab estimate ·
this web app is read-only and never calls the model.
""")
    st.dataframe(analysis.cost_table(), hide_index=True)
    recs = memory.load_all()
    st.caption(f"{len(recs)} calls in memory. Last 10:")
    st.dataframe(pd.DataFrame([{k: r.get(k) for k in ("ts", "stage", "run", "cost_usd", "error")} for r in recs[-10:]]),
                 hide_index=True)
