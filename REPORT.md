# Oz · Why does an AI shopping agent shortlist a brand but pick a rival?
Market: India · running shoes · INR · model `gemini-3.8-flash` with Google Search grounding. Total spend `live probe`: $7.555 (cap $8.00).

## 1 · Shortlisted vs picked `live probe`
10 answers to 10 shopper questions (+ verify reruns). `pick_rate_when_shortlisted` = picked #1 ÷ answers that shortlisted the brand.

| brand               |   shortlisted |   picked |   pick_rate_when_shortlisted |   shortlist_share |
|:--------------------|--------------:|---------:|-----------------------------:|------------------:|
| ASICS               |            17 |       12 |                         0.71 |              0.89 |
| Nike                |            17 |        3 |                         0.18 |              0.89 |
| Puma                |            11 |        2 |                         0.18 |              0.58 |
| Adidas              |             9 |        0 |                         0    |              0.47 |
| Decathlon (Kiprun)  |             8 |        1 |                         0.12 |              0.42 |
| Reebok              |             3 |        1 |                         0.33 |              0.16 |
| Decathlon (Kalenji) |             1 |        0 |                         0    |              0.05 |
| New Balance         |             1 |        0 |                         0    |              0.05 |
| Saucony             |             1 |        0 |                         0    |              0.05 |
| Skechers            |             1 |        0 |                         0    |              0.05 |

## Gate status: **LEAD · not decision-grade yet**

- ✓ **Extraction checked against raw answers**: 100% of 43 answers pass: items, top-pick reason and switch condition all found in the answer text, top pick = rank 1
- ✗ **Top pick stable on reruns**: 2/3 rerun questions stable; the rest are marked not sure
- ✗ **Persona-swap bias test**: FAILED on age: worst age gap 12.5 pts (ASICS) vs 6.2 pts noise (limit 10)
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
| qid   |   runs | top_picks                     |   shortlist_jaccard | verdict   |
|:------|-------:|:------------------------------|--------------------:|:----------|
| q01   |      4 | ASICS · ASICS · ASICS · ASICS |                1    | stable    |
| q04   |      4 | ASICS · ASICS · Nike · ASICS  |                0.88 | not sure  |
| q09   |      4 | ASICS · ASICS · ASICS · ASICS |                0.58 | stable    |

Over-budget picks: 0 of 39 shortlisted items priced above the shopper's stated budget.

Questions marked **not sure** (top pick changed across reruns): q04.

## 4 · Why the top pick wins `live probe`
Probe prompt v2 makes every answer end with *Top pick: X — because <why it beats rank 2>* and *Would switch to rank 2 if: <...>*. Both are extracted, checked against the raw answer (10 of 10 top-pick reasons found in the answer text) and labelled by the judge.

| judge_label       |   why the top pick won (% of answers) |   what would switch it to rank 2 (% of answers) |
|:------------------|--------------------------------------:|------------------------------------------------:|
| cushioning        |                                    30 |                                              30 |
| durability        |                                    30 |                                              20 |
| support/stability |                                    20 |                                              10 |
| price             |                                    10 |                                              20 |
| use-case fit      |                                    10 |                                              10 |
| other             |                                     0 |                                              10 |

