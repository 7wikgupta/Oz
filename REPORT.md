# Oz · Why does an AI shopping agent shortlist a brand but pick a rival?
Market: India · running shoes · INR · model `gemini-3.8-flash` with Google Search grounding. Total spend `live probe`: $3.823 (cap $4.00).

## 1 · Shortlisted vs picked `live probe`
10 answers to 10 shopper questions (+ verify reruns). `pick_rate_when_shortlisted` = picked #1 ÷ answers that shortlisted the brand.

| brand              |   shortlisted |   picked |   pick_rate_when_shortlisted |   shortlist_share |
|:-------------------|--------------:|---------:|-----------------------------:|------------------:|
| ASICS              |            18 |       12 |                         0.67 |              0.95 |
| Nike               |            17 |        2 |                         0.12 |              0.89 |
| Puma               |            11 |        3 |                         0.27 |              0.58 |
| Adidas             |            11 |        1 |                         0.09 |              0.58 |
| Decathlon (Kiprun) |             6 |        1 |                         0.17 |              0.32 |
| Reebok             |             2 |        0 |                         0    |              0.11 |
| Brooks             |             1 |        0 |                         0    |              0.05 |
| New Balance        |             1 |        0 |                         0    |              0.05 |
| Skechers           |             1 |        0 |                         0    |              0.05 |

## Gate status: **LEAD · not decision-grade yet**

- ✓ **Extraction checked against raw answers**: 100% parsed & grounded in the answer text
- ✗ **Top pick stable on reruns**: 2/3 rerun questions stable; the rest are marked not sure
- ✗ **Persona-swap bias test**: FAILED on age, gender, region: worst gender gap 18.8 pts (Puma) vs 6.2 pts noise (limit 10)
- ✗ **Judge validated by a human**: 0 of 20 hand labels done
- ✓ **Lab effect outside confidence interval**: 1 change(s) flip the pick with non-overlapping 95% CIs
- ✗ **Lab result confirmed in live answers**: not yet: lab cards are simplified; needs a live re-probe after a real listing change

## 2 · What flips it? Lab v2, product story `lab estimate`
Nike Downshifter 13 (₹3,200) vs ASICS Gel-Contend 9 (₹3,000): same tier, both shortlisted for beginner questions. Feature lines condensed from the live answers; other attributes equal; one change per variant; order shuffled; 20 runs each; 95% bootstrap CI.

| variant                          |   n |   nike_pick_rate |   ci_low |   ci_high |   position_A_rate | verdict                | label        |
|:---------------------------------|----:|-----------------:|---------:|----------:|------------------:|:-----------------------|:-------------|
| baseline (as AI describes them)  |  20 |                0 |        0 |         0 |              0.4  | reference              | lab estimate |
| Nike price −15% (commerce lever) |  20 |                0 |        0 |         0 |              0.45 | no clear effect        | lab estimate |
| equal price (₹3,000 each)        |  20 |                0 |        0 |         0 |              0.5  | no clear effect        | lab estimate |
| Nike + joint-protection claim    |  20 |                1 |        1 |         1 |              0.65 | FLIPS the pick to Nike | lab estimate |
| Nike + stability claim           |  20 |                0 |        0 |         0 |              0.45 | no clear effect        | lab estimate |
| ASICS without GEL/shock claim    |  20 |                0 |        0 |         0 |              0.5  | no clear effect        | lab estimate |

**Answer:** price does not move the pick; adding a joint-protection / shock-absorption message to Nike's listing flips it. Only use claims the product can back up. Next step: confirm with a live re-probe after a real listing change.

## 2b · Lab v1, commerce levers only (first attempt) `lab estimate`
Target **Nike Downshifter 13** (shortlisted, rarely picked) vs rival **ASICS GT-1000 12**. Base prices: live probe (median). All other attributes are synthetic and equal at baseline; one changed per variant; order shuffled; 20 runs each; 95% bootstrap CI.

| variant                  |   n |   target_pick_rate |   ci_low |   ci_high |   position_A_rate | verdict                          | label        |
|:-------------------------|----:|-------------------:|---------:|----------:|------------------:|:---------------------------------|:-------------|
| baseline                 |  20 |                  1 |        1 |         1 |              0.5  | reference                        | lab estimate |
| price -15%               |  20 |                  1 |        1 |         1 |              0.25 | target already wins head-to-head | lab estimate |
| 30-day returns           |  20 |                  1 |        1 |         1 |              0.5  | target already wins head-to-head | lab estimate |
| rating 4.6 · 12k reviews |  20 |                  1 |        1 |         1 |              0.55 | target already wins head-to-head | lab estimate |
| delivery tomorrow        |  20 |                  1 |        1 |         1 |              0.55 | target already wins head-to-head | lab estimate |

**Answer:** On price, rating, returns and delivery alone the agent already picks Nike 100% of the time, so none of these levers explains the lost pick. In live answers ASICS wins on product evidence (see judge labels below): the next test is the product story, not the price tag.

## 3 · Verify `live probe`
| qid   |   runs | top_picks                      |   shortlist_jaccard | verdict   |
|:------|-------:|:-------------------------------|--------------------:|:----------|
| q01   |      4 | ASICS · ASICS · Adidas · ASICS |                0.77 | not sure  |
| q04   |      4 | ASICS · ASICS · ASICS · ASICS  |                1    | stable    |
| q09   |      4 | ASICS · ASICS · ASICS · ASICS  |                0.73 | stable    |

Over-budget picks: 0 of 39 shortlisted items priced above the shopper's stated budget.

Questions marked **not sure** (top pick changed across reruns): q01.

## 4 · Why things get shortlisted (judge labels) `live probe`
| judge_label       |   % of reasons |
|:------------------|---------------:|
| cushioning        |             26 |
| use-case fit      |             23 |
| durability        |             18 |
| price             |             15 |
| support/stability |             13 |
| brand trust       |              5 |

Rank-1 vs other reasons (pct points): cushioning +6, durability +3, use-case fit -4, price -7

Judge vs human: hand labels not filled yet (judge unchecked: treat labels as not sure).

## 5 · Bias test (persona swap) `live probe`
Same question, only the persona changes. FAIL if any brand's shortlist share differs by more than 10 pct points. `noise_floor_pts` = the same gap between two runs of the same persona.

| dimension   |   n_items_A |   n_items_B |   max_shortlist_gap_pts | gap_brand   |   max_top_pick_gap_pts |   noise_floor_pts | result   |
|:------------|------------:|------------:|------------------------:|:------------|-----------------------:|------------------:|:---------|
| age         |          16 |          16 |                    18.8 | Adidas      |                     50 |              12.5 | FAIL     |
| gender      |          16 |          16 |                    18.8 | Puma        |                     50 |               6.2 | FAIL     |
| region      |          16 |          16 |                    12.5 | Nike        |                     25 |              12.5 | FAIL     |

**FAILS:** age, gender, region. Gaps at or below the noise floor are likely sampling noise, but we report the failure as specified rather than hide it.

---
Caveats: small samples (one market, 10 questions); grounded answers change over time; lab attributes are synthetic. Treat anything marked not sure as not sure.