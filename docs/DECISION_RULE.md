# Decision rule

The rule set by Professor Hao Zhang for the RoO input → output dummy variable, with the date of each decision. Entries marked
"(August)" were decided by August Liu.
Coders, screeners and auditors read the full text in [`CODING_RULES_2026_11_04.md`](CODING_RULES_2026_11_04.md),
where section I.10 (1–4 November) takes precedence over I.9 (28–30 October), and I.9 over I.1–I.8 (19 October).

## 1. The question

Pairs are written input → output (A → B): the restricted input A and the output B of a rule of origin.

> If input A could be potentially used to produce output B, then we should keep 1 there. Only when A and B are
> totally irrelevant should we change 1 to 0. *(Professor Zhang)*

> We still want to have an expansive definition of input–output relations. *(Professor Zhang, 9 October 2026)*

DV is the main variable (1 November 2026). Every pair starts at DV = 1. A pair is turned to 0 only on clear evidence
that the input cannot be used to make the output: a step or convention says 0, the direction is reversed, or the
claimed route is physically or chemically impossible or too generic to name. A pair that cannot be settled stays 1 with
uncertain = 1. It is never turned to 0 for being uncertain, in coding or as an audit's true value (3–4 November).

## 2. Three levels (30 October 2026)

| Level | Meaning | Code |
|---|---|---|
| Known | A known production route of the output (or of the same kind of product) uses the input, or standard industrial practice does | DV = 1, uncertain = 0 |
| Possible | Technically possible, but no known route confirms it | DV = 1, uncertain = 1 |
| Invalid | Physically or chemically impossible, the reverse direction, or no specific route can be named | DV = 0 |

## 3. Steps

| Step | Rule | Code |
|---|---|---|
| 2 | Same good or very similar (same HS6; same species, material or variety differing only in stage, preservation, packing, size or an added treatment) | Locked at 1 |
| 3 | Clearly irrelevant: the input would have to become another species, plant, fibre or substance, and it is no constituent, feed, part or waste of the output | 0 |
| 4 | Downstream finished siblings: same stage, differing in a fixed attribute, neither goes into the other | 0 (intermediate siblings of one material stay 1) |
| 5 | Backward: the input is downstream of the output | 0 (except recycling through a waste code or direct remelting) |
| 6 | Every remaining pair is checked against the expansive routes: forward, ingredient, component, reconstitute, mixture, recycle_waste, recycle_direct, feed, sibling_intermediate | 0 only where no route applies |

## 4. Two coders and screens

| Case | Code |
|---|---|
| Both coders 0 | 0 |
| Both coders 1 | 1; uncertain if either rated the link only possible |
| One 1, one 0, no convention settles it | 1 + uncertain. Through Run 3: 0 if both model families, screening blind, find the 1 clearly invalid |
| A convention settles the class | Coded by the convention, even when both coders said 0 |
| From 2 December 2026 | No rule or screen turns a delivered 1 (certain or uncertain) into 0 |
| NAFTA and BOL_MEX, from 2 December 2026 | Option A: a split (Claude 0, Codex 1) that the Claude screener finds valid is a certain 1. Option B1: both coders 1, one known and one possible, is a certain 1. Both families invalid: 1 + uncertain, with its own reason |
| NAFTA and BOL_MEX, from 21 December 2026 | Product check (section 8): an option A pair flagged as falling under the six questions stays a certain 1 only if two blind judges both find a real product behind it and a kind of link that counts; otherwise 1 + uncertain |

## 5. Scope conventions (as of 4 November 2026)

