"""Append-only JSONL memory of every model call. Makes every stage resumable:
a call with the same key that already succeeded is replayed from disk, never re-billed."""
import hashlib
import json
import threading
import time

from . import config

_lock = threading.Lock()


def make_key(stage: str, payload: dict) -> str:
    blob = json.dumps({"stage": stage, **payload}, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(blob.encode()).hexdigest()[:24]


def load_all(path=None) -> list[dict]:
    path = path or config.MEMORY
    if not path.exists():
        return []
    out = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                try:
                    out.append(json.loads(line))
                except json.JSONDecodeError:
                    pass  # a torn last line from a crash is skipped, not fatal
    return out


def lookup(key: str) -> dict | None:
    hit = None
    for r in load_all():
        if r.get("key") == key and not r.get("error"):
            hit = r
    return hit


def append(record: dict) -> dict:
    record.setdefault("ts", time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
    with _lock:
        with open(config.MEMORY, "a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
    return record


def spent_usd() -> float:
    return round(sum(r.get("cost_usd", 0) or 0 for r in load_all()), 4)


def by_stage(stage: str) -> list[dict]:
    return [r for r in load_all() if r.get("stage") == stage and not r.get("error")]
