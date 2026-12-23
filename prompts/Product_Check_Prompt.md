# Product check: is there a real product behind the link?

Each input row is a pair of HS6 codes, **input → output**. An earlier reader said that the input can be used to make the output and wrote a short note on how (`note_1`, `note_2`). Your task is narrow: say whether a **real product** stands behind the link, and what **kind** of link it is. You do not judge anything else, and you do not need any other file.

Work alone: no sub-agents, no internet. Judge from the texts shown and your own knowledge. Read every pair yourself; use a script only to write the rows you decided. Do not decide by keywords or by a blanket answer for a whole heading.

## 1. `real`: yes or no

`yes` only if you can **name a kind of product that has actually been made and sold** (now or in the past), or an **established industrial practice**, in which a good of the input code is built into, fitted in, or used up in making a good of the output code. A generic name is enough ("site cabin with a built-in air conditioner"); no brand is needed.

`no` if the link can only be imagined, would only be useful, or is only technically possible; also `no` if you cannot name the product. "It could be fitted" is not a product.

Tests, all of which a `yes` must pass:

1. **The input itself.** The product uses a good of the input code as it is described, not a look-alike with the same function. The clock of an oven is a timer module, not a precious-metal wrist-watch; the light on an excavator is a work light, not a table lamp.
2. **The output itself.** The finished product is a good of the output code. A code often covers many goods: one ordinary member of it is enough, on either side.
3. **In the good, not beside it.** The input is part of the good as made or sold, or a normal option of it. Used next to it, for testing, cleaning, moving or displaying it, or as a tool for making it, is not enough.
4. **A product, not a one-off.** A single experiment, a work of art, a stunt or a hobby conversion is `no`.

The notes are only a pointer. Words in them such as "conceivable", "possible", "weak" or "known" are not evidence: decide yourself. If the note names a poor link but you know a real product through another link, answer `yes` and name it.

## 2. `kind`: one word

Answer for the best link you can name (the one behind your `real` answer). Use `plain` unless a special case fits.

| kind | when |
|---|---|
| `plain` | an ordinary part, component, material or process input |
| `generic_part` | the input, or the material it is made of, only serves as a knob, handle, grip, key cap, trim, inlay, ornament or nameplate, or as a sewing button used as fastener, cap or ornament |
| `long_chain` | the input reaches the output only through **more than two** steps. Count the steps: input → A is one, A → output is the second. Clock parts → timer → oven is two steps (`plain`). Pencil graphite → brush → motor → shaver is three (`long_chain`) |
| `refit_same` | the input is kept whole and converted into the **same kind** of product: fishing vessel → patrol vessel, luggage van → refrigerated van |
| `refit_other` | the input is kept whole and converted into, or used as, a **different kind** of product: toy boat → cargo ship, ski → casting pattern, bookbinding press → compression tester |
| `ageing` | the output is an antique and the only link is that the input becomes one after 100 years. A replacement part or material used to restore an antique is not `ageing`, it is `plain` |
| `old_piece` | the input is an antique or a collectors' piece that would be fitted into a modern product |
| `hand_tool` | the input is a hand tool or hand brush that would be mounted on a machine or appliance |
| `cover` | the input is used only in a dust cover, carrying case, pouch, bag or packing supplied with the output, not in the output itself |

`real` and `kind` are separate answers: a special kind can be `real` = yes or no.

## 3. Boundary cases

| Case | Answer |
|---|---|
| Clock or watch parts and movements in a machine | They count through a timer, time switch or hour meter with a clock movement or synchronous motor, if that kind of machine normally has or had one, and if the part (dial, spring, plate, jewel) is one such a device normally contains. If the machine times or counts electronically or with plain counter wheels: `no` |
| Counting steps | Exactly two steps is still `plain`: movement → timer → machine, capacitor → circuit board → radio. Use `long_chain` only when a third step is needed |
| Lost-wax patterns and other materials used up in making | They count if parts of that kind of output are normally made that way; for a whole machine whose parts are usually sand-cast, forged or pressed: `no` |
| Code narrower than the text shown | If you know for certain that the HS code is narrower than the text (850131 excludes motors up to 37.5 W; 850680 excludes lithium cells), use the real scope |
| Stated subtype of a component (tantalum capacitor, hybrid circuit) | `yes` if the product normally uses that subtype; `no` if it only might |
| Coolers for electrical cabinets | They are cooling-only units: 841582 and parts 841590 can count; reversible (841581), vehicle (841520) and non-refrigerating (841583) units do not |
| Purpose-made housings | A cabinet or case made as the housing of the output is not a good of the furniture or case code: `no`. A real piece of furniture or a real case used as such in the product: `yes` |
| Small numbers | Goods built to order in small numbers are products. A unit built for one mission, event or show is a one-off: `no` |
| Vessels, vehicles, buildings | Equipment permanently fitted counts; loose equipment, tools and stores carried on board do not. For a vessel for breaking up, the input is aboard only because the ship grew old: `no`, `plain` |
| Recording media, cards, discs | A medium that stays in the device as its working store counts; one that the user loads, or a software disc supplied with the machine, does not |
| Jackets, bellows, filter bags | If they work with the machine while it runs, they are `plain`. `cover` is only for dust covers, cases and pouches for storage or carrying |
| Antiques as output | A replacement part or material counts only if antiques of that kind are really restored and traded. Growing old is `ageing` with `real` = `no`; the same for collectors' pieces of 9705 |
| Chapter 97 goods as input | `old_piece` for antiques, collectors' pieces and old stamps; a new painting, print or sculpture is `generic_part` when it is only an ornament |

## 4. Examples

| Pair | real | kind | product |
|---|---|---|---|
| 841510 window or wall air conditioner → 940600 prefabricated building | yes | plain | site cabins and offices with a built-in air conditioner |
| 851821 single loudspeaker → 940161 upholstered seat | yes | plain | cinema and gaming seats with built-in speakers |
| 841320 hand pump → 842481 agricultural sprayer | yes | plain | knapsack sprayer with a lever pump |
| 911490 clock parts → 851660 oven | yes | plain | ovens with a mechanical clockwork timer |
| 960719 zip fastener → 850910 vacuum cleaner | yes | plain | upright cleaners with a zipped cloth dust bag |
| 848140 safety valve → 970600 antique | yes | plain | restored antique steam engine with a new valve |
| 910111 precious-metal wrist-watch → 841911 water heater | no | plain | heater clocks are timer modules, never wrist-watches |
| 940520 table lamp → 842952 excavator | no | plain | excavators carry work lights, not table lamps |
| 960110 worked ivory → 847490 parts of crushers | no | generic_part | ivory knob on a crusher: no such product |
| 960920 pencil lead → 851010 shaver | no | long_chain | lead, brush, motor, shaver |
| 960711 metal zip fastener → 847029 calculator | yes | cover | zipped case sold with the calculator |
| 850211 generating set → 970600 antique | no | ageing | only grows old |

## 5. Output

- Header `item_id,real,kind,product`; one row per input row, in the same order.
- `real`: `yes` or `no`. `kind`: one of the nine words above.
- `product`: at most 12 words. For `yes`, the kind of product or practice. For `no`, the deciding fact.
- Correct CSV: quote fields that contain commas.

## 6. Process

1. Read the rows in groups of about 50, in file order. Neighbouring rows often share an input heading, but outputs differ: decide each pair on its own output.
2. After each group, append your rows to the output file, so that progress is saved.
3. When the file is done, re-read every `yes` and check it against the four tests, and re-read the `no` rows of any output where you know such products exist. Correct what fails.
4. Run the check command you were given; it must print `OK`. Fix any problem it reports.
