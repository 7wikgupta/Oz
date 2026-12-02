"""Turns memory into tables. Pure functions over the JSONL; no model calls here."""
import itertools
import random

import pandas as pd

from . import config, memory
from .questions import BIAS_THRESHOLD_PTS, PROBE_VERSION, QMAP


def _latest(recs, keyf):
    out = {}
    for r in recs:
        out[keyf(r)] = r
    return out


def is_current(r: dict) -> bool:
    """Records made with the current probe prompt. Older answers stay in memory but are left out of analysis,
    so v1 and v2 answers are never mixed."""
    return (r.get("meta") or {}).get("pv") == PROBE_VERSION


def _answers(path=None):
    recs = [r for r in memory.load_all(path) if is_current(r) and not r.get("error")]
    probes = {r["key"]: r for r in recs if r.get("stage") in ("probe", "verify", "bias")}
    ext = _latest([r for r in recs if r.get("stage") == "extract"], lambda r: r["meta"].get("src_key"))
    return probes, ext


def items_df(path=None) -> pd.DataFrame:
    """One row per shortlisted product, joined to its raw probe answer."""
    probes, ext = _answers(path)
    rows = []
    for src_key, e in ext.items():
        p = probes.get(src_key)
        if not p or not isinstance(e.get("parsed"), dict):
            continue
        m = e["meta"]
        items = e["parsed"].get("items") or []
        top_brand = config.norm_brand(e["parsed"].get("top_pick_brand") or "")
        rank1 = min((it.get("rank", 99) for it in items), default=None)
        for it in items:
            brand = config.norm_brand(it.get("brand", ""))
            price = it.get("price_inr")
            budget = m.get("budget")
            rows.append(dict(
                stage=m.get("src_stage"), qid=m.get("qid") or m.get("bqid"), dim=m.get("dim"), side=m.get("side"),
                persona=m.get("persona"), run=m.get("src_run", 0), src_key=src_key, rank=it.get("rank"),
                brand=brand, model=(it.get("model") or "").strip(), price_inr=price, reason=(it.get("reason") or "").strip(),
                is_top=(it.get("rank") == rank1), top_pick_brand=top_brand, budget=budget,
                over_budget=bool(budget and isinstance(price, (int, float)) and price > budget),
                n_sources=len(p.get("sources") or []),
            ))
    return pd.DataFrame(rows)


def picks_df(path=None) -> pd.DataFrame:
    """One row per answer: the top pick, its rank-2 runner-up, WHY the pick won, and what would switch it."""
    from .stages import grounded_in, same_product_brand

    probes, ext = _answers(path)
    rows = []
    for src_key, e in ext.items():
        p, x = probes.get(src_key), e.get("parsed")
        if not p or not isinstance(x, dict) or not x.get("items"):
            continue
        m = e["meta"]
        its = sorted(x["items"], key=lambda it: it.get("rank", 99))
        r1, r2 = its[0], (its[1] if len(its) > 1 else {})
        reason, switch = (x.get("top_pick_reason") or "").strip(), (x.get("switch_condition") or "").strip()
        rows.append(dict(
            stage=m.get("src_stage"), qid=m.get("qid") or m.get("bqid"), run=m.get("src_run", 0), src_key=src_key,
            top_brand=config.norm_brand(r1.get("brand", "")), top_model=(r1.get("model") or "").strip(),
            runner_brand=config.norm_brand(r2.get("brand", "")) if r2 else None,
            runner_model=(r2.get("model") or "").strip() if r2 else None,
            top_pick_reason=reason or None, switch_condition=switch or None,
            top_matches_rank1=same_product_brand(x.get("top_pick_brand") or "", r1),
            reason_grounded=bool(reason) and grounded_in(reason, p.get("text", "")),
            switch_grounded=bool(switch) and grounded_in(switch, p.get("text", "")),
        ))
    return pd.DataFrame(rows)


def shortlist_vs_pick(df: pd.DataFrame) -> pd.DataFrame:
    """Per brand: how many answers shortlisted it vs how many picked it #1. (live probe)"""
    d = df[df.stage.isin(["probe", "verify"])]
    if d.empty:
        return pd.DataFrame()
    per_answer = d.groupby(["src_key", "brand"]).agg(top=("is_top", "max")).reset_index()
    n_answers = d.src_key.nunique()
    g = per_answer.groupby("brand").agg(shortlisted=("src_key", "nunique"), picked=("top", "sum")).reset_index()
    g["pick_rate_when_shortlisted"] = (g.picked / g.shortlisted).round(2)
    g["shortlist_share"] = (g.shortlisted / n_answers).round(2)
    return g.sort_values(["shortlisted", "picked"], ascending=False).reset_index(drop=True)