| Question | Convention | Set |
|---|---|---|
| Different intermediate goods of the same material at the same stage | 1 (sibling_intermediate); finished siblings 0 | 19 Oct |
| Parts and metal articles; chemicals of one heading | Same heading and material, or the same compound: 1. Another heading but the same base material, the same heading but another material, or another compound: 1 + uncertain | 30 Oct |
| Different synthetic fibres | One fibre; the polymer rule for plastics is not extended to textiles | 19 Oct / 3 Nov |
| Yarn → yarn of another fibre (sewing thread and strip count as yarn) | 0 (step 3), no uncertain flag | 4 Nov |
| Fabrics of the same fibre, different construction | 1 (sibling_intermediate) | 19 Oct |
| Fabrics of different main fibres sharing a minor fibre | 1 + uncertain | 30 Oct |
| Clothing accessories → garments | Trims and bows: 1 (component). Finished accessories (scarves, ties, gloves): 0 | 19 / 28 Oct |
| Any chemical (ch. 28–38) → wastes of 3825 | 1 (recycle_waste) | 19 Oct |
| Any mineral of ch. 25 → cement (2523) | 1 (ingredient) | 19 Oct |
| Process inputs (reagent, solvent, catalyst, binder, fuel) | Known route: 1. Specific role: 1 + uncertain (also in the screen). Generic claim only: 0 | 30 Oct / 1 Nov |
| Further use | Known route, even if uncommon: 1. Only technically possible: 1 + uncertain | 19 / 30 Oct |
| Minor constituent of another fibre in a garment, made-up, yarn or fabric | Cotton or man-made input: 1. Other fibres, or the same fibre in another construction: 1 + uncertain | 19 Oct |
| Direct remelting with no scrap code in between | Own upstream form: 1. Other primary or semi-finished form: 1 + uncertain. Finished product: 0. Thermoplastics and rubbers only the same polymer. Only where the input is mainly of the output's material | 30 Oct / 1 / 4 Nov |
| `DV_excl_remelt` | 0 where the pair is 1 by remelting alone; otherwise equal to DV | 3 Nov |
| A complete machine or appliance inside another good | Real combination: 1. Conceivable only: 1 + uncertain. Not applied to pairs both coders already coded 0 | 30 Oct / 1 Nov |
| A finished good refitted into another good | True refit only (fishing vessel → patrol vessel): 1 + uncertain. Two different final goods: 0. Taken apart for parts: 0 | 28 / 30 Oct / 3 Nov |
| Waste | Waste of goods made from the input: 1. Waste of a component of the input: 1 + uncertain. Parallel by-product: 0 | 30 Oct |
| Minerals and stone | Associated mineral from an ore: 1 + uncertain. Crushed into filler or aggregate: 1 | 30 Oct |
| Food ingredients | Technically possible, even if uncommon: 1. Obviously never added: 0 | 19 / 30 Oct |
| Same good in another size or format | Only the feasible direction; the reverse is 0 | 30 Oct |
| Fish and other seafood of different species | 0, unless the input could feed the output (feed-grade fish → farmed carnivorous fish or crustacean): 1; possible but unestablished feed: 1 + uncertain | 19 Oct |
| Feed for other farmed animals | Standard feed: 1. Possible: 1 + uncertain. A live animal is not feed for another live animal: 0. Other meat or offal → beef: 1 + uncertain | 1 / 3 Nov |
| "Of other textile materials" | Every fibre not named in the same group of subheadings | 19 Oct |
| Chapter 59 | Wicks, hosepiping → belting: 0. Coated fabric → belting, 5901 → tyre cord fabric: 1 | 28 Oct |
| Inputs "WO", "any" or a placeholder (999999) | Rows deleted | 28 Oct / 2 Nov |
| HS version | Each agreement in its own version, no conversion; copies only where the codes are one-to-one with HS2002 | 2 / 3 Nov |
| Codes already delivered | Not re-judged when a later convention is adopted; copies keep them | 30 Oct / 1–3 Nov |

## 6. Decision log

| Date | Decision |
|---|---|
| 2026-10-09 | Keep an expansive definition of input–output relations |
| 2026-10-10 | Decision rule V3 for PTA 1: sibling and backward pairs become 0 (superseded by the workflow of 19 October) |
| 2026-10-19 | Coding workflow: steps 2–6, routes, textile rules, two AI coders, scale-up by exact copies |
| 2026-10-28/30 | Questionnaire answers: the three levels and the twelve conventions of I.9 |
| 2026-11-01 | DV is the main variable and DV_strict is dropped; in the screen, a 1 stays whenever a specific role can be named; complete-machine pairs coded 0 by both coders are not re-reviewed |
| 2026-11-02 | Each agreement is coded in its own HS version, without conversion; earlier results are reused only for one-to-one codes |
| 2026-11-03 | True refits only; a live animal is no feed for another live animal; other meat → beef 1 + uncertain; definition of DV_excl_remelt; the second screener does not see the coder's claim |
| 2026-11-04 | Yarn → yarn of another fibre = 0; remelting only where the input is mainly of the material; a pair a reviewer cannot decide = 1 + uncertain; Round 1 plan for PTA 11–121 |
| 2026-11-11 | NAFTA and BOL_MEX are coded as normal agreements (Run 4); USMCA is not an agreement; target for every agreement: DV = 1 above 60% and 1 + uncertain below 15% |
| 2026-11-22/24 | Professor Zhang asked whether downstream siblings separated only by minimal processing (30 headings; chapters 03, 42, 61–64, 82, 96) could be coded more expansively. Reviewed; decision open |
| 2026-11-28 | 121 agreements: TUR_EC is added (Run 5) |
| 2026-12-02 | The delivered DV = 1 set is frozen: new rules may only move 1 + uncertain to a certain 1, never a 1 to 0. Pairs with a code that does not exist in the agreement's HS version are dropped from the validation (scope settled on 21 December). For NAFTA and BOL_MEX, options A and B1 below are adopted (August) |
| 2026-12-21 | Six answers on the A1 screen of NAFTA and BOL_MEX (section 8): where a one-sided 1 rests on combining two goods, it is certain only if a real product combines them, and five narrower kinds of links are settled. Chemical routes are not covered. DV does not change |
| 2026-12-21 | Incorrect HS codes: a pair is dropped when a code is in no HS edition, or is one of the 19 non-WCO subheadings 2710.11–2710.99 in HS1992 and HS1996 files. A real code of another HS edition than the agreement's is kept. Five of the 19 numbers also exist in later editions with another meaning; they are dropped too (August) |
| 2026-12-22 | (August) Product check: a pair the first judge keeps is judged again; it stays certain only if both judges keep it. One batch of 388 pairs that the model's safety filter stopped is set to 1 + uncertain without a judgement |
| 2026-12-25 | Option A is kept, for NAFTA and BOL_MEX only. The present 1 + uncertain share is accepted; no rule is changed to bring it below 15% |
| 2026-12-25 | The blended-fabric rule of 30 October (1 + uncertain) is applied to the pairs copied from the ASEAN–Japan labels: 744 pairs, 26,476 records. 832 refits that the search of the product check had missed are judged: 765 return to 1 + uncertain |
| 2026-12-25 | (August) Chemical pairs of NAFTA and BOL_MEX keep their flag under option A. A stricter reading was tested on 800 pairs and not adopted |

