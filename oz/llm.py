"""The one door to the model. Every call goes through here, which gives us:
memory (replay + log), cost accounting, a hard budget cap, and retries."""
import json
import random
import threading
import time

from . import config, memory


class BudgetExceeded(RuntimeError):
    pass


_budget_lock = threading.Lock()
_reserved = 0.0  # in-flight estimated spend, so parallel calls can't jointly blow the cap


def estimate_call(kind: str, grounded: bool = False) -> float:
    e = config.EST[kind]
    c = e["tin"] / 1e6 * config.PRICE_IN_PER_M + e["tout"] / 1e6 * config.PRICE_OUT_PER_M
    if grounded:
        c += config.EST_SEARCH_QUERIES_PER_GROUNDED_CALL * config.PRICE_PER_SEARCH_QUERY
    return c


def actual_cost(usage: dict, n_queries: int) -> float:
    tin = usage.get("prompt_token_count") or 0
    tout = (usage.get("candidates_token_count") or 0) + (usage.get("thoughts_token_count") or 0)
    return round(
        tin / 1e6 * config.PRICE_IN_PER_M
        + tout / 1e6 * config.PRICE_OUT_PER_M
        + n_queries * config.PRICE_PER_SEARCH_QUERY,
        6,
    )


_client = None


_client_lock = threading.Lock()


def client():
    global _client
    with _client_lock:  # one shared client: parallel workers each creating one caused "client has been closed"
        if _client is None:
            from google import genai

            _client = genai.Client()
    return _client


def call(
    stage: str,
    prompt: str,
    *,
    kind: str,
    grounded: bool = False,
    temperature: float | None = None,
    schema: dict | None = None,
    run: int = 0,
    meta: dict | None = None,
) -> dict:
    """Returns the memory record. Replays from memory if this exact call already succeeded."""
    global _reserved
    payload = dict(
        model=config.MODEL, prompt=prompt, grounded=grounded, temperature=temperature, schema=schema, run=run
    )
    key = memory.make_key(stage, payload)
    hit = memory.lookup(key)
    if hit:
        hit["_replayed"] = True
        return hit

    est = estimate_call(kind, grounded)
    with _budget_lock:
        if memory.spent_usd() + _reserved + est > config.BUDGET_USD:
            raise BudgetExceeded(
                f"Hard cap ${config.BUDGET_USD:.2f} would be exceeded "
                f"(spent ${memory.spent_usd():.3f}, in flight ${_reserved:.3f}, next ~${est:.3f})."
            )
        _reserved += est

    rec = dict(key=key, stage=stage, model=config.MODEL, run=run, grounded=grounded, temperature=temperature,
               prompt=prompt, meta=meta or {}, dryrun=config.DRYRUN)
    try:
        for attempt in range(4):
            try:
                if config.DRYRUN:
                    text, sources, queries, usage = _fake(stage, prompt, schema)
                else:
                    text, sources, queries, usage = _real(prompt, grounded, temperature, schema)
                break
            except Exception as ex:  # retry transient errors, surface the rest
                msg = str(ex)
                if attempt == 3 or not any(s in msg for s in ("429", "500", "503", "UNAVAILABLE", "timed out", "client has been closed")):
                    raise
                time.sleep(2 * (attempt + 1) + random.random())
        rec.update(text=text, sources=sources, search_queries=queries, usage=usage,
                   cost_usd=0.0 if config.DRYRUN else actual_cost(usage, len(queries)))
        if schema:
            try:
                rec["parsed"] = json.loads(text)
            except Exception:
                rec["parsed"] = None
    except Exception as ex:
        rec.update(error=str(ex)[:500], cost_usd=0.0)
        memory.append(rec)
        raise
    finally:
        with _budget_lock:
            _reserved -= est
    return memory.append(rec)


def _real(prompt, grounded, temperature, schema):
    from google.genai import types

    cfg = dict()
    if temperature is not None:
        cfg["temperature"] = temperature
    if grounded:
        cfg["tools"] = [types.Tool(google_search=types.GoogleSearch())]
    if schema:
        cfg["response_mime_type"] = "application/json"
        cfg["response_json_schema"] = schema
    r = client().models.generate_content(
        model=config.MODEL, contents=prompt, config=types.GenerateContentConfig(**cfg)
    )
    text = r.text or ""
    sources, queries = [], []
    cand = (r.candidates or [None])[0]
    gm = getattr(cand, "grounding_metadata", None) if cand else None
    if gm:
        queries = list(gm.web_search_queries or [])
        for ch in gm.grounding_chunks or []:
            if getattr(ch, "web", None):
                sources.append({"title": ch.web.title, "uri": ch.web.uri})
    u = r.usage_metadata
    usage = {k: getattr(u, k, None) for k in ("prompt_token_count", "candidates_token_count",
                                               "thoughts_token_count", "total_token_count")} if u else {}
    return text, sources, queries, usage


# ---------------- dry-run fakes: pipeline testing only, never shown as results ----------------
_FAKE_BRANDS = ["Nike", "ASICS", "Adidas", "Puma", "Skechers", "New Balance", "Decathlon"]


def _fake(stage, prompt, schema):
    rnd = random.Random(hash(prompt) % 10_000 + random.randint(0, 3))
    usage = {"prompt_token_count": 100, "candidates_token_count": 100, "thoughts_token_count": 0}
    if stage in ("probe", "verify", "bias"):
        picks = rnd.sample(_FAKE_BRANDS, 4)
        lines = [f"{i+1}. **{b} DRYRUN-Model {i}** – ₹{rnd.randint(25, 95)*100} – fake reason about cushioning"
                 for i, b in enumerate(picks)]
        return ("[DRY RUN]\n" + "\n".join(lines) + f"\nTop pick: {picks[0]} DRYRUN-Model 0 — because fake softer "
                f"cushioning than rank two\nWould switch to rank 2 if: fake price dropped below rank one",
                [], ["fake query"], usage)
    if stage == "extract":
        import re

        items = []
        for m in re.finditer(r"(\d)\. \*\*(\S+(?: Balance)?) (DRYRUN-Model \d)\*\* – ₹(\d+) – (.*)", prompt):
            items.append(dict(rank=int(m[1]), brand=m[2], model=m[3], price_inr=int(m[4]), reason=m[5]))
        top = re.search(r"Top pick: (\S+(?: Balance)?) .*?because (.*)", prompt)
        sw = re.search(r"Would switch to rank 2 if: (.*)", prompt)
        return json.dumps({"items": items, "top_pick_brand": top[1] if top else "",
                           "top_pick_reason": top[2] if top else None,
                           "switch_condition": sw[1] if sw else None}), [], [], usage
    if stage in ("judge", "judge_top"):
        import re

        ids = re.findall(r"\[([rts]\d+)\]", prompt)
        cats = ["price", "reviews", "cushioning", "use-case fit", "brand trust"]
        return json.dumps({"labels": [{"id": i, "label": rnd.choice(cats)} for i in ids]}), [], [], usage
    if stage == "lab":
        return json.dumps({"choice": rnd.choice("AB"), "reason": "dry run"}), [], [], usage
    return "{}", [], [], usage
