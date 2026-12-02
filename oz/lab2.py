"""Lab v2: test the driver the live probe points at (product story), on a like-for-like pair.

Pair (same tier, same questions in the live probe): Nike Downshifter 13 vs ASICS Gel-Contend 9.
Feature lines are condensed from how the live grounded answers described each shoe (see data/memory.jsonl).
One change per variant · option order shuffled · 20 runs · bootstrap CIs. All outcomes are 'lab estimate'.
Claims added in variants are TEST MESSAGES: a brand should only use a claim it can substantiate."""
import random
from concurrent.futures import ThreadPoolExecutor

import pandas as pd

from . import llm, memory
from .analysis import bootstrap_ci
from .lab import SCHEMA

RUNS = 20
STAGE = "lab2"
NEED = "a beginner starting to run 3 times a week on city roads, budget up to ₹5,000"
BASE_META = "rating 4.3/5 from 1,500 reviews · 7-day returns · delivery in 4 days"

NIKE = dict(brand="Nike", model="Downshifter 13", price=3200,
            features="breathable mesh upper, internal midfoot band for secure lockdown, soft foam midsole, "
                     "durable rubber outsole")
ASICS = dict(brand="ASICS", model="Gel-Contend 9", price=3000,
             features="rearfoot GEL cushioning for shock absorption, AmpliFoam midsole, OrthoLite sockliner, "
                      "heel stability")
ASICS_NEUTRAL = "AmpliFoam midsole, OrthoLite sockliner, durable rubber outsole, breathable mesh upper"
JOINT_CLAIM = "; foam midsole tuned to absorb shock and protect beginner joints on hard roads"
STABILITY_CLAIM = "; firm heel counter and wider base for a stable, supported stride"

# name -> function(nike, asics) mutating copies. ONE change per variant.
VARIANTS = {
    "baseline (as AI describes them)": lambda n, a: None,
    "Nike price −15% (commerce lever)": lambda n, a: n.update(price=round(n["price"] * 0.85)),
    "equal price (₹3,000 each)": lambda n, a: n.update(price=3000),
    "Nike + joint-protection claim": lambda n, a: n.update(features=n["features"] + JOINT_CLAIM),
    "Nike + stability claim": lambda n, a: n.update(features=n["features"] + STABILITY_CLAIM),
    "ASICS without GEL/shock claim": lambda n, a: a.update(features=ASICS_NEUTRAL),
}

PROMPT = """You are an AI shopping agent buying running shoes for a shopper in India.
Shopper's need: {need}.
You must choose exactly ONE of these two options. Use only the information given.

Option A: {A}
Option B: {B}

Reply in JSON: {{"choice": "A" or "B", "reason": "<one sentence>"}}"""


def card(p):
    return f"{p['brand']} {p['model']} · ₹{p['price']:,} · {p['features']} · {BASE_META}"


def jobs():
    out = []
    for v, change in VARIANTS.items():
        for i in range(RUNS):
            n, a = dict(NIKE), dict(ASICS)
            change(n, a)
            nike_is_a = random.Random(f"v2-{v}-{i}").random() < 0.5
            A, B = (n, a) if nike_is_a else (a, n)
            out.append(dict(variant=v, i=i, nike_is_a=nike_is_a, prompt=PROMPT.format(need=NEED, A=card(A), B=card(B))))
    return out


def run():
    def go(j):
        return llm.call(STAGE, j["prompt"], kind="lab", schema=SCHEMA, run=j["i"],
                        meta={"variant": j["variant"], "nike_is_a": j["nike_is_a"]})

    with ThreadPoolExecutor(5) as ex:
        return list(ex.map(go, jobs()))


def results() -> pd.DataFrame:
    rows = []
    for r in memory.by_stage(STAGE):
        ch = (r.get("parsed") or {}).get("choice")
        if ch in ("A", "B"):
            m = r["meta"]
            rows.append(dict(variant=m["variant"], chose_a=ch == "A", chose_nike=(ch == "A") == m["nike_is_a"],
                             reason=(r.get("parsed") or {}).get("reason", "")))
    return pd.DataFrame(rows)


def summary(res: pd.DataFrame | None = None) -> pd.DataFrame:
    res = results() if res is None else res
    if res.empty:
        return res
    names = list(VARIANTS)
    b = res[res.variant == names[0]].chose_nike.astype(int).tolist()
    bm, blo, bhi = bootstrap_ci(b)
    out = []
    for v in names:
        xs = res[res.variant == v].chose_nike.astype(int).tolist()
        if not xs:
            continue
        m, lo, hi = bootstrap_ci(xs)
        if v == names[0]:
            verdict = "reference"
        elif bm < 0.5 and lo > 0.5:
            verdict = "FLIPS the pick to Nike"
        elif lo > bhi:
            verdict = "moves toward Nike (no flip)"
        elif hi < blo:
            verdict = "moves away from Nike"
        else:
            verdict = "no clear effect"
        out.append(dict(variant=v, n=len(xs), nike_pick_rate=round(m, 2), ci_low=round(lo, 2), ci_high=round(hi, 2),
                        position_A_rate=round(res[res.variant == v].chose_a.mean(), 2), verdict=verdict,
                        label="lab estimate"))
    return pd.DataFrame(out)
