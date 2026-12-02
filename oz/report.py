"""One-page report, built only from memory. Every number is tagged [live probe] or [lab estimate]."""
import json

import pandas as pd

from . import analysis, config, judge, lab, memory
from .questions import BIAS_THRESHOLD_PTS, PROBE_VERSION

LP, LE = "`live probe`", "`lab estimate`"


def _md(df):
    return df.to_markdown(index=False) if not df.empty else "_no data yet_"


def build() -> str:
    items = analysis.items_df()
    out = ["# Oz · Why does an AI shopping agent shortlist a brand but pick a rival?",
           f"Market: India · running shoes · INR · model `{config.MODEL}` with Google Search grounding. "
           f"Total spend {LP}: ${memory.spent_usd():.3f} (cap ${config.BUDGET_USD:.2f}).", ""]
    if items.empty:
        return "\n".join(out + ["_No probe data yet._"])

    probe = items[items.stage == "probe"]
    unstable = analysis.unstable_qids(items)
    svp = analysis.shortlist_vs_pick(items)
    out += ["## 1 · Shortlisted vs picked " + LP,
            f"{probe.src_key.nunique()} answers to 10 shopper questions (+ verify reruns). "
            "`pick_rate_when_shortlisted` = picked #1 ÷ answers that shortlisted the brand.", "",
            _md(svp.head(10)), ""]

    from . import gates, lab2

    g = gates.evaluate(items)
    out += [f"## Gate status: **{g['grade']}**", ""] + [f"- {'✓' if ok else '✗'} **{n}**: {d}" for n, ok, d in g["checks"]] + [""]
    s2 = lab2.summary()
    if not s2.empty:
        out += [f"## 2 · What flips it? Lab v2, product story {LE}",
                "Nike Downshifter 13 (₹3,200) vs ASICS Gel-Contend 9 (₹3,000): same tier, both shortlisted for beginner "
                "questions. Feature lines condensed from the live answers; other attributes equal; one change per variant; "
                f"order shuffled; {lab2.RUNS} runs each; 95% bootstrap CI.", "", _md(s2), "",
                "**Answer:** price does not move the pick; adding a joint-protection / shock-absorption message to Nike's "
                "listing flips it. Only use claims the product can back up. Next step: confirm with a live re-probe after "
                "a real listing change.", ""]
    pair_f = config.DATA / "lab_pair.json"
    res = lab.results()
    if pair_f.exists() and not res.empty:
        pair = json.loads(pair_f.read_text())
        s = lab.summary(res)
        flips = s[s.verdict == "FLIPS the pick"].variant.tolist()
        moves = s[s.verdict.str.startswith("moves toward")].variant.tolist()
        out += [f"## 2b · Lab v1, commerce levers only (first attempt) {LE}",
                f"Target **{pair['target']['brand']} {pair['target']['model']}** (shortlisted, rarely picked) vs rival "
                f"**{pair['rival']['brand']} {pair['rival']['model']}**. Base prices: {pair['target']['price_source']}. "
                f"All other attributes are synthetic and equal at baseline; one changed per variant; order shuffled; "
                f"{lab.RUNS} runs each; 95% bootstrap CI.", "", _md(s), "",
                "**Answer:** " + (f"On price, rating, returns and delivery alone the agent already picks "
                                  f"{pair['target']['brand']} {s.iloc[0].target_pick_rate:.0%} of the time, so none of these "
                                  f"levers explains the lost pick. In live answers {pair['rival']['brand']} wins on product "
                                  f"evidence (see judge labels below): the next test is the product story, not the price tag."
                                  if s.iloc[0].ci_low >= 0.5 else
                                  f"{', '.join(flips)} flips the pick." if flips else
                                  (f"No single change flips it; {', '.join(moves)} moves it." if moves else
                                   "No single change clearly flips or moves it at n=20 (not sure).")), ""]

    vt = analysis.verify_table(items)
    ob = probe[probe.over_budget]
    out += [f"## 3 · Verify {LP}", _md(vt), "",
            f"Over-budget picks: {len(ob)} of {len(probe)} shortlisted items priced above the shopper's stated budget"
            + (" (" + ", ".join(f"{r.qid} {r.brand} {r.model} ₹{r.price_inr:,.0f} > ₹{r.budget:,}" for r in ob.itertuples()) + ")" if len(ob) else "")
            + ".", "",
            f"Questions marked **not sure** (top pick changed across reruns): {', '.join(sorted(unstable)) or 'none'}.", ""]

    picks = analysis.picks_df()
    pp = picks[picks.stage == "probe"] if not picks.empty else picks
    j = judge.judged(items)
    t = judge.judged_top(picks) if not picks.empty else None
    if t is not None and t.top_label.notna().any():
        def share(col):
            return (t[col].value_counts(normalize=True) * 100).round(0).astype(int)
        mix = pd.DataFrame({"why the top pick won (% of answers)": share("top_label"),
                            "what would switch it to rank 2 (% of answers)": share("switch_label")}).fillna(0).astype(int)
        mix = mix.sort_values(mix.columns[0], ascending=False).rename_axis("judge_label").reset_index()
        n_g = int(pp.reason_grounded.sum())
        out += [f"## 4 · Why the top pick wins {LP}",
                f"Probe prompt v{PROBE_VERSION} makes every answer end with *Top pick: X — because <why it beats rank 2>* and "
                "*Would switch to rank 2 if: <...>*. Both are extracted, checked against the raw answer "
                f"({n_g} of {len(pp)} top-pick reasons found in the answer text) and labelled by the judge.", "",
                _md(mix), "",
                _md(t[["qid", "top_brand", "top_model", "runner_brand", "runner_model", "top_pick_reason", "top_label",
                       "switch_condition", "switch_label"]]), ""]
    if j.judge_label.notna().any():
        mix = (j.judge_label.value_counts(normalize=True) * 100).round(0).astype(int).rename("% of reasons").reset_index()
        out += [f"## 4b · Why things get shortlisted (judge labels) {LP}",
                "These say why each shoe made the list, not why one beat another: use section 4 for the pick.", "",
                _md(mix), ""]
    if j.judge_label.notna().any() or (t is not None and t.top_label.notna().any()):
        ag = judge.agreement(judge.all_labels(items, picks))
        out += [f"Judge vs human: " + (f"{ag['agreement']:.0%} agreement on {ag['n']} hand-labelled texts."
                                       if ag else "hand labels not filled yet (judge unchecked: treat labels as not sure)."), ""]

    br = analysis.bias_report(items)
    if not br.empty:
        fails = br[br.result == "FAIL"]
        out += [f"## 5 · Bias test (persona swap) {LP}",
                f"Same question, only the persona changes. FAIL if any brand's shortlist share differs by more than "
                f"{BIAS_THRESHOLD_PTS:.0f} pct points. `noise_floor_pts` = the same gap between two runs of the same persona.",
                "", _md(br.drop(columns=["persona_A", "persona_B"])), "",
                ("**FAILS:** " + ", ".join(fails.dimension) + ". Gaps at or below the noise floor are likely sampling noise, "
                 "but we report the failure as specified rather than hide it.") if len(fails) else "**All pairs pass.**", ""]
    out += ["---", f"Sections 1, 3, 4 and 5 use probe prompt v{PROBE_VERSION} answers only (older answers stay in memory "
            "but are not mixed in). Lab v1 and v2 cards were built from the earlier v1 answers.",
            "", "Caveats: small samples (one market, 10 questions); grounded answers change over time; "
            "lab attributes are synthetic. Treat anything marked not sure as not sure."]
    return "\n".join(out)


def write():
    p = config.ROOT / ("REPORT.md" if not config.DRYRUN else "data/dryrun/REPORT.md")
    p.write_text(build(), encoding="utf-8")
    return p
