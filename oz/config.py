"""Central config. Prices are ASSUMPTIONS used only for pre-batch estimates and the hard cap."""
import os
from pathlib import Path

try:
    from dotenv import load_dotenv

    load_dotenv()  # repo .env (gitignored)
    load_dotenv(Path(__file__).resolve().parents[2] / ".env")  # parent folder .env
except Exception:
    pass

ROOT = Path(__file__).resolve().parents[1]
DRYRUN = os.getenv("OZ_DRYRUN") == "1"
DATA = ROOT / "data" / ("dryrun" if DRYRUN else "")
DATA.mkdir(parents=True, exist_ok=True)
MEMORY = DATA / "memory.jsonl"

MODEL = os.getenv("OZ_MODEL", "gemini-3.8-flash")
BUDGET_USD = float(os.getenv("OZ_BUDGET_USD", "8.0"))  # raised from $4 by a human for the v2 re-probe

# --- Cost assumptions (USD). Deliberately pessimistic; actual usage is logged per call. ---
PRICE_IN_PER_M = 0.50  # input tokens
PRICE_OUT_PER_M = 3.00  # output + thinking tokens
PRICE_PER_SEARCH_QUERY = 0.014  # Google Search grounding, per query issued
EST_SEARCH_QUERIES_PER_GROUNDED_CALL = 3

# rough per-call estimates for planning a batch
EST = {
    "grounded": dict(tin=3100, tout=3300),  # probe + its extraction call
    "extract": dict(tin=2500, tout=800),
    "judge": dict(tin=3000, tout=1500),
    "lab": dict(tin=600, tout=600),
}

BRAND_ALIASES = {
    "new balance": "New Balance",
    "nb": "New Balance",
    "asics": "ASICS",
    "nike": "Nike",
    "adidas": "Adidas",
    "puma": "Puma",
    "skechers": "Skechers",
    "brooks": "Brooks",
    "hoka": "HOKA",
    "hoka one one": "HOKA",
    "saucony": "Saucony",
    "reebok": "Reebok",
    "under armour": "Under Armour",
    "on": "On",
    "on running": "On",
    "decathlon": "Decathlon (Kiprun)",
    "kiprun": "Decathlon (Kiprun)",
    "kalenji": "Decathlon (Kalenji)",
    "decathlon kalenji": "Decathlon (Kalenji)",
    "decathlon kiprun": "Decathlon (Kiprun)",
    "campus": "Campus",
    "asian": "Asian",
    "red tape": "Red Tape",
    "sparx": "Sparx",
    "mizuno": "Mizuno",
    "li-ning": "Li-Ning",
    "li ning": "Li-Ning",
    "361": "361°",
    "361°": "361°",
}


def norm_brand(b: str) -> str:
    k = (b or "").strip().lower()
    return BRAND_ALIASES.get(k, (b or "").strip().title() or "Unknown")
