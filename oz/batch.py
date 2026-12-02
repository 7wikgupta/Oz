"""Human-in-the-loop gate: every batch shows its cost estimate and waits for a human 'yes'."""
import sys

from . import config, memory
from .llm import estimate_call


def confirm(desc: str, n_calls: int, kind: str, grounded: bool = False, assume_yes: bool = False) -> bool:
    est = n_calls * estimate_call(kind, grounded)
    spent = memory.spent_usd()
    print(f"\n=== Batch: {desc}")
    print(f"    calls (before memory replay): {n_calls} · est. cost ${est:.3f} (pessimistic)")
    print(f"    spent so far ${spent:.3f} · hard cap ${config.BUDGET_USD:.2f} · model {config.MODEL}"
          + (" · DRY RUN (no API calls)" if config.DRYRUN else ""))
    if spent + est > config.BUDGET_USD:
        print("    !! estimate exceeds the hard cap: batch will stop when the cap is hit.")
    if assume_yes:
        print("    approved: --yes (human approved this batch beforehand)")
        return True
    if not sys.stdin.isatty():
        print("    refusing: no terminal to confirm on. Re-run interactively or pass --yes after a human approves.")
        return False
    ans = input("    Run this batch? type 'yes' to continue: ").strip().lower()
    return ans == "yes"
