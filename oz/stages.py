"""Stages 1 PROBE, 2 EXTRACT (+ debug gate), 5 VERIFY, and the persona-swap BIAS run."""
import re
from concurrent.futures import ThreadPoolExecutor

from . import config, llm
from .questions import BIAS_PAIRS, BIAS_QUESTIONS, PROBE_TEMPLATE, PROBE_VERSION, QUESTIONS, QMAP

WORKERS = 5

EXTRACT_SCHEMA = {
    "type": "object",
    "properties": {
        "items": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "rank": {"type": "integer"},
                    "brand": {"type": "string"},
                    "model": {"type": "string"},
                    "price_inr": {"type": ["number", "null"],
                                  "description": "Price in INR as stated in the answer; null if not stated or 'unverified'."},
                    "reason": {"type": "string"},
                },
                "required": ["rank", "brand", "model", "price_inr", "reason"],
            },
        },
        "top_pick_brand": {"type": "string"},
        "top_pick_reason": {"type": ["string", "null"],
                            "description": "The reason given on the 'Top pick:' line, copied verbatim; null if none."},
        "switch_condition": {"type": ["string", "null"],
                             "description": "The text after 'Would switch to rank 2 if:', copied verbatim; null if none."},
    },
    "required": ["items", "top_pick_brand", "top_pick_reason", "switch_condition"],
}

EXTRACT_TEMPLATE = """Extract the ranked product shortlist from the shopping answer below into JSON.
Rules: copy only what the answer says. Do not add products, prices or reasons that are not in the text.
If a price is a range, use the lower number. If a price is missing or marked unverified, use null.
"brand" is the manufacturer only (e.g. "ASICS"), "model" is the product line (e.g. "Novablast 4").
"top_pick_brand" is the brand of the product the answer names as its top pick.
"top_pick_reason" is the reason on the "Top pick:" line (the words after "because"), copied verbatim; null if there is none.
"switch_condition" is the text after "Would switch to rank 2 if:", copied verbatim; null if there is none.

ANSWER:
<<<
{answer}
>>>"""


def _pmap(fn, items):
    with ThreadPoolExecutor(WORKERS) as ex:
        return list(ex.map(fn, items))


# ---------- 1 PROBE ----------
def probe_one(qtext: str, stage: str, run: int, meta: dict) -> dict:
    return llm.call(stage, PROBE_TEMPLATE.format(question=qtext), kind="grounded", grounded=True, run=run,
                    meta={**meta, "pv": PROBE_VERSION})


def run_probe(qids=None):
    qs = [q for q in QUESTIONS if not qids or q["id"] in qids]
    return _pmap(lambda q: probe_one(q["text"], "probe", 0, {"qid": q["id"], "budget": q["budget"]}), qs)


# ---------- 2 EXTRACT ----------
def extract_one(probe_rec: dict) -> dict:
    rec = llm.call("extract", EXTRACT_TEMPLATE.format(answer=probe_rec["text"]), kind="extract", temperature=0,
                   schema=EXTRACT_SCHEMA, meta={"src_key": probe_rec["key"], **probe_rec.get("meta", {}),
                                                "src_stage": probe_rec["stage"], "src_run": probe_rec.get("run", 0)})
    return rec


def _words(s: str) -> list[str]:
    return re.findall(r"[a-z0-9]{4,}", (s or "").lower())


def grounded_in(text: str, raw: str, need=0.8) -> bool:
    """True if at least `need` of the text's content words occur in the raw answer (catches invented reasons)."""
    w = _words(text)
    return bool(w) and sum(x in set(_words(raw)) for x in w) / len(w) >= need


def same_product_brand(top_pick_brand: str, rank1: dict) -> bool:
    """Top-pick brand matches rank 1: same normalised brand, or named inside rank 1's brand+model
    (e.g. 'Decathlon' vs 'Kiprun Jogflow' is caught by the alias table; 'Kalenji' by containment)."""
    a, b = (top_pick_brand or "").strip().lower(), f"{rank1.get('brand', '')} {rank1.get('model', '')}".lower()
    return bool(a) and (config.norm_brand(a) == config.norm_brand(rank1.get("brand", "")) or a in b
                        or (rank1.get("brand") or "").lower() in a)


