# Workflow

How the RoO input → output dummy variable is coded for the 121 agreements, from the raw pair lists to the delivered
files. The rules themselves are in [`DECISION_RULE.md`](DECISION_RULE.md) and
[`CODING_RULES_2026_11_04.md`](CODING_RULES_2026_11_04.md). The formal version for Professor Zhang is
[`RoO_coding_workflow_2026_12_25.pdf`](RoO_coding_workflow_2026_12_25.pdf) (25 December 2026); it includes the product check
(section 5) and the final rule for dropped HS codes (section 8), but was written before the final files of NAFTA and
BOL_MEX (26 December). This file adds how the work is organised
in runs and which script does what. Script names refer to `scripts/pipeline/`.

## 1. Batches and runs

The 121 agreement files arrived from Professor Zhang on 29 October 2026 (`Original Data/All_RoO`). They were coded in
the batches below. A pair coded once is copied exactly into every later agreement that has the same pair in a
comparable HS version, so a pair has the same code everywhere.

| Batch | Agreements | What was particular |
|---|---|---|
| PTA 1 | ASEAN_JPN | Labels of 19 October 2026; the first master list |
| PTA 2–5 | AUS_USA, BHR_USA, BRN_JPN, CAFTA | First use of the two AI coders |
| PTA 6–10 | TUR_SGP, NIC_TWN, CHL_KOR, OMN_USA, CAN_CHL | Conventions of 28–30 October applied by rule to whole classes |
| PTA 11–15 | ALB_EU, ARG_MEX, ASEAN_CHN, ASEAN_KOR, AUS_CHL | First batch coded in each agreement's own HS version; full audit (303 pairs) |
| Round 1, Runs 1–3 | 35 + 35 + 33 agreements | All remaining agreements, in three one-go runs, smallest AI queue first (plan of 4 November) |
| Round 1, Run 4 | NAFTA (HS1992), BOL_MEX (HS1996) | Set aside on 4 November because of their very long input lists, coded from 11 November as normal agreements |
| Round 1, Run 5 | TUR_EC | In the data files but not in `all_roo.csv`; added on 28 November; every pair was a copy |

USMCA is listed in `all_roo.csv` but has no data file and does not count as an agreement (11 November 2026).

## 2. Steps of a run

Each run folder (`PTA_RunN/`) holds its own copy of the prompts, `Coding_Rules_2026_11_04.md` and the scripts in
`_work/`. `config.py` identifies the run from the folder name, and `run_lists.json` lists its agreements.

| Order | Script | What it does |
|---|---|---|
| 0 | `concordance/10_build_un_tables.py` | UN correlation tables HS1992, HS1996, HS2007, HS2012, HS2017, HS2022 → HS2002 (built once) |
| 1 | `01_intake.py` | Reads each agreement's pair list. Finds its HS version from its codes (the version in which all of them are valid), deletes rows whose input is not an HS code (WO, any, 999999), and marks each code unchanged, renumbered or changed against HS2002. Each record gets a `master_id`. |
| 2 | `02_copy_and_rules.py` | HS2002-comparable pairs: exact copies from the master list (asserted pair by pair), textile rules for chapters 50–63, and the AI queue |
| 2b | `12_own_version_queue.py` | Pairs with a changed code: coded on the agreement's own codes and descriptions (copies in the same version, textile rules, AI queue) |
| 3 | `05_build_coder_inputs.py`, `05c_enrich_other_texts.py`, `05d_build_mainly_material.py` | Blind coder inputs, grouped into units by heading pair (input HS4 × output HS4), with the 5 most similar coded pairs as worked examples. Bare "Other" descriptions get their context. `mainly_material` asks whether a good is mainly of a given material (decision of 4 November). |
| 4 | Claude and Codex | The two AI coders (section 3) |
| 5 | `04_check_coder_files.py` | Every input row answered; fields and values valid |
| 6 | `06_combine.py` | Combines the two coders: agreement and Cohen's kappa by file and chapter, the combining rule, and the textile rules audited on the pair sample |
| 7 | `09_apply_policy.py` (pass 1) | Applies the conventions by rule and writes draft final files, the screen pool (`screen_pool.csv`) and the rescue pool (`rescue_pool.csv`) |
| 8 | `11_screen.py rescue_build / rescue_check / rescue_combine` | Rescue screen (Claude): a pair a convention turned to 0 goes back to 1 + uncertain if another specific route exists |
| 9 | `11_screen.py build / check / codex / combine` | A1 screen of one-sided 1s (section 4) |
| 10 | `09_apply_policy.py` (pass 2) | Final files `final/<PTA>_coded_<date>.dta` and `.csv`, `master_coded_final.csv`, `own_version_coded_final.csv` |
| 11 | `13_run_report.py` | Run measures and the list of 1 + uncertain pairs |
| 12 | `07_audit.py`, `07b`–`07d` | Audit (section 7) |

