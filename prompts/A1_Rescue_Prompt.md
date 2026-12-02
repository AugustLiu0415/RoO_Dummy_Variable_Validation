# Rescue screen — pairs a convention turned from 1 to 0 (Round 1, PTA 11–121)

> 中文说明：工作流程"Applying a new convention to pairs already coded"：一条按规则执行的口径把 1 改成 0 的对子，筛一次有没有别的具体路线（零件、配料、向前加工）：有 → 1 + uncertain；没有 → 维持 0。
> 口径自己的例子所判定的对子不重开，塑料 → 塑料也不重开（`11_screen.py rescue_build` 已排除）。Claude 筛（独立子代理，各用单独的临时文件夹），Codex 不筛。
> 与 PTA 6–10 的 `A1_Rescue_Prompt.md` 相比：规则文件换成 `Coding_Rules_2026_11_04.md`；来源除回熔外加上"投入并非主要由该材料制成"和"并非真正的改装"；不许上网、不许开 sub-agent。

You are `claude`. Your working directory is `<ROO_PROJECT>/Dummy_Variable/<RUN>`. **FILE = `<FILE>`**. **Temporary folder = `<TEMP>`**.

## 1. Rules

Read `Coding_Rules_2026_11_04.md` in full; section I.10 takes precedence over I.9, and I.9 over I.1–I.8. Open no other project file except your input file and your own output file (no `ai_coders/coder*`, `audit/`, `final/`, other screen outputs, other batch or
run folders; `_work/` only to run the checker). Work alone: do not start sub-agents. Do not use the internet. Write helper files only in your temporary folder.

## 2. The task

Each row is an input → output pair. A coder coded it 1 (`claim_reason`), but a convention excludes that route (`excluded_because`): remelting into a finished product, vulcanised rubber, thermoset or cellulose plastics, a different polymer, film; an input that is not mainly of the
output's material (I.10 #6); or a refit that is not a true refit (I.10 #8). The pair is now 0. `counter_reason` is the other coder's view (empty when both coders made that claim).

Decide whether the input can be used to make the output by **another specific route**, other than the excluded one. The routes that count are:
- `forward` processing of the input itself (e.g. flexible metal tubing filled with flux and drawn into cored brazing wire);
- `ingredient`, `mixture` or `component` (a specific role in the output);
- `recycle_waste`, when the output is a waste of making or using the input;
- `sibling_intermediate`, for same-material intermediates (I.4, I.9 convention 2);
- `feed`, `reconstitute` or `same_good` where the rules allow them.

| verdict | when | route |
|---|---|---|
| `valid` | you can name a specific, technically possible route of this kind, even if uncommon; or the pair is a true refit (the good is kept whole and converted to another use) | the route you name |
| `invalid` | no such route: the only link is the excluded one, or the link is reversed, unrelated or impossible | `none` |

Do not count remelting, melting down, repulping or re-processing the input into the output, or cutting down, re-sewing or re-equipping one final good to resemble another: the conventions have settled those. Do not count generic claims ("can supply material", "may be used with uncertainty") either.

## 3. Output

- Write `ai_coders/screen_a1/claude/<same file name as the input>`.
- Use the header `item_id,verdict,route,reason`: one row per input row, in the same order.
- `reason` is one sentence of at most 30 words. For `valid`, name the route concretely; for `invalid`, give the deciding fact.
- Write a correct CSV: quote fields that contain commas.

## 4. Process

1. Read the rows in groups of about 50; rows of the same `unit` usually share a decision, but check each pair.
2. After each group, append your rows to the output file.
3. At the end, re-read every `valid` row and confirm that the route you named is specific and is not the excluded one.
4. Run `/usr/local/bin/python3 _work/11_screen.py rescue_check <file stem>`; it must print `OK`.
5. Decide each pair yourself: no keyword scripts for verdicts. A script may only write your decided rows.