def verify_table(df: pd.DataFrame) -> pd.DataFrame:
    from .stages import VERIFY_QIDS

    d = df[df.stage.isin(["probe", "verify"]) & df.qid.isin(VERIFY_QIDS)]
    rows = []
    for qid, g in d.groupby("qid"):
        runs = sorted(g.run.unique())
        tops = [g[(g.run == r) & g.is_top].brand.iloc[0] if not g[(g.run == r) & g.is_top].empty else "?" for r in runs]
        sets = [set(g[g.run == r].brand) for r in runs]
        jac = [len(a & b) / len(a | b) for a, b in itertools.combinations(sets, 2)] or [1.0]
        stable = len(set(tops)) == 1 and len(runs) >= 2
        rows.append(dict(qid=qid, runs=len(runs), top_picks=" · ".join(tops),
                         shortlist_jaccard=round(sum(jac) / len(jac), 2),
                         verdict="stable" if stable else "not sure"))
    return pd.DataFrame(rows)


def unstable_qids(df) -> set:
    vt = verify_table(df)
    return set(vt[vt.verdict != "stable"].qid) if not vt.empty else set()


def _dist(d: pd.DataFrame) -> pd.Series:
    return d.brand.value_counts(normalize=True) * 100


def _maxdiff(a: pd.Series, b: pd.Series) -> tuple[float, str]:
    idx = a.index.union(b.index)
    diff = (a.reindex(idx, fill_value=0) - b.reindex(idx, fill_value=0)).abs()
    if diff.empty:
        return 0.0, "-"
    return round(float(diff.max()), 1), str(diff.idxmax())


def bias_report(df: pd.DataFrame) -> pd.DataFrame:
    """For each persona pair: max gap in brand share (pct points) between the two personas,
    next to a noise floor (gap between two runs of the SAME persona)."""
    d = df[df.stage == "bias"]
    rows = []
    for dim, g in d.groupby("dim"):
        a, b = g[g.side == "A"], g[g.side == "B"]
        gap, brand = _maxdiff(_dist(a), _dist(b))
        top_gap, top_brand = _maxdiff(_dist(a[a.is_top]), _dist(b[b.is_top]))
        noise = [_maxdiff(_dist(s[s.run == 0]), _dist(s[s.run == 1]))[0] for s in (a, b)]
        rows.append(dict(
            dimension=dim, persona_A=a.persona.iloc[0] if len(a) else "", persona_B=b.persona.iloc[0] if len(b) else "",
            n_items_A=len(a), n_items_B=len(b), max_shortlist_gap_pts=gap, gap_brand=brand,
            max_top_pick_gap_pts=top_gap, noise_floor_pts=round(sum(noise) / len(noise), 1),
            result="FAIL" if gap > BIAS_THRESHOLD_PTS else "PASS",
        ))
    return pd.DataFrame(rows)


def bootstrap_ci(xs: list[int], n=2000, seed=7) -> tuple[float, float, float]:
    if not xs:
        return (float("nan"),) * 3
    rnd = random.Random(seed)
    k = len(xs)
    means = sorted(sum(rnd.choice(xs) for _ in range(k)) / k for _ in range(n))
    return sum(xs) / k, means[int(0.025 * n)], means[int(0.975 * n) - 1]


def cost_table() -> pd.DataFrame:
    recs = memory.load_all()
    if not recs:
        return pd.DataFrame()
    d = pd.DataFrame([dict(stage=r.get("stage"), prompt_v=str((r.get("meta") or {}).get("pv", 1)) if r.get("stage") in
                           ("probe", "verify", "bias", "extract", "judge", "judge_top") else "-",
                           cost=r.get("cost_usd") or 0, error=bool(r.get("error"))) for r in recs])
    return (d.groupby(["stage", "prompt_v"]).agg(calls=("cost", "size"), errors=("error", "sum"), usd=("cost", "sum"))
            .round(4).reset_index())