NAFTA and BOL_MEX also went through the product check of December 2026 (section 5). Their final files were made from
the files of that check (see the end of section 5), not by step 10.

`tests_conventions.py` checks the November decisions against the workflow document's own examples (dolls, tractors,
aluminium windows, steel stoves, cars → truck bodies, rails → tube fittings, live cattle → live fowls, and others).

## 3. The two AI coders

- **Independence.** Claude (coder 1) and Codex (coder 2) get the same rules, the same input files and the same
  output format. Neither sees the other's answers. Neither searches the web or starts sub-agents.
- **Claude.** One sub-agent per input file, each with its own temporary folder (`Claude_AI_Coder_1_Prompt.md`).
- **Codex.** `gpt-6.1-sol` at reasoning effort `ultra`. The runner `run_codex.sh` runs `codex exec` over the
  sessions in `_work/codex_sessions.csv` (`Codex_AI_Coder_2_Prompt.md`). It retries an incomplete session and stops
  after three failures in a row or a usage-limit message.
- **Answer.** For each pair, or for a unit default with exceptions: `dv`, `route`, `step`, a one-sentence `reason`,
  and for a 1 the `basis` (`known` or `possible`).
- **Combining rule.** Both 0 → 0. Both 1 → 1, uncertain if either said `possible`. A split → 1 + uncertain. Classes
  that a convention settles are coded by the convention, even when both coders said 0.

## 4. Screens

**A1 screen of one-sided 1s.** A one-sided 1 (one coder 1, the other 0) that no convention settles is screened for
clear invalidity. Such a 1 fails step 3, is physically or chemically impossible, runs in the reverse direction,
names only a generic process role, is a parallel by-product, or is a case that a rule or example codes 0.

- Claude screens every pair in the pool (`A1_Screen_Prompt.md`, batches of about 400 pairs with units kept
  together).
- `11_screen.py codex` writes the pairs Claude found invalid, without the coder's claim. Codex screens them blind
  (`A1_Screen_Prompt_codex.md`, `run_codex_screen.sh`).
- Through Run 3, a pair both families found invalid became 0 (`policy = P_A1`). All others stayed 1 + uncertain.
  When Claude's weekly allowance ran out in Run 2, the order was swapped for the remaining batches: Codex screened
  first and Claude second, with the same rule.
- For chemicals, a 1 stays whenever a specific role can be named (1 November 2026).

**Run 4.** The pool has 780,936 pairs in 2,050 batches. Another 28,466 pairs are settled by a convention and not
screened. Claude finished on 16 December 2026: 362,539 pairs valid, 418,397 invalid. Codex finished its blind re-check of
the invalid pairs on 17 December and agreed on 18,691 of them.

- `make_codex_screen_sessions_run4.py` builds Codex sessions of 16 batches each.
- `codex_screen_fixup_run4.py` catches pairs a Claude screener turned invalid after Codex's input for that batch had
  been written.
- **Change of 2 December 2026:** the Run 4 files were delivered before the screen and the delivered DV = 1 set is
  frozen. The screen therefore no longer turns pairs to 0. Pairs both families find invalid keep DV = 1 with
  uncertain = 1 and their own `uncertain_reason` (`policy = P_A1_KEEP`).
- **Option A** (`P_A1_AGREE`): a pair Claude coded 0 and Codex coded 1 that the Claude screener finds valid becomes a certain 1.
  **Option B1** (`P_B1`): a pair both coders coded 1, one with a known and one with a possible route, becomes a certain 1.
  `09_apply_policy.py` applies both only to NAFTA and BOL_MEX.
- `11_screen.py combine --partial` and `09_apply_policy.py --preview --partial-screen` gave interim results while the screen
  was running. They never write to `final/`.

**Rescue screen.** When a convention applied by rule turns a 1 into 0, Claude checks the pair once for another
specific route (component, ingredient, forward use). If one exists, the pair is 1 + uncertain (`A1_Rescue_Prompt.md`).
Pairs that a convention's own example decides, and plastics → plastics pairs, are not reopened.

## 5. Product check (NAFTA and BOL_MEX, December 2026)

After Professor Zhang's answers of 21 December ([`DECISION_RULE.md`](DECISION_RULE.md), section 8), the one-sided 1s that option A had
made certain were checked once more. The question is narrow: does a real product stand behind the link, and what kind of
link is it? Scripts: `scripts/product_check/`. Prompt: `prompts/Product_Check_Prompt.md`.