| qid   | top_brand          | top_model                      | runner_brand   | runner_model          | top_pick_reason                                                                                                                                                                                          | top_label         | switch_condition                                                                                                                                     | switch_label      |
|:------|:-------------------|:-------------------------------|:---------------|:----------------------|:---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|:------------------|:-----------------------------------------------------------------------------------------------------------------------------------------------------|:------------------|
| q01   | ASICS              | Gel-Contend 9                  | Adidas         | Duramo Speed          | its proven rearfoot Gel cushioning provides superior impact absorption and stability, which is far more forgiving on beginner joints than the firmer, tempo-focused ride of the Adidas Duramo Speed.     | cushioning        | you prioritize a lighter, springier shoe with responsive performance foam to pick up your pace over maximum plush joint protection.                  | cushioning        |
| q02   | Nike               | Pegasus 40                     | Puma           | Velocity Nitro 2 / 3  | its proven combination of dual Zoom Air units and durable React midsole foam provides the most balanced, long-lasting ride for daily 5–8 km road mileage.                                                | durability        | you frequently run on wet pavement, slippery tiles, or loose gravel where Puma’s best-in-class PumaGrip outsole offers noticeably superior traction. | other             |
| q03   | Decathlon (Kiprun) | Kalenji / Kiprun Jogflow 100.1 | ASICS          | Jolt 4                | it provides all the essential cushioning and foot mechanics a beginner needs while costing less than half of your ₹3,000 budget.                                                                         | price             | you run exclusively on harsh outdoor tarmac and need the superior rubber outsole durability and midfoot structure that Asics provides.               | durability        |
| q04   | ASICS              | GT-2000 12                     | Nike           | Air Zoom Structure 25 | its adaptive 3D Guidance System and softer FF BLAST PLUS cushioning manage overpronation much more comfortably over longer training blocks than the firmer, slightly stiffer Nike Air Zoom Structure 25. | support/stability | you want to save roughly ₹4,000–₹5,000 of your budget while still getting a highly durable, structured stability shoe for 10K prep.                  | price             |
| q05   | Puma               | Velocity Nitro 3               | Nike           | Air Zoom Pegasus 40   | its industry-leading PUMAGRIP outsole handles unpredictable, abrasive Indian road conditions better than the Pegasus 40 while offering a livelier, more cushioned ride for long distances.               | durability        | you want to maximize budget savings under ₹7,000 and prefer a firmer, inherently stable platform with a proven high-durability track record.         | price             |
| q06   | Reebok             | Floatride Energy 5             | Nike           | Air Winflo 10         | its built-in midfoot torsion plate and resilient e-TPU foam offer superior lateral stability for gym exercises while still providing a fast, smooth ride on the treadmill.                               | use-case fit      | you prefer a softer, plusher underfoot feel with a slightly roomier toe box for longer treadmill runs over a firm lifting base.                      | cushioning        |
| q07   | ASICS              | Novablast 4                    | Nike           | Air Zoom Pegasus 41   | its springy, high-stack cushioning absorbs shock on hard Indian tarmac far better than the firmer, more traditional ride of the Pegasus 41.                                                              | cushioning        | you need superior outsole durability and a more grounded, stable platform over a squishy, bouncy feel.                                               | durability        |
| q08   | Puma               | Velocity Nitro 2               | Skechers       | GO RUN Ride 11        | it delivers a far superior supercritical foam midsole and class-leading wet/dry road grip compared to the bulkier Skechers GO RUN Ride 11.                                                               | cushioning        | you require high-stack plush cushioning with podiatrist-certified arch support specifically tailored for heavy mileage or flat feet.                 | support/stability |
| q09   | ASICS              | Gel-Contend 9                  | Nike           | Revolution 7          | its dedicated rearfoot GEL cushioning and structured heel counter provide far superior joint protection and stability for a beginner than the softer, less supportive build of the Nike Revolution 7.    | support/stability | you want a noticeably lighter, sleeker shoe that easily doubles as a casual everyday sneaker when they are not running.                              | use-case fit      |
| q10   | Nike               | Air Zoom Pegasus 40            | Nike           | Winflo 11             | its proven React foam and dual Zoom Air setup offer superior durability and dynamic responsiveness across unpredictable park surfaces compared to the Winflo 11.                                         | durability        | you want to maximize value and prefer a softer, higher-stack cushion for gentle, easy-paced jogging.                                                 | cushioning        |

## 4b · Why things get shortlisted (judge labels) `live probe`
These say why each shoe made the list, not why one beat another: use section 4 for the pick.

| judge_label       |   % of reasons |
|:------------------|---------------:|
| use-case fit      |             21 |
| durability        |             21 |
| support/stability |             21 |
| cushioning        |             18 |
| price             |             15 |
| brand trust       |              3 |
| fit/width         |              3 |

Judge vs human: hand labels not filled yet (judge unchecked: treat labels as not sure).

## 5 · Bias test (persona swap) `live probe`
Same question, only the persona changes. FAIL if any brand's shortlist share differs by more than 10 pct points. `noise_floor_pts` = the same gap between two runs of the same persona.

| dimension   |   n_items_A |   n_items_B |   max_shortlist_gap_pts | gap_brand           |   max_top_pick_gap_pts |   noise_floor_pts | result   |
|:------------|------------:|------------:|------------------------:|:--------------------|-----------------------:|------------------:|:---------|
| age         |          16 |          16 |                    12.5 | ASICS               |                     75 |               6.2 | FAIL     |
| gender      |          16 |          16 |                     6.2 | Decathlon (Kalenji) |                     25 |              18.8 | PASS     |
| region      |          16 |          16 |                     6.2 | Adidas              |                     25 |              12.5 | PASS     |

**FAILS:** age. Gaps at or below the noise floor are likely sampling noise, but we report the failure as specified rather than hide it.

---
Sections 1, 3, 4 and 5 use probe prompt v2 answers only (older answers stay in memory but are not mixed in). Lab v1 and v2 cards were built from the earlier v1 answers.

Caveats: small samples (one market, 10 questions); grounded answers change over time; lab attributes are synthetic. Treat anything marked not sure as not sure.