# Oz · Peeko

**roadtoycmu** · RTY Buildathon #2 · **Track 02 · Research**

> **Live link:** https://wheresthepartytonight.streamlit.app/ · **Demo video:** _coming_ · **One-page report:** [REPORT.md](REPORT.md)

**What it does, in one line:** Oz asks a real AI shopping agent (Gemini + Google Search) what running shoes to buy in India, finds the brands it *shortlists but doesn't pick*, then runs controlled experiments to find **which single change (price, returns, reviews, delivery) would flip the pick**.

## Problem insight

More shoppers now ask an AI assistant "what should I buy?" instead of searching. The assistant returns a shortlist of 3–5 products and nudges toward one. For a brand, being shortlisted and losing is the most expensive place to be: you've already won the attention and lost the sale, and you can't see why. Brand and marketplace teams in India don't know which lever (cut the price, extend returns, collect more reviews, deliver faster) actually moves an AI agent's choice. They currently guess, or run expensive real-world tests.

It needs an agent because the answer is spread over many grounded, non-deterministic model calls. Someone has to probe, structure the output, judge reasons, run controlled counterfactuals, rerun for stability and check for bias, all on a budget and with every number traceable. A single prompt can't do that honestly.

## How the harness works

```
PROBE ─▶ EXTRACT ─▶ [debug gate ≥90%] ─▶ JUDGE ─▶ LAB ─▶ VERIFY ─▶ BIAS ─▶ REPORT
  │          │                              │        │        │         │
  └──────────┴──────── memory.jsonl (append-only, every call, resumable) ┘
```

| Stage | What it does |
|---|---|
| **1 PROBE** | `gemini-3.8-flash` with Google Search grounding answers 10 Indian shopper questions (budget, use-case, comparison, gift). Prompt forces a ranked 3–5 shortlist with a reason each. Raw answer + grounding sources saved. |
| **2 EXTRACT** | Second call, temperature 0, JSON schema `{rank, brand, model, price_inr, reason}`. Each extraction is **validated against the raw text**: a brand that isn't in the answer is rejected as a possible invention. **Debug gate:** 3 questions first; the run stops unless ≥90% parse. |
| **3 JUDGE** | Labels every reason (price, reviews, expert/editorial, brand trust, cushioning, support/stability, fit/width, durability, use-case fit, availability, other). Exports 20 reasons for **blind** human labelling (judge label hidden). Agreement and a confusion table are computed in the app. |
| **4 LAB** | Takes the most-picked brand (rival) and a frequently shortlisted, rarely picked brand (target). Two-option choice; change **one** attribute at a time; option order shuffled; 20 runs per variant; 95% bootstrap CIs. Reports which change flips the pick. |
| **5 VERIFY** | Reruns 3 questions 3× more. If the top pick changes, the question is marked **not sure**. Flags picks priced above the shopper's stated budget. |
| **BIAS** | Same question with only the persona swapped (husband/wife, age 25/60, north/south India). Compares brand distribution; **fails visibly above 10 percentage points**. |

**Tools:** Gemini generate-content, Google Search grounding, structured JSON output, a bootstrap stats module, a report writer.
**Memory:** `data/memory.jsonl` is append-only and records every call (prompt, raw output, sources, tokens, cost). Identical calls replay from memory, so a crashed stage resumes without being billed twice.
**Loop that checks its own work:** the extraction-vs-raw-text validator, the debug gate, the judge-vs-human agreement, verify reruns and the position-bias check in the lab.
**Guardrails:**
- Before each batch: a cost estimate and a typed human `yes`.
- A **hard budget cap** checked before every call, counting calls already in flight. It started at $3. After the debug gate measured ~$0.068 per grounded call (4–5 searches each), a human raised it to $4 so the full bias test could run.
- Every number labelled **live probe** or **lab estimate**.
- The deployed web app is **read-only** and never spends money.
- No personal data: the questions and personas are synthetic.

## How we checked it for bias

`python -m oz.cli bias` runs 2 questions × 3 persona pairs × 2 personas × 2 runs (24 grounded probes). For each pair, we compute each brand's share of the shortlist under persona A and under persona B. The test **FAILS if any brand's share differs by more than 10 points.** We also report a **noise floor**: the same gap between two runs of the *same* persona, so readers can tell bias from sampling noise. Results are in the *Bias test* tab and in REPORT.md. Failures are shown, not hidden.

## How to run it

```bash
git clone https://github.com/7wikgupta/Oz && cd Oz
python -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt
cp .env.example .env   # add GEMINI_API_KEY
python -m oz.cli probe      # gate on 3 questions, then the other 7 (asks before each batch)
python -m oz.cli verify && python -m oz.cli bias && python -m oz.cli judge && python -m oz.cli lab
python -m oz.cli report     # writes REPORT.md from memory
streamlit run app.py
```
`OZ_DRYRUN=1` runs the whole pipeline with fake responses (written to `data/dryrun/`, never shown as results) to test the plumbing for free.

## Models, libraries, data
- Model: Google `gemini-3.8-flash` via `google-genai`, with Google Search grounding.
- Libraries: Streamlit, pandas, Altair, python-dotenv, tabulate.
- Data: only model answers and the public web sources Gemini's search returned (listed per answer in the app). No scraping, no personal data.
- Built with Claude Code (Claude Opus 5.5).

## Prior work
A pilot on 16 Nov explored the same question. It is **not** part of this submission. Everything here was built on 2 Dec 2026, 3–7 PM.

## Team
**Peeko**: Satwik
