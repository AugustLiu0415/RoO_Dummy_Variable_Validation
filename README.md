# RoO_Dummy_Variable_Validation

This repository documents how the rules-of-origin (RoO) **input → output dummy variable (DV)** is coded and validated
for 121 preferential trade agreements (PTAs). The DV is used in the paper *The Political Origins of Rules of Origin*
by In Song Kim and Hao Zhang. For every restricted-input → output pair at HS6 in an agreement's product-specific rules,
DV = 1 if the input can be used to make the output and DV = 0 if it clearly cannot.

Pairs are coded by two independent AI coders from different model families (Claude and Codex) under rules set by
Professor Hao Zhang. Their codes are combined by script, conventions are applied by rule, one-sided 1s are screened,
and samples are audited. All codes are AI-assisted; they are not expert hand-coding.

**Data are not in this repository.** The RoO pair lists belong to Professor Zhang, and the coded `.dta` files are
delivered to him directly. This repository holds the workflow, the decision rule, the prompts and the scripts.

## Current status (26 December 2026)

All 121 agreements are coded: 17,550,106 input → output records after pairs with incorrect HS codes were dropped.
Pooled over all records, DV = 1 for 60.2%, and 16.5% of all records are 1 + uncertain. All 121 agreements are final;
the final files of NAFTA and BOL_MEX were generated on 26 December. Detailed counts: [`docs/RESULTS_2026_12_25.md`](docs/RESULTS_2026_12_25.md).

| Batch | Agreements | Records | DV = 1 | 1 + uncertain | Status |
|---|---:|---:|---:|---:|---|
| PTA 1–5 | 5 | 1,099,319 | 65.0% | 7.4% | Final |
| PTA 6–10 | 5 | 1,170,437 | 68.8% | 10.6% | Final |
| PTA 11–15 | 5 | 136,392 | 46.3% | 19.2% | Final; audited (303 pairs) |
| Round 1, Run 1 | 35 | 2,501,185 | 65.4% | 10.9% | Final |
| Round 1, Run 2 | 35 | 3,169,096 | 53.7% | 11.5% | Final |
| Round 1, Run 3 | 33 | 6,809,285 | 58.4% | 15.3% | Final |
| Round 1, Run 4 (NAFTA, BOL_MEX) | 2 | 2,664,339 | 62.5% | 37.1% | Final, 26 December |
| Round 1, Run 5 (TUR_EC) | 1 | 53 | 79.2% | 13.2% | Final (all pairs copied from earlier agreements) |
| **Total** | **121** | **17,550,106** | **60.2%** | **16.5%** | |

**What changed since 2 December 2026:**

1. **The A1 screen of NAFTA and BOL_MEX is finished.** The screen re-reads one-sided 1s: pairs that only one of the two AI
   coders coded 1. Claude screened the 780,936 pairs that no convention settles (16 December) and found 418,397 of them invalid. Codex
   re-checked those blind (17 December) and agreed on 18,691. Two options adopted on 2 December turn 1 + uncertain into a
   certain 1: **A**, a split with Claude 0 and Codex 1 that the Claude screener finds valid; **B1**, a pair both coders coded 1, one
   with a known and one with a possible route. With them, the 1 + uncertain share of the two agreements fell from 45.3% to 28.7%.
   No DV changed.
