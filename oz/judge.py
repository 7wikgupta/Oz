"""Stage 3 JUDGE: label each shortlist reason, then check the judge against human hand labels."""
import csv
import random

import pandas as pd

from . import config, llm, memory

LABELS = ["price", "reviews", "expert/editorial", "brand trust", "cushioning", "support/stability",
          "fit/width", "durability", "use-case fit", "availability", "other"]

SCHEMA = {
    "type": "object",
    "properties": {"labels": {"type": "array", "items": {
        "type": "object",
        "properties": {"id": {"type": "string"}, "label": {"type": "string", "enum": LABELS}},
        "required": ["id", "label"]}}},
    "required": ["labels"],
}

PROMPT = """You label why an AI shopping assistant put a running shoe on its shortlist.
Pick the ONE label that best matches the main driver in each reason. Labels:
- price: cost, value for money, discount, fits the budget
- reviews: user ratings, review counts, popularity with buyers
- expert/editorial: expert reviews, magazines, "editors' pick", awards, runners' publications
- brand trust: brand reputation, heritage, reliability of the brand itself
- cushioning: softness, foam, comfort underfoot, impact protection
- support/stability: arch support, stability, flat feet, overpronation
- fit/width: sizing, wide fit, toe box, fit for Indian feet
- durability: lasts long, outsole wear, mileage
- use-case fit: suited to a specific activity (beginner, treadmill, long runs, racing, gym, gifting)
- availability: in stock, easy to buy, delivery, store presence in India
- other: none of the above

Return JSON with one label per id. Reasons:
{reasons}"""

HAND_SHEET = config.DATA / "handlabel_sheet.csv"
HAND_LABELS = config.DATA / "handlabels.csv"


def reasons_frame(items: pd.DataFrame) -> pd.DataFrame:
    d = items[items.stage == "probe"].reset_index(drop=True).copy()
    d["rid"] = [f"r{i:03d}" for i in range(len(d))]
    return d


def run_judge(items: pd.DataFrame, chunk=25) -> pd.DataFrame:
    d = reasons_frame(items)
    labels = {}
    for i in range(0, len(d), chunk):
        part = d.iloc[i:i + chunk]
        text = "\n".join(f"[{r.rid}] ({r.brand} {r.model}) {r.reason}" for r in part.itertuples())
        rec = llm.call("judge", PROMPT.format(reasons=text), kind="judge", temperature=0, schema=SCHEMA,
                       meta={"rids": list(part.rid)})
        for x in (rec.get("parsed") or {}).get("labels", []):
            labels[x["id"]] = x["label"]
    d["judge_label"] = d.rid.map(labels)
    return d


def judged(items: pd.DataFrame) -> pd.DataFrame:
    """Rebuild labels from memory only (no calls)."""
    d = reasons_frame(items)
    labels = {}
    for r in memory.by_stage("judge"):
        for x in (r.get("parsed") or {}).get("labels", []):
            labels[x["id"]] = x["label"]
    d["judge_label"] = d.rid.map(labels)
    return d


def export_hand_sheet(d: pd.DataFrame, n=20, seed=11) -> pd.DataFrame:
    """20 reasons for a human to label blind: the judge's label is NOT in this file."""
    s = d.sample(n=min(n, len(d)), random_state=seed)[["rid", "brand", "model", "reason"]]
    s["human_label"] = ""
    s.to_csv(HAND_SHEET, index=False, quoting=csv.QUOTE_MINIMAL)
    return s


def agreement(d: pd.DataFrame, human: pd.DataFrame | None = None):
    if human is None:
        if not HAND_LABELS.exists():
            return None
        human = pd.read_csv(HAND_LABELS)
    h = human[human.human_label.fillna("").str.strip() != ""][["rid", "human_label"]]
    m = h.merge(d[["rid", "judge_label"]], on="rid", how="left")
    if m.empty:
        return None
    acc = float((m.human_label == m.judge_label).mean())
    conf = pd.crosstab(m.human_label, m.judge_label, rownames=["human"], colnames=["judge"])
    return dict(n=len(m), agreement=round(acc, 3), confusion=conf, rows=m)


def shuffle_seeded(xs, seed):
    xs = list(xs)
    random.Random(seed).shuffle(xs)
    return xs
