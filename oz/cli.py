"""Oz command line. Each stage asks a human to confirm its batch (cost estimate shown first).

  python -m oz.cli status
  python -m oz.cli probe [--gate-only]   # stage 1+2, with the 3-question debug gate first
  python -m oz.cli verify                # stage 5
  python -m oz.cli bias                  # persona-swap bias test
  python -m oz.cli judge                 # stage 3 (+ exports the blind hand-label sheet)
  python -m oz.cli lab                   # stage 4
  python -m oz.cli report                # writes REPORT.md from memory (no calls)
  python -m oz.cli site                  # writes docs/data.js for the website (no calls)
Add --yes only after a human has approved the batch.
"""
import argparse
import json
import sys

from . import analysis, batch, config, llm, memory, stages
from .questions import QUESTIONS


def cmd_probe(a):
    gate_q = [q["id"] for q in QUESTIONS[:3]]
    if not batch.confirm("DEBUG GATE: probe + extract 3 questions", 3, "grounded", True, a.yes):
        return
    pairs = stages.run_extract(stages.run_probe(gate_q))
    ok, rate = stages.gate(pairs)
    for e, v in pairs:
        print(f"    {e['meta'].get('qid')}: {v['n_valid']}/{v['n_items']} valid {v['problems'] or ''}")
    print(f"    gate parse rate {rate:.0%} (need 90%) -> {'PASS' if ok else 'FAIL'}")
    if not ok:
        print("    Stopping: fix the probe/extract prompts before spending on the full run.")
        sys.exit(2)
    if a.gate_only:
        return
    rest = [q["id"] for q in QUESTIONS[3:]]
    if not batch.confirm(f"probe + extract remaining {len(rest)} questions", len(rest), "grounded", True, a.yes):
        return
    pairs += stages.run_extract(stages.run_probe(rest))
    ok, rate = stages.gate(pairs)
    print(f"    full parse rate {rate:.0%}")


def cmd_verify(a):
    n = len(stages.VERIFY_QIDS) * len(stages.VERIFY_RUNS)
    if batch.confirm(f"VERIFY: rerun {stages.VERIFY_QIDS} x{len(stages.VERIFY_RUNS)}", n, "grounded", True, a.yes):
        stages.run_verify()
        print(analysis.verify_table(analysis.items_df()).to_string())


def cmd_bias(a):
    n = len(stages.bias_jobs())
    if batch.confirm("BIAS: persona-swap probes", n, "grounded", True, a.yes):
        stages.run_bias()
        print(analysis.bias_report(analysis.items_df()).to_string())


def cmd_judge(a):
    from . import judge

    items, picks = analysis.items_df(), analysis.picks_df()
    d = judge.reasons_frame(items)
    n = (len(d) + 24) // 25 + 2
    if batch.confirm(f"JUDGE: label {len(d)} shortlist reasons + {len(judge.top_frame(picks))} top-pick reasons "
                     "and switch conditions", n, "judge", False, a.yes):
        d = judge.run_judge(items)
        t = judge.run_judge_top(picks)
        import pandas as pd

        labelled = judge.HAND_SHEET.exists() and pd.read_csv(judge.HAND_SHEET).human_label.notna().any()
        if labelled:
            print(f"    kept {judge.HAND_SHEET}: it already has human labels")
        else:  # (re)export so the ids refer to the current prompt's answers
            judge.export_hand_sheet(items, picks)
            print(f"    blind hand-label sheet: {judge.HAND_SHEET} (judge labels hidden)")
        print("shortlist reasons:\n" + d.judge_label.value_counts().to_string())
        print("top-pick reasons:\n" + t.top_label.value_counts().to_string())
        print("switch conditions:\n" + t.switch_label.value_counts().to_string())


def cmd_lab(a):
    from . import lab

    pair = lab.pick_pair(analysis.items_df())
    if not pair:
        print("Not enough probe data to choose a target/rival pair.")
        return
    print(f"    target (shortlisted, rarely picked): {pair['target']}\n    rival (usual pick): {pair['rival']}")
    (config.DATA / "lab_pair.json").write_text(lab.dumps(pair))
    n = len(lab.VARIANTS) * lab.RUNS
    if batch.confirm(f"LAB: {len(lab.VARIANTS)} variants x {lab.RUNS} runs", n, "lab", False, a.yes):
        lab.run_lab(pair)
        print(lab.summary(lab.results()).to_string())


def cmd_lab2(a):
    from . import lab2

    n = len(lab2.VARIANTS) * lab2.RUNS
    if batch.confirm(f"LAB v2 (product story): {len(lab2.VARIANTS)} variants x {lab2.RUNS} runs", n, "lab", False, a.yes):
        lab2.run()
        print(lab2.summary().to_string())


def cmd_status(a):
    print(f"model {config.MODEL} · spent ${memory.spent_usd():.4f} of ${config.BUDGET_USD:.2f}"
          + (" · DRY RUN" if config.DRYRUN else ""))
    print(analysis.cost_table().to_string())


def cmd_report(a):
    from . import report

    p = report.write()
    print(f"wrote {p}")


def cmd_site(a):
    from . import site

    print(f"wrote {site.write()}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["probe", "verify", "bias", "judge", "lab", "lab2", "status", "report", "site"])
    ap.add_argument("--yes", action="store_true", help="human already approved this batch")
    ap.add_argument("--gate-only", action="store_true")
    a = ap.parse_args()
    try:
        globals()[f"cmd_{a.cmd}"](a)
    except llm.BudgetExceeded as ex:
        print(f"\n!! STOPPED BY BUDGET GUARD: {ex}")
        sys.exit(3)


if __name__ == "__main__":
    main()