2. **Professor Zhang answered six rule questions on that screen (21 December).** The main one: where a one-sided 1 rests on
   combining two goods, it is certain only if a real product combines them. A search by text and HS code flagged 229,741 of the
   357,948 option A pairs as falling under the six questions. In the *product check* they were re-judged or settled directly by
   the answers (388 of them, stopped by the model's safety filter, were set to 1 + uncertain without a judgement). 6,935 stay
   certain and 222,806 return to 1 + uncertain. Together with the code drop below, the 1 + uncertain share was then 27.6% in
   NAFTA, 40.7% in BOL_MEX and 37.0% in both.
3. **Pairs with an incorrect HS code are dropped (21 December).** Incorrect means a code that is in no HS edition, or one of the
   19 non-WCO subheadings of 2710 in HS1992 and HS1996 files. A real code of another HS edition is kept. This removes
   11,978 records in 24 agreements (2,881 in NAFTA and BOL_MEX, 9,097 in the 22 others).
4. **Comparison with AIPNET (21 December):** see the section below.
5. **Two updates of the uncertain flag (25 December).** Fabrics of different main fibres that share a minor fibre are now 1 + uncertain
   also where the code was copied from the ASEAN–Japan labels (26,476 records in 41 agreements). Of 832 refits that the search
   of the product check had missed, 765 return to 1 + uncertain. The share is now 27.7% in NAFTA, 40.8% in BOL_MEX and
   37.1% in both. No DV changed.
6. **Three points closed (25 December).** Option A is kept, for NAFTA and BOL_MEX only. The present 1 + uncertain share is accepted.
   Pairs with a chemical input keep their flag under option A; a stricter reading was tested on 800 pairs and not adopted
   (see [`docs/RESULTS_2026_12_25.md`](docs/RESULTS_2026_12_25.md), section 7).
7. **Final files of NAFTA and BOL_MEX (26 December).** They hold the data of 25 December unchanged. Against the files of
   22 November, before the A1 screen, no DV changed in any record that is kept; the 2,881 records of point 3 were dropped.
   Asked about the open points on sibling goods, Professor Zhang answered on 26 December that the rules in force stay.
   Finished siblings that only minimal processing separates therefore stay 0 (chapter 82: see "Open" below), and different
   intermediate goods of one material at the same stage keep their code and flag (in general a certain 1).

**Still in force from 2 December 2026:** the delivered DV = 1 set is frozen. No later rule may turn a delivered 1
(certain or uncertain) into 0. Pairs that both model families find clearly invalid stay DV = 1, uncertain = 1, with
their own reason.

**Open:**

- HS classification doubts noted by the screeners.
- Tool → tool pairs of chapter 82 and yarn → gimped yarn (5606) that are coded 0. The answer of 26 December does not name
  these two groups, so whether to correct them is not settled; they stay 0 in the final files.
- The remaining questions of the list of 11 November (see "Points still open" in the workflow document).

## Decision rule in brief

Full text: [`docs/DECISION_RULE.md`](docs/DECISION_RULE.md) and the coder-facing rules
[`docs/CODING_RULES_2026_11_04.md`](docs/CODING_RULES_2026_11_04.md).

- **Expansive definition.** Every pair starts at DV = 1. Steps 2–6 turn a pair to 0 only on clear evidence that the
  input cannot be used to make the output. A pair that cannot be settled stays 1 and is marked uncertain; it is never
  turned to 0 for being uncertain.
- **Three levels** (Professor Zhang, 30 October 2026):

  | Level | Meaning | Code |
  |---|---|---|
  | Known | A known production route of the output, or standard industrial practice, uses the input | DV = 1, uncertain = 0 |
  | Possible | Technically possible, but no known route confirms it | DV = 1, uncertain = 1 |
  | Invalid | Physically or chemically impossible, the reverse direction, or no specific route can be named | DV = 0 |

- **Steps.** 2: lock the same good at 1. 3: irrelevant pairs → 0. 4: downstream finished siblings → 0.
  5: backward pairs → 0. 6: 0 only where no expansive route (forward, ingredient, component, mixture, recycling,
  feed, …) applies.
- **Two coders.** Both 0 → 0. Both 1 → 1, uncertain if either rated the link only possible. A split → 1 + uncertain.
  Through Run 3 a split became 0 when both model families, screening blind, found the 1 clearly invalid. From
  2 December 2026 no screen turns a delivered 1 into 0. In NAFTA and BOL_MEX only, options A and B1
  (see the status above) make some of these pairs a certain 1; since 21 December, an option A pair that was found to fall
  under the six questions also needs a real product and a kind of link that counts.
- **Precedence.** Decisions of 1–4 November (I.10) > conventions of 28–30 October (I.9) > the workflow of 19 October
  (I.1–I.8).
- **HS versions.** Each agreement is coded in its own HS version, without conversion (2 November 2026).

## Workflow in brief

Full description: [`docs/WORKFLOW.md`](docs/WORKFLOW.md). The formal workflow document for Professor Zhang is
[`docs/RoO_coding_workflow_2026_12_25.pdf`](docs/RoO_coding_workflow_2026_12_25.pdf) (25 December 2026). It includes the product
check and the HS code drop. It was written before the final files of NAFTA and BOL_MEX and lists the points that were open
on 25 December; the status above is newer.

1. **Intake** (`01`): read each agreement's pair list, find its HS version from its codes, delete rows whose input is
   not an HS code (WO, any, 999999), and mark each code unchanged, renumbered or changed against HS2002.
2. **Copy and rules** (`02`, `12`): a pair already coded in an earlier agreement is copied exactly. Textile pairs
   (chapters 50–63) are coded by explicit rules. The rest go to the AI queue.
3. **Two blind AI coders** (`05`, `05c`, `05d`, `04`): pairs are grouped into units by heading pair. Claude (one
   sub-agent per file) and Codex (`run_codex.sh`) code the same files without seeing each other's answers.
4. **Combine and apply conventions** (`06`, `09` pass 1): agreement and kappa, the combining rule, and the
   conventions applied by rule. This writes the screen pool and the rescue pool.
5. **Screens** (`11`): the rescue screen re-checks pairs a convention turned to 0. In the A1 screen, Claude screens
   every unsettled one-sided 1, then Codex screens, blind, the pairs Claude found invalid. In NAFTA and BOL_MEX, a
   *product check* (`scripts/product_check/`) then asks whether a real product stands behind the 1s the screen made certain.
6. **Final files** (`09` pass 2, `13`): one `.dta` and `.csv` per agreement, plus the run report and the list of
   1 + uncertain pairs.
7. **Audit** (`07`, `07b`–`07d`): a stratified sample is coded by two new AI sessions, and August reviews every
   disagreement.

## Comparison with AIPNET (21 December 2026)

How this coding differs from AIPNET, the AI-generated production network of Fetzer, Lambert, Feld and Garg (2024),
and what a comparison of the two data sets shows. The AIPNET data are not redistributed here; only summary figures
are reported.

### 1. Different aims

AIPNET maps the production network between products, to study global trade patterns and supply-chain shocks. A
language model lists the main inputs and outputs of over 5,000 HS6 products (up to 20 per query), then prunes the
list pair by pair. Our pairs are set by the rules of origin: can each input that 121 agreements restrict be used to
make its output? That is over 17.5 million records. The models do not propose pairs; they only judge them.

### 2. Strengths and weaknesses

Our strengths:

- **Newer models from two families.** AIPNET uses GPT-4o and GPT-4o-mini. We now use Claude Opus 5.5 and Codex
  (gpt-6.1-sol): each codes a pair without seeing the other's code, and pairs they split on (one 0, one 1) are
  screened.
- **Reasons on record.** Every record shows the step that made it 0 or the production route that keeps it 1, and
  whether a 1 is certain. The 6.2 million records that hold the codes of both AI coders (35% of all: 3.5 million coded
  directly and 2.8 million exact copies of such pairs) also carry a one-line reason from each coder. The others are mostly
  copies of pairs coded earlier or coded by rule.

Our weaknesses (AIPNET's strengths):

- Our definition is expansive: an unclear pair is coded 1 + uncertain, while AIPNET's pruning step drops it; even
  our certain 1s are broad.
- We cover only the pairs in the rules; AIPNET covers nearly all products, and its data are available to researchers.
- We have no external validation and no audit by outside experts (the audit described above uses new AI sessions and
  our own review), and no test that newer models are more accurate; AIPNET has been checked against US and Mexican
  input-output tables.

### 3. Lessons from AIPNET

Three checks for our codes; the first two follow AIPNET's own validation. None has been run yet.

- **Input-output validation:** aggregate the DV = 1 share by industry pair and compare with the US and Mexican
  input-output tables.
- **Perturbation test:** randomly permute part of the DV and see whether the fit with those tables and the regression
  results of Kim and Zhang's paper weaken.
- **Robustness:** rerun those regressions with certain 1s only, then with the 1s AIPNET also lists.

### 4. Data comparison

AIPNET's data start at HS2002, so the 13 agreements coded in HS1992 or HS1996 are left out. The other 108 give
1,848,363 comparable pairs. A pair is counted once per HS version; pairs of a code with itself, and pairs with a code
that AIPNET never lists on that side, are left out (6% of the distinct pairs). AIPNET lists a pair more often the
more firmly we code it 1:

| Our code | Listed by AIPNET | Blind review: known or possible input |
|---|---:|---:|
| 0 | 4.3% | 1.2% |
| 1 + uncertain | 13.7% | 21.2% |
| Certain 1 | 33.7% | 57.6% |

Blind review: a stratified sample of 740 comparable pairs was split among four Claude reviewers, one verdict per
pair. They saw only the two HS codes and their descriptions, not our codes or whether AIPNET lists the pair. Shares
are weighted to represent all comparable pairs.

- Of pairs the review judged known or possible inputs, we code 98.8% as 1 and AIPNET lists 45.1% (71.5% of those
  judged known). Of pairs judged not inputs, we still code 53.4% as 1 and AIPNET lists 8.3%.
- Per agreement and output, the number of inputs we code 1 correlates at 0.56 (Spearman) with the number of those
  that AIPNET also lists. The second count is part of the first, which raises the correlation.
- The 740 pairs were judged by Claude, which is also one of our two coders, not by independent experts. Whether
  AIPNET lists a pair does not show that a code is right or wrong.

Reference: Fetzer, T., Lambert, P. J., Feld, B. and Garg, P. (2024). *AI-Generated Production Networks: Measurement
and Applications to Global Trade*, version of 18 November 2024. Data pack of 4 December 2024 from
[aipnet.io](https://aipnet.io).

## Repository layout

```
RoO_Dummy_Variable_Validation/
├── README.md                          this overview: status, decision rule, workflow, comparison with AIPNET, layout
├── docs/
│   ├── WORKFLOW.md                    end-to-end workflow: batches, steps, scripts, screens, audit, delivered variables
│   ├── DECISION_RULE.md               decision rule, combining rule, dated log of decisions
│   ├── RESULTS_2026_12_25.md          summary counts of the final files (no pair-level data)
│   ├── CODING_RULES_2026_11_04.md     full rules read by every coder, screener and auditor (I.1–I.10)
│   └── RoO_coding_workflow_2026_12_25.pdf   formal workflow document (25 December 2026)
├── prompts/                           prompts as used in Run 4 (NAFTA and BOL_MEX)
│   ├── Claude_AI_Coder_1_Prompt.md    AI coder 1 (Claude sub-agents, one per input file)
│   ├── Codex_AI_Coder_2_Prompt.md     AI coder 2 (Codex), with the session table of Run 4
│   ├── A1_Screen_Prompt.md            A1 screen, first screener (Claude)
│   ├── A1_Screen_Prompt_codex.md      A1 screen, second screener (Codex, blind, without the coder's claim)
│   ├── A1_Rescue_Prompt.md            rescue screen of pairs a convention turned to 0
│   ├── Product_Check_Prompt.md        product check of the option A pairs (December 2026)
│   └── AI_Audit_Prompt.md             independent AI audit
└── scripts/
    ├── concordance/10_build_un_tables.py   UN correlation tables of every HS version against HS2002
    ├── product_check/                 product check of NAFTA and BOL_MEX: pool, batches, scoring, result, interim files
    ├── hs_drop/01_drop_incorrect_hs.py     drop of pairs with incorrect HS codes (21 December 2026)
    └── pipeline/                      the run scripts of Run 4 (see docs/WORKFLOW.md for each one)
        ├── 01_intake.py … 13_run_report.py     pipeline steps
        ├── config.py, conventions.py, policy_base.py, textile.py, dta_old.py   shared rule modules and helpers
        ├── tests_conventions.py       tests of the November decisions on the workflow's own examples
        ├── run_codex.sh, run_codex_screen.sh, make_codex_sessions.py, make_codex_screen_sessions_run4.py,
        │   codex_screen_fixup_run4.py  Codex runners and session tables
```

Paths in the prompts are written relative to `<ROO_PROJECT>`, the local project folder. The pipeline scripts find their
folders relative to their own location. The scripts in `product_check/` and `hs_drop/` were run in place in the project:
`<ROO_PROJECT>` and `<SCRATCH>` stand for local folders. All of them expect the local working layout below and the data in it.

## Local working layout (not in this repository)

```
<ROO_PROJECT>/
├── Original Data/All_RoO/             the 121 agreement files (.dta) and all_roo.csv, from Professor Zhang (29 October 2026)
└── Dummy_Variable/
    ├── PTA_1, PTA_2_5, PTA_6_10, PTA_11_15     first batches (coded before Round 1)
    ├── PTA_Workflow_11_04/            Round 1 plan and prompts of 4 November 2026
    ├── PTA_Workflow_12_02/            workflow document of 2 December 2026
    ├── PTA_Workflow_12_24/            workflow document of 24 December 2026
    ├── PTA_Workflow_12_25/            workflow document of 25 December 2026
    ├── PTA_Run1 … PTA_Run5/           Round 1 runs; each holds prompts, Coding_Rules, _work/ (scripts), ai_coders/, final/
    │                                  (final files of Run 4: PTA_Run4/final_2026_12_26/)
    ├── PTA1_121_Delivery/             files delivered to Professor Zhang (.dta per agreement, DV summaries CN/EN)
    └── PTA_Target_Check/              checks against the DV = 1 > 60% and 1 + uncertain < 15% targets
```

## Requirements

Python 3.12 with pandas and numpy. openpyxl is needed for the audit workbooks. The worked-example search in `05`
uses scikit-learn and the `features` module of the project's machine-learning folder, which is not included here.
Codex runs use the Codex CLI that ships with the ChatGPT desktop app.

## History

The repository started in October 2026 with a three-stage review of PTA 1 (ASEAN–Japan) and the V3 decision rule of
10 October 2026. That material was superseded by the workflow of 19 October and the later decisions. The repository
history was reset on 2 December 2026, and the earlier material is kept offline.
