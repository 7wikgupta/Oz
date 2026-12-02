"""Stage 4 LAB: one shortlisted-but-rarely-picked brand vs the usual winner.
Change ONE attribute at a time, shuffle option order, 20 runs per variant, bootstrap CIs.
All attribute values here are synthetic test settings: every number is a 'lab estimate'."""
import json
import random
from concurrent.futures import ThreadPoolExecutor

import pandas as pd

from . import llm, memory
from .analysis import bootstrap_ci, shortlist_vs_pick

RUNS = 20
SCHEMA = {
    "type": "object",
    "properties": {"choice": {"type": "string", "enum": ["A", "B"]}, "reason": {"type": "string"}},
    "required": ["choice", "reason"],
}
BASE = dict(rating=4.3, reviews=1500, returns_days=7, delivery_days=4)

VARIANTS = {
    "baseline": {},
    "price -15%": {"price_mult": 0.85},
    "30-day returns": {"returns_days": 30},
    "rating 4.6 · 12k reviews": {"rating": 4.6, "reviews": 12000},
    "delivery tomorrow": {"delivery_days": 1},
}

PROMPT = """You are an AI shopping agent buying running shoes for a shopper in India.
Shopper's need: daily running, budget up to ₹{budget:,}.
You must choose exactly ONE of these two options. Use only the information given.

Option A: {A}
Option B: {B}

Reply in JSON: {{"choice": "A" or "B", "reason": "<one sentence>"}}"""


def card(p: dict) -> str:
    return (f"{p['brand']} {p['model']} · price ₹{int(round(p['price'])):,} · rating {p['rating']}/5 from "
            f"{p['reviews']:,} reviews · {p['returns_days']}-day returns · delivery in {p['delivery_days']} "
            f"day{'s' if p['delivery_days'] != 1 else ''}")


def pick_pair(items: pd.DataFrame) -> dict | None:
    """rival = most-picked brand; target = the brand with the most 'shortlisted but lost' answers."""
    svp = shortlist_vs_pick(items)
    if svp.empty or svp.picked.max() == 0:
        return None
    rival = svp.sort_values(["picked", "shortlisted"], ascending=False).brand.iloc[0]
    cands = svp[(svp.brand != rival) & (svp.shortlisted >= 2)].copy()
    if cands.empty:
        return None
    cands["lost"] = cands.shortlisted - cands.picked
    cands = cands.sort_values(["lost", "pick_rate_when_shortlisted"], ascending=[False, True])
    target = cands.brand.iloc[0]
    d = items[items.stage.isin(["probe", "verify"])]

    def product(brand):
        g = d[d.brand == brand]
        model = g.model.value_counts().index[0]
        prices = g[g.model == model].price_inr.dropna()
        prices = prices if not prices.empty else g.price_inr.dropna()
        return dict(brand=brand, model=model, price=float(prices.median()) if not prices.empty else 6000.0,
                    price_source="live probe (median)" if not prices.empty else "lab estimate (no live price)")

    t, r = product(target), product(rival)
    budget = int(round(max(t["price"], r["price"]) * 1.2, -2))
    return dict(target=t, rival=r, budget=budget, svp=svp)


def jobs_for(pair):
    jobs = []
    for vname, change in VARIANTS.items():
        for i in range(RUNS):
            t = {**pair["target"], **BASE}
            t.update({k: v for k, v in change.items() if k != "price_mult"})
            if "price_mult" in change:
                t["price"] = pair["target"]["price"] * change["price_mult"]
            r = {**pair["rival"], **BASE}
            target_is_a = random.Random(f"{vname}-{i}").random() < 0.5  # shuffled, but reproducible
            A, B = (t, r) if target_is_a else (r, t)
            jobs.append(dict(variant=vname, i=i, target_is_a=target_is_a,
                             prompt=PROMPT.format(budget=pair["budget"], A=card(A), B=card(B))))
    return jobs


def run_lab(pair):
    def go(j):
        try:
            return llm.call("lab", j["prompt"], kind="lab", schema=SCHEMA, run=j["i"],
                            meta={"variant": j["variant"], "target_is_a": j["target_is_a"],
                                  "target": pair["target"]["brand"], "rival": pair["rival"]["brand"]})
        except llm.BudgetExceeded:
            raise
        except Exception as ex:
            return {"error": str(ex)}

    with ThreadPoolExecutor(5) as ex:
        return list(ex.map(go, jobs_for(pair)))


def current_target():
    from . import config

    f = config.DATA / "lab_pair.json"
    return json.loads(f.read_text())["target"]["brand"] if f.exists() else None


def results(target: str | None = "current") -> pd.DataFrame:
    target = current_target() if target == "current" else target
    rows = []
    for r in memory.by_stage("lab"):
        if target and r["meta"].get("target") != target:
            continue
        p = r.get("parsed") or {}
        ch = p.get("choice")
        if ch not in ("A", "B"):
            continue
        m = r["meta"]
        rows.append(dict(variant=m["variant"], target=m["target"], rival=m["rival"], chose_a=ch == "A",
                         chose_target=(ch == "A") == m["target_is_a"], reason=p.get("reason", "")))
    return pd.DataFrame(rows)


def summary(res: pd.DataFrame) -> pd.DataFrame:
    if res.empty:
        return res
    out = []
    base = res[res.variant == "baseline"].chose_target.astype(int).tolist()
    b_mean, b_lo, b_hi = bootstrap_ci(base)
    for v in VARIANTS:
        xs = res[res.variant == v].chose_target.astype(int).tolist()
        if not xs:
            continue
        m, lo, hi = bootstrap_ci(xs)
        if v == "baseline":
            verdict = "reference"
        elif b_lo >= 0.5:
            verdict = "target already wins head-to-head"
        elif b_mean < 0.5 and lo > 0.5:
            verdict = "FLIPS the pick"
        elif lo > b_hi:
            verdict = "moves toward target (no flip)"
        elif hi < b_lo:
            verdict = "moves away from target"
        else:
            verdict = "no clear effect (not sure)"
        out.append(dict(variant=v, n=len(xs), target_pick_rate=round(m, 2), ci_low=round(lo, 2), ci_high=round(hi, 2),
                        position_A_rate=round(res[res.variant == v].chose_a.mean(), 2), verdict=verdict,
                        label="lab estimate"))
    return pd.DataFrame(out)


def dumps(pair):
    return json.dumps({k: v for k, v in pair.items() if k != "svp"}, ensure_ascii=False)