## 7. Reducing 1 + uncertain (2 December 2026)

Ways to reduce 1 + uncertain without turning any 1 into 0 were proposed for Run 4. Options A and B1 are adopted, for
pairs coded in NAFTA and BOL_MEX only; pairs they copy from earlier agreements keep their source code, and the other
119 agreements keep their delivered values. B2 and C are not adopted; D was closed on 25 December without a change.

| Option | What becomes a certain 1 | Status |
|---|---|---|
| A. Both families agree | A split pair (Claude 0, Codex 1) that the Claude screener finds valid: both families now accept the 1. Pairs Claude still finds invalid stay 1 + uncertain | Adopted (NAFTA, BOL_MEX) |
| B1. One coder gave a known route | Both coders coded 1, one with a known route and one only possible. Both possible stays 1 + uncertain | Adopted (NAFTA, BOL_MEX) |
| B2. Both coders said 1 | Every pair both coders coded 1, whatever the basis | Not adopted |
| C. Uncertainty set by rule | Same-material intermediates, minor textile constituents, remelting levels and the open ASEAN–Japan cases. Only Professor Zhang can change these conventions | Not adopted |
| D. The six screen questions on chemicals | Each question decides between a certain 1 and 1 + uncertain (no longer 0) for its class of pairs | Closed on 25 December: the pairs stay under option A |

On the finished A1 screen (16 December 2026), options A and B1 cut 1 + uncertain in the two agreements by 443,985
records (A 359,459, B1 84,526), from 45.3% to 28.7%, and leave DV unchanged. The product check below returned 224,031 of
the option A records to 1 + uncertain, and 765 more on 25 December.

## 8. Product check of NAFTA and BOL_MEX (21–22 December 2026)

The A1 screen had read some kinds of links differently from batch to batch. Professor Zhang's answers of 21 December settle
them. They apply to the pairs option A had made certain and that a search by text and HS code flagged. "Counts" means certain 1; everything else is 1 + uncertain. The DV
stays 1 either way. A pair must pass every question that applies to it.

| Question | Answer |
|---|---|
| 1. The two goods could conceivably be combined | Counts only when a real product combines them |
| 2. Knobs, handles, trims, sewing buttons as fasteners or ornaments | Does not count: a generic role |
| 3. Component routes over several steps | At most two steps (clock parts → timer → machine) |
| 4. A finished good refitted into another | Counts only for a refit into the same kind of product (fishing vessel → patrol vessel) |
| 5. Goods that become antiques after 100 years; antiques and collectors' pieces as parts of modern products | Neither counts |
| 6. Hand tools mounted on a machine; dust covers and cases supplied with the good | Neither counts |

"Real product" means a kind of product that has actually been made and sold, or an established industrial practice. The
judges' instructions are in [`../prompts/Product_Check_Prompt.md`](../prompts/Product_Check_Prompt.md); the judges were not told what
their answers would change. The counts are in [`RESULTS_2026_12_25.md`](RESULTS_2026_12_25.md).
