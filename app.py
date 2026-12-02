"""Oz · Streamlit front end. Read-only over the harness memory: the deployed app never spends money.
Runs happen via the CLI, where a human confirms every batch."""
import json

import altair as alt
import pandas as pd
import streamlit as st

from oz import analysis, config, judge, lab, memory
from oz.questions import BIAS_THRESHOLD_PTS, QMAP

BLUE, GRAY = "#2a78d6", "#8a8984"
LP = "🟢 live probe"
LE = "🧪 lab estimate"

st.set_page_config(page_title="Oz · shortlist vs pick", page_icon="👟", layout="wide")
st.title("Oz 👟 Why does an AI shopping agent shortlist a brand but pick a rival?")
st.caption(f"India · running shoes · INR · `{config.MODEL}` + Google Search · RTY Buildathon #2 · roadtoycmu · "
           f"every number is tagged **{LP}** (from real grounded answers) or **{LE}** (from controlled simulations).")

items = analysis.items_df()
if items.empty:
    st.warning("No live results in memory yet. The harness has not run against the real model in this deployment.")
    st.stop()

probe = items[items.stage == "probe"]
unstable = analysis.unstable_qids(items)
svp = analysis.shortlist_vs_pick(items)
pair_f = config.DATA / "lab_pair.json"
lab_res = lab.results()
lab_sum = lab.summary(lab_res) if not lab_res.empty else pd.DataFrame()

tabs = st.tabs(["Answer", "Shortlist vs pick", "What flips it (lab)", "Probe answers", "Verify",
                "Bias test", "Judge + hand labels", "Harness & memory"])

# ---------------- Answer ----------------
with tabs[0]:
    c1, c2, c3, c4 = st.columns(4)
    c1.metric(f"Answers probed · {LP}", probe.src_key.nunique())
    c2.metric(f"Brands shortlisted · {LP}", probe.brand.nunique())
    c3.metric(f"Over-budget items · {LP}", int(probe.over_budget.sum()))
    c4.metric("Spend (cap $%.0f)" % config.BUDGET_USD, f"${memory.spent_usd():.2f}")
    if pair_f.exists():
        pair = json.loads(pair_f.read_text())
        st.subheader(f"{pair['target']['brand']} gets shortlisted. {pair['rival']['brand']} gets picked.")
        st.write(f"**Target:** {pair['target']['brand']} {pair['target']['model']} · **Rival:** "
                 f"{pair['rival']['brand']} {pair['rival']['model']} (chosen from the live-probe table: the most-picked "
                 f"brand vs a frequently shortlisted, rarely picked one).")
        if not lab_sum.empty:
            flips = lab_sum[lab_sum.verdict == "FLIPS the pick"]
            if len(flips):
                st.success(f"**What flips it ({LE}):** " + ", ".join(
                    f"{r.variant} → target picked {r.target_pick_rate:.0%} (95% CI {r.ci_low:.0%}–{r.ci_high:.0%})"
                    for r in flips.itertuples()))
            else:
                st.info(f"**{LE}:** no single change clearly flipped the pick at n={lab.RUNS} per variant. See the lab tab.")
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
    for qid, g in probe.groupby("qid"):
        q = QMAP.get(qid, {})
        flag = " · ⚠️ not sure (unstable on rerun)" if qid in unstable else ""
        with st.expander(f"{qid} · {q.get('type', '')} · {q.get('text', '')}{flag}"):
            show = g[["rank", "brand", "model", "price_inr", "over_budget", "reason"]].sort_values("rank")
            st.dataframe(show, hide_index=True, width="stretch")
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
    if j.judge_label.isna().all():
        st.info("Judge not run yet.")
    else:
        st.markdown(f"**{LP}** · An LLM judge (temperature 0, fixed label set) tags why each product was shortlisted.")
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
        st.caption("20 reasons, judge label hidden. Label them, then compare. Nothing is saved server-side.")
        sheet = pd.read_csv(judge.HAND_SHEET) if judge.HAND_SHEET.exists() else judge.export_hand_sheet(j)
        with st.form("hand"):
            picks = {}
            for r in sheet.itertuples():
                picks[r.rid] = st.selectbox(f"{r.brand} {r.model}: {r.reason}", ["(skip)"] + judge.LABELS, key=r.rid)
            sub = st.form_submit_button("Compare with judge")
        if sub:
            h = pd.DataFrame([dict(rid=k, human_label=v) for k, v in picks.items() if v != "(skip)"])
            ag = judge.agreement(j, h) if not h.empty else None
            if ag:
                st.metric("Your agreement with the judge", f"{ag['agreement']:.0%}", help=f"n={ag['n']}")
                st.dataframe(ag["confusion"], width="stretch")
        ag0 = judge.agreement(j)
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

**Guardrails:** per-batch cost estimate + human `yes` · hard $3 cap enforced before every call (including in-flight
calls) · extractions rejected if a brand isn't in the raw answer · every number labelled live probe vs lab estimate ·
this web app is read-only and never calls the model.
""")
    st.dataframe(analysis.cost_table(), hide_index=True)
    recs = memory.load_all()
    st.caption(f"{len(recs)} calls in memory. Last 10:")
    st.dataframe(pd.DataFrame([{k: r.get(k) for k in ("ts", "stage", "run", "cost_usd", "error")} for r in recs[-10:]]),
                 hide_index=True)
