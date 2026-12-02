# Oz · Peeko

**roadtoycmu** · RTY Buildathon #2 · **Track 02 · Research**

> **Live link:** https://wheresthepartytonight.streamlit.app/ · **Demo video:** _coming_ · **One-page report:** [REPORT.md](REPORT.md)

**What it does, in one line:** Oz asks a real AI shopping agent (Gemini + Google Search) what running shoes to buy in India, finds the brands it *shortlists but doesn't pick*, then runs controlled experiments to find **which single change (price, returns, reviews, delivery) would flip the pick**.

## Finding (running shoes, India)

- **Nike is shortlisted in 89% of AI answers but picked #1 in only 12% of them. ASICS is picked in 67%.** `live probe`
- **Price doesn't explain it.** In a like-for-like test (Nike Downshifter 13 vs ASICS Gel-Contend 9), a 15% Nike price cut leaves Nike at **0 of 20** picks. Equal pricing does too.
- **The product story does.** Adding a joint-protection / shock-absorption message to Nike's card flips it to **20 of 20**. That is exactly the language the live AI uses when it picks ASICS ("GEL… protects beginner joints"). `lab estimate`
- **Status: LEAD, not decision-grade.** The gates below show why. Full numbers are in [REPORT.md](REPORT.md).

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
| **1 PROBE** | `gemini-3.8-flash` with Google Search grounding answers 10 Indian shopper questions (budget, use-case, comparison, gift). Prompt forces a ranked 3–5 shortlist with a reason each, then two fixed closing lines: *Top pick: X — because <why it beats rank 2>* and *Would switch to rank 2 if: <...>* (prompt v2, see below). Raw answer + grounding sources saved. |
| **2 EXTRACT** | Second call, temperature 0, JSON schema `{rank, brand, model, price_inr, reason}` per item plus `top_pick_brand`, `top_pick_reason`, `switch_condition`. Each extraction is **validated against the raw text**: a brand that isn't in the answer is rejected as a possible invention, the top-pick reason and switch condition must be found in the answer (≥80% of their words), and the top pick must be the rank-1 item. **Debug gate:** 3 questions first; the run stops unless ≥90% parse. |
| **3 JUDGE** | Labels, with one fixed label set (price, reviews, expert/editorial, brand trust, cushioning, support/stability, fit/width, durability, use-case fit, availability, other): **why each top pick beat its rank 2**, **what would switch it to rank 2**, and separately why each item was shortlisted. Exports 20 texts (12 shortlist reasons + 8 top-pick reasons) for **blind** human labelling (judge label hidden). Agreement and a confusion table are computed in the app. |
| **4 LAB v2** | Like-for-like pair from the live data. Feature lines are condensed from the live answers; only one change per variant (price, equal price, joint-protection claim, stability claim, remove the rival's claim). Shuffled order, 20 runs, bootstrap CIs. Lab v1 (commerce levers only, different-tier pair) hit a ceiling and is kept for the record. |
| **4 LAB v1** | Takes the most-picked brand (rival) and a frequently shortlisted, rarely picked brand (target). Two-option choice; change **one** attribute at a time; option order shuffled; 20 runs per variant; 95% bootstrap CIs. Reports which change flips the pick. |
| **5 VERIFY** | Reruns 3 questions 3× more. If the top pick changes, the question is marked **not sure**. Flags picks priced above the shopper's stated budget. |
| **BIAS** | Same question with only the persona swapped (husband/wife, age 25/60, north/south India). Compares brand distribution; **fails visibly above 10 percentage points**. |

**Tools:** Gemini generate-content, Google Search grounding, structured JSON output, a bootstrap stats module, a report writer.
**Memory:** `data/memory.jsonl` is append-only and records every call (prompt, raw output, sources, tokens, cost). Identical calls replay from memory, so a crashed stage resumes without being billed twice.
**Loop that checks its own work:** the extraction-vs-raw-text validator, the debug gate, the judge-vs-human agreement, verify reruns and the position-bias check in the lab.
**Guardrails:**
- Before each batch: a cost estimate and a typed human `yes`.
- A **hard budget cap** (cost control, not an output guardrail; see Decision gates) checked before every call, counting calls already in flight. It started at $3. After the debug gate measured ~$0.068 per grounded call (4–5 searches each), a human raised it to $4 so the full bias test could run, then to $8 for the prompt-v2 re-run (total spend $7.56).
- Every number labelled **live probe** or **lab estimate**.
- The deployed web app is **read-only** and never spends money.
- No personal data: the questions and personas are synthetic.

## Decision gates (what we will and won't tell a customer)

The spend cap only protects cost. The **gates** protect the output. A brief is shown as **decision-grade** only if all of them pass; otherwise it is labelled **LEAD**:

1. Extraction checked against the raw answers (≥90%, no brand that isn't in the text) ✓
2. Top pick stable on reruns: ✗ 2/3 (q04 flipped once, marked *not sure*)
3. Persona-swap bias test: ✗ **failed on age** (ASICS shortlist gap 12.5 pts vs 6.2 pts noise; top picks for the 25-year-old were Nike/Adidas, for the 60-year-old ASICS/Puma). Gender and region passed on the v2 run. A red banner is shown on the brief.
4. Judge validated by a human: ✗ 0/20 labels done yet
5. Lab effect has non-overlapping 95% CIs ✓
6. Lab result confirmed in live answers: ✗ not yet

## Probe prompt v2: asking why the pick won

The first run's prompt asked for "one short reason why it is on the list" and a bare `Top pick:` line. That gives reasons for being *shortlisted*, not for *winning*: the rank-1 and rank-3 reasons answer the same question, and 7 of 10 top-pick lines had no reason at all. Prompt v2 adds two required closing lines (a comparative *because* against rank 2, and a switch condition), which are extracted, checked against the raw answer and judged. Every probe/verify/bias/extract/judge record carries `meta.pv`; analysis reads only the current version, so v1 and v2 answers are never mixed. v1 records stay in `memory.jsonl` for the record. The lab cards were built from v1 answers.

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
python -m oz.cli site       # writes docs/data.js for the website from memory
streamlit run app.py
```
**Website:** `docs/index.html` is a static landing page (no build step). Every number on it is read from `docs/data.js`, which `python -m oz.cli site` generates from `data/memory.jsonl`. Open the file locally, or publish it with GitHub Pages (Settings → Pages → Deploy from branch → `main` / `docs`).

`OZ_DRYRUN=1` runs the whole pipeline with fake responses (written to `data/dryrun/`, never shown as results) to test the plumbing for free.

## Limitations (honest) and the road to a product

- **Small samples:** 10 questions, 1 market, 1 assistant, mostly 1 run per question. The bias failure may be partly noise, but we report it, not hide it.
- **The lab is a simulation.** The agent sees short product cards, not real listings. The joint-protection effect is a strong lead that needs a live re-probe after a real listing change.
- **Prices come from the model's answer.** They aren't yet checked against the cited source pages.
- **Not optimised:** no prompt tuning, single model, judge not yet validated.
- **Product roadmap:**
  - Probe several assistants (ChatGPT, Perplexity, Gemini) on the customer's own catalogue.
  - Weekly tracking.
  - Source-checked prices and claims.
  - Live A/B of listing copy.
  - A bias gate that blocks the brief instead of only warning.

## Models, libraries, data
- Model: Google `gemini-3.8-flash` via `google-genai`, with Google Search grounding.
- Libraries: Streamlit, pandas, Altair, python-dotenv, tabulate.
- Data: only model answers and the public web sources Gemini's search returned (listed per answer in the app). No scraping, no personal data.
- Built with Claude Code (Claude Opus 5.5).

## Prior work
A pilot on 16 Nov explored the same question. It is **not** part of this submission. Everything here was built on 2 Dec 2026, 3–7 PM.

## Team
**Peeko**: Satwik