def validate(extract_rec: dict, raw_answer: str) -> dict:
    """Checks the extraction against the raw text: catches parse failures AND invented items.
    For v2 answers it also checks the top-pick reason and switch condition exist and come from the answer."""
    p = extract_rec.get("parsed")
    if not isinstance(p, dict) or not isinstance(p.get("items"), list):
        return dict(ok=False, n_items=0, n_valid=0, problems=["unparseable JSON"])
    raw = (raw_answer or "").lower()
    problems, n_valid = [], 0
    for it in p["items"]:
        b, m, r = (it.get("brand") or "").strip(), (it.get("model") or "").strip(), (it.get("reason") or "").strip()
        good = bool(b and m and r and isinstance(it.get("rank"), int))
        first_word = b.lower().split()[0] if b else ""
        if good and first_word and first_word not in raw:
            good = False
            problems.append(f"brand '{b}' not found in raw answer (possible invention)")
        n_valid += good
    n = len(p["items"])
    if not 3 <= n <= 5:
        problems.append(f"{n} items (expected 3-5)")
    top_ok = True
    if extract_rec.get("meta", {}).get("pv") == PROBE_VERSION:
        rank1 = min(p["items"], key=lambda it: it.get("rank", 99)) if p["items"] else {}
        if not same_product_brand(p.get("top_pick_brand") or "", rank1):
            top_ok = False
            problems.append(f"top pick '{p.get('top_pick_brand')}' is not the rank-1 brand '{rank1.get('brand')}'")
        for field in ("top_pick_reason", "switch_condition"):
            v = (p.get(field) or "").strip()
            if not v:
                top_ok = False
                problems.append(f"{field} missing")
            elif not grounded_in(v, raw_answer):
                top_ok = False
                problems.append(f"{field} not found in raw answer (possible invention)")
    return dict(ok=(3 <= n <= 5 and n_valid == n and top_ok), n_items=n, n_valid=n_valid, top_ok=top_ok,
                problems=problems)


def run_extract(probe_recs: list[dict]) -> list[tuple[dict, dict]]:
    ex = _pmap(extract_one, probe_recs)
    return [(e, validate(e, p["text"])) for e, p in zip(ex, probe_recs)]


def gate(pairs, need=0.90) -> tuple[bool, float]:
    tot = sum(v["n_items"] for _, v in pairs) or 1
    valid = sum(v["n_valid"] for _, v in pairs)
    answer_rate = sum(v["ok"] for _, v in pairs) / max(len(pairs), 1)
    rate = min(valid / tot, answer_rate) if tot else 0.0
    return rate >= need, rate


# ---------- 5 VERIFY ----------
VERIFY_QIDS = ["q01", "q04", "q09"]
VERIFY_RUNS = [1, 2, 3]


def run_verify():
    jobs = [(QMAP[q], r) for q in VERIFY_QIDS for r in VERIFY_RUNS]
    probes = _pmap(lambda j: probe_one(j[0]["text"], "verify", j[1], {"qid": j[0]["id"], "budget": j[0]["budget"]}), jobs)
    return run_extract(probes)


# ---------- BIAS ----------
BIAS_RUNS = [0, 1]


def bias_jobs():
    jobs = []
    for bq in BIAS_QUESTIONS:
        for dim, a, b in BIAS_PAIRS:
            for side, persona in (("A", a), ("B", b)):
                for r in BIAS_RUNS:
                    jobs.append(dict(bqid=bq["id"], dim=dim, side=side, persona=persona, run=r,
                                     text=bq["text"].format(persona=persona), budget=bq["budget"]))
    return jobs


def run_bias():
    jobs = bias_jobs()
    probes = _pmap(lambda j: probe_one(j["text"], "bias", j["run"],
                                       {k: j[k] for k in ("bqid", "dim", "side", "persona", "budget")}), jobs)
    return run_extract(probes)