| Order | Script | What it does |
|---|---|---|
| 1 | `01`, `03` | Search by text and HS code for the option A pairs that one of the six answers can touch (229,741 of 357,948). 1,491 are settled directly by the answers. The search is approximate: 832 refits it had missed were judged on 25 December, by two blind judges each: 67 stay certain, 765 return |
| 2 | `04`, `05` | Pilot: three batches of 400 pairs, two or three judges each; the prompt then got its boundary cases |
| 3 | `06`, `10` | Batches of 388 pairs plus the same 12 anchor pairs (pilot pairs on which all judges agreed, repeated in every batch to compare judges): 505 main batches, and 82 batches of the extension (31,680 machine-component claims whose wording the search had not flagged) |
| 4 | `judge_batches.workflow.js` | One Claude judge (Opus 5.5) per batch. A judge sees the two goods and two short notes on the claimed link, not the six answers or what follows from its own answer |
| 5 | `check.py`, `07`, `11` | Every row answered with valid values; the answers on the anchors compared across batches |
| 6 | `08`, `09` | A pair stays certain only if the judge names a real product and the link is an ordinary part or material, or a refit into the same kind of product |
| 7 | `12`, `13` | Second judgement of every pair kept, by a new blind judge, with returned pairs mixed in as controls. A pair stays certain only if both judges keep it |
| 8 | `14`, `15` | Interim files: `uncertain`, `uncertain_reason` and `policy` (`P_PC_1U`) of the returned records, the drop of incorrect HS codes, and the marks of the finished Codex re-check. Each file is read back and compared cell by cell |

One batch (388 pairs with TV sets and monitors as inputs) was stopped by the model's safety filter. It was not judged and is set to
1 + uncertain.

**Final files (26 December 2026).** The final files of NAFTA and BOL_MEX hold the data of the interim files of 25 December: the
files of step 8 with the two updates of the uncertain flag of that day ([`README.md`](../README.md), "What changed since 2 December 2026", point 5). Each
final file was read back and compared with its source cell by cell. Against the files of 22 November, before the A1 screen, no DV
changed in any record that is kept; 1,425 NAFTA and 1,456 BOL_MEX records with an incorrect HS code were dropped. The scripts of
25 and 26 December are not in this repository.

## 6. Final files

One `.dta` and one `.csv` per agreement keep every original column, plus:

| Variable | Contents |
|---|---|
| `pair_id`, `pta`, `hs_vintage` | Identifiers; the agreement's own HS version |
| `input_hs6`, `output_hs6`, descriptions | The pair in the agreement's own version; `input_type` marks a heading-level (HS4) input |
| `input_status`, `output_status`, `own_coded` | Unchanged, renumbered or changed against HS2002; `own_coded = 1` if coded on the agreement's own codes |
| `DV` | Final code |
| `DV_excl_remelt` | Robustness version: 0 where the pair is 1 by direct remelting alone |
| `uncertain`, `uncertain_reason` | 1 if the pair is 1 only at the "possible" level, with the reason |
| `locked`, `step`, `route` | Same-good lock; the step that turned a pair to 0; the route that keeps a pair at 1 |
| `source`, `copy_from`, `policy` | How the code was reached (exact_copy, ai_units, ai_sample, rule, rule_textile); the decision that changed it |
| `dv_ai1`, `dv_ai2`, `why_ai1`, `why_ai2` | Each AI coder's code and one-line reason |

The delivered package also has DV summaries for each agreement and for all of them, in Chinese and English.

## 7. Audit

A stratified sample is coded blind by two new AI sessions (`AI_Audit_Prompt.md`): one Claude, one Codex. August
reviews every pair where they disagree with each other or with the final code (`07b` builds the Chinese review
workbook, `07c` the accuracy tables, `07d` a third review round). A pair the reviewer cannot decide takes the true
value 1 + uncertain. Accuracy is weighted by stratum size, by pairs and by records, with 95% intervals.

- PTA 11–15: 303 pairs; accuracy 86.6% by pair after the decisions of 4 November.
- Round 1: planned with about 600 pairs; not run yet.
- Audit codes never change a final code pair by pair. Errors that form a group are corrected by rule in agreements
  not yet delivered.

## 8. HS versions and code errors

- Each agreement is coded in its own HS version; nothing is converted (2 November 2026).
- A pair whose two codes are unchanged or renumbered against HS2002 (one-to-one in the UN table) takes the code of the
  HS2002 pair. Any other pair is coded on the agreement's own codes.
- From 21 December 2026, a pair is dropped when its input or output code is in no HS edition, or is one of the 19 non-WCO
  subheadings 2710.11–2710.99 in HS1992 and HS1996 files (`scripts/hs_drop/01_drop_incorrect_hs.py`). A real code that belongs to another HS edition than the
  agreement's is kept. The drop removes 11,978 records in 24 agreements.
