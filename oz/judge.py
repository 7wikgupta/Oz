"""Stage 3 JUDGE: label (a) each shortlist reason, (b) each top-pick reason (why rank 1 beat rank 2) and
(c) each switch condition (what would make the agent pick rank 2), then check the judge against human hand labels.
Only answers from the current probe prompt are judged, and only judge records tagged with that version are read."""
import csv
import random

import pandas as pd

from . import config, llm, memory
from .questions import PROBE_VERSION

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

TOP_PROMPT = """An AI shopping assistant shortlisted running shoes and picked one as its TOP PICK over its rank 2.
Below is the reason it gave for the pick. Pick the ONE label for the main factor that made the top pick win. Labels:
{labels}

Return JSON with one label per id. Top-pick reasons:
{reasons}"""

SWITCH_PROMPT = """An AI shopping assistant picked a running shoe over its rank 2. Below is what it said would make it
choose its rank 2 instead. Pick the ONE label for the factor that would have to change. Labels:
{labels}

Return JSON with one label per id. Switch conditions:
{reasons}"""

LABEL_HELP = PROMPT.split("Labels:\n", 1)[1].split("\n\nReturn JSON", 1)[0]

HAND_SHEET = config.DATA / "handlabel_sheet.csv"
HAND_LABELS = config.DATA / "handlabels.csv"


def reasons_frame(items: pd.DataFrame) -> pd.DataFrame:
    d = items[items.stage == "probe"].reset_index(drop=True).copy()
    d["rid"] = [f"r{i:03d}" for i in range(len(d))]
    return d


def top_frame(picks: pd.DataFrame) -> pd.DataFrame:
    """One row per probe answer; ids t### (top-pick reason) and s### (switch condition)."""
    d = picks[picks.stage == "probe"].sort_values("qid").reset_index(drop=True).copy()
    d["tid"] = [f"t{i:03d}" for i in range(len(d))]
    d["sid"] = [f"s{i:03d}" for i in range(len(d))]
    return d


def _current_labels(stage: str) -> dict:
    labels = {}
    for r in memory.by_stage(stage):
        if (r.get("meta") or {}).get("pv") != PROBE_VERSION:
            continue
        for x in (r.get("parsed") or {}).get("labels", []):
            labels[x["id"]] = x["label"]
    return labels


def run_judge(items: pd.DataFrame, chunk=25) -> pd.DataFrame:
    d = reasons_frame(items)
    labels = {}
    for i in range(0, len(d), chunk):
        part = d.iloc[i:i + chunk]
        text = "\n".join(f"[{r.rid}] ({r.brand} {r.model}) {r.reason}" for r in part.itertuples())
        rec = llm.call("judge", PROMPT.format(reasons=text), kind="judge", temperature=0, schema=SCHEMA,
                       meta={"rids": list(part.rid), "pv": PROBE_VERSION})
        for x in (rec.get("parsed") or {}).get("labels", []):
            labels[x["id"]] = x["label"]
    d["judge_label"] = d.rid.map(labels)
    return d


def run_judge_top(picks: pd.DataFrame) -> pd.DataFrame:
    """Labels why each top pick won (t###) and what would switch it (s###). One call each, temperature 0."""
    d = top_frame(picks)
    for col, idc, prompt, kind in (("top_pick_reason", "tid", TOP_PROMPT, "top"),
                                   ("switch_condition", "sid", SWITCH_PROMPT, "switch")):
        part = d[d[col].notna()]
        if part.empty:
            continue
        text = "\n".join(f"[{getattr(r, idc)}] ({r.top_brand} {r.top_model} over {r.runner_brand} {r.runner_model}) "
                         f"{getattr(r, col)}" for r in part.itertuples())
        llm.call("judge_top", prompt.format(labels=LABEL_HELP, reasons=text), kind="judge", temperature=0,
                 schema=SCHEMA, meta={"kind": kind, "ids": list(part[idc]), "pv": PROBE_VERSION})
    return judged_top(picks)


def judged(items: pd.DataFrame) -> pd.DataFrame:
    """Rebuild shortlist-reason labels from memory only (no calls)."""
    d = reasons_frame(items)
    d["judge_label"] = d.rid.map(_current_labels("judge"))
    return d


def judged_top(picks: pd.DataFrame) -> pd.DataFrame:
    """Rebuild top-pick and switch labels from memory only (no calls)."""
    d = top_frame(picks)
    labels = _current_labels("judge_top")
    d["top_label"] = d.tid.map(labels)
    d["switch_label"] = d.sid.map(labels)
    return d


def all_labels(items: pd.DataFrame, picks: pd.DataFrame) -> pd.DataFrame:
    """Every judged text in one frame: rid, kind, judge_label. Used for judge-vs-human agreement."""
    a = judged(items).assign(kind="shortlist reason")[["rid", "kind", "judge_label"]]
    t = judged_top(picks)
    b = t.rename(columns={"tid": "rid", "top_label": "judge_label"}).assign(kind="top-pick reason")[["rid", "kind", "judge_label"]]
    return pd.concat([a, b], ignore_index=True)


def export_hand_sheet(items: pd.DataFrame, picks: pd.DataFrame, n_short=12, n_top=8, seed=11) -> pd.DataFrame:
    """20 texts for a human to label blind (12 shortlist reasons + 8 top-pick reasons).
    The judge's label is NOT in this file."""
    d = judged(items)
    a = d.sample(n=min(n_short, len(d)), random_state=seed)
    a = pd.DataFrame(dict(rid=a.rid, kind="shortlist reason", brand=a.brand, model=a.model, reason=a.reason))
    t = judged_top(picks)
    t = t[t.top_pick_reason.notna()]
    t = t.sample(n=min(n_top, len(t)), random_state=seed)
    b = pd.DataFrame(dict(rid=t.tid, kind="top-pick reason", brand=t.top_brand,
                          model=t.top_model + " (over " + t.runner_brand.fillna("") + " " + t.runner_model.fillna("") + ")",
                          reason=t.top_pick_reason))
    s = pd.concat([a, b], ignore_index=True).sample(frac=1, random_state=seed).reset_index(drop=True)
    s["human_label"] = ""
    s.to_csv(HAND_SHEET, index=False, quoting=csv.QUOTE_MINIMAL)
    return s


def agreement(d: pd.DataFrame, human: pd.DataFrame | None = None):
    """d needs rid + judge_label (use all_labels() to cover both shortlist and top-pick reasons)."""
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
