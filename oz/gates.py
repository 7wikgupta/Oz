"""Decision gates. A result is only 'decision-grade' if every gate passes; otherwise it is shown as a LEAD.
These gate the OUTPUT (what we tell a customer), unlike the spend cap, which only gates cost."""
from . import analysis, judge, lab2, memory, stages
from .questions import BIAS_THRESHOLD_PTS


def evaluate(items) -> dict:
    checks = []

    raw = {r["key"]: r.get("text", "") for r in memory.load_all()
           if r.get("stage") in ("probe", "verify", "bias") and analysis.is_current(r) and not r.get("error")}
    ext = [r for r in memory.by_stage("extract") if analysis.is_current(r) and r["meta"].get("src_key") in raw]
    ok = sum(stages.validate(r, raw[r["meta"]["src_key"]])["ok"] for r in ext)
    rate = ok / len(ext) if ext else 0
    checks.append(("Extraction checked against raw answers", rate >= 0.9,
                   f"{rate:.0%} of {len(ext)} answers pass: items, top-pick reason and switch condition all found "
                   "in the answer text, top pick = rank 1"))

    vt = analysis.verify_table(items)
    st = int((vt.verdict == "stable").sum()) if not vt.empty else 0
    checks.append(("Top pick stable on reruns", not vt.empty and st == len(vt),
                   f"{st}/{len(vt)} rerun questions stable; the rest are marked not sure"))

    br = analysis.bias_report(items)
    fails = br[br.result == "FAIL"] if not br.empty else br
    if len(fails):
        fails = fails.assign(excess=fails.max_shortlist_gap_pts - fails.noise_floor_pts)
    worst = fails.sort_values("excess", ascending=False).iloc[0] if len(fails) else None
    checks.append(("Persona-swap bias test", not br.empty and len(fails) == 0,
                   (f"FAILED on {', '.join(fails.dimension)}: worst {worst.dimension} gap {worst.max_shortlist_gap_pts} pts "
                    f"({worst.gap_brand}) vs {worst.noise_floor_pts} pts noise (limit {BIAS_THRESHOLD_PTS:.0f})") if worst is not None
                   else "all persona pairs within limit"))

    ag = judge.agreement(judge.all_labels(items, analysis.picks_df()))
    checks.append(("Judge validated by a human", bool(ag and ag["n"] >= 15 and ag["agreement"] >= 0.7),
                   f"{ag['agreement']:.0%} agreement on {ag['n']} labels" if ag else "0 of 20 hand labels done"))

    s = lab2.summary()
    flips = s[s.verdict.str.startswith("FLIPS")] if not s.empty else s
    checks.append(("Lab effect outside confidence interval", len(flips) > 0,
                   f"{len(flips)} change(s) flip the pick with non-overlapping 95% CIs" if len(flips) else "no flip found"))
    checks.append(("Lab result confirmed in live answers", False,
                   "not yet: lab cards are simplified; needs a live re-probe after a real listing change"))

    ok = all(c[1] for c in checks)
    return dict(checks=checks, decision_grade=ok, grade="DECISION-GRADE" if ok else "LEAD · not decision-grade yet",
                bias_failed=len(fails) > 0 if not br.empty else False)
